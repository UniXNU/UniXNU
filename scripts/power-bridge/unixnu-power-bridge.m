// SPDX-License-Identifier: BSD-2-Clause-Patent
// Event-driven power mode bridge for macOS 27 on UniXNU boards.
//
// Subscribes to powerd's Low Power Mode and High Power Mode Darwin notifications,
// IOKit power-source transitions, PowerManagement preference updates, and
// PowerUIAgent's Manual Charge Limit plist (zero polling, 0% idle CPU), then
// pushes the resolved power mode (0=auto, 1=low, 2=high) to
// kern.unixnu_power_mode and Manual Charge Limit (0=off, 60..95) to
// kern.unixnu_charge_limit.
//
// If powerd leaves com.apple.system.lowpowermode at 0 (or unavailable) while the
// user's PowerManagement plist explicitly sets LowPowerMode=1 or HighPowerMode=1
// for the active power source ("AC Power" vs "Battery Power"), the plist fallback
// resolves the active mode from the preference file and live ExternalConnected
// power-source state.

#import <CoreFoundation/CoreFoundation.h>
#import <Foundation/Foundation.h>
#import <IOKit/IOKitLib.h>
#import <IOKit/ps/IOPSKeys.h>
#import <IOKit/ps/IOPowerSources.h>
#import <SystemConfiguration/SystemConfiguration.h>

#include <dispatch/dispatch.h>
#include <errno.h>
#include <fcntl.h>
#include <libgen.h>
#include <notify.h>
#include <signal.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/sysctl.h>
#include <unistd.h>

enum {
    UNIXNU_PM_AUTO = 0,
    UNIXNU_PM_LOW_POWER = 1,
    UNIXNU_PM_HIGH_POWER = 2,
};

enum {
    UNIXNU_CHARGE_LIMIT_OFF = 0,
    UNIXNU_CHARGE_LIMIT_MIN = 60,
    UNIXNU_CHARGE_LIMIT_MAX = 95,
    UNIXNU_MCL_STATE_OFF = 0,
    UNIXNU_MCL_STATE_ENABLED = 1,
    UNIXNU_MCL_STATE_TEMP_DISABLED = 2,
};

typedef struct {
    int limit_override;
    int plist_valid;
    int mcl_feature_state;
    int mcl_limit_valid;
    int mcl_limit_value;
} unixnu_charge_limit_inputs_t;

typedef enum {
    UNIXNU_POWER_SOURCE_UNKNOWN = 0,
    UNIXNU_POWER_SOURCE_AC = 1,
    UNIXNU_POWER_SOURCE_BATTERY = 2,
} unixnu_power_source_t;

typedef struct {
    int mode_override;
    int notify_low_valid;
    uint64_t notify_low_state;
    int notify_high_valid;
    uint64_t notify_high_state;
    int plist_low_valid;
    int plist_low_value;
    int plist_high_valid;
    int plist_high_value;
} unixnu_power_inputs_t;

#define MAX_WATCH_PLISTS 3

typedef struct {
    char path[512];
    SCPreferencesRef sc_prefs;
    dispatch_source_t vnode_source;
} plist_watcher_t;

typedef struct {
    const char *low_notify_name;
    const char *high_notify_name;
    const char *sysctl_name;
    const char *custom_plist_path;
    const char *charge_limit_plist_path;
    const char *charge_limit_sysctl_name;
    unixnu_power_source_t power_source_override;
    int mode_override;
    int charge_limit_override;
    bool once;
    bool dry_run;
    bool verbose;
    bool custom_notify_names;
    bool custom_charge_limit;

    int low_token;
    int high_token;
    int pm_mode_token;
    int ps_token;
    int ps_attach_token;
    CFRunLoopSourceRef iops_source;
    dispatch_source_t sigterm_source;
    dispatch_source_t sigint_source;

    size_t watch_count;
    plist_watcher_t watchers[MAX_WATCH_PLISTS];
    plist_watcher_t charge_limit_watcher;
    dispatch_source_t charge_limit_dir_source;

    int32_t last_applied_mode;
    int32_t last_applied_charge_limit;
    bool watchers_started;
    bool has_applied;
    bool has_applied_charge_limit;
    bool enoent_logged;
    bool perm_logged;
    bool charge_limit_enoent_logged;
    bool charge_limit_perm_logged;
} bridge_ctx_t;

static const char kDefaultLowPowerNotify[] = "com.apple.system.lowpowermode";
static const char kDefaultHighPowerNotify[] = "com.apple.system.highpowermode";
static const char kPowerModeNotify[] = "com.apple.system.powermanagement.powermode";
static const char kDefaultSysctlName[] = "kern.unixnu_power_mode";
static const char kDefaultChargeLimitSysctlName[] = "kern.unixnu_charge_limit";
static const char kDefaultChargeLimitPlistPath[] =
    "/var/root/Library/Preferences/com.apple.smartcharging.topoffprotection.plist";
static const char kLegacySCPlistPath[] =
    "/Library/Preferences/SystemConfiguration/com.apple.PowerManagement.plist";
static const char kGlobalPrefsPlistPath[] =
    "/Library/Preferences/com.apple.PowerManagement.plist";

static const char *power_source_name(unixnu_power_source_t source) {
    switch (source) {
        case UNIXNU_POWER_SOURCE_AC:
            return "ac";
        case UNIXNU_POWER_SOURCE_BATTERY:
            return "battery";
        default:
            return "unknown";
    }
}

static int32_t unixnu_resolve_power_mode(const unixnu_power_inputs_t *in, const char **reason_out) {
    const char *reason = "auto";
    int32_t mode = UNIXNU_PM_AUTO;

    if (in->mode_override >= UNIXNU_PM_AUTO && in->mode_override <= UNIXNU_PM_HIGH_POWER) {
        mode = (int32_t)in->mode_override;
        reason = "override";
    } else if (in->notify_low_valid && in->notify_low_state != 0) {
        mode = UNIXNU_PM_LOW_POWER;
        reason = "notify:lowpowermode";
    } else if (in->notify_high_valid && in->notify_high_state != 0) {
        mode = UNIXNU_PM_HIGH_POWER;
        reason = "notify:highpowermode";
    } else if (in->plist_low_valid && in->plist_low_value != 0) {
        mode = UNIXNU_PM_LOW_POWER;
        reason = "plist:LowPowerMode";
    } else if (in->plist_high_valid && in->plist_high_value != 0) {
        mode = UNIXNU_PM_HIGH_POWER;
        reason = "plist:HighPowerMode";
    }

    if (reason_out) {
        *reason_out = reason;
    }
    return mode;
}

static int32_t unixnu_resolve_charge_limit(const unixnu_charge_limit_inputs_t *in,
                                           const char **reason_out) {
    const char *reason = "mcl:off";
    int32_t limit = UNIXNU_CHARGE_LIMIT_OFF;

    if (in->limit_override >= 0) {
        limit = (int32_t)in->limit_override;
        reason = "override";
    } else if (!in->plist_valid) {
        limit = UNIXNU_CHARGE_LIMIT_OFF;
        reason = "absent";
    } else if (in->mcl_feature_state == UNIXNU_MCL_STATE_TEMP_DISABLED) {
        limit = UNIXNU_CHARGE_LIMIT_OFF;
        reason = "mcl:temp-disabled";
    } else if (in->mcl_feature_state == UNIXNU_MCL_STATE_ENABLED) {
        if (in->mcl_limit_valid &&
            in->mcl_limit_value >= UNIXNU_CHARGE_LIMIT_MIN &&
            in->mcl_limit_value <= UNIXNU_CHARGE_LIMIT_MAX) {
            limit = (int32_t)in->mcl_limit_value;
            reason = "mcl:enabled";
        } else {
            limit = UNIXNU_CHARGE_LIMIT_OFF;
            reason = "mcl:unbounded";
        }
    }

    if (reason_out) {
        *reason_out = reason;
    }
    return limit;
}

static unixnu_power_source_t detect_power_source_from_iokit_battery(void) {
    unixnu_power_source_t result = UNIXNU_POWER_SOURCE_UNKNOWN;
    CFMutableDictionaryRef matching = IOServiceMatching("AppleSmartBattery");
    if (!matching) {
        return result;
    }
    io_service_t service = IOServiceGetMatchingService(kIOMainPortDefault, matching);
    if (service == IO_OBJECT_NULL) {
        return result;
    }
    CFTypeRef ext = IORegistryEntryCreateCFProperty(
        service, CFSTR("ExternalConnected"), kCFAllocatorDefault, 0);
    if (ext) {
        if (CFGetTypeID(ext) == CFBooleanGetTypeID()) {
            result = CFBooleanGetValue((CFBooleanRef)ext) ? UNIXNU_POWER_SOURCE_AC
                                                          : UNIXNU_POWER_SOURCE_BATTERY;
        } else if (CFGetTypeID(ext) == CFNumberGetTypeID()) {
            int val = 0;
            if (CFNumberGetValue((CFNumberRef)ext, kCFNumberIntType, &val)) {
                result = val ? UNIXNU_POWER_SOURCE_AC : UNIXNU_POWER_SOURCE_BATTERY;
            }
        }
        CFRelease(ext);
    }
    IOObjectRelease(service);
    return result;
}

static unixnu_power_source_t detect_power_source(const bridge_ctx_t *ctx) {
    if (ctx->power_source_override != UNIXNU_POWER_SOURCE_UNKNOWN) {
        return ctx->power_source_override;
    }
    unixnu_power_source_t result = UNIXNU_POWER_SOURCE_UNKNOWN;
    CFTypeRef blob = IOPSCopyPowerSourcesInfo();
    if (blob) {
        CFStringRef type = IOPSGetProvidingPowerSourceType(blob);
        if (type) {
            if (CFEqual(type, CFSTR(kIOPSACPowerValue))) {
                result = UNIXNU_POWER_SOURCE_AC;
            } else if (CFEqual(type, CFSTR(kIOPSBatteryPowerValue))) {
                result = UNIXNU_POWER_SOURCE_BATTERY;
            }
        }
        CFRelease(blob);
    }
    if (result == UNIXNU_POWER_SOURCE_UNKNOWN) {
        result = detect_power_source_from_iokit_battery();
    }
    return result;
}

static bool copy_platform_uuid(char *out, size_t out_cap) {
    if (!out || out_cap < 2) {
        return false;
    }
    out[0] = '\0';
    CFMutableDictionaryRef matching = IOServiceMatching("IOPlatformExpertDevice");
    if (!matching) {
        return false;
    }
    io_service_t service = IOServiceGetMatchingService(kIOMainPortDefault, matching);
    if (service == IO_OBJECT_NULL) {
        return false;
    }
    bool ok = false;
    CFTypeRef prop = IORegistryEntryCreateCFProperty(
        service, CFSTR("IOPlatformUUID"), kCFAllocatorDefault, 0);
    if (prop && CFGetTypeID(prop) == CFStringGetTypeID()) {
        if (CFStringGetCString((CFStringRef)prop, out, (CFIndex)out_cap, kCFStringEncodingUTF8) &&
            out[0] != '\0' && strchr(out, '/') == NULL && strstr(out, "..") == NULL) {
            ok = true;
        }
    }
    if (prop) {
        CFRelease(prop);
    }
    IOObjectRelease(service);
    return ok;
}

static bool extract_bool_or_int(NSDictionary *dict, NSString *key, int *out_val) {
    id obj = dict[key];
    if ([obj isKindOfClass:[NSNumber class]]) {
        *out_val = ([(NSNumber *)obj integerValue] != 0) ? 1 : 0;
        return true;
    }
    return false;
}

static bool extract_raw_int(NSDictionary *dict, NSString *key, NSInteger *out_val) {
    id obj = dict[key];
    if ([obj isKindOfClass:[NSNumber class]]) {
        *out_val = [(NSNumber *)obj integerValue];
        return true;
    }
    return false;
}

static NSDictionary *find_power_section(NSDictionary *root, NSString *section_key) {
    id direct = root[section_key];
    if ([direct isKindOfClass:[NSDictionary class]]) {
        return (NSDictionary *)direct;
    }
    id custom = root[@"Custom Profile"];
    if ([custom isKindOfClass:[NSDictionary class]]) {
        id nested = ((NSDictionary *)custom)[section_key];
        if ([nested isKindOfClass:[NSDictionary class]]) {
            return (NSDictionary *)nested;
        }
    }
    return nil;
}

static void merge_plist_file(const char *path,
                             unixnu_power_source_t source,
                             unixnu_power_inputs_t *in) {
    if (!path || path[0] == '\0' || source == UNIXNU_POWER_SOURCE_UNKNOWN) {
        return;
    }
    if (in->plist_low_valid && in->plist_high_valid) {
        return;
    }
    @autoreleasepool {
        NSString *ns_path = [NSString stringWithUTF8String:path];
        if (!ns_path) {
            return;
        }
        NSData *data = [NSData dataWithContentsOfFile:ns_path];
        if (!data || data.length == 0) {
            return;
        }
        id plist = [NSPropertyListSerialization propertyListWithData:data
                                                             options:NSPropertyListImmutable
                                                              format:NULL
                                                               error:NULL];
        if (![plist isKindOfClass:[NSDictionary class]]) {
            return;
        }
        NSString *section_key = (source == UNIXNU_POWER_SOURCE_AC) ? @"AC Power" : @"Battery Power";
        NSDictionary *section = find_power_section((NSDictionary *)plist, section_key);
        if (!section) {
            return;
        }
        int val = 0;
        if (!in->plist_low_valid) {
            if (extract_bool_or_int(section, @"LowPowerMode", &val) ||
                extract_bool_or_int(section, @"lowpowermode", &val)) {
                in->plist_low_valid = 1;
                in->plist_low_value = val;
            }
        }
        if (!in->plist_high_valid) {
            if (extract_bool_or_int(section, @"HighPowerMode", &val) ||
                extract_bool_or_int(section, @"highpowermode", &val)) {
                in->plist_high_valid = 1;
                in->plist_high_value = val;
            }
        }
        if (!in->plist_low_valid && !in->plist_high_valid) {
            NSInteger pm = 0;
            if (extract_raw_int(section, @"PowerMode", &pm)) {
                in->plist_low_valid = 1;
                in->plist_low_value = (pm == UNIXNU_PM_LOW_POWER) ? 1 : 0;
                in->plist_high_valid = 1;
                in->plist_high_value = (pm == UNIXNU_PM_HIGH_POWER) ? 1 : 0;
            }
        }
    }
}

static void read_charge_limit_plist(const char *path, unixnu_charge_limit_inputs_t *in) {
    if (!path || path[0] == '\0') {
        return;
    }
    @autoreleasepool {
        NSString *ns_path = [NSString stringWithUTF8String:path];
        if (!ns_path) {
            return;
        }
        NSData *data = [NSData dataWithContentsOfFile:ns_path];
        if (!data || data.length == 0) {
            return;
        }
        id plist = [NSPropertyListSerialization propertyListWithData:data
                                                             options:NSPropertyListImmutable
                                                              format:NULL
                                                               error:NULL];
        if (![plist isKindOfClass:[NSDictionary class]]) {
            return;
        }
        NSDictionary *dict = (NSDictionary *)plist;
        in->plist_valid = 1;
        NSInteger state = 0;
        if (extract_raw_int(dict, @"MCLFeatureState", &state)) {
            in->mcl_feature_state = (int)state;
        }
        NSInteger pct = 0;
        if (extract_raw_int(dict, @"mclLimitValue", &pct)) {
            in->mcl_limit_valid = 1;
            in->mcl_limit_value = (int)pct;
        }
    }
}

static void evaluate_and_apply_charge_limit(bridge_ctx_t *ctx, const char *trigger) {
    @autoreleasepool {
        unixnu_charge_limit_inputs_t inputs;
        memset(&inputs, 0, sizeof(inputs));
        inputs.limit_override = ctx->charge_limit_override;
        if (inputs.limit_override < 0) {
            read_charge_limit_plist(ctx->charge_limit_plist_path, &inputs);
        }

        const char *reason = "mcl:off";
        int32_t limit = unixnu_resolve_charge_limit(&inputs, &reason);

        if (ctx->has_applied_charge_limit && limit == ctx->last_applied_charge_limit) {
            if (ctx->verbose) {
                fprintf(stdout,
                        "unixnu-power-bridge: unchanged charge_limit=%d reason=%s trigger=%s\n",
                        limit, reason, trigger);
            }
            return;
        }

        bool changed = ctx->has_applied_charge_limit && (limit != ctx->last_applied_charge_limit);
        bool should_log = ctx->custom_charge_limit || ctx->verbose || changed ||
                          limit != UNIXNU_CHARGE_LIMIT_OFF;

        if (ctx->dry_run) {
            ctx->last_applied_charge_limit = limit;
            ctx->has_applied_charge_limit = true;
            if (should_log) {
                fprintf(stdout,
                        "unixnu-power-bridge: charge_limit=%d reason=%s trigger=%s sysctl=%s dry_run=1\n",
                        limit, reason, trigger, ctx->charge_limit_sysctl_name);
            }
            return;
        }

        // Avoid touching an absent kernel sysctl on startup when default limit=0 and no
        // charge-limit option or active limit was configured.
        if (!should_log && !inputs.plist_valid) {
            ctx->last_applied_charge_limit = limit;
            ctx->has_applied_charge_limit = true;
            return;
        }

        int rc = sysctlbyname(ctx->charge_limit_sysctl_name, NULL, NULL, &limit, sizeof(limit));
        if (rc == 0) {
            ctx->last_applied_charge_limit = limit;
            ctx->has_applied_charge_limit = true;
            ctx->charge_limit_enoent_logged = false;
            ctx->charge_limit_perm_logged = false;
            if (should_log) {
                fprintf(stdout,
                        "unixnu-power-bridge: charge_limit=%d reason=%s trigger=%s sysctl=%s status=ok\n",
                        limit, reason, trigger, ctx->charge_limit_sysctl_name);
            }
            return;
        }

        int saved_errno = errno;
        ctx->last_applied_charge_limit = limit;
        ctx->has_applied_charge_limit = true;
        if (!should_log) {
            return;
        }
        if (saved_errno == ENOENT || saved_errno == ENOTSUP) {
            if (!ctx->charge_limit_enoent_logged || ctx->verbose || ctx->once) {
                ctx->charge_limit_enoent_logged = true;
                fprintf(stderr,
                        "unixnu-power-bridge: charge_limit=%d reason=%s trigger=%s sysctl=%s status=enoent\n",
                        limit, reason, trigger, ctx->charge_limit_sysctl_name);
            }
        } else if (saved_errno == EPERM || saved_errno == EACCES) {
            if (!ctx->charge_limit_perm_logged || ctx->verbose || ctx->once) {
                ctx->charge_limit_perm_logged = true;
                fprintf(stderr,
                        "unixnu-power-bridge: charge_limit=%d reason=%s trigger=%s sysctl=%s status=eperm\n",
                        limit, reason, trigger, ctx->charge_limit_sysctl_name);
            }
        } else {
            fprintf(stderr,
                    "unixnu-power-bridge: charge_limit=%d reason=%s trigger=%s sysctl=%s status=error errno=%d (%s)\n",
                    limit, reason, trigger, ctx->charge_limit_sysctl_name,
                    saved_errno, strerror(saved_errno));
        }
    }
}

static bool query_notify_state(int token, const char *name, uint64_t *state_out) {
    uint64_t state = 0;
    if (token != NOTIFY_TOKEN_INVALID) {
        if (notify_get_state(token, &state) == NOTIFY_STATUS_OK) {
            *state_out = state;
            return true;
        }
        return false;
    }
    int temp_token = NOTIFY_TOKEN_INVALID;
    if (notify_register_check(name, &temp_token) != NOTIFY_STATUS_OK) {
        return false;
    }
    uint32_t rc = notify_get_state(temp_token, &state);
    notify_cancel(temp_token);
    if (rc != NOTIFY_STATUS_OK) {
        return false;
    }
    *state_out = state;
    return true;
}

static void evaluate_and_apply(bridge_ctx_t *ctx, const char *trigger) {
    @autoreleasepool {
        unixnu_power_source_t source = detect_power_source(ctx);
        unixnu_power_inputs_t inputs;
        memset(&inputs, 0, sizeof(inputs));
        inputs.mode_override = ctx->mode_override;

        if (inputs.mode_override < 0) {
            uint64_t low_state = 0;
            if (query_notify_state(ctx->low_token, ctx->low_notify_name, &low_state)) {
                inputs.notify_low_valid = 1;
                inputs.notify_low_state = low_state;
            }
            uint64_t high_state = 0;
            if (query_notify_state(ctx->high_token, ctx->high_notify_name, &high_state)) {
                inputs.notify_high_valid = 1;
                inputs.notify_high_state = high_state;
            }
            for (size_t i = 0; i < ctx->watch_count; ++i) {
                merge_plist_file(ctx->watchers[i].path, source, &inputs);
            }
        }

        const char *reason = "auto";
        int32_t mode = unixnu_resolve_power_mode(&inputs, &reason);

        if (ctx->has_applied && mode == ctx->last_applied_mode) {
            if (ctx->verbose) {
                fprintf(stdout,
                        "unixnu-power-bridge: unchanged mode=%d source=%s reason=%s trigger=%s\n",
                        mode, power_source_name(source), reason, trigger);
            }
            return;
        }

        if (ctx->dry_run) {
            ctx->last_applied_mode = mode;
            ctx->has_applied = true;
            fprintf(stdout,
                    "unixnu-power-bridge: mode=%d source=%s reason=%s trigger=%s sysctl=%s dry_run=1\n",
                    mode, power_source_name(source), reason, trigger, ctx->sysctl_name);
            return;
        }

        int rc = sysctlbyname(ctx->sysctl_name, NULL, NULL, &mode, sizeof(mode));
        if (rc == 0) {
            ctx->last_applied_mode = mode;
            ctx->has_applied = true;
            ctx->enoent_logged = false;
            ctx->perm_logged = false;
            fprintf(stdout,
                    "unixnu-power-bridge: mode=%d source=%s reason=%s trigger=%s sysctl=%s status=ok\n",
                    mode, power_source_name(source), reason, trigger, ctx->sysctl_name);
            return;
        }

        int saved_errno = errno;
        ctx->last_applied_mode = mode;
        ctx->has_applied = true;
        if (saved_errno == ENOENT) {
            if (!ctx->enoent_logged || ctx->verbose || ctx->once) {
                ctx->enoent_logged = true;
                fprintf(stderr,
                        "unixnu-power-bridge: mode=%d source=%s reason=%s trigger=%s sysctl=%s status=enoent\n",
                        mode, power_source_name(source), reason, trigger, ctx->sysctl_name);
            }
        } else if (saved_errno == EPERM || saved_errno == EACCES) {
            if (!ctx->perm_logged || ctx->verbose || ctx->once) {
                ctx->perm_logged = true;
                fprintf(stderr,
                        "unixnu-power-bridge: mode=%d source=%s reason=%s trigger=%s sysctl=%s status=eperm\n",
                        mode, power_source_name(source), reason, trigger, ctx->sysctl_name);
            }
        } else {
            fprintf(stderr,
                    "unixnu-power-bridge: mode=%d source=%s reason=%s trigger=%s sysctl=%s status=error errno=%d (%s)\n",
                    mode, power_source_name(source), reason, trigger, ctx->sysctl_name,
                    saved_errno, strerror(saved_errno));
        }
    }
}

static void on_iops_callback(void *context) {
    bridge_ctx_t *ctx = (bridge_ctx_t *)context;
    evaluate_and_apply(ctx, "iops");
}

static void arm_vnode_watcher(bridge_ctx_t *ctx, plist_watcher_t *watcher);

static void on_scprefs_callback(SCPreferencesRef prefs,
                                SCPreferencesNotification flags,
                                void *info) {
    (void)flags;
    if (prefs) {
        SCPreferencesSynchronize(prefs);
    }
    bridge_ctx_t *ctx = (bridge_ctx_t *)info;
    for (size_t i = 0; i < ctx->watch_count; ++i) {
        if (!ctx->watchers[i].vnode_source) {
            arm_vnode_watcher(ctx, &ctx->watchers[i]);
        }
    }
    evaluate_and_apply(ctx, "scprefs");
}

static void arm_vnode_watcher(bridge_ctx_t *ctx, plist_watcher_t *watcher) {
    if (watcher->vnode_source) {
        dispatch_source_cancel(watcher->vnode_source);
        watcher->vnode_source = nil;
    }
    int fd = open(watcher->path, O_EVTONLY);
    if (fd < 0) {
        return;
    }
    dispatch_source_t src = dispatch_source_create(
        DISPATCH_SOURCE_TYPE_VNODE,
        (uintptr_t)fd,
        DISPATCH_VNODE_WRITE | DISPATCH_VNODE_DELETE | DISPATCH_VNODE_RENAME |
            DISPATCH_VNODE_EXTEND | DISPATCH_VNODE_ATTRIB,
        dispatch_get_main_queue());
    if (!src) {
        close(fd);
        return;
    }
    dispatch_source_set_cancel_handler(src, ^{
        close(fd);
    });
    __weak dispatch_source_t weak_src = src;
    dispatch_source_set_event_handler(src, ^{
        dispatch_source_t strong_src = weak_src;
        if (!strong_src) {
            return;
        }
        unsigned long flags = dispatch_source_get_data(strong_src);
        if (flags & (DISPATCH_VNODE_DELETE | DISPATCH_VNODE_RENAME)) {
            arm_vnode_watcher(ctx, watcher);
        }
        evaluate_and_apply(ctx, "plist-vnode");
    });
    watcher->vnode_source = src;
    dispatch_resume(src);
}

static void arm_charge_limit_vnode_watcher(bridge_ctx_t *ctx);

static void arm_charge_limit_vnode_watcher(bridge_ctx_t *ctx) {
    plist_watcher_t *watcher = &ctx->charge_limit_watcher;
    if (watcher->vnode_source) {
        dispatch_source_cancel(watcher->vnode_source);
        watcher->vnode_source = nil;
    }
    if (watcher->path[0] == '\0') {
        return;
    }
    int fd = open(watcher->path, O_EVTONLY);
    if (fd < 0) {
        return;
    }
    dispatch_source_t src = dispatch_source_create(
        DISPATCH_SOURCE_TYPE_VNODE,
        (uintptr_t)fd,
        DISPATCH_VNODE_WRITE | DISPATCH_VNODE_DELETE | DISPATCH_VNODE_RENAME |
            DISPATCH_VNODE_EXTEND | DISPATCH_VNODE_ATTRIB,
        dispatch_get_main_queue());
    if (!src) {
        close(fd);
        return;
    }
    dispatch_source_set_cancel_handler(src, ^{
        close(fd);
    });
    __weak dispatch_source_t weak_src = src;
    dispatch_source_set_event_handler(src, ^{
        dispatch_source_t strong_src = weak_src;
        if (!strong_src) {
            return;
        }
        unsigned long flags = dispatch_source_get_data(strong_src);
        if (flags & (DISPATCH_VNODE_DELETE | DISPATCH_VNODE_RENAME)) {
            arm_charge_limit_vnode_watcher(ctx);
        }
        evaluate_and_apply_charge_limit(ctx, "charge-limit-vnode");
    });
    watcher->vnode_source = src;
    dispatch_resume(src);
}

static void arm_charge_limit_dir_watcher(bridge_ctx_t *ctx) {
    if (ctx->charge_limit_dir_source) {
        dispatch_source_cancel(ctx->charge_limit_dir_source);
        ctx->charge_limit_dir_source = nil;
    }
    if (ctx->charge_limit_watcher.path[0] == '\0') {
        return;
    }
    char path_copy[512];
    strlcpy(path_copy, ctx->charge_limit_watcher.path, sizeof(path_copy));
    const char *dir_path = dirname(path_copy);
    if (!dir_path || dir_path[0] == '\0') {
        return;
    }
    int fd = open(dir_path, O_EVTONLY);
    if (fd < 0) {
        return;
    }
    dispatch_source_t src = dispatch_source_create(
        DISPATCH_SOURCE_TYPE_VNODE,
        (uintptr_t)fd,
        DISPATCH_VNODE_WRITE | DISPATCH_VNODE_RENAME,
        dispatch_get_main_queue());
    if (!src) {
        close(fd);
        return;
    }
    dispatch_source_set_cancel_handler(src, ^{
        close(fd);
    });
    dispatch_source_set_event_handler(src, ^{
        if (!ctx->charge_limit_watcher.vnode_source) {
            arm_charge_limit_vnode_watcher(ctx);
        }
        evaluate_and_apply_charge_limit(ctx, "charge-limit-dir");
    });
    ctx->charge_limit_dir_source = src;
    dispatch_resume(src);
}

static void add_watch_path(bridge_ctx_t *ctx, const char *path) {
    if (!path || path[0] == '\0' || ctx->watch_count >= MAX_WATCH_PLISTS) {
        return;
    }
    for (size_t i = 0; i < ctx->watch_count; ++i) {
        if (strcmp(ctx->watchers[i].path, path) == 0) {
            return;
        }
    }
    plist_watcher_t *w = &ctx->watchers[ctx->watch_count++];
    w->sc_prefs = NULL;
    w->vnode_source = nil;
    strlcpy(w->path, path, sizeof(w->path));
}

static void configure_watch_paths(bridge_ctx_t *ctx) {
    if (ctx->charge_limit_plist_path && ctx->charge_limit_plist_path[0] != '\0') {
        strlcpy(ctx->charge_limit_watcher.path,
                ctx->charge_limit_plist_path,
                sizeof(ctx->charge_limit_watcher.path));
    }
    if (ctx->custom_plist_path) {
        add_watch_path(ctx, ctx->custom_plist_path);
        return;
    }
    char uuid[128];
    if (copy_platform_uuid(uuid, sizeof(uuid))) {
        char host_plist[512];
        int n = snprintf(host_plist, sizeof(host_plist),
                         "/Library/Preferences/com.apple.PowerManagement.%s.plist", uuid);
        if (n > 0 && (size_t)n < sizeof(host_plist)) {
            add_watch_path(ctx, host_plist);
        }
    }
    add_watch_path(ctx, kLegacySCPlistPath);
    add_watch_path(ctx, kGlobalPrefsPlistPath);
}

static void start_watchers(bridge_ctx_t *ctx) {
    dispatch_queue_t q = dispatch_get_main_queue();

    (void)notify_register_dispatch(ctx->low_notify_name, &ctx->low_token, q, ^(int token) {
        (void)token;
        evaluate_and_apply(ctx, "notify:lowpowermode");
    });
    (void)notify_register_dispatch(ctx->high_notify_name, &ctx->high_token, q, ^(int token) {
        (void)token;
        evaluate_and_apply(ctx, "notify:highpowermode");
    });
    if (!ctx->custom_notify_names) {
        (void)notify_register_dispatch(kPowerModeNotify, &ctx->pm_mode_token, q, ^(int token) {
            (void)token;
            evaluate_and_apply(ctx, "notify:powermode");
        });
    }

    if (ctx->power_source_override == UNIXNU_POWER_SOURCE_UNKNOWN) {
        (void)notify_register_dispatch(kIOPSNotifyPowerSource, &ctx->ps_token, q, ^(int token) {
            (void)token;
            evaluate_and_apply(ctx, "notify:powersource");
        });
        (void)notify_register_dispatch(kIOPSNotifyAttach, &ctx->ps_attach_token, q, ^(int token) {
            (void)token;
            evaluate_and_apply(ctx, "notify:powersource-attach");
        });
        ctx->iops_source = IOPSNotificationCreateRunLoopSource(on_iops_callback, ctx);
        if (ctx->iops_source) {
            CFRunLoopAddSource(CFRunLoopGetMain(), ctx->iops_source, kCFRunLoopCommonModes);
        }
    }

    for (size_t i = 0; i < ctx->watch_count; ++i) {
        plist_watcher_t *w = &ctx->watchers[i];
        @autoreleasepool {
            CFStringRef cf_path = CFStringCreateWithCString(
                kCFAllocatorDefault, w->path, kCFStringEncodingUTF8);
            if (cf_path) {
                SCPreferencesRef sc = SCPreferencesCreate(
                    kCFAllocatorDefault, CFSTR("org.unixnu.power-bridge"), cf_path);
                CFRelease(cf_path);
                if (sc) {
                    SCPreferencesContext sc_ctx;
                    memset(&sc_ctx, 0, sizeof(sc_ctx));
                    sc_ctx.info = ctx;
                    if (SCPreferencesSetCallback(sc, on_scprefs_callback, &sc_ctx) &&
                        SCPreferencesScheduleWithRunLoop(
                            sc, CFRunLoopGetMain(), kCFRunLoopCommonModes)) {
                        w->sc_prefs = sc;
                    } else {
                        CFRelease(sc);
                    }
                }
            }
        }
        arm_vnode_watcher(ctx, w);
    }

    if (ctx->charge_limit_override < 0 && ctx->charge_limit_watcher.path[0] != '\0') {
        arm_charge_limit_vnode_watcher(ctx);
        arm_charge_limit_dir_watcher(ctx);
    }

    signal(SIGTERM, SIG_IGN);
    signal(SIGINT, SIG_IGN);
    ctx->sigterm_source = dispatch_source_create(DISPATCH_SOURCE_TYPE_SIGNAL, SIGTERM, 0, q);
    if (ctx->sigterm_source) {
        dispatch_source_set_event_handler(ctx->sigterm_source, ^{
            CFRunLoopStop(CFRunLoopGetMain());
        });
        dispatch_resume(ctx->sigterm_source);
    }
    ctx->sigint_source = dispatch_source_create(DISPATCH_SOURCE_TYPE_SIGNAL, SIGINT, 0, q);
    if (ctx->sigint_source) {
        dispatch_source_set_event_handler(ctx->sigint_source, ^{
            CFRunLoopStop(CFRunLoopGetMain());
        });
        dispatch_resume(ctx->sigint_source);
    }
    ctx->watchers_started = true;
}

static void stop_watchers(bridge_ctx_t *ctx) {
    ctx->watchers_started = false;
    if (ctx->low_token != NOTIFY_TOKEN_INVALID) {
        notify_cancel(ctx->low_token);
        ctx->low_token = NOTIFY_TOKEN_INVALID;
    }
    if (ctx->high_token != NOTIFY_TOKEN_INVALID) {
        notify_cancel(ctx->high_token);
        ctx->high_token = NOTIFY_TOKEN_INVALID;
    }
    if (ctx->pm_mode_token != NOTIFY_TOKEN_INVALID) {
        notify_cancel(ctx->pm_mode_token);
        ctx->pm_mode_token = NOTIFY_TOKEN_INVALID;
    }
    if (ctx->ps_token != NOTIFY_TOKEN_INVALID) {
        notify_cancel(ctx->ps_token);
        ctx->ps_token = NOTIFY_TOKEN_INVALID;
    }
    if (ctx->ps_attach_token != NOTIFY_TOKEN_INVALID) {
        notify_cancel(ctx->ps_attach_token);
        ctx->ps_attach_token = NOTIFY_TOKEN_INVALID;
    }
    if (ctx->iops_source) {
        CFRunLoopRemoveSource(CFRunLoopGetMain(), ctx->iops_source, kCFRunLoopCommonModes);
        CFRelease(ctx->iops_source);
        ctx->iops_source = NULL;
    }
    for (size_t i = 0; i < ctx->watch_count; ++i) {
        plist_watcher_t *w = &ctx->watchers[i];
        if (w->sc_prefs) {
            SCPreferencesUnscheduleFromRunLoop(
                w->sc_prefs, CFRunLoopGetMain(), kCFRunLoopCommonModes);
            SCPreferencesSetCallback(w->sc_prefs, NULL, NULL);
            CFRelease(w->sc_prefs);
            w->sc_prefs = NULL;
        }
        if (w->vnode_source) {
            dispatch_source_cancel(w->vnode_source);
            w->vnode_source = NULL;
        }
    }
    if (ctx->charge_limit_watcher.vnode_source) {
        dispatch_source_cancel(ctx->charge_limit_watcher.vnode_source);
        ctx->charge_limit_watcher.vnode_source = NULL;
    }
    if (ctx->charge_limit_dir_source) {
        dispatch_source_cancel(ctx->charge_limit_dir_source);
        ctx->charge_limit_dir_source = NULL;
    }
    if (ctx->sigterm_source) {
        dispatch_source_cancel(ctx->sigterm_source);
        ctx->sigterm_source = NULL;
    }
    if (ctx->sigint_source) {
        dispatch_source_cancel(ctx->sigint_source);
        ctx->sigint_source = NULL;
    }
}

static void print_usage(FILE *stream) {
    fprintf(stream,
            "Usage: unixnu-power-bridge [options]\n"
            "  --once                    Evaluate once and exit\n"
            "  --dry-run                 Resolve mode without writing sysctl\n"
            "  --mode-override <0|1|2>   Force mode (0=auto, 1=low, 2=high)\n"
            "  --plist <path>            Override PowerManagement plist path\n"
            "  --power-source <ac|battery> Override power source detection\n"
            "  --notify-low-name <name>  Override lowpowermode notify key\n"
            "  --notify-high-name <name> Override highpowermode notify key\n"
            "  --sysctl-name <name>      Override target sysctl name\n"
            "  --charge-limit-plist <p>  Override smartcharging topoffprotection plist path\n"
            "  --charge-limit-sysctl <n> Override charge-limit sysctl name\n"
            "  --charge-limit-override <0|60..95> Force charge limit percent\n"
            "  --verbose, -v             Log unchanged evaluations as well\n"
            "  --help, -h                Show this help\n");
}

static bool parse_charge_limit_arg(const char *arg, int *out_limit) {
    if (!arg || arg[0] == '\0') {
        return false;
    }
    char *end = NULL;
    long val = strtol(arg, &end, 10);
    if (!end || *end != '\0') {
        return false;
    }
    if (val != UNIXNU_CHARGE_LIMIT_OFF &&
        (val < UNIXNU_CHARGE_LIMIT_MIN || val > UNIXNU_CHARGE_LIMIT_MAX)) {
        return false;
    }
    *out_limit = (int)val;
    return true;
}

static bool parse_mode_arg(const char *arg, int *out_mode) {
    if (!arg || arg[0] == '\0') {
        return false;
    }
    char *end = NULL;
    long val = strtol(arg, &end, 10);
    if (!end || *end != '\0' || val < UNIXNU_PM_AUTO || val > UNIXNU_PM_HIGH_POWER) {
        return false;
    }
    *out_mode = (int)val;
    return true;
}

int main(int argc, char **argv) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    setvbuf(stderr, NULL, _IOLBF, 0);

    bridge_ctx_t ctx = {0};
    ctx.low_notify_name = kDefaultLowPowerNotify;
    ctx.high_notify_name = kDefaultHighPowerNotify;
    ctx.sysctl_name = kDefaultSysctlName;
    ctx.charge_limit_plist_path = kDefaultChargeLimitPlistPath;
    ctx.charge_limit_sysctl_name = kDefaultChargeLimitSysctlName;
    ctx.mode_override = -1;
    ctx.charge_limit_override = -1;
    ctx.low_token = NOTIFY_TOKEN_INVALID;
    ctx.high_token = NOTIFY_TOKEN_INVALID;
    ctx.pm_mode_token = NOTIFY_TOKEN_INVALID;
    ctx.ps_token = NOTIFY_TOKEN_INVALID;
    ctx.ps_attach_token = NOTIFY_TOKEN_INVALID;

    for (int i = 1; i < argc; ++i) {
        const char *arg = argv[i];
        if (strcmp(arg, "--once") == 0) {
            ctx.once = true;
        } else if (strcmp(arg, "--dry-run") == 0) {
            ctx.dry_run = true;
        } else if (strcmp(arg, "--verbose") == 0 || strcmp(arg, "-v") == 0) {
            ctx.verbose = true;
        } else if (strcmp(arg, "--help") == 0 || strcmp(arg, "-h") == 0) {
            print_usage(stdout);
            return 0;
        } else if (strcmp(arg, "--mode-override") == 0) {
            if (i + 1 >= argc || !parse_mode_arg(argv[++i], &ctx.mode_override)) {
                fprintf(stderr, "unixnu-power-bridge: invalid --mode-override (expected 0, 1, or 2)\n");
                return 2;
            }
        } else if (strcmp(arg, "--plist") == 0) {
            if (i + 1 >= argc || argv[i + 1][0] == '\0') {
                fprintf(stderr, "unixnu-power-bridge: --plist requires a path\n");
                return 2;
            }
            ctx.custom_plist_path = argv[++i];
        } else if (strcmp(arg, "--power-source") == 0) {
            if (i + 1 >= argc) {
                fprintf(stderr, "unixnu-power-bridge: --power-source requires ac or battery\n");
                return 2;
            }
            const char *src = argv[++i];
            if (strcmp(src, "ac") == 0) {
                ctx.power_source_override = UNIXNU_POWER_SOURCE_AC;
            } else if (strcmp(src, "battery") == 0) {
                ctx.power_source_override = UNIXNU_POWER_SOURCE_BATTERY;
            } else {
                fprintf(stderr, "unixnu-power-bridge: invalid --power-source '%s' (expected ac or battery)\n", src);
                return 2;
            }
        } else if (strcmp(arg, "--notify-low-name") == 0) {
            if (i + 1 >= argc || argv[i + 1][0] == '\0') {
                fprintf(stderr, "unixnu-power-bridge: --notify-low-name requires a name\n");
                return 2;
            }
            ctx.low_notify_name = argv[++i];
            ctx.custom_notify_names = true;
        } else if (strcmp(arg, "--notify-high-name") == 0) {
            if (i + 1 >= argc || argv[i + 1][0] == '\0') {
                fprintf(stderr, "unixnu-power-bridge: --notify-high-name requires a name\n");
                return 2;
            }
            ctx.high_notify_name = argv[++i];
            ctx.custom_notify_names = true;
        } else if (strcmp(arg, "--sysctl-name") == 0) {
            if (i + 1 >= argc || argv[i + 1][0] == '\0') {
                fprintf(stderr, "unixnu-power-bridge: --sysctl-name requires a name\n");
                return 2;
            }
            ctx.sysctl_name = argv[++i];
        } else if (strcmp(arg, "--charge-limit-plist") == 0) {
            if (i + 1 >= argc || argv[i + 1][0] == '\0') {
                fprintf(stderr, "unixnu-power-bridge: --charge-limit-plist requires a path\n");
                return 2;
            }
            ctx.charge_limit_plist_path = argv[++i];
            ctx.custom_charge_limit = true;
        } else if (strcmp(arg, "--charge-limit-sysctl") == 0) {
            if (i + 1 >= argc || argv[i + 1][0] == '\0') {
                fprintf(stderr, "unixnu-power-bridge: --charge-limit-sysctl requires a name\n");
                return 2;
            }
            ctx.charge_limit_sysctl_name = argv[++i];
            ctx.custom_charge_limit = true;
        } else if (strcmp(arg, "--charge-limit-override") == 0) {
            if (i + 1 >= argc || !parse_charge_limit_arg(argv[++i], &ctx.charge_limit_override)) {
                fprintf(stderr, "unixnu-power-bridge: invalid --charge-limit-override (expected 0 or 60..95)\n");
                return 2;
            }
            ctx.custom_charge_limit = true;
        } else {
            fprintf(stderr, "unixnu-power-bridge: unknown option '%s'\n", arg);
            print_usage(stderr);
            return 2;
        }
    }

    configure_watch_paths(&ctx);

    if (ctx.once) {
        evaluate_and_apply(&ctx, "startup");
        evaluate_and_apply_charge_limit(&ctx, "startup");
        return 0;
    }

    start_watchers(&ctx);
    evaluate_and_apply(&ctx, "startup");
    evaluate_and_apply_charge_limit(&ctx, "startup");
    CFRunLoopRun();
    stop_watchers(&ctx);
    return 0;
}
