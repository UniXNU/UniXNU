#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Host ASan/UBSan, event-driven notify/plist, and arm64e packaging tests for unixnu-power-bridge."""
from __future__ import annotations

import ctypes
import importlib.util
import json
import os
from pathlib import Path
import plistlib
import re
import select
import signal
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[2]
POWER_BRIDGE_DIR = ROOT / "scripts/power-bridge"
POWER_BRIDGE_BUILD = POWER_BRIDGE_DIR / "build.py"
POWER_BRIDGE_SRC = POWER_BRIDGE_DIR / "unixnu-power-bridge.m"
BUILD_BOOT_RUNTIME = ROOT / "scripts/build-boot-runtime.py"
ADDON_ADD_DIR = ROOT / "scripts/addon-add-dir.py"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class _NotifyDriver:
    """Thin ctypes wrapper around Darwin notify(3) for event-driven daemon tests."""

    def __init__(self, name: str) -> None:
        self._lib = ctypes.CDLL(None)
        self._lib.notify_register_check.argtypes = [ctypes.c_char_p, ctypes.POINTER(ctypes.c_int)]
        self._lib.notify_register_check.restype = ctypes.c_uint32
        self._lib.notify_set_state.argtypes = [ctypes.c_int, ctypes.c_uint64]
        self._lib.notify_set_state.restype = ctypes.c_uint32
        self._lib.notify_post.argtypes = [ctypes.c_char_p]
        self._lib.notify_post.restype = ctypes.c_uint32
        self._lib.notify_cancel.argtypes = [ctypes.c_int]
        self._lib.notify_cancel.restype = ctypes.c_uint32
        self._name = name.encode("utf-8")
        self._token = ctypes.c_int(-1)
        rc = self._lib.notify_register_check(self._name, ctypes.byref(self._token))
        if rc != 0:
            raise RuntimeError(f"notify_register_check({name}) failed: {rc}")

    def set_and_post(self, state: int) -> None:
        rc = self._lib.notify_set_state(self._token.value, ctypes.c_uint64(state))
        if rc != 0:
            raise RuntimeError(f"notify_set_state({self._name!r}, {state}) failed: {rc}")
        rc = self._lib.notify_post(self._name)
        if rc != 0:
            raise RuntimeError(f"notify_post({self._name!r}) failed: {rc}")

    def close(self) -> None:
        if self._token.value >= 0:
            self._lib.notify_cancel(self._token.value)
            self._token = ctypes.c_int(-1)


class _LineReader:
    def __init__(self, proc: subprocess.Popen[str]) -> None:
        self._proc = proc
        self._buf = ""

    def readline(self, timeout: float = 5.0) -> str:
        assert self._proc.stdout is not None
        fd = self._proc.stdout.fileno()
        deadline = time.monotonic() + timeout
        while True:
            if "\n" in self._buf:
                line, self._buf = self._buf.split("\n", 1)
                return line
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            ready, _, _ = select.select([fd], [], [], min(0.05, remaining))
            if not ready:
                if self._proc.poll() is not None:
                    break
                continue
            chunk = os.read(fd, 4096)
            if not chunk:
                break
            self._buf += chunk.decode("utf-8", errors="replace")
        err = self._proc.stderr.read() if self._proc.stderr and self._proc.poll() is not None else ""
        raise TimeoutError(
            f"timed out waiting for stdout line (partial={self._buf!r}, poll={self._proc.poll()}, err={err!r})"
        )


class UnixnuPowerBridgeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._td = tempfile.TemporaryDirectory(prefix="unixnu-power-bridge-test-")
        cls.work = Path(cls._td.name)
        cls.asan_stage = cls.work / "host-asan"
        subprocess.run(
            [sys.executable, str(POWER_BRIDGE_BUILD), str(cls.asan_stage), "host", "--asan"],
            check=True,
        )
        cls.asan_bin = cls.asan_stage / "bin/unixnu-power-bridge"
        assert cls.asan_bin.is_file()

    @classmethod
    def tearDownClass(cls) -> None:
        cls._td.cleanup()

    def test_source_hygiene_and_zero_polling(self) -> None:
        text = POWER_BRIDGE_SRC.read_text(encoding="utf-8")
        self.assertIn("SPDX-License-Identifier: BSD-2-Clause-Patent", text)
        for required in (
            '"com.apple.system.lowpowermode"',
            '"com.apple.system.highpowermode"',
            '"kern.unixnu_power_mode"',
            '"kern.unixnu_charge_limit"',
            '"/var/root/Library/Preferences/com.apple.smartcharging.topoffprotection.plist"',
            "notify_register_dispatch",
            "IOPSNotificationCreateRunLoopSource",
            "SCPreferencesCreate",
            "DISPATCH_SOURCE_TYPE_VNODE",
        ):
            self.assertIn(required, text)
        for forbidden in (
            "sleep(",
            "usleep(",
            "nanosleep(",
            "DISPATCH_SOURCE_TYPE_TIMER",
            "CFRunLoopTimer",
            "NSTimer",
        ):
            self.assertNotIn(forbidden, text)

    def test_arm64e_packaging_4k_signature_no_inits_and_plist(self) -> None:
        out = self.work / "macos27-stage"
        subprocess.run(
            [sys.executable, str(POWER_BRIDGE_BUILD), str(out), "macos27"],
            check=True,
        )
        report = json.loads((out / "report.json").read_text(encoding="utf-8"))
        self.assertTrue(report["built"])
        self.assertEqual(report["target"], "macos27")
        self.assertEqual(report["arch"], "arm64e")
        self.assertFalse(report["asan"])
        self.assertRegex(report["cdhash"], r"^[0-9a-f]{40}$")
        self.assertIn("bin/unixnu-power-bridge", report["files"])
        self.assertIn("daemons/org.unixnu.power-bridge.plist", report["files"])

        binary = out / "bin/unixnu-power-bridge"
        plist_path = out / "daemons/org.unixnu.power-bridge.plist"
        self.assertTrue(binary.is_file())
        self.assertTrue(plist_path.is_file())

        archs = subprocess.check_output(["lipo", "-archs", str(binary)], text=True).strip()
        self.assertEqual(archs, "arm64e")

        otool = subprocess.check_output(["otool", "-l", str(binary)], text=True)
        self.assertNotIn("__mod_init_func", otool)

        subprocess.run(["codesign", "--verify", "--strict", str(binary)], check=True)
        detail = subprocess.run(
            ["codesign", "--display", "--verbose=4", str(binary)],
            check=True,
            capture_output=True,
            text=True,
        ).stderr
        self.assertIn("Identifier=org.unixnu.power-bridge", detail)
        self.assertIn("Format=Mach-O thin (arm64e)", detail)
        self.assertIn("Page size=4096", detail)
        match = re.search(r"^CDHash=([0-9a-f]{40})$", detail, re.M)
        self.assertIsNotNone(match)
        assert match is not None
        self.assertEqual(match.group(1), report["cdhash"])

        plist = plistlib.loads(plist_path.read_bytes())
        self.assertEqual(plist["Label"], "org.unixnu.power-bridge")
        self.assertEqual(plist["ProgramArguments"], ["/private/var/ngpu/bin/unixnu-power-bridge"])
        self.assertIs(plist["RunAtLoad"], True)
        self.assertIs(plist["KeepAlive"], True)
        self.assertEqual(plist["ProcessType"], "Background")
        self.assertIs(plist["LowPriorityIO"], True)

    def test_build_boot_runtime_staging_and_trustcache(self) -> None:
        runtime_mod = _load_module("build_boot_runtime_power_bridge", BUILD_BOOT_RUNTIME)
        addon_mod = _load_module("addon_add_dir_power_bridge", ADDON_ADD_DIR)

        with tempfile.TemporaryDirectory(prefix="pb-runtime-stage-") as td:
            root = Path(td)
            base_addon = root / "base.bin"
            work = root / "work"
            out = root / "out"
            verify_work = root / "verify"
            work.mkdir()
            out.mkdir()
            verify_work.mkdir()

            addon_mod.write(base_addon, [("bin/dummy", 0o755, b"#!/bin/sh\n")])
            staged_addon, report = runtime_mod.build_power_bridge_runtime(base_addon, work, out, "macos27")
            self.assertEqual(staged_addon, out / "power-bridge-addon.bin")
            self.assertTrue(staged_addon.is_file())
            self.assertTrue((out / "power-bridge.json").is_file())
            self.assertEqual(json.loads((out / "power-bridge.json").read_text(encoding="utf-8")), report)

            entries = {name: (mode, body) for name, mode, body in addon_mod.read(staged_addon)}
            self.assertIn("bin/unixnu-power-bridge", entries)
            self.assertIn("Library/LaunchDaemons/org.unixnu.power-bridge.plist", entries)
            bin_mode, bin_body = entries["bin/unixnu-power-bridge"]
            plist_mode, plist_body = entries["Library/LaunchDaemons/org.unixnu.power-bridge.plist"]
            self.assertEqual(bin_mode, 0o755)
            self.assertEqual(bin_body[:4], b"\xcf\xfa\xed\xfe")
            self.assertEqual(plist_mode, 0o644)
            staged_plist = plistlib.loads(plist_body)
            self.assertEqual(staged_plist["Label"], "org.unixnu.power-bridge")
            self.assertEqual(staged_plist["ProgramArguments"], ["/private/var/ngpu/bin/unixnu-power-bridge"])

            hashes = runtime_mod.addon_hashes(staged_addon, verify_work)
            self.assertIn(report["cdhash"], hashes)

            with self.assertRaises(ValueError):
                runtime_mod.build_power_bridge_runtime(base_addon, work, out, "ios27")
            with self.assertRaises(ValueError):
                runtime_mod.build_power_bridge_runtime(None, work, out, "macos27")

        runtime_src = BUILD_BOOT_RUNTIME.read_text(encoding="utf-8")
        self.assertIn("build_power_bridge_runtime(addon, work, out, request['target'], pagesize=pagesize)", runtime_src)
        self.assertIn("or power_bridge_report is not None", runtime_src)

    def test_cli_overrides_enoent_and_invalid_args_asan(self) -> None:
        help_res = subprocess.run([str(self.asan_bin), "--help"], capture_output=True, text=True, timeout=10.0)
        self.assertEqual(help_res.returncode, 0, help_res.stderr)
        self.assertIn("--mode-override", help_res.stdout)

        for bad_args in (
            ["--mode-override", "3"],
            ["--mode-override", "-1"],
            ["--mode-override", "abc"],
            ["--power-source", "solar"],
            ["--unknown-flag"],
        ):
            res = subprocess.run([str(self.asan_bin), *bad_args], capture_output=True, text=True, timeout=10.0)
            self.assertEqual(res.returncode, 2, f"expected rc=2 for {bad_args}, got {res.returncode}")

        for mode in (0, 1, 2):
            res = subprocess.run(
                [str(self.asan_bin), "--once", "--dry-run", "--mode-override", str(mode), "--power-source", "ac"],
                capture_output=True,
                text=True,
                timeout=10.0,
            )
            self.assertEqual(res.returncode, 0, f"stderr:\n{res.stderr}")
            self.assertIn(f"mode={mode} source=ac reason=override trigger=startup", res.stdout)
            self.assertIn("dry_run=1", res.stdout)

        # Graceful ENOENT handling when target sysctl is absent in host kernel.
        enoent_res = subprocess.run(
            [
                str(self.asan_bin),
                "--once",
                "--mode-override",
                "1",
                "--power-source",
                "battery",
                "--sysctl-name",
                "kern.unixnu_nonexistent_power_mode_test",
            ],
            capture_output=True,
            text=True,
            timeout=10.0,
        )
        self.assertEqual(enoent_res.returncode, 0, f"stderr:\n{enoent_res.stderr}")
        self.assertIn("status=enoent", enoent_res.stderr)
        self.assertIn("mode=1 source=battery reason=override", enoent_res.stderr)

    def test_plist_fallback_ac_vs_battery_and_layouts_asan(self) -> None:
        pid = os.getpid()
        low_key = f"org.unixnu.test.pb.static.low.{pid}"
        high_key = f"org.unixnu.test.pb.static.high.{pid}"
        low_drv = _NotifyDriver(low_key)
        high_drv = _NotifyDriver(high_key)
        try:
            low_drv.set_and_post(0)
            high_drv.set_and_post(0)

            def run_once(plist_path: Path, source: str) -> str:
                res = subprocess.run(
                    [
                        str(self.asan_bin),
                        "--once",
                        "--dry-run",
                        "--plist",
                        str(plist_path),
                        "--power-source",
                        source,
                        "--notify-low-name",
                        low_key,
                        "--notify-high-name",
                        high_key,
                    ],
                    capture_output=True,
                    text=True,
                    timeout=10.0,
                )
                self.assertEqual(res.returncode, 0, f"stderr:\n{res.stderr}")
                return res.stdout

            # 1. Modern per-host layout: Battery LPM=1, AC LPM=0
            p1 = self.work / "pm_modern.plist"
            p1.write_bytes(
                plistlib.dumps(
                    {
                        "AC Power": {"LowPowerMode": 0},
                        "Battery Power": {"LowPowerMode": 1},
                    },
                    fmt=plistlib.FMT_XML,
                )
            )
            self.assertIn("mode=1 source=battery reason=plist:LowPowerMode", run_once(p1, "battery"))
            self.assertIn("mode=0 source=ac reason=auto", run_once(p1, "ac"))

            # 2. Classic SystemConfiguration Custom Profile layout + HighPowerMode
            p2 = self.work / "pm_custom_profile.plist"
            p2.write_bytes(
                plistlib.dumps(
                    {
                        "Custom Profile": {
                            "AC Power": {"LowPowerMode": False, "HighPowerMode": True},
                            "Battery Power": {"LowPowerMode": True, "HighPowerMode": False},
                        }
                    },
                    fmt=plistlib.FMT_XML,
                )
            )
            self.assertIn("mode=2 source=ac reason=plist:HighPowerMode", run_once(p2, "ac"))
            self.assertIn("mode=1 source=battery reason=plist:LowPowerMode", run_once(p2, "battery"))

            # 3. PowerMode integer fallback (1=low, 2=high)
            p3 = self.work / "pm_powermode_int.plist"
            p3.write_bytes(
                plistlib.dumps(
                    {
                        "AC Power": {"PowerMode": 2},
                        "Battery Power": {"PowerMode": 1},
                    },
                    fmt=plistlib.FMT_BINARY,
                )
            )
            self.assertIn("mode=2 source=ac reason=plist:HighPowerMode", run_once(p3, "ac"))
            self.assertIn("mode=1 source=battery reason=plist:LowPowerMode", run_once(p3, "battery"))

            # 4. Conflict safety: LowPowerMode=1 beats HighPowerMode=1
            p4 = self.work / "pm_conflict.plist"
            p4.write_bytes(
                plistlib.dumps(
                    {"AC Power": {"LowPowerMode": 1, "HighPowerMode": 1}},
                    fmt=plistlib.FMT_XML,
                )
            )
            self.assertIn("mode=1 source=ac reason=plist:LowPowerMode", run_once(p4, "ac"))

            # 5. Notify precedence: notify lowpowermode=1 overrides plist LowPowerMode=0 on AC
            low_drv.set_and_post(1)
            self.assertIn("mode=1 source=ac reason=notify:lowpowermode", run_once(p1, "ac"))
            low_drv.set_and_post(0)

            # 6. Missing or corrupt plist falls back cleanly to Auto (0)
            p_bad = self.work / "pm_corrupt.plist"
            p_bad.write_bytes(b"not a valid plist <<<")
            self.assertIn("mode=0 source=battery reason=auto", run_once(p_bad, "battery"))
            self.assertIn("mode=0 source=battery reason=auto", run_once(self.work / "absent.plist", "battery"))
        finally:
            low_drv.close()
            high_drv.close()

    def test_event_driven_notify_and_plist_vnode_daemon_asan(self) -> None:
        pid = os.getpid()
        low_key = f"org.unixnu.test.pb.daemon.low.{pid}"
        high_key = f"org.unixnu.test.pb.daemon.high.{pid}"
        low_drv = _NotifyDriver(low_key)
        high_drv = _NotifyDriver(high_key)
        plist_path = self.work / "pm_live.plist"
        plist_path.write_bytes(
            plistlib.dumps(
                {"AC Power": {"LowPowerMode": 0}, "Battery Power": {"LowPowerMode": 0}},
                fmt=plistlib.FMT_XML,
            )
        )

        proc: subprocess.Popen[str] | None = None
        try:
            low_drv.set_and_post(0)
            high_drv.set_and_post(0)

            proc = subprocess.Popen(
                [
                    str(self.asan_bin),
                    "--dry-run",
                    "--plist",
                    str(plist_path),
                    "--power-source",
                    "battery",
                    "--notify-low-name",
                    low_key,
                    "--notify-high-name",
                    high_key,
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )

            reader = _LineReader(proc)

            # Startup evaluation -> mode=0
            line = reader.readline()
            self.assertIn("mode=0 source=battery reason=auto trigger=startup", line)

            # 1. Darwin notify: lowpowermode -> 1
            low_drv.set_and_post(1)
            line = reader.readline()
            self.assertIn("mode=1 source=battery reason=notify:lowpowermode", line)

            # 2. Darwin notify: highpowermode -> 1 while low=1 stays in low (no change line),
            # then clearing low -> 0 transitions straight to high (mode=2).
            high_drv.set_and_post(1)
            low_drv.set_and_post(0)
            line = reader.readline()
            self.assertIn("mode=2 source=battery reason=notify:highpowermode", line)

            # 3. Clearing high -> 0 returns to auto (mode=0)
            high_drv.set_and_post(0)
            line = reader.readline()
            self.assertIn("mode=0 source=battery reason=auto", line)

            # 4. In-place plist write while notify=0 -> fallback activates Low Power (mode=1)
            plist_path.write_bytes(
                plistlib.dumps(
                    {"AC Power": {"LowPowerMode": 0}, "Battery Power": {"LowPowerMode": 1}},
                    fmt=plistlib.FMT_XML,
                )
            )
            line = reader.readline()
            self.assertIn("mode=1 source=battery reason=plist:LowPowerMode", line)

            # 5. Atomic rename-replace (os.replace) -> vnode re-arms and transitions to auto (mode=0)
            tmp_new = self.work / "pm_live.plist.new"
            tmp_new.write_bytes(
                plistlib.dumps(
                    {"AC Power": {"LowPowerMode": 0}, "Battery Power": {"LowPowerMode": 0}},
                    fmt=plistlib.FMT_XML,
                )
            )
            os.replace(tmp_new, plist_path)
            line = reader.readline()
            self.assertIn("mode=0 source=battery reason=auto", line)

            # 6. Second atomic rename-replace proves the re-armed vnode watcher catches subsequent updates
            tmp_new.write_bytes(
                plistlib.dumps(
                    {"AC Power": {"LowPowerMode": 0}, "Battery Power": {"LowPowerMode": 1}},
                    fmt=plistlib.FMT_XML,
                )
            )
            os.replace(tmp_new, plist_path)
            line = reader.readline()
            self.assertIn("mode=1 source=battery reason=plist:LowPowerMode", line)

            # 7. Clean SIGTERM shutdown with zero ASan/UBSan leaks or errors
            proc.send_signal(signal.SIGTERM)
            out_tail, err_tail = proc.communicate(timeout=10.0)
            self.assertEqual(proc.returncode, 0, f"rc={proc.returncode}\nout={out_tail}\nerr={err_tail}")
            self.assertEqual(err_tail, "", f"unexpected stderr:\n{err_tail}")
            proc = None
        finally:
            if proc is not None and proc.poll() is None:
                proc.kill()
                proc.wait(timeout=5.0)
            low_drv.close()
            high_drv.close()

    def test_charge_limit_resolution_and_vnode_daemon_asan(self) -> None:
        # 1. Invalid --charge-limit-override bounds return exit 2
        for bad in ("59", "96", "100", "-1", "abc"):
            res = subprocess.run(
                [str(self.asan_bin), "--once", "--dry-run", "--charge-limit-override", bad],
                capture_output=True,
                text=True,
                timeout=10.0,
            )
            self.assertEqual(res.returncode, 2, f"expected rc=2 for {bad}")

        # 2. Static resolution across MCLFeatureState=0, 1 (80/90/100), 2 (Charge to Full Now), absent/corrupt
        cl_dir = self.work / "cl-static"
        cl_dir.mkdir(exist_ok=True)
        cl_plist = cl_dir / "com.apple.smartcharging.topoffprotection.plist"

        def run_cl(path: Path) -> str:
            res = subprocess.run(
                [
                    str(self.asan_bin),
                    "--once",
                    "--dry-run",
                    "--mode-override",
                    "0",
                    "--power-source",
                    "ac",
                    "--charge-limit-plist",
                    str(path),
                ],
                capture_output=True,
                text=True,
                timeout=10.0,
            )
            self.assertEqual(res.returncode, 0, f"stderr:\n{res.stderr}")
            return res.stdout

        self.assertIn("charge_limit=0 reason=absent", run_cl(cl_dir / "missing.plist"))

        cl_plist.write_bytes(plistlib.dumps({"MCLFeatureState": 1, "mclLimitValue": 80}, fmt=plistlib.FMT_BINARY))
        self.assertIn("charge_limit=80 reason=mcl:enabled", run_cl(cl_plist))

        cl_plist.write_bytes(plistlib.dumps({"MCLFeatureState": 1, "mclLimitValue": 90}, fmt=plistlib.FMT_BINARY))
        self.assertIn("charge_limit=90 reason=mcl:enabled", run_cl(cl_plist))

        cl_plist.write_bytes(
            plistlib.dumps(
                {"MCLFeatureState": 2, "mclLimitValue": 90, "MCLTempDisabledUntilDate": 819583200.0},
                fmt=plistlib.FMT_BINARY,
            )
        )
        self.assertIn("charge_limit=0 reason=mcl:temp-disabled", run_cl(cl_plist))

        cl_plist.write_bytes(plistlib.dumps({"MCLFeatureState": 1, "mclLimitValue": 100}, fmt=plistlib.FMT_BINARY))
        self.assertIn("charge_limit=0 reason=mcl:unbounded", run_cl(cl_plist))

        cl_plist.write_bytes(plistlib.dumps({"MCLFeatureState": 0, "mclLimitValue": 80}, fmt=plistlib.FMT_BINARY))
        self.assertIn("charge_limit=0 reason=mcl:off", run_cl(cl_plist))

        # 3. Live event-driven daemon: starts with absent plist, catches file creation via dir watcher,
        # atomic rename-replace (80 -> 90 -> temp-disabled 0 -> 85), and clean SIGTERM exit under ASan/UBSan.
        live_dir = self.work / "cl-live"
        live_dir.mkdir(exist_ok=True)
        live_plist = live_dir / "com.apple.smartcharging.topoffprotection.plist"
        proc: subprocess.Popen[str] | None = None
        try:
            proc = subprocess.Popen(
                [
                    str(self.asan_bin),
                    "--dry-run",
                    "--mode-override",
                    "0",
                    "--power-source",
                    "ac",
                    "--charge-limit-plist",
                    str(live_plist),
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            reader = _LineReader(proc)
            # Startup: mode=0 then charge_limit=0 (absent)
            self.assertIn("mode=0 source=ac reason=override trigger=startup", reader.readline())
            self.assertIn("charge_limit=0 reason=absent trigger=startup", reader.readline())

            # Create plist via atomic rename -> dir watcher catches creation -> 80%
            tmp = live_dir / "tmp.plist"
            tmp.write_bytes(plistlib.dumps({"MCLFeatureState": 1, "mclLimitValue": 80}, fmt=plistlib.FMT_BINARY))
            os.replace(tmp, live_plist)
            self.assertIn("charge_limit=80 reason=mcl:enabled", reader.readline())

            # Slider moved to 90% via atomic rename -> 90%
            tmp.write_bytes(plistlib.dumps({"MCLFeatureState": 1, "mclLimitValue": 90}, fmt=plistlib.FMT_BINARY))
            os.replace(tmp, live_plist)
            self.assertIn("charge_limit=90 reason=mcl:enabled", reader.readline())

            # User clicks "Charge to Full Now" -> MCLFeatureState=2 -> 0
            tmp.write_bytes(plistlib.dumps({"MCLFeatureState": 2, "mclLimitValue": 90}, fmt=plistlib.FMT_BINARY))
            os.replace(tmp, live_plist)
            self.assertIn("charge_limit=0 reason=mcl:temp-disabled", reader.readline())

            # Re-enabled at 85% -> 85%
            tmp.write_bytes(plistlib.dumps({"MCLFeatureState": 1, "mclLimitValue": 85}, fmt=plistlib.FMT_BINARY))
            os.replace(tmp, live_plist)
            self.assertIn("charge_limit=85 reason=mcl:enabled", reader.readline())

            proc.send_signal(signal.SIGTERM)
            out_tail, err_tail = proc.communicate(timeout=10.0)
            self.assertEqual(proc.returncode, 0, f"rc={proc.returncode}\nout={out_tail}\nerr={err_tail}")
            self.assertEqual(err_tail, "", f"unexpected stderr:\n{err_tail}")
            proc = None
        finally:
            if proc is not None and proc.poll() is None:
                proc.kill()
                proc.wait(timeout=5.0)


if __name__ == "__main__":
    unittest.main()
