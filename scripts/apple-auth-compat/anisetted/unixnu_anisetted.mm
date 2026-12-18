/*
 * unixnu_anisetted.mm -- UniXNU native on-device loopback Anisette HTTP daemon.
 * Adapted from nx789j-hakios-ios26 (userland/redwood_anisetted.mm).
 */
/*
 * unixnu_anisetted.mm -- UniXNU native on-device loopback Anisette HTTP daemon.
 *
 * Uses clean-room MIT apple-auth (C++20 ADI provisioning/OTP) + MbedTLS crypto,
 * zero proprietary Apple binaries, zero CPU emulation, zero external PC/server.
 *
 * Design & Safety Guarantees:
 *   - Binds STRICTLY to 127.0.0.1:<port> (default 6969, INADDR_LOOPBACK only).
 *   - ZERO boot-time network I/O: provisions lazily on the first GET / request,
 *     persists encrypted ADI state under /private/var/db/unixnu-auth/adi/ (0600,
 *     atomic tmp+fsync+rename), and serves all subsequent OTPs offline (<0.2 ms).
 *   - Resilient multi-IPv4 TLS client (reads active SCDynamicStore IPv4 DNS +
 *     router first, supplements with getaddrinfo/public DNS, non-blocking 3s
 *     per-IP connect skips blackholed carrier edge IPs automatically, verifies
 *     certificates via iOS Security.framework built-in Apple Root CA trust).
 *   - Provisions with Mac OS X 26.6 identity (required by Apple Nov 2026 GSA
 *     edge/ADI policy), intentionally OMITS raw X-MMe-Client-Info / X-Mme-Device-Id
 *     from GET / JSON so generic iOS callers (AppStore/appstored/setup.icloud.com)
 *     preserve their authentic native iPhone OS 26.6.2 headers, and exposes
 *     dedicated internal metadata keys (X-UniXNU-GSA-Client-Info /
 *     X-UniXNU-GSA-Device-Id) consumed exclusively by akd for
 *     https://gsa.apple.com/grandslam/... requests (prevents GsService2 ec=-22410/-80044).
 */
#import <Foundation/Foundation.h>
#include <Security/Security.h>
#include <apple_auth/core.hpp>
#include <apple_auth/store_core.hpp>

#include <arpa/inet.h>
#include <dirent.h>
#include <dlfcn.h>
#include <errno.h>
#include <fcntl.h>
#include <netdb.h>
#include <netinet/in.h>
#include <poll.h>
#include <pthread.h>
#include <signal.h>
#include <spawn.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/time.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
#ifdef __APPLE__
#include <sys/event.h>
#endif

extern char **environ;

#include <memory>
#include <string>
#include <unordered_map>
#include <vector>

#define RW_ANI_DEFAULT_PORT      6969u
#define RW_ANI_DEFAULT_BASE_DIR  "/private/var/db/unixnu-auth"
#define RW_ANI_DEFAULT_STATE_DIR "/private/var/db/unixnu-auth/adi"
#define RW_ANI_DISABLE_SENTINEL  "/private/var/db/unixnu-auth/disable_auth_compat"
#define RW_ANI_PROFILE_NAME      "adi.pb"
#define RW_ANI_STORE_PROF_NAME   "adi.pb"
#define RW_ANI_PROV_CLIENT_INFO  "<MacBookPro13,3> <Mac OS X;26.6;25F84> <com.apple.AuthKit/1 (com.apple.akd/1.0)>"
#define RW_ANI_PROV_USER_AGENT   "akd/1.0 CFNetwork/811.5.4 Darwin/16.7.0"
#define RW_ANI_PROV_APP_NAME     "Setup"
#define RW_ANI_STORE_USER_AGENT  "Configurator/2.17 (Macintosh; OS X 15.2; 24C101) AppleWebKit/0620.1.16.11.6"
#define RW_ANI_STORE_FINISH_URL  "https://auth.itunes.apple.com/auth/v1/otp/1.5/finish"
#define RW_ANI_DEFAULT_RINFO     "17106176"

/* BEGIN RW_V55_ANISETTE_HTTP_LOGIC */
#define RW_ANI_MAX_HDR_BYTES        4096u
#define RW_ANI_MAX_BODY_BYTES       16384u
#define RW_ANI_MAX_PROV_SESSIONS    16u
#define RW_ANI_PROV_SESSION_TTL_SEC 120LL
#define RW_ANI_MAX_MD_CACHE         16u

static inline int
rw_ani_ascii_tolower(int c)
{
	return (c >= 'A' && c <= 'Z') ? (c + ('a' - 'A')) : c;
}

static inline bool
rw_ani_find_hdr_end(const char *buf, size_t len, size_t *hdr_end_out)
{
	if (hdr_end_out != NULL) *hdr_end_out = 0u;
	if (buf == NULL || len < 4u) return false;
	for (size_t i = 0u; i + 3u < len; i++) {
		if (buf[i] == '\r' && buf[i + 1u] == '\n' &&
		    buf[i + 2u] == '\r' && buf[i + 3u] == '\n') {
			if (hdr_end_out != NULL) *hdr_end_out = i + 4u;
			return true;
		}
	}
	return false;
}

static inline bool
rw_ani_prefix_ci(const char *s, size_t slen, const char *prefix, size_t plen)
{
	if (slen < plen) return false;
	for (size_t i = 0u; i < plen; i++) {
		if (rw_ani_ascii_tolower((unsigned char)s[i]) != rw_ani_ascii_tolower((unsigned char)prefix[i])) {
			return false;
		}
	}
	return true;
}

static inline bool
rw_ani_parse_content_length(const char *hdrs, size_t hdr_len, size_t *cl_out, int *err_status_out)
{
	if (cl_out != NULL) *cl_out = 0u;
	if (err_status_out != NULL) *err_status_out = 400;
	if (hdrs == NULL || hdr_len < 4u) return false;

	bool seen_cl = false;
	size_t cl_val = 0u;
	size_t pos = 0u;
	/* Skip request line */
	while (pos + 1u < hdr_len && !(hdrs[pos] == '\r' && hdrs[pos + 1u] == '\n')) {
		pos++;
	}
	if (pos + 1u >= hdr_len) return false;
	pos += 2u;

	while (pos < hdr_len) {
		size_t line_start = pos;
		while (pos + 1u < hdr_len && !(hdrs[pos] == '\r' && hdrs[pos + 1u] == '\n')) {
			pos++;
		}
		size_t line_len = pos - line_start;
		if (pos + 1u < hdr_len) pos += 2u;
		else break;
		if (line_len == 0u) break;

		const char *line = hdrs + line_start;
		if (rw_ani_prefix_ci(line, line_len, "transfer-encoding:", 18u)) {
			if (err_status_out != NULL) *err_status_out = 400;
			return false;
		}
		if (rw_ani_prefix_ci(line, line_len, "content-length:", 15u)) {
			size_t vpos = 15u;
			while (vpos < line_len && (line[vpos] == ' ' || line[vpos] == '\t')) vpos++;
			size_t vend = line_len;
			while (vend > vpos && (line[vend - 1u] == ' ' || line[vend - 1u] == '\t')) vend--;
			if (vend == vpos) {
				if (err_status_out != NULL) *err_status_out = 400;
				return false;
			}
			uint64_t val = 0ULL;
			for (size_t i = vpos; i < vend; i++) {
				if (line[i] < '0' || line[i] > '9') {
					if (err_status_out != NULL) *err_status_out = 400;
					return false;
				}
				uint64_t d = (uint64_t)(line[i] - '0');
				if (val > (UINT64_MAX - d) / 10ULL) {
					if (err_status_out != NULL) *err_status_out = 413;
					return false;
				}
				val = val * 10ULL + d;
			}
			if (val > (uint64_t)RW_ANI_MAX_BODY_BYTES) {
				if (err_status_out != NULL) *err_status_out = 413;
				return false;
			}
			if (seen_cl && cl_val != (size_t)val) {
				if (err_status_out != NULL) *err_status_out = 400;
				return false;
			}
			seen_cl = true;
			cl_val = (size_t)val;
		}
	}
	if (cl_out != NULL) *cl_out = cl_val;
	return true;
}

static inline bool
rw_ani_parse_positive_dsid(const char *s, size_t len, uint64_t *out)
{
	if (out != NULL) *out = 0ULL;
	if (s == NULL || len == 0u || len > 20u) return false;
	uint64_t val = 0ULL;
	for (size_t i = 0u; i < len; i++) {
		if (s[i] < '0' || s[i] > '9') return false;
		uint64_t d = (uint64_t)(s[i] - '0');
		if (val > (UINT64_MAX - d) / 10ULL) return false;
		val = val * 10ULL + d;
	}
	if (val == 0ULL || val == UINT64_MAX || val == (UINT64_MAX - 1ULL)) {
		return false;
	}
	if (out != NULL) *out = val;
	return true;
}

static inline bool
rw_ani_parse_u32_nonzero(const char *s, size_t len, uint32_t *out)
{
	if (out != NULL) *out = 0u;
	if (s == NULL || len == 0u || len > 10u) return false;
	uint64_t val = 0ULL;
	for (size_t i = 0u; i < len; i++) {
		if (s[i] < '0' || s[i] > '9') return false;
		val = val * 10ULL + (uint64_t)(s[i] - '0');
		if (val > 0x7fffffffULL) return false;
	}
	if (val == 0ULL) return false;
	if (out != NULL) *out = (uint32_t)val;
	return true;
}

typedef struct {
	uint32_t session_id;
	uint64_t dsid;
	int64_t created_at;
	bool is_store_amd;
	bool active;
} rw_prov_slot_meta_t;

static inline bool
rw_prov_slot_is_expired(const rw_prov_slot_meta_t *m, int64_t now)
{
	if (m == NULL || !m->active) return false;
	return (now < m->created_at) || ((now - m->created_at) >= RW_ANI_PROV_SESSION_TTL_SEC);
}

static inline size_t
rw_prov_sweep_expired(rw_prov_slot_meta_t *slots, size_t cap, int64_t now)
{
	size_t evicted = 0u;
	if (slots == NULL) return 0u;
	for (size_t i = 0u; i < cap; i++) {
		if (rw_prov_slot_is_expired(&slots[i], now)) {
			slots[i].active = false;
			slots[i].session_id = 0u;
			slots[i].dsid = 0ULL;
			evicted++;
		}
	}
	return evicted;
}

static inline size_t
rw_prov_pick_slot(rw_prov_slot_meta_t *slots, size_t cap, int64_t now)
{
	(void)rw_prov_sweep_expired(slots, cap, now);
	for (size_t i = 0u; i < cap; i++) {
		if (!slots[i].active) return i;
	}
	size_t oldest = 0u;
	for (size_t i = 1u; i < cap; i++) {
		if (slots[i].created_at < slots[oldest].created_at) {
			oldest = i;
		}
	}
	return oldest;
}

static inline int
rw_prov_find_slot(const rw_prov_slot_meta_t *slots, size_t cap,
    uint32_t sid, uint64_t dsid, bool is_store_amd, int64_t now)
{
	if (slots == NULL || sid == 0u) return -1;
	for (size_t i = 0u; i < cap; i++) {
		if (!slots[i].active) continue;
		if (rw_prov_slot_is_expired(&slots[i], now)) continue;
		if (slots[i].session_id == sid &&
		    slots[i].is_store_amd == is_store_amd &&
		    (is_store_amd || slots[i].dsid == dsid)) {
			return (int)i;
		}
	}
	return -1;
}

static inline uint32_t
rw_prov_next_sid(uint32_t *counter)
{
	if (counter == NULL) return 1u;
	uint32_t v = *counter;
	if (v == 0u || v >= 0x7fffffffu) {
		v = 1u;
	}
	*counter = (v >= 0x7fffffffu) ? 1u : (v + 1u);
	return v;
}

static inline __attribute__((unused)) bool
rw_ani_parse_http_status_line(const char *buf, size_t len, long *code_out)
{
	if (code_out != NULL) *code_out = 0L;
	if (buf == NULL || len < 12u) return false;
	if (memcmp(buf, "HTTP/1.", 7u) != 0 || (buf[7] != '0' && buf[7] != '1') || buf[8] != ' ') {
		return false;
	}
	size_t i = 8u;
	while (i < len && buf[i] == ' ') i++;
	if (i + 3u > len) return false;
	long code = 0L;
	for (size_t k = 0u; k < 3u; k++) {
		char c = buf[i + k];
		if (c < '0' || c > '9') return false;
		code = code * 10L + (long)(c - '0');
	}
	if (i + 3u < len && buf[i + 3u] != ' ' && buf[i + 3u] != '\r' && buf[i + 3u] != '\n') {
		return false;
	}
	if (code < 100L || code > 599L) return false;
	if (code_out != NULL) *code_out = code;
	return true;
}

static inline __attribute__((unused)) bool
rw_ani_decode_chunked_bounds(const uint8_t *src, size_t src_len,
    uint8_t *dst, size_t dst_cap, size_t *out_len)
{
	if (out_len != NULL) *out_len = 0u;
	if (src == NULL || (dst == NULL && dst_cap > 0u)) return false;
	size_t pos = 0u;
	size_t out_pos = 0u;
	while (pos < src_len) {
		size_t crlf = pos;
		while (crlf + 1u < src_len && !(src[crlf] == '\r' && src[crlf + 1u] == '\n')) {
			crlf++;
		}
		if (crlf + 1u >= src_len) return false;
		size_t hex_end = pos;
		while (hex_end < crlf && src[hex_end] != ';' && src[hex_end] != ' ' && src[hex_end] != '\t') {
			hex_end++;
		}
		if (hex_end == pos || (hex_end - pos) > 8u) return false;
		uint64_t csz = 0ULL;
		for (size_t i = pos; i < hex_end; i++) {
			uint8_t c = src[i];
			uint64_t nib = 0ULL;
			if (c >= '0' && c <= '9') nib = (uint64_t)(c - '0');
			else if (c >= 'a' && c <= 'f') nib = (uint64_t)(c - 'a' + 10);
			else if (c >= 'A' && c <= 'F') nib = (uint64_t)(c - 'A' + 10);
			else return false;
			if (csz > (UINT64_MAX >> 4)) return false;
			csz = (csz << 4) | nib;
		}
		pos = crlf + 2u;
		if (csz == 0ULL) {
			if (out_len != NULL) *out_len = out_pos;
			return true;
		}
		if (csz > (uint64_t)(src_len - pos) || csz > (uint64_t)(dst_cap - out_pos)) {
			return false;
		}
		if (dst != NULL) {
			memcpy(dst + out_pos, src + pos, (size_t)csz);
		}
		out_pos += (size_t)csz;
		pos += (size_t)csz;
		if (pos + 2u > src_len || src[pos] != '\r' || src[pos + 1u] != '\n') {
			return false;
		}
		pos += 2u;
	}
	return false;
}

static inline __attribute__((unused)) bool
rw_ani_skip_dns_name(const uint8_t *pkt, size_t pkt_len, size_t off, size_t *next_off_out)
{
	if (next_off_out != NULL) *next_off_out = off;
	if (pkt == NULL || off >= pkt_len) return false;
	for (unsigned steps = 0u; steps < 128u && off < pkt_len; steps++) {
		uint8_t tag = pkt[off];
		if (tag == 0u) {
			if (next_off_out != NULL) *next_off_out = off + 1u;
			return true;
		}
		if ((tag & 0xc0u) == 0xc0u) {
			if (off + 2u > pkt_len) return false;
			if (next_off_out != NULL) *next_off_out = off + 2u;
			return true;
		}
		if ((tag & 0xc0u) != 0u) {
			return false;
		}
		size_t adv = 1u + (size_t)tag;
		if (adv > pkt_len - off) return false;
		off += adv;
	}
	return false;
}

typedef struct {
	uint32_t fail_streak;
	int64_t  until_ms;
} rw_ani_backoff_t;

static inline __attribute__((unused)) void
rw_ani_backoff_init(rw_ani_backoff_t *b)
{
	if (b == NULL) return;
	b->fail_streak = 0u;
	b->until_ms = 0LL;
}

static inline __attribute__((unused)) bool
rw_ani_backoff_is_open(const rw_ani_backoff_t *b, int64_t now_ms)
{
	if (b == NULL || b->fail_streak == 0u || b->until_ms <= 0LL) return false;
	return now_ms < b->until_ms;
}

static inline __attribute__((unused)) int64_t
rw_ani_backoff_on_failure(rw_ani_backoff_t *b, int64_t now_ms, int64_t base_ms, int64_t max_ms)
{
	if (b == NULL || base_ms <= 0LL || max_ms < base_ms) return 0LL;
	if (b->fail_streak < 16u) b->fail_streak++;
	int64_t delay = base_ms;
	for (uint32_t i = 1u; i < b->fail_streak; i++) {
		if (delay >= max_ms / 2LL) {
			delay = max_ms;
			break;
		}
		delay *= 2LL;
	}
	if (delay > max_ms) delay = max_ms;
	b->until_ms = (now_ms <= INT64_MAX - delay) ? (now_ms + delay) : INT64_MAX;
	return delay;
}

static inline __attribute__((unused)) void
rw_ani_backoff_on_success(rw_ani_backoff_t *b)
{
	if (b == NULL) return;
	b->fail_streak = 0u;
	b->until_ms = 0LL;
}
/* END RW_V55_ANISETTE_HTTP_LOGIC */

/* BEGIN RW_V58_FPDEC_WATCH_LOGIC */
#define RW_FPDEC_CRED_DIR_DEFAULT    "/private/var/db/unixnu-auth/fairplay"
#define RW_FPDEC_APPS_ROOT_DEFAULT   "/private/var/containers/Bundle/Application"
#define RW_FPDEC_BIN_DEFAULT         "/usr/libexec/unixnu-fpdec"
#define RW_FPDEC_LDID_DEFAULT        "/usr/libexec/ldid"
#define RW_FPDEC_LOG_PATH_DEFAULT    "/private/var/log/unixnu-fpdec.log"
#define RW_FPDEC_DEBOUNCE_MS         1500u
#define RW_FPDEC_MAX_DEBOUNCE_MS     10000u
#define RW_FPDEC_COOLDOWN_MS         3000u
#define RW_FPDEC_LOG_MAX_BYTES       65536u
#define RW_FPDEC_LOG_TAIL_KEEP_BYTES 32768u
#define RW_FPDEC_MAX_STDOUT_BYTES    32768u
#define RW_FPDEC_MODEL_V2_SIZE       4184u
#define RW_FPDEC_ARMED_MARKER_NAME   ".rw_fpdec_armed"
#define RW_FPDEC_REQ_PREFIX          ".rw_fpdec_req_"
#define RW_FPDEC_SYNC_TIMEOUT_MS     45000LL

typedef struct {
	bool pending;
	int64_t first_event_ms;
	int64_t last_event_ms;
	int64_t last_scan_done_ms;
	bool has_scanned;
} rw_fpdec_debounce_t;

static inline __attribute__((unused)) void
rw_fpdec_debounce_init(rw_fpdec_debounce_t *d)
{
	if (d == NULL) return;
	d->pending = false;
	d->first_event_ms = 0;
	d->last_event_ms = 0;
	d->last_scan_done_ms = 0;
	d->has_scanned = false;
}

static inline __attribute__((unused)) void
rw_fpdec_debounce_on_event(rw_fpdec_debounce_t *d, int64_t now_ms)
{
	if (d == NULL) return;
	if (!d->pending || now_ms < d->first_event_ms) {
		d->pending = true;
		d->first_event_ms = now_ms;
	}
	d->last_event_ms = now_ms;
}

static inline __attribute__((unused)) void
rw_fpdec_debounce_on_scan_done(rw_fpdec_debounce_t *d, int64_t now_ms)
{
	if (d == NULL) return;
	d->pending = false;
	d->first_event_ms = 0;
	d->last_event_ms = 0;
	d->last_scan_done_ms = now_ms;
	d->has_scanned = true;
}

/* Returns -1 for zero-power infinite sleep, 0 to trigger scan now, or >0 ms remaining wait. */
static inline __attribute__((unused)) int64_t
rw_fpdec_debounce_next_timeout_ms(const rw_fpdec_debounce_t *d, int64_t now_ms)
{
	if (d == NULL || !d->pending) return -1;
	if (now_ms < 0 || d->first_event_ms < 0 || d->last_event_ms < 0) {
		return 0;
	}
	if (now_ms < d->last_event_ms || now_ms < d->first_event_ms) {
		return 0;
	}
	int64_t quiet_elapsed = now_ms - d->last_event_ms;
	int64_t quiet_rem = (quiet_elapsed >= (int64_t)RW_FPDEC_DEBOUNCE_MS)
	    ? 0 : ((int64_t)RW_FPDEC_DEBOUNCE_MS - quiet_elapsed);
	int64_t max_elapsed = now_ms - d->first_event_ms;
	int64_t max_rem = (max_elapsed >= (int64_t)RW_FPDEC_MAX_DEBOUNCE_MS)
	    ? 0 : ((int64_t)RW_FPDEC_MAX_DEBOUNCE_MS - max_elapsed);
	int64_t rem = (quiet_rem < max_rem) ? quiet_rem : max_rem;
	if (d->has_scanned && d->last_scan_done_ms >= 0 && now_ms >= d->last_scan_done_ms) {
		int64_t cool_elapsed = now_ms - d->last_scan_done_ms;
		int64_t cool_rem = (cool_elapsed >= (int64_t)RW_FPDEC_COOLDOWN_MS)
		    ? 0 : ((int64_t)RW_FPDEC_COOLDOWN_MS - cool_elapsed);
		if (cool_rem > rem) {
			rem = cool_rem;
		}
	}
	return rem;
}

static inline __attribute__((unused)) size_t
rw_fpdec_log_tail_offset(const uint8_t *buf, size_t len, size_t keep_max)
{
	if (buf == NULL || len == 0u || keep_max == 0u) return len;
	if (len <= keep_max) return 0u;
	size_t start = len - keep_max;
	for (size_t i = start; i < len; i++) {
		if (buf[i] == '\n') {
			return i + 1u;
		}
	}
	return start;
}

static inline bool
rw_fpdec_ends_with_ci(const char *s, const char *suf)
{
	if (s == NULL || suf == NULL) return false;
	size_t sl = strlen(s);
	size_t fl = strlen(suf);
	if (sl < fl) return false;
	for (size_t i = 0u; i < fl; i++) {
		int a = (unsigned char)s[sl - fl + i];
		int b = (unsigned char)suf[i];
		if (a >= 'A' && a <= 'Z') a += ('a' - 'A');
		if (b >= 'A' && b <= 'Z') b += ('a' - 'A');
		if (a != b) return false;
	}
	return true;
}

static inline bool
rw_fpdec_is_cred_filename(const char *name)
{
	if (name == NULL || name[0] == '\0' || name[0] == '.') return false;
	if (rw_fpdec_ends_with_ci(name, ".tmp")) return false;
	return rw_fpdec_ends_with_ci(name, ".cred") ||
	       rw_fpdec_ends_with_ci(name, ".bin") ||
	       rw_fpdec_ends_with_ci(name, ".hex") ||
	       rw_fpdec_ends_with_ci(name, ".fpsenr2") ||
	       rw_fpdec_ends_with_ci(name, ".fpsenr1") ||
	       rw_fpdec_ends_with_ci(name, ".model");
}

static inline bool
rw_fpdec_is_hex_char(int c)
{
	return (c >= '0' && c <= '9') || (c >= 'a' && c <= 'f') || (c >= 'A' && c <= 'F');
}

static inline bool
rw_fpdec_extract_selector_from_filename(const char *name, char out[18])
{
	if (out != NULL) out[0] = '\0';
	if (name == NULL || out == NULL || strlen(name) < 17u) return false;
	if (name[8] != '_' && name[8] != ':') return false;
	if (name[17] != '\0' && name[17] != '.') return false;
	for (size_t i = 0u; i < 17u; i++) {
		if (i == 8u) {
			out[i] = ':';
			continue;
		}
		int c = (unsigned char)name[i];
		if (!rw_fpdec_is_hex_char(c)) {
			out[0] = '\0';
			return false;
		}
		if (c >= 'A' && c <= 'F') c += ('a' - 'A');
		out[i] = (char)c;
	}
	out[17] = '\0';
	return true;
}

static inline bool
rw_fpdec_extract_fpsenr2_selector(const uint8_t *hdr56, size_t file_size, char out[18])
{
	if (out != NULL) out[0] = '\0';
	if (hdr56 == NULL || out == NULL || file_size != RW_FPDEC_MODEL_V2_SIZE) return false;
	if (memcmp(hdr56, "FPSENR2\0", 8u) != 0) return false;
	uint32_t ver = (uint32_t)hdr56[8] | ((uint32_t)hdr56[9] << 8) |
	               ((uint32_t)hdr56[10] << 16) | ((uint32_t)hdr56[11] << 24);
	uint32_t sz  = (uint32_t)hdr56[12] | ((uint32_t)hdr56[13] << 8) |
	               ((uint32_t)hdr56[14] << 16) | ((uint32_t)hdr56[15] << 24);
	if (ver != 2u || sz != RW_FPDEC_MODEL_V2_SIZE) return false;
	uint32_t uid = (uint32_t)hdr56[48] | ((uint32_t)hdr56[49] << 8) |
	               ((uint32_t)hdr56[50] << 16) | ((uint32_t)hdr56[51] << 24);
	uint32_t kid = (uint32_t)hdr56[52] | ((uint32_t)hdr56[53] << 8) |
	               ((uint32_t)hdr56[54] << 16) | ((uint32_t)hdr56[55] << 24);
	snprintf(out, 18u, "%08x:%08x", uid, kid);
	return true;
}

static inline bool
rw_fpdec_should_spawn_scan(size_t cred_count, bool bin_present)
{
	return cred_count > 0u && bin_present;
}

static inline bool
rw_fpdec_extract_json_u64_field(const char *json, const char *key, uint64_t *out)
{
	if (out != NULL) *out = 0ULL;
	if (json == NULL || key == NULL || out == NULL) return false;
	char pat[64];
	int pn = snprintf(pat, sizeof(pat), "\"%s\":", key);
	if (pn <= 0 || (size_t)pn >= sizeof(pat)) return false;
	const char *p = strstr(json, pat);
	if (p == NULL) return false;
	p += (size_t)pn;
	while (*p == ' ' || *p == '\t') p++;
	if (*p < '0' || *p > '9') return false;
	uint64_t val = 0ULL;
	while (*p >= '0' && *p <= '9') {
		uint64_t d = (uint64_t)(*p - '0');
		if (val > (UINT64_MAX - d) / 10ULL) return false;
		val = val * 10ULL + d;
		p++;
	}
	*out = val;
	return true;
}

static inline bool
rw_fpdec_sanitize_scan_summary(const char *raw, size_t raw_len, char *out, size_t cap)
{
	if (out == NULL || cap < 32u) return false;
	if (raw == NULL || raw_len < 2u) {
		snprintf(out, cap, "{\"status\":\"unavailable\"}");
		return false;
	}
	size_t s = 0u;
	size_t e = raw_len;
	while (s < e && (raw[s] == ' ' || raw[s] == '\t' || raw[s] == '\r' || raw[s] == '\n')) s++;
	while (e > s && (raw[e - 1u] == ' ' || raw[e - 1u] == '\t' || raw[e - 1u] == '\r' || raw[e - 1u] == '\n')) e--;
	size_t n = e - s;
	if (n < 2u || n + 1u > cap || raw[s] != '{' || raw[e - 1u] != '}') {
		snprintf(out, cap, "{\"status\":\"unavailable\"}");
		return false;
	}
	for (size_t i = 0u; i < n; i++) {
		unsigned char c = (unsigned char)raw[s + i];
		if (c < 0x20u || c == 0x7fu) {
			snprintf(out, cap, "{\"status\":\"unavailable\"}");
			return false;
		}
		out[i] = (char)c;
	}
	out[n] = '\0';
	return true;
}

static inline __attribute__((unused)) bool
rw_fpdec_is_req_filename(const char *name)
{
	static const size_t k_pfx = sizeof(RW_FPDEC_REQ_PREFIX) - 1u;
	if (name == NULL) return false;
	size_t n = strlen(name);
	if (n <= k_pfx || n > 96u) return false;
	if (strncmp(name, RW_FPDEC_REQ_PREFIX, k_pfx) != 0) return false;
	for (size_t i = k_pfx; i < n; i++) {
		unsigned char c = (unsigned char)name[i];
		bool ok = (c >= '0' && c <= '9') || (c >= 'a' && c <= 'z') ||
		          (c >= 'A' && c <= 'Z') || c == '_' || c == '-' || c == '.';
		if (!ok) return false;
	}
	return true;
}

static inline __attribute__((unused)) bool
rw_fpdec_normalize_bundle_path(const char *apps_root, const char *raw, char *out, size_t cap)
{
	if (out != NULL && cap > 0u) out[0] = '\0';
	if (apps_root == NULL || apps_root[0] != '/' || raw == NULL || out == NULL || cap < 32u) {
		return false;
	}
	size_t rlen = strlen(raw);
	while (rlen > 0u && (raw[rlen - 1u] == '\n' || raw[rlen - 1u] == '\r' ||
	                     raw[rlen - 1u] == ' ' || raw[rlen - 1u] == '\t')) {
		rlen--;
	}
	while (rlen > 1u && raw[rlen - 1u] == '/') rlen--;
	if (rlen < 6u || rlen >= 1024u) return false;

	for (size_t i = 0u; i < rlen; i++) {
		unsigned char c = (unsigned char)raw[i];
		if (c < 0x20u || c == 0x7fu || c == '\\') return false;
	}

	size_t root_len = strlen(apps_root);
	while (root_len > 1u && apps_root[root_len - 1u] == '/') root_len--;

	static const char k_priv_root[] = "/private/var/containers/Bundle/Application";
	static const char k_var_pfx[]   = "/var/containers/Bundle/Application/";
	const char *rel = NULL;
	size_t rel_len = 0u;
	if (rlen > root_len + 1u && memcmp(raw, apps_root, root_len) == 0 && raw[root_len] == '/') {
		rel = raw + root_len + 1u;
		rel_len = rlen - root_len - 1u;
	} else if (root_len == sizeof(k_priv_root) - 1u &&
	           memcmp(apps_root, k_priv_root, sizeof(k_priv_root) - 1u) == 0 &&
	           rlen > sizeof(k_var_pfx) - 1u &&
	           memcmp(raw, k_var_pfx, sizeof(k_var_pfx) - 1u) == 0) {
		rel = raw + (sizeof(k_var_pfx) - 1u);
		rel_len = rlen - (sizeof(k_var_pfx) - 1u);
	} else {
		return false;
	}

	if (rel_len < 5u) return false;
	/* Reject empty segments, "." or ".." anywhere in rel */
	size_t seg_start = 0u;
	for (size_t i = 0u; i <= rel_len; i++) {
		if (i == rel_len || rel[i] == '/') {
			size_t slen = i - seg_start;
			if (slen == 0u) return false;
			if (slen == 1u && rel[seg_start] == '.') return false;
			if (slen == 2u && rel[seg_start] == '.' && rel[seg_start + 1u] == '.') return false;
			seg_start = i + 1u;
		}
	}

	if (root_len + 1u + rel_len + 1u > cap) return false;
	memcpy(out, apps_root, root_len);
	out[root_len] = '/';
	memcpy(out + root_len + 1u, rel, rel_len);
	out[root_len + 1u + rel_len] = '\0';
	if (!rw_fpdec_ends_with_ci(out, ".app")) {
		out[0] = '\0';
		return false;
	}
	return true;
}
/* END RW_V58_FPDEC_WATCH_LOGIC */

static volatile sig_atomic_t g_stop = 0;
static volatile uint64_t g_ani_tmp_seq = 0ULL;

static void
handle_signal(int sig)
{
	(void)sig;
	g_stop = 1;
}

static int64_t
rw_ani_monotonic_ms(void)
{
	struct timespec ts;
	if (clock_gettime(CLOCK_MONOTONIC, &ts) == 0) {
		return (int64_t)ts.tv_sec * 1000LL + (int64_t)(ts.tv_nsec / 1000000L);
	}
	return (int64_t)time(NULL) * 1000LL;
}

static NSString *
rw_safe_nsstr(const char *s, NSString *fallback)
{
	if (s != NULL && s[0] != '\0') {
		NSString *ns = [NSString stringWithUTF8String:s];
		if (ns != nil) return ns;
	}
	return fallback != nil ? fallback : @"";
}

static std::string
rw_json_escape(const std::string &s)
{
	std::string out;
	out.reserve(s.size() + 8u);
	for (unsigned char c : s) {
		if (c == '"') out += "\\\"";
		else if (c == '\\') out += "\\\\";
		else if (c == '\n') out += "\\n";
		else if (c == '\r') out += "\\r";
		else if (c == '\t') out += "\\t";
		else if (c < 0x20u || c == 0x7fu) {
			char esc[8];
			snprintf(esc, sizeof(esc), "\\u%04x", (unsigned)c);
			out += esc;
		} else {
			out.push_back((char)c);
		}
	}
	return out;
}

static void
rw_set_socket_flags(int fd)
{
	if (fd < 0) return;
	(void)fcntl(fd, F_SETFD, FD_CLOEXEC);
#ifdef SO_NOSIGPIPE
	int one = 1;
	(void)setsockopt(fd, SOL_SOCKET, SO_NOSIGPIPE, &one, sizeof(one));
#endif
}

static std::string
iso_utc_now(void)
{
	time_t t = time(NULL);
	struct tm g;
	gmtime_r(&t, &g);
	char buf[32];
	strftime(buf, sizeof(buf), "%Y-%m-%dT%H:%M:%SZ", &g);
	return std::string(buf);
}

static std::string
bytes_to_hex(const uint8_t *data, size_t len, bool upper)
{
	const char *hd = upper ? "0123456789ABCDEF" : "0123456789abcdef";
	std::string out;
	out.reserve(len * 2u);
	for (size_t i = 0; i < len; i++) {
		out.push_back(hd[data[i] >> 4]);
		out.push_back(hd[data[i] & 0x0fu]);
	}
	return out;
}

static bool
hex_to_bytes(const char *hex, uint8_t *out, size_t want_len)
{
	if (!hex || strlen(hex) != want_len * 2u) {
		return false;
	}
	for (size_t i = 0; i < want_len; i++) {
		unsigned v = 0;
		char pair[3] = { hex[i * 2u], hex[i * 2u + 1u], '\0' };
		char *end = NULL;
		v = (unsigned)strtoul(pair, &end, 16);
		if (end != pair + 2) {
			return false;
		}
		out[i] = (uint8_t)v;
	}
	return true;
}

static bool
atomic_write_file(const std::string &path, const void *data, size_t len, mode_t mode)
{
	uint64_t seq = __atomic_fetch_add(&g_ani_tmp_seq, 1ULL, __ATOMIC_RELAXED) + 1ULL;
	char suffix[48];
	snprintf(suffix, sizeof(suffix), ".%ld.%llu.tmp", (long)getpid(), (unsigned long long)seq);
	std::string tmp = path + suffix;
	int fd = open(tmp.c_str(), O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW | O_CLOEXEC, mode);
	if (fd < 0) {
		return false;
	}
	const uint8_t *p = (const uint8_t *)data;
	size_t written = 0;
	while (written < len) {
		ssize_t n = write(fd, p + written, len - written);
		if (n < 0 && errno == EINTR) continue;
		if (n <= 0) {
			close(fd);
			unlink(tmp.c_str());
			return false;
		}
		written += (size_t)n;
	}
	bool ok = (fchmod(fd, mode) == 0 && fsync(fd) == 0);
	if (close(fd) != 0) ok = false;
	if (!ok || rename(tmp.c_str(), path.c_str()) != 0) {
		unlink(tmp.c_str());
		return false;
	}
	return true;
}

static bool
read_whole_file(const std::string &path, std::vector<uint8_t> &out, size_t max_bytes)
{
	int fd = open(path.c_str(), O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC);
	if (fd < 0) {
		return false;
	}
	struct stat st;
	if (fstat(fd, &st) != 0 || !S_ISREG(st.st_mode) || st.st_size <= 0 || (size_t)st.st_size > max_bytes) {
		close(fd);
		return false;
	}
	out.resize((size_t)st.st_size);
	size_t got = 0;
	while (got < out.size()) {
		ssize_t n = read(fd, out.data() + got, out.size() - got);
		if (n < 0 && errno == EINTR) continue;
		if (n <= 0) {
			close(fd);
			out.clear();
			return false;
		}
		got += (size_t)n;
	}
	close(fd);
	return true;
}

/* ============================================================================
 * Multi-IPv4 Resilient DNS + SecureTransport HTTPS Client (Apple Root CA G3)
 * ============================================================================ */

static void
push_unique_ip(std::vector<struct in_addr> &out, struct in_addr a)
{
	if (a.s_addr == 0u || a.s_addr == htonl(INADDR_LOOPBACK)) {
		return;
	}
	for (const auto &ex : out) {
		if (ex.s_addr == a.s_addr) {
			return;
		}
	}
	out.push_back(a);
}

static void
udp_dns_a_all(const char *server_ip, const char *host, std::vector<struct in_addr> &out)
{
	if (server_ip == NULL || host == NULL || host[0] == '\0' || strlen(host) > 200u) return;
	int fd = socket(AF_INET, SOCK_DGRAM, 0);
	if (fd < 0) return;
	rw_set_socket_flags(fd);
	struct timeval tv = { 2, 0 };
	(void)setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
	struct sockaddr_in sa;
	memset(&sa, 0, sizeof(sa));
	sa.sin_family = AF_INET;
	sa.sin_port = htons(53);
	if (inet_pton(AF_INET, server_ip, &sa.sin_addr) != 1) {
		close(fd);
		return;
	}

	uint8_t pkt[256];
	memset(pkt, 0, sizeof(pkt));
	uint16_t qid = (uint16_t)(arc4random() & 0xffffu);
	pkt[0] = (uint8_t)(qid >> 8);
	pkt[1] = (uint8_t)(qid & 0xffu);
	pkt[2] = 0x01;
	pkt[5] = 0x01;
	size_t pos = 12;
	const char *p = host;
	while (*p) {
		const char *dot = strchr(p, '.');
		size_t l = dot ? (size_t)(dot - p) : strlen(p);
		if (l == 0 || l > 63 || pos + 1u + l + 5u > sizeof(pkt)) {
			close(fd);
			return;
		}
		pkt[pos++] = (uint8_t)l;
		memcpy(pkt + pos, p, l);
		pos += l;
		if (!dot) break;
		p = dot + 1;
	}
	pkt[pos++] = 0;
	pkt[pos++] = 0; pkt[pos++] = 1;
	pkt[pos++] = 0; pkt[pos++] = 1;

	if (sendto(fd, pkt, pos, 0, (struct sockaddr *)&sa, sizeof(sa)) != (ssize_t)pos) {
		close(fd);
		return;
	}
	int64_t dns_deadline = rw_ani_monotonic_ms() + 2000LL;
	ssize_t n = -1;
	uint8_t resp[512];
	while (!g_stop) {
		int64_t rem = dns_deadline - rw_ani_monotonic_ms();
		if (rem <= 0) break;
		int wait_ms = (rem < 250LL) ? (int)rem : 250;
		struct pollfd dpfd;
		dpfd.fd = fd;
		dpfd.events = POLLIN;
		dpfd.revents = 0;
		int pr = poll(&dpfd, 1, wait_ms);
		if (pr > 0 && (dpfd.revents & POLLIN) != 0) {
			n = recvfrom(fd, resp, sizeof(resp), 0, NULL, NULL);
			break;
		}
		if (pr < 0 && errno != EINTR) break;
	}
	close(fd);
	if (n < 12 || resp[0] != pkt[0] || resp[1] != pkt[1] || (resp[2] & 0x80u) == 0u) return;

	size_t rlen_total = (size_t)n;
	uint16_t qdcount = (uint16_t)((resp[4] << 8) | resp[5]);
	uint16_t ancount = (uint16_t)((resp[6] << 8) | resp[7]);
	size_t off = 12u;
	for (uint16_t q = 0u; q < qdcount; q++) {
		if (!rw_ani_skip_dns_name(resp, rlen_total, off, &off) || off + 4u > rlen_total) {
			return;
		}
		off += 4u;
	}
	for (uint16_t i = 0; i < ancount && off < rlen_total; i++) {
		if (!rw_ani_skip_dns_name(resp, rlen_total, off, &off)) break;
		if (off + 10u > rlen_total) break;
		uint16_t rtype = (uint16_t)((resp[off] << 8) | resp[off + 1]);
		uint16_t rlen = (uint16_t)((resp[off + 8] << 8) | resp[off + 9]);
		off += 10u;
		if (rlen > rlen_total - off) break;
		if (rtype == 1u && rlen == 4u) {
			struct in_addr a;
			memcpy(&a.s_addr, resp + off, 4);
			push_unique_ip(out, a);
		}
		off += rlen;
	}
}

typedef const void *(*rw_sc_create_t)(CFAllocatorRef, CFStringRef, void *, void *);
typedef CFPropertyListRef (*rw_sc_copy_t)(const void *, CFStringRef);

static pthread_once_t g_sc_once = PTHREAD_ONCE_INIT;
static rw_sc_create_t g_sc_create = NULL;
static rw_sc_copy_t g_sc_copy = NULL;

static void
rw_resolve_sc_once(void)
{
	void *sc = dlopen("/System/Library/Frameworks/SystemConfiguration.framework/SystemConfiguration", RTLD_LAZY | RTLD_LOCAL);
	if (sc != NULL) {
		g_sc_create = (rw_sc_create_t)dlsym(sc, "SCDynamicStoreCreate");
		g_sc_copy = (rw_sc_copy_t)dlsym(sc, "SCDynamicStoreCopyValue");
	}
}

static std::vector<std::string>
discover_ipv4_dns_servers(void)
{
	std::vector<std::string> servers;
	auto add_v4 = [&](const char *s) {
		struct in_addr tmp;
		if (!s || inet_pton(AF_INET, s, &tmp) != 1) return;
		std::string ss(s);
		for (const auto &e : servers) if (e == ss) return;
		servers.push_back(ss);
	};

	(void)pthread_once(&g_sc_once, rw_resolve_sc_once);
	if (g_sc_create != NULL && g_sc_copy != NULL) {
		const void *store = g_sc_create(NULL, CFSTR("unixnu-anisetted"), NULL, NULL);
		if (store) {
			CFPropertyListRef g4 = g_sc_copy(store, CFSTR("State:/Network/Global/IPv4"));
			if (g4 && CFGetTypeID(g4) == CFDictionaryGetTypeID()) {
				NSDictionary *d = (__bridge NSDictionary *)g4;
				NSString *router = d[@"Router"];
				if ([router isKindOfClass:[NSString class]]) add_v4(router.UTF8String);
			}
			if (g4) CFRelease(g4);

			CFPropertyListRef gd = g_sc_copy(store, CFSTR("State:/Network/Global/DNS"));
			if (gd && CFGetTypeID(gd) == CFDictionaryGetTypeID()) {
				NSDictionary *d = (__bridge NSDictionary *)gd;
				NSArray *addrs = d[@"ServerAddresses"];
				if ([addrs isKindOfClass:[NSArray class]]) {
					for (id item in addrs) {
						if ([item isKindOfClass:[NSString class]]) add_v4([(NSString *)item UTF8String]);
					}
				}
			}
			if (gd) CFRelease(gd);
			CFRelease(store);
		}
	}
	/* Multi-carrier / multi-edge public DNS supplements (mitigates dead ISP Apple edge IPs) */
	add_v4("223.5.5.5");
	add_v4("119.29.29.29");
	add_v4("1.1.1.1");
	return servers;
}

struct BadIpEntry {
	uint32_t addr;
	int64_t  until_ms;
};
static BadIpEntry g_bad_ips[16];
static pthread_mutex_t g_bad_ip_mu = PTHREAD_MUTEX_INITIALIZER;

static bool
is_bad_ip(struct in_addr a)
{
	int64_t now_ms = rw_ani_monotonic_ms();
	bool bad = false;
	pthread_mutex_lock(&g_bad_ip_mu);
	for (size_t i = 0; i < sizeof(g_bad_ips) / sizeof(g_bad_ips[0]); i++) {
		if (g_bad_ips[i].addr == a.s_addr && g_bad_ips[i].until_ms > now_ms) {
			bad = true;
			break;
		}
	}
	pthread_mutex_unlock(&g_bad_ip_mu);
	return bad;
}

static void
mark_bad_ip(struct in_addr a)
{
	int64_t now_ms = rw_ani_monotonic_ms();
	pthread_mutex_lock(&g_bad_ip_mu);
	size_t slot = 0;
	int64_t oldest_until = INT64_MAX;
	bool found = false;
	for (size_t i = 0; i < sizeof(g_bad_ips) / sizeof(g_bad_ips[0]); i++) {
		if (g_bad_ips[i].addr == a.s_addr || g_bad_ips[i].until_ms <= now_ms) {
			slot = i;
			found = true;
			break;
		}
		if (g_bad_ips[i].until_ms < oldest_until) {
			oldest_until = g_bad_ips[i].until_ms;
			slot = i;
		}
	}
	(void)found;
	g_bad_ips[slot].addr = a.s_addr;
	g_bad_ips[slot].until_ms = now_ms + 600000LL;
	pthread_mutex_unlock(&g_bad_ip_mu);
}

static int
connect_nonblock_ms(struct in_addr addr, uint16_t port, int timeout_ms)
{
	int fd = socket(AF_INET, SOCK_STREAM, 0);
	if (fd < 0) return -1;
	rw_set_socket_flags(fd);
	int fl = fcntl(fd, F_GETFL, 0);
	if (fl < 0 || fcntl(fd, F_SETFL, fl | O_NONBLOCK) != 0) {
		close(fd);
		return -1;
	}
	struct sockaddr_in sin;
	memset(&sin, 0, sizeof(sin));
	sin.sin_family = AF_INET;
	sin.sin_port = htons(port);
	sin.sin_addr = addr;

	int rc = connect(fd, (struct sockaddr *)&sin, sizeof(sin));
	if (rc != 0 && errno != EINPROGRESS) {
		close(fd);
		return -1;
	}
	if (rc != 0) {
		int64_t deadline = rw_ani_monotonic_ms() + (int64_t)timeout_ms;
		for (;;) {
			if (g_stop) {
				close(fd);
				return -1;
			}
			int64_t rem = deadline - rw_ani_monotonic_ms();
			if (rem <= 0) {
				close(fd);
				return -1;
			}
			int slice = (rem < 250LL) ? (int)rem : 250;
			struct pollfd pfd;
			pfd.fd = fd;
			pfd.events = POLLOUT;
			pfd.revents = 0;
			int pr = poll(&pfd, 1, slice);
			if (pr < 0 && errno == EINTR) continue;
			if (pr == 0) continue;
			if (pr < 0) {
				close(fd);
				return -1;
			}
			break;
		}
		int so_err = 0;
		socklen_t elen = sizeof(so_err);
		if (getsockopt(fd, SOL_SOCKET, SO_ERROR, &so_err, &elen) != 0 || so_err != 0) {
			close(fd);
			return -1;
		}
	}
	(void)fcntl(fd, F_SETFL, fl);
	struct timeval tv = { 10, 0 };
	(void)setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
	(void)setsockopt(fd, SOL_SOCKET, SO_SNDTIMEO, &tv, sizeof(tv));
	return fd;
}

#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wdeprecated-declarations"
static OSStatus
st_read(SSLConnectionRef conn, void *data, size_t *len)
{
	int fd = *(const int *)conn;
	size_t want = *len, got = 0;
	while (got < want) {
		ssize_t n = recv(fd, (uint8_t *)data + got, want - got, 0);
		if (n > 0) got += (size_t)n;
		else if (n == 0) { *len = got; return errSSLClosedGraceful; }
		else if (errno == EINTR) continue;
		else if (errno == EAGAIN || errno == EWOULDBLOCK) {
			/* Socket is blocking with SO_RCVTIMEO: EAGAIN means hard read timeout, never spin. */
			*len = got;
			return got > 0 ? (OSStatus)noErr : (OSStatus)errSSLClosedAbort;
		}
		else { *len = got; return errSSLClosedAbort; }
	}
	*len = got;
	return noErr;
}

static OSStatus
st_write(SSLConnectionRef conn, const void *data, size_t *len)
{
	int fd = *(const int *)conn;
	size_t want = *len, sent = 0;
	while (sent < want) {
		ssize_t n = send(fd, (const uint8_t *)data + sent, want - sent, 0);
		if (n > 0) sent += (size_t)n;
		else if (n < 0 && errno == EINTR) continue;
		else { *len = sent; return errSSLClosedAbort; }
	}
	*len = sent;
	return noErr;
}

static NSData *
https_apple_ipv4(NSString *method, NSString *urlStr, NSDictionary *hdrs, NSData *body, long *statusOut)
{
	if (statusOut) *statusOut = 0;
	NSURL *u = [NSURL URLWithString:urlStr];
	NSString *host = u.host;
	if (!host.length) return nil;
	/* Strict Apple-only endpoint guard */
	if (![host.lowercaseString hasSuffix:@".apple.com"]) {
		fprintf(stderr, "[unixnu-anisetted] REFUSE non-apple host: %s\n", host.UTF8String);
		return nil;
	}
	NSString *path = u.path.length ? u.path : @"/";
	if (u.query.length) path = [path stringByAppendingFormat:@"?%@", u.query];

	std::vector<struct in_addr> ips;
	auto servers = discover_ipv4_dns_servers();
	for (const auto &srv : servers) {
		if (g_stop) return nil;
		udp_dns_a_all(srv.c_str(), host.UTF8String, ips);
		size_t good = 0;
		for (const auto &ip : ips) {
			if (!is_bad_ip(ip)) good++;
		}
		if (good >= 2u) break;
	}
	if (g_stop) return nil;
	if (ips.empty()) {
		struct addrinfo hints, *res = NULL;
		memset(&hints, 0, sizeof(hints));
		hints.ai_family = AF_INET;
		hints.ai_socktype = SOCK_STREAM;
		if (getaddrinfo(host.UTF8String, "443", &hints, &res) == 0 && res) {
			for (struct addrinfo *p = res; p; p = p->ai_next) {
				push_unique_ip(ips, ((struct sockaddr_in *)p->ai_addr)->sin_addr);
			}
			freeaddrinfo(res);
		}
	}

	int fd = -1;
	SSLContextRef ssl = NULL;
	char ipbuf[64] = "";
	int tls_attempts = 0;
	/* Pass 1: try non-blacklisted IPs first (1.8s fast failover + TLS handshake failover);
	 * Pass 2: fallback to blacklisted IPs if all failed. */
	for (int pass = 0; pass < 2 && ssl == NULL && !g_stop; pass++) {
		for (const auto &ip : ips) {
			if (g_stop || tls_attempts >= 4) break;
			bool bad = is_bad_ip(ip);
			if ((pass == 0 && bad) || (pass == 1 && !bad)) continue;
			inet_ntop(AF_INET, &ip, ipbuf, sizeof(ipbuf));
			int cand_fd = connect_nonblock_ms(ip, 443, 1800);
			if (cand_fd < 0) {
				if (pass == 0) mark_bad_ip(ip);
				continue;
			}
			tls_attempts++;
			SSLContextRef cand_ssl = SSLCreateContext(NULL, kSSLClientSide, kSSLStreamType);
			if (!cand_ssl) {
				close(cand_fd);
				continue;
			}
			fd = cand_fd;
			SSLSetIOFuncs(cand_ssl, st_read, st_write);
			SSLSetConnection(cand_ssl, &fd);
			SSLSetPeerDomainName(cand_ssl, host.UTF8String, strlen(host.UTF8String));
			OSStatus hs = SSLHandshake(cand_ssl);
			if (hs != noErr) {
				fprintf(stderr, "[unixnu-anisetted] TLS handshake %s (%s) err=%d\n", host.UTF8String, ipbuf, (int)hs);
				CFRelease(cand_ssl);
				close(fd);
				fd = -1;
				if (pass == 0) mark_bad_ip(ip);
				continue;
			}
			ssl = cand_ssl;
			break;
		}
	}
	if (fd < 0 || ssl == NULL) {
		fprintf(stderr, "[unixnu-anisetted] connect/TLS failed for %s (%zu candidates)\n", host.UTF8String, ips.size());
		return nil;
	}

	NSMutableString *req = [NSMutableString stringWithFormat:@"%@ %@ HTTP/1.1\r\nHost: %@\r\nConnection: close\r\n", method, path, host];
	for (NSString *k in hdrs) {
		[req appendFormat:@"%@: %@\r\n", k, hdrs[k]];
	}
	if (body) {
		[req appendFormat:@"Content-Length: %lu\r\n", (unsigned long)body.length];
	}
	[req appendString:@"\r\n"];

	NSData *reqHdr = [req dataUsingEncoding:NSUTF8StringEncoding];
	size_t processed = 0;
	if (!reqHdr.length || SSLWrite(ssl, reqHdr.bytes, reqHdr.length, &processed) != noErr) {
		SSLClose(ssl); CFRelease(ssl); close(fd); return nil;
	}
	if (body.length > 0 && SSLWrite(ssl, body.bytes, body.length, &processed) != noErr) {
		SSLClose(ssl); CFRelease(ssl); close(fd); return nil;
	}

	NSMutableData *raw = [NSMutableData data];
	uint8_t buf[4096];
	int64_t read_deadline = rw_ani_monotonic_ms() + 20000LL;
	for (;;) {
		if (g_stop || rw_ani_monotonic_ms() >= read_deadline) {
			break;
		}
		size_t n = 0;
		OSStatus r = SSLRead(ssl, buf, sizeof(buf), &n);
		if (n > 0) {
			if (raw.length + n > 1048576u) break;
			[raw appendBytes:buf length:n];
		}
		if (r != noErr) {
			break;
		}
	}
	SSLClose(ssl);
	CFRelease(ssl);
	close(fd);

	const char *bytes = (const char *)raw.bytes;
	size_t len = raw.length;
	size_t hdr_end = 0u;
	if (!rw_ani_find_hdr_end(bytes, len, &hdr_end) || hdr_end < 4u) return nil;
	const char *sep = bytes + (hdr_end - 4u);
	long code = 0;
	if (!rw_ani_parse_http_status_line(bytes, (size_t)(sep - bytes), &code)) return nil;
	if (statusOut) *statusOut = code;
	NSString *hdrStr = [[NSString alloc] initWithBytes:bytes length:(size_t)(sep - bytes) encoding:NSISOLatin1StringEncoding];
	const uint8_t *bptr = (const uint8_t *)(sep + 4);
	size_t blen = len - hdr_end;
	if ([hdrStr.lowercaseString containsString:@"transfer-encoding: chunked"]) {
		std::vector<uint8_t> unchunked(blen > 0u ? blen : 1u);
		size_t out_len = 0u;
		if (!rw_ani_decode_chunked_bounds(bptr, blen, unchunked.data(), unchunked.size(), &out_len)) {
			return nil;
		}
		return [NSData dataWithBytes:unchunked.data() length:out_len];
	}
	return [NSData dataWithBytes:bptr length:blen];
}
#pragma clang diagnostic pop

/* ============================================================================
 * Persistent Clean-Room ADI State Manager
 * ============================================================================ */

struct AnisetteState {
	pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;
	std::string state_dir = RW_ANI_DEFAULT_STATE_DIR;
	apple_auth::HardwareId hw{};
	std::string device_id;
	std::string local_user_hash;
	std::string store_guid;
	std::string routing_info = RW_ANI_DEFAULT_RINFO;
	std::unique_ptr<apple_auth::Profile> profile;
	std::unique_ptr<apple_auth::Profile> store_profile;
	std::unordered_map<uint64_t, std::unique_ptr<apple_auth::Profile>> md_profiles;
	rw_prov_slot_meta_t prov_meta[RW_ANI_MAX_PROV_SESSIONS] = {};
	std::unique_ptr<apple_auth::ProvisioningSession> prov_sessions[RW_ANI_MAX_PROV_SESSIONS];
	uint32_t next_prov_sid = 1u;
	rw_ani_backoff_t gsa_backoff = { 0u, 0LL };
	rw_ani_backoff_t store_backoff = { 0u, 0LL };

	std::string meta_path(void) const { return state_dir + "/state.json"; }
	std::string prof_path(void) const { return state_dir + "/profile.bin"; }
	std::string store_prof_path(void) const { return state_dir + "/store_profile.bin"; }
	std::string md_prof_path(uint64_t dsid) const {
		char buf[128];
		snprintf(buf, sizeof(buf), "/md_%llu.bin", (unsigned long long)dsid);
		return state_dir + std::string(buf);
	}

	void sweep_prov_locked(int64_t now) {
		for (size_t i = 0u; i < RW_ANI_MAX_PROV_SESSIONS; i++) {
			if (rw_prov_slot_is_expired(&prov_meta[i], now)) {
				prov_meta[i].active = false;
				prov_meta[i].session_id = 0u;
				prov_meta[i].dsid = 0ULL;
				prov_sessions[i].reset();
			}
		}
	}

	void ensure_state_dir_locked(void) const {
		if (state_dir.empty()) return;
		std::string cur;
		cur.reserve(state_dir.size());
		for (size_t i = 0; i < state_dir.size(); i++) {
			cur.push_back(state_dir[i]);
			if (state_dir[i] == '/' && cur.size() > 1u) {
				std::string parent = cur.substr(0, cur.size() - 1u);
				(void)mkdir(parent.c_str(), 0755);
			}
		}
		(void)mkdir(state_dir.c_str(), 0700);
		(void)chmod(state_dir.c_str(), 0700);
	}

	void ensure_identity_locked(void) {
		if (device_id.empty() || local_user_hash.empty()) {
			arc4random_buf(hw.data(), hw.size());
			uint8_t lu_raw[32];
			arc4random_buf(lu_raw, sizeof(lu_raw));
			local_user_hash = bytes_to_hex(lu_raw, sizeof(lu_raw), true);
			device_id = [[[NSUUID UUID] UUIDString] UTF8String];
			routing_info = RW_ANI_DEFAULT_RINFO;
		}
		if (store_guid.empty()) {
			uint8_t g_raw[6];
			arc4random_buf(g_raw, sizeof(g_raw));
			store_guid = bytes_to_hex(g_raw, sizeof(g_raw), true);
		}
	}

	bool save_meta_locked(void) const {
		NSDictionary *d = @{
			@"hw_hex": rw_safe_nsstr(bytes_to_hex(hw.data(), hw.size(), false).c_str(), @""),
			@"device_id": rw_safe_nsstr(device_id.c_str(), @""),
			@"local_user_hash": rw_safe_nsstr(local_user_hash.c_str(), @""),
			@"store_guid": rw_safe_nsstr(store_guid.c_str(), @""),
			@"rinfo": rw_safe_nsstr(routing_info.c_str(), @RW_ANI_DEFAULT_RINFO),
		};
		NSData *json = [NSJSONSerialization dataWithJSONObject:d options:0 error:nil];
		if (!json.length) return false;
		return atomic_write_file(meta_path(), json.bytes, json.length, 0600);
	}

	void load_from_disk_locked(void) {
		std::vector<uint8_t> mb;
		if (!read_whole_file(meta_path(), mb, 16384u)) {
			return;
		}
		id obj = [NSJSONSerialization JSONObjectWithData:[NSData dataWithBytes:mb.data() length:mb.size()] options:0 error:nil];
		if (![obj isKindOfClass:[NSDictionary class]]) return;
		NSDictionary *d = (NSDictionary *)obj;
		NSString *hwHex = d[@"hw_hex"];
		NSString *devId = d[@"device_id"];
		NSString *lu = d[@"local_user_hash"];
		NSString *sg = d[@"store_guid"];
		NSString *ri = d[@"rinfo"];
		if (![hwHex isKindOfClass:[NSString class]] || ![devId isKindOfClass:[NSString class]] ||
		    ![lu isKindOfClass:[NSString class]]) {
			return;
		}
		apple_auth::HardwareId parsed_hw{};
		if (!hex_to_bytes(hwHex.UTF8String, parsed_hw.data(), parsed_hw.size())) return;
		hw = parsed_hw;
		device_id = devId.UTF8String;
		local_user_hash = lu.UTF8String;
		if ([sg isKindOfClass:[NSString class]] && sg.length > 0) {
			store_guid = sg.UTF8String;
		}
		if ([ri isKindOfClass:[NSString class]] && ri.length > 0) {
			routing_info = ri.UTF8String;
		}

		std::vector<uint8_t> pb;
		if (read_whole_file(prof_path(), pb, 65536u)) {
			try {
				auto p = apple_auth::Profile::import_file(
				    apple_auth::ByteView(pb.data(), pb.size()), hw, RW_ANI_PROFILE_NAME);
				profile = std::make_unique<apple_auth::Profile>(std::move(p));
				fprintf(stderr, "[unixnu-anisetted] loaded persisted ADI profile (%zu B, rinfo=%s)\n",
				    pb.size(), routing_info.c_str());
			} catch (const std::exception &e) {
				fprintf(stderr, "[unixnu-anisetted] persisted profile invalid (%s), will re-provision on demand\n", e.what());
				profile.reset();
			}
		}

		std::vector<uint8_t> spb;
		if (read_whole_file(store_prof_path(), spb, 65536u)) {
			try {
				auto sp = apple_auth::Profile::import_file(
				    apple_auth::ByteView(spb.data(), spb.size()), hw, RW_ANI_STORE_PROF_NAME);
				store_profile = std::make_unique<apple_auth::Profile>(std::move(sp));
				fprintf(stderr, "[unixnu-anisetted] loaded persisted Store AMD profile (%zu B)\n", spb.size());
			} catch (const std::exception &e) {
				fprintf(stderr, "[unixnu-anisetted] persisted Store profile invalid (%s), will re-provision on demand\n", e.what());
				store_profile.reset();
			}
		}
	}

	bool provision_locked(bool force_reset) {
		if (force_reset) {
			profile.reset();
			unlink(prof_path().c_str());
			rw_ani_backoff_on_success(&gsa_backoff);
		}
		if (profile) return true;
		int64_t now_ms = rw_ani_monotonic_ms();
		if (!force_reset && rw_ani_backoff_is_open(&gsa_backoff, now_ms)) {
			return false;
		}

		ensure_state_dir_locked();
		ensure_identity_locked();

		NSMutableDictionary *hdrs = [@{
			@"User-Agent": @RW_ANI_PROV_USER_AGENT,
			@"Content-Type": @"application/x-www-form-urlencoded",
			@"X-Mme-Device-Id": rw_safe_nsstr(device_id.c_str(), @""),
			@"X-Apple-I-MD-LU": rw_safe_nsstr(local_user_hash.c_str(), @""),
			@"X-MMe-Client-Info": @RW_ANI_PROV_CLIENT_INFO,
			@"X-Apple-Client-App-Name": @RW_ANI_PROV_APP_NAME,
			@"X-Apple-I-Client-Time": rw_safe_nsstr(iso_utc_now().c_str(), @""),
			@"X-Apple-I-TimeZone": @"UTC",
			@"X-Apple-Locale": @"en_US",
		} mutableCopy];

		long st = 0;
		NSData *bagData = https_apple_ipv4(@"GET", @"https://gsa.apple.com/grandslam/GsService2/lookup", hdrs, nil, &st);
		if (st != 200 || !bagData.length) {
			int64_t dms = rw_ani_backoff_on_failure(&gsa_backoff, rw_ani_monotonic_ms(), 2000LL, 30000LL);
			fprintf(stderr, "[unixnu-anisetted] lookup failed http=%ld (backoff=%lldms)\n", st, (long long)dms);
			return false;
		}
		NSDictionary *bagPl = [NSPropertyListSerialization propertyListWithData:bagData options:0 format:NULL error:nil];
		NSDictionary *urls = [bagPl isKindOfClass:[NSDictionary class]] ? bagPl[@"urls"] : nil;
		NSString *startUrl = [urls isKindOfClass:[NSDictionary class]] ? urls[@"midStartProvisioning"] : nil;
		NSString *endUrl = [urls isKindOfClass:[NSDictionary class]] ? urls[@"midFinishProvisioning"] : nil;
		if (![startUrl isKindOfClass:[NSString class]] || !startUrl.length ||
		    ![endUrl isKindOfClass:[NSString class]] || !endUrl.length) {
			(void)rw_ani_backoff_on_failure(&gsa_backoff, rw_ani_monotonic_ms(), 2000LL, 30000LL);
			fprintf(stderr, "[unixnu-anisetted] lookup missing provisioning URLs\n");
			return false;
		}

		hdrs[@"X-Apple-I-Client-Time"] = rw_safe_nsstr(iso_utc_now().c_str(), @"");
		NSString *startXml = @"<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n"
		    "<!DOCTYPE plist PUBLIC \"-//Apple//DTD PLIST 1.0//EN\" \"http://www.apple.com/DTDs/PropertyList-1.0.dtd\">\n"
		    "<plist version=\"1.0\"><dict><key>Header</key><dict/><key>Request</key><dict/></dict></plist>";
		NSData *spimResp = https_apple_ipv4(@"POST", startUrl, hdrs, [startXml dataUsingEncoding:NSUTF8StringEncoding], &st);
		if (st != 200 || !spimResp.length) {
			(void)rw_ani_backoff_on_failure(&gsa_backoff, rw_ani_monotonic_ms(), 2000LL, 30000LL);
			fprintf(stderr, "[unixnu-anisetted] midStartProvisioning failed http=%ld\n", st);
			return false;
		}
		NSDictionary *spimPl = [NSPropertyListSerialization propertyListWithData:spimResp options:0 format:NULL error:nil];
		NSDictionary *spimRespDict = [spimPl isKindOfClass:[NSDictionary class]] ? spimPl[@"Response"] : nil;
		NSString *spimB64 = [spimRespDict isKindOfClass:[NSDictionary class]] ? spimRespDict[@"spim"] : nil;
		NSData *spim = [spimB64 isKindOfClass:[NSString class]] ? [[NSData alloc] initWithBase64EncodedString:spimB64 options:0] : nil;
		if (!spim.length) {
			(void)rw_ani_backoff_on_failure(&gsa_backoff, rw_ani_monotonic_ms(), 2000LL, 30000LL);
			fprintf(stderr, "[unixnu-anisetted] missing spim\n");
			return false;
		}

		try {
			apple_auth::ProvisioningSession ps(
			    apple_auth::ByteView((const uint8_t *)spim.bytes, spim.length),
			    hw, (uint32_t)time(NULL), apple_auth::ProfilePlatform::mac);
			std::string cpimB64 = apple_auth::base64(ps.request());

			hdrs[@"X-Apple-I-Client-Time"] = rw_safe_nsstr(iso_utc_now().c_str(), @"");
			NSString *endXml = [NSString stringWithFormat:
			    @"<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n"
			    "<!DOCTYPE plist PUBLIC \"-//Apple//DTD PLIST 1.0//EN\" \"http://www.apple.com/DTDs/PropertyList-1.0.dtd\">\n"
			    "<plist version=\"1.0\"><dict><key>Header</key><dict/><key>Request</key><dict>"
			    "<key>cpim</key><string>%s</string></dict></dict></plist>", cpimB64.c_str()];
			NSData *endResp = https_apple_ipv4(@"POST", endUrl, hdrs, [endXml dataUsingEncoding:NSUTF8StringEncoding], &st);
			if (st != 200 || !endResp.length) {
				(void)rw_ani_backoff_on_failure(&gsa_backoff, rw_ani_monotonic_ms(), 2000LL, 30000LL);
				fprintf(stderr, "[unixnu-anisetted] midFinishProvisioning failed http=%ld\n", st);
				return false;
			}
			NSDictionary *endPl = [NSPropertyListSerialization propertyListWithData:endResp options:0 format:NULL error:nil];
			NSDictionary *er = [endPl isKindOfClass:[NSDictionary class]] ? endPl[@"Response"] : nil;
			NSString *ptmB64 = [er isKindOfClass:[NSDictionary class]] ? er[@"ptm"] : nil;
			NSString *tkB64 = [er isKindOfClass:[NSDictionary class]] ? er[@"tk"] : nil;
			NSString *ri = [er isKindOfClass:[NSDictionary class]] ? er[@"X-Apple-I-MD-RINFO"] : nil;
			NSData *ptm = [ptmB64 isKindOfClass:[NSString class]] ? [[NSData alloc] initWithBase64EncodedString:ptmB64 options:0] : nil;
			NSData *tk = [tkB64 isKindOfClass:[NSString class]] ? [[NSData alloc] initWithBase64EncodedString:tkB64 options:0] : nil;
			if (!ptm.length || tk.length != 16) {
				(void)rw_ani_backoff_on_failure(&gsa_backoff, rw_ani_monotonic_ms(), 2000LL, 30000LL);
				fprintf(stderr, "[unixnu-anisetted] invalid ptm/tk\n");
				return false;
			}

			apple_auth::Block tkBlk{};
			memcpy(tkBlk.data(), tk.bytes, 16);
			auto p = ps.finish(apple_auth::ByteView((const uint8_t *)ptm.bytes, ptm.length), tkBlk);
			auto blob = p.export_file(hw, RW_ANI_PROFILE_NAME);

			if ([ri isKindOfClass:[NSString class]] && ri.length > 0) {
				routing_info = ri.UTF8String;
			} else {
				routing_info = RW_ANI_DEFAULT_RINFO;
			}
			(void)save_meta_locked();
			(void)atomic_write_file(prof_path(), blob.data(), blob.size(), 0600);
			profile = std::make_unique<apple_auth::Profile>(std::move(p));
			rw_ani_backoff_on_success(&gsa_backoff);
			fprintf(stderr, "[unixnu-anisetted] provisioned OK (blob=%zu B, rinfo=%s)\n",
			    blob.size(), routing_info.c_str());
			return true;
		} catch (const std::exception &e) {
			(void)rw_ani_backoff_on_failure(&gsa_backoff, rw_ani_monotonic_ms(), 2000LL, 30000LL);
			fprintf(stderr, "[unixnu-anisetted] provision exception: %s\n", e.what());
			return false;
		}
	}

	std::string build_headers_json(bool force_reprovision) {
		pthread_mutex_lock(&mu);
		bool ok = provision_locked(force_reprovision);
		std::string out;
		if (ok && profile) {
			try {
				std::string mid = profile->machine_id_header();
				std::string otp = profile->otp_header(apple_auth::time_counter(time(NULL)));
				std::string now = iso_utc_now();
				NSDictionary *d = @{
					@"X-Apple-I-MD": rw_safe_nsstr(otp.c_str(), @""),
					@"X-Apple-I-MD-M": rw_safe_nsstr(mid.c_str(), @""),
					@"X-Apple-I-MD-RINFO": rw_safe_nsstr(routing_info.c_str(), @RW_ANI_DEFAULT_RINFO),
					@"X-Apple-I-MD-LU": rw_safe_nsstr(local_user_hash.c_str(), @""),
					@"X-Apple-I-Client-Time": rw_safe_nsstr(now.c_str(), @""),
					@"X-Apple-I-TimeZone": @"UTC",
					@"X-Apple-Locale": @"en_US",
					@"X-UniXNU-GSA-Client-Info": @RW_ANI_PROV_CLIENT_INFO,
					@"X-UniXNU-GSA-Device-Id": rw_safe_nsstr(device_id.c_str(), @""),
				};
				NSData *json = [NSJSONSerialization dataWithJSONObject:d options:0 error:nil];
				if (json.length) {
					out.assign((const char *)json.bytes, json.length);
				}
			} catch (const std::exception &e) {
				fprintf(stderr, "[unixnu-anisetted] otp error: %s\n", e.what());
			}
		}
		pthread_mutex_unlock(&mu);
		return out;
	}

	bool provision_store_locked(bool force_reset) {
		if (force_reset) {
			store_profile.reset();
			unlink(store_prof_path().c_str());
			rw_ani_backoff_on_success(&store_backoff);
		}
		if (store_profile) return true;
		int64_t now_ms = rw_ani_monotonic_ms();
		if (!force_reset && rw_ani_backoff_is_open(&store_backoff, now_ms)) {
			return false;
		}

		ensure_state_dir_locked();
		ensure_identity_locked();

		NSMutableDictionary *hdrs = [@{
			@"User-Agent": @RW_ANI_PROV_USER_AGENT,
			@"Content-Type": @"application/x-www-form-urlencoded",
			@"X-Mme-Device-Id": rw_safe_nsstr(device_id.c_str(), @""),
			@"X-Apple-I-MD-LU": rw_safe_nsstr(local_user_hash.c_str(), @""),
			@"X-MMe-Client-Info": @RW_ANI_PROV_CLIENT_INFO,
			@"X-Apple-Client-App-Name": @RW_ANI_PROV_APP_NAME,
			@"X-Apple-I-Client-Time": rw_safe_nsstr(iso_utc_now().c_str(), @""),
			@"X-Apple-I-TimeZone": @"UTC",
			@"X-Apple-Locale": @"en_US",
		} mutableCopy];

		long st = 0;
		NSData *bagData = https_apple_ipv4(@"GET", @"https://gsa.apple.com/grandslam/GsService2/lookup", hdrs, nil, &st);
		if (st != 200 || !bagData.length) {
			int64_t dms = rw_ani_backoff_on_failure(&store_backoff, rw_ani_monotonic_ms(), 2000LL, 30000LL);
			fprintf(stderr, "[unixnu-anisetted] store lookup failed http=%ld (backoff=%lldms)\n", st, (long long)dms);
			return false;
		}
		NSDictionary *bagPl = [NSPropertyListSerialization propertyListWithData:bagData options:0 format:NULL error:nil];
		NSDictionary *urls = [bagPl isKindOfClass:[NSDictionary class]] ? bagPl[@"urls"] : nil;
		NSString *startUrl = [urls isKindOfClass:[NSDictionary class]] ? urls[@"midStartProvisioning"] : nil;
		if (![startUrl isKindOfClass:[NSString class]] || !startUrl.length) {
			(void)rw_ani_backoff_on_failure(&store_backoff, rw_ani_monotonic_ms(), 2000LL, 30000LL);
			return false;
		}

		hdrs[@"X-Apple-I-Client-Time"] = rw_safe_nsstr(iso_utc_now().c_str(), @"");
		NSString *startXml = @"<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n"
		    "<!DOCTYPE plist PUBLIC \"-//Apple//DTD PLIST 1.0//EN\" \"http://www.apple.com/DTDs/PropertyList-1.0.dtd\">\n"
		    "<plist version=\"1.0\"><dict><key>Header</key><dict/><key>Request</key><dict/></dict></plist>";
		NSData *spimResp = https_apple_ipv4(@"POST", startUrl, hdrs, [startXml dataUsingEncoding:NSUTF8StringEncoding], &st);
		if (st != 200 || !spimResp.length) {
			(void)rw_ani_backoff_on_failure(&store_backoff, rw_ani_monotonic_ms(), 2000LL, 30000LL);
			fprintf(stderr, "[unixnu-anisetted] store midStartProvisioning failed http=%ld\n", st);
			return false;
		}
		NSDictionary *spimPl = [NSPropertyListSerialization propertyListWithData:spimResp options:0 format:NULL error:nil];
		NSDictionary *spimRespDict = [spimPl isKindOfClass:[NSDictionary class]] ? spimPl[@"Response"] : nil;
		NSString *spimB64 = [spimRespDict isKindOfClass:[NSDictionary class]] ? spimRespDict[@"spim"] : nil;
		NSData *spim = [spimB64 isKindOfClass:[NSString class]] ? [[NSData alloc] initWithBase64EncodedString:spimB64 options:0] : nil;
		if (!spim.length) {
			(void)rw_ani_backoff_on_failure(&store_backoff, rw_ani_monotonic_ms(), 2000LL, 30000LL);
			return false;
		}

		try {
			apple_auth::ProvisioningSession ps(
			    apple_auth::ByteView((const uint8_t *)spim.bytes, spim.length),
			    hw, (uint32_t)time(NULL), apple_auth::ProfileKind::store);
			std::string cpimB64 = apple_auth::base64(ps.request());

			NSDictionary *storeHdrs = @{
				@"User-Agent": @RW_ANI_STORE_USER_AGENT,
				@"Content-Type": @"application/x-apple-plist",
				@"Accept-Language": @"en-US",
			};
			NSString *endXml = [NSString stringWithFormat:
			    @"<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n"
			    "<!DOCTYPE plist PUBLIC \"-//Apple//DTD PLIST 1.0//EN\" \"http://www.apple.com/DTDs/PropertyList-1.0.dtd\">\n"
			    "<plist version=\"1.0\"><dict>"
			    "<key>clientData</key><string>%s</string>"
			    "<key>guid</key><string>%s</string>"
			    "</dict></plist>", cpimB64.c_str(), store_guid.c_str()];
			NSData *endResp = https_apple_ipv4(@"POST", @RW_ANI_STORE_FINISH_URL, storeHdrs,
			    [endXml dataUsingEncoding:NSUTF8StringEncoding], &st);
			if (st != 200 || !endResp.length) {
				(void)rw_ani_backoff_on_failure(&store_backoff, rw_ani_monotonic_ms(), 2000LL, 30000LL);
				fprintf(stderr, "[unixnu-anisetted] store amd-finish-provisioning failed http=%ld\n", st);
				return false;
			}
			NSDictionary *endPl = [NSPropertyListSerialization propertyListWithData:endResp options:0 format:NULL error:nil];
			NSString *siB64 = [endPl isKindOfClass:[NSDictionary class]] ? endPl[@"settingInfo"] : nil;
			NSString *tkB64 = [endPl isKindOfClass:[NSDictionary class]] ? endPl[@"transportKey"] : nil;
			NSData *si = [siB64 isKindOfClass:[NSString class]] ? [[NSData alloc] initWithBase64EncodedString:siB64 options:0] : nil;
			NSData *tk = [tkB64 isKindOfClass:[NSString class]] ? [[NSData alloc] initWithBase64EncodedString:tkB64 options:0] : nil;
			if (!si.length || tk.length != 16) {
				(void)rw_ani_backoff_on_failure(&store_backoff, rw_ani_monotonic_ms(), 2000LL, 30000LL);
				fprintf(stderr, "[unixnu-anisetted] store invalid settingInfo/transportKey\n");
				return false;
			}

			apple_auth::Block tkBlk{};
			memcpy(tkBlk.data(), tk.bytes, 16);
			auto p = ps.finish(apple_auth::ByteView((const uint8_t *)si.bytes, si.length), tkBlk);
			auto blob = p.export_file(hw, RW_ANI_STORE_PROF_NAME);
			(void)save_meta_locked();
			(void)atomic_write_file(store_prof_path(), blob.data(), blob.size(), 0600);
			store_profile = std::make_unique<apple_auth::Profile>(std::move(p));
			rw_ani_backoff_on_success(&store_backoff);
			fprintf(stderr, "[unixnu-anisetted] provisioned Store AMD OK (blob=%zu B)\n", blob.size());
			return true;
		} catch (const std::exception &e) {
			(void)rw_ani_backoff_on_failure(&store_backoff, rw_ani_monotonic_ms(), 2000LL, 30000LL);
			fprintf(stderr, "[unixnu-anisetted] store provision exception: %s\n", e.what());
			return false;
		}
	}

	std::string build_store_headers_json(bool force_reprovision) {
		pthread_mutex_lock(&mu);
		bool ok = provision_store_locked(force_reprovision);
		std::string out;
		if (ok && store_profile) {
			try {
				std::string mid = store_profile->machine_id_header();
				std::string otp = store_profile->otp_header(apple_auth::time_counter(time(NULL)));
				NSDictionary *d = @{
					@"X-Apple-AMD": rw_safe_nsstr(otp.c_str(), @""),
					@"X-Apple-AMD-M": rw_safe_nsstr(mid.c_str(), @""),
					@"X-Apple-AMD-RINFO": rw_safe_nsstr(routing_info.c_str(), @RW_ANI_DEFAULT_RINFO),
				};
				NSData *json = [NSJSONSerialization dataWithJSONObject:d options:0 error:nil];
				if (json.length) {
					out.assign((const char *)json.bytes, json.length);
				}
			} catch (const std::exception &e) {
				fprintf(stderr, "[unixnu-anisetted] store otp error: %s\n", e.what());
			}
		}
		pthread_mutex_unlock(&mu);
		return out;
	}

	std::string build_kbsync_json(uint64_t dsid, const std::string &hw_hex_opt) {
		if (dsid == 0ULL) return "";
		std::string guid_hex;
		pthread_mutex_lock(&mu);
		bool had_guid = !store_guid.empty();
		ensure_identity_locked();
		if (!had_guid) {
			ensure_state_dir_locked();
			(void)save_meta_locked();
		}
		guid_hex = store_guid;
		pthread_mutex_unlock(&mu);

		std::vector<uint8_t> hw_bytes;
		std::string used_hex;
		if (hw_hex_opt.size() == 12u || hw_hex_opt.size() == 40u) {
			hw_bytes.resize(hw_hex_opt.size() / 2u);
			if (hex_to_bytes(hw_hex_opt.c_str(), hw_bytes.data(), hw_bytes.size())) {
				used_hex = hw_hex_opt;
			} else {
				hw_bytes.clear();
			}
		}
		if (hw_bytes.empty()) {
			hw_bytes.resize(6u);
			if (!hex_to_bytes(guid_hex.c_str(), hw_bytes.data(), 6u)) {
				return "";
			}
			used_hex = guid_hex;
		}
		try {
			auto pkt = apple_auth::generate_kbsync(dsid, apple_auth::ByteView(hw_bytes.data(), hw_bytes.size()));
			std::string b64 = apple_auth::base64(pkt);
			NSDictionary *d = @{
				@"kbsync": rw_safe_nsstr(b64.c_str(), @""),
				@"bytes": @(pkt.size()),
				@"dsid": [NSString stringWithFormat:@"%llu", (unsigned long long)dsid],
				@"guid": rw_safe_nsstr(used_hex.c_str(), @""),
			};
			NSData *json = [NSJSONSerialization dataWithJSONObject:d options:0 error:nil];
			if (json.length) {
				return std::string((const char *)json.bytes, json.length);
			}
		} catch (const std::exception &e) {
			fprintf(stderr, "[unixnu-anisetted] kbsync error: %s\n", e.what());
		}
		return "";
	}

	apple_auth::Profile *load_md_profile_locked(uint64_t dsid) {
		if (dsid == 0ULL || dsid == UINT64_MAX || dsid == (UINT64_MAX - 1ULL)) return nullptr;
		auto it = md_profiles.find(dsid);
		if (it != md_profiles.end() && it->second) {
			return it->second.get();
		}
		std::vector<uint8_t> mb;
		if (!read_whole_file(md_prof_path(dsid), mb, 65536u)) {
			return nullptr;
		}
		try {
			auto p = apple_auth::Profile::import_file(
			    apple_auth::ByteView(mb.data(), mb.size()), hw, RW_ANI_STORE_PROF_NAME);
			if (md_profiles.size() >= RW_ANI_MAX_MD_CACHE) {
				md_profiles.erase(md_profiles.begin());
			}
			auto up = std::make_unique<apple_auth::Profile>(std::move(p));
			apple_auth::Profile *raw = up.get();
			md_profiles[dsid] = std::move(up);
			fprintf(stderr, "[unixnu-anisetted] loaded persisted MD profile (dsid=%llu, %zu B)\n",
			    (unsigned long long)dsid, mb.size());
			return raw;
		} catch (const std::exception &e) {
			fprintf(stderr, "[unixnu-anisetted] persisted MD profile invalid (dsid=%llu: %s)\n",
			    (unsigned long long)dsid, e.what());
			unlink(md_prof_path(dsid).c_str());
			return nullptr;
		}
	}

	int build_md_headers_json(uint64_t dsid, std::string &out_json) {
		out_json.clear();
		pthread_mutex_lock(&mu);
		apple_auth::Profile *p = load_md_profile_locked(dsid);
		if (!p) {
			pthread_mutex_unlock(&mu);
			out_json = "{\"provisioned\":false}";
			return 404;
		}
		int status = 500;
		try {
			std::string mid = p->machine_id_header();
			std::string otp = p->otp_header(apple_auth::time_counter(time(NULL)));
			NSDictionary *d = @{
				@"X-Apple-MD": rw_safe_nsstr(otp.c_str(), @""),
				@"X-Apple-MD-M": rw_safe_nsstr(mid.c_str(), @""),
			};
			NSData *json = [NSJSONSerialization dataWithJSONObject:d options:0 error:nil];
			if (json.length) {
				out_json.assign((const char *)json.bytes, json.length);
				status = 200;
			}
		} catch (const std::exception &e) {
			fprintf(stderr, "[unixnu-anisetted] md otp error (dsid=%llu): %s\n",
			    (unsigned long long)dsid, e.what());
			out_json = "{\"error\":\"md_otp_failed\"}";
		}
		pthread_mutex_unlock(&mu);
		return status;
	}

	int start_provisioning_json(uint64_t dsid, bool is_store_amd,
	    const std::vector<uint8_t> &req_body, std::string &out_json) {
		out_json.clear();
		std::vector<uint8_t> spim_bytes;
		if (req_body.empty()) {
			out_json = "{\"error\":\"empty_spim\"}";
			return 400;
		}
		if (req_body[0] == '{') {
			NSData *raw = [NSData dataWithBytes:req_body.data() length:req_body.size()];
			id obj = [NSJSONSerialization JSONObjectWithData:raw options:0 error:nil];
			NSString *b64 = [obj isKindOfClass:[NSDictionary class]] ? ((NSDictionary *)obj)[@"spim"] : nil;
			NSData *dec = [b64 isKindOfClass:[NSString class]]
			    ? [[NSData alloc] initWithBase64EncodedString:b64 options:NSDataBase64DecodingIgnoreUnknownCharacters] : nil;
			if (dec.length == 0) {
				out_json = "{\"error\":\"invalid_spim_json\"}";
				return 400;
			}
			spim_bytes.assign((const uint8_t *)dec.bytes, (const uint8_t *)dec.bytes + dec.length);
		} else {
			spim_bytes = req_body;
		}
		if (spim_bytes.size() < 64u || spim_bytes.size() > 4096u) {
			out_json = "{\"error\":\"invalid_spim_size\"}";
			return 400;
		}

		pthread_mutex_lock(&mu);
		ensure_state_dir_locked();
		bool had_id = !device_id.empty();
		ensure_identity_locked();
		if (!had_id) {
			(void)save_meta_locked();
		}
		int64_t now = (int64_t)time(NULL);
		sweep_prov_locked(now);
		uint64_t eff_dsid = is_store_amd ? UINT64_MAX : dsid;
		int status = 500;
		try {
			auto ps = std::make_unique<apple_auth::ProvisioningSession>(
			    apple_auth::ByteView(spim_bytes.data(), spim_bytes.size()),
			    hw, (uint32_t)now, eff_dsid);
			std::string cpim_b64 = apple_auth::base64(ps->request());
			size_t slot = rw_prov_pick_slot(prov_meta, RW_ANI_MAX_PROV_SESSIONS, now);
			uint32_t sid = rw_prov_next_sid(&next_prov_sid);
			prov_sessions[slot].reset();
			prov_sessions[slot] = std::move(ps);
			prov_meta[slot].session_id = sid;
			prov_meta[slot].dsid = eff_dsid;
			prov_meta[slot].created_at = now;
			prov_meta[slot].is_store_amd = is_store_amd;
			prov_meta[slot].active = true;

			NSDictionary *d = @{
				@"session_id": @(sid),
				@"cpim": rw_safe_nsstr(cpim_b64.c_str(), @""),
			};
			NSData *json = [NSJSONSerialization dataWithJSONObject:d options:0 error:nil];
			if (json.length) {
				out_json.assign((const char *)json.bytes, json.length);
				status = 200;
				fprintf(stderr, "[unixnu-anisetted] %s start OK (dsid=%llu sid=%u spim=%zu B)\n",
				    is_store_amd ? "store" : "md", (unsigned long long)eff_dsid, sid, spim_bytes.size());
			}
		} catch (const std::exception &e) {
			fprintf(stderr, "[unixnu-anisetted] %s start exception (dsid=%llu): %s\n",
			    is_store_amd ? "store" : "md", (unsigned long long)eff_dsid, e.what());
			NSDictionary *ed = @{
				@"error": @"start_failed",
				@"detail": rw_safe_nsstr(e.what(), @"exception"),
			};
			NSData *ej = [NSJSONSerialization dataWithJSONObject:ed options:0 error:nil];
			out_json = ej.length ? std::string((const char *)ej.bytes, ej.length) : "{\"error\":\"start_failed\"}";
			status = 400;
		}
		pthread_mutex_unlock(&mu);
		return status;
	}

	int finish_provisioning_json(uint64_t dsid, bool is_store_amd, uint32_t sid,
	    const std::vector<uint8_t> &req_body, std::string &out_json) {
		out_json.clear();
		if (req_body.empty()) {
			out_json = "{\"error\":\"empty_body\"}";
			return 400;
		}
		NSData *raw = [NSData dataWithBytes:req_body.data() length:req_body.size()];
		id obj = [NSJSONSerialization JSONObjectWithData:raw options:0 error:nil];
		if (![obj isKindOfClass:[NSDictionary class]]) {
			out_json = "{\"error\":\"invalid_json\"}";
			return 400;
		}
		NSDictionary *dict = (NSDictionary *)obj;
		NSString *siB64 = [dict[@"settingInfo"] isKindOfClass:[NSString class]] ? dict[@"settingInfo"] : nil;
		NSString *tkB64 = [dict[@"transportKey"] isKindOfClass:[NSString class]] ? dict[@"transportKey"] : nil;
		NSData *si = siB64.length ? [[NSData alloc] initWithBase64EncodedString:siB64 options:NSDataBase64DecodingIgnoreUnknownCharacters] : nil;
		NSData *tk = tkB64.length ? [[NSData alloc] initWithBase64EncodedString:tkB64 options:NSDataBase64DecodingIgnoreUnknownCharacters] : nil;
		if (!si.length || tk.length != 16) {
			out_json = "{\"error\":\"invalid_settingInfo_or_transportKey\"}";
			return 400;
		}
		apple_auth::Block tkBlk{};
		memcpy(tkBlk.data(), tk.bytes, 16);

		pthread_mutex_lock(&mu);
		int64_t now = (int64_t)time(NULL);
		sweep_prov_locked(now);
		uint64_t eff_dsid = is_store_amd ? UINT64_MAX : dsid;
		int idx = rw_prov_find_slot(prov_meta, RW_ANI_MAX_PROV_SESSIONS, sid, eff_dsid, is_store_amd, now);
		if (idx < 0 || !prov_sessions[idx]) {
			pthread_mutex_unlock(&mu);
			out_json = "{\"error\":\"session_not_found\"}";
			return 404;
		}
		int status = 500;
		try {
			auto p = prov_sessions[idx]->finish(
			    apple_auth::ByteView((const uint8_t *)si.bytes, si.length), tkBlk);
			auto blob = p.export_file(hw, RW_ANI_STORE_PROF_NAME);
			(void)save_meta_locked();
			if (is_store_amd) {
				(void)atomic_write_file(store_prof_path(), blob.data(), blob.size(), 0600);
				store_profile = std::make_unique<apple_auth::Profile>(std::move(p));
			} else {
				(void)atomic_write_file(md_prof_path(dsid), blob.data(), blob.size(), 0600);
				if (md_profiles.size() >= RW_ANI_MAX_MD_CACHE && md_profiles.find(dsid) == md_profiles.end()) {
					md_profiles.erase(md_profiles.begin());
				}
				md_profiles[dsid] = std::make_unique<apple_auth::Profile>(std::move(p));
			}
			prov_sessions[idx].reset();
			prov_meta[idx].active = false;
			prov_meta[idx].session_id = 0u;
			prov_meta[idx].dsid = 0ULL;
			fprintf(stderr, "[unixnu-anisetted] %s finish OK (dsid=%llu sid=%u blob=%zu B)\n",
			    is_store_amd ? "store" : "md", (unsigned long long)eff_dsid, sid, blob.size());
			out_json = "{\"status\":\"ok\"}";
			status = 200;
		} catch (const std::exception &e) {
			fprintf(stderr, "[unixnu-anisetted] %s finish exception (dsid=%llu sid=%u): %s\n",
			    is_store_amd ? "store" : "md", (unsigned long long)eff_dsid, sid, e.what());
			prov_sessions[idx].reset();
			prov_meta[idx].active = false;
			prov_meta[idx].session_id = 0u;
			prov_meta[idx].dsid = 0ULL;
			NSDictionary *ed = @{
				@"error": @"finish_failed",
				@"detail": rw_safe_nsstr(e.what(), @"exception"),
			};
			NSData *ej = [NSJSONSerialization dataWithJSONObject:ed options:0 error:nil];
			out_json = ej.length ? std::string((const char *)ej.bytes, ej.length) : "{\"error\":\"finish_failed\"}";
			status = 500;
		}
		pthread_mutex_unlock(&mu);
		return status;
	}

	void erase_md_profile(uint64_t dsid) {
		pthread_mutex_lock(&mu);
		md_profiles.erase(dsid);
		unlink(md_prof_path(dsid).c_str());
		for (size_t i = 0u; i < RW_ANI_MAX_PROV_SESSIONS; i++) {
			if (prov_meta[i].active && !prov_meta[i].is_store_amd && prov_meta[i].dsid == dsid) {
				prov_meta[i].active = false;
				prov_meta[i].session_id = 0u;
				prov_meta[i].dsid = 0ULL;
				prov_sessions[i].reset();
			}
		}
		pthread_mutex_unlock(&mu);
		fprintf(stderr, "[unixnu-anisetted] erased MD profile (dsid=%llu)\n", (unsigned long long)dsid);
	}

	void erase_store_profile(void) {
		pthread_mutex_lock(&mu);
		store_profile.reset();
		unlink(store_prof_path().c_str());
		rw_ani_backoff_on_success(&store_backoff);
		for (size_t i = 0u; i < RW_ANI_MAX_PROV_SESSIONS; i++) {
			if (prov_meta[i].active && prov_meta[i].is_store_amd) {
				prov_meta[i].active = false;
				prov_meta[i].session_id = 0u;
				prov_meta[i].dsid = 0ULL;
				prov_sessions[i].reset();
			}
		}
		pthread_mutex_unlock(&mu);
		fprintf(stderr, "[unixnu-anisetted] erased Store AMD profile\n");
	}

	std::string build_health_json(void) {
		pthread_mutex_lock(&mu);
		bool prov = (profile != nullptr);
		bool sprov = (store_profile != nullptr);
		size_t md_cnt = md_profiles.size();
		std::string ri = rw_json_escape(routing_info);
		pthread_mutex_unlock(&mu);
		std::string ver = rw_json_escape(apple_auth::version() ? apple_auth::version() : "unknown");
		std::string out;
		out.reserve(256u + ri.size() + ver.size());
		char head[160];
		snprintf(head, sizeof(head),
		    "{\"status\":\"ok\",\"provisioned\":%s,\"store_provisioned\":%s,\"md_v1\":true,\"md_count\":%zu,\"kbsync\":true,\"rinfo\":\"",
		    prov ? "true" : "false", sprov ? "true" : "false", md_cnt);
		out += head;
		out += ri;
		out += "\",\"version\":\"";
		out += ver;
		out += "\"}";
		return out;
	}
};

static AnisetteState g_state;

/* ============================================================================
 * Zero-Power Event-Driven FairPlay Auto-Decryptor (kqueue EVFILT_VNODE)
 * ============================================================================ */

struct FairPlayAutoDecrypt {
	pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;
	pthread_mutex_t scan_mu = PTHREAD_MUTEX_INITIALIZER;
	pthread_mutex_t log_mu = PTHREAD_MUTEX_INITIALIZER;
	std::string cred_dir = RW_FPDEC_CRED_DIR_DEFAULT;
	std::string apps_root = RW_FPDEC_APPS_ROOT_DEFAULT;
	std::string fpdec_bin = RW_FPDEC_BIN_DEFAULT;
	std::string ldid_bin = RW_FPDEC_LDID_DEFAULT;
	std::string log_path = RW_FPDEC_LOG_PATH_DEFAULT;

	bool watcher_active = false;
	bool thread_started = false;
	pthread_t watch_tid{};
	int kq_fd = -1;

	uint64_t scans_total = 0ULL;
	int64_t last_scan_ts = 0;
	int last_scan_rc = 0;
	std::string last_summary = "{\"status\":\"idle\"}";

	void ensure_cred_dir(void) {
		size_t sl = cred_dir.rfind('/');
		if (sl != std::string::npos && sl > 0u) {
			std::string parent = cred_dir.substr(0, sl);
			(void)mkdir(parent.c_str(), 0755);
		}
		(void)mkdir(cred_dir.c_str(), 0700);
		struct stat st;
		if (lstat(cred_dir.c_str(), &st) == 0 && !S_ISLNK(st.st_mode) && S_ISDIR(st.st_mode)) {
			(void)chmod(cred_dir.c_str(), 0700);
		}
	}

	size_t list_credentials(std::vector<std::string> &selectors_out) {
		selectors_out.clear();
		struct stat dst;
		if (lstat(cred_dir.c_str(), &dst) != 0 || S_ISLNK(dst.st_mode) || !S_ISDIR(dst.st_mode)) {
			return 0u;
		}
		DIR *d = opendir(cred_dir.c_str());
		if (d == NULL) return 0u;
		size_t count = 0u;
		struct dirent *de;
		while ((de = readdir(d)) != NULL && count < 32u) {
			if (!rw_fpdec_is_cred_filename(de->d_name)) continue;
			std::string full = cred_dir + "/" + de->d_name;
			struct stat fst;
			if (lstat(full.c_str(), &fst) != 0 || S_ISLNK(fst.st_mode) || !S_ISREG(fst.st_mode) ||
			    fst.st_size <= 0 || fst.st_size > 8192) {
				continue;
			}
			count++;
			char sel[18] = "";
			bool got_sel = false;
			if (fst.st_size == (off_t)RW_FPDEC_MODEL_V2_SIZE) {
				int fd = open(full.c_str(), O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC);
				if (fd >= 0) {
					uint8_t hdr56[56];
					ssize_t nr = pread(fd, hdr56, sizeof(hdr56), 0);
					close(fd);
					if (nr == (ssize_t)sizeof(hdr56)) {
						got_sel = rw_fpdec_extract_fpsenr2_selector(hdr56, (size_t)fst.st_size, sel);
					}
				}
			}
			if (!got_sel) {
				got_sel = rw_fpdec_extract_selector_from_filename(de->d_name, sel);
			}
			std::string s = got_sel ? std::string(sel) : std::string("any");
			bool dup = false;
			for (const auto &ex : selectors_out) {
				if (ex == s) { dup = true; break; }
			}
			if (!dup) selectors_out.push_back(s);
		}
		closedir(d);
		return count;
	}

	void append_summary_log(const char *line, size_t len) {
		if (line == NULL || len == 0u) return;
		if (len > RW_FPDEC_LOG_MAX_BYTES) len = RW_FPDEC_LOG_MAX_BYTES;
		int cfd = open("/dev/console", O_WRONLY | O_APPEND | O_NOCTTY | O_NONBLOCK | O_CLOEXEC);
		if (cfd >= 0) {
			(void)write(cfd, line, len);
			close(cfd);
		}
		pthread_mutex_lock(&log_mu);
		int lfd = open(log_path.c_str(), O_RDWR | O_CREAT | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC, 0644);
		if (lfd >= 0) {
			struct stat st;
			if (fstat(lfd, &st) == 0 && S_ISREG(st.st_mode) && st.st_size >= 0) {
				size_t cur = (size_t)st.st_size;
				if (cur > RW_FPDEC_LOG_MAX_BYTES || len > RW_FPDEC_LOG_MAX_BYTES - cur) {
					size_t keep_cap = (len < RW_FPDEC_LOG_TAIL_KEEP_BYTES)
					    ? (RW_FPDEC_LOG_TAIL_KEEP_BYTES - len) : 0u;
					size_t read_sz = (cur <= RW_FPDEC_LOG_MAX_BYTES) ? cur : RW_FPDEC_LOG_MAX_BYTES;
					off_t read_off = (off_t)(cur - read_sz);
					size_t kept_len = 0u;
					if (keep_cap > 0u && read_sz > 0u) {
						std::vector<uint8_t> tmp(read_sz);
						size_t got = 0u;
						while (got < read_sz) {
							ssize_t nr = pread(lfd, tmp.data() + got, read_sz - got, read_off + (off_t)got);
							if (nr < 0 && errno == EINTR) continue;
							if (nr <= 0) break;
							got += (size_t)nr;
						}
						if (got > 0u) {
							size_t tail_off = rw_fpdec_log_tail_offset(tmp.data(), got, keep_cap);
							size_t tail_len = got - tail_off;
							size_t written = 0u;
							while (written < tail_len) {
								ssize_t nw = pwrite(lfd, tmp.data() + tail_off + written,
								    tail_len - written, (off_t)written);
								if (nw < 0 && errno == EINTR) continue;
								if (nw <= 0) break;
								written += (size_t)nw;
							}
							if (written == tail_len) {
								kept_len = tail_len;
							}
						}
					}
					if (ftruncate(lfd, (off_t)kept_len) != 0) {
						(void)ftruncate(lfd, 0);
						kept_len = 0u;
					}
					(void)lseek(lfd, (off_t)kept_len, SEEK_SET);
				} else {
					(void)lseek(lfd, 0, SEEK_END);
				}
				size_t w = 0u;
				while (w < len) {
					ssize_t nw = write(lfd, line + w, len - w);
					if (nw < 0 && errno == EINTR) continue;
					if (nw <= 0) break;
					w += (size_t)nw;
				}
			}
			close(lfd);
		}
		pthread_mutex_unlock(&log_mu);
	}

	void sync_armed_marker(size_t cred_cnt, bool bin_ok) {
		std::string marker = apps_root + "/" + RW_FPDEC_ARMED_MARKER_NAME;
		if (rw_fpdec_should_spawn_scan(cred_cnt, bin_ok)) {
			int fd = open(marker.c_str(), O_WRONLY | O_CREAT | O_TRUNC | O_NOFOLLOW | O_CLOEXEC, 0644);
			if (fd >= 0) {
				struct stat st;
				if (fstat(fd, &st) == 0 && S_ISREG(st.st_mode)) {
					(void)fchmod(fd, 0644);
					const char body[] = "1\n";
					ssize_t ignored = write(fd, body, sizeof(body) - 1u);
					(void)ignored;
				}
				close(fd);
			}
		} else {
			(void)unlink(marker.c_str());
		}
	}

	std::string run_fpdec_argv_sync(const char *trigger, char *const argv_cmd[], bool single_bundle) {
		pthread_mutex_lock(&scan_mu);
		std::vector<std::string> sels;
		size_t cred_cnt = list_credentials(sels);
		bool bin_ok = (access(fpdec_bin.c_str(), X_OK) == 0);
		sync_armed_marker(cred_cnt, bin_ok);

		if (!rw_fpdec_should_spawn_scan(cred_cnt, bin_ok)) {
			pthread_mutex_unlock(&scan_mu);
			if (cred_cnt == 0u) {
				return "{\"status\":\"ok\",\"skipped\":\"no_credentials\",\"cred_count\":0}";
			}
			return "{\"status\":\"error\",\"error\":\"fpdec_binary_missing\"}";
		}

		int pfd[2] = { -1, -1 };
		if (pipe(pfd) != 0) {
			pthread_mutex_unlock(&scan_mu);
			return "{\"status\":\"error\",\"error\":\"pipe_failed\"}";
		}
		(void)fcntl(pfd[0], F_SETFD, FD_CLOEXEC);
		(void)fcntl(pfd[1], F_SETFD, FD_CLOEXEC);
		int fl = fcntl(pfd[0], F_GETFL, 0);
		if (fl >= 0) (void)fcntl(pfd[0], F_SETFL, fl | O_NONBLOCK);

		posix_spawn_file_actions_t fa;
		if (posix_spawn_file_actions_init(&fa) != 0) {
			close(pfd[0]);
			close(pfd[1]);
			pthread_mutex_unlock(&scan_mu);
			return "{\"status\":\"error\",\"error\":\"spawn_init_failed\"}";
		}
		int devnull = open("/dev/null", O_RDWR | O_CLOEXEC);
		if (devnull >= 0) {
			(void)posix_spawn_file_actions_adddup2(&fa, devnull, STDIN_FILENO);
			(void)posix_spawn_file_actions_adddup2(&fa, devnull, STDERR_FILENO);
		}
		(void)posix_spawn_file_actions_adddup2(&fa, pfd[1], STDOUT_FILENO);
		(void)posix_spawn_file_actions_addclose(&fa, pfd[0]);

		pid_t pid = -1;
		int sp = posix_spawn(&pid, fpdec_bin.c_str(), &fa, NULL, argv_cmd, environ);
		posix_spawn_file_actions_destroy(&fa);
		if (devnull >= 0) close(devnull);
		close(pfd[1]);

		if (sp != 0 || pid <= 0) {
			close(pfd[0]);
			pthread_mutex_unlock(&scan_mu);
			return "{\"status\":\"error\",\"error\":\"spawn_failed\"}";
		}

		std::string cap_out;
		cap_out.reserve(2048u);
		int64_t deadline_ms = rw_ani_monotonic_ms() + 120000LL;
		bool timed_out = false;
		char buf[1024];
		for (;;) {
			if (g_stop) {
				timed_out = true;
				break;
			}
			int64_t now_ms = rw_ani_monotonic_ms();
			if (now_ms >= deadline_ms) {
				timed_out = true;
				break;
			}
			int64_t rem_ms = deadline_ms - now_ms;
			int poll_ms = (rem_ms < 500LL) ? (int)rem_ms : 500;
			struct pollfd rpf;
			rpf.fd = pfd[0];
			rpf.events = POLLIN;
			rpf.revents = 0;
			int pr = poll(&rpf, 1, poll_ms);
			if (pr > 0) {
				if ((rpf.revents & (POLLERR | POLLNVAL)) != 0 && (rpf.revents & POLLIN) == 0) {
					break;
				}
				ssize_t nr = read(pfd[0], buf, sizeof(buf));
				if (nr > 0) {
					if (cap_out.size() < RW_FPDEC_MAX_STDOUT_BYTES) {
						size_t take = (size_t)nr;
						if (cap_out.size() + take > RW_FPDEC_MAX_STDOUT_BYTES) {
							take = RW_FPDEC_MAX_STDOUT_BYTES - cap_out.size();
						}
						cap_out.append(buf, take);
					}
				} else if (nr == 0) {
					break;
				} else if (errno != EAGAIN && errno != EINTR) {
					break;
				}
			} else if (pr < 0 && errno != EINTR) {
				break;
			}
		}
		close(pfd[0]);
		if (timed_out) {
			(void)kill(pid, SIGKILL);
		}
		int status = 0;
		bool waited = false;
		for (;;) {
			pid_t wr = waitpid(pid, &status, 0);
			if (wr == pid) {
				waited = true;
				break;
			}
			if (wr < 0 && errno == EINTR) continue;
			break;
		}
		int exit_rc = (waited && !timed_out && WIFEXITED(status)) ? WEXITSTATUS(status) : -1;

		char clean[RW_FPDEC_MAX_STDOUT_BYTES + 64u];
		(void)rw_fpdec_sanitize_scan_summary(cap_out.data(), cap_out.size(), clean, sizeof(clean));

		uint64_t b_scan = single_bundle ? 1ULL : 0ULL;
		uint64_t b_dec = 0ULL, bin_dec = 0ULL, pg_dec = 0ULL, errs = 0ULL;
		if (!single_bundle) {
			(void)rw_fpdec_extract_json_u64_field(clean, "bundles_scanned", &b_scan);
			(void)rw_fpdec_extract_json_u64_field(clean, "bundles_decrypted", &b_dec);
		}
		(void)rw_fpdec_extract_json_u64_field(clean, "binaries_decrypted", &bin_dec);
		(void)rw_fpdec_extract_json_u64_field(clean, "pages_decrypted", &pg_dec);
		(void)rw_fpdec_extract_json_u64_field(clean, "errors", &errs);
		if (single_bundle && bin_dec > 0ULL) {
			b_dec = 1ULL;
		}

		pthread_mutex_lock(&mu);
		scans_total++;
		last_scan_ts = (int64_t)time(NULL);
		last_scan_rc = exit_rc;
		last_summary = clean;
		pthread_mutex_unlock(&mu);

		char logln[256];
		int ln = snprintf(logln, sizeof(logln),
		    "redwood_fpdec[auto]: trigger=%s rc=%d bundles=%llu decrypted_bundles=%llu binaries=%llu pages=%llu errors=%llu\n",
		    trigger ? trigger : "auto", exit_rc,
		    (unsigned long long)b_scan, (unsigned long long)b_dec,
		    (unsigned long long)bin_dec, (unsigned long long)pg_dec, (unsigned long long)errs);
		if (ln > 0) {
			append_summary_log(logln, (size_t)ln < sizeof(logln) ? (size_t)ln : sizeof(logln) - 1u);
		}

		pthread_mutex_unlock(&scan_mu);
		return std::string(clean);
	}

	std::string run_scan_sync(const char *trigger) {
		char *argv_scan[10] = {
			(char *)fpdec_bin.c_str(),
			(char *)"--scan-installed",
			(char *)"--apps-root", (char *)apps_root.c_str(),
			(char *)"--cred-dir",  (char *)cred_dir.c_str(),
			(char *)"--resign",    (char *)ldid_bin.c_str(),
			(char *)"--json",
			NULL,
		};
		return run_fpdec_argv_sync(trigger, argv_scan, false);
	}

	std::string run_bundle_sync(const char *trigger, const std::string &raw_bundle_path) {
		char norm[1024];
		if (!rw_fpdec_normalize_bundle_path(apps_root.c_str(), raw_bundle_path.c_str(), norm, sizeof(norm))) {
			return "{\"status\":\"error\",\"error\":\"invalid_bundle_path\"}";
		}
		struct stat bst;
		if (lstat(norm, &bst) != 0 || S_ISLNK(bst.st_mode) || !S_ISDIR(bst.st_mode)) {
			return "{\"status\":\"error\",\"error\":\"bundle_not_found\"}";
		}
		char root_real[PATH_MAX];
		char bun_real[PATH_MAX];
		if (realpath(apps_root.c_str(), root_real) == NULL || realpath(norm, bun_real) == NULL) {
			return "{\"status\":\"error\",\"error\":\"realpath_failed\"}";
		}
		size_t rlen = strlen(root_real);
		if (strncmp(bun_real, root_real, rlen) != 0 || bun_real[rlen] != '/') {
			return "{\"status\":\"error\",\"error\":\"bundle_outside_root\"}";
		}
		char *argv_bun[10] = {
			(char *)fpdec_bin.c_str(),
			(char *)"--bundle",   bun_real,
			(char *)"--cred-dir", (char *)cred_dir.c_str(),
			(char *)"--resign",   (char *)ldid_bin.c_str(),
			(char *)"--json",
			NULL,
		};
		return run_fpdec_argv_sync(trigger, argv_bun, true);
	}

	bool process_pending_requests(void) {
		DIR *d = opendir(apps_root.c_str());
		if (d == NULL) return false;
		std::vector<std::string> req_files;
		struct dirent *de;
		while ((de = readdir(d)) != NULL && req_files.size() < 16u) {
			if (rw_fpdec_is_req_filename(de->d_name)) {
				req_files.emplace_back(de->d_name);
			}
		}
		closedir(d);
		if (req_files.empty()) return false;

		for (const auto &fn : req_files) {
			std::string full = apps_root + "/" + fn;
			char buf[1024];
			size_t got = 0u;
			int fd = open(full.c_str(), O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC);
			if (fd >= 0) {
				struct stat st;
				if (fstat(fd, &st) == 0 && S_ISREG(st.st_mode) && st.st_size > 0 && st.st_size < (off_t)sizeof(buf)) {
					ssize_t nr = read(fd, buf, sizeof(buf) - 1u);
					if (nr > 0) got = (size_t)nr;
				}
				close(fd);
			}
			if (got > 0u) {
				buf[got] = '\0';
				(void)run_bundle_sync("installd_req", std::string(buf));
			}
			(void)unlink(full.c_str());
		}
		return true;
	}

	std::string build_status_json(void) {
		std::vector<std::string> sels;
		size_t cred_cnt = list_credentials(sels);
		bool bin_ok = (access(fpdec_bin.c_str(), X_OK) == 0);

		pthread_mutex_lock(&mu);
		bool active = watcher_active;
		uint64_t scans = scans_total;
		int64_t ts = last_scan_ts;
		int rc = last_scan_rc;
		std::string summary = last_summary;
		pthread_mutex_unlock(&mu);

		std::string esc_dir = rw_json_escape(cred_dir);
		std::string out;
		out.reserve(512u + esc_dir.size() + summary.size());
		out += "{\"status\":\"ok\",\"cred_dir\":\"";
		out += esc_dir;
		char head[128];
		snprintf(head, sizeof(head),
		    "\",\"fpdec_bin_present\":%s,\"cred_count\":%zu,\"selectors\":[",
		    bin_ok ? "true" : "false", cred_cnt);
		out += head;
		for (size_t i = 0u; i < sels.size(); i++) {
			if (i > 0u) out += ",";
			out += "\"";
			out += rw_json_escape(sels[i]);
			out += "\"";
		}
		char tail[256];
		snprintf(tail, sizeof(tail),
		    "],\"watcher_active\":%s,\"scans_total\":%llu,\"last_scan_ts\":%lld,"
		    "\"last_scan_rc\":%d,\"last_summary\":",
		    active ? "true" : "false", (unsigned long long)scans,
		    (long long)ts, rc);
		out += tail;
		out += summary;
		out += "}";
		return out;
	}

#ifdef __APPLE__
	static int open_evtonly_dir(const std::string &path) {
		struct stat st;
		if (lstat(path.c_str(), &st) != 0 || S_ISLNK(st.st_mode) || !S_ISDIR(st.st_mode)) {
			return -1;
		}
		int fd = open(path.c_str(), O_EVTONLY | O_NOFOLLOW | O_CLOEXEC);
		if (fd < 0) {
			return -1;
		}
		struct stat fst;
		if (fstat(fd, &fst) != 0 || !S_ISDIR(fst.st_mode)) {
			close(fd);
			return -1;
		}
		return fd;
	}

	static void register_vnode_watch(int kq, int fd, void *udata) {
		if (kq < 0 || fd < 0) return;
		struct kevent kev;
		EV_SET(&kev, (uintptr_t)fd, EVFILT_VNODE, EV_ADD | EV_CLEAR,
		    NOTE_WRITE | NOTE_RENAME | NOTE_EXTEND | NOTE_LINK | NOTE_DELETE | NOTE_REVOKE,
		    0, udata);
		(void)kevent(kq, &kev, 1, NULL, 0, NULL);
	}

	static void *watcher_entry(void *arg) {
		FairPlayAutoDecrypt *self = (FairPlayAutoDecrypt *)arg;
		self->watcher_loop();
		return NULL;
	}

	void watcher_loop(void) {
		pthread_mutex_lock(&mu);
		int kq = kq_fd;
		pthread_mutex_unlock(&mu);
		if (kq < 0) return;

		int cred_fd = open_evtonly_dir(cred_dir);
		int apps_fd = open_evtonly_dir(apps_root);
		register_vnode_watch(kq, cred_fd, (void *)1);
		register_vnode_watch(kq, apps_fd, (void *)2);

		pthread_mutex_lock(&mu);
		watcher_active = true;
		pthread_mutex_unlock(&mu);

		rw_fpdec_debounce_t deb;
		rw_fpdec_debounce_init(&deb);

		/* One-shot startup marker sync + pending installd reqs + startup scan ONLY if credentials exist */
		{
			std::vector<std::string> sels;
			size_t ccnt = list_credentials(sels);
			bool bok = (access(fpdec_bin.c_str(), X_OK) == 0);
			sync_armed_marker(ccnt, bok);
			(void)process_pending_requests();
			if (rw_fpdec_should_spawn_scan(ccnt, bok)) {
				(void)run_scan_sync("boot");
				rw_fpdec_debounce_on_scan_done(&deb, rw_ani_monotonic_ms());
			}
		}

		while (!g_stop) {
			int64_t wait_ms = rw_fpdec_debounce_next_timeout_ms(&deb, rw_ani_monotonic_ms());
			if (wait_ms == 0) {
				if (cred_fd < 0) {
					ensure_cred_dir();
					cred_fd = open_evtonly_dir(cred_dir);
					register_vnode_watch(kq, cred_fd, (void *)1);
				}
				if (apps_fd < 0) {
					apps_fd = open_evtonly_dir(apps_root);
					register_vnode_watch(kq, apps_fd, (void *)2);
				}
				(void)run_scan_sync("kqueue");
				rw_fpdec_debounce_on_scan_done(&deb, rw_ani_monotonic_ms());
				continue;
			}
			struct timespec wait_ts;
			const struct timespec *ts_ptr = NULL;
			if (wait_ms > 0) {
				wait_ts.tv_sec = (time_t)(wait_ms / 1000LL);
				wait_ts.tv_nsec = (long)((wait_ms % 1000LL) * 1000000LL);
				ts_ptr = &wait_ts;
			}
			struct kevent evs[4];
			/* Zero-power idle: infinite timeout (NULL) when no debounce window is active */
			int n = kevent(kq, NULL, 0, evs, 4, ts_ptr);
			if (g_stop) break;
			if (n < 0) {
				if (errno == EINTR) continue;
				break;
			}
			if (n == 0) {
				continue;
			}
			int64_t ev_now_ms = rw_ani_monotonic_ms();
			for (int i = 0; i < n; i++) {
				if ((evs[i].flags & EV_ERROR) != 0u) {
					continue;
				}
				if (evs[i].filter == EVFILT_USER) {
					continue;
				}
				if (evs[i].filter == EVFILT_VNODE) {
					if ((evs[i].fflags & (NOTE_DELETE | NOTE_REVOKE)) != 0u) {
						if (evs[i].udata == (void *)1) {
							if (cred_fd >= 0) close(cred_fd);
							ensure_cred_dir();
							cred_fd = open_evtonly_dir(cred_dir);
							register_vnode_watch(kq, cred_fd, (void *)1);
						} else if (evs[i].udata == (void *)2) {
							if (apps_fd >= 0) close(apps_fd);
							apps_fd = open_evtonly_dir(apps_root);
							register_vnode_watch(kq, apps_fd, (void *)2);
						}
					}
					if (evs[i].udata == (void *)1) {
						std::vector<std::string> sels;
						sync_armed_marker(list_credentials(sels), access(fpdec_bin.c_str(), X_OK) == 0);
					}
					if (evs[i].udata == (void *)2) {
						if (process_pending_requests()) {
							rw_fpdec_debounce_on_scan_done(&deb, rw_ani_monotonic_ms());
							continue;
						}
						std::vector<std::string> sels;
						if (list_credentials(sels) == 0u) {
							continue;
						}
					}
					rw_fpdec_debounce_on_event(&deb, ev_now_ms);
				}
			}
		}

		pthread_mutex_lock(&mu);
		watcher_active = false;
		pthread_mutex_unlock(&mu);

		if (cred_fd >= 0) close(cred_fd);
		if (apps_fd >= 0) close(apps_fd);
	}

	void start(void) {
		ensure_cred_dir();
		int kq = kqueue();
		if (kq < 0) return;
		(void)fcntl(kq, F_SETFD, FD_CLOEXEC);
		struct kevent uev;
		EV_SET(&uev, 1u, EVFILT_USER, EV_ADD | EV_CLEAR, 0, 0, NULL);
		(void)kevent(kq, &uev, 1, NULL, 0, NULL);
		pthread_mutex_lock(&mu);
		kq_fd = kq;
		pthread_mutex_unlock(&mu);
		if (pthread_create(&watch_tid, NULL, watcher_entry, this) == 0) {
			thread_started = true;
		} else {
			pthread_mutex_lock(&mu);
			kq_fd = -1;
			pthread_mutex_unlock(&mu);
			close(kq);
		}
	}

	void stop(void) {
		pthread_mutex_lock(&mu);
		int kq = kq_fd;
		pthread_mutex_unlock(&mu);
		if (kq >= 0) {
			struct kevent trig;
			EV_SET(&trig, 1u, EVFILT_USER, 0, NOTE_TRIGGER, 0, NULL);
			(void)kevent(kq, &trig, 1, NULL, 0, NULL);
		}
		if (thread_started) {
			(void)pthread_join(watch_tid, NULL);
			thread_started = false;
		}
		pthread_mutex_lock(&mu);
		if (kq_fd >= 0) {
			close(kq_fd);
			kq_fd = -1;
		}
		pthread_mutex_unlock(&mu);
	}
#else
	void start(void) { ensure_cred_dir(); }
	void stop(void) {}
#endif
};

static FairPlayAutoDecrypt g_fpdec;

static void
send_all(int fd, const void *buf, size_t len)
{
	const uint8_t *p = (const uint8_t *)buf;
	size_t sent = 0;
	while (sent < len) {
		ssize_t n = send(fd, p + sent, len - sent, 0);
		if (n < 0 && errno == EINTR) continue;
		if (n <= 0) break;
		sent += (size_t)n;
	}
}

static void
send_http_json(int cfd, int status, const char *reason, const std::string &body)
{
	char hdr[256];
	int n = snprintf(hdr, sizeof(hdr),
	    "HTTP/1.1 %d %s\r\n"
	    "Content-Type: application/json\r\n"
	    "Content-Length: %zu\r\n"
	    "Cache-Control: no-store\r\n"
	    "Connection: close\r\n\r\n",
	    status, reason, body.size());
	if (n > 0) {
		send_all(cfd, hdr, (size_t)n);
	}
	if (!body.empty()) {
		send_all(cfd, body.data(), body.size());
	}
}

static const char *
http_reason(int status)
{
	switch (status) {
	case 200: return "OK";
	case 400: return "Bad Request";
	case 403: return "Forbidden";
	case 404: return "Not Found";
	case 405: return "Method Not Allowed";
	case 413: return "Payload Too Large";
	case 500: return "Internal Server Error";
	case 503: return "Service Unavailable";
	default: return "Error";
	}
}

static bool
recv_http_request(int cfd, std::string &method_out, std::string &path_out,
    std::vector<uint8_t> &body_out, int &err_status_out)
{
	method_out.clear();
	path_out.clear();
	body_out.clear();
	err_status_out = 400;

	std::vector<uint8_t> raw;
	raw.reserve(1024u);
	size_t hdr_end = 0u;
	char chunk[2048];

	/* Phase 1: loop recv() until \r\n\r\n header boundary arrives */
	while (!rw_ani_find_hdr_end((const char *)raw.data(), raw.size(), &hdr_end)) {
		if (raw.size() >= RW_ANI_MAX_HDR_BYTES) {
			err_status_out = 400;
			return false;
		}
		size_t want = sizeof(chunk);
		if (raw.size() + want > RW_ANI_MAX_HDR_BYTES) {
			want = RW_ANI_MAX_HDR_BYTES - raw.size();
		}
		ssize_t n = recv(cfd, chunk, want, 0);
		if (n < 0 && errno == EINTR) {
			if (g_stop) {
				err_status_out = 0;
				return false;
			}
			continue;
		}
		if (n <= 0) {
			/* Clean EOF before any request bytes (probe / disconnected short connection): skip useless reply */
			err_status_out = (n == 0 && raw.empty()) ? 0 : 400;
			return false;
		}
		raw.insert(raw.end(), (const uint8_t *)chunk, (const uint8_t *)chunk + n);
	}

	/* Parse request line safely inside [0, hdr_end): reject NUL/control bytes & truncated paths */
	size_t rl_end = 0u;
	while (rl_end + 1u < hdr_end && !(raw[rl_end] == '\r' && raw[rl_end + 1u] == '\n')) {
		unsigned char c = raw[rl_end];
		if (c < 0x20u || c == 0x7fu) {
			err_status_out = 400;
			return false;
		}
		rl_end++;
	}
	const char *rl = (const char *)raw.data();
	size_t sp1 = 0u;
	while (sp1 < rl_end && rl[sp1] != ' ') sp1++;
	if (sp1 == 0u || sp1 > 15u || sp1 + 1u >= rl_end) {
		err_status_out = 400;
		return false;
	}
	size_t pstart = sp1 + 1u;
	size_t sp2 = pstart;
	while (sp2 < rl_end && rl[sp2] != ' ') sp2++;
	size_t plen = sp2 - pstart;
	if (plen == 0u || plen > 255u || rl[pstart] != '/') {
		err_status_out = 400;
		return false;
	}
	if (sp2 < rl_end) {
		size_t vstart = sp2 + 1u;
		if (rl_end - vstart < 7u || memcmp(rl + vstart, "HTTP/1.", 7u) != 0) {
			err_status_out = 400;
			return false;
		}
	}
	method_out.assign(rl, sp1);
	path_out.assign(rl + pstart, plen);

	size_t content_len = 0u;
	if (!rw_ani_parse_content_length((const char *)raw.data(), hdr_end, &content_len, &err_status_out)) {
		return false;
	}

	/* Phase 2: loop recv() until exact Content-Length body bytes are assembled */
	size_t total_need = hdr_end + content_len;
	while (raw.size() < total_need) {
		size_t remain = total_need - raw.size();
		size_t want = remain < sizeof(chunk) ? remain : sizeof(chunk);
		ssize_t n = recv(cfd, chunk, want, 0);
		if (n < 0 && errno == EINTR) {
			if (g_stop) {
				err_status_out = 0;
				return false;
			}
			continue;
		}
		if (n <= 0) {
			/* Clean EOF before any request bytes (probe / disconnected short connection): skip useless reply */
			err_status_out = (n == 0 && raw.empty()) ? 0 : 400;
			return false;
		}
		raw.insert(raw.end(), (const uint8_t *)chunk, (const uint8_t *)chunk + n);
	}
	if (content_len > 0u) {
		body_out.assign(raw.begin() + (ptrdiff_t)hdr_end, raw.begin() + (ptrdiff_t)total_need);
	}
	return true;
}

static bool
parse_query_params(const char *path, uint64_t *dsid_out, uint32_t *sid_out, std::string *hw_out)
{
	if (dsid_out != NULL) *dsid_out = 0ULL;
	if (sid_out != NULL) *sid_out = 0u;
	if (hw_out != NULL) hw_out->clear();
	const char *q = strchr(path, '?');
	if (q == NULL) return true;
	q++;
	while (*q != '\0') {
		const char *amp = strchr(q, '&');
		size_t plen = amp != NULL ? (size_t)(amp - q) : strlen(q);
		if (plen > 5u && strncmp(q, "dsid=", 5u) == 0 && dsid_out != NULL) {
			uint64_t v = 0ULL;
			if (rw_ani_parse_positive_dsid(q + 5u, plen - 5u, &v)) {
				*dsid_out = v;
			}
		} else if (plen > 11u && strncmp(q, "session_id=", 11u) == 0 && sid_out != NULL) {
			uint32_t s = 0u;
			if (rw_ani_parse_u32_nonzero(q + 11u, plen - 11u, &s)) {
				*sid_out = s;
			}
		} else if (plen > 3u && strncmp(q, "hw=", 3u) == 0 && hw_out != NULL) {
			size_t vlen = plen - 3u;
			if (vlen == 12u || vlen == 40u) {
				hw_out->assign(q + 3u, vlen);
			}
		}
		if (!amp) break;
		q = amp + 1;
	}
	return true;
}

static bool
path_is_endpoint(const char *path, const char *ep)
{
	size_t n = strlen(ep);
	return strncmp(path, ep, n) == 0 && (path[n] == '\0' || path[n] == '?');
}

static void
handle_client(int cfd)
{
	@autoreleasepool {
		struct timeval tv = { 3, 0 };
		(void)setsockopt(cfd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
		(void)setsockopt(cfd, SOL_SOCKET, SO_SNDTIMEO, &tv, sizeof(tv));

		std::string method_str, path_str;
		std::vector<uint8_t> req_body;
		int err_st = 400;
		if (!recv_http_request(cfd, method_str, path_str, req_body, err_st)) {
			if (err_st != 0) {
				send_http_json(cfd, err_st, http_reason(err_st),
				    err_st == 413 ? "{\"error\":\"payload_too_large\"}" : "{\"error\":\"bad_request\"}");
			}
			close(cfd);
			return;
		}
		const char *method = method_str.c_str();
		const char *path = path_str.c_str();

		if (strcmp(path, "/health") == 0) {
			send_http_json(cfd, 200, "OK", g_state.build_health_json());
			close(cfd);
			return;
		}
		if (path_is_endpoint(path, "/v1/fairplay/status")) {
			if (strcmp(method, "GET") != 0) {
				send_http_json(cfd, 405, "Method Not Allowed", "{\"error\":\"method_not_allowed\"}");
				close(cfd);
				return;
			}
			send_http_json(cfd, 200, "OK", g_fpdec.build_status_json());
			close(cfd);
			return;
		}
		if (path_is_endpoint(path, "/v1/fairplay/scan")) {
			if (strcmp(method, "POST") != 0) {
				send_http_json(cfd, 405, "Method Not Allowed", "{\"error\":\"method_not_allowed\"}");
				close(cfd);
				return;
			}
			send_http_json(cfd, 200, "OK", g_fpdec.run_scan_sync("http"));
			close(cfd);
			return;
		}
		if (path_is_endpoint(path, "/v1/fairplay/decrypt")) {
			if (strcmp(method, "POST") != 0) {
				send_http_json(cfd, 405, "Method Not Allowed", "{\"error\":\"method_not_allowed\"}");
				close(cfd);
				return;
			}
			std::string bun_req((const char *)req_body.data(), req_body.size());
			char norm[1024];
			if (!rw_fpdec_normalize_bundle_path(g_fpdec.apps_root.c_str(), bun_req.c_str(), norm, sizeof(norm))) {
				send_http_json(cfd, 400, "Bad Request", "{\"error\":\"invalid_bundle_path\"}");
				close(cfd);
				return;
			}
			struct timeval stv = { 10, 0 };
			(void)setsockopt(cfd, SOL_SOCKET, SO_SNDTIMEO, &stv, sizeof(stv));
			send_http_json(cfd, 200, "OK", g_fpdec.run_bundle_sync("installd_http", std::string(norm)));
			close(cfd);
			return;
		}
		if (strcmp(path, "/shutdown") == 0) {
			/* Security gate: on default state_dir, only honor loopback /shutdown when disable_auth_compat exists */
			bool allow_shutdown = (g_state.state_dir != RW_ANI_DEFAULT_STATE_DIR) ||
			    (access(RW_ANI_DISABLE_SENTINEL, F_OK) == 0);
			if (allow_shutdown) {
				send_http_json(cfd, 200, "OK", "{\"status\":\"stopping\"}");
				g_stop = 1;
			} else {
				send_http_json(cfd, 403, "Forbidden", "{\"error\":\"still_enabled\"}");
			}
			close(cfd);
			return;
		}
		if (path_is_endpoint(path, "/kbsync")) {
			uint64_t dsid = 0ULL;
			std::string hw_opt;
			(void)parse_query_params(path, &dsid, NULL, &hw_opt);
			if (dsid == 0ULL) {
				send_http_json(cfd, 400, "Bad Request", "{\"error\":\"invalid_dsid\"}");
				close(cfd);
				return;
			}
			std::string body = g_state.build_kbsync_json(dsid, hw_opt);
			if (!body.empty()) {
				send_http_json(cfd, 200, "OK", body);
			} else {
				send_http_json(cfd, 500, "Internal Server Error", "{\"error\":\"kbsync_failed\"}");
			}
			close(cfd);
			return;
		}
		/* Store V1 MD (per-DSID) endpoints */
		if (path_is_endpoint(path, "/md")) {
			uint64_t dsid = 0ULL;
			(void)parse_query_params(path, &dsid, NULL, NULL);
			if (dsid == 0ULL) {
				send_http_json(cfd, 400, "Bad Request", "{\"error\":\"invalid_dsid\"}");
				close(cfd);
				return;
			}
			if (strcmp(method, "DELETE") == 0) {
				g_state.erase_md_profile(dsid);
				send_http_json(cfd, 200, "OK", "{\"status\":\"erased\"}");
				close(cfd);
				return;
			}
			std::string body;
			int st = g_state.build_md_headers_json(dsid, body);
			send_http_json(cfd, st, http_reason(st), body);
			close(cfd);
			return;
		}
		if (path_is_endpoint(path, "/md/start")) {
			if (strcmp(method, "POST") != 0) {
				send_http_json(cfd, 405, "Method Not Allowed", "{\"error\":\"method_not_allowed\"}");
				close(cfd);
				return;
			}
			uint64_t dsid = 0ULL;
			(void)parse_query_params(path, &dsid, NULL, NULL);
			if (dsid == 0ULL) {
				send_http_json(cfd, 400, "Bad Request", "{\"error\":\"invalid_dsid\"}");
				close(cfd);
				return;
			}
			std::string body;
			int st = g_state.start_provisioning_json(dsid, false, req_body, body);
			send_http_json(cfd, st, http_reason(st), body);
			close(cfd);
			return;
		}
		if (path_is_endpoint(path, "/md/finish")) {
			if (strcmp(method, "POST") != 0) {
				send_http_json(cfd, 405, "Method Not Allowed", "{\"error\":\"method_not_allowed\"}");
				close(cfd);
				return;
			}
			uint64_t dsid = 0ULL;
			uint32_t sid = 0u;
			(void)parse_query_params(path, &dsid, &sid, NULL);
			if (dsid == 0ULL || sid == 0u) {
				send_http_json(cfd, 400, "Bad Request", "{\"error\":\"invalid_dsid_or_session\"}");
				close(cfd);
				return;
			}
			std::string body;
			int st = g_state.finish_provisioning_json(dsid, false, sid, req_body, body);
			send_http_json(cfd, st, http_reason(st), body);
			close(cfd);
			return;
		}
		if (path_is_endpoint(path, "/md/erase")) {
			uint64_t dsid = 0ULL;
			(void)parse_query_params(path, &dsid, NULL, NULL);
			if (dsid == 0ULL) {
				send_http_json(cfd, 400, "Bad Request", "{\"error\":\"invalid_dsid\"}");
				close(cfd);
				return;
			}
			g_state.erase_md_profile(dsid);
			send_http_json(cfd, 200, "OK", "{\"status\":\"erased\"}");
			close(cfd);
			return;
		}
		/* Store V1.5 AMD (dsid=-1) server-driven provisioning & erase endpoints */
		if (path_is_endpoint(path, "/store/start")) {
			if (strcmp(method, "POST") != 0) {
				send_http_json(cfd, 405, "Method Not Allowed", "{\"error\":\"method_not_allowed\"}");
				close(cfd);
				return;
			}
			std::string body;
			int st = g_state.start_provisioning_json(UINT64_MAX, true, req_body, body);
			send_http_json(cfd, st, http_reason(st), body);
			close(cfd);
			return;
		}
		if (path_is_endpoint(path, "/store/finish")) {
			if (strcmp(method, "POST") != 0) {
				send_http_json(cfd, 405, "Method Not Allowed", "{\"error\":\"method_not_allowed\"}");
				close(cfd);
				return;
			}
			uint32_t sid = 0u;
			(void)parse_query_params(path, NULL, &sid, NULL);
			if (sid == 0u) {
				send_http_json(cfd, 400, "Bad Request", "{\"error\":\"invalid_session\"}");
				close(cfd);
				return;
			}
			std::string body;
			int st = g_state.finish_provisioning_json(UINT64_MAX, true, sid, req_body, body);
			send_http_json(cfd, st, http_reason(st), body);
			close(cfd);
			return;
		}
		if (path_is_endpoint(path, "/store/erase")) {
			g_state.erase_store_profile();
			send_http_json(cfd, 200, "OK", "{\"status\":\"erased\"}");
			close(cfd);
			return;
		}
		bool reprov = (strcmp(path, "/reprovision") == 0 || strstr(path, "reprovision=1") != NULL);
		if (path_is_endpoint(path, "/store")) {
			std::string body = g_state.build_store_headers_json(reprov);
			if (!body.empty()) {
				send_http_json(cfd, 200, "OK", body);
			} else {
				send_http_json(cfd, 503, "Service Unavailable", "{\"error\":\"store_provision_failed\"}");
			}
			close(cfd);
			return;
		}
		if (strcmp(path, "/") == 0 || strcmp(path, "/v1/headers") == 0 || reprov) {
			std::string body = g_state.build_headers_json(reprov);
			if (!body.empty()) {
				send_http_json(cfd, 200, "OK", body);
			} else {
				send_http_json(cfd, 503, "Service Unavailable", "{\"error\":\"provision_failed\"}");
			}
			close(cfd);
			return;
		}
		send_http_json(cfd, 404, "Not Found", "{\"error\":\"not_found\"}");
		close(cfd);
	}
}

int
main(int argc, char **argv)
{
	setvbuf(stdout, NULL, _IONBF, 0);
	setvbuf(stderr, NULL, _IONBF, 0);
	signal(SIGPIPE, SIG_IGN);
	/* Use sigaction without SA_RESTART so SIGTERM/SIGINT immediately wakes infinite poll(-1) */
	struct sigaction sa_term;
	memset(&sa_term, 0, sizeof(sa_term));
	sa_term.sa_handler = handle_signal;
	sa_term.sa_flags = 0;
	(void)sigaction(SIGTERM, &sa_term, NULL);
	(void)sigaction(SIGINT, &sa_term, NULL);

	uint16_t port = RW_ANI_DEFAULT_PORT;
	for (int i = 1; i < argc; i++) {
		if (strcmp(argv[i], "--port") == 0 && i + 1 < argc) {
			unsigned long p = strtoul(argv[++i], NULL, 10);
			if (p > 0 && p <= 65535) port = (uint16_t)p;
		} else if (strcmp(argv[i], "--state-dir") == 0 && i + 1 < argc) {
			g_state.state_dir = argv[++i];
		}
	}

	@autoreleasepool {
		pthread_mutex_lock(&g_state.mu);
		g_state.ensure_state_dir_locked();
		g_state.load_from_disk_locked();
		pthread_mutex_unlock(&g_state.mu);
	}

	int lfd = socket(AF_INET, SOCK_STREAM, 0);
	if (lfd < 0) {
		perror("socket");
		return 1;
	}
	rw_set_socket_flags(lfd);
	int one = 1;
	(void)setsockopt(lfd, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));

	struct sockaddr_in sa;
	memset(&sa, 0, sizeof(sa));
	sa.sin_family = AF_INET;
	sa.sin_port = htons(port);
	sa.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
	if (bind(lfd, (struct sockaddr *)&sa, sizeof(sa)) != 0) {
		fprintf(stderr, "[unixnu-anisetted] bind 127.0.0.1:%u failed: %s\n", (unsigned)port, strerror(errno));
		close(lfd);
		return 2;
	}
	if (listen(lfd, 16) != 0) {
		perror("listen");
		close(lfd);
		return 3;
	}
	fprintf(stderr, "[unixnu-anisetted] listening on 127.0.0.1:%u state_dir=%s (apple-auth %s)\n",
	    (unsigned)port, g_state.state_dir.c_str(), apple_auth::version());

	g_fpdec.start();

	while (!g_stop) {
		struct pollfd pfd;
		pfd.fd = lfd;
		pfd.events = POLLIN;
		pfd.revents = 0;
		/* Zero idle dark-standby timer wakeups (0.000/s): sleep indefinitely until request or SIGTERM */
		int pr = poll(&pfd, 1, -1);
		if (pr <= 0) continue;
		if ((pfd.revents & (POLLERR | POLLNVAL)) != 0 && (pfd.revents & POLLIN) == 0) {
			break;
		}
		int cfd = accept(lfd, NULL, NULL);
		if (cfd < 0) {
			if (errno == EMFILE || errno == ENFILE) {
				struct timespec nap = { 0, 50000000L };
				(void)nanosleep(&nap, NULL);
			}
			continue;
		}
		rw_set_socket_flags(cfd);
		handle_client(cfd);
	}

	g_fpdec.stop();
	close(lfd);
	fprintf(stderr, "[unixnu-anisetted] clean shutdown\n");
	return 0;
}
