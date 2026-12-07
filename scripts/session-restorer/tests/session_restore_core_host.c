/* SPDX-License-Identifier: BSD-2-Clause-Patent */
/*
 * session_restore_core_host.c - Exhaustive C11 host unit tests for
 * SessionRestoreCore.h (compiled with -Wall -Wextra -Werror -fsanitize=address,undefined).
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "../SessionRestoreCore.h"

static int g_checks = 0;
static int g_failures = 0;

#define CHECK(expr)                                                                 \
    do {                                                                            \
        g_checks++;                                                                 \
        if (!(expr)) {                                                              \
            fprintf(stderr, "FAIL %s:%d: %s\n", __FILE__, __LINE__, #expr);         \
            g_failures++;                                                           \
        }                                                                           \
    } while (0)

static void test_default_config_and_sanitize(void) {
    SrConfig cfg = sr_config_default();
    CHECK(cfg.enabled == true);
    CHECK(cfg.max_apps == 6u);
    CHECK(cfg.activate_each == true);
    CHECK(cfg.stop_on_mem_warn == true);
    CHECK(cfg.wallpaper_timeout_ms == 15000u);
    CHECK(cfg.routing_mode == SR_ROUTE_LIGHTWEIGHT_FIRST);
    CHECK(cfg.light_max_settle_ms == 10500u);
    CHECK(cfg.heavy_min_settle_ms == 18000u);
    CHECK(cfg.light_max_rss_mb == 140u);
    CHECK(cfg.heavy_min_rss_mb == 350u);
    CHECK(cfg.heavy_min_tree_pids == 4u);
    CHECK(cfg.finder_grace_ms == 3000u);
    CHECK(cfg.app_window_timeout_ms == 20000u);
    CHECK(cfg.app_settle_timeout_ms == 25000u);
    CHECK(cfg.settle_cpu_pct == 35u);
    CHECK(cfg.settle_hold_ms == 1500u);
    CHECK(cfg.min_post_window_ms == 1500u);
    CHECK(cfg.inter_app_cooldown_ms == 1000u);
    CHECK(cfg.min_window_px == 100u);
    CHECK(cfg.wallpaper_min_px == 200u);

    /* Sanitize out-of-range settings safely */
    SrConfig bad = cfg;
    bad.max_apps = 999u;
    bad.wallpaper_timeout_ms = 10u;
    bad.finder_grace_ms = 9999u;
    bad.app_window_timeout_ms = 25000u;
    bad.app_settle_timeout_ms = 10000u; /* smaller than window timeout */
    bad.settle_cpu_pct = 0u;
    bad.min_window_px = 5u;
    bad.wallpaper_min_px = 10u;
    bad.terminate_grace_ms = 100u;
    bad.terminate_burst_grace_ms = 50u;
    sr_config_sanitize(&bad);

    CHECK(bad.max_apps == SR_MAX_ENTRIES);
    CHECK(bad.wallpaper_timeout_ms == 500u);
    CHECK(bad.finder_grace_ms == 500u);
    CHECK(bad.app_settle_timeout_ms == 25000u);
    CHECK(bad.settle_cpu_pct == 5u);
    CHECK(bad.min_window_px == 32u);
    CHECK(bad.wallpaper_min_px == 64u);
    CHECK(bad.terminate_grace_ms == 1000u);
    CHECK(bad.terminate_burst_grace_ms == 1000u);
}

static void test_mem_pressure_bitmask_mapping(void) {
    /* Verified live macOS bitmask: 1=NORMAL, 2=WARN, 4=CRITICAL */
    CHECK(sr_mem_pressure_from_sysctl(-1) == SR_MEM_NORMAL);
    CHECK(sr_mem_pressure_from_sysctl(0) == SR_MEM_NORMAL);
    CHECK(sr_mem_pressure_from_sysctl(1) == SR_MEM_NORMAL);
    CHECK(sr_mem_pressure_from_sysctl(2) == SR_MEM_WARN);
    CHECK(sr_mem_pressure_from_sysctl(3) == SR_MEM_WARN);
    CHECK(sr_mem_pressure_from_sysctl(4) == SR_MEM_CRITICAL);
    CHECK(sr_mem_pressure_from_sysctl(8) == SR_MEM_CRITICAL);

    SrConfig cfg = sr_config_default();
    CHECK(sr_should_stop_for_memory(SR_MEM_NORMAL, &cfg) == false);
    CHECK(sr_should_stop_for_memory(SR_MEM_WARN, &cfg) == true);
    CHECK(sr_should_stop_for_memory(SR_MEM_CRITICAL, &cfg) == true);

    cfg.stop_on_mem_warn = false;
    CHECK(sr_should_stop_for_memory(SR_MEM_NORMAL, &cfg) == false);
    CHECK(sr_should_stop_for_memory(SR_MEM_WARN, &cfg) == false);
    CHECK(sr_should_stop_for_memory(SR_MEM_CRITICAL, &cfg) == true);

    CHECK(strcmp(sr_mem_pressure_name(SR_MEM_NORMAL), "NORMAL") == 0);
    CHECK(strcmp(sr_mem_pressure_name(SR_MEM_WARN), "WARN") == 0);
    CHECK(strcmp(sr_mem_pressure_name(SR_MEM_CRITICAL), "CRITICAL") == 0);
}

static void test_window_classifiers(void) {
    const int32_t kDesktop = -2147483623;
    const char *kWallPath = "/System/Library/CoreServices/WallpaperAgent.app/Contents/MacOS/WallpaperAgent";
    const char *kAerialPath = "/System/Library/ExtensionKit/Extensions/WallpaperAerialsExtension.appex/Contents/MacOS/WallpaperAerialsExtension";
    const char *kDockPath = "/System/Library/CoreServices/Dock.app/Contents/MacOS/Dock";
    const char *kLwPath = "/System/Library/CoreServices/loginwindow.app/Contents/MacOS/loginwindow";

    /* English owner names and locale-independent paths */
    CHECK(sr_window_is_wallpaper_candidate("WallpaperAgent", kWallPath, kDesktop - 2, kDesktop, 3048, 2032, 200) == true);
    CHECK(sr_window_is_wallpaper_candidate("WallpaperAerialsExtension", kAerialPath, kDesktop, kDesktop, 1524, 1016, 200) == true);
    CHECK(sr_window_is_wallpaper_candidate("Dock", kDockPath, kDesktop, kDesktop, 1524, 1016, 200) == true);
    /* Localized Simplified Chinese owner names (zh-Hans) with or without path */
    CHECK(sr_window_is_wallpaper_candidate("\xe5\xa2\x99\xe7\xba\xb8", NULL, kDesktop - 2, kDesktop, 1524, 1016, 200) == true);
    CHECK(sr_window_is_wallpaper_candidate("\xe7\xa8\x8b\xe5\xba\x8f\xe5\x9d\x9e", NULL, kDesktop, kDesktop, 1524, 1016, 200) == true);
    /* Arbitrary locale owner name with locale-independent proc_pidpath */
    CHECK(sr_window_is_wallpaper_candidate("LocalizedName", kWallPath, kDesktop - 2, kDesktop, 1524, 1016, 200) == true);
    CHECK(sr_window_is_wallpaper_candidate("LocalizedName", kDockPath, kDesktop, kDesktop, 1524, 1016, 200) == true);
    /* Reject normal app windows, tiny windows, or higher layers */
    CHECK(sr_window_is_wallpaper_candidate("WallpaperAgent", kWallPath, 0, kDesktop, 3048, 2032, 200) == false);
    CHECK(sr_window_is_wallpaper_candidate("WallpaperAgent", kWallPath, kDesktop, kDesktop, 100, 100, 200) == false);
    CHECK(sr_window_is_wallpaper_candidate("Safari", "/Applications/Safari.app/Contents/MacOS/Safari", kDesktop, kDesktop, 3048, 2032, 200) == false);
    CHECK(sr_window_is_wallpaper_candidate(NULL, NULL, kDesktop, kDesktop, 3048, 2032, 200) == false);

    /* Login overlay detector (English + path-based) */
    CHECK(sr_window_is_login_overlay("loginwindow", kLwPath, 1000, 1524, 1016, 1524, 1016) == true);
    CHECK(sr_window_is_login_overlay("LocalizedLogin", kLwPath, 1000, 1200, 800, 1524, 1016) == true);
    /* Small loginwindow status window or layer 0 should not block */
    CHECK(sr_window_is_login_overlay("loginwindow", kLwPath, 1000, 300, 40, 1524, 1016) == false);
    CHECK(sr_window_is_login_overlay("loginwindow", kLwPath, 0, 1524, 1016, 1524, 1016) == false);
    CHECK(sr_window_is_login_overlay("Finder", "/System/Library/CoreServices/Finder.app/Contents/MacOS/Finder", 1000, 1524, 1016, 1524, 1016) == false);

    /* Main GUI app window candidate */
    CHECK(sr_window_is_app_main_candidate(0, 800, 600, true, 100) == true);
    CHECK(sr_window_is_app_main_candidate(0, 100, 100, true, 100) == true);
    CHECK(sr_window_is_app_main_candidate(0, 99, 100, true, 100) == false);
    CHECK(sr_window_is_app_main_candidate(3, 800, 600, true, 100) == false);
    CHECK(sr_window_is_app_main_candidate(0, 800, 600, false, 100) == false);
}

static void test_gate0_wallpaper_first_barrier(void) {
    SrConfig cfg = sr_config_default();
    SrGate0State st;
    sr_gate0_init(&st);

    /* t=0: nothing ready -> WAIT */
    SrGate0Sample s = {false, false, false, true};
    CHECK(sr_gate0_step(&st, 0, &s, &cfg) == SR_GATE0_WAIT);

    /* t=1000: Dock ready, wallpaper ready, BUT login overlay still present -> WAIT */
    s.dock_ready = true;
    s.wallpaper_window_onscreen = true;
    s.login_transition_overlay_present = true;
    CHECK(sr_gate0_step(&st, 1000, &s, &cfg) == SR_GATE0_WAIT);
    CHECK(st.core_ready_seen == false);

    /* t=1500: overlay clears, Finder not yet ready -> starts core_ready timer */
    s.login_transition_overlay_present = false;
    s.finder_ready = false;
    CHECK(sr_gate0_step(&st, 1500, &s, &cfg) == SR_GATE0_WAIT);
    CHECK(st.core_ready_seen == true);
    CHECK(st.core_ready_ms == 1500);

    /* t=2000: overlay flashes back -> resets core_ready timer */
    s.login_transition_overlay_present = true;
    CHECK(sr_gate0_step(&st, 2000, &s, &cfg) == SR_GATE0_WAIT);
    CHECK(st.core_ready_seen == false);

    /* t=2200: overlay clears again; t=2400 Finder becomes ready -> immediate READY */
    s.login_transition_overlay_present = false;
    CHECK(sr_gate0_step(&st, 2200, &s, &cfg) == SR_GATE0_WAIT);
    s.finder_ready = true;
    CHECK(sr_gate0_step(&st, 2400, &s, &cfg) == SR_GATE0_READY);

    /* Separate run: Finder never ready -> passes after finder_grace_ms (3000 ms) */
    sr_gate0_init(&st);
    SrGate0Sample noFinder = {true, true, false, false};
    CHECK(sr_gate0_step(&st, 1000, &noFinder, &cfg) == SR_GATE0_WAIT);
    CHECK(sr_gate0_step(&st, 3999, &noFinder, &cfg) == SR_GATE0_WAIT);
    CHECK(sr_gate0_step(&st, 4000, &noFinder, &cfg) == SR_GATE0_READY);

    /* Separate run: wallpaper never appears -> safety cap TIMEOUT at 15000 ms */
    sr_gate0_init(&st);
    SrGate0Sample noWall = {false, true, true, false};
    CHECK(sr_gate0_step(&st, 500, &noWall, &cfg) == SR_GATE0_WAIT);
    CHECK(sr_gate0_step(&st, 15499, &noWall, &cfg) == SR_GATE0_WAIT);
    CHECK(sr_gate0_step(&st, 15500, &noWall, &cfg) == SR_GATE0_TIMEOUT);
}

static void test_app_step_normal_serial_flow(void) {
    SrConfig cfg = sr_config_default();
    SrAppState st;
    sr_app_state_init(&st);

    SrAppSample s = {true, false, false, false, 0};
    CHECK(sr_app_step(&st, 1000, &s, &cfg) == SR_APP_WAIT_LAUNCH);

    /* Finished launching, no window yet */
    s.finished_launching = true;
    CHECK(sr_app_step(&st, 1500, &s, &cfg) == SR_APP_WAIT_WINDOW);

    /* Window appears, CPU still high (80%) */
    s.has_visible_window = true;
    s.cpu_sample_valid = true;
    s.tree_cpu_pct = 80u;
    CHECK(sr_app_step(&st, 2000, &s, &cfg) == SR_APP_WAIT_SETTLE);
    CHECK(st.window_seen == true);
    CHECK(st.calm_active == false);

    /* CPU settles to 18% at t=3000; needs 1500 ms hold -> t=4500 */
    s.tree_cpu_pct = 18u;
    CHECK(sr_app_step(&st, 3000, &s, &cfg) == SR_APP_WAIT_SETTLE);
    CHECK(st.calm_active == true);
    CHECK(sr_app_step(&st, 4499, &s, &cfg) == SR_APP_WAIT_SETTLE);
    CHECK(sr_app_step(&st, 4500, &s, &cfg) == SR_APP_DONE_READY);
}

static void test_app_step_electron_cpu_spike_resets_calm(void) {
    SrConfig cfg = sr_config_default();
    SrAppState st;
    sr_app_state_init(&st);

    /* Electron/Chrome: finished_launching + window quickly, then renderer spikes CPU */
    SrAppSample s = {true, true, true, false, 0};
    /* First sample has cpu_sample_valid == false: must NOT start calm timer */
    CHECK(sr_app_step(&st, 1000, &s, &cfg) == SR_APP_WAIT_SETTLE);
    CHECK(st.calm_active == false);

    /* Brief lull at t=1250 -> calm starts */
    s.cpu_sample_valid = true;
    s.tree_cpu_pct = 20u;
    CHECK(sr_app_step(&st, 1250, &s, &cfg) == SR_APP_WAIT_SETTLE);
    CHECK(st.calm_active == true);

    /* At t=2250 (1000 ms calm < 1500 ms), Helper/Renderer wakes up -> 115% CPU -> RESET! */
    s.tree_cpu_pct = 115u;
    CHECK(sr_app_step(&st, 2250, &s, &cfg) == SR_APP_WAIT_SETTLE);
    CHECK(st.calm_active == false);

    /* Heavy work finishes at t=6000 -> calm starts fresh */
    s.tree_cpu_pct = 35u; /* exact threshold counts as calm */
    CHECK(sr_app_step(&st, 6000, &s, &cfg) == SR_APP_WAIT_SETTLE);
    CHECK(st.calm_active == true);
    CHECK(sr_app_step(&st, 7499, &s, &cfg) == SR_APP_WAIT_SETTLE);
    CHECK(sr_app_step(&st, 7500, &s, &cfg) == SR_APP_DONE_READY);
}

static void test_app_step_exit_and_single_app_timeouts(void) {
    SrConfig cfg = sr_config_default();
    SrAppState st;

    /* Early crash / quit */
    sr_app_state_init(&st);
    SrAppSample dead = {false, false, false, false, 0};
    CHECK(sr_app_step(&st, 100, &dead, &cfg) == SR_APP_DONE_EXITED);
    CHECK(sr_app_result_is_done(SR_APP_DONE_EXITED) == true);

    /* Background/menu-bar-only app never creates a layer-0 window -> times out at 20000 ms */
    sr_app_state_init(&st);
    SrAppSample noWin = {true, true, false, true, 2u};
    CHECK(sr_app_step(&st, 1000, &noWin, &cfg) == SR_APP_WAIT_WINDOW);
    CHECK(sr_app_step(&st, 20999, &noWin, &cfg) == SR_APP_WAIT_WINDOW);
    CHECK(sr_app_step(&st, 21000, &noWin, &cfg) == SR_APP_DONE_WINDOW_TIMEOUT);

    /* Window appears, but shader compile stays 220% CPU -> hard settle cap at 25000 ms */
    sr_app_state_init(&st);
    SrAppSample busy = {true, true, true, true, 220u};
    CHECK(sr_app_step(&st, 1000, &busy, &cfg) == SR_APP_WAIT_SETTLE);
    CHECK(sr_app_step(&st, 25999, &busy, &cfg) == SR_APP_WAIT_SETTLE);
    CHECK(sr_app_step(&st, 26000, &busy, &cfg) == SR_APP_DONE_SETTLE_CAP);
}

static void test_excluded_bundles_and_mru_queue_cap_6(void) {
    const char *extra[] = {"com.heavy.ExcludedGame"};
    CHECK(sr_is_excluded_bundle(NULL, extra, 1) == true);
    CHECK(sr_is_excluded_bundle("", extra, 1) == true);
    CHECK(sr_is_excluded_bundle("com.apple.loginwindow", extra, 1) == true);
    CHECK(sr_is_excluded_bundle("com.apple.dock", extra, 1) == true);
    CHECK(sr_is_excluded_bundle("com.apple.finder", extra, 1) == true);
    CHECK(sr_is_excluded_bundle("com.apple.WallpaperAgent", extra, 1) == true);
    CHECK(sr_is_excluded_bundle("com.apple.wallpaper.extension.aerials", extra, 1) == true);
    CHECK(sr_is_excluded_bundle("org.unixnu.session-restorer", extra, 1) == true);
    CHECK(sr_is_excluded_bundle("com.heavy.ExcludedGame", extra, 1) == true);
    CHECK(sr_is_excluded_bundle("com.apple.Safari", extra, 1) == false);
    CHECK(sr_is_excluded_bundle("com.microsoft.VSCode", extra, 1) == false);

    SrMruList mru;
    sr_mru_init(&mru);
    /* Touch 9 apps in order so App9 is most recent (index 0) and App1 is oldest */
    sr_mru_touch(&mru, "com.example.App1", "/Applications/App1.app", 10);
    sr_mru_touch(&mru, "com.example.App2", "/Applications/App2.app", 20);
    sr_mru_touch(&mru, "com.example.App3", "/Applications/App3.app", 30);
    sr_mru_touch(&mru, "com.heavy.ExcludedGame", "/Applications/Game.app", 35);
    sr_mru_touch(&mru, "com.example.App4", "/Applications/App4.app", 40);
    sr_mru_touch(&mru, "com.example.App5", "/Applications/App5.app", 50);
    sr_mru_touch(&mru, "com.example.App6", "/Applications/App6.app", 60);
    sr_mru_touch(&mru, "com.example.App7", "/Applications/App7.app", 70);
    sr_mru_touch(&mru, "com.example.App8", "/Applications/App8.app", 80);
    /* Re-activate App2 -> moves to MRU front without duplicating */
    sr_mru_touch(&mru, "com.example.App2", "", 90);
    CHECK(mru.count == 9u);
    CHECK(strcmp(mru.items[0].bundle_id, "com.example.App2") == 0);
    CHECK(strcmp(mru.items[0].app_path, "/Applications/App2.app") == 0); /* preserved path */
    CHECK(strcmp(mru.items[1].bundle_id, "com.example.App8") == 0);

    /* Remove App6 explicitly */
    CHECK(sr_mru_remove(&mru, "com.example.App6") == true);
    CHECK(sr_mru_remove(&mru, "com.example.DoesNotExist") == false);
    CHECK(mru.count == 8u);

    /* Suppose App7 is already running; build queue capped at 6 */
    const char *running[] = {"com.example.App7"};
    SrAppEntry queue[SR_MAX_ENTRIES];
    size_t qn = sr_build_restore_queue(&mru, running, 1, extra, 1, 6u, queue, SR_MAX_ENTRIES);
    /* Eligible in order: App2, App8, (App7 running -> skip), App5, App4, (Game excluded -> skip), App3, App1 -> 6 apps */
    CHECK(qn == 6u);
    CHECK(strcmp(queue[0].bundle_id, "com.example.App2") == 0);
    CHECK(strcmp(queue[1].bundle_id, "com.example.App8") == 0);
    CHECK(strcmp(queue[2].bundle_id, "com.example.App5") == 0);
    CHECK(strcmp(queue[3].bundle_id, "com.example.App4") == 0);
    CHECK(strcmp(queue[4].bundle_id, "com.example.App3") == 0);
    CHECK(strcmp(queue[5].bundle_id, "com.example.App1") == 0);

    /* Smaller cap = 3 */
    size_t q3 = sr_build_restore_queue(&mru, running, 1, extra, 1, 3u, queue, SR_MAX_ENTRIES);
    CHECK(q3 == 3u);
    CHECK(strcmp(queue[2].bundle_id, "com.example.App5") == 0);
}

static void test_pending_removals_preserve_workspace_on_shutdown(void) {
    SrConfig cfg = sr_config_default();
    SrMruList mru;
    SrPendingRemovals pending;
    sr_mru_init(&mru);
    sr_pending_init(&pending);

    sr_mru_touch(&mru, "com.example.A", "/Applications/A.app", 1);
    sr_mru_touch(&mru, "com.example.B", "/Applications/B.app", 2);
    sr_mru_touch(&mru, "com.example.C", "/Applications/C.app", 3);

    /* Case 1: Normal user quit of single app A -> stays for < 8000 ms, removed at 8000 ms */
    sr_pending_add(&pending, "com.example.A", 10000);
    CHECK(pending.burst_count == 1u);
    CHECK(sr_pending_flush_due(&pending, &mru, 17999, &cfg, false) == false);
    CHECK(mru.count == 3u);
    CHECK(sr_pending_flush_due(&pending, &mru, 18000, &cfg, false) == true);
    CHECK(mru.count == 2u);
    CHECK(sr_mru_find(&mru, "com.example.A") < 0);

    /* Case 2: Re-add A, then user quits B and quickly re-opens B -> cancel preserves B */
    sr_mru_touch(&mru, "com.example.A", "/Applications/A.app", 4);
    sr_pending_add(&pending, "com.example.B", 20000);
    sr_pending_cancel(&pending, "com.example.B");
    CHECK(sr_pending_flush_due(&pending, &mru, 35000, &cfg, false) == false);
    CHECK(mru.count == 3u);

    /* Case 3: macOS Restart / Logout burst: loginwindow quits A, B, C within 1 second */
    sr_pending_add(&pending, "com.example.A", 50000);
    sr_pending_add(&pending, "com.example.B", 50400);
    sr_pending_add(&pending, "com.example.C", 50900);
    CHECK(pending.burst_count == 3u);

    /* At +10s (past normal 8s grace, inside 20s burst grace), nothing is wiped yet */
    CHECK(sr_pending_flush_due(&pending, &mru, 60000, &cfg, false) == false);
    CHECK(mru.count == 3u);

    /* WillPowerOff / SIGTERM arrives -> discards all pending removals, preserving A, B, C! */
    CHECK(sr_pending_flush_due(&pending, &mru, 61000, &cfg, true) == false);
    CHECK(pending.count == 0u);
    CHECK(mru.count == 3u);
    CHECK(sr_mru_find(&mru, "com.example.A") >= 0);
    CHECK(sr_mru_find(&mru, "com.example.B") >= 0);
    CHECK(sr_mru_find(&mru, "com.example.C") >= 0);
}

static void test_lightweight_first_dynamic_routing(void) {
    SrConfig cfg = sr_config_default();

    /* Static hints */
    CHECK(sr_builtin_static_hint("com.apple.Terminal", "/System/Applications/Utilities/Terminal.app", false) == SR_HINT_LIGHT);
    CHECK(sr_builtin_static_hint("com.apple.Safari", "/Applications/Safari.app", false) == SR_HINT_MEDIUM);
    CHECK(sr_builtin_static_hint("com.kingsoft.wpsoffice.mac", "/Applications/wpsoffice.app", false) == SR_HINT_HEAVY);
    CHECK(sr_builtin_static_hint("com.example.CustomElectron", "/Applications/MyApp.app", true) == SR_HINT_HEAVY);

    /* Representative multi-app workspace in MRU order (oldest touched first so #1 is Maps) */
    SrMruList mru;
    sr_mru_init(&mru);
    sr_mru_append_if_missing(&mru, "com.apple.Maps", "/System/Applications/Maps.app", 100);
    sr_mru_append_if_missing(&mru, "com.apple.Safari", "/Applications/Safari.app", 99);
    sr_mru_append_if_missing(&mru, "com.kingsoft.wpsoffice.mac", "/Applications/wpsoffice.app", 98);
    sr_mru_append_if_missing(&mru, "com.apple.systempreferences", "/System/Applications/System Settings.app", 97);
    sr_mru_append_if_missing(&mru, "com.apple.Terminal", "/System/Applications/Utilities/Terminal.app", 96);
    sr_mru_append_if_missing(&mru, "com.apple.ActivityMonitor", "/System/Applications/Utilities/Activity Monitor.app", 95);
    /* #7 and #8 are light but outside top-6 MRU -> must NOT displace active top-6 apps */
    sr_mru_append_if_missing(&mru, "com.apple.Notes", "/System/Applications/Notes.app", 10);
    sr_mru_append_if_missing(&mru, "com.apple.TextEdit", "/System/Applications/TextEdit.app", 9);

    /* Feed representative measured settle times into EMA telemetry */
    sr_mru_update_telemetry(&mru, "com.apple.Maps", 13015u, 180u, 1u, SR_HINT_MEDIUM);
    sr_mru_update_telemetry(&mru, "com.apple.Safari", 11818u, 220u, 1u, SR_HINT_MEDIUM);
    sr_mru_update_telemetry(&mru, "com.kingsoft.wpsoffice.mac", 26815u, 420u, 2u, SR_HINT_HEAVY);
    sr_mru_update_telemetry(&mru, "com.apple.systempreferences", 12613u, 150u, 2u, SR_HINT_MEDIUM);
    sr_mru_update_telemetry(&mru, "com.apple.Terminal", 8606u, 45u, 1u, SR_HINT_LIGHT);
    sr_mru_update_telemetry(&mru, "com.apple.ActivityMonitor", 8126u, 65u, 1u, SR_HINT_LIGHT);

    /* Touching an existing entry preserves its telemetry */
    sr_mru_touch(&mru, "com.apple.Maps", "", 101);
    CHECK(mru.items[0].avg_settle_ms == 13015u);
    CHECK(mru.items[0].last_rss_mb == 180u);

    /* EMA update check: (8606 * 2 + 5606) / 3 = 7606 */
    sr_mru_update_telemetry(&mru, "com.apple.Terminal", 5606u, 40u, 1u, SR_HINT_LIGHT);
    int tidx = sr_mru_find(&mru, "com.apple.Terminal");
    CHECK(tidx >= 0 && mru.items[tidx].avg_settle_ms == 7606u);

    /* Build lightweight-first routed queue (cap=6) */
    SrRoutedItem routed[SR_MAX_ENTRIES];
    size_t n = sr_build_routed_queue(&mru, NULL, 0, NULL, 0, &cfg, NULL, routed, SR_MAX_ENTRIES);
    CHECK(n == 6u);
    /* Tier 1 (LIGHT, preserving MRU tie-break): Terminal (#5) then ActivityMonitor (#6) */
    CHECK(strcmp(routed[0].entry.bundle_id, "com.apple.Terminal") == 0);
    CHECK(routed[0].tier == SR_TIER_LIGHT);
    CHECK(strcmp(routed[1].entry.bundle_id, "com.apple.ActivityMonitor") == 0);
    CHECK(routed[1].tier == SR_TIER_LIGHT);
    /* Tier 2 (MEDIUM, preserving MRU tie-break): Maps (#1), Safari (#2), SystemSettings (#4) */
    CHECK(strcmp(routed[2].entry.bundle_id, "com.apple.Maps") == 0);
    CHECK(routed[2].tier == SR_TIER_MEDIUM);
    CHECK(strcmp(routed[3].entry.bundle_id, "com.apple.Safari") == 0);
    CHECK(routed[3].tier == SR_TIER_MEDIUM);
    CHECK(strcmp(routed[4].entry.bundle_id, "com.apple.systempreferences") == 0);
    CHECK(routed[4].tier == SR_TIER_MEDIUM);
    /* Tier 3 (HEAVY): WPS Office (#3) routed last! */
    CHECK(strcmp(routed[5].entry.bundle_id, "com.kingsoft.wpsoffice.mac") == 0);
    CHECK(routed[5].tier == SR_TIER_HEAVY);

    /* Dynamic demotion: if a light-hinted app turns heavy (500 MB or 5 child pids), it moves to HEAVY */
    SrAppEntry mutant;
    memset(&mutant, 0, sizeof(mutant));
    sr_copy_str(mutant.bundle_id, sizeof(mutant.bundle_id), "com.apple.Terminal");
    mutant.static_hint = SR_HINT_LIGHT;
    mutant.last_rss_mb = 500u;
    mutant.last_tree_pids = 1u;
    CHECK(sr_classify_app_tier(&mutant, &cfg, NULL) == SR_TIER_HEAVY);

    mutant.last_rss_mb = 60u;
    mutant.last_tree_pids = 5u;
    CHECK(sr_classify_app_tier(&mutant, &cfg, NULL) == SR_TIER_HEAVY);

    /* PinnedApps override always routes first even if heavy */
    const char *pinned[] = {"com.kingsoft.wpsoffice.mac"};
    SrRoutingPolicy pol;
    memset(&pol, 0, sizeof(pol));
    pol.pinned_bundles = pinned;
    pol.pinned_count = 1u;
    size_t np = sr_build_routed_queue(&mru, NULL, 0, NULL, 0, &cfg, &pol, routed, SR_MAX_ENTRIES);
    CHECK(np == 6u);
    CHECK(strcmp(routed[0].entry.bundle_id, "com.kingsoft.wpsoffice.mac") == 0);
    CHECK(routed[0].tier == SR_TIER_PINNED);
    CHECK(strcmp(routed[1].entry.bundle_id, "com.apple.Terminal") == 0);
    CHECK(routed[1].tier == SR_TIER_LIGHT);

    /* SR_ROUTE_MRU_ONLY keeps strict MRU order (Maps #1, Safari #2, WPS #3...) */
    SrConfig mruCfg = cfg;
    mruCfg.routing_mode = SR_ROUTE_MRU_ONLY;
    size_t nm = sr_build_routed_queue(&mru, NULL, 0, NULL, 0, &mruCfg, NULL, routed, SR_MAX_ENTRIES);
    CHECK(nm == 6u);
    CHECK(strcmp(routed[0].entry.bundle_id, "com.apple.Maps") == 0);
    CHECK(strcmp(routed[1].entry.bundle_id, "com.apple.Safari") == 0);
    CHECK(strcmp(routed[2].entry.bundle_id, "com.kingsoft.wpsoffice.mac") == 0);
}

int main(void) {
    test_default_config_and_sanitize();
    test_mem_pressure_bitmask_mapping();
    test_window_classifiers();
    test_gate0_wallpaper_first_barrier();
    test_app_step_normal_serial_flow();
    test_app_step_electron_cpu_spike_resets_calm();
    test_app_step_exit_and_single_app_timeouts();
    test_excluded_bundles_and_mru_queue_cap_6();
    test_pending_removals_preserve_workspace_on_shutdown();
    test_lightweight_first_dynamic_routing();

    if (g_failures != 0) {
        fprintf(stderr, "session_restore_core_host: %d failure(s) out of %d checks\n",
                g_failures, g_checks);
        return 1;
    }
    printf("session_restore_core_host: PASS (%d/%d checks)\n", g_checks, g_checks);
    return 0;
}
