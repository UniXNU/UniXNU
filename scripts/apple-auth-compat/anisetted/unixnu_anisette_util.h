/*
 * Adapted from nx789j-hakios-ios26 (userland/redwood_anisette_util.h) for UniXNU.
 */
/*
 * redwood_anisette_util.h -- Pure-C11 helpers for opt-in Anisette-v3 HTTP relay
 * configuration (URL validation and routingInfo parsing).
 *
 * Shared by userland/inject_store26.m, userland/redwood_bio_ctl.c, and host ASan+UBSan tests.
 */
#ifndef UNIXNU_ANISETTE_UTIL_H
#define UNIXNU_ANISETTE_UTIL_H

#include <errno.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#ifndef _WIN32
#include <fcntl.h>
#include <sys/stat.h>
#include <unistd.h>
#endif

#define RW_ANISETTE_URL_PATH          "/private/var/db/unixnu-auth/anisette_url.txt"
#define RW_ANISETTE_DEFAULT_RINFO     17106176ULL
#define RW_AUTH_NATIVE_MODE_PATH      "/private/var/db/unixnu-auth/auth_native_mode.txt"
#define RW_AUTH_NATIVE_MODE_MAX_BYTES 64
#define RW_AUTH_NATIVE_ITUNES_UA_STR  "iTunes/12.13 (Macintosh; OS X 14.5)"

typedef enum {
	RW_AUTH_NATIVE_OFF       = 0,
	RW_AUTH_NATIVE_FAST      = 1,
	RW_AUTH_NATIVE_ITUNES_UA = 2,
} rw_auth_native_mode_t;

static inline bool
rw_anisette_sanitize_url(const char *raw, char *out, size_t cap)
{
	if (out != NULL && cap > 0u) out[0] = '\0';
	if (raw == NULL || out == NULL || cap < 16u) return false;

	const char *s = raw;
	while (*s == ' ' || *s == '\t' || *s == '\r' || *s == '\n') s++;
	if (*s == '\0' || *s == '#') return false;

	size_t len = 0u;
	while (s[len] != '\0' && s[len] != '\r' && s[len] != '\n') len++;
	while (len > 0u && (s[len - 1u] == ' ' || s[len - 1u] == '\t')) len--;
	if (len == 0u || len >= cap) return false;

	if (len == 3u && (s[0] == 'o' || s[0] == 'O') &&
	    (s[1] == 'f' || s[1] == 'F') && (s[2] == 'f' || s[2] == 'F')) {
		return false;
	}

	bool is_http = (len >= 10u && strncmp(s, "http://", 7u) == 0);
	bool is_https = (len >= 11u && strncmp(s, "https://", 8u) == 0);
	if (!is_http && !is_https) return false;

	size_t host_off = is_https ? 8u : 7u;
	if (host_off >= len || s[host_off] == '/' || s[host_off] == ' ') return false;

	for (size_t i = 0u; i < len; i++) {
		unsigned char ch = (unsigned char)s[i];
		if (ch <= 0x20u || ch >= 0x7fu) return false;
	}

	memcpy(out, s, len);
	out[len] = '\0';
	return true;
}

static inline uint64_t
rw_anisette_parse_rinfo(const char *s)
{
	if (s == NULL || *s == '\0') return RW_ANISETTE_DEFAULT_RINFO;
	while (*s == ' ' || *s == '\t') s++;
	if (*s < '0' || *s > '9') return RW_ANISETTE_DEFAULT_RINFO;
	uint64_t val = 0ULL;
	while (*s >= '0' && *s <= '9') {
		uint64_t d = (uint64_t)(*s - '0');
		if (val > (UINT64_MAX - d) / 10ULL) return RW_ANISETTE_DEFAULT_RINFO;
		val = val * 10ULL + d;
		s++;
	}
	return val > 0ULL ? val : RW_ANISETTE_DEFAULT_RINFO;
}

/* Parse http://<host>[:<port>][/<path>] for direct POSIX TCP probing (https:// returns false). */
static inline bool
rw_anisette_parse_http_endpoint(const char *url, char *host_out, size_t host_cap,
    uint16_t *port_out, char *path_out, size_t path_cap)
{
	if (host_out != NULL && host_cap > 0u) host_out[0] = '\0';
	if (path_out != NULL && path_cap > 0u) path_out[0] = '\0';
	if (port_out != NULL) *port_out = 0u;
	if (url == NULL || host_out == NULL || host_cap < 4u || port_out == NULL ||
	    path_out == NULL || path_cap < 2u) {
		return false;
	}
	if (strncmp(url, "http://", 7u) != 0) return false;
	const char *p = url + 7u;
	if (*p == '\0' || *p == '/' || *p == ':' || *p == '[') return false;

	const char *slash = strchr(p, '/');
	const char *auth_end = slash != NULL ? slash : (p + strlen(p));
	const char *colon = NULL;
	for (const char *c = p; c < auth_end; c++) {
		unsigned char ch = (unsigned char)*c;
		if (ch <= 0x20u || ch >= 0x7fu || ch == '@') return false;
		if (*c == ':') {
			if (colon != NULL) return false;
			colon = c;
		}
	}

	const char *host_end = colon != NULL ? colon : auth_end;
	size_t hlen = (size_t)(host_end - p);
	if (hlen == 0u || hlen >= host_cap) return false;

	uint32_t port = 80u;
	if (colon != NULL) {
		const char *pp = colon + 1u;
		if (pp >= auth_end) return false;
		port = 0u;
		for (; pp < auth_end; pp++) {
			if (*pp < '0' || *pp > '9') return false;
			port = port * 10u + (uint32_t)(*pp - '0');
			if (port > 65535u) return false;
		}
		if (port == 0u) return false;
	}

	const char *path = slash != NULL ? slash : "/";
	size_t plen = strlen(path);
	if (plen == 0u || plen >= path_cap) return false;
	for (size_t i = 0u; i < plen; i++) {
		unsigned char ch = (unsigned char)path[i];
		if (ch <= 0x20u || ch >= 0x7fu) return false;
	}

	memcpy(host_out, p, hlen);
	host_out[hlen] = '\0';
	*port_out = (uint16_t)port;
	memcpy(path_out, path, plen + 1u);
	return true;
}

static inline bool
rw_anisette_find_json_value(const char *body, size_t body_len, const char *key,
    char *val_out, size_t val_cap)
{
	if (val_out != NULL && val_cap > 0u) val_out[0] = '\0';
	if (body == NULL || body_len == 0u || key == NULL || key[0] == '\0') return false;
	size_t klen = strlen(key);
	if (klen + 3u >= body_len) return false;

	for (size_t i = 0u; i + klen + 2u < body_len; i++) {
		if (body[i] != '"') continue;
		if (memcmp(body + i + 1u, key, klen) != 0) continue;
		if (body[i + 1u + klen] != '"') continue;

		size_t pos = i + 2u + klen;
		while (pos < body_len && (body[pos] == ' ' || body[pos] == '\t' || body[pos] == '\r' || body[pos] == '\n')) pos++;
		if (pos >= body_len || body[pos] != ':') continue;
		pos++;
		while (pos < body_len && (body[pos] == ' ' || body[pos] == '\t' || body[pos] == '\r' || body[pos] == '\n')) pos++;
		if (pos >= body_len) return false;

		if (body[pos] == '"') {
			pos++;
			size_t start = pos;
			while (pos < body_len && body[pos] != '"') {
				if (body[pos] == '\\' && pos + 1u < body_len) pos += 2u;
				else pos++;
			}
			if (pos >= body_len || pos == start) return false;
			size_t vlen = pos - start;
			if (val_out != NULL && val_cap > 1u) {
				size_t cp = vlen < val_cap - 1u ? vlen : val_cap - 1u;
				memcpy(val_out, body + start, cp);
				val_out[cp] = '\0';
			}
			return true;
		}
		if (body[pos] >= '0' && body[pos] <= '9') {
			size_t start = pos;
			while (pos < body_len && body[pos] >= '0' && body[pos] <= '9') pos++;
			size_t vlen = pos - start;
			if (val_out != NULL && val_cap > 1u) {
				size_t cp = vlen < val_cap - 1u ? vlen : val_cap - 1u;
				memcpy(val_out, body + start, cp);
				val_out[cp] = '\0';
			}
			return true;
		}
		return false;
	}
	return false;
}

static inline bool
rw_anisette_check_json_body(const char *body, size_t body_len,
    bool *has_mid_out, bool *has_otp_out, bool *has_lu_out, uint64_t *rinfo_out)
{
	char tmp[64];
	bool mid = rw_anisette_find_json_value(body, body_len, "X-Apple-I-MD-M", tmp, sizeof(tmp));
	bool otp = rw_anisette_find_json_value(body, body_len, "X-Apple-I-MD", tmp, sizeof(tmp));
	bool lu = rw_anisette_find_json_value(body, body_len, "X-Apple-I-MD-LU", tmp, sizeof(tmp));
	uint64_t rinfo = RW_ANISETTE_DEFAULT_RINFO;
	if (rw_anisette_find_json_value(body, body_len, "X-Apple-I-MD-RINFO", tmp, sizeof(tmp))) {
		rinfo = rw_anisette_parse_rinfo(tmp);
	}
	if (has_mid_out != NULL) *has_mid_out = mid;
	if (has_otp_out != NULL) *has_otp_out = otp;
	if (has_lu_out != NULL) *has_lu_out = lu;
	if (rinfo_out != NULL) *rinfo_out = rinfo;
	return mid && otp;
}

static inline bool
rw_anisette_is_loopback_url(const char *url)
{
	if (url == NULL) return false;
	return (strncmp(url, "http://127.0.0.1:", 17u) == 0 ||
	        strncmp(url, "http://localhost:", 17u) == 0);
}

static inline bool
rw_anisette_parse_u64_strict(const char *s, uint64_t *out)
{
	if (out != NULL) *out = 0ULL;
	if (s == NULL || *s < '0' || *s > '9') return false;
	uint64_t val = 0ULL;
	while (*s >= '0' && *s <= '9') {
		uint64_t d = (uint64_t)(*s - '0');
		if (val > (UINT64_MAX - d) / 10ULL) return false;
		val = val * 10ULL + d;
		s++;
	}
	if (*s != '\0' || val == 0ULL) return false;
	if (out != NULL) *out = val;
	return true;
}

static inline bool
rw_anisette_check_store_json_body(const char *body, size_t body_len,
    bool *has_amd_m_out, bool *has_amd_out)
{
	char tmp[96];
	bool mid = rw_anisette_find_json_value(body, body_len, "X-Apple-AMD-M", tmp, sizeof(tmp));
	bool otp = rw_anisette_find_json_value(body, body_len, "X-Apple-AMD", tmp, sizeof(tmp));
	if (has_amd_m_out != NULL) *has_amd_m_out = mid;
	if (has_amd_out != NULL) *has_amd_out = otp;
	return mid && otp;
}

static inline bool
rw_anisette_check_kbsync_json_body(const char *body, size_t body_len,
    bool *has_kbsync_out, uint64_t *bytes_out)
{
	char kb[384], bstr[32];
	bool has_kb = rw_anisette_find_json_value(body, body_len, "kbsync", kb, sizeof(kb)) && strlen(kb) >= 64u;
	uint64_t nbytes = 0ULL;
	if (rw_anisette_find_json_value(body, body_len, "bytes", bstr, sizeof(bstr))) {
		(void)rw_anisette_parse_u64_strict(bstr, &nbytes);
	}
	if (has_kbsync_out != NULL) *has_kbsync_out = has_kb;
	if (bytes_out != NULL) *bytes_out = nbytes;
	return has_kb && nbytes >= 64ULL;
}

static inline int
rw_ascii_tolower(int c)
{
	return (c >= 'A' && c <= 'Z') ? (c + ('a' - 'A')) : c;
}

static inline bool
rw_ascii_streq_ci(const char *a, const char *b)
{
	if (a == NULL || b == NULL) return false;
	while (*a != '\0' && *b != '\0') {
		if (rw_ascii_tolower((unsigned char)*a) != rw_ascii_tolower((unsigned char)*b)) {
			return false;
		}
		a++;
		b++;
	}
	return *a == '\0' && *b == '\0';
}

/* Parse auth_native_mode.txt content into explicit mode; unrecognized/malformed text fails closed to OFF. */
static inline rw_auth_native_mode_t
rw_auth_native_parse_mode(const char *raw, size_t len)
{
	char tok[24];
	size_t i = 0u, n = 0u;

	if (raw == NULL || len == 0u) return RW_AUTH_NATIVE_OFF;
	while (i < len && (raw[i] == ' ' || raw[i] == '\t' || raw[i] == '\r' || raw[i] == '\n')) {
		i++;
	}
	if (i >= len || raw[i] == '#') return RW_AUTH_NATIVE_OFF;
	while (i < len && raw[i] != ' ' && raw[i] != '\t' && raw[i] != '\r' && raw[i] != '\n' && raw[i] != '\0') {
		if (n + 1u >= sizeof(tok)) return RW_AUTH_NATIVE_OFF;
		tok[n++] = raw[i++];
	}
	tok[n] = '\0';
	if (rw_ascii_streq_ci(tok, "fast")) return RW_AUTH_NATIVE_FAST;
	if (rw_ascii_streq_ci(tok, "itunes-ua")) return RW_AUTH_NATIVE_ITUNES_UA;
	return RW_AUTH_NATIVE_OFF;
}

static inline rw_auth_native_mode_t
rw_auth_native_should_rewrite(
    bool is_accountsd,
    bool anisette_enabled,
    rw_auth_native_mode_t mode,
    const char *http_method,
    const char *host,
    const char *path)
{
	if (!is_accountsd || !anisette_enabled) return RW_AUTH_NATIVE_OFF;
	if (mode != RW_AUTH_NATIVE_FAST && mode != RW_AUTH_NATIVE_ITUNES_UA) return RW_AUTH_NATIVE_OFF;
	if (!rw_ascii_streq_ci(http_method, "POST")) return RW_AUTH_NATIVE_OFF;
	if (!rw_ascii_streq_ci(host, "auth.itunes.apple.com")) return RW_AUTH_NATIVE_OFF;
	if (path == NULL || strcmp(path, "/auth/v1/native") != 0) return RW_AUTH_NATIVE_OFF;
	return mode;
}

#ifndef _WIN32
static inline bool
rw_auth_native_validate_stat(mode_t mode, uid_t uid, off_t size, uid_t expected_uid)
{
	if (!S_ISREG(mode)) return false;
	if (uid != expected_uid) return false;
	if ((mode & (mode_t)0022) != 0) return false;
	if (size <= 0 || size > (off_t)RW_AUTH_NATIVE_MODE_MAX_BYTES) return false;
	return true;
}

/*
 * Read auth_native_mode.txt with C1 security invariants:
 * - Missing file (ENOENT) -> default RW_AUTH_NATIVE_FAST (caller still gates on anisette_url active).
 * - Symlink (ELOOP), non-root, group/world-writable, FIFO, directory, oversized (>64 B), or I/O error
 *   -> fail-closed RW_AUTH_NATIVE_OFF.
 */
static inline rw_auth_native_mode_t
rw_auth_native_read_mode_uid(const char *path, uid_t expected_uid)
{
	char buf[RW_AUTH_NATIVE_MODE_MAX_BYTES + 1];
	struct stat st;
	int fd;
	size_t total = 0u;

	if (path == NULL || path[0] == '\0') return RW_AUTH_NATIVE_OFF;
	do {
		fd = open(path, O_RDONLY | O_NOFOLLOW | O_NONBLOCK);
	} while (fd < 0 && errno == EINTR);
	if (fd < 0) {
		return (errno == ENOENT) ? RW_AUTH_NATIVE_FAST : RW_AUTH_NATIVE_OFF;
	}
	if (fstat(fd, &st) != 0 ||
	    !rw_auth_native_validate_stat(st.st_mode, st.st_uid, st.st_size, expected_uid)) {
		close(fd);
		return RW_AUTH_NATIVE_OFF;
	}
	while (total < (size_t)RW_AUTH_NATIVE_MODE_MAX_BYTES) {
		ssize_t r = read(fd, buf + total, (size_t)RW_AUTH_NATIVE_MODE_MAX_BYTES - total);
		if (r < 0) {
			if (errno == EINTR) continue;
			close(fd);
			return RW_AUTH_NATIVE_OFF;
		}
		if (r == 0) break;
		total += (size_t)r;
	}
	close(fd);
	if (total == 0u) return RW_AUTH_NATIVE_OFF;
	buf[total] = '\0';
	return rw_auth_native_parse_mode(buf, total);
}
#endif /* !_WIN32 */

#endif /* UNIXNU_ANISETTE_UTIL_H */
