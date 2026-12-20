/* SPDX-License-Identifier: BSD-2-Clause-Patent */
/*
 * unixnu-session-restorer.m - Wallpaper-first, lightweight-first serial macOS
 * session restorer Aqua LaunchAgent for UniXNU macOS targets.
 *
 * Designed for zero /System modification, -Wl,-no_inits cleanliness,
 * zero Screen Recording TCC prompts, and zero idle polling.
 */

#import <AppKit/AppKit.h>
#import <CoreGraphics/CoreGraphics.h>
#import <Foundation/Foundation.h>

#include <errno.h>
#include <fcntl.h>
#include <libproc.h>
#include <mach/mach_time.h>
#include <os/log.h>
#include <signal.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/file.h>
#include <sys/proc_info.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <sys/sysctl.h>
#include <time.h>
#include <unistd.h>
#include <uuid/uuid.h>

#include "SessionRestoreCore.h"

static const char kSubsystem[] = "org.unixnu.session-restore";
static NSString *const kDefaultLogPath = @"/tmp/unixnu-session-restore.log";
static const uint64_t kMaxLogBytes = 2u * 1024u * 1024u;
#define kMaxTrackedPids 128u
#define kMaxBlacklistEntries 64u

/* ---- Monotonic Time & Logging ---- */

static uint64_t sr_monotonic_ms(void) {
    return clock_gettime_nsec_np(CLOCK_UPTIME_RAW) / 1000000ULL;
}

typedef struct SrLogger {
    FILE *fp;
    os_log_t oslog;
    uint64_t start_ms;
    bool echo_stdout;
} SrLogger;

static void sr_log_open(SrLogger *lg, const char *path, bool echo_stdout, bool append_file) {
    lg->fp = NULL;
    lg->oslog = os_log_create(kSubsystem, "restorer");
    lg->start_ms = sr_monotonic_ms();
    lg->echo_stdout = echo_stdout;

    if (path && path[0] != '\0') {
        struct stat st;
        const char *mode = "a";
        if (!append_file) {
            mode = "w";
        } else if (stat(path, &st) == 0 && (uint64_t)st.st_size > kMaxLogBytes) {
            mode = "w";
        }
        lg->fp = fopen(path, mode);
        if (lg->fp) {
            setvbuf(lg->fp, NULL, _IOLBF, 0);
        }
    }
}

static void sr_log_close(SrLogger *lg) {
    if (lg && lg->fp) {
        fclose(lg->fp);
        lg->fp = NULL;
    }
}

static void sr_logf(SrLogger *lg, const char *fmt, ...) __attribute__((format(printf, 2, 3)));
static void sr_logf(SrLogger *lg, const char *fmt, ...) {
    char msg[2048];
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(msg, sizeof(msg), fmt, ap);
    va_end(ap);

    uint64_t now_ms = sr_monotonic_ms();
    uint64_t rel_ms = (lg && now_ms >= lg->start_ms) ? (now_ms - lg->start_ms) : 0;

    time_t wall = time(NULL);
    struct tm tm_now;
    localtime_r(&wall, &tm_now);
    char tbuf[32];
    strftime(tbuf, sizeof(tbuf), "%Y-%m-%d %H:%M:%S", &tm_now);

    if (lg && lg->fp) {
        fprintf(lg->fp, "%s [+%llu.%03llus] %s\n",
                tbuf,
                (unsigned long long)(rel_ms / 1000ULL),
                (unsigned long long)(rel_ms % 1000ULL),
                msg);
    }
    if (lg && lg->echo_stdout) {
        printf("[+%llu.%03llus] %s\n",
               (unsigned long long)(rel_ms / 1000ULL),
               (unsigned long long)(rel_ms % 1000ULL),
               msg);
        fflush(stdout);
    }
    if (lg && lg->oslog) {
        os_log_info(lg->oslog, "%{public}s", msg);
    }
}

/* ---- Sysctl Probes ---- */

static NSString *sr_read_boot_session_uuid(void) {
    char buf[128];
    size_t len = sizeof(buf);
    memset(buf, 0, sizeof(buf));
    if (sysctlbyname("kern.bootsessionuuid", buf, &len, NULL, 0) == 0 && buf[0] != '\0') {
        return [NSString stringWithUTF8String:buf];
    }
    return @"UNKNOWN-BOOT-UUID";
}

/*
 * Combine kern.bootsessionuuid with the current Aqua loginwindow instance
 * (PID + process start second). This stays identical if the LaunchAgent
 * reloads/crashes within the same login session, while changing on both
 * full reboots and macOS Log Out -> Log In (useful on RAM-booted systems).
 */
static NSString *sr_read_login_session_key(void) {
    NSString *bootUUID = sr_read_boot_session_uuid();
    NSArray<NSRunningApplication *> *lws =
        [NSRunningApplication runningApplicationsWithBundleIdentifier:@"com.apple.loginwindow"];
    pid_t lwPid = 0;
    uint64_t lwStartSec = 0;
    for (NSRunningApplication *app in lws) {
        if (!app.isTerminated && app.processIdentifier > 0) {
            lwPid = app.processIdentifier;
            struct proc_bsdinfo bi;
            memset(&bi, 0, sizeof(bi));
            if (proc_pidinfo(lwPid, PROC_PIDTBSDINFO, 0, &bi, (int)sizeof(bi)) == (int)sizeof(bi)) {
                lwStartSec = (uint64_t)bi.pbi_start_tvsec;
            }
            break;
        }
    }
    if (lwPid > 0) {
        return [NSString stringWithFormat:@"%@:lw=%d:%llu",
                                          bootUUID, lwPid, (unsigned long long)lwStartSec];
    }
    return bootUUID;
}

static SrMemPressure sr_read_mem_pressure(int *out_raw) {
    int level = 1;
    size_t len = sizeof(level);
    if (sysctlbyname("kern.memorystatus_vm_pressure_level", &level, &len, NULL, 0) != 0) {
        if (out_raw) {
            *out_raw = -1;
        }
        return SR_MEM_NORMAL;
    }
    if (out_raw) {
        *out_raw = level;
    }
    return sr_mem_pressure_from_sysctl(level);
}

/* ---- Config, Blacklist, Paths ---- */

typedef struct SrPaths {
    NSString *baseDir;
    NSString *configPath;
    NSString *mruPath;
    NSString *statePath;
    NSString *logPath;
} SrPaths;

typedef struct SrBundleList {
    char items[kMaxBlacklistEntries][SR_BUNDLE_ID_MAX];
    size_t count;
} SrBundleList;

typedef struct SrConfigLists {
    SrBundleList blacklist;
    SrBundleList pinned;
    SrBundleList light_overrides;
    SrBundleList heavy_overrides;
} SrConfigLists;

static void sr_bundle_list_add(SrBundleList *bl, const char *bundle_id) {
    if (!bl || !bundle_id || bundle_id[0] == '\0' || bl->count >= kMaxBlacklistEntries) {
        return;
    }
    sr_copy_str(bl->items[bl->count], sizeof(bl->items[bl->count]), bundle_id);
    bl->count++;
}

static size_t sr_bundle_list_ptrs(const SrBundleList *bl, const char *out[kMaxBlacklistEntries]) {
    if (!bl) {
        return 0;
    }
    size_t n = bl->count < kMaxBlacklistEntries ? bl->count : kMaxBlacklistEntries;
    for (size_t i = 0; i < n; ++i) {
        out[i] = bl->items[i];
    }
    return n;
}

static void sr_config_lists_init(SrConfigLists *lists) {
    memset(lists, 0, sizeof(*lists));
}

static void sr_load_bundle_array(NSDictionary *dict, NSString *key, SrBundleList *dst) {
    id raw = dict[key];
    if ([raw isKindOfClass:[NSArray class]]) {
        for (id item in (NSArray *)raw) {
            if ([item isKindOfClass:[NSString class]]) {
                sr_bundle_list_add(dst, [(NSString *)item UTF8String]);
            }
        }
    }
}

static SrRoutingPolicy sr_make_routing_policy(const SrConfigLists *lists,
                                              const char *pinnedBuf[kMaxBlacklistEntries],
                                              const char *lightBuf[kMaxBlacklistEntries],
                                              const char *heavyBuf[kMaxBlacklistEntries]) {
    SrRoutingPolicy p;
    memset(&p, 0, sizeof(p));
    if (lists) {
        p.pinned_bundles = pinnedBuf;
        p.pinned_count = sr_bundle_list_ptrs(&lists->pinned, pinnedBuf);
        p.light_override_bundles = lightBuf;
        p.light_override_count = sr_bundle_list_ptrs(&lists->light_overrides, lightBuf);
        p.heavy_override_bundles = heavyBuf;
        p.heavy_override_count = sr_bundle_list_ptrs(&lists->heavy_overrides, heavyBuf);
    }
    return p;
}

static uint8_t sr_detect_bundle_static_hint(const char *bundle_id, const char *app_path) {
    bool hasHeavyFw = false;
    if (app_path && app_path[0] != '\0') {
        NSString *base = [NSString stringWithUTF8String:app_path];
        if (base.length > 0) {
            NSString *fwDir = [base stringByAppendingPathComponent:@"Contents/Frameworks"];
            NSFileManager *fm = [NSFileManager defaultManager];
            if ([fm fileExistsAtPath:fwDir]) {
                static NSString *const kHeavyFrameworks[] = {
                    @"Electron Framework.framework",
                    @"Chromium Embedded Framework.framework",
                    @"Google Chrome Framework.framework",
                    @"Microsoft Edge Framework.framework",
                    @"Brave Browser Framework.framework",
                    @"QtCore.framework",
                    @"QtGui.framework",
                    @"nwjs Framework.framework",
                };
                for (size_t i = 0; i < sizeof(kHeavyFrameworks) / sizeof(kHeavyFrameworks[0]); ++i) {
                    NSString *cand = [fwDir stringByAppendingPathComponent:kHeavyFrameworks[i]];
                    if ([fm fileExistsAtPath:cand]) {
                        hasHeavyFw = true;
                        break;
                    }
                }
            }
        }
    }
    return (uint8_t)sr_builtin_static_hint(bundle_id, app_path, hasHeavyFw);
}

static SrPaths sr_default_paths(void) {
    NSString *home = NSHomeDirectory();
    NSString *base = [home stringByAppendingPathComponent:@"Library/Application Support/UniXNU"];
    SrPaths p;
    p.baseDir = base;
    p.configPath = [base stringByAppendingPathComponent:@"session-restore-config.plist"];
    p.mruPath = [base stringByAppendingPathComponent:@"session-restore.plist"];
    p.statePath = [base stringByAppendingPathComponent:@"session-restore-state.plist"];
    p.logPath = kDefaultLogPath;
    return p;
}

static void sr_ensure_parent_dir(NSString *filePath) {
    NSString *dir = [filePath stringByDeletingLastPathComponent];
    if (dir.length == 0) {
        return;
    }
    [[NSFileManager defaultManager] createDirectoryAtPath:dir
                              withIntermediateDirectories:YES
                                               attributes:nil
                                                    error:nil];
}

static uint32_t sr_dict_u32(NSDictionary *dict, NSString *key, uint32_t fallback) {
    id val = dict[key];
    if ([val isKindOfClass:[NSNumber class]]) {
        long long n = [(NSNumber *)val longLongValue];
        if (n >= 0 && n <= UINT32_MAX) {
            return (uint32_t)n;
        }
    }
    return fallback;
}

static bool sr_dict_bool(NSDictionary *dict, NSString *key, bool fallback) {
    id val = dict[key];
    if ([val isKindOfClass:[NSNumber class]]) {
        return [(NSNumber *)val boolValue] ? true : false;
    }
    return fallback;
}

static void sr_load_config(NSString *path, SrConfig *cfg, SrConfigLists *lists) {
    *cfg = sr_config_default();
    sr_config_lists_init(lists);

    if (!path || ![[NSFileManager defaultManager] fileExistsAtPath:path]) {
        sr_config_sanitize(cfg);
        return;
    }
    NSDictionary *dict = [NSDictionary dictionaryWithContentsOfFile:path];
    if (![dict isKindOfClass:[NSDictionary class]]) {
        sr_config_sanitize(cfg);
        return;
    }

    cfg->enabled = sr_dict_bool(dict, @"Enabled", cfg->enabled);
    cfg->trackpad_gesture_self_heal =
        sr_dict_bool(dict, @"TrackpadGestureSelfHeal", cfg->trackpad_gesture_self_heal);
    cfg->max_apps = sr_dict_u32(dict, @"MaxApps", cfg->max_apps);
    cfg->activate_each = sr_dict_bool(dict, @"ActivateEach", cfg->activate_each);
    cfg->stop_on_mem_warn = sr_dict_bool(dict, @"StopOnMemWarn", cfg->stop_on_mem_warn);
    cfg->wallpaper_timeout_ms = sr_dict_u32(dict, @"WallpaperTimeoutMs", cfg->wallpaper_timeout_ms);
    cfg->finder_grace_ms = sr_dict_u32(dict, @"FinderGraceMs", cfg->finder_grace_ms);
    cfg->app_window_timeout_ms = sr_dict_u32(dict, @"AppWindowTimeoutMs", cfg->app_window_timeout_ms);
    cfg->app_settle_timeout_ms = sr_dict_u32(dict, @"AppSettleTimeoutMs", cfg->app_settle_timeout_ms);
    cfg->settle_cpu_pct = sr_dict_u32(dict, @"SettleCpuPct", cfg->settle_cpu_pct);
    cfg->settle_hold_ms = sr_dict_u32(dict, @"SettleHoldMs", cfg->settle_hold_ms);
    cfg->min_post_window_ms = sr_dict_u32(dict, @"MinPostWindowMs", cfg->min_post_window_ms);
    cfg->inter_app_cooldown_ms = sr_dict_u32(dict, @"InterAppCooldownMs", cfg->inter_app_cooldown_ms);
    cfg->min_window_px = sr_dict_u32(dict, @"MinWindowPx", cfg->min_window_px);
    cfg->wallpaper_min_px = sr_dict_u32(dict, @"WallpaperMinPx", cfg->wallpaper_min_px);
    cfg->terminate_grace_ms = sr_dict_u32(dict, @"TerminateGraceMs", cfg->terminate_grace_ms);
    cfg->terminate_burst_grace_ms = sr_dict_u32(dict, @"TerminateBurstGraceMs", cfg->terminate_burst_grace_ms);
    cfg->light_max_settle_ms = sr_dict_u32(dict, @"LightMaxSettleMs", cfg->light_max_settle_ms);
    cfg->heavy_min_settle_ms = sr_dict_u32(dict, @"HeavyMinSettleMs", cfg->heavy_min_settle_ms);
    cfg->light_max_rss_mb = sr_dict_u32(dict, @"LightMaxRssMb", cfg->light_max_rss_mb);
    cfg->heavy_min_rss_mb = sr_dict_u32(dict, @"HeavyMinRssMb", cfg->heavy_min_rss_mb);
    cfg->heavy_min_tree_pids = sr_dict_u32(dict, @"HeavyMinTreePids", cfg->heavy_min_tree_pids);

    id rawMode = dict[@"RoutingMode"];
    if ([rawMode isKindOfClass:[NSString class]]) {
        NSString *m = [(NSString *)rawMode lowercaseString];
        if ([m isEqualToString:@"mru"] || [m isEqualToString:@"mru-only"]) {
            cfg->routing_mode = SR_ROUTE_MRU_ONLY;
        } else {
            cfg->routing_mode = SR_ROUTE_LIGHTWEIGHT_FIRST;
        }
    }

    sr_load_bundle_array(dict, @"Blacklist", &lists->blacklist);
    sr_load_bundle_array(dict, @"PinnedApps", &lists->pinned);
    sr_load_bundle_array(dict, @"LightApps", &lists->light_overrides);
    sr_load_bundle_array(dict, @"HeavyApps", &lists->heavy_overrides);
    sr_config_sanitize(cfg);
}

/* ---- Persistence: MRU & State ---- */

static bool sr_load_mru_file(NSString *path, SrMruList *mru, const SrConfigLists *lists) {
    sr_mru_init(mru);
    if (!path || ![[NSFileManager defaultManager] fileExistsAtPath:path]) {
        return false;
    }
    NSDictionary *dict = [NSDictionary dictionaryWithContentsOfFile:path];
    if (![dict isKindOfClass:[NSDictionary class]]) {
        return false;
    }
    NSArray *apps = dict[@"Apps"];
    if (![apps isKindOfClass:[NSArray class]]) {
        return true;
    }
    const char *blPtrs[kMaxBlacklistEntries];
    size_t blCount = sr_bundle_list_ptrs(lists ? &lists->blacklist : NULL, blPtrs);
    for (id item in apps) {
        if (![item isKindOfClass:[NSDictionary class]]) {
            continue;
        }
        NSDictionary *ad = (NSDictionary *)item;
        NSString *bid = [ad[@"BundleID"] isKindOfClass:[NSString class]] ? ad[@"BundleID"] : nil;
        NSString *appPath = [ad[@"Path"] isKindOfClass:[NSString class]] ? ad[@"Path"] : @"";
        NSNumber *epochNum = [ad[@"LastActiveEpoch"] isKindOfClass:[NSNumber class]] ? ad[@"LastActiveEpoch"] : @0;
        if (bid.length == 0) {
            continue;
        }
        const char *cbid = [bid UTF8String];
        if (sr_is_excluded_bundle(cbid, blPtrs, blCount)) {
            continue;
        }
        const char *cpath = [appPath UTF8String];
        sr_mru_append_if_missing(mru, cbid, cpath, [epochNum longLongValue]);
        uint32_t avgMs = sr_dict_u32(ad, @"AvgSettleMs", 0u);
        uint32_t rssMb = sr_dict_u32(ad, @"LastRssMb", 0u);
        uint32_t pids = sr_dict_u32(ad, @"LastTreePids", 0u);
        uint32_t hint = sr_dict_u32(ad, @"StaticHint", 0u);
        if (hint == SR_HINT_NONE) {
            hint = sr_detect_bundle_static_hint(cbid, cpath);
        }
        int idx = sr_mru_find(mru, cbid);
        if (idx >= 0) {
            mru->items[idx].avg_settle_ms = avgMs;
            mru->items[idx].last_rss_mb = rssMb;
            mru->items[idx].last_tree_pids = (uint16_t)(pids > UINT16_MAX ? UINT16_MAX : pids);
            mru->items[idx].static_hint = (uint8_t)(hint > 3u ? 0u : hint);
        }
    }
    return true;
}

static bool sr_save_mru_file(NSString *path, const SrMruList *mru) {
    if (!path || !mru) {
        return false;
    }
    sr_ensure_parent_dir(path);

    NSMutableArray *apps = [NSMutableArray arrayWithCapacity:mru->count];
    for (size_t i = 0; i < mru->count && i < SR_MAX_ENTRIES; ++i) {
        const SrAppEntry *e = &mru->items[i];
        if (e->bundle_id[0] == '\0') {
            continue;
        }
        NSString *bid = [NSString stringWithUTF8String:e->bundle_id];
        NSString *ap = [NSString stringWithUTF8String:e->app_path];
        if (!bid) {
            continue;
        }
        [apps addObject:@{
            @"BundleID": bid,
            @"Path": ap ?: @"",
            @"LastActiveEpoch": @(e->last_active_epoch),
            @"AvgSettleMs": @(e->avg_settle_ms),
            @"LastRssMb": @(e->last_rss_mb),
            @"LastTreePids": @(e->last_tree_pids),
            @"StaticHint": @(e->static_hint),
        }];
    }

    NSDictionary *root = @{
        @"Version": @2,
        @"UpdatedAt": @((long long)time(NULL)),
        @"Apps": apps,
    };
    NSError *err = nil;
    NSData *data = [NSPropertyListSerialization dataWithPropertyList:root
                                                              format:NSPropertyListXMLFormat_v1_0
                                                             options:0
                                                               error:&err];
    if (!data) {
        return false;
    }
    return [data writeToFile:path options:NSDataWritingAtomic error:&err] ? true : false;
}

static size_t sr_seed_mru_from_byhost_tal(SrMruList *mru, const SrConfigLists *lists, SrLogger *lg) {
    NSString *byHostDir = [NSHomeDirectory() stringByAppendingPathComponent:@"Library/Preferences/ByHost"];
    NSFileManager *fm = [NSFileManager defaultManager];
    NSArray<NSString *> *files = [fm contentsOfDirectoryAtPath:byHostDir error:nil];
    if (!files) {
        return 0;
    }

    NSString *newestPath = nil;
    NSDate *newestDate = nil;
    for (NSString *name in files) {
        if (![name hasPrefix:@"com.apple.loginwindow."] || ![name hasSuffix:@".plist"]) {
            continue;
        }
        NSString *full = [byHostDir stringByAppendingPathComponent:name];
        NSDictionary *attrs = [fm attributesOfItemAtPath:full error:nil];
        NSDate *mtime = attrs[NSFileModificationDate];
        if (!newestPath || (mtime && (!newestDate || [mtime compare:newestDate] == NSOrderedDescending))) {
            newestPath = full;
            newestDate = mtime;
        }
    }
    if (!newestPath) {
        return 0;
    }

    NSDictionary *plist = [NSDictionary dictionaryWithContentsOfFile:newestPath];
    NSArray *talApps = [plist isKindOfClass:[NSDictionary class]] ? plist[@"TALAppsToRelaunchAtLogin"] : nil;
    if (![talApps isKindOfClass:[NSArray class]]) {
        return 0;
    }

    size_t added = 0;
    int64_t nowEpoch = (int64_t)time(NULL);
    const char *blPtrs[kMaxBlacklistEntries];
    size_t blCount = sr_bundle_list_ptrs(lists ? &lists->blacklist : NULL, blPtrs);
    for (id item in talApps) {
        if (![item isKindOfClass:[NSDictionary class]]) {
            continue;
        }
        NSDictionary *td = (NSDictionary *)item;
        NSString *bid = [td[@"BundleID"] isKindOfClass:[NSString class]] ? td[@"BundleID"] : nil;
        NSString *ap = [td[@"Path"] isKindOfClass:[NSString class]] ? td[@"Path"] : @"";
        if (bid.length == 0) {
            continue;
        }
        const char *cbid = [bid UTF8String];
        if (sr_is_excluded_bundle(cbid, blPtrs, blCount)) {
            continue;
        }
        const char *cap = [ap UTF8String];
        size_t before = mru->count;
        sr_mru_append_if_missing(mru, cbid, cap, nowEpoch);
        if (mru->count > before) {
            sr_mru_update_telemetry(mru, cbid, 0u, 0u, 0u, sr_detect_bundle_static_hint(cbid, cap));
            added++;
        }
    }
    if (lg && added > 0) {
        sr_logf(lg, "SEED_BYHOST source=%s imported=%zu",
                [[newestPath lastPathComponent] UTF8String], added);
    }
    return added;
}

static NSDictionary *sr_load_state(NSString *path) {
    if (!path || ![[NSFileManager defaultManager] fileExistsAtPath:path]) {
        return @{};
    }
    NSDictionary *dict = [NSDictionary dictionaryWithContentsOfFile:path];
    return [dict isKindOfClass:[NSDictionary class]] ? dict : @{};
}

static bool sr_update_state_file(NSString *path, NSDictionary *updates) {
    if (!path || !updates) {
        return false;
    }
    sr_ensure_parent_dir(path);
    NSMutableDictionary *merged = [sr_load_state(path) mutableCopy];
    if (!merged) {
        merged = [NSMutableDictionary dictionary];
    }
    [merged addEntriesFromDictionary:updates];
    NSData *data = [NSPropertyListSerialization dataWithPropertyList:merged
                                                              format:NSPropertyListXMLFormat_v1_0
                                                             options:0
                                                               error:nil];
    if (!data) {
        return false;
    }
    return [data writeToFile:path options:NSDataWritingAtomic error:nil] ? true : false;
}

static bool sr_save_state(NSString *path,
                          NSString *bootUUID,
                          NSString *sessionKey,
                          NSString *summary,
                          bool managedTalBlock) {
    NSDictionary *updates = @{
        @"LastRestoredBootSessionUUID": bootUUID ?: @"",
        @"LastRestoredSessionKey": sessionKey ?: @"",
        @"LastRunEpoch": @((long long)time(NULL)),
        @"LastRunSummary": summary ?: @"",
        @"ManagedTALBlock": @(managedTalBlock),
    };
    return sr_update_state_file(path, updates);
}

static bool sr_sync_user_tal_handoff(bool wantEnabled,
                                     NSDictionary *priorState,
                                     bool *outManagedFlag,
                                     SrLogger *lg) {
    bool wasManaged = [priorState[@"ManagedTALBlock"] isKindOfClass:[NSNumber class]]
                          ? [priorState[@"ManagedTALBlock"] boolValue]
                          : false;
    CFStringRef domain = CFSTR("com.apple.loginwindow");
    CFStringRef key = CFSTR("TALBlockSavingAndLaunch");

    if (wantEnabled) {
        CFPropertyListRef cur = CFPreferencesCopyValue(key, domain, kCFPreferencesCurrentUser, kCFPreferencesAnyHost);
        bool alreadyTrue = (cur != NULL && CFGetTypeID(cur) == CFBooleanGetTypeID() &&
                            CFBooleanGetValue((CFBooleanRef)cur));
        if (cur) {
            CFRelease(cur);
        }
        if (!alreadyTrue) {
            CFPreferencesSetValue(key, kCFBooleanTrue, domain, kCFPreferencesCurrentUser, kCFPreferencesAnyHost);
            CFPreferencesSynchronize(domain, kCFPreferencesCurrentUser, kCFPreferencesAnyHost);
            sr_logf(lg, "TAL_HANDOFF enabled=1 domain=user:com.apple.loginwindow");
            wasManaged = true;
        }
        if (outManagedFlag) {
            *outManagedFlag = wasManaged;
        }
        return true;
    }

    if (wasManaged) {
        CFPreferencesSetValue(key, NULL, domain, kCFPreferencesCurrentUser, kCFPreferencesAnyHost);
        CFPreferencesSynchronize(domain, kCFPreferencesCurrentUser, kCFPreferencesAnyHost);
        sr_logf(lg, "TAL_HANDOFF restored_stock_tal=1 domain=user:com.apple.loginwindow");
        wasManaged = false;
    }
    if (outManagedFlag) {
        *outManagedFlag = wasManaged;
    }
    return true;
}

static int sr_acquire_instance_lock(NSString *statePath, SrLogger *lg) {
    NSString *dir = [statePath stringByDeletingLastPathComponent];
    if (dir.length == 0) {
        return -1;
    }
    sr_ensure_parent_dir(statePath);
    NSString *lockPath = [dir stringByAppendingPathComponent:@"session-restorer.lock"];
    int fd = open([lockPath UTF8String], O_CREAT | O_RDWR | O_CLOEXEC, 0600);
    if (fd < 0) {
        sr_logf(lg, "LOCK_OPEN_WARN path=%s errno=%d", [lockPath UTF8String], errno);
        return -1;
    }
    if (flock(fd, LOCK_EX | LOCK_NB) != 0) {
        int saved = errno;
        close(fd);
        if (saved == EWOULDBLOCK) {
            sr_logf(lg, "ALREADY_RUNNING reason=flock_held path=%s", [lockPath UTF8String]);
            return -2;
        }
        sr_logf(lg, "LOCK_WARN path=%s errno=%d", [lockPath UTF8String], saved);
        return -1;
    }
    (void)ftruncate(fd, 0);
    char pidBuf[32];
    int n = snprintf(pidBuf, sizeof(pidBuf), "%d\n", (int)getpid());
    if (n > 0) {
        (void)write(fd, pidBuf, (size_t)n);
    }
    return fd;
}

/* ---- Trackpad 3F/4F Horizontal Swipe Gesture Fault-Tolerance & Auto-Reset ---- */

typedef struct SrTrackpadProbeSnapshot {
    SrTrackpadGesturePrefs prefs;
    pid_t dock_pid;
    int64_t dock_start_sec;
    int64_t byhost_mtime_sec;
    int64_t mt_mtime_sec;
    int64_t bt_mtime_sec;
    char last_reset_session_key[256];
    int32_t last_reset_dock_pid;
    int64_t last_reset_epoch;
    char last_reset_summary[256];
} SrTrackpadProbeSnapshot;

typedef struct SrTrackpadHealOutcome {
    SrTrackpadGesturePlan plan;
    pid_t old_dock_pid;
    pid_t new_dock_pid;
    bool dock_signaled;
    bool failed;
} SrTrackpadHealOutcome;

static SrPrefInt sr_read_pref_int(CFStringRef key, CFStringRef domain, CFStringRef host) {
    SrPrefInt out = {false, 0};
    CFPropertyListRef val = CFPreferencesCopyValue(key, domain, kCFPreferencesCurrentUser, host);
    if (!val) {
        return out;
    }
    out.is_set = true;
    if (CFGetTypeID(val) == CFNumberGetTypeID()) {
        int32_t n = 0;
        if (CFNumberGetValue((CFNumberRef)val, kCFNumberSInt32Type, &n)) {
            out.value = n;
        }
    } else if (CFGetTypeID(val) == CFBooleanGetTypeID()) {
        out.value = CFBooleanGetValue((CFBooleanRef)val) ? 1 : 0;
    } else if (CFGetTypeID(val) == CFStringGetTypeID()) {
        NSString *s = (__bridge NSString *)val;
        out.value = (int32_t)[s intValue];
    }
    CFRelease(val);
    return out;
}

static bool sr_seed_pref_int_if_unset(CFStringRef key,
                                      CFStringRef domain,
                                      CFStringRef host,
                                      int32_t value) {
    /* Re-verify right before writing so an explicit user preference is never overwritten. */
    CFPropertyListRef cur = CFPreferencesCopyValue(key, domain, kCFPreferencesCurrentUser, host);
    if (cur != NULL) {
        CFRelease(cur);
        return false;
    }
    CFNumberRef num = CFNumberCreate(kCFAllocatorDefault, kCFNumberSInt32Type, &value);
    if (!num) {
        return false;
    }
    CFPreferencesSetValue(key, num, domain, kCFPreferencesCurrentUser, host);
    CFRelease(num);
    return true;
}

static SrTrackpadGesturePrefs sr_probe_trackpad_gesture_prefs(void) {
    SrTrackpadGesturePrefs p;
    memset(&p, 0, sizeof(p));

    CFStringRef mtDomain = CFSTR("com.apple.AppleMultitouchTrackpad");
    CFStringRef btDomain = CFSTR("com.apple.driver.AppleBluetoothMultitouch.trackpad");

    p.byhost_3f = sr_read_pref_int(CFSTR("com.apple.trackpad.threeFingerHorizSwipeGesture"),
                                   kCFPreferencesAnyApplication,
                                   kCFPreferencesCurrentHost);
    p.byhost_4f = sr_read_pref_int(CFSTR("com.apple.trackpad.fourFingerHorizSwipeGesture"),
                                   kCFPreferencesAnyApplication,
                                   kCFPreferencesCurrentHost);
    p.mt_3f = sr_read_pref_int(CFSTR("TrackpadThreeFingerHorizSwipeGesture"),
                               mtDomain,
                               kCFPreferencesAnyHost);
    p.mt_4f = sr_read_pref_int(CFSTR("TrackpadFourFingerHorizSwipeGesture"),
                               mtDomain,
                               kCFPreferencesAnyHost);
    p.bt_3f = sr_read_pref_int(CFSTR("TrackpadThreeFingerHorizSwipeGesture"),
                               btDomain,
                               kCFPreferencesAnyHost);
    p.bt_4f = sr_read_pref_int(CFSTR("TrackpadFourFingerHorizSwipeGesture"),
                               btDomain,
                               kCFPreferencesAnyHost);
    return p;
}

static int64_t sr_stat_mtime_sec(NSString *path) {
    if (path.length == 0) {
        return 0;
    }
    struct stat st;
    if (stat([path UTF8String], &st) != 0) {
        return 0;
    }
    return (int64_t)st.st_mtimespec.tv_sec;
}

static NSString *sr_find_byhost_global_prefs_path(void) {
    NSString *byHostDir =
        [NSHomeDirectory() stringByAppendingPathComponent:@"Library/Preferences/ByHost"];
    uuid_t hostUuid;
    struct timespec waitTs = {1, 0};
    if (gethostuuid(hostUuid, &waitTs) == 0 && !uuid_is_null(hostUuid)) {
        char uuidStr[40];
        memset(uuidStr, 0, sizeof(uuidStr));
        uuid_unparse_upper(hostUuid, uuidStr);
        NSString *name = [NSString stringWithFormat:@".GlobalPreferences.%s.plist", uuidStr];
        return [byHostDir stringByAppendingPathComponent:name];
    }

    NSFileManager *fm = [NSFileManager defaultManager];
    NSArray<NSString *> *files = [fm contentsOfDirectoryAtPath:byHostDir error:nil];
    NSString *newestPath = nil;
    int64_t newestMtime = 0;
    for (NSString *name in files) {
        if (![name hasPrefix:@".GlobalPreferences."] || ![name hasSuffix:@".plist"]) {
            continue;
        }
        NSString *full = [byHostDir stringByAppendingPathComponent:name];
        int64_t mt = sr_stat_mtime_sec(full);
        if (!newestPath || mt > newestMtime) {
            newestPath = full;
            newestMtime = mt;
        }
    }
    return newestPath;
}

static bool sr_probe_dock_process(pid_t *out_pid, int64_t *out_start_sec) {
    if (out_pid) {
        *out_pid = 0;
    }
    if (out_start_sec) {
        *out_start_sec = 0;
    }
    NSArray<NSRunningApplication *> *docks =
        [NSRunningApplication runningApplicationsWithBundleIdentifier:@"com.apple.dock"];
    for (NSRunningApplication *app in docks) {
        if (!app.isTerminated && app.processIdentifier > 0) {
            pid_t pid = app.processIdentifier;
            int64_t startSec = 0;
            struct proc_bsdinfo bi;
            memset(&bi, 0, sizeof(bi));
            if (proc_pidinfo(pid, PROC_PIDTBSDINFO, 0, &bi, (int)sizeof(bi)) == (int)sizeof(bi)) {
                startSec = (int64_t)bi.pbi_start_tvsec;
            }
            if (out_pid) {
                *out_pid = pid;
            }
            if (out_start_sec) {
                *out_start_sec = startSec;
            }
            return true;
        }
    }
    return false;
}

static bool sr_verify_pid_is_dock(pid_t pid) {
    if (pid <= 0) {
        return false;
    }
    char pathBuf[PROC_PIDPATHINFO_MAXSIZE];
    memset(pathBuf, 0, sizeof(pathBuf));
    if (proc_pidpath(pid, pathBuf, sizeof(pathBuf)) <= 0) {
        return false;
    }
    return strstr(pathBuf, "/Dock.app/") != NULL;
}

static void sr_post_trackpad_swipe_notifications(bool post3f, bool post4f) {
    CFNotificationCenterRef dist = CFNotificationCenterGetDistributedCenter();
    if (!dist) {
        return;
    }
    if (post3f) {
        CFNotificationCenterPostNotification(dist,
                                             CFSTR("3FHorizSwipeDidChangeNotification"),
                                             NULL,
                                             NULL,
                                             true);
    }
    if (post4f) {
        CFNotificationCenterPostNotification(dist,
                                             CFSTR("4FHorizSwipeDidChangeNotification"),
                                             NULL,
                                             NULL,
                                             true);
    }
}

static const char *sr_fmt_pref_int(SrPrefInt p, char *buf, size_t cap) {
    if (!p.is_set) {
        snprintf(buf, cap, "unset");
    } else {
        snprintf(buf, cap, "%d", (int)p.value);
    }
    return buf;
}

static void sr_probe_trackpad_snapshot(NSString *statePath, SrTrackpadProbeSnapshot *out) {
    if (!out) {
        return;
    }
    memset(out, 0, sizeof(*out));
    out->prefs = sr_probe_trackpad_gesture_prefs();
    (void)sr_probe_dock_process(&out->dock_pid, &out->dock_start_sec);

    NSString *prefsDir = [NSHomeDirectory() stringByAppendingPathComponent:@"Library/Preferences"];
    NSString *byHostPath = sr_find_byhost_global_prefs_path();
    NSString *mtPath = [prefsDir stringByAppendingPathComponent:@"com.apple.AppleMultitouchTrackpad.plist"];
    NSString *btPath = [prefsDir stringByAppendingPathComponent:@"com.apple.driver.AppleBluetoothMultitouch.trackpad.plist"];
    out->byhost_mtime_sec = sr_stat_mtime_sec(byHostPath);
    out->mt_mtime_sec = sr_stat_mtime_sec(mtPath);
    out->bt_mtime_sec = sr_stat_mtime_sec(btPath);

    NSDictionary *state = sr_load_state(statePath);
    NSString *lastSess = [state[@"LastTrackpadDockResetSessionKey"] isKindOfClass:[NSString class]]
                             ? state[@"LastTrackpadDockResetSessionKey"]
                             : @"";
    if (lastSess.length > 0) {
        sr_copy_str(out->last_reset_session_key, sizeof(out->last_reset_session_key), [lastSess UTF8String]);
    }
    id rawPid = state[@"LastTrackpadDockResetDockPid"];
    if ([rawPid isKindOfClass:[NSNumber class]]) {
        long long n = [(NSNumber *)rawPid longLongValue];
        if (n > 0 && n <= INT32_MAX) {
            out->last_reset_dock_pid = (int32_t)n;
        }
    }
    id rawEpoch = state[@"LastTrackpadDockResetEpoch"];
    if ([rawEpoch isKindOfClass:[NSNumber class]]) {
        out->last_reset_epoch = [(NSNumber *)rawEpoch longLongValue];
    }
    NSString *lastSum = [state[@"LastTrackpadGestureSummary"] isKindOfClass:[NSString class]]
                            ? state[@"LastTrackpadGestureSummary"]
                            : @"";
    if (lastSum.length > 0) {
        sr_copy_str(out->last_reset_summary, sizeof(out->last_reset_summary), [lastSum UTF8String]);
    }
}

static SrTrackpadGestureInput sr_make_trackpad_input(const SrTrackpadProbeSnapshot *snap,
                                                     const char *sessionKeyC,
                                                     const SrConfig *cfg,
                                                     SrTrackpadTrigger trigger) {
    SrTrackpadGestureInput in;
    memset(&in, 0, sizeof(in));
    if (snap) {
        in.prefs = snap->prefs;
        in.dock_pid = (int32_t)snap->dock_pid;
        in.dock_start_sec = snap->dock_start_sec;
        in.byhost_plist_mtime_sec = snap->byhost_mtime_sec;
        in.mt_plist_mtime_sec = snap->mt_mtime_sec;
        in.last_reset_session_key = snap->last_reset_session_key;
        in.last_reset_dock_pid = snap->last_reset_dock_pid;
    }
    in.trigger = trigger;
    in.self_heal_enabled = cfg ? cfg->trackpad_gesture_self_heal : true;
    in.current_session_key = sessionKeyC ? sessionKeyC : "";
    return in;
}

static pid_t sr_wait_for_dock_respawn(pid_t oldDockPid,
                                      uint32_t maxWaitMs,
                                      volatile sig_atomic_t *stop_flag) {
    uint64_t startMs = sr_monotonic_ms();
    for (;;) {
        if (stop_flag && *stop_flag) {
            return 0;
        }
        @autoreleasepool {
            NSArray<NSRunningApplication *> *docks =
                [NSRunningApplication runningApplicationsWithBundleIdentifier:@"com.apple.dock"];
            for (NSRunningApplication *app in docks) {
                if (!app.isTerminated && app.processIdentifier > 0 &&
                    app.processIdentifier != oldDockPid && app.isFinishedLaunching) {
                    return app.processIdentifier;
                }
            }
        }
        if ((sr_monotonic_ms() - startMs) >= (uint64_t)maxWaitMs) {
            return 0;
        }
        usleep(100000); /* 100 ms bounded respawn wait */
    }
}

static SrTrackpadHealOutcome sr_run_trackpad_gesture_heal(NSString *statePath,
                                                          NSString *sessionKey,
                                                          const SrConfig *cfg,
                                                          SrTrackpadTrigger trigger,
                                                          bool dry_run,
                                                          SrLogger *lg,
                                                          volatile sig_atomic_t *stop_flag) {
    SrTrackpadHealOutcome out;
    memset(&out, 0, sizeof(out));

    SrTrackpadProbeSnapshot snap;
    sr_probe_trackpad_snapshot(statePath, &snap);
    char b3[16], b4[16], m3[16], m4[16], t3[16], t4[16];
    NSString *prefSig = [NSString stringWithFormat:@"%s,%s,%s,%s,%s,%s",
                         sr_fmt_pref_int(snap.prefs.byhost_3f, b3, sizeof(b3)),
                         sr_fmt_pref_int(snap.prefs.byhost_4f, b4, sizeof(b4)),
                         sr_fmt_pref_int(snap.prefs.mt_3f, m3, sizeof(m3)),
                         sr_fmt_pref_int(snap.prefs.mt_4f, m4, sizeof(m4)),
                         sr_fmt_pref_int(snap.prefs.bt_3f, t3, sizeof(t3)),
                         sr_fmt_pref_int(snap.prefs.bt_4f, t4, sizeof(t4))];
    NSDictionary *priorState = sr_load_state(statePath);
    id rawSig = priorState[@"LastTrackpadGestureSnapshot"];
    bool snapshotUnchanged = [rawSig isKindOfClass:[NSString class]] &&
                             [(NSString *)rawSig isEqualToString:prefSig];
    const char *sessC = (sessionKey.length > 0) ? [sessionKey UTF8String] : "";
    SrTrackpadGestureInput in = sr_make_trackpad_input(&snap, sessC, cfg, trigger);
    /* Avoid spurious Dock restarts on unrelated ByHost/.GlobalPreferences writes (e.g. volume/dark mode). */
    if (trigger == SR_TG_TRIGGER_POST_GATE0 && snapshotUnchanged) {
        in.byhost_plist_mtime_sec = 0;
        in.mt_plist_mtime_sec = 0;
    }
    SrTrackpadGesturePlan plan = sr_trackpad_gesture_plan(&in);
    out.plan = plan;
    out.old_dock_pid = snap.dock_pid;

    sr_logf(lg,
            "TRACKPAD_GESTURE_PLAN trigger=%s dry_run=%d prefs=[bh3=%s bh4=%s mt3=%s mt4=%s bt3=%s bt4=%s] "
            "eff=[3f=%d 4f=%d spaces=%d] dock_pid=%d dock_start=%lld bh_mtime=%lld mt_mtime=%lld newer=%d "
            "seed=%d notify=[3f=%d 4f=%d] reset_dock=%d reason=%s",
            sr_trackpad_trigger_name(trigger),
            dry_run ? 1 : 0,
            sr_fmt_pref_int(snap.prefs.byhost_3f, b3, sizeof(b3)),
            sr_fmt_pref_int(snap.prefs.byhost_4f, b4, sizeof(b4)),
            sr_fmt_pref_int(snap.prefs.mt_3f, m3, sizeof(m3)),
            sr_fmt_pref_int(snap.prefs.mt_4f, m4, sizeof(m4)),
            sr_fmt_pref_int(snap.prefs.bt_3f, t3, sizeof(t3)),
            sr_fmt_pref_int(snap.prefs.bt_4f, t4, sizeof(t4)),
            (int)plan.effective_3f,
            (int)plan.effective_4f,
            plan.spaces_swipe_enabled ? 1 : 0,
            (int)snap.dock_pid,
            (long long)snap.dock_start_sec,
            (long long)snap.byhost_mtime_sec,
            (long long)snap.mt_mtime_sec,
            plan.prefs_newer_than_dock ? 1 : 0,
            plan.seed_any ? 1 : 0,
            plan.post_3f_notification ? 1 : 0,
            plan.post_4f_notification ? 1 : 0,
            plan.reset_dock ? 1 : 0,
            sr_trackpad_reset_reason_name(plan.reason));

    if (dry_run) {
        return out;
    }

    if (plan.seed_any) {
        CFStringRef mtDomain = CFSTR("com.apple.AppleMultitouchTrackpad");
        CFStringRef btDomain = CFSTR("com.apple.driver.AppleBluetoothMultitouch.trackpad");
        bool w_bh3 = false, w_bh4 = false, w_mt3 = false, w_mt4 = false, w_bt3 = false, w_bt4 = false;
        bool s_bh = true, s_mt = true, s_bt = true;

        if (plan.seed_byhost_3f) {
            w_bh3 = sr_seed_pref_int_if_unset(CFSTR("com.apple.trackpad.threeFingerHorizSwipeGesture"),
                                              kCFPreferencesAnyApplication,
                                              kCFPreferencesCurrentHost,
                                              SR_TRACKPAD_SWIPE_SPACES);
        }
        if (plan.seed_byhost_4f) {
            w_bh4 = sr_seed_pref_int_if_unset(CFSTR("com.apple.trackpad.fourFingerHorizSwipeGesture"),
                                              kCFPreferencesAnyApplication,
                                              kCFPreferencesCurrentHost,
                                              SR_TRACKPAD_SWIPE_SPACES);
        }
        if (plan.sync_byhost) {
            s_bh = CFPreferencesSynchronize(kCFPreferencesAnyApplication,
                                            kCFPreferencesCurrentUser,
                                            kCFPreferencesCurrentHost) ? true : false;
        }

        if (plan.seed_mt_3f) {
            w_mt3 = sr_seed_pref_int_if_unset(CFSTR("TrackpadThreeFingerHorizSwipeGesture"),
                                              mtDomain,
                                              kCFPreferencesAnyHost,
                                              SR_TRACKPAD_SWIPE_SPACES);
        }
        if (plan.seed_mt_4f) {
            w_mt4 = sr_seed_pref_int_if_unset(CFSTR("TrackpadFourFingerHorizSwipeGesture"),
                                              mtDomain,
                                              kCFPreferencesAnyHost,
                                              SR_TRACKPAD_SWIPE_SPACES);
        }
        if (plan.sync_mt) {
            s_mt = CFPreferencesSynchronize(mtDomain, kCFPreferencesCurrentUser, kCFPreferencesAnyHost)
                       ? true : false;
        }

        if (plan.seed_bt_3f) {
            w_bt3 = sr_seed_pref_int_if_unset(CFSTR("TrackpadThreeFingerHorizSwipeGesture"),
                                              btDomain,
                                              kCFPreferencesAnyHost,
                                              SR_TRACKPAD_SWIPE_SPACES);
        }
        if (plan.seed_bt_4f) {
            w_bt4 = sr_seed_pref_int_if_unset(CFSTR("TrackpadFourFingerHorizSwipeGesture"),
                                              btDomain,
                                              kCFPreferencesAnyHost,
                                              SR_TRACKPAD_SWIPE_SPACES);
        }
        if (plan.sync_bt) {
            s_bt = CFPreferencesSynchronize(btDomain, kCFPreferencesCurrentUser, kCFPreferencesAnyHost)
                       ? true : false;
        }

        sr_logf(lg,
                "TRACKPAD_GESTURE_SEEDED bh3=%d bh4=%d mt3=%d mt4=%d bt3=%d bt4=%d sync=[bh=%d mt=%d bt=%d]",
                w_bh3 ? 1 : 0, w_bh4 ? 1 : 0, w_mt3 ? 1 : 0, w_mt4 ? 1 : 0, w_bt3 ? 1 : 0, w_bt4 ? 1 : 0,
                s_bh ? 1 : 0, s_mt ? 1 : 0, s_bt ? 1 : 0);
    }

    if (plan.reset_dock) {
        /* Persist the anti-loop guard BEFORE posting notifications or signaling Dock. */
        NSString *summary = [NSString stringWithFormat:@"trigger=%s reason=%s old_dock_pid=%d seeded=%d",
                                                       sr_trackpad_trigger_name(trigger),
                                                       sr_trackpad_reset_reason_name(plan.reason),
                                                       (int)snap.dock_pid,
                                                       plan.seed_any ? 1 : 0];
        if (!sr_update_state_file(statePath, @{
            @"LastTrackpadDockResetSessionKey": sessionKey ?: @"",
            @"LastTrackpadDockResetDockPid": @((int32_t)snap.dock_pid),
            @"LastTrackpadDockResetEpoch": @((long long)time(NULL)),
            @"LastTrackpadGestureSnapshot": prefSig,
            @"LastTrackpadGestureSummary": summary,
        })) {
            out.failed = true;
            sr_logf(lg, "TRACKPAD_GESTURE_DOCK_RESET_SKIP pid=%d reason=state_write_failed",
                    (int)snap.dock_pid);
            return out;
        }
    } else if (!snapshotUnchanged) {
        (void)sr_update_state_file(statePath, @{
            @"LastTrackpadGestureSnapshot": prefSig,
        });
    }

    if (plan.post_3f_notification || plan.post_4f_notification) {
        sr_post_trackpad_swipe_notifications(plan.post_3f_notification, plan.post_4f_notification);
        sr_logf(lg, "TRACKPAD_GESTURE_NOTIFIED 3f=%d 4f=%d",
                plan.post_3f_notification ? 1 : 0, plan.post_4f_notification ? 1 : 0);
    }

    if (plan.reset_dock) {
        if (!sr_verify_pid_is_dock(snap.dock_pid)) {
            sr_logf(lg, "TRACKPAD_GESTURE_DOCK_RESET_SKIP pid=%d reason=pid_not_dock", (int)snap.dock_pid);
            return out;
        }
        int rc = kill(snap.dock_pid, SIGTERM);
        int savedErrno = (rc == 0) ? 0 : errno;
        if (rc == 0) {
            out.dock_signaled = true;
            sr_logf(lg, "TRACKPAD_GESTURE_DOCK_RESET old_pid=%d reason=%s status=signaled",
                    (int)snap.dock_pid, sr_trackpad_reset_reason_name(plan.reason));
            if (trigger == SR_TG_TRIGGER_POST_GATE0 || trigger == SR_TG_TRIGGER_MANUAL_REPAIR) {
                uint32_t waitMs = (trigger == SR_TG_TRIGGER_MANUAL_REPAIR) ? 3000u : 2000u;
                out.new_dock_pid = sr_wait_for_dock_respawn(snap.dock_pid, waitMs, stop_flag);
                sr_logf(lg, "TRACKPAD_GESTURE_DOCK_RESPAWN old_pid=%d new_pid=%d",
                        (int)snap.dock_pid, (int)out.new_dock_pid);
            }
        } else if (savedErrno == ESRCH) {
            sr_logf(lg, "TRACKPAD_GESTURE_DOCK_RESET old_pid=%d reason=%s status=already_exited",
                    (int)snap.dock_pid, sr_trackpad_reset_reason_name(plan.reason));
        } else {
            out.failed = true;
            sr_logf(lg, "TRACKPAD_GESTURE_DOCK_RESET_ERR old_pid=%d reason=%s errno=%d",
                    (int)snap.dock_pid, sr_trackpad_reset_reason_name(plan.reason), savedErrno);
        }
    }

    return out;
}

/* ---- Gate 0 & WindowServer Probes (No Screen Recording TCC Needed) ---- */

static bool sr_bundle_is_finished_launching(NSString *bundleID) {
    NSArray<NSRunningApplication *> *apps =
        [NSRunningApplication runningApplicationsWithBundleIdentifier:bundleID];
    for (NSRunningApplication *app in apps) {
        if (!app.isTerminated && app.isFinishedLaunching) {
            return true;
        }
    }
    return false;
}

static SrGate0Sample sr_probe_gate0(const SrConfig *cfg, char *wall_owner_out, size_t wall_owner_cap) {
    SrGate0Sample s;
    memset(&s, 0, sizeof(s));
    if (wall_owner_out && wall_owner_cap > 0) {
        wall_owner_out[0] = '\0';
    }

    s.dock_ready = sr_bundle_is_finished_launching(@"com.apple.dock");
    s.finder_ready = sr_bundle_is_finished_launching(@"com.apple.finder");

    int32_t desktopLayer = CGWindowLevelForKey(kCGDesktopWindowLevelKey);
    CGRect screenBounds = CGDisplayBounds(CGMainDisplayID());
    double screenW = screenBounds.size.width > 0 ? screenBounds.size.width : 1920.0;
    double screenH = screenBounds.size.height > 0 ? screenBounds.size.height : 1080.0;

    CFArrayRef rawList = CGWindowListCopyWindowInfo(kCGWindowListOptionOnScreenOnly, kCGNullWindowID);
    if (!rawList) {
        return s;
    }
    NSArray<NSDictionary *> *windows = CFBridgingRelease(rawList);
    for (NSDictionary *info in windows) {
        NSString *owner = [info[(id)kCGWindowOwnerName] isKindOfClass:[NSString class]]
                              ? info[(id)kCGWindowOwnerName]
                              : nil;
        NSNumber *pidNum = [info[(id)kCGWindowOwnerPID] isKindOfClass:[NSNumber class]]
                               ? info[(id)kCGWindowOwnerPID]
                               : nil;
        NSNumber *layerNum = [info[(id)kCGWindowLayer] isKindOfClass:[NSNumber class]]
                                 ? info[(id)kCGWindowLayer]
                                 : nil;
        NSDictionary *boundsDict = [info[(id)kCGWindowBounds] isKindOfClass:[NSDictionary class]]
                                       ? info[(id)kCGWindowBounds]
                                       : nil;
        if (!layerNum || !boundsDict) {
            continue;
        }
        CGRect bounds = CGRectZero;
        if (!CGRectMakeWithDictionaryRepresentation((__bridge CFDictionaryRef)boundsDict, &bounds)) {
            continue;
        }
        const char *cowner = owner ? [owner UTF8String] : "";
        int32_t layer = [layerNum intValue];
        pid_t ownerPid = pidNum ? (pid_t)[pidNum intValue] : 0;
        char pathBuf[PROC_PIDPATHINFO_MAXSIZE];
        pathBuf[0] = '\0';
        if (ownerPid > 0 && (layer <= desktopLayer + 10 || layer > 0)) {
            if (proc_pidpath(ownerPid, pathBuf, sizeof(pathBuf)) <= 0) {
                pathBuf[0] = '\0';
            }
        }

        if (!s.wallpaper_window_onscreen &&
            sr_window_is_wallpaper_candidate(cowner, pathBuf, layer, desktopLayer,
                                             bounds.size.width, bounds.size.height,
                                             cfg->wallpaper_min_px)) {
            s.wallpaper_window_onscreen = true;
            if (wall_owner_out && wall_owner_cap > 0) {
                const char *tag = pathBuf[0] ? strrchr(pathBuf, '/') : NULL;
                const char *label = (tag && tag[1]) ? (tag + 1) : (cowner[0] ? cowner : "unknown");
                snprintf(wall_owner_out, wall_owner_cap, "%s(pid=%d,layer=%d,%.0fx%.0f)",
                         label, ownerPid, layer, bounds.size.width, bounds.size.height);
            }
        }
        if (sr_window_is_login_overlay(cowner, pathBuf, layer, bounds.size.width, bounds.size.height,
                                       screenW, screenH)) {
            s.login_transition_overlay_present = true;
        }
    }
    return s;
}

static void sr_poke_wallpaper_agent_if_needed(SrLogger *lg) {
    NSArray<NSString *> *bundleIDs = @[@"com.apple.wallpaper.agent", @"com.apple.WallpaperAgent"];
    for (NSString *bid in bundleIDs) {
        NSArray<NSRunningApplication *> *existing =
            [NSRunningApplication runningApplicationsWithBundleIdentifier:bid];
        for (NSRunningApplication *a in existing) {
            if (!a.isTerminated) {
                sr_logf(lg, "GATE0_WALLPAPER_AGENT already_running bid=%s pid=%d finished=%d",
                        [bid UTF8String], a.processIdentifier, a.isFinishedLaunching ? 1 : 0);
                return;
            }
        }
    }

    NSURL *url = [[NSWorkspace sharedWorkspace]
        URLForApplicationWithBundleIdentifier:@"com.apple.wallpaper.agent"];
    if (!url) {
        url = [[NSWorkspace sharedWorkspace]
            URLForApplicationWithBundleIdentifier:@"com.apple.WallpaperAgent"];
    }
    if (!url) {
        NSString *fallback = @"/System/Library/CoreServices/WallpaperAgent.app";
        if ([[NSFileManager defaultManager] fileExistsAtPath:fallback]) {
            url = [NSURL fileURLWithPath:fallback];
        }
    }
    if (!url) {
        sr_logf(lg, "GATE0_WALLPAPER_AGENT not_found");
        return;
    }

    NSWorkspaceOpenConfiguration *openCfg = [NSWorkspaceOpenConfiguration configuration];
    openCfg.activates = NO;
    openCfg.addsToRecentItems = NO;
    openCfg.hides = NO;
    sr_logf(lg, "GATE0_WALLPAPER_AGENT waking url=%s", [url.path UTF8String]);
    [[NSWorkspace sharedWorkspace] openApplicationAtURL:url
                                          configuration:openCfg
                                      completionHandler:^(NSRunningApplication *app, NSError *err) {
                                          (void)app;
                                          (void)err;
                                      }];
}

static void sr_dump_windows(void) {
    int32_t desktopLayer = CGWindowLevelForKey(kCGDesktopWindowLevelKey);
    CGRect screenBounds = CGDisplayBounds(CGMainDisplayID());
    printf("desktop_layer=%d screen=%.0fx%.0f\n",
           desktopLayer, screenBounds.size.width, screenBounds.size.height);
    CFArrayRef rawList = CGWindowListCopyWindowInfo(kCGWindowListOptionOnScreenOnly, kCGNullWindowID);
    if (!rawList) {
        printf("CGWindowListCopyWindowInfo returned NULL\n");
        return;
    }
    NSArray<NSDictionary *> *windows = CFBridgingRelease(rawList);
    printf("onscreen_windows=%lu\n", (unsigned long)windows.count);
    for (NSDictionary *info in windows) {
        NSString *owner = [info[(id)kCGWindowOwnerName] isKindOfClass:[NSString class]]
                              ? info[(id)kCGWindowOwnerName]
                              : @"(nil)";
        NSNumber *pidNum = [info[(id)kCGWindowOwnerPID] isKindOfClass:[NSNumber class]]
                               ? info[(id)kCGWindowOwnerPID]
                               : @0;
        NSNumber *layerNum = [info[(id)kCGWindowLayer] isKindOfClass:[NSNumber class]]
                                 ? info[(id)kCGWindowLayer]
                                 : @0;
        NSDictionary *boundsDict = [info[(id)kCGWindowBounds] isKindOfClass:[NSDictionary class]]
                                       ? info[(id)kCGWindowBounds]
                                       : nil;
        CGRect bounds = CGRectZero;
        if (boundsDict) {
            CGRectMakeWithDictionaryRepresentation((__bridge CFDictionaryRef)boundsDict, &bounds);
        }
        pid_t pid = (pid_t)[pidNum intValue];
        char pathBuf[PROC_PIDPATHINFO_MAXSIZE];
        pathBuf[0] = '\0';
        if (pid > 0 && proc_pidpath(pid, pathBuf, sizeof(pathBuf)) <= 0) {
            pathBuf[0] = '\0';
        }
        printf("  pid=%-6d layer=%-11d %.0fx%.0f owner=%s path=%s\n",
               pid, [layerNum intValue], bounds.size.width, bounds.size.height,
               [owner UTF8String], pathBuf[0] ? pathBuf : "(unknown)");
    }
}

/* ---- Process-Tree PID Discovery & Per-PID Delta CPU Tracker ---- */

typedef struct SrPidSet {
    pid_t pids[kMaxTrackedPids];
    size_t count;
} SrPidSet;

static bool sr_pidset_contains(const SrPidSet *set, pid_t pid) {
    for (size_t i = 0; i < set->count; ++i) {
        if (set->pids[i] == pid) {
            return true;
        }
    }
    return false;
}

static void sr_pidset_add(SrPidSet *set, pid_t pid) {
    if (pid <= 0 || set->count >= kMaxTrackedPids || sr_pidset_contains(set, pid)) {
        return;
    }
    set->pids[set->count++] = pid;
}

static void sr_collect_children_recursive(SrPidSet *set, pid_t parent, int depth) {
    if (depth <= 0 || parent <= 0 || set->count >= kMaxTrackedPids) {
        return;
    }
    pid_t children[64];
    int nbytes = proc_listchildpids(parent, children, (int)sizeof(children));
    if (nbytes <= 0) {
        return;
    }
    int n = nbytes / (int)sizeof(pid_t);
    for (int i = 0; i < n && set->count < kMaxTrackedPids; ++i) {
        pid_t child = children[i];
        if (child > 0 && !sr_pidset_contains(set, child)) {
            sr_pidset_add(set, child);
            sr_collect_children_recursive(set, child, depth - 1);
        }
    }
}

static void sr_collect_app_pids(SrPidSet *set,
                                pid_t rootPid,
                                NSString *bundleID,
                                NSString *bundlePath) {
    memset(set, 0, sizeof(*set));
    if (rootPid > 0) {
        sr_pidset_add(set, rootPid);
        sr_collect_children_recursive(set, rootPid, 4);
    }

    NSString *bundlePrefix = nil;
    if (bundlePath.length > 0) {
        bundlePrefix = [bundlePath hasSuffix:@"/"] ? bundlePath : [bundlePath stringByAppendingString:@"/"];
    }

    if (bundleID.length > 0) {
        NSArray<NSRunningApplication *> *sameBundle =
            [NSRunningApplication runningApplicationsWithBundleIdentifier:bundleID];
        for (NSRunningApplication *a in sameBundle) {
            if (!a.isTerminated && a.processIdentifier > 0) {
                sr_pidset_add(set, a.processIdentifier);
                sr_collect_children_recursive(set, a.processIdentifier, 4);
            }
        }
    }

    /* Catch LaunchServices/XPC helper processes inside the same .app bundle (PPID == 1). */
    if (bundlePrefix.length > 0) {
        const char *cprefix = [bundlePrefix UTF8String];
        size_t prefixLen = strlen(cprefix);
        int bufSize = proc_listpids(PROC_ALL_PIDS, 0, NULL, 0);
        if (bufSize > 0) {
            size_t cap = (size_t)bufSize / sizeof(pid_t) + 32u;
            pid_t *allPids = (pid_t *)calloc(cap, sizeof(pid_t));
            if (allPids) {
                int got = proc_listpids(PROC_ALL_PIDS, 0, allPids, (int)(cap * sizeof(pid_t)));
                int n = (got > 0) ? (got / (int)sizeof(pid_t)) : 0;
                char pathBuf[PROC_PIDPATHINFO_MAXSIZE];
                for (int i = 0; i < n && set->count < kMaxTrackedPids; ++i) {
                    pid_t p = allPids[i];
                    if (p <= 0 || sr_pidset_contains(set, p)) {
                        continue;
                    }
                    if (proc_pidpath(p, pathBuf, sizeof(pathBuf)) > 0 &&
                        strncmp(pathBuf, cprefix, prefixLen) == 0) {
                        sr_pidset_add(set, p);
                    }
                }
                free(allPids);
            }
        }
    }
}

typedef struct SrPidCpuEntry {
    pid_t pid;
    uint64_t cpu_ns;
} SrPidCpuEntry;

typedef struct SrCpuTracker {
    mach_timebase_info_data_t tb;
    uint64_t prev_wall_ns;
    SrPidCpuEntry prev[kMaxTrackedPids];
    size_t prev_count;
    bool has_prev;
} SrCpuTracker;

static void sr_cpu_tracker_init(SrCpuTracker *tr) {
    memset(tr, 0, sizeof(*tr));
    mach_timebase_info(&tr->tb);
    if (tr->tb.denom == 0) {
        tr->tb.numer = 1;
        tr->tb.denom = 1;
    }
}

static bool sr_cpu_tracker_find(const SrCpuTracker *tr, pid_t pid, uint64_t *out_ns) {
    for (size_t i = 0; i < tr->prev_count; ++i) {
        if (tr->prev[i].pid == pid) {
            *out_ns = tr->prev[i].cpu_ns;
            return true;
        }
    }
    return false;
}

static bool sr_cpu_tracker_sample(SrCpuTracker *tr, const SrPidSet *pids, uint32_t *out_pct) {
    uint64_t now_wall_ns = clock_gettime_nsec_np(CLOCK_UPTIME_RAW);
    SrPidCpuEntry cur[kMaxTrackedPids];
    size_t cur_count = 0;
    uint64_t delta_cpu_ns = 0;

    for (size_t i = 0; i < pids->count && cur_count < kMaxTrackedPids; ++i) {
        pid_t p = pids->pids[i];
        struct rusage_info_v4 ri;
        memset(&ri, 0, sizeof(ri));
        if (proc_pid_rusage(p, RUSAGE_INFO_V4, (rusage_info_t *)&ri) != 0) {
            continue;
        }
        uint64_t ticks = ri.ri_user_time + ri.ri_system_time;
        uint64_t cpu_ns = (uint64_t)(((__uint128_t)ticks * tr->tb.numer) / tr->tb.denom);
        cur[cur_count].pid = p;
        cur[cur_count].cpu_ns = cpu_ns;
        cur_count++;

        if (tr->has_prev) {
            uint64_t prev_ns = 0;
            if (sr_cpu_tracker_find(tr, p, &prev_ns)) {
                if (cpu_ns >= prev_ns) {
                    delta_cpu_ns += (cpu_ns - prev_ns);
                }
            } else {
                /* Newly spawned helper since previous poll. */
                delta_cpu_ns += cpu_ns;
            }
        }
    }

    bool valid = false;
    uint32_t pct = 0;
    if (tr->has_prev && now_wall_ns > tr->prev_wall_ns) {
        uint64_t wall_delta = now_wall_ns - tr->prev_wall_ns;
        if (wall_delta >= 50000000ULL) { /* >= 50 ms wall delta */
            uint64_t calc = (delta_cpu_ns * 100ULL) / wall_delta;
            if (calc > 1600ULL) {
                calc = 1600ULL;
            }
            pct = (uint32_t)calc;
            valid = true;
        }
    }

    tr->prev_wall_ns = now_wall_ns;
    tr->prev_count = cur_count;
    if (cur_count > 0) {
        memcpy(tr->prev, cur, cur_count * sizeof(SrPidCpuEntry));
    }
    tr->has_prev = true;

    if (out_pct) {
        *out_pct = pct;
    }
    return valid;
}

static bool sr_pids_have_visible_window(const SrPidSet *pids, uint32_t min_px) {
    CFArrayRef rawList = CGWindowListCopyWindowInfo(kCGWindowListOptionOnScreenOnly, kCGNullWindowID);
    if (!rawList) {
        return false;
    }
    NSArray<NSDictionary *> *windows = CFBridgingRelease(rawList);
    for (NSDictionary *info in windows) {
        NSNumber *pidNum = [info[(id)kCGWindowOwnerPID] isKindOfClass:[NSNumber class]]
                               ? info[(id)kCGWindowOwnerPID]
                               : nil;
        if (!pidNum || !sr_pidset_contains(pids, (pid_t)[pidNum intValue])) {
            continue;
        }
        NSNumber *layerNum = [info[(id)kCGWindowLayer] isKindOfClass:[NSNumber class]]
                                 ? info[(id)kCGWindowLayer]
                                 : nil;
        NSDictionary *boundsDict = [info[(id)kCGWindowBounds] isKindOfClass:[NSDictionary class]]
                                       ? info[(id)kCGWindowBounds]
                                       : nil;
        if (!layerNum || !boundsDict) {
            continue;
        }
        CGRect bounds = CGRectZero;
        if (!CGRectMakeWithDictionaryRepresentation((__bridge CFDictionaryRef)boundsDict, &bounds)) {
            continue;
        }
        NSNumber *onscreenNum = [info[(id)kCGWindowIsOnscreen] isKindOfClass:[NSNumber class]]
                                    ? info[(id)kCGWindowIsOnscreen]
                                    : nil;
        bool onscreen = onscreenNum ? ([onscreenNum boolValue] ? true : false) : true;

        if (sr_window_is_app_main_candidate([layerNum intValue],
                                            bounds.size.width,
                                            bounds.size.height,
                                            onscreen,
                                            min_px)) {
            return true;
        }
    }
    return false;
}

static uint32_t sr_measure_pids_rss_mb(const SrPidSet *pids) {
    if (!pids || pids->count == 0) {
        return 0u;
    }
    uint64_t totalBytes = 0;
    for (size_t i = 0; i < pids->count; ++i) {
        struct rusage_info_v4 ri;
        memset(&ri, 0, sizeof(ri));
        if (proc_pid_rusage(pids->pids[i], RUSAGE_INFO_V4, (rusage_info_t *)&ri) == 0) {
            totalBytes += ri.ri_phys_footprint;
        }
    }
    if (totalBytes == 0) {
        return 0u;
    }
    uint64_t mb = (totalBytes + 524288ULL) / 1048576ULL;
    if (mb == 0) {
        mb = 1u;
    }
    return (uint32_t)(mb > UINT32_MAX ? UINT32_MAX : mb);
}

static void sr_sample_live_app_telemetry(NSRunningApplication *app,
                                         uint32_t *out_rss_mb,
                                         uint16_t *out_tree_pids,
                                         uint8_t *out_hint) {
    uint32_t rss = 0u;
    uint16_t npids = 0u;
    uint8_t hint = SR_HINT_NONE;
    if (app && !app.isTerminated && app.processIdentifier > 0) {
        NSString *bid = app.bundleIdentifier ?: @"";
        NSString *path = app.bundleURL.path ?: @"";
        SrPidSet pids;
        sr_collect_app_pids(&pids, app.processIdentifier, bid, path);
        rss = sr_measure_pids_rss_mb(&pids);
        npids = (uint16_t)(pids.count > UINT16_MAX ? UINT16_MAX : pids.count);
        hint = sr_detect_bundle_static_hint([bid UTF8String], [path UTF8String]);
    }
    if (out_rss_mb) {
        *out_rss_mb = rss;
    }
    if (out_tree_pids) {
        *out_tree_pids = npids;
    }
    if (out_hint) {
        *out_hint = hint;
    }
}

/* ---- Snapshot Running Regular Apps ---- */

static void sr_collect_running_regular_bundles(NSMutableArray<NSString *> *outBundles) {
    NSArray<NSRunningApplication *> *running = [[NSWorkspace sharedWorkspace] runningApplications];
    for (NSRunningApplication *app in running) {
        if (app.isTerminated || app.activationPolicy != NSApplicationActivationPolicyRegular) {
            continue;
        }
        if (app.bundleIdentifier.length > 0) {
            [outBundles addObject:app.bundleIdentifier];
        }
    }
}

static size_t sr_capture_running_into_mru(SrMruList *mru, const SrConfigLists *lists) {
    NSArray<NSRunningApplication *> *running = [[NSWorkspace sharedWorkspace] runningApplications];
    int64_t nowEpoch = (int64_t)time(NULL);
    NSRunningApplication *activeApp = nil;

    /* Preserve MRU order and historical avg_settle_ms among still-running apps while refreshing
     * live RSS footprint, process-tree PID count, and static framework hints. */
    SrMruList fresh;
    sr_mru_init(&fresh);

    const char *blPtrs[kMaxBlacklistEntries];
    size_t blCount = sr_bundle_list_ptrs(lists ? &lists->blacklist : NULL, blPtrs);
    NSMutableDictionary<NSString *, NSRunningApplication *> *runningMap = [NSMutableDictionary dictionary];
    for (NSRunningApplication *app in running) {
        if (app.isTerminated || app.activationPolicy != NSApplicationActivationPolicyRegular) {
            continue;
        }
        NSString *bid = app.bundleIdentifier;
        if (bid.length == 0) {
            continue;
        }
        const char *cbid = [bid UTF8String];
        if (sr_is_excluded_bundle(cbid, blPtrs, blCount)) {
            continue;
        }
        runningMap[bid] = app;
        if (app.isActive) {
            activeApp = app;
        }
    }

    /* Keep existing MRU relative ordering and avg_settle_ms for apps that are still running. */
    for (size_t i = 0; i < mru->count && i < SR_MAX_ENTRIES; ++i) {
        NSString *bid = [NSString stringWithUTF8String:mru->items[i].bundle_id];
        NSRunningApplication *liveApp = bid ? runningMap[bid] : nil;
        if (liveApp) {
            NSString *livePath = liveApp.bundleURL.path ?: @"";
            sr_mru_append_if_missing(&fresh,
                                     mru->items[i].bundle_id,
                                     livePath.length > 0 ? [livePath UTF8String] : mru->items[i].app_path,
                                     mru->items[i].last_active_epoch > 0 ? mru->items[i].last_active_epoch : nowEpoch);
            int idx = sr_mru_find(&fresh, mru->items[i].bundle_id);
            if (idx >= 0) {
                fresh.items[idx].avg_settle_ms = mru->items[i].avg_settle_ms;
                uint32_t rss = 0;
                uint16_t npids = 0;
                uint8_t hint = SR_HINT_NONE;
                sr_sample_live_app_telemetry(liveApp, &rss, &npids, &hint);
                sr_mru_update_telemetry(&fresh, mru->items[i].bundle_id, 0u, rss, npids, hint);
            }
        }
    }

    /* Append remaining currently running regular apps not yet in MRU. */
    NSArray<NSString *> *sortedKeys = [[runningMap allKeys] sortedArrayUsingSelector:@selector(compare:)];
    for (NSString *bid in sortedKeys) {
        NSRunningApplication *liveApp = runningMap[bid];
        NSString *path = liveApp.bundleURL.path ?: @"";
        const char *cbid = [bid UTF8String];
        sr_mru_append_if_missing(&fresh, cbid, [path UTF8String], nowEpoch);
        uint32_t rss = 0;
        uint16_t npids = 0;
        uint8_t hint = SR_HINT_NONE;
        sr_sample_live_app_telemetry(liveApp, &rss, &npids, &hint);
        sr_mru_update_telemetry(&fresh, cbid, 0u, rss, npids, hint);
    }

    /* Ensure the currently frontmost active app is #1 (MRU index 0). */
    if (activeApp && activeApp.bundleIdentifier.length > 0) {
        NSString *bid = activeApp.bundleIdentifier;
        sr_mru_touch(&fresh, [bid UTF8String], [activeApp.bundleURL.path UTF8String], nowEpoch);
    }

    *mru = fresh;
    return mru->count;
}

static size_t sr_build_routed_queue_from_live_workspace(const SrMruList *mru,
                                                        const SrConfig *cfg,
                                                        const SrConfigLists *lists,
                                                        SrRoutedItem *outItems,
                                                        size_t outCap) {
    NSMutableArray<NSString *> *running = [NSMutableArray array];
    sr_collect_running_regular_bundles(running);

    size_t rcount = running.count;
    const char **rBuf = rcount > 0 ? (const char **)calloc(rcount, sizeof(const char *)) : NULL;
    for (size_t i = 0; i < rcount; ++i) {
        rBuf[i] = [running[i] UTF8String];
    }

    const char *blPtrs[kMaxBlacklistEntries];
    size_t blCount = sr_bundle_list_ptrs(lists ? &lists->blacklist : NULL, blPtrs);
    const char *pinPtrs[kMaxBlacklistEntries];
    const char *lightPtrs[kMaxBlacklistEntries];
    const char *heavyPtrs[kMaxBlacklistEntries];
    SrRoutingPolicy policy = sr_make_routing_policy(lists, pinPtrs, lightPtrs, heavyPtrs);

    size_t qn = sr_build_routed_queue(mru,
                                      rBuf,
                                      rcount,
                                      blPtrs,
                                      blCount,
                                      cfg,
                                      &policy,
                                      outItems,
                                      outCap);
    free(rBuf);
    return qn;
}

static NSURL *sr_resolve_app_url(const SrAppEntry *entry) {
    if (entry->app_path[0] != '\0') {
        NSString *p = [NSString stringWithUTF8String:entry->app_path];
        if (p.length > 0 && [[NSFileManager defaultManager] fileExistsAtPath:p]) {
            return [NSURL fileURLWithPath:p];
        }
    }
    NSString *bid = [NSString stringWithUTF8String:entry->bundle_id];
    if (bid.length > 0) {
        return [[NSWorkspace sharedWorkspace] URLForApplicationWithBundleIdentifier:bid];
    }
    return nil;
}

/* ---- Gate 0 & Serial Restore Execution ---- */

static SrGate0Result sr_run_gate0(const SrConfig *cfg, SrLogger *lg, bool poke_wallpaper) {
    if (poke_wallpaper) {
        sr_poke_wallpaper_agent_if_needed(lg);
    }

    SrGate0State st;
    sr_gate0_init(&st);
    uint64_t startMs = sr_monotonic_ms();
    char wallDesc[128] = {0};

    for (;;) {
        @autoreleasepool {
            uint64_t nowMs = sr_monotonic_ms();
            SrGate0Sample sample = sr_probe_gate0(cfg, wallDesc, sizeof(wallDesc));
            SrGate0Result res = sr_gate0_step(&st, nowMs, &sample, cfg);
            if (res != SR_GATE0_WAIT) {
                sr_logf(lg,
                        "GATE0_%s elapsed_ms=%llu wallpaper=%d(%s) dock=%d finder=%d login_overlay=%d",
                        sr_gate0_result_name(res),
                        (unsigned long long)(nowMs - startMs),
                        sample.wallpaper_window_onscreen ? 1 : 0,
                        wallDesc[0] ? wallDesc : "none",
                        sample.dock_ready ? 1 : 0,
                        sample.finder_ready ? 1 : 0,
                        sample.login_transition_overlay_present ? 1 : 0);
                return res;
            }
        }
        usleep(100000); /* 100 ms */
    }
}

static NSRunningApplication *sr_launch_app_sync(NSURL *appURL,
                                                bool activate,
                                                volatile sig_atomic_t *stop_flag,
                                                NSError **outError) {
    __block NSRunningApplication *launched = nil;
    __block NSError *launchErr = nil;
    dispatch_semaphore_t sem = dispatch_semaphore_create(0);

    dispatch_block_t launchBlock = ^{
        NSWorkspaceOpenConfiguration *openCfg = [NSWorkspaceOpenConfiguration configuration];
        openCfg.activates = activate ? YES : NO;
        openCfg.hides = NO;
        openCfg.createsNewApplicationInstance = NO;
        [[NSWorkspace sharedWorkspace] openApplicationAtURL:appURL
                                              configuration:openCfg
                                          completionHandler:^(NSRunningApplication *app, NSError *err) {
                                              launched = app;
                                              launchErr = err;
                                              dispatch_semaphore_signal(sem);
                                          }];
    };

    if ([NSThread isMainThread]) {
        launchBlock();
        NSDate *deadline = [NSDate dateWithTimeIntervalSinceNow:10.0];
        while (dispatch_semaphore_wait(sem, DISPATCH_TIME_NOW) != 0) {
            if ((stop_flag && *stop_flag) || [deadline timeIntervalSinceNow] <= 0) {
                break;
            }
            [[NSRunLoop currentRunLoop] runMode:NSDefaultRunLoopMode
                                     beforeDate:[NSDate dateWithTimeIntervalSinceNow:0.05]];
        }
    } else {
        dispatch_async(dispatch_get_main_queue(), launchBlock);
        uint64_t waitStart = sr_monotonic_ms();
        while (dispatch_semaphore_wait(sem, dispatch_time(DISPATCH_TIME_NOW, 100LL * NSEC_PER_MSEC)) != 0) {
            if ((stop_flag && *stop_flag) || (sr_monotonic_ms() - waitStart) >= 10000ULL) {
                break;
            }
        }
    }

    if (outError) {
        *outError = launchErr;
    }
    return launched;
}

static NSString *sr_run_serial_restore(SrMruList *mru,
                                       const SrConfig *cfg,
                                       const SrConfigLists *lists,
                                       NSString *mruPath,
                                       NSString *statePath,
                                       NSString *sessionKey,
                                       SrLogger *lg,
                                       bool dry_run,
                                       volatile sig_atomic_t *stop_flag) {
    SrGate0Result g0 = sr_run_gate0(cfg, lg, !dry_run);

    SrTrackpadHealOutcome tgOutcome;
    memset(&tgOutcome, 0, sizeof(tgOutcome));
    if (!(stop_flag && *stop_flag)) {
        tgOutcome = sr_run_trackpad_gesture_heal(statePath,
                                                 sessionKey,
                                                 cfg,
                                                 SR_TG_TRIGGER_POST_GATE0,
                                                 dry_run,
                                                 lg,
                                                 stop_flag);
    }

    SrRoutedItem queue[SR_MAX_ENTRIES];
    size_t qn = sr_build_routed_queue_from_live_workspace(mru, cfg, lists, queue, SR_MAX_ENTRIES);

    int rawMem = 1;
    SrMemPressure mem = sr_read_mem_pressure(&rawMem);
    sr_logf(lg, "QUEUE_BUILT count=%zu mode=%s max_apps=%u activate_each=%d mem=%s(raw=%d) dry_run=%d",
            qn, sr_routing_mode_name(cfg->routing_mode), cfg->max_apps,
            cfg->activate_each ? 1 : 0, sr_mem_pressure_name(mem), rawMem, dry_run ? 1 : 0);

    if (qn == 0) {
        return [NSString stringWithFormat:@"gate0=%s mode=%s restored=0 reason=empty_queue tg=%s",
                                          sr_gate0_result_name(g0),
                                          sr_routing_mode_name(cfg->routing_mode),
                                          sr_trackpad_reset_reason_name(tgOutcome.plan.reason)];
    }

    size_t restored = 0;
    size_t skipped = 0;
    size_t timedOut = 0;
    bool stoppedMem = false;

    for (size_t i = 0; i < qn; ++i) {
        if (stop_flag && *stop_flag) {
            sr_logf(lg, "RESTORE_ABORTED reason=signal completed=%zu/%zu", i, qn);
            break;
        }

        const SrRoutedItem *ritem = &queue[i];
        const SrAppEntry *entry = &ritem->entry;
        NSString *bid = [NSString stringWithUTF8String:entry->bundle_id];
        NSURL *appURL = sr_resolve_app_url(entry);

        int rawLevel = 1;
        SrMemPressure curMem = sr_read_mem_pressure(&rawLevel);
        if (sr_should_stop_for_memory(curMem, cfg)) {
            stoppedMem = true;
            sr_logf(lg, "RESTORE_STOP_MEM idx=%zu/%zu bundle=%s tier=%s mem=%s(raw=%d)",
                    i + 1u, qn, entry->bundle_id, sr_app_tier_name(ritem->tier),
                    sr_mem_pressure_name(curMem), rawLevel);
            break;
        }

        if (dry_run) {
            sr_logf(lg,
                    "DRY_RUN_STEP idx=%zu/%zu bundle=%s tier=%s mru=#%zu avg=%ums rss=%uMB pids=%u url=%s activate=%d",
                    i + 1u, qn, entry->bundle_id, sr_app_tier_name(ritem->tier),
                    ritem->mru_rank + 1u, entry->avg_settle_ms, entry->last_rss_mb,
                    (unsigned)entry->last_tree_pids,
                    appURL ? [appURL.path UTF8String] : "(NOT_FOUND)",
                    cfg->activate_each ? 1 : 0);
            continue;
        }

        /* Re-check if the user opened this app manually while earlier apps were launching. */
        NSArray<NSRunningApplication *> *already =
            [NSRunningApplication runningApplicationsWithBundleIdentifier:bid];
        bool alreadyRunning = false;
        for (NSRunningApplication *a in already) {
            if (!a.isTerminated) {
                alreadyRunning = true;
                break;
            }
        }
        if (alreadyRunning) {
            skipped++;
            sr_logf(lg, "APP_SKIP idx=%zu/%zu bundle=%s tier=%s reason=already_running",
                    i + 1u, qn, entry->bundle_id, sr_app_tier_name(ritem->tier));
            continue;
        }

        if (!appURL) {
            skipped++;
            sr_logf(lg, "APP_SKIP idx=%zu/%zu bundle=%s tier=%s reason=not_found",
                    i + 1u, qn, entry->bundle_id, sr_app_tier_name(ritem->tier));
            continue;
        }

        uint64_t appStartMs = sr_monotonic_ms();
        sr_logf(lg,
                "APP_LAUNCH idx=%zu/%zu bundle=%s tier=%s mru=#%zu avg=%ums rss=%uMB url=%s activate=%d mem=%s(raw=%d)",
                i + 1u, qn, entry->bundle_id, sr_app_tier_name(ritem->tier),
                ritem->mru_rank + 1u, entry->avg_settle_ms, entry->last_rss_mb,
                [appURL.path UTF8String],
                cfg->activate_each ? 1 : 0, sr_mem_pressure_name(curMem), rawLevel);

        NSError *launchErr = nil;
        NSRunningApplication *app = sr_launch_app_sync(appURL, cfg->activate_each, stop_flag, &launchErr);
        if (!app) {
            skipped++;
            sr_logf(lg, "APP_LAUNCH_FAIL idx=%zu/%zu bundle=%s err=%s",
                    i + 1u, qn, entry->bundle_id,
                    launchErr ? [[launchErr localizedDescription] UTF8String] : "timeout_or_nil");
            continue;
        }

        SrAppState appState;
        sr_app_state_init(&appState);
        SrCpuTracker cpuTracker;
        sr_cpu_tracker_init(&cpuTracker);

        bool loggedWindow = false;
        uint32_t lastCpuPct = 0;
        uint32_t finalRssMb = 0;
        uint16_t finalPids = 0;
        uint64_t finalTotalMs = 0;
        SrAppResult finalRes = SR_APP_DONE_EXITED;
        NSString *bundlePath = app.bundleURL.path ?: appURL.path;

        for (;;) {
            if (stop_flag && *stop_flag) {
                finalRes = SR_APP_DONE_EXITED;
                break;
            }

            @autoreleasepool {
                uint64_t nowMs = sr_monotonic_ms();

                /* Handle launcher stubs that hand off to another PID of the same bundle. */
                if (app.isTerminated) {
                    NSArray<NSRunningApplication *> *others =
                        [NSRunningApplication runningApplicationsWithBundleIdentifier:bid];
                    for (NSRunningApplication *cand in others) {
                        if (!cand.isTerminated) {
                            app = cand;
                            if (app.bundleURL.path.length > 0) {
                                bundlePath = app.bundleURL.path;
                            }
                            break;
                        }
                    }
                }

                pid_t pid = app.processIdentifier;
                bool alive = !app.isTerminated && pid > 0 && (kill(pid, 0) == 0 || errno == EPERM);

                SrPidSet pids;
                sr_collect_app_pids(&pids, alive ? pid : 0, bid, bundlePath);

                uint32_t cpuPct = 0;
                bool cpuValid = alive ? sr_cpu_tracker_sample(&cpuTracker, &pids, &cpuPct) : false;
                if (cpuValid) {
                    lastCpuPct = cpuPct;
                }

                bool hasWin = alive ? sr_pids_have_visible_window(&pids, cfg->min_window_px) : false;

                SrAppSample sample;
                sample.process_alive = alive;
                sample.finished_launching = app.isFinishedLaunching ? true : false;
                sample.has_visible_window = hasWin;
                sample.cpu_sample_valid = cpuValid;
                sample.tree_cpu_pct = cpuPct;

                SrAppResult res = sr_app_step(&appState, nowMs, &sample, cfg);
                if (appState.window_seen && !loggedWindow) {
                    loggedWindow = true;
                    sr_logf(lg, "APP_WINDOW_SEEN idx=%zu/%zu bundle=%s pid=%d tree_pids=%zu ms=%llu",
                            i + 1u, qn, entry->bundle_id, pid, pids.count,
                            (unsigned long long)(nowMs - appStartMs));
                    if (cfg->activate_each && !app.isActive) {
                        dispatch_async(dispatch_get_main_queue(), ^{
                            [app activateWithOptions:0];
                        });
                    }
                }

                if (sr_app_result_is_done(res)) {
                    finalRes = res;
                    finalTotalMs = nowMs - appStartMs;
                    finalRssMb = alive ? sr_measure_pids_rss_mb(&pids) : 0u;
                    finalPids = (uint16_t)(pids.count > UINT16_MAX ? UINT16_MAX : pids.count);
                    sr_logf(lg,
                            "APP_DONE idx=%zu/%zu bundle=%s tier=%s result=%s total_ms=%llu window_ms=%llu last_cpu=%u%% rss=%uMB tree_pids=%zu",
                            i + 1u, qn, entry->bundle_id, sr_app_tier_name(ritem->tier),
                            sr_app_result_name(res),
                            (unsigned long long)finalTotalMs,
                            appState.window_seen ? (unsigned long long)(appState.window_seen_ms - appStartMs) : 0ULL,
                            lastCpuPct,
                            finalRssMb,
                            pids.count);
                    break;
                }
            }
            usleep(250000); /* 250 ms poll while restoring this single app */
        }

        if (finalRes == SR_APP_DONE_READY ||
            finalRes == SR_APP_DONE_WINDOW_TIMEOUT ||
            finalRes == SR_APP_DONE_SETTLE_CAP) {
            uint8_t hint = sr_detect_bundle_static_hint(entry->bundle_id, [bundlePath UTF8String]);
            uint32_t settleSample = (uint32_t)(finalTotalMs > UINT32_MAX ? UINT32_MAX : finalTotalMs);
            sr_mru_update_telemetry(mru, entry->bundle_id, settleSample, finalRssMb, finalPids, hint);
            if (mruPath) {
                sr_save_mru_file(mruPath, mru);
            }
        }

        if (finalRes == SR_APP_DONE_READY) {
            restored++;
        } else if (finalRes == SR_APP_DONE_WINDOW_TIMEOUT || finalRes == SR_APP_DONE_SETTLE_CAP) {
            restored++;
            timedOut++;
        } else {
            skipped++;
        }

        if (i + 1u < qn && cfg->inter_app_cooldown_ms > 0 && !(stop_flag && *stop_flag)) {
            usleep((useconds_t)cfg->inter_app_cooldown_ms * 1000u);
        }
    }

    return [NSString stringWithFormat:@"gate0=%s mode=%s queued=%zu restored=%zu timed_out=%zu skipped=%zu mem_stop=%d tg=%s",
                                      sr_gate0_result_name(g0),
                                      sr_routing_mode_name(cfg->routing_mode),
                                      qn, restored, timedOut, skipped, stoppedMem ? 1 : 0,
                                      sr_trackpad_reset_reason_name(tgOutcome.plan.reason)];
}

/* ---- Zero-Polling Steady-State MRU Observer ---- */

@interface SrWorkspaceObserver : NSObject {
    SrMruList _mru;
    SrPendingRemovals _pending;
    SrConfig _cfg;
    SrConfigLists _lists;
    SrPaths _paths;
    SrLogger *_lg;
    dispatch_queue_t _stateQueue;
    dispatch_source_t _saveTimer;
    dispatch_source_t _termTimer;
    BOOL _shuttingDown;
}
- (instancetype)initWithMru:(const SrMruList *)mru
                     config:(const SrConfig *)cfg
                      lists:(const SrConfigLists *)lists
                      paths:(SrPaths)paths
                     logger:(SrLogger *)lg;
- (void)mergeTelemetryFromMru:(const SrMruList *)updated;
- (void)startObserving;
- (void)handleShutdownSignal:(const char *)reason;
@end

@implementation SrWorkspaceObserver

- (instancetype)initWithMru:(const SrMruList *)mru
                     config:(const SrConfig *)cfg
                      lists:(const SrConfigLists *)lists
                      paths:(SrPaths)paths
                     logger:(SrLogger *)lg {
    self = [super init];
    if (self) {
        _mru = *mru;
        sr_pending_init(&_pending);
        _cfg = *cfg;
        _lists = *lists;
        _paths = paths;
        _lg = lg;
        _stateQueue = dispatch_queue_create("org.unixnu.session-restore.state", DISPATCH_QUEUE_SERIAL);
        _shuttingDown = NO;
    }
    return self;
}

- (void)mergeTelemetryFromMru:(const SrMruList *)updated {
    if (!updated) {
        return;
    }
    SrMruList copy = *updated;
    dispatch_sync(_stateQueue, ^{
        for (size_t i = 0; i < copy.count && i < SR_MAX_ENTRIES; ++i) {
            const SrAppEntry *src = &copy.items[i];
            int idx = sr_mru_find(&self->_mru, src->bundle_id);
            if (idx >= 0) {
                self->_mru.items[idx].avg_settle_ms = src->avg_settle_ms;
                if (src->last_rss_mb > 0u) {
                    self->_mru.items[idx].last_rss_mb = src->last_rss_mb;
                }
                if (src->last_tree_pids > 0u) {
                    self->_mru.items[idx].last_tree_pids = src->last_tree_pids;
                }
                if (src->static_hint != SR_HINT_NONE) {
                    self->_mru.items[idx].static_hint = src->static_hint;
                }
            }
        }
    });
}

- (void)scheduleDebouncedSaveOnStateQueue {
    if (_shuttingDown) {
        return;
    }
    if (!_saveTimer) {
        _saveTimer = dispatch_source_create(DISPATCH_SOURCE_TYPE_TIMER, 0, 0, _stateQueue);
        __weak typeof(self) weakSelf = self;
        dispatch_source_set_event_handler(_saveTimer, ^{
            SrWorkspaceObserver *strongSelf = weakSelf;
            if (!strongSelf || strongSelf->_shuttingDown) {
                return;
            }
            sr_save_mru_file(strongSelf->_paths.mruPath, &strongSelf->_mru);
        });
        dispatch_resume(_saveTimer);
    }
    dispatch_source_set_timer(_saveTimer,
                              dispatch_time(DISPATCH_TIME_NOW, 2LL * NSEC_PER_SEC),
                              DISPATCH_TIME_FOREVER,
                              250ULL * NSEC_PER_MSEC);
}

- (void)scheduleTerminateFlushOnStateQueue {
    if (_shuttingDown || _pending.count == 0) {
        return;
    }
    uint64_t graceMs = (_pending.burst_count >= 2u)
                           ? _cfg.terminate_burst_grace_ms
                           : _cfg.terminate_grace_ms;
    uint64_t nowMs = sr_monotonic_ms();
    uint64_t earliestDueMs = UINT64_MAX;
    for (size_t i = 0; i < _pending.count; ++i) {
        uint64_t due = _pending.items[i].terminated_ms + graceMs;
        if (due < earliestDueMs) {
            earliestDueMs = due;
        }
    }
    uint64_t delayMs = (earliestDueMs > nowMs) ? (earliestDueMs - nowMs + 50ULL) : 50ULL;

    if (!_termTimer) {
        _termTimer = dispatch_source_create(DISPATCH_SOURCE_TYPE_TIMER, 0, 0, _stateQueue);
        __weak typeof(self) weakSelf = self;
        dispatch_source_set_event_handler(_termTimer, ^{
            SrWorkspaceObserver *strongSelf = weakSelf;
            if (!strongSelf) {
                return;
            }
            uint64_t tNow = sr_monotonic_ms();
            bool changed = sr_pending_flush_due(&strongSelf->_pending,
                                                &strongSelf->_mru,
                                                tNow,
                                                &strongSelf->_cfg,
                                                strongSelf->_shuttingDown ? true : false);
            if (changed && !strongSelf->_shuttingDown) {
                sr_save_mru_file(strongSelf->_paths.mruPath, &strongSelf->_mru);
                sr_logf(strongSelf->_lg, "MRU_PRUNED remaining=%zu", strongSelf->_mru.count);
            }
            if (strongSelf->_pending.count > 0 && !strongSelf->_shuttingDown) {
                [strongSelf scheduleTerminateFlushOnStateQueue];
            }
        });
        dispatch_resume(_termTimer);
    }
    dispatch_source_set_timer(_termTimer,
                              dispatch_time(DISPATCH_TIME_NOW, (int64_t)(delayMs * NSEC_PER_MSEC)),
                              DISPATCH_TIME_FOREVER,
                              250ULL * NSEC_PER_MSEC);
}

- (void)startObserving {
    /* Merge any currently running regular apps (e.g. opened manually during restore) without
     * rotating the last restored app to MRU #1 or dropping saved MRU entries. */
    NSArray<NSRunningApplication *> *running = [[NSWorkspace sharedWorkspace] runningApplications];
    for (NSRunningApplication *app in running) {
        if (!app.isTerminated && app.activationPolicy == NSApplicationActivationPolicyRegular) {
            [self recordApp:app touchFront:NO];
        }
    }

    NSNotificationCenter *nc = [[NSWorkspace sharedWorkspace] notificationCenter];
    [nc addObserver:self
           selector:@selector(onAppActivated:)
               name:NSWorkspaceDidActivateApplicationNotification
             object:nil];
    [nc addObserver:self
           selector:@selector(onAppLaunched:)
               name:NSWorkspaceDidLaunchApplicationNotification
             object:nil];
    [nc addObserver:self
           selector:@selector(onAppTerminated:)
               name:NSWorkspaceDidTerminateApplicationNotification
             object:nil];
    [nc addObserver:self
           selector:@selector(onWillPowerOff:)
               name:NSWorkspaceWillPowerOffNotification
             object:nil];

    NSDistributedNotificationCenter *dnc = [NSDistributedNotificationCenter defaultCenter];
    [dnc addObserver:self
            selector:@selector(onTrackpadHorizSwipeDidChange:)
                name:@"3FHorizSwipeDidChangeNotification"
              object:nil
  suspensionBehavior:NSNotificationSuspensionBehaviorDeliverImmediately];
    [dnc addObserver:self
            selector:@selector(onTrackpadHorizSwipeDidChange:)
                name:@"4FHorizSwipeDidChangeNotification"
              object:nil
  suspensionBehavior:NSNotificationSuspensionBehaviorDeliverImmediately];
}

- (void)recordApp:(NSRunningApplication *)app touchFront:(BOOL)touchFront {
    if (!app || app.activationPolicy != NSApplicationActivationPolicyRegular) {
        return;
    }
    NSString *bid = app.bundleIdentifier;
    if (bid.length == 0) {
        return;
    }
    NSString *path = app.bundleURL.path ?: @"";
    int64_t nowEpoch = (int64_t)time(NULL);

    dispatch_async(_stateQueue, ^{
        if (self->_shuttingDown) {
            return;
        }
        const char *cbid = [bid UTF8String];
        const char *blPtrs[kMaxBlacklistEntries];
        size_t blCount = sr_bundle_list_ptrs(&self->_lists.blacklist, blPtrs);
        if (sr_is_excluded_bundle(cbid, blPtrs, blCount)) {
            return;
        }
        sr_pending_cancel(&self->_pending, cbid);
        if (touchFront) {
            sr_mru_touch(&self->_mru, cbid, [path UTF8String], nowEpoch);
        } else {
            sr_mru_append_if_missing(&self->_mru, cbid, [path UTF8String], nowEpoch);
        }
        uint32_t rss = 0;
        uint16_t npids = 0;
        uint8_t hint = SR_HINT_NONE;
        sr_sample_live_app_telemetry(app, &rss, &npids, &hint);
        sr_mru_update_telemetry(&self->_mru, cbid, 0u, rss, npids, hint);
        [self scheduleDebouncedSaveOnStateQueue];
    });
}

- (void)onAppActivated:(NSNotification *)note {
    NSRunningApplication *app = note.userInfo[NSWorkspaceApplicationKey];
    [self recordApp:app touchFront:YES];
}

- (void)onAppLaunched:(NSNotification *)note {
    NSRunningApplication *app = note.userInfo[NSWorkspaceApplicationKey];
    [self recordApp:app touchFront:app.isActive];
}

- (void)onAppTerminated:(NSNotification *)note {
    NSRunningApplication *app = note.userInfo[NSWorkspaceApplicationKey];
    if (!app || app.activationPolicy != NSApplicationActivationPolicyRegular) {
        return;
    }
    NSString *bid = app.bundleIdentifier;
    if (bid.length == 0) {
        return;
    }
    uint64_t nowMs = sr_monotonic_ms();

    dispatch_async(_stateQueue, ^{
        if (self->_shuttingDown) {
            return;
        }
        const char *cbid = [bid UTF8String];
        const char *blPtrs[kMaxBlacklistEntries];
        size_t blCount = sr_bundle_list_ptrs(&self->_lists.blacklist, blPtrs);
        if (sr_is_excluded_bundle(cbid, blPtrs, blCount)) {
            return;
        }
        sr_pending_add(&self->_pending, cbid, nowMs);
        [self scheduleTerminateFlushOnStateQueue];
    });
}

- (void)onWillPowerOff:(NSNotification *)note {
    (void)note;
    [self handleShutdownSignal:"NSWorkspaceWillPowerOff"];
}

- (void)onTrackpadHorizSwipeDidChange:(NSNotification *)note {
    NSString *noteName = [note.name isKindOfClass:[NSString class]] ? note.name : @"unknown";
    dispatch_async(_stateQueue, ^{
        if (self->_shuttingDown) {
            return;
        }
        sr_logf(self->_lg, "TRACKPAD_GESTURE_NOTIFY name=%s", [noteName UTF8String]);
        NSString *sessionKey = sr_read_login_session_key();
        (void)sr_run_trackpad_gesture_heal(self->_paths.statePath,
                                           sessionKey,
                                           &self->_cfg,
                                           SR_TG_TRIGGER_NOTIFICATION,
                                           false,
                                           self->_lg,
                                           NULL);
    });
}

- (void)handleShutdownSignal:(const char *)reason {
    [[[NSWorkspace sharedWorkspace] notificationCenter] removeObserver:self];
    [[NSDistributedNotificationCenter defaultCenter] removeObserver:self];
    dispatch_sync(_stateQueue, ^{
        if (self->_shuttingDown) {
            return;
        }
        self->_shuttingDown = YES;
        size_t discarded = self->_pending.count;
        sr_pending_init(&self->_pending);
        if (self->_saveTimer) {
            dispatch_source_cancel(self->_saveTimer);
            self->_saveTimer = nil;
        }
        if (self->_termTimer) {
            dispatch_source_cancel(self->_termTimer);
            self->_termTimer = nil;
        }
        sr_save_mru_file(self->_paths.mruPath, &self->_mru);
        sr_logf(self->_lg, "SHUTDOWN_FLUSH reason=%s preserved_apps=%zu discarded_pending_removals=%zu",
                reason, self->_mru.count, discarded);
    });
}

@end

/* ---- CLI Status & Main ---- */

static void sr_print_status(const SrPaths *paths,
                            const SrConfig *cfg,
                            const SrConfigLists *lists,
                            const SrMruList *mru) {
    NSString *bootUUID = sr_read_boot_session_uuid();
    NSString *sessionKey = sr_read_login_session_key();
    int rawMem = 1;
    SrMemPressure mem = sr_read_mem_pressure(&rawMem);

    char wallDesc[128] = {0};
    SrGate0Sample g0 = sr_probe_gate0(cfg, wallDesc, sizeof(wallDesc));
    NSDictionary *state = sr_load_state(paths->statePath);
    NSString *lastKey = [state[@"LastRestoredSessionKey"] isKindOfClass:[NSString class]]
                            ? state[@"LastRestoredSessionKey"]
                            : @"";
    NSString *lastSummary = [state[@"LastRunSummary"] isKindOfClass:[NSString class]]
                                ? state[@"LastRunSummary"]
                                : @"";
    bool sameSession = (lastKey.length > 0) && [sessionKey isEqualToString:lastKey];
    (void)bootUUID;

    const char *pinPtrs[kMaxBlacklistEntries];
    const char *lightPtrs[kMaxBlacklistEntries];
    const char *heavyPtrs[kMaxBlacklistEntries];
    SrRoutingPolicy policy = sr_make_routing_policy(lists, pinPtrs, lightPtrs, heavyPtrs);

    SrRoutedItem queue[SR_MAX_ENTRIES];
    size_t qn = sr_build_routed_queue_from_live_workspace(mru, cfg, lists, queue, SR_MAX_ENTRIES);

    /* Also show the projected full next-boot plan (as if all saved MRU apps were closed). */
    const char *blPtrs[kMaxBlacklistEntries];
    size_t blCount = sr_bundle_list_ptrs(lists ? &lists->blacklist : NULL, blPtrs);
    SrRoutedItem projected[SR_MAX_ENTRIES];
    size_t projN = sr_build_routed_queue(mru, NULL, 0, blPtrs, blCount, cfg, &policy, projected, SR_MAX_ENTRIES);

    printf("unixnu-session-restorer status\n");
    printf("  login_session_key : %s\n", [sessionKey UTF8String]);
    printf("  last_restored_key : %s (same_session=%s)\n",
           lastKey.length ? [lastKey UTF8String] : "(none)",
           sameSession ? "yes" : "no");
    printf("  last_run_summary  : %s\n", lastSummary.length ? [lastSummary UTF8String] : "(none)");
    printf("  memory_pressure   : %s (raw_sysctl=%d, stop_on_warn=%d)\n",
           sr_mem_pressure_name(mem), rawMem, cfg->stop_on_mem_warn ? 1 : 0);
    printf("  gate0_live_probe  : wallpaper=%d(%s) dock=%d finder=%d login_overlay=%d\n",
           g0.wallpaper_window_onscreen ? 1 : 0,
           wallDesc[0] ? wallDesc : "none",
           g0.dock_ready ? 1 : 0,
           g0.finder_ready ? 1 : 0,
           g0.login_transition_overlay_present ? 1 : 0);
    printf("  config            : enabled=%d trackpad_heal=%d mode=%s max_apps=%u activate_each=%d wall_cap=%ums win_cap=%ums settle_cap=%ums cpu<=%u%% hold=%ums cooldown=%ums\n",
           cfg->enabled ? 1 : 0,
           cfg->trackpad_gesture_self_heal ? 1 : 0,
           sr_routing_mode_name(cfg->routing_mode),
           cfg->max_apps,
           cfg->activate_each ? 1 : 0,
           cfg->wallpaper_timeout_ms,
           cfg->app_window_timeout_ms,
           cfg->app_settle_timeout_ms,
           cfg->settle_cpu_pct,
           cfg->settle_hold_ms,
           cfg->inter_app_cooldown_ms);

    SrTrackpadProbeSnapshot tgSnap;
    sr_probe_trackpad_snapshot(paths->statePath, &tgSnap);
    SrTrackpadGestureInput tgIn =
        sr_make_trackpad_input(&tgSnap, [sessionKey UTF8String], cfg, SR_TG_TRIGGER_POST_GATE0);
    SrTrackpadGesturePlan tgPlan = sr_trackpad_gesture_plan(&tgIn);
    char b3[16], b4[16], m3[16], m4[16], t3[16], t4[16];
    printf("  trackpad_gestures : bh3=%s bh4=%s mt3=%s mt4=%s bt3=%s bt4=%s eff3=%d eff4=%d spaces=%d\n",
           sr_fmt_pref_int(tgSnap.prefs.byhost_3f, b3, sizeof(b3)),
           sr_fmt_pref_int(tgSnap.prefs.byhost_4f, b4, sizeof(b4)),
           sr_fmt_pref_int(tgSnap.prefs.mt_3f, m3, sizeof(m3)),
           sr_fmt_pref_int(tgSnap.prefs.mt_4f, m4, sizeof(m4)),
           sr_fmt_pref_int(tgSnap.prefs.bt_3f, t3, sizeof(t3)),
           sr_fmt_pref_int(tgSnap.prefs.bt_4f, t4, sizeof(t4)),
           (int)tgPlan.effective_3f,
           (int)tgPlan.effective_4f,
           tgPlan.spaces_swipe_enabled ? 1 : 0);
    printf("  trackpad_dock     : dock_pid=%d dock_start=%lld bh_mtime=%lld mt_mtime=%lld prefs_newer=%d "
           "guard_session=%s guard_dock_pid=%d auto_reset=%d reason=%s\n",
           (int)tgSnap.dock_pid,
           (long long)tgSnap.dock_start_sec,
           (long long)tgSnap.byhost_mtime_sec,
           (long long)tgSnap.mt_mtime_sec,
           tgPlan.prefs_newer_than_dock ? 1 : 0,
           tgSnap.last_reset_session_key[0] ? tgSnap.last_reset_session_key : "(none)",
           (int)tgSnap.last_reset_dock_pid,
           tgPlan.reset_dock ? 1 : 0,
           sr_trackpad_reset_reason_name(tgPlan.reason));
    printf("  paths             : mru=%s state=%s log=%s\n",
           [paths->mruPath UTF8String],
           [paths->statePath UTF8String],
           [paths->logPath UTF8String]);
    printf("  saved_mru (%zu):\n", mru->count);
    for (size_t i = 0; i < mru->count; ++i) {
        const SrAppEntry *e = &mru->items[i];
        SrAppTier tier = sr_classify_app_tier(e, cfg, &policy);
        printf("    %2zu. [%-6s] %s  (avg=%ums rss=%uMB pids=%u hint=%u) [%s]\n",
               i + 1u, sr_app_tier_name(tier), e->bundle_id,
               e->avg_settle_ms, e->last_rss_mb, (unsigned)e->last_tree_pids,
               (unsigned)e->static_hint, e->app_path);
    }
    printf("  projected_next_login_route (%zu, mode=%s, cap=%u):\n",
           projN, sr_routing_mode_name(cfg->routing_mode), cfg->max_apps);
    for (size_t i = 0; i < projN; ++i) {
        const SrRoutedItem *r = &projected[i];
        printf("    %2zu. [%-6s] %s  (mru=#%zu avg=%ums rss=%uMB pids=%u)\n",
               i + 1u, sr_app_tier_name(r->tier), r->entry.bundle_id,
               r->mru_rank + 1u, r->entry.avg_settle_ms, r->entry.last_rss_mb,
               (unsigned)r->entry.last_tree_pids);
    }
    printf("  next_restore_queue (%zu, filtered by running/excluded, cap=%u):\n", qn, cfg->max_apps);
    for (size_t i = 0; i < qn; ++i) {
        const SrRoutedItem *r = &queue[i];
        NSURL *u = sr_resolve_app_url(&r->entry);
        printf("    %2zu. [%-6s] %s (mru=#%zu) -> %s\n",
               i + 1u, sr_app_tier_name(r->tier), r->entry.bundle_id,
               r->mru_rank + 1u, u ? [u.path UTF8String] : "(NOT_FOUND)");
    }
}

static void sr_print_usage(const char *argv0) {
    printf("Usage: %s [options]\n"
           "  --status                   Print live Gate 0, memory pressure, trackpad gesture state, config, and MRU queue\n"
           "  --dry-run                  Run Gate 0 barrier and print serial restore + trackpad plan without side effects\n"
           "  --capture-now              Snapshot currently running regular GUI apps to MRU plist and exit\n"
           "  --dump-windows             Print on-screen CGWindowList owners, layers, bounds, and proc paths\n"
           "  --repair-trackpad-gestures Seed unset 3F/4F swipe defaults (never overwriting explicit prefs), notify, and reset Dock once (combine with --dry-run to preview)\n"
           "  --manage-tal               Automatically manage user com.apple.loginwindow TALBlockSavingAndLaunch\n"
           "  --force-restore            Ignore same-session guard and execute serial restore in daemon mode\n"
           "  --config PATH              Override session-restore-config.plist path\n"
           "  --mru PATH                 Override session-restore.plist path\n"
           "  --state PATH               Override session-restore-state.plist path\n"
           "  --log PATH                 Override timeline log path\n",
           argv0);
}

static volatile sig_atomic_t g_stop_requested = 0;

int main(int argc, const char *argv[]) {
    @autoreleasepool {
        bool modeStatus = false;
        bool modeDryRun = false;
        bool modeCapture = false;
        bool modeDumpWindows = false;
        bool modeRepairTrackpad = false;
        bool manageTal = false;
        bool forceRestore = false;

        SrPaths paths = sr_default_paths();

        for (int i = 1; i < argc; ++i) {
            if (strcmp(argv[i], "--status") == 0) {
                modeStatus = true;
            } else if (strcmp(argv[i], "--dry-run") == 0) {
                modeDryRun = true;
            } else if (strcmp(argv[i], "--capture-now") == 0) {
                modeCapture = true;
            } else if (strcmp(argv[i], "--dump-windows") == 0) {
                modeDumpWindows = true;
            } else if (strcmp(argv[i], "--repair-trackpad-gestures") == 0) {
                modeRepairTrackpad = true;
            } else if (strcmp(argv[i], "--manage-tal") == 0) {
                manageTal = true;
            } else if (strcmp(argv[i], "--force-restore") == 0) {
                forceRestore = true;
            } else if (strcmp(argv[i], "--config") == 0 && i + 1 < argc) {
                paths.configPath = [NSString stringWithUTF8String:argv[++i]];
            } else if (strcmp(argv[i], "--mru") == 0 && i + 1 < argc) {
                paths.mruPath = [NSString stringWithUTF8String:argv[++i]];
            } else if (strcmp(argv[i], "--state") == 0 && i + 1 < argc) {
                paths.statePath = [NSString stringWithUTF8String:argv[++i]];
            } else if (strcmp(argv[i], "--log") == 0 && i + 1 < argc) {
                paths.logPath = [NSString stringWithUTF8String:argv[++i]];
            } else if (strcmp(argv[i], "--help") == 0 || strcmp(argv[i], "-h") == 0) {
                sr_print_usage(argv[0]);
                return 0;
            } else {
                fprintf(stderr, "Unknown option: %s\n", argv[i]);
                sr_print_usage(argv[0]);
                return 2;
            }
        }

        if (modeDumpWindows) {
            sr_dump_windows();
            return 0;
        }

        SrConfig cfg;
        SrConfigLists lists;
        sr_load_config(paths.configPath, &cfg, &lists);

        SrMruList mru;
        bool hadMruFile = sr_load_mru_file(paths.mruPath, &mru, &lists);

        if (modeCapture) {
            size_t captured = sr_capture_running_into_mru(&mru, &lists);
            if (!sr_save_mru_file(paths.mruPath, &mru)) {
                fprintf(stderr, "ERROR: failed to write %s\n", [paths.mruPath UTF8String]);
                return 1;
            }
            const char *pinPtrs[kMaxBlacklistEntries];
            const char *lightPtrs[kMaxBlacklistEntries];
            const char *heavyPtrs[kMaxBlacklistEntries];
            SrRoutingPolicy policy = sr_make_routing_policy(&lists, pinPtrs, lightPtrs, heavyPtrs);
            printf("Captured %zu running GUI app(s) into %s:\n", captured, [paths.mruPath UTF8String]);
            for (size_t i = 0; i < mru.count; ++i) {
                SrAppTier tier = sr_classify_app_tier(&mru.items[i], &cfg, &policy);
                printf("  %2zu. [%-6s] %s (rss=%uMB pids=%u) [%s]\n",
                       i + 1u, sr_app_tier_name(tier), mru.items[i].bundle_id,
                       mru.items[i].last_rss_mb, (unsigned)mru.items[i].last_tree_pids,
                       mru.items[i].app_path);
            }
            return 0;
        }

        if (modeStatus) {
            if (!hadMruFile) {
                sr_seed_mru_from_byhost_tal(&mru, &lists, NULL);
            }
            sr_print_status(&paths, &cfg, &lists, &mru);
            return 0;
        }

        if (modeRepairTrackpad) {
            SrLogger lg;
            sr_log_open(&lg, [paths.logPath UTF8String], true, true);
            NSString *sessionKey = sr_read_login_session_key();
            SrTrackpadHealOutcome outcome = sr_run_trackpad_gesture_heal(
                paths.statePath,
                sessionKey,
                &cfg,
                SR_TG_TRIGGER_MANUAL_REPAIR,
                modeDryRun,
                &lg,
                &g_stop_requested);
            sr_logf(&lg,
                    "TRACKPAD_GESTURE_REPAIR_DONE dry_run=%d seed=%d notify=[3f=%d 4f=%d] "
                    "reset_dock=%d signaled=%d old_pid=%d new_pid=%d reason=%s failed=%d",
                    modeDryRun ? 1 : 0,
                    outcome.plan.seed_any ? 1 : 0,
                    outcome.plan.post_3f_notification ? 1 : 0,
                    outcome.plan.post_4f_notification ? 1 : 0,
                    outcome.plan.reset_dock ? 1 : 0,
                    outcome.dock_signaled ? 1 : 0,
                    (int)outcome.old_dock_pid,
                    (int)outcome.new_dock_pid,
                    sr_trackpad_reset_reason_name(outcome.plan.reason),
                    outcome.failed ? 1 : 0);
            sr_log_close(&lg);
            return outcome.failed ? 1 : 0;
        }

        if (modeDryRun) {
            SrLogger lg;
            sr_log_open(&lg, [paths.logPath UTF8String], true, false);
            if (!hadMruFile) {
                sr_seed_mru_from_byhost_tal(&mru, &lists, &lg);
            }
            NSString *sessionKey = sr_read_login_session_key();
            NSString *summary = sr_run_serial_restore(&mru, &cfg, &lists, nil,
                                                      paths.statePath, sessionKey,
                                                      &lg, true, &g_stop_requested);
            sr_logf(&lg, "DRY_RUN_COMPLETE %s", [summary UTF8String]);
            sr_log_close(&lg);
            return 0;
        }

        /* Daemon mode (Aqua LaunchAgent) */
        SrLogger lg;
        sr_log_open(&lg, [paths.logPath UTF8String], false, true);

        int lockFd = sr_acquire_instance_lock(paths.statePath, &lg);
        if (lockFd == -2) {
            sr_log_close(&lg);
            return 0;
        }

        NSDictionary *state = sr_load_state(paths.statePath);
        bool managedTalFlag = [state[@"ManagedTALBlock"] isKindOfClass:[NSNumber class]]
                                  ? [state[@"ManagedTALBlock"] boolValue]
                                  : false;

        if (!cfg.enabled) {
            if (manageTal) {
                sr_sync_user_tal_handoff(false, state, &managedTalFlag, &lg);
                NSString *prevKey = [state[@"LastRestoredSessionKey"] isKindOfClass:[NSString class]]
                                        ? state[@"LastRestoredSessionKey"]
                                        : @"";
                NSString *prevBoot = [state[@"LastRestoredBootSessionUUID"] isKindOfClass:[NSString class]]
                                         ? state[@"LastRestoredBootSessionUUID"]
                                         : @"";
                sr_save_state(paths.statePath, prevBoot, prevKey, @"disabled", managedTalFlag);
            }
            sr_logf(&lg, "DISABLED via config; exiting cleanly");
            if (lockFd >= 0) {
                close(lockFd);
            }
            sr_log_close(&lg);
            return 0;
        }

        if (manageTal) {
            bool prevManaged = managedTalFlag;
            sr_sync_user_tal_handoff(true, state, &managedTalFlag, &lg);
            if (managedTalFlag != prevManaged) {
                NSString *prevKey = [state[@"LastRestoredSessionKey"] isKindOfClass:[NSString class]]
                                        ? state[@"LastRestoredSessionKey"]
                                        : @"";
                NSString *prevBoot = [state[@"LastRestoredBootSessionUUID"] isKindOfClass:[NSString class]]
                                         ? state[@"LastRestoredBootSessionUUID"]
                                         : @"";
                NSString *prevSum = [state[@"LastRunSummary"] isKindOfClass:[NSString class]]
                                        ? state[@"LastRunSummary"]
                                        : @"";
                sr_save_state(paths.statePath, prevBoot, prevKey, prevSum, managedTalFlag);
            }
        }

        if (!hadMruFile) {
            size_t seeded = sr_seed_mru_from_byhost_tal(&mru, &lists, &lg);
            if (seeded > 0) {
                sr_save_mru_file(paths.mruPath, &mru);
            }
        }

        NSString *bootUUID = sr_read_boot_session_uuid();
        NSString *sessionKey = sr_read_login_session_key();
        NSString *lastKey = [state[@"LastRestoredSessionKey"] isKindOfClass:[NSString class]]
                                ? state[@"LastRestoredSessionKey"]
                                : @"";
        bool sameSession = (lastKey.length > 0) && [sessionKey isEqualToString:lastKey];
        bool shouldRestore = forceRestore || !sameSession;

        sr_logf(&lg, "START pid=%d session=%s mode=%s should_restore=%d force=%d saved_mru=%zu",
                getpid(), [sessionKey UTF8String], sr_routing_mode_name(cfg.routing_mode),
                shouldRestore ? 1 : 0, forceRestore ? 1 : 0, mru.count);

        NSApplication *nsApp = [NSApplication sharedApplication];
        [nsApp setActivationPolicy:NSApplicationActivationPolicyProhibited];

        SrWorkspaceObserver *observer = [[SrWorkspaceObserver alloc] initWithMru:&mru
                                                                          config:&cfg
                                                                           lists:&lists
                                                                           paths:paths
                                                                          logger:&lg];

        /* Handle SIGTERM / SIGINT cleanly via GCD signal sources. */
        signal(SIGTERM, SIG_IGN);
        signal(SIGINT, SIG_IGN);
        dispatch_source_t termSig = dispatch_source_create(DISPATCH_SOURCE_TYPE_SIGNAL,
                                                           SIGTERM, 0, dispatch_get_main_queue());
        dispatch_source_set_event_handler(termSig, ^{
            g_stop_requested = 1;
            [observer handleShutdownSignal:"SIGTERM"];
            [nsApp stop:nil];
            NSEvent *wake = [NSEvent otherEventWithType:NSEventTypeApplicationDefined
                                               location:NSZeroPoint
                                          modifierFlags:0
                                              timestamp:0
                                           windowNumber:0
                                                context:nil
                                                subtype:0
                                                  data1:0
                                                  data2:0];
            [nsApp postEvent:wake atStart:YES];
        });
        dispatch_resume(termSig);

        dispatch_source_t intSig = dispatch_source_create(DISPATCH_SOURCE_TYPE_SIGNAL,
                                                          SIGINT, 0, dispatch_get_main_queue());
        dispatch_source_set_event_handler(intSig, ^{
            g_stop_requested = 1;
            [observer handleShutdownSignal:"SIGINT"];
            [nsApp stop:nil];
            NSEvent *wake = [NSEvent otherEventWithType:NSEventTypeApplicationDefined
                                               location:NSZeroPoint
                                          modifierFlags:0
                                              timestamp:0
                                           windowNumber:0
                                                context:nil
                                                subtype:0
                                                  data1:0
                                                  data2:0];
            [nsApp postEvent:wake atStart:YES];
        });
        dispatch_resume(intSig);

        __block SrMruList workingMru = mru;
        SrLogger *lgPtr = &lg;
        dispatch_queue_t workerQ = dispatch_queue_create("org.unixnu.session-restore.worker",
                                                         DISPATCH_QUEUE_SERIAL);
        dispatch_async(workerQ, ^{
            @autoreleasepool {
                if (shouldRestore) {
                    NSString *summary = sr_run_serial_restore(&workingMru, &cfg, &lists,
                                                              paths.mruPath, paths.statePath, sessionKey,
                                                              lgPtr, false, &g_stop_requested);
                    if (!g_stop_requested) {
                        sr_save_state(paths.statePath, bootUUID, sessionKey, summary, managedTalFlag);
                        sr_logf(lgPtr, "RESTORE_COMPLETE %s", [summary UTF8String]);
                        [observer mergeTelemetryFromMru:&workingMru];
                    }
                } else {
                    sr_logf(lgPtr, "SKIP_RESTORE reason=already_restored_this_session");
                }

                if (!g_stop_requested) {
                    dispatch_async(dispatch_get_main_queue(), ^{
                        [observer startObserving];
                        sr_logf(lgPtr, "OBSERVER_ACTIVE mode=event_driven_zero_poll trackpad_notif=1");
                    });
                }
            }
        });

        [nsApp run];

        dispatch_sync(workerQ, ^{});
        dispatch_source_cancel(termSig);
        dispatch_source_cancel(intSig);
        if (lockFd >= 0) {
            close(lockFd);
        }
        sr_log_close(&lg);
        return 0;
    }
}
