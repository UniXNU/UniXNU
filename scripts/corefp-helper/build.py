#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Build and stage the pure-arm64 (non-arm64e) unixnu-corefp-helper daemon."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import subprocess

ROOT = Path(__file__).resolve().parent

SOURCES = (
    "elf_loader.c",
    "bionic_shim.c",
    "corefp_ipc.c",
    "main.c",
    "x18_trampoline.S",
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("target", choices=("macos27", "host"))
    parser.add_argument("--asan", action="store_true", help="Compile with ASan and UBSan (host testing)")
    parser.add_argument("--pagesize", type=int, choices=(4096, 16384),
                        default=int(os.environ.get("UNIXNU_PAGE_SIZE", "4096")),
                        help="Codesign page size in bytes (4096 or 16384)")
    args = parser.parse_args()

    out = args.output.resolve()
    (out / "bin").mkdir(parents=True, exist_ok=True)

    sdk = subprocess.check_output(["xcrun", "--sdk", "macosx", "--show-sdk-path"], text=True).strip()
    binary = out / "bin/unixnu-corefp-helper"

    # Strictly target plain arm64 (NOT arm64e) so foreign Linux/Android AArch64 ELF code
    # runs natively without PAC pointer-signing mismatches.
    triple = "arm64-apple-macos27.0" if args.target == "macos27" else "arm64-apple-macos"
    cmd = [
        "xcrun",
        "--sdk",
        "macosx",
        "clang",
        "-std=c11",
        "-target",
        triple,
        "-isysroot",
        sdk,
        "-fstack-protector-strong",
        "-Wall",
        "-Wextra",
        "-Werror",
        "-Wl,-fatal_warnings",
    ]
    if args.asan:
        cmd.extend(["-O1", "-g", "-fsanitize=address,undefined", "-fno-sanitize-recover=all"])
    else:
        cmd.append("-Os")

    cmd.extend(str(ROOT / src) for src in SOURCES)
    cmd.extend(["-o", str(binary)])
    subprocess.run(cmd, check=True)

    # Confirm the output slice is strictly plain arm64, never arm64e.
    archs = subprocess.check_output(["lipo", "-archs", str(binary)], text=True).strip()
    if archs != "arm64":
        raise SystemExit(f"expected pure arm64 binary, got: {archs}")

    # Trustcache-signed platform binaries on macOS 27 run under CS_ENFORCEMENT;
    # grant MAP_JIT + unsigned executable memory so the AArch64 ELF loader can
    # transition copied .text pages to RX without triggering CODESIGNING Invalid Page.
    entitlements = {
        "com.apple.security.cs.allow-jit": True,
        "com.apple.security.cs.allow-unsigned-executable-memory": True,
    }
    entitlements_path = out / "corefp-helper-entitlements.plist"
    entitlements_path.write_bytes(plistlib.dumps(entitlements, fmt=plistlib.FMT_XML))

    subprocess.run(
        [
            "codesign",
            "--force",
            "--sign",
            "-",
            "--pagesize",
            str(args.pagesize),
            "--identifier",
            "org.unixnu.corefp-helper",
            "--entitlements",
            str(entitlements_path),
            str(binary),
        ],
        check=True,
    )
    subprocess.run(["codesign", "--verify", "--strict", str(binary)], check=True)
    actual_entitlements = plistlib.loads(
        subprocess.check_output(
            ["codesign", "--display", "--entitlements", ":-", str(binary)],
            stderr=subprocess.DEVNULL,
        )
    )
    if actual_entitlements != entitlements:
        raise SystemExit(f"signed corefp helper entitlements mismatch: {actual_entitlements!r}")
    entitlements_path.unlink(missing_ok=True)
    detail = subprocess.run(
        ["codesign", "--display", "--verbose=4", str(binary)],
        check=True,
        capture_output=True,
        text=True,
    ).stderr
    match = re.search(r"^CDHash=([0-9a-f]{40})$", detail, re.M)
    if not match:
        raise SystemExit("signed corefp helper has no CDHash")

    daemons_dir = out / "daemons"
    daemons_dir.mkdir(parents=True, exist_ok=True)
    plist_path = daemons_dir / "org.unixnu.corefp-helper.plist"
    plist_data = {
        "Label": "org.unixnu.corefp-helper",
        "ProgramArguments": [
            "/private/var/ngpu/bin/unixnu-corefp-helper",
            "--socket",
            "/private/var/run/unixnu-corefp-helper.sock",
            "--adi-root",
            "/private/var/db/unixnu-corefp",
        ],
        "RunAtLoad": True,
        "KeepAlive": {"SuccessfulExit": False},
        "StandardErrorPath": "/private/var/log/unixnu-corefp-helper.log",
    }
    plist_path.write_bytes(plistlib.dumps(plist_data, fmt=plistlib.FMT_XML))

    report = {
        "built": True,
        "target": args.target,
        "arch": archs,
        "asan": args.asan,
        "page_size": args.pagesize,
        "cdhash": match[1],
        "entitlements": entitlements,
        "files": {
            "bin/unixnu-corefp-helper": hashlib.sha256(binary.read_bytes()).hexdigest(),
            "daemons/org.unixnu.corefp-helper.plist": hashlib.sha256(plist_path.read_bytes()).hexdigest(),
        },
    }
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
