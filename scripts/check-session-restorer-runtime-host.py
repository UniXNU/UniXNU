#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Build and verify the macOS session-restorer NGPUADD2 addon, trust hashes, and host behavior."""
from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import plistlib
import signal
import struct
import subprocess
import sys
import tempfile
import time
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


TRACKPAD_GESTURE_HOST_TEST_C = r'''/* SPDX-License-Identifier: BSD-2-Clause-Patent */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "SessionRestoreCore.h"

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

static SrTrackpadGestureInput make_base_input(void) {
    SrTrackpadGestureInput in;
    memset(&in, 0, sizeof(in));
    in.trigger = SR_TG_TRIGGER_POST_GATE0;
    in.self_heal_enabled = true;
    in.dock_pid = 412;
    in.dock_start_sec = 1000;
    in.byhost_plist_mtime_sec = 0;
    in.mt_plist_mtime_sec = 0;
    in.current_session_key = "BOOT-A:lw=120:990";
    in.last_reset_session_key = "";
    in.last_reset_dock_pid = 0;
    return in;
}

static void set_all_prefs(SrTrackpadGesturePrefs *p, int32_t v3, int32_t v4) {
    p->byhost_3f = (SrPrefInt){true, v3};
    p->byhost_4f = (SrPrefInt){true, v4};
    p->mt_3f = (SrPrefInt){true, v3};
    p->mt_4f = (SrPrefInt){true, v4};
    p->bt_3f = (SrPrefInt){true, v3};
    p->bt_4f = (SrPrefInt){true, v4};
}

static void test_defaults_names_and_null_safety(void) {
    SrConfig cfg = sr_config_default();
    CHECK(cfg.trackpad_gesture_self_heal == true);

    CHECK(strcmp(sr_trackpad_trigger_name(SR_TG_TRIGGER_POST_GATE0), "post-gate0") == 0);
    CHECK(strcmp(sr_trackpad_trigger_name(SR_TG_TRIGGER_NOTIFICATION), "notification") == 0);
    CHECK(strcmp(sr_trackpad_trigger_name(SR_TG_TRIGGER_MANUAL_REPAIR), "manual-repair") == 0);
    CHECK(strcmp(sr_trackpad_trigger_name((SrTrackpadTrigger)99), "unknown") == 0);

    CHECK(strcmp(sr_trackpad_reset_reason_name(SR_TG_REASON_NONE), "NONE") == 0);
    CHECK(strcmp(sr_trackpad_reset_reason_name(SR_TG_REASON_DISABLED_BY_CONFIG), "DISABLED_BY_CONFIG") == 0);
    CHECK(strcmp(sr_trackpad_reset_reason_name(SR_TG_REASON_USER_DISABLED_SWIPE), "USER_DISABLED_SWIPE") == 0);
    CHECK(strcmp(sr_trackpad_reset_reason_name(SR_TG_REASON_DOCK_NOT_RUNNING), "DOCK_NOT_RUNNING") == 0);
    CHECK(strcmp(sr_trackpad_reset_reason_name(SR_TG_REASON_GUARD_SESSION), "GUARD_SESSION") == 0);
    CHECK(strcmp(sr_trackpad_reset_reason_name(SR_TG_REASON_GUARD_DOCK_PID), "GUARD_DOCK_PID") == 0);
    CHECK(strcmp(sr_trackpad_reset_reason_name(SR_TG_REASON_RESET_SEEDED_PREFS), "RESET_SEEDED_PREFS") == 0);
    CHECK(strcmp(sr_trackpad_reset_reason_name(SR_TG_REASON_RESET_PREFS_NEWER), "RESET_PREFS_NEWER") == 0);
    CHECK(strcmp(sr_trackpad_reset_reason_name(SR_TG_REASON_RESET_MANUAL), "RESET_MANUAL") == 0);
    CHECK(strcmp(sr_trackpad_reset_reason_name((SrTrackpadResetReason)99), "UNKNOWN") == 0);

    SrTrackpadGesturePlan null_plan = sr_trackpad_gesture_plan(NULL);
    CHECK(null_plan.seed_any == false);
    CHECK(null_plan.reset_dock == false);
    CHECK(null_plan.reason == SR_TG_REASON_NONE);
}

static void test_fresh_data_reset_boot_seeds_and_resets_once(void) {
    SrTrackpadGestureInput in = make_base_input();
    SrTrackpadGesturePlan plan = sr_trackpad_gesture_plan(&in);

    CHECK(plan.seed_byhost_3f == true);
    CHECK(plan.seed_byhost_4f == true);
    CHECK(plan.seed_mt_3f == true);
    CHECK(plan.seed_mt_4f == true);
    CHECK(plan.seed_bt_3f == true);
    CHECK(plan.seed_bt_4f == true);
    CHECK(plan.seed_any == true);
    CHECK(plan.sync_byhost == true);
    CHECK(plan.sync_mt == true);
    CHECK(plan.sync_bt == true);
    CHECK(plan.effective_3f == SR_TRACKPAD_SWIPE_SPACES);
    CHECK(plan.effective_4f == SR_TRACKPAD_SWIPE_SPACES);
    CHECK(plan.spaces_swipe_enabled == true);
    CHECK(plan.post_3f_notification == true);
    CHECK(plan.post_4f_notification == true);
    CHECK(plan.reset_dock == true);
    CHECK(plan.reason == SR_TG_REASON_RESET_SEEDED_PREFS);
}

static void test_healthy_steady_state_is_noop(void) {
    SrTrackpadGestureInput in = make_base_input();
    set_all_prefs(&in.prefs, SR_TRACKPAD_SWIPE_SPACES, SR_TRACKPAD_SWIPE_SPACES);
    in.dock_start_sec = 2000;
    in.byhost_plist_mtime_sec = 1500;
    in.mt_plist_mtime_sec = 1500;

    SrTrackpadGesturePlan plan = sr_trackpad_gesture_plan(&in);
    CHECK(plan.seed_any == false);
    CHECK(plan.sync_byhost == false);
    CHECK(plan.sync_mt == false);
    CHECK(plan.sync_bt == false);
    CHECK(plan.prefs_newer_than_dock == false);
    CHECK(plan.post_3f_notification == false);
    CHECK(plan.post_4f_notification == false);
    CHECK(plan.reset_dock == false);
    CHECK(plan.reason == SR_TG_REASON_NONE);

    /* Same-second mtime boundary must NOT falsely trigger a Dock reset */
    in.byhost_plist_mtime_sec = 2000;
    in.mt_plist_mtime_sec = 2000;
    plan = sr_trackpad_gesture_plan(&in);
    CHECK(plan.prefs_newer_than_dock == false);
    CHECK(plan.reset_dock == false);
    CHECK(plan.reason == SR_TG_REASON_NONE);
}

static void test_never_overwrites_explicit_user_preferences(void) {
    /* User explicitly disabled both 3F and 4F (0), bt_* unset, even with newer plist mtime */
    SrTrackpadGestureInput in = make_base_input();
    in.prefs.byhost_3f = (SrPrefInt){true, SR_TRACKPAD_SWIPE_OFF};
    in.prefs.byhost_4f = (SrPrefInt){true, SR_TRACKPAD_SWIPE_OFF};
    in.prefs.mt_3f = (SrPrefInt){true, SR_TRACKPAD_SWIPE_OFF};
    in.prefs.mt_4f = (SrPrefInt){true, SR_TRACKPAD_SWIPE_OFF};
    in.byhost_plist_mtime_sec = 2500;
    in.mt_plist_mtime_sec = 2500;

    SrTrackpadGesturePlan plan = sr_trackpad_gesture_plan(&in);
    CHECK(plan.seed_byhost_3f == false);
    CHECK(plan.seed_byhost_4f == false);
    CHECK(plan.seed_mt_3f == false);
    CHECK(plan.seed_mt_4f == false);
    CHECK(plan.seed_bt_3f == false);
    CHECK(plan.seed_bt_4f == false);
    CHECK(plan.seed_any == false);
    CHECK(plan.effective_3f == SR_TRACKPAD_SWIPE_OFF);
    CHECK(plan.effective_4f == SR_TRACKPAD_SWIPE_OFF);
    CHECK(plan.spaces_swipe_enabled == false);
    CHECK(plan.post_3f_notification == false);
    CHECK(plan.post_4f_notification == false);
    CHECK(plan.reset_dock == false);
    CHECK(plan.reason == SR_TG_REASON_USER_DISABLED_SWIPE);

    /* User explicitly chose page navigation (1) for both 3F and 4F */
    in = make_base_input();
    set_all_prefs(&in.prefs, SR_TRACKPAD_SWIPE_PAGES, SR_TRACKPAD_SWIPE_PAGES);
    in.byhost_plist_mtime_sec = 2500;
    plan = sr_trackpad_gesture_plan(&in);
    CHECK(plan.seed_any == false);
    CHECK(plan.effective_3f == SR_TRACKPAD_SWIPE_PAGES);
    CHECK(plan.effective_4f == SR_TRACKPAD_SWIPE_PAGES);
    CHECK(plan.spaces_swipe_enabled == false);
    CHECK(plan.reset_dock == false);
    CHECK(plan.reason == SR_TG_REASON_USER_DISABLED_SWIPE);

    /* User disabled 3F (0) but enabled 4F Spaces (2) with missing mt_4f / bt_4f */
    in = make_base_input();
    in.prefs.byhost_3f = (SrPrefInt){true, SR_TRACKPAD_SWIPE_OFF};
    in.prefs.mt_3f = (SrPrefInt){true, SR_TRACKPAD_SWIPE_OFF};
    in.prefs.byhost_4f = (SrPrefInt){true, SR_TRACKPAD_SWIPE_SPACES};
    plan = sr_trackpad_gesture_plan(&in);
    CHECK(plan.seed_byhost_3f == false);
    CHECK(plan.seed_mt_3f == false);
    CHECK(plan.seed_bt_3f == false);
    CHECK(plan.seed_byhost_4f == false);
    CHECK(plan.seed_mt_4f == true);
    CHECK(plan.seed_bt_4f == true);
    CHECK(plan.effective_3f == SR_TRACKPAD_SWIPE_OFF);
    CHECK(plan.effective_4f == SR_TRACKPAD_SWIPE_SPACES);
    CHECK(plan.spaces_swipe_enabled == true);
    CHECK(plan.post_3f_notification == false);
    CHECK(plan.post_4f_notification == true);
    CHECK(plan.reset_dock == true);
    CHECK(plan.reason == SR_TG_REASON_RESET_SEEDED_PREFS);

    /* Explicit mt_3f=0 with byhost_3f unset must still respect user's 0 */
    in = make_base_input();
    in.prefs.mt_3f = (SrPrefInt){true, SR_TRACKPAD_SWIPE_OFF};
    in.prefs.mt_4f = (SrPrefInt){true, SR_TRACKPAD_SWIPE_OFF};
    plan = sr_trackpad_gesture_plan(&in);
    CHECK(plan.seed_any == false);
    CHECK(plan.spaces_swipe_enabled == false);
    CHECK(plan.reset_dock == false);
    CHECK(plan.reason == SR_TG_REASON_USER_DISABLED_SWIPE);

    /* Mixed explicit byhost_3f=2 and mt_3f=0 must NEVER overwrite mt_3f=0 */
    in = make_base_input();
    in.prefs.byhost_3f = (SrPrefInt){true, SR_TRACKPAD_SWIPE_SPACES};
    in.prefs.mt_3f = (SrPrefInt){true, SR_TRACKPAD_SWIPE_OFF};
    in.prefs.byhost_4f = (SrPrefInt){true, SR_TRACKPAD_SWIPE_OFF};
    plan = sr_trackpad_gesture_plan(&in);
    CHECK(plan.seed_byhost_3f == false);
    CHECK(plan.seed_mt_3f == false);
    CHECK(plan.seed_bt_3f == true);
    CHECK(plan.seed_byhost_4f == false);
    CHECK(plan.seed_mt_4f == false);
    CHECK(plan.seed_bt_4f == false);
}

static void test_dock_older_than_prefs_triggers_reset(void) {
    /* Case A: ByHost .GlobalPreferences newer than Dock start */
    SrTrackpadGestureInput in = make_base_input();
    set_all_prefs(&in.prefs, SR_TRACKPAD_SWIPE_SPACES, SR_TRACKPAD_SWIPE_SPACES);
    in.dock_start_sec = 1000;
    in.byhost_plist_mtime_sec = 1005;
    in.mt_plist_mtime_sec = 900;

    SrTrackpadGesturePlan plan = sr_trackpad_gesture_plan(&in);
    CHECK(plan.seed_any == false);
    CHECK(plan.prefs_newer_than_dock == true);
    CHECK(plan.post_3f_notification == true);
    CHECK(plan.post_4f_notification == true);
    CHECK(plan.reset_dock == true);
    CHECK(plan.reason == SR_TG_REASON_RESET_PREFS_NEWER);

    /* Case B: AppleMultitouchTrackpad plist newer than Dock start */
    in.byhost_plist_mtime_sec = 900;
    in.mt_plist_mtime_sec = 1002;
    plan = sr_trackpad_gesture_plan(&in);
    CHECK(plan.prefs_newer_than_dock == true);
    CHECK(plan.reset_dock == true);
    CHECK(plan.reason == SR_TG_REASON_RESET_PREFS_NEWER);

    /* Case C: Unknown dock_start_sec (0) must NOT falsely trigger prefs_newer_than_dock */
    in.dock_start_sec = 0;
    plan = sr_trackpad_gesture_plan(&in);
    CHECK(plan.prefs_newer_than_dock == false);
    CHECK(plan.reset_dock == false);
    CHECK(plan.reason == SR_TG_REASON_NONE);

    /* Case D: Dock not running when seeding -> still seeds & notifies, no SIGTERM */
    in = make_base_input();
    in.dock_pid = 0;
    in.dock_start_sec = 0;
    plan = sr_trackpad_gesture_plan(&in);
    CHECK(plan.seed_any == true);
    CHECK(plan.post_3f_notification == true);
    CHECK(plan.post_4f_notification == true);
    CHECK(plan.reset_dock == false);
    CHECK(plan.reason == SR_TG_REASON_DOCK_NOT_RUNNING);
}

static void test_anti_loop_guards(void) {
    /* Already reset in this login session -> blocked EVEN IF Dock respawned with a new PID */
    SrTrackpadGestureInput in = make_base_input();
    set_all_prefs(&in.prefs, SR_TRACKPAD_SWIPE_SPACES, SR_TRACKPAD_SWIPE_SPACES);
    in.dock_pid = 600;
    in.dock_start_sec = 1000;
    in.byhost_plist_mtime_sec = 2000;
    in.current_session_key = "BOOT-A:lw=120:990";
    in.last_reset_session_key = "BOOT-A:lw=120:990";
    in.last_reset_dock_pid = 412;

    SrTrackpadGesturePlan plan = sr_trackpad_gesture_plan(&in);
    CHECK(plan.guard_blocked_session == true);
    CHECK(plan.guard_blocked_dock_pid == false);
    CHECK(plan.reset_dock == false);
    CHECK(plan.post_3f_notification == false);
    CHECK(plan.post_4f_notification == false);
    CHECK(plan.reason == SR_TG_REASON_GUARD_SESSION);

    /* Different session key, same Dock PID -> blocked by PID guard */
    in.last_reset_session_key = "BOOT-OLD:lw=99:100";
    in.last_reset_dock_pid = 600;
    plan = sr_trackpad_gesture_plan(&in);
    CHECK(plan.guard_blocked_session == false);
    CHECK(plan.guard_blocked_dock_pid == true);
    CHECK(plan.reset_dock == false);
    CHECK(plan.reason == SR_TG_REASON_GUARD_DOCK_PID);

    /* New session AND new Dock PID -> allowed to self-heal */
    in.current_session_key = "BOOT-B:lw=210:3000";
    in.dock_pid = 750;
    in.dock_start_sec = 3005;
    in.byhost_plist_mtime_sec = 3010;
    plan = sr_trackpad_gesture_plan(&in);
    CHECK(plan.guard_blocked_session == false);
    CHECK(plan.guard_blocked_dock_pid == false);
    CHECK(plan.reset_dock == true);
    CHECK(plan.reason == SR_TG_REASON_RESET_PREFS_NEWER);

    /* Empty session keys must never falsely match */
    in.current_session_key = "";
    in.last_reset_session_key = "";
    in.last_reset_dock_pid = 0;
    plan = sr_trackpad_gesture_plan(&in);
    CHECK(plan.guard_blocked_session == false);
    CHECK(plan.reset_dock == true);
}

static void test_notification_trigger_and_manual_repair(void) {
    /* Notification callback must NEVER re-post notifications (prevents loops) */
    SrTrackpadGestureInput in = make_base_input();
    in.trigger = SR_TG_TRIGGER_NOTIFICATION;
    set_all_prefs(&in.prefs, SR_TRACKPAD_SWIPE_SPACES, SR_TRACKPAD_SWIPE_SPACES);
    in.dock_start_sec = 1000;
    in.byhost_plist_mtime_sec = 1200;

    SrTrackpadGesturePlan plan = sr_trackpad_gesture_plan(&in);
    CHECK(plan.post_3f_notification == false);
    CHECK(plan.post_4f_notification == false);
    CHECK(plan.reset_dock == true);
    CHECK(plan.reason == SR_TG_REASON_RESET_PREFS_NEWER);

    /* Second notification in same session is blocked by anti-loop guard */
    in.last_reset_session_key = in.current_session_key;
    in.last_reset_dock_pid = in.dock_pid;
    plan = sr_trackpad_gesture_plan(&in);
    CHECK(plan.post_3f_notification == false);
    CHECK(plan.post_4f_notification == false);
    CHECK(plan.reset_dock == false);
    CHECK(plan.reason == SR_TG_REASON_GUARD_SESSION);

    /* Config opt-out disables automatic triggers cleanly */
    in = make_base_input();
    in.self_heal_enabled = false;
    plan = sr_trackpad_gesture_plan(&in);
    CHECK(plan.seed_any == false);
    CHECK(plan.post_3f_notification == false);
    CHECK(plan.post_4f_notification == false);
    CHECK(plan.reset_dock == false);
    CHECK(plan.reason == SR_TG_REASON_DISABLED_BY_CONFIG);

    /* Manual --repair-trackpad-gestures works even if auto-heal disabled or guard active,
       while still NEVER overwriting explicit user preferences! */
    in = make_base_input();
    in.trigger = SR_TG_TRIGGER_MANUAL_REPAIR;
    in.self_heal_enabled = false;
    in.prefs.byhost_3f = (SrPrefInt){true, SR_TRACKPAD_SWIPE_OFF};
    in.prefs.byhost_4f = (SrPrefInt){true, SR_TRACKPAD_SWIPE_PAGES};
    in.last_reset_session_key = in.current_session_key;
    in.last_reset_dock_pid = in.dock_pid;
    plan = sr_trackpad_gesture_plan(&in);
    CHECK(plan.seed_any == false);
    CHECK(plan.effective_3f == SR_TRACKPAD_SWIPE_OFF);
    CHECK(plan.effective_4f == SR_TRACKPAD_SWIPE_PAGES);
    CHECK(plan.post_3f_notification == true);
    CHECK(plan.post_4f_notification == true);
    CHECK(plan.reset_dock == true);
    CHECK(plan.reason == SR_TG_REASON_RESET_MANUAL);

    /* Manual repair with Dock not running reports DOCK_NOT_RUNNING cleanly */
    in.dock_pid = 0;
    plan = sr_trackpad_gesture_plan(&in);
    CHECK(plan.reset_dock == false);
    CHECK(plan.reason == SR_TG_REASON_DOCK_NOT_RUNNING);
}

int main(void) {
    test_defaults_names_and_null_safety();
    test_fresh_data_reset_boot_seeds_and_resets_once();
    test_healthy_steady_state_is_noop();
    test_never_overwrites_explicit_user_preferences();
    test_dock_older_than_prefs_triggers_reset();
    test_anti_loop_guards();
    test_notification_trigger_and_manual_repair();

    if (g_failures != 0) {
        fprintf(stderr, "trackpad_gesture_core_host: %d failure(s) out of %d checks\n",
                g_failures, g_checks);
        return 1;
    }
    printf("trackpad_gesture_core_host: PASS (%d/%d checks)\n", g_checks, g_checks);
    return 0;
}
'''


def run(cmd: list[str], *, capture: bool = False) -> subprocess.CompletedProcess[str]:
    print("+", " ".join(cmd))
    return subprocess.run(cmd, check=True, text=True, capture_output=capture)


def unpack_ngpuadd2(addon: Path) -> dict[str, bytes]:
    data = addon.read_bytes()
    assert data[:8] == b"NGPUADD2", data[:8]
    count = struct.unpack_from("<I", data, 8)[0]
    total = struct.unpack_from("<Q", data, 16)[0]
    assert total == len(data), (total, len(data))
    at = 24
    files: dict[str, bytes] = {}
    for _ in range(count):
        nlen, _mode, size, packed = struct.unpack_from("<IIQQ", data, at)
        at += 24
        name = data[at : at + nlen - 1].decode()
        at += (nlen + 7) & ~7
        body = zlib.decompress(data[at : at + packed])
        assert len(body) == size, (name, len(body), size)
        at += (packed + 7) & ~7
        files[name] = body
    assert at == len(data), (at, len(data))
    return files


def main() -> None:
    spec = importlib.util.spec_from_file_location("runtime_builder", ROOT / "scripts/build-boot-runtime.py")
    assert spec and spec.loader
    runtime_builder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runtime_builder)

    with tempfile.TemporaryDirectory(prefix="session-restorer-runtime-") as td:
        work = Path(td)

        # 1. C11 core unit tests under ASan + UBSan
        core_bin = work / "session_restore_core_host"
        run([
            "xcrun", "--sdk", "macosx", "clang",
            "-std=c11", "-O1", "-g",
            "-Wall", "-Wextra", "-Werror",
            "-fsanitize=address,undefined", "-fno-sanitize-recover=all",
            str(ROOT / "scripts/session-restorer/tests/session_restore_core_host.c"),
            "-o", str(core_bin),
        ])
        core_res = run([str(core_bin)], capture=True)
        print(core_res.stdout.strip())

        # 1b. Trackpad horizontal swipe gesture policy C11 unit tests under ASan + UBSan
        tg_src = work / "trackpad_gesture_core_host.c"
        tg_src.write_text(TRACKPAD_GESTURE_HOST_TEST_C, encoding="utf-8")
        tg_bin = work / "trackpad_gesture_core_host"
        run([
            "xcrun", "--sdk", "macosx", "clang",
            "-std=c11", "-O1", "-g",
            "-Wall", "-Wextra", "-Werror",
            "-fsanitize=address,undefined", "-fno-sanitize-recover=all",
            "-I", str(ROOT / "scripts/session-restorer"),
            str(tg_src),
            "-o", str(tg_bin),
        ])
        tg_res = run([str(tg_bin)], capture=True)
        print(tg_res.stdout.strip())

        # 2. End-to-end NGPUADD2 staging via build_session_restorer_runtime + addon_hashes
        base = work / "empty.bin"
        base.write_bytes(b"NGPUADD2" + struct.pack("<IIQ", 0, 0, 24))
        out = work / "out"
        out.mkdir()
        addon, report = runtime_builder.build_session_restorer_runtime(base, work, out, target="macos27")
        assert report["built"] is True and report["target"] == "macos27", report
        assert report["archs"] == "arm64e", report
        assert (out / "session-restorer.json").is_file()

        hashes = runtime_builder.addon_hashes(addon, work / "verify")
        assert hashes == [report["cdhash"]], (hashes, report["cdhash"])

        files = unpack_ngpuadd2(addon)
        assert "bin/unixnu-session-restorer" in files
        assert "Library/LaunchAgents/org.unixnu.session-restorer.plist" in files
        job = plistlib.loads(files["Library/LaunchAgents/org.unixnu.session-restorer.plist"])
        assert job["Label"] == "org.unixnu.session-restorer"
        assert job["LimitLoadToSessionType"] == "Aqua"
        assert job["ProcessType"] == "Interactive"
        assert job["RunAtLoad"] is True
        assert job["ProgramArguments"] == [
            "/private/var/ngpu/bin/unixnu-session-restorer",
            "--manage-tal",
        ]

        # 3. Unsupported targets rejected
        for bad_target in ("ios27", "other"):
            try:
                runtime_builder.build_session_restorer_runtime(base, work, out, target=bad_target)
            except ValueError:
                pass
            else:
                raise AssertionError(f"unsupported target accepted: {bad_target}")

        # 4. Host arm64 builds (-Wl,-no_inits + ASan/UBSan) + CLI / trackpad-gesture / flock / SIGTERM smoke tests
        host_stage = work / "host-stage"
        run([sys.executable, str(ROOT / "scripts/session-restorer/build.py"), str(host_stage), "host"])
        host_bin = host_stage / "bin/unixnu-session-restorer"

        asan_stage = work / "host-asan-stage"
        run([sys.executable, str(ROOT / "scripts/session-restorer/build.py"), str(asan_stage), "host", "--asan"])
        asan_bin = asan_stage / "bin/unixnu-session-restorer"

        cfg_path = work / "config.plist"
        mru_path = work / "mru.plist"
        state_path = work / "state.plist"
        log_path = work / "daemon.log"

        help_res = run([str(host_bin), "--help"], capture=True)
        assert "--repair-trackpad-gestures" in help_res.stdout, help_res.stdout

        run([str(host_bin), "--capture-now", "--config", str(cfg_path),
             "--mru", str(mru_path), "--state", str(state_path), "--log", str(log_path)])
        st = run([str(host_bin), "--status", "--config", str(cfg_path),
                  "--mru", str(mru_path), "--state", str(state_path), "--log", str(log_path)],
                 capture=True)
        assert "trackpad_heal=1" in st.stdout, st.stdout
        assert "trackpad_gestures :" in st.stdout, st.stdout
        assert "trackpad_dock     :" in st.stdout, st.stdout

        session_key = ""
        dock_pid_before = ""
        for line in st.stdout.splitlines():
            if "login_session_key :" in line:
                session_key = line.split("login_session_key :", 1)[1].strip()
            elif "trackpad_dock     :" in line:
                for token in line.split():
                    if token.startswith("dock_pid="):
                        dock_pid_before = token.split("=", 1)[1]
        assert session_key, st.stdout
        assert dock_pid_before, st.stdout

        # --repair-trackpad-gestures --dry-run smoke test (both release -Wl,-no_inits and ASan/UBSan builds;
        # must NEVER signal host Dock or mutate state.plist in dry-run mode)
        repair_log = work / "repair.log"
        for bin_under_test in (host_bin, asan_bin):
            rep = run([
                str(bin_under_test), "--repair-trackpad-gestures", "--dry-run",
                "--config", str(cfg_path), "--mru", str(mru_path),
                "--state", str(state_path), "--log", str(repair_log),
            ], capture=True)
            assert "TRACKPAD_GESTURE_PLAN trigger=manual-repair dry_run=1" in rep.stdout, rep.stdout
            assert "TRACKPAD_GESTURE_REPAIR_DONE dry_run=1" in rep.stdout, rep.stdout
            assert "signaled=0" in rep.stdout and "failed=0" in rep.stdout, rep.stdout
            if dock_pid_before != "0":
                assert "reset_dock=1" in rep.stdout and "reason=RESET_MANUAL" in rep.stdout, rep.stdout
            else:
                assert "reset_dock=0" in rep.stdout and "reason=DOCK_NOT_RUNNING" in rep.stdout, rep.stdout
        assert not state_path.exists(), "dry-run repair must not write state.plist"

        # Seed anti-loop guard in state.plist and verify --status reflects guard_session & auto_reset=0,
        # while --repair-trackpad-gestures --dry-run still allows explicit manual reset.
        with state_path.open("wb") as fp:
            plistlib.dump({
                "LastRestoredSessionKey": session_key,
                "LastRunSummary": "host-test",
                "LastTrackpadDockResetSessionKey": session_key,
                "LastTrackpadDockResetDockPid": int(dock_pid_before) if dock_pid_before.isdigit() else 0,
            }, fp)

        st_guarded = run([str(asan_bin), "--status", "--config", str(cfg_path),
                          "--mru", str(mru_path), "--state", str(state_path), "--log", str(log_path)],
                         capture=True)
        assert f"guard_session={session_key}" in st_guarded.stdout, st_guarded.stdout
        assert "auto_reset=0" in st_guarded.stdout, st_guarded.stdout

        # Verify TrackpadGestureSelfHeal=false config opt-out is honored in --status
        disabled_cfg = work / "disabled-heal-config.plist"
        with disabled_cfg.open("wb") as fp:
            plistlib.dump({"TrackpadGestureSelfHeal": False}, fp)
        st_disabled = run([str(asan_bin), "--status", "--config", str(disabled_cfg),
                           "--mru", str(mru_path), "--state", str(state_path), "--log", str(log_path)],
                          capture=True)
        assert "trackpad_heal=0" in st_disabled.stdout, st_disabled.stdout
        assert "auto_reset=0 reason=DISABLED_BY_CONFIG" in st_disabled.stdout, st_disabled.stdout

        rep_guarded = run([
            str(asan_bin), "--repair-trackpad-gestures", "--dry-run",
            "--config", str(cfg_path), "--mru", str(mru_path),
            "--state", str(state_path), "--log", str(repair_log),
        ], capture=True)
        if dock_pid_before != "0":
            assert "reset_dock=1" in rep_guarded.stdout and "reason=RESET_MANUAL" in rep_guarded.stdout, rep_guarded.stdout

        p1 = subprocess.Popen([
            str(host_bin), "--config", str(cfg_path),
            "--mru", str(mru_path), "--state", str(state_path), "--log", str(log_path),
        ])
        deadline = time.monotonic() + 5.0
        while time.monotonic() < deadline:
            if log_path.exists() and "OBSERVER_ACTIVE" in log_path.read_text(encoding="utf-8"):
                break
            time.sleep(0.05)
        log_text = log_path.read_text(encoding="utf-8")
        assert "OBSERVER_ACTIVE mode=event_driven_zero_poll trackpad_notif=1" in log_text, log_text

        # Launch a second instance against the same state dir -> must exit 0 via flock() guard
        dup_log = work / "dup.log"
        p2 = run([
            str(host_bin), "--config", str(cfg_path),
            "--mru", str(mru_path), "--state", str(state_path), "--log", str(dup_log),
        ])
        assert p2.returncode == 0
        assert "ALREADY_RUNNING reason=flock_held" in dup_log.read_text(encoding="utf-8")

        p1.send_signal(signal.SIGTERM)
        assert p1.wait(timeout=5.0) == 0
        assert "SHUTDOWN_FLUSH reason=SIGTERM" in log_path.read_text(encoding="utf-8")

        # Confirm host Dock was never disturbed during dry-run & observer tests
        st_after = run([str(host_bin), "--status", "--config", str(cfg_path),
                        "--mru", str(mru_path), "--state", str(state_path), "--log", str(log_path)],
                       capture=True)
        dock_pid_after = ""
        for line in st_after.stdout.splitlines():
            if "trackpad_dock     :" in line:
                for token in line.split():
                    if token.startswith("dock_pid="):
                        dock_pid_after = token.split("=", 1)[1]
        assert dock_pid_after == dock_pid_before, (dock_pid_before, dock_pid_after)

        print(f"PASS session-restorer NGPUADD2 runtime: arm64e CDHash={report['cdhash']}, "
              f"LaunchAgent verified, trackpad-gesture C11+ASan/UBSan + CLI dry-run + "
              f"flock single-instance + SIGTERM PASS, unsupported targets rejected")


if __name__ == "__main__":
    os.environ.setdefault("ASAN_OPTIONS", "detect_leaks=0")
    main()
