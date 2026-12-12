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

        # 4. Host arm64 build + single-instance flock() guard + SIGTERM smoke test
        host_stage = work / "host-stage"
        run([sys.executable, str(ROOT / "scripts/session-restorer/build.py"), str(host_stage), "host"])
        host_bin = host_stage / "bin/unixnu-session-restorer"

        cfg_path = work / "config.plist"
        mru_path = work / "mru.plist"
        state_path = work / "state.plist"
        log_path = work / "daemon.log"

        run([str(host_bin), "--capture-now", "--config", str(cfg_path),
             "--mru", str(mru_path), "--state", str(state_path), "--log", str(log_path)])
        st = run([str(host_bin), "--status", "--config", str(cfg_path),
                  "--mru", str(mru_path), "--state", str(state_path), "--log", str(log_path)],
                 capture=True)
        session_key = ""
        for line in st.stdout.splitlines():
            if "login_session_key :" in line:
                session_key = line.split("login_session_key :", 1)[1].strip()
                break
        assert session_key, st.stdout
        with state_path.open("wb") as fp:
            plistlib.dump({"LastRestoredSessionKey": session_key, "LastRunSummary": "host-test"}, fp)

        p1 = subprocess.Popen([
            str(host_bin), "--config", str(cfg_path),
            "--mru", str(mru_path), "--state", str(state_path), "--log", str(log_path),
        ])
        deadline = time.monotonic() + 5.0
        while time.monotonic() < deadline:
            if log_path.exists() and "OBSERVER_ACTIVE" in log_path.read_text(encoding="utf-8"):
                break
            time.sleep(0.05)
        assert "OBSERVER_ACTIVE" in log_path.read_text(encoding="utf-8")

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

        print(f"PASS session-restorer NGPUADD2 runtime: arm64e CDHash={report['cdhash']}, "
              f"LaunchAgent verified, flock single-instance + SIGTERM PASS, unsupported targets rejected")


if __name__ == "__main__":
    os.environ.setdefault("ASAN_OPTIONS", "detect_leaks=0")
    main()
