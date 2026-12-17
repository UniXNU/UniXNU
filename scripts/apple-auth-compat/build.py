#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Build and stage the UniXNU iOS/iPadOS Apple ID, iCloud & APNs compatibility suite.

Builds:
  - lib/libunixnu_ios_auth_compat.dylib (arm64e iOS/iPadOS or host test slice)
  - daemons/org.unixnu.anisetted.plist (LaunchDaemon for loopback Anisette daemon)
  - bin/unixnu-anisetted (optional, when --apple-auth-dir and --mbedtls-dir are supplied)

Adapted from nx789j-hakios-ios26 for standalone non-SEP UniXNU iOS/iPadOS builds.
"""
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


def codesign_and_hash(binary: Path, identifier: str, pagesize: int) -> str:
    subprocess.run(
        [
            "codesign",
            "--force",
            "--sign",
            "-",
            "--pagesize",
            str(pagesize),
            "--identifier",
            identifier,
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
        raise SystemExit(f"signed binary {binary} has no CDHash")
    return match[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("target", choices=("ios27", "ios26", "host"))
    parser.add_argument(
        "--pagesize",
        type=int,
        choices=(4096, 16384),
        default=int(os.environ.get("UNIXNU_PAGE_SIZE", "4096")),
        help="Codesign page size in bytes (4096 or 16384)",
    )
    parser.add_argument(
        "--apple-auth-dir",
        type=Path,
        default=None,
        help="Optional clean-room MIT apple-auth checkout (with apple-auth-store-v1-md.patch applied) to build unixnu-anisetted",
    )
    parser.add_argument(
        "--mbedtls-dir",
        type=Path,
        default=None,
        help="Optional MbedTLS prefix (include/ + lib/libmbedcrypto.a) for building unixnu-anisetted",
    )
    args = parser.parse_args()

    out = args.output.resolve()
    (out / "lib").mkdir(parents=True, exist_ok=True)
    (out / "daemons").mkdir(parents=True, exist_ok=True)

    sdk_name = "macosx" if args.target == "host" else "iphoneos"
    triple = {
        "ios27": "arm64e-apple-ios27.0",
        "ios26": "arm64e-apple-ios26.0",
        "host": "arm64-apple-macos",
    }[args.target]
    sdk = subprocess.check_output(["xcrun", "--sdk", sdk_name, "--show-sdk-path"], text=True).strip()

    dylib = out / "lib/libunixnu_ios_auth_compat.dylib"
    subprocess.run(
        [
            "xcrun",
            "--sdk",
            sdk_name,
            "clang",
            "-target",
            triple,
            "-isysroot",
            sdk,
            "-dynamiclib",
            "-install_name",
            "/usr/lib/libunixnu_ios_auth_compat.dylib",
            "-Os",
            "-fobjc-arc",
            "-fvisibility=hidden",
            "-fstack-protector-strong",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-Wl,-not_for_dyld_shared_cache",
            "-Wl,-no_warn_inits",
            "-Wl,-fatal_warnings",
            "-I",
            str(ROOT),
            "-framework",
            "Foundation",
            "-framework",
            "Security",
            str(ROOT / "ios_auth_compat.m"),
            "-o",
            str(dylib),
        ],
        check=True,
    )
    dylib_cdhash = codesign_and_hash(dylib, "org.unixnu.ios-auth-compat", args.pagesize)

    plist_src = ROOT / "anisetted/org.unixnu.anisetted.plist"
    plist_dst = out / "daemons/org.unixnu.anisetted.plist"
    plist_data = plistlib.loads(plist_src.read_bytes())
    if plist_data.get("Label") != "org.unixnu.anisetted":
        raise SystemExit(f"unexpected LaunchDaemon label: {plist_data.get('Label')!r}")
    shutil.copy2(plist_src, plist_dst)
    plist_dst.chmod(0o644)

    files = {
        "lib/libunixnu_ios_auth_compat.dylib": hashlib.sha256(dylib.read_bytes()).hexdigest(),
        "daemons/org.unixnu.anisetted.plist": hashlib.sha256(plist_dst.read_bytes()).hexdigest(),
    }
    directories = {
        "lib": "lib",
        "daemons": "daemons",
    }
    anisetted_cdhash = None

    if args.apple_auth_dir is not None:
        apple_auth = args.apple_auth_dir.expanduser().resolve()
        if not (apple_auth / "include/apple_auth/core.hpp").is_file():
            raise SystemExit(f"missing apple_auth headers under {apple_auth}")
        (out / "bin").mkdir(parents=True, exist_ok=True)
        anisetted_bin = out / "bin/unixnu-anisetted"
        cmd = [
            "xcrun",
            "--sdk",
            sdk_name,
            "clang++",
            "-std=c++20",
            "-target",
            triple,
            "-isysroot",
            sdk,
            "-Os",
            "-fobjc-arc",
            "-fstack-protector-strong",
            "-I",
            str(ROOT / "anisetted"),
            "-I",
            str(apple_auth / "include"),
        ]
        if args.mbedtls_dir is not None:
            mbed = args.mbedtls_dir.expanduser().resolve()
            cmd.extend(["-I", str(mbed / "include"), "-L", str(mbed / "lib")])
        cmd.extend(
            [
                str(ROOT / "anisetted/unixnu_anisetted.mm"),
                "-L",
                str(apple_auth / "build"),
                "-lapple_auth",
                "-lmbedcrypto",
                "-framework",
                "Foundation",
                "-framework",
                "Security",
                "-framework",
                "SystemConfiguration",
                "-o",
                str(anisetted_bin),
            ]
        )
        subprocess.run(cmd, check=True)
        anisetted_cdhash = codesign_and_hash(anisetted_bin, "org.unixnu.anisetted", args.pagesize)
        files["bin/unixnu-anisetted"] = hashlib.sha256(anisetted_bin.read_bytes()).hexdigest()
        directories["bin"] = "bin"

    report = {
        "built": True,
        "target": args.target,
        "page_size": args.pagesize,
        "cdhash": dylib_cdhash,
        "anisetted_cdhash": anisetted_cdhash,
        "directories": directories,
        "files": files,
    }
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
