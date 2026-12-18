#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Build and stage the UniXNU iOS/iPadOS Apple ID, iCloud & APNs compatibility suite.

Builds by default (zero manual dependency arguments required):
  - lib/libunixnu_ios_auth_compat.dylib (arm64e iOS/iPadOS or host test slice)
  - bin/unixnu-anisetted (built from pinned MIT apple-auth + MbedTLS libmbedcrypto.a)
  - daemons/org.unixnu.anisetted.plist (default-on LaunchDaemon for 127.0.0.1:6969)

Adapted from nx789j-hakios-ios26 for standalone non-SEP UniXNU iOS/iPadOS builds.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import shutil
import ssl
import subprocess
import tarfile
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parents[1]

APPLE_AUTH_REPO = "https://github.com/apple-auth/apple-auth.git"
APPLE_AUTH_TAG = "v0.1.3"
APPLE_AUTH_COMMIT = "98c862f7bebc8283a9b87f1578e703f0765dc81d"
APPLE_AUTH_PATCH = ROOT / "anisetted/apple-auth-store-v1-md.patch"

MBEDTLS_VERSION = "3.6.2"
MBEDTLS_TARBALL_NAME = f"mbedtls-{MBEDTLS_VERSION}.tar.bz2"
MBEDTLS_TARBALL_URL = (
    f"https://github.com/Mbed-TLS/mbedtls/releases/download/"
    f"mbedtls-{MBEDTLS_VERSION}/{MBEDTLS_TARBALL_NAME}"
)
MBEDTLS_TARBALL_SHA256 = "8b54fb9bcf4d5a7078028e0520acddefb7900b3e66fec7f7175bb5b7d85ccdca"

APPLE_AUTH_ADI_SOURCES = (
    "src/adi/core.cpp",
    "src/adi/key_derivation.cpp",
    "src/adi/file_key/mutation.cpp",
    "src/adi/state.cpp",
    "src/adi/otp.cpp",
    "src/adi/mac.cpp",
    "src/adi/android.cpp",
    "src/adi/parameters.cpp",
    "src/adi/provisioning.cpp",
    "src/adi/provisioning/mixer.cpp",
    "src/adi/provisioning/seed.cpp",
    "src/crypto/crypto.cpp",
    "src/store/core.cpp",
)

STATIC_EXPORT_H = """#ifndef APPLE_AUTH_EXPORT_H
#define APPLE_AUTH_EXPORT_H
#define APPLE_AUTH_EXPORT
#define APPLE_AUTH_NO_EXPORT
#define APPLE_AUTH_DEPRECATED
#define APPLE_AUTH_DEPRECATED_EXPORT
#define APPLE_AUTH_DEPRECATED_NO_EXPORT
#endif
"""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def xcrun_tool(sdk_name: str, tool: str) -> str:
    return subprocess.check_output(["xcrun", "--sdk", sdk_name, "--find", tool], text=True).strip()


def codesign_and_hash(
    binary: Path,
    identifier: str,
    pagesize: int,
    entitlements: dict[str, object] | None = None,
) -> str:
    cmd = [
        "codesign",
        "--force",
        "--sign",
        "-",
        "--pagesize",
        str(pagesize),
        "--identifier",
        identifier,
    ]
    ent_path: Path | None = None
    try:
        if entitlements:
            fd, tmp = tempfile.mkstemp(prefix="unixnu-ent-", suffix=".plist")
            os.close(fd)
            ent_path = Path(tmp)
            ent_path.write_bytes(plistlib.dumps(entitlements, fmt=plistlib.FMT_XML))
            cmd.extend(["--entitlements", str(ent_path)])
        cmd.append(str(binary))
        subprocess.run(cmd, check=True)
        subprocess.run(["codesign", "--verify", "--strict", str(binary)], check=True)
        if entitlements:
            raw = subprocess.check_output(
                ["codesign", "--display", "--entitlements", ":-", str(binary)],
                stderr=subprocess.DEVNULL,
            )
            actual = plistlib.loads(raw) if raw.strip() else {}
            if actual != entitlements:
                raise SystemExit(f"signed {binary} entitlements mismatch: {actual!r} != {entitlements!r}")
    finally:
        if ent_path is not None:
            ent_path.unlink(missing_ok=True)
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


def download_verified(url: str, dst: Path, expected_sha256: str) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.is_file() and sha256_file(dst) == expected_sha256:
        return
    tmp = dst.with_suffix(dst.suffix + ".tmp")
    tmp.unlink(missing_ok=True)
    cafile = os.environ.get("SSL_CERT_FILE") or None
    ctx = ssl.create_default_context(cafile=cafile)
    try:
        with urllib.request.urlopen(url, timeout=120, context=ctx) as resp, tmp.open("wb") as out:
            shutil.copyfileobj(resp, out)
    except Exception:
        tmp.unlink(missing_ok=True)
        subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", str(tmp), url], check=True)
    actual = sha256_file(tmp)
    if actual != expected_sha256:
        tmp.unlink(missing_ok=True)
        raise SystemExit(f"SHA-256 mismatch for {url}: got {actual}, expected {expected_sha256}")
    os.replace(tmp, dst)


def ensure_apple_auth_source(cache_dir: Path, allow_fetch: bool) -> Path:
    src_dir = cache_dir / "src/apple-auth"
    patch_sha = sha256_file(APPLE_AUTH_PATCH)
    stamp = src_dir / ".unixnu-patch-stamp"
    if not (src_dir / ".git").exists():
        if not allow_fetch:
            raise SystemExit(
                f"missing cached apple-auth checkout under {src_dir} (--no-fetch-deps set); "
                "run without --no-fetch-deps or pass --apple-auth-dir"
            )
        src_dir.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "init", "-q", str(src_dir)], check=True)
        subprocess.run(
            ["git", "-C", str(src_dir), "fetch", "--depth=1", APPLE_AUTH_REPO, APPLE_AUTH_COMMIT],
            check=True,
        )
        subprocess.run(["git", "-C", str(src_dir), "checkout", "--detach", "FETCH_HEAD"], check=True)

    rev = subprocess.check_output(["git", "-C", str(src_dir), "rev-parse", "HEAD"], text=True).strip()
    if rev != APPLE_AUTH_COMMIT:
        raise SystemExit(
            f"apple-auth checkout at {src_dir} is at {rev}, expected pinned {APPLE_AUTH_COMMIT} ({APPLE_AUTH_TAG})"
        )

    if stamp.is_file() and stamp.read_text(encoding="utf-8").strip() == patch_sha:
        return src_dir

    # Check if the patch is already applied cleanly; otherwise apply it.
    rev_check = subprocess.run(
        ["git", "-C", str(src_dir), "apply", "--reverse", "--check", str(APPLE_AUTH_PATCH)],
        capture_output=True,
        text=True,
    )
    if rev_check.returncode != 0:
        subprocess.run(["git", "-C", str(src_dir), "checkout", "--", "."], check=True)
        subprocess.run(["git", "-C", str(src_dir), "apply", str(APPLE_AUTH_PATCH)], check=True)
    stamp.write_text(patch_sha + "\n", encoding="utf-8")
    return src_dir


def ensure_mbedtls_source(cache_dir: Path, allow_fetch: bool) -> Path:
    src_dir = cache_dir / f"src/mbedtls-{MBEDTLS_VERSION}"
    marker = src_dir / "include/mbedtls/aes.h"
    if marker.is_file():
        return src_dir
    tarball = cache_dir / "src" / MBEDTLS_TARBALL_NAME
    if not tarball.is_file():
        if not allow_fetch:
            raise SystemExit(
                f"missing cached MbedTLS tarball {tarball} (--no-fetch-deps set); "
                "run without --no-fetch-deps or pass --mbedtls-dir"
            )
        download_verified(MBEDTLS_TARBALL_URL, tarball, MBEDTLS_TARBALL_SHA256)
    elif sha256_file(tarball) != MBEDTLS_TARBALL_SHA256:
        raise SystemExit(f"cached MbedTLS tarball {tarball} failed SHA-256 verification")

    extract_root = cache_dir / "src"
    extract_root.mkdir(parents=True, exist_ok=True)
    with tarfile.open(tarball, "r:bz2") as tf:
        for member in tf.getmembers():
            dest = (extract_root / member.name).resolve()
            if not str(dest).startswith(str(extract_root.resolve()) + os.sep) and dest != extract_root.resolve():
                raise SystemExit(f"unsafe path in MbedTLS tarball: {member.name}")
        tf.extractall(extract_root)
    if not marker.is_file():
        raise SystemExit(f"extracted MbedTLS missing {marker}")
    return src_dir


def build_mbedcrypto(
    mbedtls_src: Path,
    cache_dir: Path,
    target: str,
    sdk_name: str,
    sdk: str,
    triple: str,
) -> tuple[Path, Path]:
    build_dir = cache_dir / "build" / target / "mbedtls"
    lib_path = build_dir / "library/libmbedcrypto.a"
    stamp_path = build_dir / ".unixnu-build-stamp.json"
    expected_stamp = {
        "mbedtls_version": MBEDTLS_VERSION,
        "mbedtls_sha256": MBEDTLS_TARBALL_SHA256,
        "target": target,
        "triple": triple,
        "sdk": sdk,
    }
    if lib_path.is_file() and stamp_path.is_file():
        try:
            if json.loads(stamp_path.read_text(encoding="utf-8")) == expected_stamp:
                return mbedtls_src / "include", lib_path
        except json.JSONDecodeError:
            pass

    if build_dir.exists():
        shutil.rmtree(build_dir)
    build_dir.mkdir(parents=True, exist_ok=True)

    clang = xcrun_tool(sdk_name, "clang")
    ar = xcrun_tool(sdk_name, "ar")
    ranlib = xcrun_tool(sdk_name, "ranlib")
    arch = "arm64" if target == "host" else "arm64e"
    c_flags = f"-target {triple} -isysroot {sdk} -Os -fstack-protector-strong"

    cfg_cmd = [
        "cmake",
        "-S",
        str(mbedtls_src),
        "-B",
        str(build_dir),
        "-DCMAKE_SYSTEM_NAME=Darwin",
        "-DCMAKE_TRY_COMPILE_TARGET_TYPE=STATIC_LIBRARY",
        f"-DCMAKE_C_COMPILER={clang}",
        f"-DCMAKE_AR={ar}",
        f"-DCMAKE_RANLIB={ranlib}",
        f"-DCMAKE_OSX_SYSROOT={sdk}",
        f"-DCMAKE_OSX_ARCHITECTURES={arch}",
        "-DCMAKE_OSX_DEPLOYMENT_TARGET=",
        f"-DCMAKE_C_FLAGS={c_flags}",
        "-DENABLE_TESTING=OFF",
        "-DENABLE_PROGRAMS=OFF",
        "-DUSE_SHARED_MBEDTLS_LIBRARY=OFF",
        "-DUSE_STATIC_MBEDTLS_LIBRARY=ON",
        "-DMBEDTLS_FATAL_WARNINGS=OFF",
    ]
    if shutil.which("ninja"):
        cfg_cmd.extend(["-G", "Ninja"])
    subprocess.run(cfg_cmd, check=True)
    subprocess.run(
        ["cmake", "--build", str(build_dir), "--target", "mbedcrypto", "-j", str(os.cpu_count() or 4)],
        check=True,
    )
    if not lib_path.is_file():
        raise SystemExit(f"MbedTLS build did not produce {lib_path}")
    stamp_path.write_text(json.dumps(expected_stamp, indent=2) + "\n", encoding="utf-8")
    return mbedtls_src / "include", lib_path


def build_apple_auth_adi(
    apple_auth_src: Path,
    mbed_include: Path,
    cache_dir: Path,
    target: str,
    sdk_name: str,
    sdk: str,
    triple: str,
) -> tuple[Path, Path]:
    build_dir = cache_dir / "build" / target / "apple-auth"
    gen_inc = build_dir / "include"
    lib_path = build_dir / "libapple_auth_adi.a"
    stamp_path = build_dir / ".unixnu-build-stamp.json"
    expected_stamp = {
        "apple_auth_commit": APPLE_AUTH_COMMIT,
        "patch_sha256": sha256_file(APPLE_AUTH_PATCH),
        "target": target,
        "triple": triple,
        "sdk": sdk,
    }
    if lib_path.is_file() and (gen_inc / "apple_auth/export.h").is_file() and stamp_path.is_file():
        try:
            if json.loads(stamp_path.read_text(encoding="utf-8")) == expected_stamp:
                return gen_inc, lib_path
        except json.JSONDecodeError:
            pass

    if build_dir.exists():
        shutil.rmtree(build_dir)
    (gen_inc / "apple_auth").mkdir(parents=True, exist_ok=True)
    obj_dir = build_dir / "obj"
    obj_dir.mkdir(parents=True, exist_ok=True)
    (gen_inc / "apple_auth/export.h").write_text(STATIC_EXPORT_H, encoding="utf-8")

    clangxx = xcrun_tool(sdk_name, "clang++")
    ar = xcrun_tool(sdk_name, "ar")
    ranlib = xcrun_tool(sdk_name, "ranlib")

    common_flags = [
        clangxx,
        "-std=c++20",
        "-target",
        triple,
        "-isysroot",
        sdk,
        "-Os",
        "-fvisibility=hidden",
        "-fvisibility-inlines-hidden",
        "-fstack-protector-strong",
        "-DAPPLE_AUTH_STATIC_DEFINE",
        "-I",
        str(apple_auth_src / "include"),
        "-I",
        str(gen_inc),
        "-I",
        str(apple_auth_src / "src"),
        "-I",
        str(mbed_include),
    ]

    objs: list[Path] = []
    tasks: list[tuple[Path, Path]] = []
    for rel in APPLE_AUTH_ADI_SOURCES:
        src = apple_auth_src / rel
        if not src.is_file():
            raise SystemExit(f"missing apple-auth source file: {src}")
        obj = obj_dir / (rel.replace("/", "_") + ".o")
        objs.append(obj)
        tasks.append((src, obj))

    def _compile(pair: tuple[Path, Path]) -> None:
        src, obj = pair
        subprocess.run([*common_flags, "-c", str(src), "-o", str(obj)], check=True)

    with ThreadPoolExecutor(max_workers=min(len(tasks), os.cpu_count() or 4)) as pool:
        list(pool.map(_compile, tasks))

    subprocess.run([ar, "rcs", str(lib_path), *[str(o) for o in objs]], check=True)
    subprocess.run([ranlib, str(lib_path)], check=True)
    stamp_path.write_text(json.dumps(expected_stamp, indent=2) + "\n", encoding="utf-8")
    return gen_inc, lib_path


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
        "--deps-cache",
        type=Path,
        default=REPO_ROOT / ".cache/apple-auth-deps",
        help="Cache directory for pinned MIT apple-auth + MbedTLS sources and target archives",
    )
    parser.add_argument(
        "--apple-auth-dir",
        type=Path,
        default=None,
        help="Optional pre-existing MIT apple-auth checkout (with apple-auth-store-v1-md.patch applied)",
    )
    parser.add_argument(
        "--mbedtls-dir",
        type=Path,
        default=None,
        help="Optional pre-built MbedTLS prefix (include/ + lib/libmbedcrypto.a)",
    )
    parser.add_argument(
        "--no-fetch-deps",
        action="store_true",
        help="Do not download pinned apple-auth / MbedTLS if absent from cache",
    )
    parser.add_argument(
        "--skip-anisetted",
        action="store_true",
        help="Skip building bin/unixnu-anisetted (offline dylib/plist test mode only)",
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
    if plist_data.get("RunAtLoad") is not True or plist_data.get("KeepAlive") is not True:
        raise SystemExit("org.unixnu.anisetted.plist must enable RunAtLoad=true and KeepAlive=true by default")
    shutil.copy2(plist_src, plist_dst)
    plist_dst.chmod(0o644)

    files = {
        "lib/libunixnu_ios_auth_compat.dylib": sha256_file(dylib),
        "daemons/org.unixnu.anisetted.plist": sha256_file(plist_dst),
    }
    directories = {
        "lib": "lib",
        "daemons": "daemons",
    }
    anisetted_cdhash = None
    anisetted_entitlements: dict[str, object] = {}

    if not args.skip_anisetted:
        deps_cache = args.deps_cache.expanduser().resolve()
        allow_fetch = not args.no_fetch_deps

        if args.mbedtls_dir is not None:
            mbed_prefix = args.mbedtls_dir.expanduser().resolve()
            mbed_include = mbed_prefix / "include"
            mbed_lib = mbed_prefix / "lib/libmbedcrypto.a"
            if not mbed_lib.is_file():
                mbed_lib = mbed_prefix / "library/libmbedcrypto.a"
            if not mbed_include.is_dir() or not mbed_lib.is_file():
                raise SystemExit(f"invalid --mbedtls-dir {mbed_prefix}: need include/ and libmbedcrypto.a")
        else:
            mbed_src = ensure_mbedtls_source(deps_cache, allow_fetch=allow_fetch)
            mbed_include, mbed_lib = build_mbedcrypto(
                mbed_src, deps_cache, args.target, sdk_name, sdk, triple
            )

        if args.apple_auth_dir is not None:
            apple_auth_src = args.apple_auth_dir.expanduser().resolve()
            if not (apple_auth_src / "include/apple_auth/core.hpp").is_file():
                raise SystemExit(f"missing apple_auth headers under {apple_auth_src}")
            prebuilt = apple_auth_src / "build/libapple_auth.a"
            if prebuilt.is_file() and (apple_auth_src / "build/include/apple_auth/export.h").is_file():
                aa_gen_inc = apple_auth_src / "build/include"
                aa_lib = prebuilt
            else:
                aa_gen_inc, aa_lib = build_apple_auth_adi(
                    apple_auth_src, mbed_include, deps_cache, args.target, sdk_name, sdk, triple
                )
        else:
            apple_auth_src = ensure_apple_auth_source(deps_cache, allow_fetch=allow_fetch)
            aa_gen_inc, aa_lib = build_apple_auth_adi(
                apple_auth_src, mbed_include, deps_cache, args.target, sdk_name, sdk, triple
            )

        (out / "bin").mkdir(parents=True, exist_ok=True)
        anisetted_bin = out / "bin/unixnu-anisetted"
        subprocess.run(
            [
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
                "-DAPPLE_AUTH_STATIC_DEFINE",
                "-I",
                str(ROOT / "anisetted"),
                "-I",
                str(apple_auth_src / "include"),
                "-I",
                str(aa_gen_inc),
                "-I",
                str(mbed_include),
                str(ROOT / "anisetted/unixnu_anisetted.mm"),
                str(aa_lib),
                str(mbed_lib),
                "-framework",
                "Foundation",
                "-framework",
                "Security",
                "-o",
                str(anisetted_bin),
            ],
            check=True,
        )
        anisetted_bin.chmod(0o755)
        if args.target != "host":
            # iOS puts a daemon without this entitlement in a container.
            anisetted_entitlements = {"com.apple.private.security.no-container": True}
        anisetted_cdhash = codesign_and_hash(
            anisetted_bin,
            "org.unixnu.anisetted",
            args.pagesize,
            entitlements=anisetted_entitlements or None,
        )
        files["bin/unixnu-anisetted"] = sha256_file(anisetted_bin)
        directories["bin"] = "bin"

    report = {
        "built": True,
        "target": args.target,
        "page_size": args.pagesize,
        "cdhash": dylib_cdhash,
        "anisetted_cdhash": anisetted_cdhash,
        "entitlements": {"bin/unixnu-anisetted": anisetted_entitlements} if anisetted_cdhash else {},
        "deps": {
            "apple_auth": {"repository": APPLE_AUTH_REPO, "tag": APPLE_AUTH_TAG, "commit": APPLE_AUTH_COMMIT},
            "mbedtls": {"version": MBEDTLS_VERSION, "sha256": MBEDTLS_TARBALL_SHA256},
        },
        "directories": directories,
        "files": files,
    }
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
