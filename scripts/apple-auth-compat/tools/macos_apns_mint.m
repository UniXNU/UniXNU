/*
 * macos_apns_mint.m -- Clean-room isolated macOS APNs Push Identity minter.
 *
 * Designed for SIP-disabled macOS (VM or physical Mac, x86_64 or arm64) to mint
 * a dedicated, extractable APNs client identity (Apple-signed X.509 certificate
 * + matching RSA-1024 private key) for a non-SEP iOS device (e.g., UniXNU /
 * NX789J) WITHOUT touching or weakening the host macOS `/Library/Keychains/apsd.keychain`
 * or disturbing the running macOS `apsd` daemon.
 *
 * How it works:
 *   1. Loaded via `DYLD_INSERT_LIBRARIES` into an ad-hoc-signed private copy of
 *      `/System/Library/PrivateFrameworks/ApplePushService.framework/apsd` (never
 *      runs `apsd`'s `main()` and exits via `_exit()` inside the constructor).
 *   2. Creates a private ephemeral CSSM keychain (`RW_APNS_MINT_KC_PATH`) with
 *      a random 128-bit passphrase and redirects `APSCertificateStorage` /
 *      `APSCertificateProvisioner` keychain access exclusively to it.
 *   3. Swizzles `createUserKeyPair:...` solely to include `CSSM_KEYATTR_EXTRACTABLE`
 *      on the freshly generated RSA-1024 keypair inside the ephemeral keychain.
 *   4. Invokes `-[APSCertificateProvisioner generateClientIdentity]`, which uses
 *      macOS `apsd`'s built-in FairPlay activation signer and `albert.apple.com`
 *      to mint a brand-new Push certificate for that fresh RSA-1024 keypair.
 *   5. Captures `cert.raw` (`0644`) and exports the freshly generated private key
 *      to `priv.raw` (`0600`) inside `RW_APNS_MINT_OUT_DIR`, deletes the ephemeral
 *      keychain, securely zeroes sensitive stack buffers, and calls `_exit()`.
 *
 * Security invariants:
 *   - Zero hardcoded certificates, keys, serial numbers, passphrases, or tokens.
 *   - Never touches `/Library/Keychains/apsd.keychain` or system preferences.
 *   - Never prints raw private keys, certificates, Common Names, or serials.
 */
#import <Foundation/Foundation.h>
#import <Security/Security.h>

#include <fcntl.h>
#include <objc/message.h>
#include <objc/runtime.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wdeprecated-declarations"

static SecKeychainRef g_tmp_kc = NULL;
static SecKeyRef g_priv_key = NULL;
static SecKeyRef g_pub_key = NULL;
static NSData *g_cert_data = nil;
static volatile int g_done = 0;

static void (*orig_did_resp)(id, SEL, id, id) = NULL;
static void (*orig_did_fail)(id, SEL, id, id) = NULL;

static void
rw_mint_secure_zero(void *buf, size_t len)
{
	volatile unsigned char *p = (volatile unsigned char *)buf;
	for (size_t i = 0u; i < len; i++) {
		p[i] = 0u;
	}
}

@interface RwApnsMintDelegate : NSObject
@end

@implementation RwApnsMintDelegate
- (void)_setProvisionerStatus:(id)status
{
	fprintf(stderr, "[apns-mint] status: %s\n",
	    status != nil ? [[status description] UTF8String] : "(nil)");
}

- (void)gotClientIdentity
{
	fprintf(stderr, "[apns-mint] delegate: gotClientIdentity\n");
	if (g_done == 0) {
		g_done = 1;
	}
}

- (void)gotError
{
	fprintf(stderr, "[apns-mint] delegate: gotError\n");
	if (g_done == 0) {
		g_done = -1;
	}
}
@end

static SecKeychainRef
hook_get_keychain(id self, SEL _cmd)
{
	(void)self;
	(void)_cmd;
	return g_tmp_kc;
}

static SecKeychainRef
hook_unlock_copy_keychain(id self, SEL _cmd)
{
	(void)self;
	(void)_cmd;
	return g_tmp_kc != NULL ? (SecKeychainRef)CFRetain(g_tmp_kc) : NULL;
}

static OSStatus
hook_create_keypair(
    id self,
    SEL _cmd,
    SecKeyRef *pubOut,
    SecKeyRef *privOut,
    SecKeychainRef kc,
    uint32_t alg,
    int32_t keySize,
    id userName,
    SecAccessRef accessRef)
{
	(void)self;
	(void)_cmd;
	(void)kc;
	(void)userName;
	(void)accessRef;
	uint32_t pubAttr = CSSM_KEYATTR_PERMANENT | CSSM_KEYATTR_EXTRACTABLE | CSSM_KEYATTR_RETURN_REF;
	uint32_t privAttr = CSSM_KEYATTR_PERMANENT | CSSM_KEYATTR_EXTRACTABLE | CSSM_KEYATTR_RETURN_REF;
	SecKeyRef pub = NULL;
	SecKeyRef priv = NULL;
	OSStatus st = SecKeyCreatePair(
	    g_tmp_kc,
	    (CSSM_ALGORITHMS)(alg != 0u ? alg : CSSM_ALGID_RSA),
	    (uint32)(keySize > 0 ? keySize : 1024),
	    0,
	    CSSM_KEYUSE_ANY, pubAttr,
	    CSSM_KEYUSE_ANY, privAttr,
	    NULL,
	    &pub, &priv);
	fprintf(stderr,
	    "[apns-mint] SecKeyCreatePair(alg=%u size=%d extractable=1) -> st=%d pub=%d priv=%d\n",
	    alg, keySize, (int)st, pub != NULL, priv != NULL);
	if (st == errSecSuccess && priv != NULL) {
		if (g_priv_key != NULL) {
			CFRelease(g_priv_key);
		}
		if (g_pub_key != NULL) {
			CFRelease(g_pub_key);
		}
		g_priv_key = (SecKeyRef)CFRetain(priv);
		g_pub_key = pub != NULL ? (SecKeyRef)CFRetain(pub) : NULL;
	}
	if (pubOut != NULL) {
		*pubOut = pub;
	}
	if (privOut != NULL) {
		*privOut = priv;
	}
	return st;
}

static void
hook_import_cert_data(id self, SEL _cmd, NSData *certData)
{
	(void)self;
	(void)_cmd;
	fprintf(stderr, "[apns-mint] importCertificateData: len=%lu\n",
	    (unsigned long)(certData != nil ? certData.length : 0u));
	if (certData != nil && certData.length > 0u) {
		g_cert_data = [certData copy];
		g_done = 1;
	}
}

static void
hook_noop_1(id self, SEL _cmd, id a)
{
	(void)self;
	(void)_cmd;
	(void)a;
}

static void
hook_noop_2(id self, SEL _cmd, id a, void *b)
{
	(void)self;
	(void)_cmd;
	(void)a;
	(void)b;
}

static void
hook_did_resp(id self, SEL _cmd, id conn, id resp)
{
	if ([resp isKindOfClass:[NSHTTPURLResponse class]]) {
		fprintf(stderr, "[apns-mint] Albert HTTP status=%ld\n",
		    (long)[(NSHTTPURLResponse *)resp statusCode]);
	}
	if (orig_did_resp != NULL) {
		orig_did_resp(self, _cmd, conn, resp);
	}
}

static void
hook_did_fail(id self, SEL _cmd, id conn, NSError *err)
{
	fprintf(stderr, "[apns-mint] Albert connection failed: domain=%s code=%ld\n",
	    err != nil ? err.domain.UTF8String : "nil",
	    err != nil ? (long)err.code : 0L);
	if (orig_did_fail != NULL) {
		orig_did_fail(self, _cmd, conn, err);
	}
	if (g_done == 0) {
		g_done = -1;
	}
}

static void
rw_mint_swizzle(const char *clsName, const char *selName, BOOL isClass, IMP repl, IMP *origOut)
{
	Class c = objc_getClass(clsName);
	if (c == Nil) {
		return;
	}
	if (isClass) {
		c = object_getClass((id)c);
	}
	SEL s = sel_registerName(selName);
	Method m = class_getInstanceMethod(c, s);
	if (m == NULL) {
		return;
	}
	IMP prev = method_setImplementation(m, repl);
	if (origOut != NULL) {
		*origOut = prev;
	}
}

static BOOL
rw_mint_write_file(const char *path, const void *bytes, size_t len, mode_t mode)
{
	int fd = open(path, O_WRONLY | O_CREAT | O_TRUNC | O_NOFOLLOW | O_CLOEXEC, mode);
	if (fd < 0) {
		return NO;
	}
	size_t off = 0u;
	while (off < len) {
		ssize_t w = write(fd, (const uint8_t *)bytes + off, len - off);
		if (w <= 0) {
			close(fd);
			return NO;
		}
		off += (size_t)w;
	}
	close(fd);
	return YES;
}

__attribute__((constructor))
static void
rw_apns_mint_entry(void)
{
	@autoreleasepool {
		const char *outDir = getenv("RW_APNS_MINT_OUT_DIR");
		const char *kcPath = getenv("RW_APNS_MINT_KC_PATH");
		const char *timeoutEnv = getenv("RW_APNS_MINT_TIMEOUT_SEC");
		if (outDir == NULL || outDir[0] == '\0' || kcPath == NULL || kcPath[0] == '\0') {
			fprintf(stderr, "[apns-mint] ERROR: RW_APNS_MINT_OUT_DIR and RW_APNS_MINT_KC_PATH are required\n");
			_exit(2);
		}
		if (objc_getClass("APSCertificateProvisioner") == Nil) {
			fprintf(stderr, "[apns-mint] ERROR: APSCertificateProvisioner class unavailable\n");
			_exit(2);
		}

		double timeoutSec = 30.0;
		if (timeoutEnv != NULL && timeoutEnv[0] != '\0') {
			double parsed = strtod(timeoutEnv, NULL);
			if (parsed >= 5.0 && parsed <= 120.0) {
				timeoutSec = parsed;
			}
		}

		unlink(kcPath);
		uint8_t randPass[16];
		if (SecRandomCopyBytes(kSecRandomDefault, sizeof(randPass), randPass) != errSecSuccess) {
			fprintf(stderr, "[apns-mint] ERROR: SecRandomCopyBytes failed\n");
			_exit(3);
		}
		char passHex[33];
		static const char lut[] = "0123456789abcdef";
		for (int i = 0; i < 16; i++) {
			passHex[i * 2] = lut[(randPass[i] >> 4) & 0xFu];
			passHex[i * 2 + 1] = lut[randPass[i] & 0xFu];
		}
		passHex[32] = '\0';

		OSStatus kst = SecKeychainCreate(kcPath, 32, passHex, false, NULL, &g_tmp_kc);
		if (kst != errSecSuccess || g_tmp_kc == NULL) {
			rw_mint_secure_zero(randPass, sizeof(randPass));
			rw_mint_secure_zero(passHex, sizeof(passHex));
			fprintf(stderr, "[apns-mint] ERROR: SecKeychainCreate failed (st=%d)\n", (int)kst);
			_exit(3);
		}
		SecKeychainSetUserInteractionAllowed(false);
		SecKeychainUnlock(g_tmp_kc, 32, passHex, true);
		rw_mint_secure_zero(randPass, sizeof(randPass));
		rw_mint_secure_zero(passHex, sizeof(passHex));

		rw_mint_swizzle("APSCertificateStorage", "getKeychain", YES, (IMP)hook_get_keychain, NULL);
		rw_mint_swizzle("APSCertificateStorage", "unlockAndCopyKeychain", YES, (IMP)hook_unlock_copy_keychain, NULL);
		rw_mint_swizzle("APSCertificateProvisioner", "getKeychain", NO, (IMP)hook_get_keychain, NULL);
		rw_mint_swizzle("APSCertificateProvisioner",
		    "createUserKeyPair:privKey:keychain:algorithm:size:userName:accessRef:",
		    NO, (IMP)hook_create_keypair, NULL);
		rw_mint_swizzle("APSCertificateProvisioner", "importCertificateData:", NO, (IMP)hook_import_cert_data, NULL);
		rw_mint_swizzle("APSCertificateProvisioner", "importActivationRecord:", NO, (IMP)hook_noop_1, NULL);
		rw_mint_swizzle("APSCertificateProvisioner", "renameCertKeys:certificate:", NO, (IMP)hook_noop_2, NULL);
		rw_mint_swizzle("APSCertificateProvisioner", "connection:didReceiveResponse:",
		    NO, (IMP)hook_did_resp, (IMP *)&orig_did_resp);
		rw_mint_swizzle("APSCertificateProvisioner", "connection:didFailWithError:",
		    NO, (IMP)hook_did_fail, (IMP *)&orig_did_fail);

		RwApnsMintDelegate *del = [[RwApnsMintDelegate alloc] init];
		Class provCls = objc_getClass("APSCertificateProvisioner");
		id prov = ((id (*)(id, SEL, id))objc_msgSend)([provCls alloc],
		    sel_registerName("initWithDelegate:"), del);
		fprintf(stderr, "[apns-mint] Requesting fresh APNs identity via APSCertificateProvisioner...\n");
		((void (*)(id, SEL))objc_msgSend)(prov, sel_registerName("generateClientIdentity"));

		NSDate *deadline = [NSDate dateWithTimeIntervalSinceNow:timeoutSec];
		while (g_done == 0 && [[NSDate date] compare:deadline] == NSOrderedAscending) {
			[[NSRunLoop currentRunLoop] runMode:NSDefaultRunLoopMode
			                         beforeDate:[NSDate dateWithTimeIntervalSinceNow:0.2]];
		}

		int rc = 1;
		if (g_cert_data != nil && g_cert_data.length > 0u && g_priv_key != NULL) {
			CFDataRef privData = NULL;
			OSStatus est = SecItemExport(g_priv_key, kSecFormatOpenSSL, kSecItemPemArmour, NULL, &privData);
			fprintf(stderr, "[apns-mint] SecItemExport(OpenSSL/PEM) -> st=%d len=%ld\n",
			    (int)est, privData != NULL ? (long)CFDataGetLength(privData) : 0L);
			if (est != errSecSuccess || privData == NULL) {
				CFErrorRef cerr = NULL;
				privData = SecKeyCopyExternalRepresentation(g_priv_key, &cerr);
				fprintf(stderr, "[apns-mint] SecKeyCopyExternalRepresentation -> ok=%d len=%ld\n",
				    privData != NULL, privData != NULL ? (long)CFDataGetLength(privData) : 0L);
				if (cerr != NULL) {
					CFRelease(cerr);
				}
			}
			if (privData != NULL && CFDataGetLength(privData) > 0) {
				char certPath[1024];
				char privPath[1024];
				snprintf(certPath, sizeof(certPath), "%s/cert.raw", outDir);
				snprintf(privPath, sizeof(privPath), "%s/priv.raw", outDir);
				BOOL ok1 = rw_mint_write_file(certPath, g_cert_data.bytes, g_cert_data.length, 0644);
				BOOL ok2 = rw_mint_write_file(privPath, CFDataGetBytePtr(privData),
				    (size_t)CFDataGetLength(privData), 0600);
				if (ok1 && ok2) {
					fprintf(stderr, "[apns-mint] SUCCESS wrote cert.raw (%lu B) & priv.raw (%ld B)\n",
					    (unsigned long)g_cert_data.length, (long)CFDataGetLength(privData));
					rc = 0;
				}
			}
			if (privData != NULL) {
				CFRelease(privData);
			}
		} else {
			fprintf(stderr, "[apns-mint] FAILED done=%d has_cert=%d has_priv=%d\n",
			    g_done, g_cert_data != nil, g_priv_key != NULL);
		}

		if (g_tmp_kc != NULL) {
			SecKeychainDelete(g_tmp_kc);
			CFRelease(g_tmp_kc);
			g_tmp_kc = NULL;
		}
		unlink(kcPath);
		_exit(rc);
	}
}

#pragma clang diagnostic pop
