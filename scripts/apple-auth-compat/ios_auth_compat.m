/*
 * ios_auth_compat.m -- UniXNU standalone iOS/iPadOS Apple ID, iCloud & APNs
 * compatibility dylib (/usr/lib/libunixnu_ios_auth_compat.dylib).
 *
 * Adapted modularly from nx789j-hakios-ios26 (userland/inject_store26.m) for
 * stock non-jailbroken UniXNU iOS/iPadOS kernels (zero Substrate dependency):
 *   1. Non-SEP Keychain protection-class mapping (akpu / SecAccessControl -> cku)
 *      via Darwin DYLD_INTERPOSE on SecItemAdd / SecItemUpdate.
 *   2. Opt-in loopback Anisette-v3 relay (unixnu-anisetted on 127.0.0.1:6969),
 *      GSA 4-tuple alignment (gsa.apple.com / gsas.apple.com / idmsa.apple.com),
 *      and BAA VM/process exemption for non-SEP hosts.
 *   3. Strict HTTPS *.icloud.com header alignment when loopback Anisette is active.
 *   4. cdpd non-SEP interactive CDP/Octagon UI prompt short-circuit (strictly cdpd).
 *   5. cloudd Personal Persona normalization & *.icloud-content.com HTTP/3 guard.
 *   6. apsd standalone PKCS#12 client identity & BAA opt-out (PART 4F, strictly apsd).
 *
 * All hooks fail closed / pass through natively when opt-in state files under
 * /private/var/db/unixnu-auth/ are absent.
 */

#import <Foundation/Foundation.h>
#import <Security/Security.h>
#import <objc/message.h>
#import <objc/runtime.h>

#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <mach-o/dyld.h>
#include <netdb.h>
#include <netinet/in.h>
#include <poll.h>
#include <pthread.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

#include "anisetted/unixnu_anisette_util.h"

#define UNIXNU_AUTH_STATE_DIR           "/private/var/db/unixnu-auth"
#define UNIXNU_AUTH_ANISETTE_URL_PATH   "/private/var/db/unixnu-auth/anisette_url.txt"
#define UNIXNU_AUTH_CDPD_GUARD_PATH     "/private/var/db/unixnu-auth/cdpd_guard.txt"
#define UNIXNU_AUTH_APNS_P12_PRIMARY    "/private/var/db/unixnu-auth/apns_identity.p12"
#define UNIXNU_AUTH_APNS_P12_FALLBACK   "/private/var/mobile/Library/ApplePushService/apns_identity.p12"
#define UNIXNU_AUTH_APNS_PASS_PRIMARY   "/private/var/db/unixnu-auth/apns_identity.pass"
#define UNIXNU_AUTH_APNS_PASS_FALLBACK  "/private/var/mobile/Library/ApplePushService/apns_identity.pass"
#define UNIXNU_AUTH_APNS_P12_MAX_BYTES  (64u * 1024u)
#define UNIXNU_AUTH_APNS_PASS_MAX_BYTES 256u
#define UNIXNU_AUTH_RETRY_TTL_MS        5000LL
#define UNIXNU_AUTH_ANISETTE_TTL_MS     2000LL
#define UNIXNU_LEGACY_SYNTH_PERSONA     "11111111-1111-4111-8111-000000000501"
#define UNIXNU_PERSONAL_PERSONA_FALLBACK "FEEDEEEE-DDDD-CCCC-BBBB-0000000001F5"

#define DYLD_INTERPOSE(_replacement, _replacee)                                           \
    __attribute__((used)) static struct {                                                 \
        const void *replacement;                                                          \
        const void *replacee;                                                             \
    } _interpose_##_replacee __attribute__((section("__DATA,__interpose"))) = {           \
        (const void *)(uintptr_t)&_replacement,                                           \
        (const void *)(uintptr_t)&_replacee,                                              \
    }

static char g_proc[64] = "";
static bool g_is_akd = false;
static bool g_is_apsd = false;
static bool g_is_cdpd = false;
static bool g_is_cloudd = false;
static bool g_is_auth_client = false;
static bool g_needs_kc_compat = false;
static bool g_verbose = false;

static int64_t
unixnu_monotonic_ms(void)
{
    struct timespec ts;
    if (clock_gettime(CLOCK_MONOTONIC, &ts) != 0) {
        return 0LL;
    }
    return (int64_t)ts.tv_sec * 1000LL + (int64_t)(ts.tv_nsec / 1000000LL);
}

static void
unixnu_log(const char *fmt, ...)
{
    if (!g_verbose) {
        return;
    }
    va_list ap;
    va_start(ap, fmt);
    vfprintf(stderr, fmt, ap);
    va_end(ap);
}

static int
unixnu_open_retry(const char *path, int flags)
{
    int fd;
    do {
        fd = open(path, flags, 0);
    } while (fd < 0 && errno == EINTR);
    return fd;
}

static bool
unixnu_swizzle_method(const char *cls_name, const char *sel_name, bool is_class_method,
                      IMP replacement, IMP *orig_out)
{
    Class cls = objc_getClass(cls_name);
    if (cls == Nil) {
        return false;
    }
    SEL sel = sel_registerName(sel_name);
    Method m = is_class_method ? class_getClassMethod(cls, sel) : class_getInstanceMethod(cls, sel);
    if (m == NULL) {
        return false;
    }
    IMP prev = method_setImplementation(m, replacement);
    if (orig_out != NULL) {
        __atomic_store_n(orig_out, prev, __ATOMIC_RELEASE);
    }
    return prev != NULL;
}

/* ============================================================================
 * Module 1: Non-SEP Keychain Protection-Class Mapping (akpu/SecAccessControl -> cku)
 * ============================================================================ */

static _Thread_local int t_in_sec_item = 0;

static CFDictionaryRef
unixnu_adjust_kc_dict(CFDictionaryRef dict)
{
    if (dict == NULL || CFGetTypeID(dict) != CFDictionaryGetTypeID()) {
        return NULL;
    }
    CFTypeRef ac = CFDictionaryGetValue(dict, kSecAttrAccessControl);
    CFTypeRef acc = CFDictionaryGetValue(dict, kSecAttrAccessible);
    if (ac != NULL) {
        CFMutableDictionaryRef copy = CFDictionaryCreateMutableCopy(NULL, 0, dict);
        if (copy != NULL) {
            CFDictionaryRemoveValue(copy, kSecAttrAccessControl);
            CFDictionarySetValue(copy, kSecAttrAccessible, kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly);
        }
        return copy;
    }
    if (acc != NULL && CFGetTypeID(acc) == CFStringGetTypeID() &&
        CFEqual(acc, kSecAttrAccessibleWhenPasscodeSetThisDeviceOnly)) {
        CFMutableDictionaryRef copy = CFDictionaryCreateMutableCopy(NULL, 0, dict);
        if (copy != NULL) {
            CFDictionarySetValue(copy, kSecAttrAccessible, kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly);
        }
        return copy;
    }
    return NULL;
}

static OSStatus
unixnu_SecItemAdd(CFDictionaryRef attributes, CFTypeRef *result)
{
    if (!g_needs_kc_compat || t_in_sec_item > 0) {
        return SecItemAdd(attributes, result);
    }
    t_in_sec_item++;
    CFDictionaryRef adj = unixnu_adjust_kc_dict(attributes);
    OSStatus st = SecItemAdd(adj != NULL ? adj : attributes, result);
    if (adj != NULL) {
        CFRelease(adj);
    }
    t_in_sec_item--;
    return st;
}

static OSStatus
unixnu_SecItemUpdate(CFDictionaryRef query, CFDictionaryRef attributesToUpdate)
{
    if (!g_needs_kc_compat || t_in_sec_item > 0) {
        return SecItemUpdate(query, attributesToUpdate);
    }
    t_in_sec_item++;
    CFDictionaryRef adj = unixnu_adjust_kc_dict(attributesToUpdate);
    OSStatus st = SecItemUpdate(query, adj != NULL ? adj : attributesToUpdate);
    if (adj != NULL) {
        CFRelease(adj);
    }
    t_in_sec_item--;
    return st;
}

DYLD_INTERPOSE(unixnu_SecItemAdd, SecItemAdd);
DYLD_INTERPOSE(unixnu_SecItemUpdate, SecItemUpdate);

/* ============================================================================
 * Module 2 & 3: Opt-in Loopback Anisette-v3 Relay, GSA 4-tuple, BAA Exemption,
 *               and Strict HTTPS *.icloud.com Header Alignment
 * ============================================================================ */

static pthread_mutex_t g_ani_mu = PTHREAD_MUTEX_INITIALIZER;
static char g_ani_url_cached[256] = "";
static int64_t g_ani_url_checked_ms = 0LL;
static NSDictionary *g_ani_hdrs_cached = nil;
static int64_t g_ani_hdrs_cached_ms = 0LL;

static bool
unixnu_read_anisette_url(char *out, size_t cap)
{
    int64_t now = unixnu_monotonic_ms();
    pthread_mutex_lock(&g_ani_mu);
    if (g_ani_url_checked_ms != 0LL && (now - g_ani_url_checked_ms) < UNIXNU_AUTH_RETRY_TTL_MS) {
        bool ok = (g_ani_url_cached[0] != '\0');
        if (ok && out != NULL && cap > 0u) {
            strlcpy(out, g_ani_url_cached, cap);
        }
        pthread_mutex_unlock(&g_ani_mu);
        return ok;
    }
    pthread_mutex_unlock(&g_ani_mu);

    char url_buf[256];
    url_buf[0] = '\0';
    int fd = unixnu_open_retry(UNIXNU_AUTH_ANISETTE_URL_PATH, O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC);
    if (fd >= 0) {
        struct stat st;
        if (fstat(fd, &st) == 0 && S_ISREG(st.st_mode) && st.st_size > 0 && st.st_size < 512) {
            char raw[512];
            ssize_t n = read(fd, raw, sizeof(raw) - 1u);
            if (n > 0) {
                raw[n] = '\0';
                (void)rw_anisette_sanitize_url(raw, url_buf, sizeof(url_buf));
            }
        }
        close(fd);
    }

    pthread_mutex_lock(&g_ani_mu);
    strlcpy(g_ani_url_cached, url_buf, sizeof(g_ani_url_cached));
    g_ani_url_checked_ms = now;
    bool ok = (g_ani_url_cached[0] != '\0');
    if (ok && out != NULL && cap > 0u) {
        strlcpy(out, g_ani_url_cached, cap);
    }
    pthread_mutex_unlock(&g_ani_mu);
    return ok;
}

static bool
unixnu_is_gsa_url(NSURL *url)
{
    if (url == nil) {
        return false;
    }
    NSString *scheme = url.scheme.lowercaseString;
    NSString *host = url.host.lowercaseString;
    if (![scheme isEqualToString:@"https"] || host == nil) {
        return false;
    }
    return [host isEqualToString:@"gsa.apple.com"] ||
           [host isEqualToString:@"gsas.apple.com"] ||
           [host isEqualToString:@"idmsa.apple.com"];
}

static bool
unixnu_is_icloud_https_url(NSURL *url)
{
    if (url == nil) {
        return false;
    }
    NSString *scheme = url.scheme.lowercaseString;
    NSString *host = url.host.lowercaseString;
    if (![scheme isEqualToString:@"https"] || host == nil) {
        return false;
    }
    return [host isEqualToString:@"icloud.com"] || [host hasSuffix:@".icloud.com"];
}

static NSDictionary *
unixnu_fetch_anisette_headers(void)
{
    char url_str[256];
    if (!unixnu_read_anisette_url(url_str, sizeof(url_str))) {
        return nil;
    }
    int64_t now = unixnu_monotonic_ms();
    pthread_mutex_lock(&g_ani_mu);
    if (g_ani_hdrs_cached != nil && (now - g_ani_hdrs_cached_ms) < UNIXNU_AUTH_ANISETTE_TTL_MS) {
        NSDictionary *copy = g_ani_hdrs_cached;
        pthread_mutex_unlock(&g_ani_mu);
        return copy;
    }
    pthread_mutex_unlock(&g_ani_mu);

    char host[128], path[128];
    uint16_t port = 0;
    if (!rw_anisette_parse_http_endpoint(url_str, host, sizeof(host), &port, path, sizeof(path))) {
        return nil;
    }
    if (!rw_anisette_is_loopback_url(url_str)) {
        return nil;
    }

    int fd = socket(AF_INET, SOCK_STREAM, 0);
    if (fd < 0) {
        return nil;
    }
    struct timeval tv = { .tv_sec = 2, .tv_usec = 0 };
    (void)setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
    (void)setsockopt(fd, SOL_SOCKET, SO_SNDTIMEO, &tv, sizeof(tv));

    struct sockaddr_in sa;
    memset(&sa, 0, sizeof(sa));
    sa.sin_family = AF_INET;
    sa.sin_port = htons(port);
    sa.sin_addr.s_addr = htonl(INADDR_LOOPBACK);

    if (connect(fd, (struct sockaddr *)&sa, sizeof(sa)) != 0) {
        close(fd);
        return nil;
    }
    char req[384];
    int req_len = snprintf(req, sizeof(req),
                           "GET %s HTTP/1.1\r\nHost: 127.0.0.1:%u\r\nConnection: close\r\n\r\n",
                           path, (unsigned)port);
    if (req_len <= 0 || send(fd, req, (size_t)req_len, 0) != req_len) {
        close(fd);
        return nil;
    }

    char resp[8192];
    size_t total = 0u;
    while (total + 1u < sizeof(resp)) {
        ssize_t r = recv(fd, resp + total, sizeof(resp) - 1u - total, 0);
        if (r < 0 && errno == EINTR) {
            continue;
        }
        if (r <= 0) {
            break;
        }
        total += (size_t)r;
    }
    close(fd);
    resp[total] = '\0';

    char *body = strstr(resp, "\r\n\r\n");
    if (body == NULL) {
        return nil;
    }
    body += 4;
    size_t body_len = total - (size_t)(body - resp);
    if (body_len < 2u) {
        return nil;
    }

    NSData *jsonData = [NSData dataWithBytes:body length:body_len];
    id parsed = [NSJSONSerialization JSONObjectWithData:jsonData options:0 error:nil];
    if (![parsed isKindOfClass:[NSDictionary class]]) {
        return nil;
    }
    NSDictionary *dict = (NSDictionary *)parsed;
    if (![dict[@"X-Apple-I-MD-M"] isKindOfClass:[NSString class]] ||
        ![dict[@"X-Apple-I-MD"] isKindOfClass:[NSString class]]) {
        return nil;
    }

    pthread_mutex_lock(&g_ani_mu);
    g_ani_hdrs_cached = [dict copy];
    g_ani_hdrs_cached_ms = now;
    pthread_mutex_unlock(&g_ani_mu);
    return g_ani_hdrs_cached;
}

static id
unixnu_build_ak_anisette_data(NSDictionary *hdrs)
{
    if (hdrs == nil) {
        return nil;
    }
    Class cls = objc_getClass("AKAnisetteData");
    if (cls == Nil) {
        return nil;
    }
    id obj = ((id (*)(id, SEL))objc_msgSend)((id)cls, sel_registerName("alloc"));
    obj = ((id (*)(id, SEL))objc_msgSend)(obj, sel_registerName("init"));
    if (obj == nil) {
        return nil;
    }
    NSString *mid = hdrs[@"X-Apple-I-MD-M"];
    NSString *otp = hdrs[@"X-Apple-I-MD"];
    NSString *rinfoStr = [hdrs[@"X-Apple-I-MD-RINFO"] description];
    uint64_t rinfo = rw_anisette_parse_rinfo(rinfoStr.UTF8String);
    if ([obj respondsToSelector:sel_registerName("setMachineID:")]) {
        ((void (*)(id, SEL, id))objc_msgSend)(obj, sel_registerName("setMachineID:"), mid);
    }
    if ([obj respondsToSelector:sel_registerName("setOneTimePassword:")]) {
        ((void (*)(id, SEL, id))objc_msgSend)(obj, sel_registerName("setOneTimePassword:"), otp);
    }
    if ([obj respondsToSelector:sel_registerName("setRoutingInfo:")]) {
        ((void (*)(id, SEL, uint64_t))objc_msgSend)(obj, sel_registerName("setRoutingInfo:"), rinfo);
    }
    return obj;
}

static void (*orig_nat_fetch_anisette)(id, SEL, void (^)(id, NSError *));
static void
hook_nat_fetch_anisette(id self, SEL _cmd, void (^completion)(id, NSError *))
{
    NSDictionary *hdrs = unixnu_fetch_anisette_headers();
    id data = unixnu_build_ak_anisette_data(hdrs);
    if (data != nil) {
        if (completion != nil) {
            completion(data, nil);
        }
        return;
    }
    void (*fn)(id, SEL, void (^)(id, NSError *)) = __atomic_load_n(&orig_nat_fetch_anisette, __ATOMIC_ACQUIRE);
    if (fn != NULL) {
        fn(self, _cmd, completion);
    }
}

static BOOL (*orig_nat_vm_baa_exempt)(id, SEL);
static BOOL
hook_nat_vm_baa_exempt(id self, SEL _cmd)
{
    char url[256];
    if (unixnu_read_anisette_url(url, sizeof(url))) {
        return YES;
    }
    BOOL (*fn)(id, SEL) = __atomic_load_n(&orig_nat_vm_baa_exempt, __ATOMIC_ACQUIRE);
    return fn != NULL ? fn(self, _cmd) : NO;
}

static void (*orig_ak_should_exclude_baa)(id, SEL, id, id, void (^)(BOOL, NSError *));
static void
hook_ak_should_exclude_baa(id self, SEL _cmd, id procName, id hostName, void (^completion)(BOOL, NSError *))
{
    char url[256];
    if (unixnu_read_anisette_url(url, sizeof(url))) {
        if (completion != nil) {
            completion(YES, nil);
        }
        return;
    }
    void (*fn)(id, SEL, id, id, void (^)(BOOL, NSError *)) =
        __atomic_load_n(&orig_ak_should_exclude_baa, __ATOMIC_ACQUIRE);
    if (fn != NULL) {
        fn(self, _cmd, procName, hostName, completion);
    }
}

static void (*orig_ak_sign_request)(id, SEL, NSMutableURLRequest *);
static void
hook_ak_sign_request(id self, SEL _cmd, NSMutableURLRequest *req)
{
    void (*fn)(id, SEL, NSMutableURLRequest *) = __atomic_load_n(&orig_ak_sign_request, __ATOMIC_ACQUIRE);
    if (fn != NULL) {
        fn(self, _cmd, req);
    }
    if (req == nil || ![req isKindOfClass:[NSMutableURLRequest class]]) {
        return;
    }
    NSURL *url = req.URL;
    bool is_gsa = unixnu_is_gsa_url(url);
    bool is_icloud = unixnu_is_icloud_https_url(url);
    if (!is_gsa && !is_icloud) {
        return;
    }
    NSDictionary *hdrs = unixnu_fetch_anisette_headers();
    if (hdrs == nil) {
        return;
    }
    NSString *mid = hdrs[@"X-Apple-I-MD-M"];
    NSString *otp = hdrs[@"X-Apple-I-MD"];
    NSString *lu = hdrs[@"X-Apple-I-MD-LU"];
    NSString *rinfo = [hdrs[@"X-Apple-I-MD-RINFO"] description];
    if (mid.length > 0) [req setValue:mid forHTTPHeaderField:@"X-Apple-I-MD-M"];
    if (otp.length > 0) [req setValue:otp forHTTPHeaderField:@"X-Apple-I-MD"];
    if (lu.length > 0) [req setValue:lu forHTTPHeaderField:@"X-Apple-I-MD-LU"];
    if (rinfo.length > 0) [req setValue:rinfo forHTTPHeaderField:@"X-Apple-I-MD-RINFO"];

    if (is_gsa || is_icloud) {
        NSString *gsaClient = hdrs[@"X-UniXNU-GSA-Client-Info"] ?: hdrs[@"X-MMe-Client-Info"];
        NSString *gsaDevId = hdrs[@"X-UniXNU-GSA-Device-Id"] ?: hdrs[@"X-Mme-Device-Id"];
        if (gsaClient.length > 0) [req setValue:gsaClient forHTTPHeaderField:@"X-MMe-Client-Info"];
        if (gsaDevId.length > 0) [req setValue:gsaDevId forHTTPHeaderField:@"X-Mme-Device-Id"];
    }
}

static void
install_auth_hooks(void)
{
    (void)unixnu_swizzle_method("AKNativeAnisetteService", "fetchAnisetteDataAndProvisionIfNecessary:withCompletion:",
                                false, (IMP)hook_nat_fetch_anisette, (IMP *)&orig_nat_fetch_anisette);
    (void)unixnu_swizzle_method("AKNativeAnisetteService", "_isProcessExemptedFromVMBAA",
                                false, (IMP)hook_nat_vm_baa_exempt, (IMP *)&orig_nat_vm_baa_exempt);
    (void)unixnu_swizzle_method("AKNativeAnisetteService",
                                "shouldExcludeFromBAAForProcess:hostName:completion:",
                                false, (IMP)hook_ak_should_exclude_baa, (IMP *)&orig_ak_should_exclude_baa);
    (void)unixnu_swizzle_method("AKAppleIDServerResourceLoadDelegate", "signRequest:",
                                false, (IMP)hook_ak_sign_request, (IMP *)&orig_ak_sign_request);
}

/* ============================================================================
 * Module 4: cdpd Non-SEP Interactive CDP/Octagon Guard (strictly cdpd)
 * ============================================================================ */

static bool
unixnu_cdpd_guard_enabled(void)
{
    int fd = unixnu_open_retry(UNIXNU_AUTH_CDPD_GUARD_PATH, O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC);
    if (fd < 0) {
        return true;
    }
    char raw[16];
    ssize_t n = read(fd, raw, sizeof(raw) - 1u);
    close(fd);
    if (n <= 0) {
        return true;
    }
    raw[n] = '\0';
    return raw[0] != '0';
}

static void (*orig_cdpd_handle_state)(id, SEL, id, id, void (^)(BOOL, BOOL, NSError *));
static void
hook_cdpd_handle_state(id self, SEL _cmd, id ctx, id uiProvider, void (^completion)(BOOL, BOOL, NSError *))
{
    if (g_is_cdpd && uiProvider != nil && unixnu_cdpd_guard_enabled()) {
        if (completion != nil) {
            void (^cb)(BOOL, BOOL, NSError *) = [completion copy];
            dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0), ^{
                cb(YES, NO, nil);
            });
        }
        return;
    }
    void (*fn)(id, SEL, id, id, void (^)(BOOL, BOOL, NSError *)) =
        __atomic_load_n(&orig_cdpd_handle_state, __ATOMIC_ACQUIRE);
    if (fn != NULL) {
        fn(self, _cmd, ctx, uiProvider, completion);
    }
}

static void (*orig_cdpd_repair_cdp)(id, SEL, id, id, void (^)(BOOL, NSError *));
static void
hook_cdpd_repair_cdp(id self, SEL _cmd, id ctx, id uiProvider, void (^completion)(BOOL, NSError *))
{
    if (g_is_cdpd && uiProvider != nil && unixnu_cdpd_guard_enabled()) {
        if (completion != nil) {
            void (^cb)(BOOL, NSError *) = [completion copy];
            dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0), ^{
                cb(YES, nil);
            });
        }
        return;
    }
    void (*fn)(id, SEL, id, id, void (^)(BOOL, NSError *)) =
        __atomic_load_n(&orig_cdpd_repair_cdp, __ATOMIC_ACQUIRE);
    if (fn != NULL) {
        fn(self, _cmd, ctx, uiProvider, completion);
    }
}

static void (*orig_cdpd_repair_pdp)(id, SEL, id, id, void (^)(BOOL, NSError *));
static void
hook_cdpd_repair_pdp(id self, SEL _cmd, id ctx, id uiProvider, void (^completion)(BOOL, NSError *))
{
    if (g_is_cdpd && uiProvider != nil && unixnu_cdpd_guard_enabled()) {
        if (completion != nil) {
            void (^cb)(BOOL, NSError *) = [completion copy];
            dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0), ^{
                cb(YES, nil);
            });
        }
        return;
    }
    void (*fn)(id, SEL, id, id, void (^)(BOOL, NSError *)) =
        __atomic_load_n(&orig_cdpd_repair_pdp, __ATOMIC_ACQUIRE);
    if (fn != NULL) {
        fn(self, _cmd, ctx, uiProvider, completion);
    }
}

static void (*orig_cdpd_should_repair)(id, SEL, id, BOOL, void (^)(BOOL, NSError *));
static void
hook_cdpd_should_repair(id self, SEL _cmd, id ctx, BOOL forceFetch, void (^completion)(BOOL, NSError *))
{
    if (g_is_cdpd && unixnu_cdpd_guard_enabled()) {
        if (completion != nil) {
            void (^cb)(BOOL, NSError *) = [completion copy];
            dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0), ^{
                cb(NO, nil);
            });
        }
        return;
    }
    void (*fn)(id, SEL, id, BOOL, void (^)(BOOL, NSError *)) =
        __atomic_load_n(&orig_cdpd_should_repair, __ATOMIC_ACQUIRE);
    if (fn != NULL) {
        fn(self, _cmd, ctx, forceFetch, completion);
    }
}

static void
install_cdpd_hooks(void)
{
    (void)unixnu_swizzle_method("CDPDClientHandler",
                                "handleCloudDataProtectionStateWithContext:uiProvider:completion:",
                                false, (IMP)hook_cdpd_handle_state, (IMP *)&orig_cdpd_handle_state);
    (void)unixnu_swizzle_method("CDPDClientHandler",
                                "repairCloudDataProtectionStateWithContext:uiProvider:completion:",
                                false, (IMP)hook_cdpd_repair_cdp, (IMP *)&orig_cdpd_repair_cdp);
    (void)unixnu_swizzle_method("CDPDClientHandler",
                                "repairPDPStateWithContext:uiProvider:completion:",
                                false, (IMP)hook_cdpd_repair_pdp, (IMP *)&orig_cdpd_repair_pdp);
    (void)unixnu_swizzle_method("CDPDClientHandler",
                                "shouldPerformRepairForContext:forceFetch:completion:",
                                false, (IMP)hook_cdpd_should_repair, (IMP *)&orig_cdpd_should_repair);
}

/* ============================================================================
 * Module 5: cloudd Personal Persona & *.icloud-content.com HTTP/3 Guard
 * ============================================================================ */

static NSString *(*orig_ckpersona_identifier)(id, SEL);
static NSString *
hook_ckpersona_identifier(id self, SEL _cmd)
{
    NSString *(*fn)(id, SEL) = __atomic_load_n(&orig_ckpersona_identifier, __ATOMIC_ACQUIRE);
    NSString *val = fn != NULL ? fn(self, _cmd) : nil;
    if (val != nil && [val caseInsensitiveCompare:@UNIXNU_LEGACY_SYNTH_PERSONA] == NSOrderedSame) {
        return @UNIXNU_PERSONAL_PERSONA_FALLBACK;
    }
    return val;
}

static void (*orig_c2_set_http3)(id, SEL, BOOL);
static void
hook_c2_set_http3(id self, SEL _cmd, BOOL enabled)
{
    void (*fn)(id, SEL, BOOL) = __atomic_load_n(&orig_c2_set_http3, __ATOMIC_ACQUIRE);
    if (fn != NULL) {
        fn(self, _cmd, g_is_cloudd ? NO : enabled);
    }
}

static void
install_cloudd_hooks(void)
{
    (void)unixnu_swizzle_method("CKPersona", "identifier", false,
                                (IMP)hook_ckpersona_identifier, (IMP *)&orig_ckpersona_identifier);
    (void)unixnu_swizzle_method("C2RequestOptions", "set_allowsHTTP3:", false,
                                (IMP)hook_c2_set_http3, (IMP *)&orig_c2_set_http3);
}

/* ============================================================================
 * Module 6: apsd Standalone PKCS#12 Client Identity & BAA Opt-Out (PART 4F)
 * ============================================================================ */

static pthread_mutex_t g_apsd_mu = PTHREAD_MUTEX_INITIALIZER;
static SecIdentityRef g_apsd_identity = NULL;
static int64_t g_apsd_last_attempt_ms = 0LL;

static BOOL (*orig_aps_baa_enabled)(id, SEL);
static BOOL (*orig_aps_use_multi)(id, SEL);
static BOOL (*orig_aps_dev_id_supported)(id, SEL);
static BOOL (*orig_aps_albert_supported)(id, SEL);
static void (*orig_aps_copy_identity)(id, SEL, SecIdentityRef *);
static BOOL (*orig_aps_underlying_changed)(id, SEL);

static void
unixnu_secure_zero(void *buf, size_t len)
{
    volatile unsigned char *p = (volatile unsigned char *)buf;
    for (size_t i = 0u; i < len; i++) {
        p[i] = 0u;
    }
}

static bool
unixnu_read_regular_file(const char *path, uint8_t *buf, size_t cap, size_t *out_len)
{
    if (out_len != NULL) {
        *out_len = 0u;
    }
    int fd = unixnu_open_retry(path, O_RDONLY | O_NOFOLLOW | O_CLOEXEC);
    if (fd < 0) {
        return false;
    }
    struct stat st;
    if (fstat(fd, &st) != 0 || !S_ISREG(st.st_mode) || st.st_size <= 0 || (size_t)st.st_size > cap) {
        close(fd);
        return false;
    }
    size_t target = (size_t)st.st_size;
    size_t off = 0u;
    while (off < target) {
        ssize_t r = read(fd, buf + off, target - off);
        if (r < 0 && errno == EINTR) {
            continue;
        }
        if (r <= 0) {
            close(fd);
            return false;
        }
        off += (size_t)r;
    }
    close(fd);
    if (out_len != NULL) {
        *out_len = off;
    }
    return true;
}

static void
unixnu_apsd_load_p12_locked(void)
{
    static const char *const k_p12_paths[2] = {
        UNIXNU_AUTH_APNS_P12_PRIMARY,
        UNIXNU_AUTH_APNS_P12_FALLBACK,
    };
    static const char *const k_pass_paths[2] = {
        UNIXNU_AUTH_APNS_PASS_PRIMARY,
        UNIXNU_AUTH_APNS_PASS_FALLBACK,
    };
    uint8_t *p12_buf = (uint8_t *)malloc(UNIXNU_AUTH_APNS_P12_MAX_BYTES);
    if (p12_buf == NULL) {
        return;
    }
    size_t p12_len = 0u;
    int chosen = -1;
    for (int i = 0; i < 2; i++) {
        if (unixnu_read_regular_file(k_p12_paths[i], p12_buf, UNIXNU_AUTH_APNS_P12_MAX_BYTES, &p12_len)) {
            chosen = i;
            break;
        }
    }
    if (chosen < 0) {
        unixnu_secure_zero(p12_buf, UNIXNU_AUTH_APNS_P12_MAX_BYTES);
        free(p12_buf);
        return;
    }

    char pass_buf[UNIXNU_AUTH_APNS_PASS_MAX_BYTES + 1u];
    memset(pass_buf, 0, sizeof(pass_buf));
    size_t pass_len = 0u;
    if (unixnu_read_regular_file(k_pass_paths[chosen], (uint8_t *)pass_buf, UNIXNU_AUTH_APNS_PASS_MAX_BYTES,
                                 &pass_len)) {
        pass_buf[pass_len] = '\0';
        pass_buf[strcspn(pass_buf, "\r\n")] = '\0';
    }

    @autoreleasepool {
        NSData *p12Data = [NSData dataWithBytes:p12_buf length:p12_len];
        NSString *p12Pass = [NSString stringWithUTF8String:pass_buf] ?: @"";
        NSDictionary *opts = @{ (__bridge id)kSecImportExportPassphrase : p12Pass };
        CFArrayRef items = NULL;
        OSStatus st = SecPKCS12Import((__bridge CFDataRef)p12Data, (__bridge CFDictionaryRef)opts, &items);
        if (st == errSecSuccess && items != NULL) {
            CFIndex cnt = CFArrayGetCount(items);
            for (CFIndex i = 0; i < cnt; i++) {
                CFTypeRef elem = CFArrayGetValueAtIndex(items, i);
                if (elem == NULL || CFGetTypeID(elem) != CFDictionaryGetTypeID()) {
                    continue;
                }
                CFTypeRef val = CFDictionaryGetValue((CFDictionaryRef)elem, kSecImportItemIdentity);
                if (val == NULL || CFGetTypeID(val) != SecIdentityGetTypeID()) {
                    continue;
                }
                SecIdentityRef ident = (SecIdentityRef)val;
                SecCertificateRef cert = NULL;
                SecKeyRef pkey = NULL;
                OSStatus c_st = SecIdentityCopyCertificate(ident, &cert);
                OSStatus k_st = SecIdentityCopyPrivateKey(ident, &pkey);
                if (c_st == errSecSuccess && cert != NULL && k_st == errSecSuccess && pkey != NULL) {
                    g_apsd_identity = (SecIdentityRef)CFRetain(ident);
                    unixnu_log("unixnu_ios_auth[apsd]: loaded standalone P12 identity (%s)\n", k_p12_paths[chosen]);
                }
                if (cert != NULL) CFRelease(cert);
                if (pkey != NULL) CFRelease(pkey);
                if (g_apsd_identity != NULL) break;
            }
            CFRelease(items);
        }
    }

    unixnu_secure_zero(pass_buf, sizeof(pass_buf));
    unixnu_secure_zero(p12_buf, UNIXNU_AUTH_APNS_P12_MAX_BYTES);
    free(p12_buf);
}

static SecIdentityRef
unixnu_apsd_copy_identity(void)
{
    if (!g_is_apsd) {
        return NULL;
    }
    pthread_mutex_lock(&g_apsd_mu);
    if (g_apsd_identity != NULL) {
        SecIdentityRef out = (SecIdentityRef)CFRetain(g_apsd_identity);
        pthread_mutex_unlock(&g_apsd_mu);
        return out;
    }
    int64_t now = unixnu_monotonic_ms();
    if (g_apsd_last_attempt_ms == 0LL || (now - g_apsd_last_attempt_ms) >= UNIXNU_AUTH_RETRY_TTL_MS) {
        g_apsd_last_attempt_ms = now;
        unixnu_apsd_load_p12_locked();
    }
    SecIdentityRef out = g_apsd_identity != NULL ? (SecIdentityRef)CFRetain(g_apsd_identity) : NULL;
    pthread_mutex_unlock(&g_apsd_mu);
    return out;
}

static bool
unixnu_apsd_has_identity(void)
{
    SecIdentityRef ident = unixnu_apsd_copy_identity();
    if (ident != NULL) {
        CFRelease(ident);
        return true;
    }
    return false;
}

static BOOL
hook_aps_baa_enabled(id self, SEL _cmd)
{
    if (unixnu_apsd_has_identity()) return NO;
    BOOL (*fn)(id, SEL) = __atomic_load_n(&orig_aps_baa_enabled, __ATOMIC_ACQUIRE);
    return fn != NULL ? fn(self, _cmd) : NO;
}

static BOOL
hook_aps_use_multi(id self, SEL _cmd)
{
    if (unixnu_apsd_has_identity()) return NO;
    BOOL (*fn)(id, SEL) = __atomic_load_n(&orig_aps_use_multi, __ATOMIC_ACQUIRE);
    return fn != NULL ? fn(self, _cmd) : NO;
}

static BOOL
hook_aps_dev_id_supported(id self, SEL _cmd)
{
    if (unixnu_apsd_has_identity()) return NO;
    BOOL (*fn)(id, SEL) = __atomic_load_n(&orig_aps_dev_id_supported, __ATOMIC_ACQUIRE);
    return fn != NULL ? fn(self, _cmd) : NO;
}

static BOOL
hook_aps_albert_supported(id self, SEL _cmd)
{
    if (unixnu_apsd_has_identity()) return YES;
    BOOL (*fn)(id, SEL) = __atomic_load_n(&orig_aps_albert_supported, __ATOMIC_ACQUIRE);
    return fn != NULL ? fn(self, _cmd) : NO;
}

static void
hook_aps_copy_identity(id self, SEL _cmd, SecIdentityRef *outIdentity)
{
    SecIdentityRef ident = unixnu_apsd_copy_identity();
    if (ident != NULL) {
        if (outIdentity != NULL) {
            *outIdentity = ident;
        } else {
            CFRelease(ident);
        }
        return;
    }
    void (*fn)(id, SEL, SecIdentityRef *) = __atomic_load_n(&orig_aps_copy_identity, __ATOMIC_ACQUIRE);
    if (fn != NULL) {
        fn(self, _cmd, outIdentity);
    }
}

static BOOL
hook_aps_underlying_changed(id self, SEL _cmd)
{
    if (unixnu_apsd_has_identity()) return NO;
    BOOL (*fn)(id, SEL) = __atomic_load_n(&orig_aps_underlying_changed, __ATOMIC_ACQUIRE);
    return fn != NULL ? fn(self, _cmd) : NO;
}

static void
install_apsd_hooks(void)
{
    (void)unixnu_swizzle_method("APSIdentityUtilities", "baaPushIdentityEnabled", false,
                                (IMP)hook_aps_baa_enabled, (IMP *)&orig_aps_baa_enabled);
    (void)unixnu_swizzle_method("APSIdentityUtilities", "useMultiIdentityProvider", false,
                                (IMP)hook_aps_use_multi, (IMP *)&orig_aps_use_multi);
    (void)unixnu_swizzle_method("APSIdentityUtilities", "deviceIdentitySupported", false,
                                (IMP)hook_aps_dev_id_supported, (IMP *)&orig_aps_dev_id_supported);
    (void)unixnu_swizzle_method("APSIdentityUtilities", "albertIdentitySupported", false,
                                (IMP)hook_aps_albert_supported, (IMP *)&orig_aps_albert_supported);
    (void)unixnu_swizzle_method("APSKeychainClientIdentityProvider", "_copyClientIdentityFromKeychain:", false,
                                (IMP)hook_aps_copy_identity, (IMP *)&orig_aps_copy_identity);
    (void)unixnu_swizzle_method("APSKeychainClientIdentityProvider", "hasUnderlyingIdentityChanged", false,
                                (IMP)hook_aps_underlying_changed, (IMP *)&orig_aps_underlying_changed);
}

/* ============================================================================
 * Entrypoint
 * ============================================================================ */

__attribute__((constructor))
static void
unixnu_ios_auth_compat_init(void)
{
    const char *pn = getprogname();
    if (pn != NULL && *pn != '\0') {
        strlcpy(g_proc, pn, sizeof(g_proc));
    }
    const char *v = getenv("UNIXNU_AUTH_VERBOSE");
    g_verbose = (v != NULL && strcmp(v, "1") == 0);

    g_is_akd = (strcmp(g_proc, "akd") == 0);
    g_is_apsd = (strcmp(g_proc, "apsd") == 0);
    g_is_cdpd = (strcmp(g_proc, "cdpd") == 0);
    g_is_cloudd = (strcmp(g_proc, "cloudd") == 0);
    g_is_auth_client = g_is_akd ||
                       strcmp(g_proc, "accountsd") == 0 ||
                       strcmp(g_proc, "appleaccountd") == 0 ||
                       strcmp(g_proc, "Preferences") == 0 ||
                       strcmp(g_proc, "appstored") == 0 ||
                       strcmp(g_proc, "AppStore") == 0 ||
                       strcmp(g_proc, "itunesstored") == 0;

    g_needs_kc_compat = g_is_auth_client || g_is_apsd || g_is_cloudd ||
                        strcmp(g_proc, "bird") == 0 ||
                        strcmp(g_proc, "fileproviderd") == 0 ||
                        strcmp(g_proc, "ckdiscretionaryd") == 0 ||
                        strcmp(g_proc, "identityservicesd") == 0 ||
                        strcmp(g_proc, "nsurlsessiond") == 0;

    if (g_is_cdpd) {
        install_cdpd_hooks();
    }
    if (g_is_cloudd) {
        install_cloudd_hooks();
    }
    if (g_is_apsd) {
        install_apsd_hooks();
    }
    if (g_is_auth_client) {
        install_auth_hooks();
    }
}
