/* SPDX-License-Identifier: BSD-2-Clause-Patent */
/*
 * SessionRestoreCore.h - Freestanding C11 policy, dynamic lightweight-first
 * router, and state machine for macOS ordered session restoration
 * (Wallpaper-first Gate 0 + strict serial 1->2->3 foreground app restoration
 * with memory-pressure circuit breaker).
 */
#ifndef UNIXNU_SESSION_RESTORE_CORE_H
#define UNIXNU_SESSION_RESTORE_CORE_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>

#ifdef __cplusplus
extern "C" {
#endif

#define SR_MAX_ENTRIES 64u
#define SR_BUNDLE_ID_MAX 256u
#define SR_PATH_MAX 1024u

typedef enum SrMemPressure {
    SR_MEM_NORMAL = 0,
    SR_MEM_WARN = 1,
    SR_MEM_CRITICAL = 2,
} SrMemPressure;

typedef enum SrRoutingMode {
    SR_ROUTE_LIGHTWEIGHT_FIRST = 0,
    SR_ROUTE_MRU_ONLY = 1,
} SrRoutingMode;

typedef enum SrAppTier {
    SR_TIER_PINNED = 0,
    SR_TIER_LIGHT = 1,
    SR_TIER_MEDIUM = 2,
    SR_TIER_HEAVY = 3,
} SrAppTier;

/* Static/bundle weight hint (0=none, 1=light, 2=medium, 3=heavy) */
typedef enum SrStaticHint {
    SR_HINT_NONE = 0,
    SR_HINT_LIGHT = 1,
    SR_HINT_MEDIUM = 2,
    SR_HINT_HEAVY = 3,
} SrStaticHint;

typedef struct SrConfig {
    uint32_t max_apps;
    uint32_t wallpaper_timeout_ms;
    uint32_t finder_grace_ms;
    uint32_t app_window_timeout_ms;
    uint32_t app_settle_timeout_ms;
    uint32_t settle_cpu_pct;
    uint32_t settle_hold_ms;
    uint32_t min_post_window_ms;
    uint32_t inter_app_cooldown_ms;
    uint32_t min_window_px;
    uint32_t wallpaper_min_px;
    uint32_t terminate_grace_ms;
    uint32_t terminate_burst_grace_ms;
    uint32_t light_max_settle_ms;
    uint32_t heavy_min_settle_ms;
    uint32_t light_max_rss_mb;
    uint32_t heavy_min_rss_mb;
    uint32_t heavy_min_tree_pids;
    SrRoutingMode routing_mode;
    bool activate_each;
    bool stop_on_mem_warn;
    bool enabled;
    bool trackpad_gesture_self_heal;
} SrConfig;

static inline SrConfig sr_config_default(void) {
    SrConfig cfg;
    cfg.max_apps = 6u;
    /* Real hardware logout->login measured 7.04 s; 15 s gives cold-boot headroom */
    cfg.wallpaper_timeout_ms = 15000u;
    cfg.finder_grace_ms = 3000u;
    cfg.app_window_timeout_ms = 20000u;
    cfg.app_settle_timeout_ms = 25000u;
    cfg.settle_cpu_pct = 35u;
    cfg.settle_hold_ms = 1500u;
    cfg.min_post_window_ms = 1500u;
    cfg.inter_app_cooldown_ms = 1000u;
    cfg.min_window_px = 100u;
    cfg.wallpaper_min_px = 200u;
    cfg.terminate_grace_ms = 8000u;
    cfg.terminate_burst_grace_ms = 20000u;
    cfg.light_max_settle_ms = 10500u;
    cfg.heavy_min_settle_ms = 18000u;
    cfg.light_max_rss_mb = 140u;
    cfg.heavy_min_rss_mb = 350u;
    cfg.heavy_min_tree_pids = 4u;
    cfg.routing_mode = SR_ROUTE_LIGHTWEIGHT_FIRST;
    cfg.activate_each = true;
    cfg.stop_on_mem_warn = true;
    cfg.enabled = true;
    cfg.trackpad_gesture_self_heal = true;
    return cfg;
}

static inline void sr_config_sanitize(SrConfig *cfg) {
    if (!cfg) {
        return;
    }
    if (cfg->max_apps > SR_MAX_ENTRIES) {
        cfg->max_apps = SR_MAX_ENTRIES;
    }
    if (cfg->wallpaper_timeout_ms < 500u) {
        cfg->wallpaper_timeout_ms = 500u;
    }
    if (cfg->wallpaper_timeout_ms > 60000u) {
        cfg->wallpaper_timeout_ms = 60000u;
    }
    if (cfg->finder_grace_ms > cfg->wallpaper_timeout_ms) {
        cfg->finder_grace_ms = cfg->wallpaper_timeout_ms;
    }
    if (cfg->app_window_timeout_ms < 1000u) {
        cfg->app_window_timeout_ms = 1000u;
    }
    if (cfg->app_window_timeout_ms > 120000u) {
        cfg->app_window_timeout_ms = 120000u;
    }
    if (cfg->app_settle_timeout_ms < cfg->app_window_timeout_ms) {
        cfg->app_settle_timeout_ms = cfg->app_window_timeout_ms;
    }
    if (cfg->app_settle_timeout_ms > 180000u) {
        cfg->app_settle_timeout_ms = 180000u;
    }
    if (cfg->settle_cpu_pct < 5u) {
        cfg->settle_cpu_pct = 5u;
    }
    if (cfg->settle_cpu_pct > 400u) {
        cfg->settle_cpu_pct = 400u;
    }
    if (cfg->settle_hold_ms > 30000u) {
        cfg->settle_hold_ms = 30000u;
    }
    if (cfg->min_post_window_ms > 30000u) {
        cfg->min_post_window_ms = 30000u;
    }
    if (cfg->inter_app_cooldown_ms > 15000u) {
        cfg->inter_app_cooldown_ms = 15000u;
    }
    if (cfg->min_window_px < 32u) {
        cfg->min_window_px = 32u;
    }
    if (cfg->wallpaper_min_px < 64u) {
        cfg->wallpaper_min_px = 64u;
    }
    if (cfg->terminate_grace_ms < 1000u) {
        cfg->terminate_grace_ms = 1000u;
    }
    if (cfg->terminate_burst_grace_ms < cfg->terminate_grace_ms) {
        cfg->terminate_burst_grace_ms = cfg->terminate_grace_ms;
    }
    if (cfg->light_max_settle_ms < 2000u) {
        cfg->light_max_settle_ms = 2000u;
    }
    if (cfg->heavy_min_settle_ms < cfg->light_max_settle_ms + 1000u) {
        cfg->heavy_min_settle_ms = cfg->light_max_settle_ms + 1000u;
    }
    if (cfg->light_max_rss_mb < 32u) {
        cfg->light_max_rss_mb = 32u;
    }
    if (cfg->heavy_min_rss_mb < cfg->light_max_rss_mb + 64u) {
        cfg->heavy_min_rss_mb = cfg->light_max_rss_mb + 64u;
    }
    if (cfg->heavy_min_tree_pids < 2u) {
        cfg->heavy_min_tree_pids = 2u;
    }
    if (cfg->routing_mode != SR_ROUTE_LIGHTWEIGHT_FIRST &&
        cfg->routing_mode != SR_ROUTE_MRU_ONLY) {
        cfg->routing_mode = SR_ROUTE_LIGHTWEIGHT_FIRST;
    }
}

static inline const char *sr_routing_mode_name(SrRoutingMode mode) {
    switch (mode) {
    case SR_ROUTE_LIGHTWEIGHT_FIRST:
        return "lightweight-first";
    case SR_ROUTE_MRU_ONLY:
        return "mru";
    default:
        return "unknown";
    }
}

static inline const char *sr_app_tier_name(SrAppTier tier) {
    switch (tier) {
    case SR_TIER_PINNED:
        return "PINNED";
    case SR_TIER_LIGHT:
        return "LIGHT";
    case SR_TIER_MEDIUM:
        return "MEDIUM";
    case SR_TIER_HEAVY:
        return "HEAVY";
    default:
        return "UNKNOWN";
    }
}

/*
 * macOS sysctl `kern.memorystatus_vm_pressure_level` returns kernel bitmask
 * values (sys/event.h):
 *   1 = NOTE_MEMORYSTATUS_PRESSURE_NORMAL
 *   2 = NOTE_MEMORYSTATUS_PRESSURE_WARN
 *   4 = NOTE_MEMORYSTATUS_PRESSURE_CRITICAL
 */
static inline SrMemPressure sr_mem_pressure_from_sysctl(int raw_level) {
    if (raw_level >= 4) {
        return SR_MEM_CRITICAL;
    }
    if (raw_level >= 2) {
        return SR_MEM_WARN;
    }
    return SR_MEM_NORMAL;
}

static inline bool sr_should_stop_for_memory(SrMemPressure level, const SrConfig *cfg) {
    if (level >= SR_MEM_CRITICAL) {
        return true;
    }
    if (cfg && cfg->stop_on_mem_warn && level >= SR_MEM_WARN) {
        return true;
    }
    return false;
}

static inline const char *sr_mem_pressure_name(SrMemPressure level) {
    switch (level) {
    case SR_MEM_NORMAL:
        return "NORMAL";
    case SR_MEM_WARN:
        return "WARN";
    case SR_MEM_CRITICAL:
        return "CRITICAL";
    default:
        return "UNKNOWN";
    }
}

/* ---- Window Classification Helpers (CGWindowList without TCC) ---- */

static inline bool sr_window_is_wallpaper_candidate(const char *owner_name,
                                                    const char *owner_path,
                                                    int32_t layer,
                                                    int32_t desktop_layer,
                                                    double width,
                                                    double height,
                                                    uint32_t min_px) {
    if (layer > desktop_layer + 10) {
        return false;
    }
    if (width < (double)min_px || height < (double)min_px) {
        return false;
    }
    /* Locale-independent executable path check (works on zh-Hans, en, ja, etc.) */
    if (owner_path && owner_path[0] != '\0') {
        if (strstr(owner_path, "Wallpaper") != NULL ||
            strstr(owner_path, "/Dock.app/") != NULL) {
            return true;
        }
    }
    /* Fallback to localized/English window owner display name */
    if (owner_name && owner_name[0] != '\0') {
        if (strstr(owner_name, "Wallpaper") != NULL ||
            strcmp(owner_name, "Dock") == 0 ||
            strstr(owner_name, "\xe5\xa2\x99\xe7\xba\xb8") != NULL || /* 墙纸 */
            strstr(owner_name, "\xe5\xa3\x81\xe7\xba\xb8") != NULL || /* 壁纸 */
            strstr(owner_name, "\xe7\xa8\x8b\xe5\xba\x8f\xe5\x9d\x9e") != NULL) { /* 程序坞 */
            return true;
        }
    }
    return false;
}

static inline bool sr_window_is_login_overlay(const char *owner_name,
                                              const char *owner_path,
                                              int32_t layer,
                                              double width,
                                              double height,
                                              double screen_w,
                                              double screen_h) {
    bool is_lw = (owner_path && strstr(owner_path, "/loginwindow.app/") != NULL) ||
                 (owner_name && strcmp(owner_name, "loginwindow") == 0);
    if (!is_lw) {
        return false;
    }
    if (layer <= 0 || screen_w <= 0.0 || screen_h <= 0.0) {
        return false;
    }
    return (width >= screen_w * 0.75) && (height >= screen_h * 0.75);
}

static inline bool sr_window_is_app_main_candidate(int32_t layer,
                                                   double width,
                                                   double height,
                                                   bool onscreen,
                                                   uint32_t min_px) {
    return onscreen && layer == 0 && width >= (double)min_px && height >= (double)min_px;
}

/* ---- Gate 0: Wallpaper-First Hard Barrier ---- */

typedef struct SrGate0Sample {
    bool wallpaper_window_onscreen;
    bool dock_ready;
    bool finder_ready;
    bool login_transition_overlay_present;
} SrGate0Sample;

typedef struct SrGate0State {
    uint64_t start_ms;
    uint64_t core_ready_ms;
    bool started;
    bool core_ready_seen;
} SrGate0State;

typedef enum SrGate0Result {
    SR_GATE0_WAIT = 0,
    SR_GATE0_READY = 1,
    SR_GATE0_TIMEOUT = 2,
} SrGate0Result;

static inline void sr_gate0_init(SrGate0State *st) {
    if (!st) {
        return;
    }
    memset(st, 0, sizeof(*st));
}

static inline SrGate0Result sr_gate0_step(SrGate0State *st,
                                          uint64_t now_ms,
                                          const SrGate0Sample *sample,
                                          const SrConfig *cfg) {
    if (!st || !sample || !cfg) {
        return SR_GATE0_TIMEOUT;
    }
    if (!st->started) {
        st->started = true;
        st->start_ms = now_ms;
        st->core_ready_seen = false;
        st->core_ready_ms = 0;
    }

    bool core_ok = sample->wallpaper_window_onscreen &&
                   sample->dock_ready &&
                   !sample->login_transition_overlay_present;
    if (core_ok) {
        if (!st->core_ready_seen) {
            st->core_ready_seen = true;
            st->core_ready_ms = now_ms;
        }
        if (sample->finder_ready) {
            return SR_GATE0_READY;
        }
        uint64_t core_elapsed = (now_ms >= st->core_ready_ms) ? (now_ms - st->core_ready_ms) : 0;
        if (core_elapsed >= cfg->finder_grace_ms) {
            return SR_GATE0_READY;
        }
    } else {
        st->core_ready_seen = false;
    }

    uint64_t total_elapsed = (now_ms >= st->start_ms) ? (now_ms - st->start_ms) : 0;
    if (total_elapsed >= cfg->wallpaper_timeout_ms) {
        return SR_GATE0_TIMEOUT;
    }
    return SR_GATE0_WAIT;
}

static inline const char *sr_gate0_result_name(SrGate0Result res) {
    switch (res) {
    case SR_GATE0_WAIT:
        return "WAIT";
    case SR_GATE0_READY:
        return "READY";
    case SR_GATE0_TIMEOUT:
        return "TIMEOUT";
    default:
        return "UNKNOWN";
    }
}

/* ---- Per-App Strict Serial State Machine ---- */

typedef struct SrAppSample {
    bool process_alive;
    bool finished_launching;
    bool has_visible_window;
    bool cpu_sample_valid;
    uint32_t tree_cpu_pct;
} SrAppSample;

typedef struct SrAppState {
    uint64_t launch_ms;
    uint64_t window_seen_ms;
    uint64_t calm_since_ms;
    bool launched;
    bool window_seen;
    bool calm_active;
} SrAppState;

typedef enum SrAppResult {
    SR_APP_WAIT_LAUNCH = 0,
    SR_APP_WAIT_WINDOW = 1,
    SR_APP_WAIT_SETTLE = 2,
    SR_APP_DONE_READY = 3,
    SR_APP_DONE_EXITED = 4,
    SR_APP_DONE_WINDOW_TIMEOUT = 5,
    SR_APP_DONE_SETTLE_CAP = 6,
} SrAppResult;

static inline void sr_app_state_init(SrAppState *st) {
    if (!st) {
        return;
    }
    memset(st, 0, sizeof(*st));
}

static inline bool sr_app_result_is_done(SrAppResult res) {
    return res >= SR_APP_DONE_READY;
}

static inline const char *sr_app_result_name(SrAppResult res) {
    switch (res) {
    case SR_APP_WAIT_LAUNCH:
        return "WAIT_LAUNCH";
    case SR_APP_WAIT_WINDOW:
        return "WAIT_WINDOW";
    case SR_APP_WAIT_SETTLE:
        return "WAIT_SETTLE";
    case SR_APP_DONE_READY:
        return "DONE_READY";
    case SR_APP_DONE_EXITED:
        return "DONE_EXITED";
    case SR_APP_DONE_WINDOW_TIMEOUT:
        return "DONE_WINDOW_TIMEOUT";
    case SR_APP_DONE_SETTLE_CAP:
        return "DONE_SETTLE_CAP";
    default:
        return "UNKNOWN";
    }
}

static inline SrAppResult sr_app_step(SrAppState *st,
                                      uint64_t now_ms,
                                      const SrAppSample *sample,
                                      const SrConfig *cfg) {
    if (!st || !sample || !cfg) {
        return SR_APP_DONE_EXITED;
    }
    if (!st->launched) {
        st->launched = true;
        st->launch_ms = now_ms;
        st->window_seen = false;
        st->window_seen_ms = 0;
        st->calm_active = false;
        st->calm_since_ms = 0;
    }

    if (!sample->process_alive) {
        return SR_APP_DONE_EXITED;
    }

    uint64_t elapsed = (now_ms >= st->launch_ms) ? (now_ms - st->launch_ms) : 0;

    if (!st->window_seen) {
        if (sample->has_visible_window) {
            st->window_seen = true;
            st->window_seen_ms = now_ms;
            st->calm_active = false;
        } else {
            if (elapsed >= cfg->app_window_timeout_ms) {
                return SR_APP_DONE_WINDOW_TIMEOUT;
            }
            return sample->finished_launching ? SR_APP_WAIT_WINDOW : SR_APP_WAIT_LAUNCH;
        }
    }

    uint64_t post_window = (now_ms >= st->window_seen_ms) ? (now_ms - st->window_seen_ms) : 0;
    bool calm_now = sample->finished_launching &&
                    sample->cpu_sample_valid &&
                    sample->tree_cpu_pct <= cfg->settle_cpu_pct;

    if (calm_now) {
        if (!st->calm_active) {
            st->calm_active = true;
            st->calm_since_ms = now_ms;
        }
        uint64_t calm_dur = (now_ms >= st->calm_since_ms) ? (now_ms - st->calm_since_ms) : 0;
        if (calm_dur >= cfg->settle_hold_ms && post_window >= cfg->min_post_window_ms) {
            return SR_APP_DONE_READY;
        }
    } else {
        st->calm_active = false;
    }

    if (elapsed >= cfg->app_settle_timeout_ms) {
        return SR_APP_DONE_SETTLE_CAP;
    }
    return SR_APP_WAIT_SETTLE;
}

/* ---- Bundle Exclusion, Static Hints & MRU Queue Management ---- */

static inline bool sr_str_has_prefix(const char *s, const char *prefix) {
    if (!s || !prefix) {
        return false;
    }
    size_t plen = strlen(prefix);
    return strncmp(s, prefix, plen) == 0;
}

static inline bool sr_list_contains(const char *const *arr, size_t count, const char *needle) {
    if (!arr || !needle) {
        return false;
    }
    for (size_t i = 0; i < count; ++i) {
        if (arr[i] && strcmp(arr[i], needle) == 0) {
            return true;
        }
    }
    return false;
}

static inline int sr_list_index_of(const char *const *arr, size_t count, const char *needle) {
    if (!arr || !needle) {
        return -1;
    }
    for (size_t i = 0; i < count; ++i) {
        if (arr[i] && strcmp(arr[i], needle) == 0) {
            return (int)i;
        }
    }
    return -1;
}

static inline bool sr_is_excluded_bundle(const char *bundle_id,
                                         const char *const *extra_blacklist,
                                         size_t extra_count) {
    static const char *const kBuiltInExcluded[] = {
        "com.apple.loginwindow",
        "com.apple.dock",
        "com.apple.finder",
        "com.apple.WallpaperAgent",
        "com.apple.SystemUIServer",
        "com.apple.ControlCenter",
        "com.apple.WindowManager",
        "com.apple.NotificationCenter",
        "com.apple.Spotlight",
        "com.apple.SecurityAgent",
        "com.apple.UserNotificationCenter",
        "com.apple.ScreenSaver.Engine",
        "com.apple.universalcontrol",
        "com.apple.CoreLocationAgent",
        "com.apple.SetupAssistant",
        "com.apple.installer",
    };

    if (!bundle_id || bundle_id[0] == '\0') {
        return true;
    }
    if (sr_str_has_prefix(bundle_id, "org.unixnu.") ||
        sr_str_has_prefix(bundle_id, "com.apple.wallpaper.")) {
        return true;
    }
    for (size_t i = 0; i < sizeof(kBuiltInExcluded) / sizeof(kBuiltInExcluded[0]); ++i) {
        if (strcmp(bundle_id, kBuiltInExcluded[i]) == 0) {
            return true;
        }
    }
    if (sr_list_contains(extra_blacklist, extra_count, bundle_id)) {
        return true;
    }
    return false;
}

/*
 * Baseline bundle classification used when live RSS/history is absent or to
 * immediately identify known heavy runtimes (browsers, Electron/CEF, office,
 * game launchers) vs lightweight native Apple utilities.
 */
static inline SrStaticHint sr_builtin_static_hint(const char *bundle_id,
                                                  const char *app_path,
                                                  bool has_heavy_framework) {
    static const char *const kKnownLight[] = {
        "com.apple.Terminal",
        "com.apple.ActivityMonitor",
        "com.apple.TextEdit",
        "com.apple.Notes",
        "com.apple.calculator",
        "com.apple.Calculator",
        "com.apple.Stickies",
        "com.apple.Dictionary",
        "com.apple.Preview",
        "com.apple.clock",
        "com.apple.Clock",
        "com.apple.Console",
        "com.apple.DiskUtility",
        "com.apple.reminders",
        "com.apple.iCal",
        "com.apple.AddressBook",
        "com.googlecode.iterm2",
    };
    static const char *const kKnownHeavy[] = {
        "com.kingsoft.wpsoffice.mac",
        "com.valvesoftware.steam",
        "com.google.Chrome",
        "com.microsoft.edgemac",
        "org.mozilla.firefox",
        "com.brave.Browser",
        "com.microsoft.VSCode",
        "com.todesktop.230313mzl4w4u92",
        "com.anthropic.claudefordesktop",
        "com.google.antigravity",
        "com.tencent.xinWeChat",
        "com.tencent.WeWorkMac",
        "com.tencent.qq",
        "com.electron.app",
        "com.tinyspeck.slackmacgap",
        "com.hnc.Discord",
        "com.spotify.client",
        "com.jetbrains.intellij",
        "com.apple.dt.Xcode",
    };

    if (has_heavy_framework) {
        return SR_HINT_HEAVY;
    }
    if (!bundle_id || bundle_id[0] == '\0') {
        return SR_HINT_NONE;
    }
    for (size_t i = 0; i < sizeof(kKnownHeavy) / sizeof(kKnownHeavy[0]); ++i) {
        if (strcmp(bundle_id, kKnownHeavy[i]) == 0) {
            return SR_HINT_HEAVY;
        }
    }
    for (size_t i = 0; i < sizeof(kKnownLight) / sizeof(kKnownLight[0]); ++i) {
        if (strcmp(bundle_id, kKnownLight[i]) == 0) {
            return SR_HINT_LIGHT;
        }
    }
    if (app_path && sr_str_has_prefix(app_path, "/System/Applications/Utilities/")) {
        return SR_HINT_LIGHT;
    }
    if (sr_str_has_prefix(bundle_id, "com.apple.")) {
        return SR_HINT_MEDIUM;
    }
    return SR_HINT_NONE;
}

typedef struct SrAppEntry {
    char bundle_id[SR_BUNDLE_ID_MAX];
    char app_path[SR_PATH_MAX];
    int64_t last_active_epoch;
    /* Dynamic routing telemetry (persisted across sessions) */
    uint32_t avg_settle_ms;   /* EMA of measured launch->settle ms (0 = unmeasured) */
    uint32_t last_rss_mb;     /* Last observed process-tree physical footprint MiB */
    uint16_t last_tree_pids;  /* Last observed process-tree PID count */
    uint8_t static_hint;      /* SrStaticHint */
} SrAppEntry;

typedef struct SrMruList {
    SrAppEntry items[SR_MAX_ENTRIES];
    size_t count;
} SrMruList;

typedef struct SrRoutingPolicy {
    const char *const *pinned_bundles;
    size_t pinned_count;
    const char *const *light_override_bundles;
    size_t light_override_count;
    const char *const *heavy_override_bundles;
    size_t heavy_override_count;
} SrRoutingPolicy;

typedef struct SrRoutedItem {
    SrAppEntry entry;
    SrAppTier tier;
    size_t mru_rank;
    int pinned_rank;
} SrRoutedItem;

static inline void sr_copy_str(char *dst, size_t cap, const char *src) {
    if (!dst || cap == 0) {
        return;
    }
    if (!src) {
        dst[0] = '\0';
        return;
    }
    size_t len = strlen(src);
    if (len >= cap) {
        len = cap - 1u;
    }
    memcpy(dst, src, len);
    dst[len] = '\0';
}

static inline void sr_mru_init(SrMruList *list) {
    if (!list) {
        return;
    }
    memset(list, 0, sizeof(*list));
}

static inline int sr_mru_find(const SrMruList *list, const char *bundle_id) {
    if (!list || !bundle_id || bundle_id[0] == '\0') {
        return -1;
    }
    for (size_t i = 0; i < list->count && i < SR_MAX_ENTRIES; ++i) {
        if (strcmp(list->items[i].bundle_id, bundle_id) == 0) {
            return (int)i;
        }
    }
    return -1;
}

static inline void sr_mru_touch(SrMruList *list,
                                const char *bundle_id,
                                const char *app_path,
                                int64_t epoch) {
    if (!list || !bundle_id || bundle_id[0] == '\0') {
        return;
    }
    SrAppEntry updated;
    memset(&updated, 0, sizeof(updated));
    sr_copy_str(updated.bundle_id, sizeof(updated.bundle_id), bundle_id);

    int idx = sr_mru_find(list, bundle_id);
    if (idx >= 0) {
        updated = list->items[idx];
        if (app_path && app_path[0] != '\0') {
            sr_copy_str(updated.app_path, sizeof(updated.app_path), app_path);
        }
        updated.last_active_epoch = epoch;
        for (size_t i = (size_t)idx; i > 0; --i) {
            list->items[i] = list->items[i - 1u];
        }
        list->items[0] = updated;
        return;
    }

    sr_copy_str(updated.app_path, sizeof(updated.app_path), app_path);
    updated.last_active_epoch = epoch;

    size_t move_count = list->count;
    if (move_count >= SR_MAX_ENTRIES) {
        move_count = SR_MAX_ENTRIES - 1u;
    }
    for (size_t i = move_count; i > 0; --i) {
        list->items[i] = list->items[i - 1u];
    }
    list->items[0] = updated;
    if (list->count < SR_MAX_ENTRIES) {
        list->count++;
    }
}

static inline void sr_mru_append_if_missing(SrMruList *list,
                                            const char *bundle_id,
                                            const char *app_path,
                                            int64_t epoch) {
    if (!list || !bundle_id || bundle_id[0] == '\0') {
        return;
    }
    if (sr_mru_find(list, bundle_id) >= 0) {
        return;
    }
    if (list->count >= SR_MAX_ENTRIES) {
        return;
    }
    SrAppEntry *dst = &list->items[list->count++];
    memset(dst, 0, sizeof(*dst));
    sr_copy_str(dst->bundle_id, sizeof(dst->bundle_id), bundle_id);
    sr_copy_str(dst->app_path, sizeof(dst->app_path), app_path);
    dst->last_active_epoch = epoch;
}

static inline void sr_mru_update_telemetry(SrMruList *list,
                                           const char *bundle_id,
                                           uint32_t measured_settle_ms,
                                           uint32_t rss_mb,
                                           uint16_t tree_pids,
                                           uint8_t static_hint) {
    int idx = sr_mru_find(list, bundle_id);
    if (idx < 0) {
        return;
    }
    SrAppEntry *e = &list->items[idx];
    if (measured_settle_ms > 0u) {
        if (e->avg_settle_ms == 0u) {
            e->avg_settle_ms = measured_settle_ms;
        } else {
            /* Smooth EMA: 2/3 history + 1/3 latest measurement */
            e->avg_settle_ms = (uint32_t)(((uint64_t)e->avg_settle_ms * 2ULL + measured_settle_ms) / 3ULL);
        }
    }
    if (rss_mb > 0u) {
        e->last_rss_mb = rss_mb;
    }
    if (tree_pids > 0u) {
        e->last_tree_pids = tree_pids;
    }
    if (static_hint != SR_HINT_NONE) {
        e->static_hint = static_hint;
    }
}

static inline bool sr_mru_remove(SrMruList *list, const char *bundle_id) {
    int idx = sr_mru_find(list, bundle_id);
    if (idx < 0) {
        return false;
    }
    for (size_t i = (size_t)idx; i + 1u < list->count; ++i) {
        list->items[i] = list->items[i + 1u];
    }
    list->count--;
    memset(&list->items[list->count], 0, sizeof(list->items[list->count]));
    return true;
}

static inline SrAppTier sr_classify_app_tier(const SrAppEntry *e,
                                             const SrConfig *cfg,
                                             const SrRoutingPolicy *policy) {
    if (!e || !cfg) {
        return SR_TIER_MEDIUM;
    }
    if (policy && sr_list_contains(policy->pinned_bundles, policy->pinned_count, e->bundle_id)) {
        return SR_TIER_PINNED;
    }
    if (policy && sr_list_contains(policy->heavy_override_bundles, policy->heavy_override_count, e->bundle_id)) {
        return SR_TIER_HEAVY;
    }
    if (policy && sr_list_contains(policy->light_override_bundles, policy->light_override_count, e->bundle_id)) {
        return SR_TIER_LIGHT;
    }

    uint8_t hint = e->static_hint;
    if (hint == SR_HINT_NONE) {
        hint = (uint8_t)sr_builtin_static_hint(e->bundle_id, e->app_path, false);
    }

    /* Dynamic Heavy signals take precedence (measured slowness, large RSS, multi-process, or heavy framework) */
    if ((e->avg_settle_ms >= cfg->heavy_min_settle_ms) ||
        (e->last_rss_mb >= cfg->heavy_min_rss_mb) ||
        (e->last_tree_pids >= cfg->heavy_min_tree_pids) ||
        (hint == SR_HINT_HEAVY)) {
        return SR_TIER_HEAVY;
    }

    /* Dynamic Light signals: fast settle history OR small footprint + low process count, or light static hint */
    bool rss_light_ok = (e->last_rss_mb == 0u) || (e->last_rss_mb <= cfg->light_max_rss_mb);
    bool pids_light_ok = (e->last_tree_pids <= 2u);

    if (e->avg_settle_ms > 0u) {
        if (e->avg_settle_ms <= cfg->light_max_settle_ms && rss_light_ok && pids_light_ok) {
            return SR_TIER_LIGHT;
        }
        return SR_TIER_MEDIUM;
    }

    if (e->last_rss_mb > 0u) {
        if (e->last_rss_mb <= cfg->light_max_rss_mb && pids_light_ok && hint != SR_HINT_MEDIUM) {
            return SR_TIER_LIGHT;
        }
        if (hint == SR_HINT_LIGHT && e->last_rss_mb <= cfg->light_max_rss_mb && pids_light_ok) {
            return SR_TIER_LIGHT;
        }
        return SR_TIER_MEDIUM;
    }

    if (hint == SR_HINT_LIGHT) {
        return SR_TIER_LIGHT;
    }
    return SR_TIER_MEDIUM;
}

static inline size_t sr_build_restore_queue(const SrMruList *mru,
                                            const char *const *running_bundles,
                                            size_t running_count,
                                            const char *const *extra_blacklist,
                                            size_t extra_count,
                                            uint32_t max_apps,
                                            SrAppEntry *out_queue,
                                            size_t out_cap) {
    if (!mru || !out_queue || out_cap == 0 || max_apps == 0) {
        return 0;
    }
    size_t limit = max_apps < out_cap ? (size_t)max_apps : out_cap;
    size_t out_n = 0;

    for (size_t i = 0; i < mru->count && i < SR_MAX_ENTRIES && out_n < limit; ++i) {
        const SrAppEntry *e = &mru->items[i];
        if (sr_is_excluded_bundle(e->bundle_id, extra_blacklist, extra_count)) {
            continue;
        }
        if (sr_list_contains(running_bundles, running_count, e->bundle_id)) {
            continue;
        }
        bool dup = false;
        for (size_t j = 0; j < out_n; ++j) {
            if (strcmp(out_queue[j].bundle_id, e->bundle_id) == 0) {
                dup = true;
                break;
            }
        }
        if (dup) {
            continue;
        }
        out_queue[out_n++] = *e;
    }
    return out_n;
}

/*
 * Two-stage Dynamic Router:
 *   Stage 1 (Relevance selection): Select up to `cfg->max_apps` eligible apps:
 *     - First any PinnedApps present in MRU (in PinnedApps order),
 *     - Then remaining top MRU apps (so recent workspace apps are never evicted
 *       by stale low-MRU utilities).
 *   Stage 2 (Launch routing):
 *     - In SR_ROUTE_LIGHTWEIGHT_FIRST: stable-sort selected apps by
 *       Tier (PINNED -> LIGHT -> MEDIUM -> HEAVY), breaking ties within
 *       LIGHT/MEDIUM/HEAVY by MRU rank (and within PINNED by pinned order).
 *     - In SR_ROUTE_MRU_ONLY: keep Pinned first, then strict MRU rank.
 */
static inline size_t sr_build_routed_queue(const SrMruList *mru,
                                           const char *const *running_bundles,
                                           size_t running_count,
                                           const char *const *extra_blacklist,
                                           size_t extra_count,
                                           const SrConfig *cfg,
                                           const SrRoutingPolicy *policy,
                                           SrRoutedItem *out_items,
                                           size_t out_cap) {
    if (!mru || !cfg || !out_items || out_cap == 0 || cfg->max_apps == 0) {
        return 0;
    }
    size_t limit = cfg->max_apps < out_cap ? (size_t)cfg->max_apps : out_cap;
    size_t n = 0;

    /* Stage 1a: Pull PinnedApps that exist in MRU first (in user's pinned order) */
    if (policy && policy->pinned_bundles && policy->pinned_count > 0) {
        for (size_t p = 0; p < policy->pinned_count && n < limit; ++p) {
            const char *pbid = policy->pinned_bundles[p];
            if (!pbid || pbid[0] == '\0') {
                continue;
            }
            if (sr_is_excluded_bundle(pbid, extra_blacklist, extra_count) ||
                sr_list_contains(running_bundles, running_count, pbid)) {
                continue;
            }
            int midx = sr_mru_find(mru, pbid);
            if (midx < 0) {
                continue;
            }
            bool dup = false;
            for (size_t j = 0; j < n; ++j) {
                if (strcmp(out_items[j].entry.bundle_id, pbid) == 0) {
                    dup = true;
                    break;
                }
            }
            if (dup) {
                continue;
            }
            out_items[n].entry = mru->items[midx];
            out_items[n].tier = SR_TIER_PINNED;
            out_items[n].mru_rank = (size_t)midx;
            out_items[n].pinned_rank = (int)p;
            n++;
        }
    }

    /* Stage 1b: Fill remaining slots up to `limit` with top eligible MRU apps */
    for (size_t i = 0; i < mru->count && i < SR_MAX_ENTRIES && n < limit; ++i) {
        const SrAppEntry *e = &mru->items[i];
        if (sr_is_excluded_bundle(e->bundle_id, extra_blacklist, extra_count)) {
            continue;
        }
        if (sr_list_contains(running_bundles, running_count, e->bundle_id)) {
            continue;
        }
        bool dup = false;
        for (size_t j = 0; j < n; ++j) {
            if (strcmp(out_items[j].entry.bundle_id, e->bundle_id) == 0) {
                dup = true;
                break;
            }
        }
        if (dup) {
            continue;
        }
        out_items[n].entry = *e;
        out_items[n].tier = sr_classify_app_tier(e, cfg, policy);
        out_items[n].mru_rank = i;
        out_items[n].pinned_rank = policy
                                       ? sr_list_index_of(policy->pinned_bundles, policy->pinned_count, e->bundle_id)
                                       : -1;
        n++;
    }

    /* Stage 2: Stable insertion sort by route priority */
    for (size_t i = 1; i < n; ++i) {
        SrRoutedItem key = out_items[i];
        size_t j = i;
        while (j > 0) {
            const SrRoutedItem *prev = &out_items[j - 1u];
            bool key_before_prev = false;

            if (cfg->routing_mode == SR_ROUTE_LIGHTWEIGHT_FIRST) {
                if (key.tier < prev->tier) {
                    key_before_prev = true;
                } else if (key.tier == prev->tier) {
                    if (key.tier == SR_TIER_PINNED) {
                        key_before_prev = (key.pinned_rank < prev->pinned_rank);
                    } else {
                        key_before_prev = (key.mru_rank < prev->mru_rank);
                    }
                }
            } else {
                /* SR_ROUTE_MRU_ONLY: Pinned first, then strict MRU rank */
                bool key_pin = (key.tier == SR_TIER_PINNED);
                bool prev_pin = (prev->tier == SR_TIER_PINNED);
                if (key_pin && !prev_pin) {
                    key_before_prev = true;
                } else if (key_pin && prev_pin) {
                    key_before_prev = (key.pinned_rank < prev->pinned_rank);
                } else if (!key_pin && !prev_pin) {
                    key_before_prev = (key.mru_rank < prev->mru_rank);
                }
            }

            if (!key_before_prev) {
                break;
            }
            out_items[j] = out_items[j - 1u];
            j--;
        }
        out_items[j] = key;
    }

    return n;
}

/*
 * Logout / Restart Burst Protection:
 * macOS loginwindow terminates regular apps BEFORE posting WillPowerOff.
 * Holding removals in a short grace window (longer on multi-app burst) and
 * discarding pending removals upon shutdown/SIGTERM prevents reboot from
 * wiping the saved workspace.
 */
typedef struct SrPendingRemoval {
    char bundle_id[SR_BUNDLE_ID_MAX];
    uint64_t terminated_ms;
} SrPendingRemoval;

typedef struct SrPendingRemovals {
    SrPendingRemoval items[SR_MAX_ENTRIES];
    size_t count;
    uint64_t last_term_ms;
    uint32_t burst_count;
    bool has_last_term;
} SrPendingRemovals;

static inline void sr_pending_init(SrPendingRemovals *p) {
    if (!p) {
        return;
    }
    memset(p, 0, sizeof(*p));
}

static inline void sr_pending_add(SrPendingRemovals *p, const char *bundle_id, uint64_t now_ms) {
    if (!p || !bundle_id || bundle_id[0] == '\0') {
        return;
    }
    if (p->has_last_term && now_ms >= p->last_term_ms && (now_ms - p->last_term_ms) <= 3000u) {
        p->burst_count++;
    } else {
        p->burst_count = 1u;
    }
    p->last_term_ms = now_ms;
    p->has_last_term = true;

    for (size_t i = 0; i < p->count; ++i) {
        if (strcmp(p->items[i].bundle_id, bundle_id) == 0) {
            p->items[i].terminated_ms = now_ms;
            return;
        }
    }
    if (p->count < SR_MAX_ENTRIES) {
        sr_copy_str(p->items[p->count].bundle_id, sizeof(p->items[p->count].bundle_id), bundle_id);
        p->items[p->count].terminated_ms = now_ms;
        p->count++;
    }
}

static inline void sr_pending_cancel(SrPendingRemovals *p, const char *bundle_id) {
    if (!p || !bundle_id || bundle_id[0] == '\0') {
        return;
    }
    for (size_t i = 0; i < p->count; ++i) {
        if (strcmp(p->items[i].bundle_id, bundle_id) == 0) {
            for (size_t j = i; j + 1u < p->count; ++j) {
                p->items[j] = p->items[j + 1u];
            }
            p->count--;
            memset(&p->items[p->count], 0, sizeof(p->items[p->count]));
            if (p->count == 0) {
                p->burst_count = 0;
            }
            return;
        }
    }
}

static inline bool sr_pending_flush_due(SrPendingRemovals *p,
                                        SrMruList *mru,
                                        uint64_t now_ms,
                                        const SrConfig *cfg,
                                        bool shutting_down) {
    if (!p || !mru || !cfg) {
        return false;
    }
    if (shutting_down) {
        sr_pending_init(p);
        return false;
    }

    uint64_t grace = (p->burst_count >= 2u) ? cfg->terminate_burst_grace_ms : cfg->terminate_grace_ms;
    bool changed = false;
    size_t write_idx = 0;

    for (size_t i = 0; i < p->count; ++i) {
        uint64_t age = (now_ms >= p->items[i].terminated_ms) ? (now_ms - p->items[i].terminated_ms) : 0;
        if (age >= grace) {
            if (sr_mru_remove(mru, p->items[i].bundle_id)) {
                changed = true;
            }
        } else {
            if (write_idx != i) {
                p->items[write_idx] = p->items[i];
            }
            write_idx++;
        }
    }
    for (size_t i = write_idx; i < p->count; ++i) {
        memset(&p->items[i], 0, sizeof(p->items[i]));
    }
    p->count = write_idx;
    if (p->count == 0) {
        p->burst_count = 0;
    }
    return changed;
}

/* ---- Trackpad 3F/4F Horizontal Swipe Gesture Fault-Tolerance Policy ---- */

#define SR_TRACKPAD_SWIPE_OFF 0
#define SR_TRACKPAD_SWIPE_PAGES 1
#define SR_TRACKPAD_SWIPE_SPACES 2

typedef struct SrPrefInt {
    bool is_set;
    int32_t value;
} SrPrefInt;

typedef struct SrTrackpadGesturePrefs {
    /* ByHost .GlobalPreferences (kCFPreferencesCurrentHost / kCFPreferencesAnyApplication) */
    SrPrefInt byhost_3f; /* com.apple.trackpad.threeFingerHorizSwipeGesture */
    SrPrefInt byhost_4f; /* com.apple.trackpad.fourFingerHorizSwipeGesture */
    /* com.apple.AppleMultitouchTrackpad (kCFPreferencesCurrentUser / kCFPreferencesAnyHost) */
    SrPrefInt mt_3f;     /* TrackpadThreeFingerHorizSwipeGesture */
    SrPrefInt mt_4f;     /* TrackpadFourFingerHorizSwipeGesture */
    /* com.apple.driver.AppleBluetoothMultitouch.trackpad (kCFPreferencesCurrentUser / kCFPreferencesAnyHost) */
    SrPrefInt bt_3f;     /* TrackpadThreeFingerHorizSwipeGesture */
    SrPrefInt bt_4f;     /* TrackpadFourFingerHorizSwipeGesture */
} SrTrackpadGesturePrefs;

typedef enum SrTrackpadTrigger {
    SR_TG_TRIGGER_POST_GATE0 = 0,
    SR_TG_TRIGGER_NOTIFICATION = 1,
    SR_TG_TRIGGER_MANUAL_REPAIR = 2,
} SrTrackpadTrigger;

typedef enum SrTrackpadResetReason {
    SR_TG_REASON_NONE = 0,
    SR_TG_REASON_DISABLED_BY_CONFIG = 1,
    SR_TG_REASON_USER_DISABLED_SWIPE = 2,
    SR_TG_REASON_DOCK_NOT_RUNNING = 3,
    SR_TG_REASON_GUARD_SESSION = 4,
    SR_TG_REASON_GUARD_DOCK_PID = 5,
    SR_TG_REASON_RESET_SEEDED_PREFS = 6,
    SR_TG_REASON_RESET_PREFS_NEWER = 7,
    SR_TG_REASON_RESET_MANUAL = 8,
} SrTrackpadResetReason;

typedef struct SrTrackpadGestureInput {
    SrTrackpadGesturePrefs prefs;
    SrTrackpadTrigger trigger;
    bool self_heal_enabled;
    int32_t dock_pid;
    int64_t dock_start_sec;
    int64_t byhost_plist_mtime_sec;
    int64_t mt_plist_mtime_sec;
    const char *current_session_key;
    const char *last_reset_session_key;
    int32_t last_reset_dock_pid;
} SrTrackpadGestureInput;

typedef struct SrTrackpadGesturePlan {
    bool seed_byhost_3f;
    bool seed_byhost_4f;
    bool seed_mt_3f;
    bool seed_mt_4f;
    bool seed_bt_3f;
    bool seed_bt_4f;
    bool seed_any;

    bool sync_byhost;
    bool sync_mt;
    bool sync_bt;

    int32_t effective_3f;
    int32_t effective_4f;
    bool spaces_swipe_enabled;

    bool post_3f_notification;
    bool post_4f_notification;

    bool prefs_newer_than_dock;
    bool guard_blocked_session;
    bool guard_blocked_dock_pid;

    bool reset_dock;
    SrTrackpadResetReason reason;
} SrTrackpadGesturePlan;

static inline const char *sr_trackpad_trigger_name(SrTrackpadTrigger trigger) {
    switch (trigger) {
    case SR_TG_TRIGGER_POST_GATE0:
        return "post-gate0";
    case SR_TG_TRIGGER_NOTIFICATION:
        return "notification";
    case SR_TG_TRIGGER_MANUAL_REPAIR:
        return "manual-repair";
    default:
        return "unknown";
    }
}

static inline const char *sr_trackpad_reset_reason_name(SrTrackpadResetReason reason) {
    switch (reason) {
    case SR_TG_REASON_NONE:
        return "NONE";
    case SR_TG_REASON_DISABLED_BY_CONFIG:
        return "DISABLED_BY_CONFIG";
    case SR_TG_REASON_USER_DISABLED_SWIPE:
        return "USER_DISABLED_SWIPE";
    case SR_TG_REASON_DOCK_NOT_RUNNING:
        return "DOCK_NOT_RUNNING";
    case SR_TG_REASON_GUARD_SESSION:
        return "GUARD_SESSION";
    case SR_TG_REASON_GUARD_DOCK_PID:
        return "GUARD_DOCK_PID";
    case SR_TG_REASON_RESET_SEEDED_PREFS:
        return "RESET_SEEDED_PREFS";
    case SR_TG_REASON_RESET_PREFS_NEWER:
        return "RESET_PREFS_NEWER";
    case SR_TG_REASON_RESET_MANUAL:
        return "RESET_MANUAL";
    default:
        return "UNKNOWN";
    }
}

static inline int32_t sr_trackpad_effective_swipe(SrPrefInt byhost,
                                                  SrPrefInt mt,
                                                  SrPrefInt bt,
                                                  bool seeded_byhost,
                                                  bool seeded_mt,
                                                  bool seeded_bt) {
    if (byhost.is_set) {
        return byhost.value;
    }
    if (seeded_byhost) {
        return SR_TRACKPAD_SWIPE_SPACES;
    }
    if (mt.is_set) {
        return mt.value;
    }
    if (seeded_mt) {
        return SR_TRACKPAD_SWIPE_SPACES;
    }
    if (bt.is_set) {
        return bt.value;
    }
    if (seeded_bt) {
        return SR_TRACKPAD_SWIPE_SPACES;
    }
    return SR_TRACKPAD_SWIPE_OFF;
}

/*
 * Decide whether to seed missing 3F/4F horizontal swipe defaults, post
 * distributed notifications, and perform a bounded one-shot Dock reset.
 *
 * Invariants:
 *  - NEVER overwrites any preference where `is_set == true` (preserves user 0/1/2).
 *  - NEVER seeds default `2` into companion domains when the user explicitly
 *    configured that finger count to a non-Spaces value (e.g. 0 or 1).
 *  - NEVER posts distributed notifications from inside a notification callback.
 *  - Auto-reset is strictly bounded to max once per login session key and max
 *    once per Dock PID so it can never loop.
 */
static inline SrTrackpadGesturePlan sr_trackpad_gesture_plan(const SrTrackpadGestureInput *in) {
    SrTrackpadGesturePlan plan;
    memset(&plan, 0, sizeof(plan));
    if (!in) {
        return plan;
    }

    const SrTrackpadGesturePrefs *p = &in->prefs;
    bool byhost_newer = (in->dock_start_sec > 0 && in->byhost_plist_mtime_sec > 0 &&
                         in->byhost_plist_mtime_sec > in->dock_start_sec);
    bool mt_newer = (in->dock_start_sec > 0 && in->mt_plist_mtime_sec > 0 &&
                     in->mt_plist_mtime_sec > in->dock_start_sec);
    plan.prefs_newer_than_dock = byhost_newer || mt_newer;

    plan.guard_blocked_session =
        (in->current_session_key != NULL && in->current_session_key[0] != '\0' &&
         in->last_reset_session_key != NULL && in->last_reset_session_key[0] != '\0' &&
         strcmp(in->current_session_key, in->last_reset_session_key) == 0);
    plan.guard_blocked_dock_pid =
        (in->dock_pid > 0 && in->last_reset_dock_pid > 0 &&
         in->dock_pid == in->last_reset_dock_pid);

    bool auto_disabled = (in->trigger != SR_TG_TRIGGER_MANUAL_REPAIR) && !in->self_heal_enabled;
    if (auto_disabled) {
        plan.effective_3f = sr_trackpad_effective_swipe(
            p->byhost_3f, p->mt_3f, p->bt_3f, false, false, false);
        plan.effective_4f = sr_trackpad_effective_swipe(
            p->byhost_4f, p->mt_4f, p->bt_4f, false, false, false);
        plan.spaces_swipe_enabled = (plan.effective_3f == SR_TRACKPAD_SWIPE_SPACES) ||
                                    (plan.effective_4f == SR_TRACKPAD_SWIPE_SPACES);
        plan.reset_dock = false;
        plan.reason = SR_TG_REASON_DISABLED_BY_CONFIG;
        return plan;
    }

    bool explicit_non_spaces_3f =
        (p->byhost_3f.is_set && p->byhost_3f.value != SR_TRACKPAD_SWIPE_SPACES) ||
        (!p->byhost_3f.is_set && p->mt_3f.is_set && p->mt_3f.value != SR_TRACKPAD_SWIPE_SPACES) ||
        (!p->byhost_3f.is_set && !p->mt_3f.is_set && p->bt_3f.is_set && p->bt_3f.value != SR_TRACKPAD_SWIPE_SPACES);
    bool explicit_non_spaces_4f =
        (p->byhost_4f.is_set && p->byhost_4f.value != SR_TRACKPAD_SWIPE_SPACES) ||
        (!p->byhost_4f.is_set && p->mt_4f.is_set && p->mt_4f.value != SR_TRACKPAD_SWIPE_SPACES) ||
        (!p->byhost_4f.is_set && !p->mt_4f.is_set && p->bt_4f.is_set && p->bt_4f.value != SR_TRACKPAD_SWIPE_SPACES);

    if (!explicit_non_spaces_3f) {
        plan.seed_byhost_3f = !p->byhost_3f.is_set;
        plan.seed_mt_3f = !p->mt_3f.is_set;
        plan.seed_bt_3f = !p->bt_3f.is_set;
    }
    if (!explicit_non_spaces_4f) {
        plan.seed_byhost_4f = !p->byhost_4f.is_set;
        plan.seed_mt_4f = !p->mt_4f.is_set;
        plan.seed_bt_4f = !p->bt_4f.is_set;
    }

    plan.sync_byhost = plan.seed_byhost_3f || plan.seed_byhost_4f;
    plan.sync_mt = plan.seed_mt_3f || plan.seed_mt_4f;
    plan.sync_bt = plan.seed_bt_3f || plan.seed_bt_4f;
    plan.seed_any = plan.sync_byhost || plan.sync_mt || plan.sync_bt;

    plan.effective_3f = sr_trackpad_effective_swipe(
        p->byhost_3f, p->mt_3f, p->bt_3f,
        plan.seed_byhost_3f, plan.seed_mt_3f, plan.seed_bt_3f);
    plan.effective_4f = sr_trackpad_effective_swipe(
        p->byhost_4f, p->mt_4f, p->bt_4f,
        plan.seed_byhost_4f, plan.seed_mt_4f, plan.seed_bt_4f);
    plan.spaces_swipe_enabled = (plan.effective_3f == SR_TRACKPAD_SWIPE_SPACES) ||
                                (plan.effective_4f == SR_TRACKPAD_SWIPE_SPACES);

    bool seeded_3f = plan.seed_byhost_3f || plan.seed_mt_3f || plan.seed_bt_3f;
    bool seeded_4f = plan.seed_byhost_4f || plan.seed_mt_4f || plan.seed_bt_4f;
    bool guarded = plan.guard_blocked_session || plan.guard_blocked_dock_pid;

    if (in->trigger == SR_TG_TRIGGER_MANUAL_REPAIR) {
        plan.post_3f_notification = true;
        plan.post_4f_notification = true;
    } else if (in->trigger == SR_TG_TRIGGER_POST_GATE0) {
        plan.post_3f_notification =
            seeded_3f ||
            (plan.prefs_newer_than_dock && plan.effective_3f == SR_TRACKPAD_SWIPE_SPACES && !guarded);
        plan.post_4f_notification =
            seeded_4f ||
            (plan.prefs_newer_than_dock && plan.effective_4f == SR_TRACKPAD_SWIPE_SPACES && !guarded);
    } else {
        plan.post_3f_notification = false;
        plan.post_4f_notification = false;
    }

    if (in->trigger == SR_TG_TRIGGER_MANUAL_REPAIR) {
        if (in->dock_pid <= 0) {
            plan.reset_dock = false;
            plan.reason = SR_TG_REASON_DOCK_NOT_RUNNING;
        } else {
            plan.reset_dock = true;
            plan.reason = SR_TG_REASON_RESET_MANUAL;
        }
    } else if (!plan.spaces_swipe_enabled) {
        plan.reset_dock = false;
        plan.reason = SR_TG_REASON_USER_DISABLED_SWIPE;
    } else if (!plan.seed_any && !plan.prefs_newer_than_dock) {
        plan.reset_dock = false;
        plan.reason = SR_TG_REASON_NONE;
    } else if (in->dock_pid <= 0) {
        plan.reset_dock = false;
        plan.reason = SR_TG_REASON_DOCK_NOT_RUNNING;
    } else if (plan.guard_blocked_session) {
        plan.reset_dock = false;
        plan.reason = SR_TG_REASON_GUARD_SESSION;
    } else if (plan.guard_blocked_dock_pid) {
        plan.reset_dock = false;
        plan.reason = SR_TG_REASON_GUARD_DOCK_PID;
    } else {
        plan.reset_dock = true;
        plan.reason = plan.seed_any ? SR_TG_REASON_RESET_SEEDED_PREFS
                                    : SR_TG_REASON_RESET_PREFS_NEWER;
    }

    return plan;
}

#ifdef __cplusplus
}
#endif

#endif /* UNIXNU_SESSION_RESTORE_CORE_H */
