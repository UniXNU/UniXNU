/*
 * macos_nac_relay.m -- Clean-room macOS AAAbsintheSigner loopback relay for NX789J.
 *
 * Compatible with x86_64 and arm64 macOS (VM, Hackintosh, or physical Mac).
 * Dynamically loads AppleAccount.framework at runtime (zero private-framework
 * link dependencies) and serves the 4-byte big-endian length-prefixed JSON
 * protocol consumed by `userland/inject_store26.m` (`rw_nac_bridge_sign`).
 *
 * Wire protocol:
 *   Frame: [u32be length (1..1500000)] [UTF-8 JSON payload]
 *   1) Health probe:
 *        Req: {"op":"hello","nonce":"<token>"}
 *        Rep: {"op":"ready","nonce":"<token>","ok":true,"signer":"AAAbsintheSigner"}
 *   2) NAC sign (matches inject_store26.m L7633-7685):
 *        Req: {"op":"nac-sign","nonce":"<token>","request":<u64>,"body":"<b64>"[,"sha256":"<hex>"]}
 *        Rep: {"op":"nac-sign-reply","nonce":"<token>","request":<u64>,"signature":"<b64>","sha256":"<hex>"}
 *
 * Security invariants:
 *   - Binds strictly to 127.0.0.1 by default (use `hot.py tunnel` or SSH reverse
 *     tunnel to expose locally to NX789J).
 *   - Never logs account names, passwords, plaintext request bodies, nonces, or
 *     raw signatures.
 */
#import <Foundation/Foundation.h>
#import <CommonCrypto/CommonDigest.h>
#import <Security/Security.h>

#include <arpa/inet.h>
#include <dlfcn.h>
#include <errno.h>
#include <netinet/in.h>
#include <objc/message.h>
#include <objc/runtime.h>
#include <signal.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <unistd.h>

#define RW_NAC_DEFAULT_PORT          19836u
#define RW_NAC_MAX_FRAME_BYTES       1500000u
#define RW_NAC_MAX_BODY_BYTES        1048576u
#define RW_NAC_MAX_SIG_BYTES         16384u
#define RW_NAC_MIN_NONCE_LEN         8u
#define RW_NAC_MAX_NONCE_LEN         128u
#define RW_NAC_SIGN_TIMEOUT_SEC      12LL

static volatile sig_atomic_t g_stop = 0;

static void
on_signal(int sig)
{
	(void)sig;
	g_stop = 1;
}

static bool
is_valid_nonce(const char *s)
{
	if (s == NULL) {
		return false;
	}
	size_t n = strlen(s);
	if (n < RW_NAC_MIN_NONCE_LEN || n > RW_NAC_MAX_NONCE_LEN) {
		return false;
	}
	for (size_t i = 0u; i < n; i++) {
		unsigned char c = (unsigned char)s[i];
		bool ok = (c >= '0' && c <= '9') ||
		          (c >= 'a' && c <= 'z') ||
		          (c >= 'A' && c <= 'Z') ||
		          c == '-' || c == '_' || c == '.' || c == ':';
		if (!ok) {
			return false;
		}
	}
	return true;
}

static bool
ct_nonce_equal(NSString *provided, NSString *expected)
{
	if (provided == nil || expected == nil) {
		return false;
	}
	const char *a = provided.UTF8String;
	const char *b = expected.UTF8String;
	if (a == NULL || b == NULL) {
		return false;
	}
	size_t la = strlen(a);
	size_t lb = strlen(b);
	if (la != lb || la == 0u) {
		return false;
	}
	unsigned char diff = 0u;
	for (size_t i = 0u; i < la; i++) {
		diff |= (unsigned char)(a[i] ^ b[i]);
	}
	return diff == 0u;
}

static NSString *
sha256_hex(NSData *data)
{
	if (data == nil) {
		return @"";
	}
	unsigned char digest[CC_SHA256_DIGEST_LENGTH];
	CC_SHA256(data.bytes, (CC_LONG)data.length, digest);
	char hex[CC_SHA256_DIGEST_LENGTH * 2 + 1];
	static const char lut[] = "0123456789abcdef";
	for (size_t i = 0u; i < CC_SHA256_DIGEST_LENGTH; i++) {
		hex[i * 2u] = lut[(digest[i] >> 4) & 0xFu];
		hex[i * 2u + 1u] = lut[digest[i] & 0xFu];
	}
	hex[CC_SHA256_DIGEST_LENGTH * 2] = '\0';
	return [NSString stringWithUTF8String:hex];
}

static NSString *
generate_random_nonce(void)
{
	uint8_t buf[16];
	if (SecRandomCopyBytes(kSecRandomDefault, sizeof(buf), buf) != errSecSuccess) {
		return nil;
	}
	char hex[sizeof(buf) * 2 + 1];
	static const char lut[] = "0123456789abcdef";
	for (size_t i = 0u; i < sizeof(buf); i++) {
		hex[i * 2u] = lut[(buf[i] >> 4) & 0xFu];
		hex[i * 2u + 1u] = lut[buf[i] & 0xFu];
	}
	hex[sizeof(buf) * 2] = '\0';
	return [NSString stringWithUTF8String:hex];
}

static bool
read_all(int fd, void *buf, size_t len)
{
	uint8_t *p = (uint8_t *)buf;
	size_t off = 0u;
	while (off < len) {
		ssize_t r = read(fd, p + off, len - off);
		if (r < 0 && errno == EINTR) {
			if (g_stop) return false;
			continue;
		}
		if (r <= 0) {
			return false;
		}
		off += (size_t)r;
	}
	return true;
}

static bool
write_all(int fd, const void *buf, size_t len)
{
	const uint8_t *p = (const uint8_t *)buf;
	size_t off = 0u;
	while (off < len) {
		ssize_t w = write(fd, p + off, len - off);
		if (w < 0 && errno == EINTR) {
			continue;
		}
		if (w <= 0) {
			return false;
		}
		off += (size_t)w;
	}
	return true;
}

static bool
send_json_frame(int fd, NSDictionary *obj)
{
	NSError *err = nil;
	NSData *json = [NSJSONSerialization dataWithJSONObject:obj options:0 error:&err];
	if (json == nil || json.length == 0u || json.length > RW_NAC_MAX_FRAME_BYTES) {
		return false;
	}
	uint32_t net_len = htonl((uint32_t)json.length);
	return write_all(fd, &net_len, sizeof(net_len)) &&
	       write_all(fd, json.bytes, json.length);
}

static id
load_absinthe_signer(void)
{
	static const char *kFrameworkPaths[] = {
		"/System/Library/PrivateFrameworks/AppleAccount.framework/AppleAccount",
		"/System/Library/PrivateFrameworks/AppleAccount.framework/Versions/A/AppleAccount",
	};
	for (size_t i = 0u; i < sizeof(kFrameworkPaths) / sizeof(kFrameworkPaths[0]); i++) {
		if (dlopen(kFrameworkPaths[i], RTLD_NOW | RTLD_GLOBAL) != NULL) {
			break;
		}
	}
	Class cls = NSClassFromString(@"AAAbsintheSigner");
	if (cls == Nil) {
		fprintf(stderr, "[nac-relay] ERROR: AAAbsintheSigner class unavailable\n");
		return nil;
	}
	SEL sharedSel = sel_registerName("sharedSigner");
	if ([cls respondsToSelector:sharedSel]) {
		id (*msgSendShared)(Class, SEL) = (id (*)(Class, SEL))objc_msgSend;
		id inst = msgSendShared(cls, sharedSel);
		if (inst != nil) {
			return inst;
		}
	}
	return [[cls alloc] init];
}

static NSData *
perform_nac_sign(id signer, NSData *body, NSError **errOut)
{
	if (errOut != NULL) {
		*errOut = nil;
	}
	if (signer == nil || body == nil || body.length == 0u || body.length > RW_NAC_MAX_BODY_BYTES) {
		return nil;
	}
	SEL signSel = sel_registerName("signatureForData:completion:");
	if (![signer respondsToSelector:signSel]) {
		fprintf(stderr, "[nac-relay] ERROR: signer missing signatureForData:completion:\n");
		return nil;
	}

	dispatch_semaphore_t sem = dispatch_semaphore_create(0);
	__block NSData *outSig = nil;
	__block NSError *outErr = nil;

	void (^completion)(NSData *, NSError *) = ^(NSData *sig, NSError *err) {
		if ([sig isKindOfClass:[NSData class]]) {
			outSig = [sig copy];
		}
		if ([err isKindOfClass:[NSError class]]) {
			outErr = [err copy];
		}
		dispatch_semaphore_signal(sem);
	};

	void (*msgSendSign)(id, SEL, NSData *, void (^)(NSData *, NSError *)) =
	    (void (*)(id, SEL, NSData *, void (^)(NSData *, NSError *)))objc_msgSend;
	msgSendSign(signer, signSel, body, completion);

	dispatch_time_t wait_until = dispatch_time(DISPATCH_TIME_NOW, RW_NAC_SIGN_TIMEOUT_SEC * NSEC_PER_SEC);
	if (dispatch_semaphore_wait(sem, wait_until) != 0) {
		if (errOut != NULL) {
			*errOut = [NSError errorWithDomain:@"RedwoodNACRelay" code:-1001 userInfo:nil];
		}
		return nil;
	}
	if (errOut != NULL) {
		*errOut = outErr;
	}
	if (outSig == nil || outSig.length == 0u || outSig.length > RW_NAC_MAX_SIG_BYTES) {
		return nil;
	}
	return outSig;
}

static void
handle_client(int cfd, id signer, NSString *expectedNonce)
{
	int one = 1;
	(void)setsockopt(cfd, SOL_SOCKET, SO_NOSIGPIPE, &one, sizeof(one));
	struct timeval tv = { 10, 0 };
	(void)setsockopt(cfd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
	(void)setsockopt(cfd, SOL_SOCKET, SO_SNDTIMEO, &tv, sizeof(tv));

	uint32_t reqLenNet = 0u;
	if (!read_all(cfd, &reqLenNet, sizeof(reqLenNet))) {
		return;
	}
	uint32_t reqLen = ntohl(reqLenNet);
	if (reqLen == 0u || reqLen > RW_NAC_MAX_FRAME_BYTES) {
		fprintf(stderr, "[nac-relay] reject frame len=%u\n", reqLen);
		return;
	}
	NSMutableData *wireReq = [NSMutableData dataWithLength:reqLen];
	if (wireReq == nil || !read_all(cfd, wireReq.mutableBytes, reqLen)) {
		return;
	}

	id parsed = [NSJSONSerialization JSONObjectWithData:wireReq options:0 error:nil];
	if (![parsed isKindOfClass:[NSDictionary class]]) {
		return;
	}
	NSDictionary *req = (NSDictionary *)parsed;
	NSString *op = [req[@"op"] isKindOfClass:[NSString class]] ? req[@"op"] : @"";
	NSString *nonce = [req[@"nonce"] isKindOfClass:[NSString class]] ? req[@"nonce"] : nil;
	NSNumber *reqId = [req[@"request"] isKindOfClass:[NSNumber class]] ? req[@"request"] : @(0);

	if (!ct_nonce_equal(nonce, expectedNonce)) {
		fprintf(stderr, "[nac-relay] reject op=%s req=%llu reason=bad_nonce\n",
		    op.UTF8String, reqId.unsignedLongLongValue);
		(void)send_json_frame(cfd, @{
			@"op": @"error",
			@"request": reqId,
			@"error": @"auth:bad_nonce",
		});
		return;
	}

	if ([op isEqualToString:@"hello"]) {
		(void)send_json_frame(cfd, @{
			@"op": @"ready",
			@"nonce": expectedNonce,
			@"ok": @YES,
			@"signer": @"AAAbsintheSigner",
		});
		fprintf(stderr, "[nac-relay] hello -> ready\n");
		return;
	}

	if (![op isEqualToString:@"nac-sign"]) {
		(void)send_json_frame(cfd, @{
			@"op": @"error",
			@"nonce": expectedNonce,
			@"request": reqId,
			@"error": @"proto:unknown_op",
		});
		return;
	}

	NSString *bodyB64 = [req[@"body"] isKindOfClass:[NSString class]] ? req[@"body"] : nil;
	NSData *bodyData = bodyB64 ? [[NSData alloc] initWithBase64EncodedString:bodyB64 options:0] : nil;
	if (bodyData == nil || bodyData.length == 0u || bodyData.length > RW_NAC_MAX_BODY_BYTES) {
		(void)send_json_frame(cfd, @{
			@"op": @"error",
			@"nonce": expectedNonce,
			@"request": reqId,
			@"error": @"proto:invalid_body",
		});
		return;
	}

	if ([req[@"sha256"] isKindOfClass:[NSString class]]) {
		NSString *wantSha = [(NSString *)req[@"sha256"] lowercaseString];
		NSString *gotSha = sha256_hex(bodyData);
		if (![wantSha isEqualToString:gotSha]) {
			fprintf(stderr, "[nac-relay] reject req=%llu reason=body_sha256_mismatch\n",
			    reqId.unsignedLongLongValue);
			(void)send_json_frame(cfd, @{
				@"op": @"error",
				@"nonce": expectedNonce,
				@"request": reqId,
				@"error": @"proto:sha256_mismatch",
			});
			return;
		}
	}

	struct timeval t0, t1;
	gettimeofday(&t0, NULL);
	NSError *signErr = nil;
	NSData *sig = perform_nac_sign(signer, bodyData, &signErr);
	gettimeofday(&t1, NULL);
	long elapsed_ms = (long)((t1.tv_sec - t0.tv_sec) * 1000L + (t1.tv_usec - t0.tv_usec) / 1000L);

	if (sig == nil) {
		const char *edom = (signErr && signErr.domain) ? signErr.domain.UTF8String : "none";
		long ecode = signErr ? (long)signErr.code : -1L;
		fprintf(stderr, "[nac-relay] req=%llu FAIL in=%luB elapsed=%ldms err=%s:%ld\n",
		    reqId.unsignedLongLongValue, (unsigned long)bodyData.length, elapsed_ms, edom, ecode);
		(void)send_json_frame(cfd, @{
			@"op": @"error",
			@"nonce": expectedNonce,
			@"request": reqId,
			@"error": [NSString stringWithFormat:@"%s:%ld", edom, ecode],
		});
		return;
	}

	NSString *sigB64 = [sig base64EncodedStringWithOptions:0];
	NSString *sigSha = sha256_hex(sig);
	bool sent = send_json_frame(cfd, @{
		@"op": @"nac-sign-reply",
		@"nonce": expectedNonce,
		@"request": reqId,
		@"signature": sigB64,
		@"sha256": sigSha,
	});
	fprintf(stderr, "[nac-relay] req=%llu OK in=%luB sig=%luB sha8=%.8s elapsed=%ldms sent=%d\n",
	    reqId.unsignedLongLongValue, (unsigned long)bodyData.length, (unsigned long)sig.length,
	    sigSha.UTF8String, elapsed_ms, sent ? 1 : 0);
}

static void
print_usage(const char *prog)
{
	fprintf(stderr,
	    "Usage: %s [--port <19836>] [--bind <127.0.0.1>] [--nonce <8..128_ascii>] [--self-test]\n"
	    "  Environment: RW_NAC_NONCE may also supply the shared nonce.\n",
	    prog);
}

int
main(int argc, char **argv)
{
	@autoreleasepool {
		const char *bind_host = "127.0.0.1";
		uint16_t port = RW_NAC_DEFAULT_PORT;
		const char *nonce_arg = getenv("RW_NAC_NONCE");
		bool self_test = false;

		for (int i = 1; i < argc; i++) {
			if (strcmp(argv[i], "--self-test") == 0) {
				self_test = true;
			} else if (strcmp(argv[i], "--port") == 0 && i + 1 < argc) {
				long p = strtol(argv[++i], NULL, 10);
				if (p <= 0 || p > 65535) {
					fprintf(stderr, "[nac-relay] invalid port\n");
					return 2;
				}
				port = (uint16_t)p;
			} else if (strcmp(argv[i], "--bind") == 0 && i + 1 < argc) {
				bind_host = argv[++i];
			} else if (strcmp(argv[i], "--nonce") == 0 && i + 1 < argc) {
				nonce_arg = argv[++i];
			} else if (strcmp(argv[i], "-h") == 0 || strcmp(argv[i], "--help") == 0) {
				print_usage(argv[0]);
				return 0;
			} else {
				print_usage(argv[0]);
				return 2;
			}
		}

		id signer = load_absinthe_signer();
		if (signer == nil) {
			return 1;
		}

		if (self_test) {
			static const char kProbe[] = "redwood-nac-selftest-synthetic-payload";
			NSData *probe = [NSData dataWithBytes:kProbe length:sizeof(kProbe) - 1u];
			struct timeval t0, t1;
			gettimeofday(&t0, NULL);
			NSError *err = nil;
			NSData *sig = perform_nac_sign(signer, probe, &err);
			gettimeofday(&t1, NULL);
			long ms = (long)((t1.tv_sec - t0.tv_sec) * 1000L + (t1.tv_usec - t0.tv_usec) / 1000L);
			if (sig == nil) {
				const char *edom = (err && err.domain) ? err.domain.UTF8String : "none";
				long ecode = err ? (long)err.code : -1L;
				fprintf(stderr, "[nac-relay] SELF_TEST=FAIL elapsed=%ldms err=%s:%ld\n", ms, edom, ecode);
				return 1;
			}
			NSString *sha = sha256_hex(sig);
			printf("NAC_RELAY_SELF_TEST=PASS sig_bytes=%lu sha256_8=%.8s elapsed_ms=%ld\n",
			    (unsigned long)sig.length, sha.UTF8String, ms);
			return 0;
		}

		NSString *expectedNonce = nil;
		if (nonce_arg != NULL && nonce_arg[0] != '\0') {
			if (!is_valid_nonce(nonce_arg)) {
				fprintf(stderr, "[nac-relay] invalid nonce (expected 8..128 safe ASCII chars)\n");
				return 2;
			}
			expectedNonce = [NSString stringWithUTF8String:nonce_arg];
		} else {
			expectedNonce = generate_random_nonce();
			if (expectedNonce == nil) {
				fprintf(stderr, "[nac-relay] failed to generate random nonce\n");
				return 1;
			}
			fprintf(stderr,
			    "[nac-relay] generated ephemeral nonce (keep private; copy to /private/var/db/unixnu-auth/nac_signer.conf):\n"
			    "  endpoint=127.0.0.1:%u\n"
			    "  nonce=%s\n"
			    "  diag=1\n",
			    (unsigned)port, expectedNonce.UTF8String);
		}

		signal(SIGINT, on_signal);
		signal(SIGTERM, on_signal);
		signal(SIGPIPE, SIG_IGN);

		int lfd = socket(AF_INET, SOCK_STREAM, 0);
		if (lfd < 0) {
			perror("socket");
			return 1;
		}
		int reuse = 1;
		(void)setsockopt(lfd, SOL_SOCKET, SO_REUSEADDR, &reuse, sizeof(reuse));

		struct sockaddr_in addr;
		memset(&addr, 0, sizeof(addr));
		addr.sin_len = sizeof(addr);
		addr.sin_family = AF_INET;
		addr.sin_port = htons(port);
		if (inet_pton(AF_INET, bind_host, &addr.sin_addr) != 1) {
			fprintf(stderr, "[nac-relay] invalid IPv4 bind address: %s\n", bind_host);
			close(lfd);
			return 2;
		}
		if (bind(lfd, (struct sockaddr *)&addr, sizeof(addr)) != 0) {
			perror("bind");
			close(lfd);
			return 1;
		}
		if (listen(lfd, 16) != 0) {
			perror("listen");
			close(lfd);
			return 1;
		}

		fprintf(stderr, "[nac-relay] listening on %s:%u (AAAbsintheSigner ready, Ctrl-C to stop)\n",
		    bind_host, (unsigned)port);

		while (!g_stop) {
			struct sockaddr_in peer;
			socklen_t plen = sizeof(peer);
			int cfd = accept(lfd, (struct sockaddr *)&peer, &plen);
			if (cfd < 0) {
				if (errno == EINTR) continue;
				break;
			}
			@autoreleasepool {
				handle_client(cfd, signer, expectedNonce);
			}
			close(cfd);
		}
		close(lfd);
		fprintf(stderr, "[nac-relay] stopped cleanly\n");
		return 0;
	}
}
