#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Build and stage the arm64e wallpaper-first ordered session restorer LaunchAgent."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("target", choices=("macos27", "host"))
    parser.add_argument("--asan", action="store_true", help="Compile with ASan and UBSan (host testing)")
    parser.add_argument(
        "--pagesize",
        type=int,
        choices=(4096, 16384),
        default=int(os.environ.get("UNIXNU_PAGE_SIZE", "4096")),
        help="codesign page size (4096 or 16384; default: UNIXNU_PAGE_SIZE or 4096)",
    )
    args = parser.parse_args()

    out = args.output.resolve()
    (out / "bin").mkdir(parents=True, exist_ok=True)
    (out / "agents").mkdir(parents=True, exist_ok=True)

    sdk = subprocess.check_output(["xcrun", "--sdk", "macosx", "--show-sdk-path"], text=True).strip()
    binary = out / "bin/unixnu-session-restorer"

    cmd = [
        "xcrun",
        "--sdk",
        "macosx",
        "clang",
        "-isysroot",
        sdk,
        "-fobjc-arc",
        "-fstack-protector-strong",
        "-Wall",
        "-Wextra",
        "-Werror",
        "-Wl,-fatal_warnings",
    ]
    if args.target == "macos27":
        cmd.extend(["-target", "arm64e-apple-macos27.0", "-Wl,-no_inits"])
    if args.asan:
        cmd.extend(["-O1", "-g", "-fsanitize=address,undefined", "-fno-sanitize-recover=all"])
    else:
        cmd.append("-O2")
        if args.target == "host":
            cmd.append("-Wl,-no_inits")

    cmd.extend(
        [
            "-framework",
            "Foundation",
            "-framework",
            "AppKit",
            "-framework",
            "CoreGraphics",
            str(ROOT / "unixnu-session-restorer.m"),
            "-o",
            str(binary),
        ]
    )
    subprocess.run(cmd, check=True)

    archs = subprocess.check_output(["lipo", "-archs", str(binary)], text=True).strip()
    if args.target == "macos27" and archs != "arm64e":
        raise SystemExit(f"expected arm64e binary, got: {archs}")

    if not args.asan:
        otool = subprocess.check_output(["otool", "-l", str(binary)], text=True)
        if "__mod_init_func" in otool:
            raise SystemExit("unixnu-session-restorer unexpectedly contains __mod_init_func")

    subprocess.run(
        [
            "codesign",
            "--force",
            "--sign",
            "-",
            "--pagesize",
            str(args.pagesize),
            "--identifier",
            "org.unixnu.session-restorer",
            str(binary),
        ],
        check=True,
    )
    subprocess.run(["codesign", "--verify", "--strict", str(binary)], check=True)
    detail = subprocess.run(
        ["codesign", "--display", "--verbose=4", str(binary)],
        check=True,
        capture_output=True,
        text=True,
    ).stderr
    match = re.search(r"^CDHash=([0-9a-f]{40})$", detail, re.M)
    if not match:
        raise SystemExit("signed unixnu-session-restorer has no CDHash")

    plist_src = ROOT / "org.unixnu.session-restorer.plist"
    plist_dst = out / "agents/org.unixnu.session-restorer.plist"
    plist_data = plistlib.loads(plist_src.read_bytes())
    if plist_data.get("Label") != "org.unixnu.session-restorer":
        raise SystemExit("LaunchAgent plist has unexpected Label")
    if plist_data.get("LimitLoadToSessionType") != "Aqua":
        raise SystemExit("LaunchAgent plist must target Aqua session")
    if plist_data.get("ProgramArguments", [None])[0] != "/private/var/ngpu/bin/unixnu-session-restorer":
        raise SystemExit("LaunchAgent plist must invoke /private/var/ngpu/bin/unixnu-session-restorer")
    shutil.copy2(plist_src, plist_dst)

    report = {
        "built": True,
        "target": args.target,
        "archs": archs,
        "cdhash": match[1],
        "files": {
            "bin/unixnu-session-restorer": hashlib.sha256(binary.read_bytes()).hexdigest(),
            "Library/LaunchAgents/org.unixnu.session-restorer.plist": hashlib.sha256(
                plist_dst.read_bytes()
            ).hexdigest(),
        },
    }
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
