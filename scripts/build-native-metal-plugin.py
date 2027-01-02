#!/usr/bin/env python3
"""Build & validate the standalone arm64e NativeAdrenoMetal.bundle from UniXNU/NativeMetal (zero m2v / zero Turnip).

Modes:
  --check-env              Verify host toolchains, SDK private IOGPU, PAC rewriter, and prebuilt
                           arm64e Mesa compiler static archives without compiling.
  --source DIR --dry-run   Ensure/check host environment, inspect NativeMetal source layout, and print build steps.
  --source DIR             Ensure Mesa compiler archives, build arm64e NativeAdrenoMetal.bundle with Switch
                           release hardening (-O3 -DNDEBUG -fno-exceptions -fno-rtti ...), seed precompiled
                           macOS 27 desktop .nmir3 shaders into Contents/Resources/air-cache, 4 KiB-page sign,
                           and run strict post-link Mach-O hygiene audit.
"""
import argparse
import collections
import concurrent.futures
import contextlib
import hashlib
import io
import json
import os
import shlex
from pathlib import Path
import plistlib
import re
import shutil
import struct
import subprocess
import sys
import tarfile
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import ios_air_specializations
from mesa_patch_identity import validate_recorded_patches

def _default_source() -> Path:
    for env_key in ('NATIVE_METAL_DIR', 'UNIXNU_NATIVEMETAL_DIR'):
        if os.environ.get(env_key):
            return Path(os.environ[env_key])
    in_tree = ROOT / 'drivers/NativeMetal'
    if in_tree.is_dir():
        return in_tree
    return ROOT.parent / 'NativeMetal'


DEFAULT_SOURCE = _default_source()
DEFAULT_PAGESIZE = int(os.environ.get('UNIXNU_PAGE_SIZE', '4096'))
if DEFAULT_PAGESIZE not in (4096, 16384):
    DEFAULT_PAGESIZE = 4096
DEFAULT_TARGET = 'macos27'
DEFAULT_OUT = ROOT / 'build/native-metal-plugin-macos27/NativeAdrenoMetal.bundle'
DEFAULT_MESA_ARM64E = ROOT / 'build/mesa-tu-macos27'
DEFAULT_MESA_HOST = ROOT / 'build/mesa-compiler-host'
DEFAULT_MESA_SRC = ROOT / '.cache/mesa-work'
DEFAULT_WORK = ROOT / 'build/native-metal-v2-work'
DEFAULT_SEED_CACHE_DIR = ROOT / 'build/native-metal-air-seed-macos27'
DEFAULT_IOS_SEED_CACHE_DIR = ROOT / 'build/native-metal-air-seed-ios27'
# Specialized compiles recorded on a device with NM_AIR_HARVEST_FC_LOG, one JSON object per line.
IOS_FC_MANIFEST = ROOT / 'scripts/data/ios-air-fc-manifest.jsonl'
MACOS27_PROFILE = ROOT / 'profiles/os/macos-27.3-26C5035r/profile.toml'
EXPECTED_MESA_COMMIT = '85fda3b36405bcaea8bffc64aa4f2651dc90770d'
TRIPLE = 'arm64e-apple-macos27.0'
RUST_TRIPLE = 'arm64e-apple-darwin'
TARGET_CONFIG = {
    'macos27': {
        'sdk': 'macosx',
        'triple': 'arm64e-apple-macos27.0',
        'rust_triple': 'arm64e-apple-darwin',
        'deploy_env': 'MACOSX_DEPLOYMENT_TARGET',
        'deploy_ver': '27.0',
        'default_out': ROOT / 'build/native-metal-plugin-macos27/NativeAdrenoMetal.bundle',
        'default_mesa': ROOT / 'build/mesa-tu-macos27',
        'mesa_src': DEFAULT_MESA_SRC,
        'mesa_host': DEFAULT_MESA_HOST,
        'mesa_inputs': ROOT / 'scripts/data/adreno-compiler-inputs.json',
        'default_work': ROOT / 'build/native-metal-v2-work',
        'macos': True,
    },
    'ios27': {
        'sdk': 'iphoneos',
        'triple': 'arm64e-apple-ios27.0',
        'rust_triple': 'arm64e-apple-ios',
        'deploy_env': 'IPHONEOS_DEPLOYMENT_TARGET',
        'deploy_ver': '27.0',
        'default_out': ROOT / 'build/native-metal-plugin-ios27/NativeAdrenoMetal.bundle',
        # The shader compiler alone, from its own Mesa revision: no Turnip.
        'default_mesa': ROOT / 'build/mesa-compiler-ios27',
        'mesa_src': ROOT / '.cache/mesa-compiler-work',
        'mesa_host': ROOT / 'build/mesa-compiler-ios27-host',
        'mesa_inputs': ROOT / 'scripts/data/ios-shader-compiler-inputs.json',
        'default_work': ROOT / 'build/native-metal-v2-work-ios27',
        'macos': False,
    },
}
RUST_WORKSPACE_CRATES = (
    'native-metal-schema',
    'metal-plan',
    'backend-xnu-adreno',
    'native-metal-v2-ffi',
)

# Core macOS 27 desktop compositor, UI, browser, photo, and media frameworks whose static fc=0 AIR shaders are
# pre-seeded into Contents/Resources/air-cache from the IPSW OS image so WindowServer / Safari / Photos / Finder
# hit precompiled .nmir3 on cold boot (missing directories are skipped; slices are SHA-256 deduplicated).
CORE_DESKTOP_FRAMEWORK_RELPATHS = (
    'System/Library/PrivateFrameworks/SkyLight.framework',
    'System/Library/Frameworks/QuartzCore.framework',
    'System/Library/PrivateFrameworks/RenderBox.framework',
    'System/Library/Frameworks/CoreImage.framework',
    'System/Library/PrivateFrameworks/MediaCoreUI.framework',
    'System/Library/Frameworks/MediaCoreUI.framework',
    'System/Library/PrivateFrameworks/CoreUI.framework',
    'System/Library/PrivateFrameworks/IconRendering.framework',
    'System/Library/Frameworks/SwiftUI.framework',
    'System/Library/PrivateFrameworks/SwiftUI.framework',
    'System/Library/Frameworks/WebKit.framework',
    'System/Library/PrivateFrameworks/WebKit.framework',
    'System/Library/Frameworks/WebCore.framework',
    'System/Library/PrivateFrameworks/WebCore.framework',
    'System/Cryptexes/OS/System/Library/Frameworks/WebKit.framework',
    'System/Cryptexes/OS/System/Library/PrivateFrameworks/WebCore.framework',
    'System/Library/PrivateFrameworks/NeutrinoCore.framework',
    'System/Library/PrivateFrameworks/PhotoImaging.framework',
    'System/Library/PrivateFrameworks/PhotosUICore.framework',
    'System/Library/Frameworks/VideoToolbox.framework',
    'System/Library/Frameworks/CoreMedia.framework',
)

# --ios-air-cache compiles every shader library of the system image and its applications, except the ones named here: machine learning,
# photogrammetry and developer tools, thousands of kernels that no interface uses.
CORE_IOS_FRAMEWORK_RELPATHS = (
    'System/Library',
    'System/Cryptexes/OS/System/Library',
    'Applications',
)
IOS_AIR_EXCLUDED = (
    'AccelerateGPU.framework', 'CorePhotogrammetry.framework', 'CoreRE3DGSFoundation.framework', 'Espresso.framework', 'GESS.framework',
    'GPUCompiler.framework', 'GPUToolsCapture.framework', 'GPUToolsReplay.framework', 'MLCompute.framework', 'MPSNDArray.framework',
    'MPSNeuralNetwork.framework', 'MPSRayIntersector.framework', 'MetalTools.framework', 'Morpheus.framework',
)

# Only Mesa compiler/IR3 static archives — strictly NO src/vulkan/** or libvulkan_freedreno.dylib!
MESA_COMPILER_ARCHIVES = (
    'src/freedreno/ir3/libfreedreno_ir3.a',
    'src/freedreno/isa/libir3encode.a',
    'src/freedreno/isa/libir3decode.a',
    'src/freedreno/common/libfreedreno_common.a',
    'src/freedreno/fdl/libfreedreno_layout.a',
    'src/compiler/spirv/libvtn.a',
    'src/compiler/nir/libnir.a',
    'src/compiler/libcompiler.a',
    'src/compiler/isaspec/libisaspec.a',
    'src/util/libmesa_util.a',
    'src/c11/impl/libmesa_util_c11.a',
    'src/util/libmesa_util_simd.a',
    'src/util/blake3/libblake3.a',
    'src/util/libxmlconfig.a',
)

PAC_RENAMES = {
    '_pthread_create': '_nmb_pac_pthread_create',
    '__tlv_atexit': '_nmb_pac_tlv_atexit',
    '_atexit': '_nmb_pac_atexit',
    '___cxa_atexit': '_nmb_pac_cxa_atexit',
    '__dyld_register_func_for_add_image': '_nmb_pac_dyld_register_func_for_add_image',
    '__Unwind_Backtrace': '_nmb_pac_Unwind_Backtrace',
    '_dlsym': '_nmb_pac_dlsym',
}

FORBIDDEN_DYLIB_PATTERNS = (
    'libvulkan',
    'metal2vulkan',
    'freedreno',
    'turnip',
    'm2v',
)

FORBIDDEN_SYMBOL_REGEXES = (
    re.compile(r'metal2vulkan_runtime', re.I),
    re.compile(r'^_?vk(Create|Destroy|Allocate|Free|Queue|Cmd|GetInstanceProcAddr|GetDeviceProcAddr|_icd)'),
    re.compile(r'^_?tu_(device|queue|cmd|cs|bo|image|pipeline|shader|shader_compile|vk)'),
)

OBJC_SYNC_SYMBOLS = frozenset(('_objc_sync_enter', '_objc_sync_exit'))
CXX_OBJC_PERSONALITY_SYMBOLS = frozenset(('___gxx_personality_v0', '___objc_personality_v0'))


def require(ok, msg):
    if not ok:
        raise SystemExit('[ERROR] ' + msg)


def capture(cmd, env=None):
    return subprocess.check_output([str(c) for c in cmd], text=True, env=env).strip()


def run(cmd, env=None, cwd=None):
    print('+', ' '.join(map(str, cmd)), flush=True)
    subprocess.run([str(c) for c in cmd], check=True, env=env, cwd=cwd)


def find_tool(name, extra_paths=()):
    for cand in (*extra_paths, shutil.which(name) or ''):
        if cand and Path(cand).is_file():
            return str(Path(cand))
    return None


def clean_compiler_env(base_env=None):
    src = os.environ if base_env is None else base_env
    return {k: v for k, v in src.items()
            if not k.startswith(('IR3_', 'FD_MESA_', 'NIR_', 'MESA_SHADER_', 'TU_'))}


def resolve_rust_toolchain(rustup: str | None) -> str | None:
    """Resolve Rust toolchain for -Z build-std: env override > installed 1.98.0 > active default."""
    override = os.environ.get('UNIXNU_RUST_TOOLCHAIN', '').strip()
    if override:
        return override
    if rustup:
        try:
            installed = capture([rustup, 'toolchain', 'list']).splitlines()
            if any(line.startswith('1.98.0') for line in installed):
                return '1.98.0'
        except Exception:
            pass
    return None


def compute_rust_source_stamp(source: Path, driver_rev: str, rust_crate: str = 'native-metal-v2-ffi',
                              rust_triple: str = RUST_TRIPLE) -> dict:
    """Compute a content-addressed stamp over NativeMetal Rust sources and Cargo manifests.

    Switching git worktrees or restoring files whose mtimes predate a previous build's
    cargo-target artifacts would otherwise let cargo reuse stale rlibs/staticlibs.
    """
    resolved_source = source.resolve()
    tracked_files: list[Path] = []
    for root_file in (
        resolved_source / 'Cargo.toml',
        resolved_source / 'Cargo.lock',
        resolved_source / '.cargo/config.toml',
        resolved_source / '.cargo/config',
    ):
        if root_file.is_file():
            tracked_files.append(root_file)
    for sub_rel in ('rust', 'schema/rust'):
        sub_dir = resolved_source / sub_rel
        if not sub_dir.is_dir():
            continue
        for p in sorted(sub_dir.rglob('*')):
            if not p.is_file():
                continue
            rel_parts = p.relative_to(resolved_source).parts
            if 'target' in rel_parts or '.git' in rel_parts:
                continue
            if p.suffix == '.rs' or p.name in ('Cargo.toml', 'Cargo.lock'):
                tracked_files.append(p)

    hasher = hashlib.sha256()
    seen_rels: set[str] = set()
    for p in sorted(tracked_files, key=lambda item: item.relative_to(resolved_source).as_posix()):
        rel_posix = p.relative_to(resolved_source).as_posix()
        if rel_posix in seen_rels:
            continue
        seen_rels.add(rel_posix)
        data = p.read_bytes()
        hasher.update(f'{rel_posix}\0{len(data)}\0'.encode())
        hasher.update(data)

    return {
        'source': str(resolved_source),
        'driver_rev': driver_rev,
        'rust_triple': rust_triple,
        'rust_crate': rust_crate,
        'content_sha256': hasher.hexdigest(),
    }


def ensure_fresh_rust_workspace(work: Path, cargo: str, rust_manifest: Path, cargo_target: Path,
                                source: Path, driver_rev: str, rust_crate: str,
                                cargo_env: dict, *, rust_triple: str = RUST_TRIPLE,
                                rust_toolchain: str | None = '1.98.0') -> tuple[Path, dict]:
    """Clean NativeMetal workspace Rust crates when source tree, revision, or Rust content changes."""
    stamp_path = work / 'rust-source-stamp.json'
    current_stamp = compute_rust_source_stamp(source, driver_rev, rust_crate, rust_triple=rust_triple)
    prev_stamp = None
    if stamp_path.is_file():
        try:
            prev_stamp = json.loads(stamp_path.read_text())
        except Exception:
            prev_stamp = None

    if prev_stamp != current_stamp:
        stamp_path.unlink(missing_ok=True)
        if cargo_target.exists():
            crates = list(RUST_WORKSPACE_CRATES)
            if rust_crate not in crates:
                crates.append(rust_crate)
            pkg_args = [arg for pkg in crates for arg in ('-p', pkg)]
            tc_args = [f'+{rust_toolchain}'] if rust_toolchain else []
            run([cargo, *tc_args, 'clean', '--release', '--target', rust_triple,
                 '--manifest-path', rust_manifest, '--target-dir', cargo_target, *pkg_args],
                env=cargo_env)
    return stamp_path, current_stamp


def compiler_flag_sets(sdk: str, debug: bool = False, target: str = DEFAULT_TARGET):
    """Return (c_flags, cxx_flags, objcxx_flags) for arm64e plugin TUs.

    Release mode matches Switch (0ec74620 / b95bd0c1) and build-adreno-metal-plugin.py (837be218):
    -O3 -DNDEBUG, disabled C++/ObjC/ARC exceptions, disabled unwind tables & RTTI & stack protector,
    hidden inline visibility, and direct _objc_msgSend calls (zero __objc_stubs).
    """
    triple = TARGET_CONFIG[target]['triple']
    base = ['-target', triple, '-isysroot', sdk]
    extra_arch = shlex.split(os.environ.get('NM_ARCH_FLAGS', ''))
    if extra_arch:
        base.extend(extra_arch)
    if debug:
        dbg = [*base, '-O2', '-g', '-fstack-protector-strong']
        return list(dbg), list(dbg), list(dbg)

    c_flags = [
        *base,
        '-O3', '-DNDEBUG',
        '-fno-exceptions',
        '-fno-unwind-tables', '-fno-asynchronous-unwind-tables',
        '-fno-stack-protector',
    ]
    cxx_flags = [
        *base,
        '-O3', '-DNDEBUG',
        '-fno-exceptions', '-fno-cxx-exceptions',
        '-fno-unwind-tables', '-fno-asynchronous-unwind-tables',
        '-fno-rtti', '-fno-stack-protector',
        '-fvisibility-inlines-hidden',
    ]
    objcxx_flags = [
        *cxx_flags,
        '-fno-objc-exceptions', '-fno-objc-arc-exceptions',
        '-fno-objc-msgsend-selector-stubs',
    ]
    return c_flags, cxx_flags, objcxx_flags


def extract_mtlb_slice(path: Path) -> bytes | None:
    """Extract the highest-version AIR MTLB slice from a raw MTLB or FAT32 (0xcafebabe) .metallib file.

    Returns None for non-MTLB files or precompiled Apple GPU binary archives lacking an AIR MTLB slice,
    matching NativeMetal/cpp/air-to-nir/src/mtlb_parser.cpp slice selection without reading 100+ MiB GPU slices.
    """
    try:
        size = path.stat().st_size
    except OSError:
        return None
    if size < 88:
        return None
    with path.open('rb') as f:
        hdr = f.read(8)
        if len(hdr) < 8:
            return None
        if hdr[:4] == b'MTLB':
            f.seek(0)
            return f.read()
        magic_be, nfat = struct.unpack('>II', hdr)
        if magic_be != 0xcafebabe or nfat == 0 or nfat > 64 or 8 + nfat * 20 > size:
            return None
        archs = f.read(nfat * 20)
        if len(archs) != nfat * 20:
            return None
        best_ver = None
        best_range = None
        for i in range(nfat):
            _, _, off, sz, _ = struct.unpack_from('>IIIII', archs, i * 20)
            if sz < 88 or off + sz > size:
                continue
            f.seek(off)
            shdr = f.read(16)
            if len(shdr) < 16 or shdr[:4] != b'MTLB':
                continue
            vmaj, vmin = struct.unpack_from('<HH', shdr, 6)
            omaj, omin = struct.unpack_from('<HH', shdr, 12)
            ver = (vmaj, vmin, omaj, omin)
            if best_ver is None or ver > best_ver:
                best_ver = ver
                best_range = (off, sz)
        if best_range is None:
            return None
        f.seek(best_range[0])
        return f.read(best_range[1])


MESA_TARGET = DEFAULT_TARGET
# Freedreno's Vulkan driver brings the IR3 compiler into the build; only MESA_COMPILER_ARCHIVES are made.
COMPILER_MESA_OPTIONS = (
    '-Dgallium-drivers=', '-Dvulkan-drivers=freedreno', '-Dfreedreno-kmds=kgsl', '-Dplatforms=macos',
    '-Dglx=disabled', '-Degl=disabled', '-Dgbm=disabled', '-Dopengl=false', '-Dgles1=disabled', '-Dgles2=disabled',
    '-Dllvm=disabled', '-Dxmlconfig=disabled', '-Dshader-cache=enabled', '-Dtools=', '-Dbuild-tests=false',
    '-Dvideo-codecs=', '-Dvulkan-layers=', '-Dlibunwind=disabled', '-Dlmsensors=disabled', '-Dvalgrind=disabled',
    '-Dexpat=disabled', '-Dzstd=disabled', '-Dbuildtype=release', '-Db_ndebug=true',
)


def mesa_pins() -> dict:
    """The Mesa revision and patches of the target being built (main sets MESA_TARGET)."""
    return json.loads(TARGET_CONFIG[MESA_TARGET]['mesa_inputs'].read_text())


def expected_mesa_commit() -> str:
    return EXPECTED_MESA_COMMIT if TARGET_CONFIG[MESA_TARGET]['macos'] else mesa_pins()['mesa']['commit']


def configure_compiler_mesa(out: Path, mesa_src: Path, target: str, env: dict):
    """Meson configuration for the compiler archives alone, cross-compiled for the target."""
    cfg = TARGET_CONFIG[target]
    find = lambda tool: capture(['xcrun', '--sdk', cfg['sdk'], '--find', tool])
    flags = ['-target', cfg['triple'], '-isysroot', capture(['xcrun', '--sdk', cfg['sdk'], '--show-sdk-path']), '-fstack-protector-strong']
    cross = out.with_suffix('.cross')
    cross.parent.mkdir(parents=True, exist_ok=True)
    cross.write_text(
        ''.join(f'{k} = {find(t)!r}\n' if k else t for k, t in (('', '[binaries]\n'), ('c', 'clang'), ('cpp', 'clang++'), ('objc', 'clang'),
                                                              ('ar', 'ar'), ('strip', 'strip'))) +
        "pkg-config = '/usr/bin/false'\n[host_machine]\nsystem = 'darwin'\ncpu_family = 'aarch64'\ncpu = 'arm64'\nendian = 'little'\n"
        '[properties]\nneeds_exe_wrapper = true\n[built-in options]\n' +
        ''.join(f'{k} = {flags!r}\n' for k in ('c_args', 'cpp_args', 'objc_args', 'c_link_args', 'cpp_link_args', 'objc_link_args')))
    env = dict(env, CC=find('clang'), CXX=find('clang++'), CFLAGS='', CXXFLAGS='', CPPFLAGS='', LDFLAGS='')
    run([ROOT / '.cache/mesa-venv/bin/meson', 'setup', out, mesa_src, '--wrap-mode=nodownload', '--cross-file', cross, *COMPILER_MESA_OPTIONS], env=env)


def refresh_mesa_patches(mesa_src: Path, pins: dict):
    """Bring a reused Mesa tree to the recorded patches.

    Ninja rebuilds from whatever the tree contains, and CI restores the tree and both build directories by key
    prefix, so a changed patch list has to be applied here. Local edits go to `git stash`.
    """
    stamp = mesa_src / '.git/unixnu-patches'
    want = mesa_patches_digest()
    if stamp.is_file() and stamp.read_text().strip() == want:
        return
    if capture(['git', '-C', mesa_src, 'status', '--porcelain']):
        run(['git', '-C', mesa_src, '-c', 'user.name=unixnu', '-c', 'user.email=unixnu@localhost',
             'stash', 'push', '--include-untracked', '-m', 'UniXNU Mesa patches before ' + want[:12]])
    for patch in pins['patches']:
        run(['git', '-C', mesa_src, 'apply', ROOT / patch])
    stamp.write_text(want + '\n')


def link_bison():
    """Put a Bison new enough for the IR3 parser first in the path of the Mesa builds."""
    tools = ROOT / '.cache/mesa-tools/bin'
    tools.mkdir(parents=True, exist_ok=True)
    for candidate in (shutil.which('bison'), '/opt/homebrew/opt/bison/bin/bison', '/usr/local/opt/bison/bin/bison'):
        if not candidate or not Path(candidate).is_file():
            continue
        version = re.search(r'\b(\d+)\.(\d+)', capture([candidate, '--version']))
        if version and tuple(map(int, version.groups())) >= (3, 7):
            link = tools / 'bison'
            if link.resolve() != Path(candidate).resolve():
                link.unlink(missing_ok=True)
                link.symlink_to(Path(candidate).resolve())
            return
    raise SystemExit('Bison 3.7 or newer is required by the IR3 parser (brew install bison)')


def ensure_mesa_compiler_archives(mesa_arm64e: Path, mesa_src: Path, target: str = DEFAULT_TARGET):
    """Ensure pinned Mesa source, Meson target configuration, and the 14 compiler archives exist."""
    pins = mesa_pins()
    managed = TARGET_CONFIG[target]['mesa_src'].resolve()
    if not (mesa_src / '.git').exists():
        mesa_src.mkdir(parents=True, exist_ok=True)
        run(['git', 'init', '-q', mesa_src])
        run(['git', '-C', mesa_src, 'fetch', '--depth=1',
             pins['mesa'].get('mirror', pins['mesa']['repository']), pins['mesa']['commit']])
        run(['git', '-C', mesa_src, 'checkout', '--detach', 'FETCH_HEAD'])
        refresh_mesa_patches(mesa_src, pins)
    elif mesa_src.resolve() == managed:
        refresh_mesa_patches(mesa_src, pins)
    mesa_rev = capture(['git', '-C', mesa_src, 'rev-parse', 'HEAD'])
    require(mesa_rev == expected_mesa_commit(),
            f'{mesa_src}: Mesa HEAD {mesa_rev} != expected {expected_mesa_commit()}')

    venv = ROOT / '.cache/mesa-venv'
    venv_py = venv / 'bin/python'
    if not venv_py.is_file():
        run([sys.executable, '-m', 'venv', venv])
    deps_ok = subprocess.run(
        [str(venv_py), '-c', 'import mesonbuild, mako, markupsafe, packaging, yaml, ply'],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    ).returncode == 0
    if not deps_ok:
        run([venv_py, '-m', 'pip', 'install', '-r', ROOT / 'scripts/requirements-adreno-compiler.txt'])

    ninja_env = clean_compiler_env()
    ninja_env['PATH'] = f"{ROOT / '.cache/mesa-tools/bin'}:{venv / 'bin'}:{ninja_env.get('PATH', '')}"
    if not (mesa_arm64e / 'build.ninja').is_file() and not TARGET_CONFIG[target]['macos']:
        link_bison()
        configure_compiler_mesa(mesa_arm64e, mesa_src, target, ninja_env)
    elif not (mesa_arm64e / 'build.ninja').is_file():
        # build-turnip-darwin.py validates recorded patches when configuring ROOT/.cache/mesa-work.
        if mesa_src.resolve() == DEFAULT_MESA_SRC.resolve():
            diff = subprocess.check_output(['git', '-C', str(mesa_src), 'diff', 'HEAD', '--binary'])
            if not diff:
                for patch in pins['patches']:
                    run(['git', '-C', mesa_src, 'apply', ROOT / patch])
            validate_recorded_patches(ROOT, mesa_src, pins)
        run([sys.executable, ROOT / 'scripts/build-turnip-darwin.py', '--target', target, '--configure-only'])

    run(['ninja', '-C', mesa_arm64e, *MESA_COMPILER_ARCHIVES], env=ninja_env)


def ensure_host_mesa_compiler_archives(mesa_host: Path, mesa_src: Path, tools: dict):
    """Ensure host-architecture Mesa compiler static archives exist for offline .nmir3 precompilation."""
    venv = ROOT / '.cache/mesa-venv'
    ninja_env = clean_compiler_env()
    ninja_env['PATH'] = f"{ROOT / '.cache/mesa-tools/bin'}:{venv / 'bin'}:{ninja_env.get('PATH', '')}"
    ninja_env.update(CC=tools['clang'], CXX=tools['clang++'], SDKROOT=tools['sdk'])
    if not (mesa_host / 'build.ninja').is_file():
        mesa_host.mkdir(parents=True, exist_ok=True)
        opts = COMPILER_MESA_OPTIONS if not TARGET_CONFIG[MESA_TARGET]['macos'] else [
            '-Dgallium-drivers=', '-Dvulkan-drivers=freedreno', '-Dfreedreno-kmds=darwin',
            f'-Dtu-darwin-abi-dir={ROOT / "drivers/Adreno740"}', '-Dplatforms=macos',
            '-Dglx=disabled', '-Degl=disabled', '-Dgbm=disabled', '-Dopengl=false',
            '-Dgles1=disabled', '-Dgles2=disabled', '-Dllvm=disabled', '-Dshared-glapi=disabled',
            '-Dxmlconfig=disabled', '-Dshader-cache=enabled', '-Dtools=', '-Dbuild-tests=false',
            '-Dvideo-codecs=', '-Dvulkan-layers=', '-Dlibunwind=disabled', '-Dlmsensors=disabled',
            '-Dvalgrind=disabled', '-Dexpat=disabled', '-Dzstd=disabled',
            '-Dbuildtype=release', '-Db_ndebug=true',
        ]
        run([venv / 'bin/meson', 'setup', mesa_host, mesa_src, '--wrap-mode=nodownload', *opts], env=ninja_env)
    run(['ninja', '-C', mesa_host, *MESA_COMPILER_ARCHIVES], env=ninja_env)


def _macos27_root_build_version(root: Path) -> str | None:
    sv = root / 'System/Library/CoreServices/SystemVersion.plist'
    if not sv.is_file():
        return None
    try:
        info = plistlib.loads(sv.read_bytes())
        return str(info.get('ProductBuildVersion', ''))
    except Exception:
        return None


def _discover_cached_ipsw_os_dmg(expected_sha256: str, expected_build: str) -> Path | None:
    candidates = []
    if os.environ.get('UNIXNU_OUT'):
        candidates.append(Path(os.environ['UNIXNU_OUT']) / 'ipsw' / expected_build)
    candidates.extend((
        Path('/Volumes/UniXNUBuild/unixnu-out/ipsw') / expected_build,
        ROOT / 'out/ipsw' / expected_build,
    ))
    for ipsw_dir in candidates:
        if not ipsw_dir.is_dir():
            continue
        for meta_path in sorted(ipsw_dir.glob('*.dmg.json')):
            try:
                meta = json.loads(meta_path.read_text())
            except Exception:
                continue
            if meta.get('sha256') == expected_sha256:
                dmg = meta_path.with_suffix('')
                if dmg.is_file():
                    return dmg
    return None


@contextlib.contextmanager
def resolve_macos27_os_root(explicit_os_root: Path | None):
    """Yield a read-only macOS 27.3 OS root (explicit path, existing read-only mount, or cached IPSW DMG), or None."""
    if explicit_os_root is not None:
        require(explicit_os_root.is_dir(), f'--os-root directory not found: {explicit_os_root}')
        yield explicit_os_root
        return

    expected_build = '26C5035r'
    expected_sha = ''
    if MACOS27_PROFILE.is_file():
        prof = tomllib.loads(MACOS27_PROFILE.read_text())
        expected_build = prof.get('ipsw', {}).get('build', expected_build)
        expected_sha = prof.get('root', {}).get('os_image_sha256', '')

    # 1. Reuse an already read-only attached macOS 27.3 OS image (e.g. build-boot-runtime.py's os_mount).
    try:
        info = plistlib.loads(subprocess.check_output(['hdiutil', 'info', '-plist']))
    except Exception:
        info = {}
    for entry in info.get('images', []):
        if entry.get('writeable', True):
            continue
        for se in entry.get('system-entities', []):
            mp = se.get('mount-point')
            if mp and _macos27_root_build_version(Path(mp)) == expected_build:
                yield Path(mp)
                return

    # 2. Attach cached IPSW OS DMG read-only if present on the build disk.
    dmg = _discover_cached_ipsw_os_dmg(expected_sha, expected_build) if expected_sha else None
    if dmg is None:
        yield None
        return

    with tempfile.TemporaryDirectory(prefix='unixnu-nm-os-') as td:
        mnt = Path(td) / 'os-mount'
        mnt.mkdir()
        attached = plistlib.loads(subprocess.check_output([
            'hdiutil', 'attach', '-readonly', '-nobrowse', '-mountpoint', str(mnt), '-plist', str(dmg)
        ]))
        device = attached['system-entities'][0]['dev-entry']
        try:
            yield mnt
        finally:
            run(['hdiutil', 'detach', device])


def mesa_patches_digest() -> str:
    """Digest of the recorded Mesa patches, in the order they are applied."""
    pins = mesa_pins()
    digest = hashlib.sha256()
    for patch in pins['patches']:
        digest.update(hashlib.sha256((ROOT / patch).read_bytes()).digest())
    return digest.hexdigest()


def air_compiler_build_id(source: Path) -> str:
    """NM_AIR_BUILD_ID: every input that decides the IR3 output, for the device driver and the seed worker alike."""
    air_dir = source / 'cpp/air-to-nir'
    digest = hashlib.sha256((expected_mesa_commit() + mesa_patches_digest()).encode())
    for p in sorted([*(air_dir / 'src').glob('*.cpp'), *(air_dir / 'src').glob('*.h*'),
                     *(air_dir / 'include/air_to_nir').glob('*.h*')]):
        digest.update(p.relative_to(source).as_posix().encode())
        digest.update(hashlib.sha256(p.read_bytes()).digest())
    return digest.hexdigest()[:16]


def _is_u32(val: object) -> bool:
    return isinstance(val, int) and not isinstance(val, bool) and 0 <= val <= 0xFFFFFFFF


def _validate_fc_manifest_entry(entry: object, path: Path, idx: int) -> None:
    require(isinstance(entry, dict) and bool(entry),
            f'--fc-manifest {path}: entry {idx} must be a non-empty JSON object')
    fn = ''
    metallib_sha256 = ''
    for key, val in entry.items():
        if key == 'metallib_sha256':
            require(isinstance(val, str), f'--fc-manifest {path}: entry {idx} "metallib_sha256" must be a string')
            metallib_sha256 = val.lower()
        elif key in ('fn', 'function_name'):
            require(isinstance(val, str), f'--fc-manifest {path}: entry {idx} "{key}" must be a string')
            fn = val
        elif key == 'flags':
            require(_is_u32(val), f'--fc-manifest {path}: entry {idx} "flags" must be a uint32')
        elif key == 'local_size':
            require(isinstance(val, list) and len(val) == 3 and all(_is_u32(x) for x in val),
                    f'--fc-manifest {path}: entry {idx} "local_size" must be a list of 3 uint32 values')
        elif key == 'fcs':
            require(isinstance(val, list), f'--fc-manifest {path}: entry {idx} "fcs" must be a list')
            for fc_idx, fc in enumerate(val):
                require(
                    isinstance(fc, list) and len(fc) == 3 and _is_u32(fc[0]) and _is_u32(fc[1])
                    and isinstance(fc[2], str) and len(fc[2]) % 2 == 0 and len(fc[2]) <= 32
                    and all(c in '0123456789abcdefABCDEF' for c in fc[2]),
                    f'--fc-manifest {path}: entry {idx} fcs[{fc_idx}] must be [u32, u32, hex<=32]',
                )
    require(bool(fn), f'--fc-manifest {path}: entry {idx} missing non-empty "fn" or "function_name"')
    require(metallib_sha256 == '*' or len(metallib_sha256) == 64,
            f'--fc-manifest {path}: entry {idx} "metallib_sha256" must be "*" or 64 characters')


def validate_fc_manifest(path: Path) -> bytes:
    """Validate an --fc-manifest file (JSON array, {"entries":[...]}, or JSONL) and return its raw bytes."""
    path = Path(path)
    require(path.exists(), f'--fc-manifest file not found: {path}')
    require(path.is_file(), f'--fc-manifest must be a regular file: {path}')
    try:
        raw = path.read_bytes()
    except OSError as exc:
        require(False, f'Cannot read --fc-manifest {path}: {exc}')
    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError as exc:
        require(False, f'--fc-manifest is not valid UTF-8 ({path}): {exc}')

    decoder = json.JSONDecoder()
    n = len(text)
    pos = 0
    while pos < n and text[pos] in ' \t\r\n':
        pos += 1
    if pos >= n:
        return raw

    first = text[pos]
    if first == '[':
        try:
            arr, end = decoder.raw_decode(text, pos)
        except json.JSONDecodeError as exc:
            require(False, f'--fc-manifest {path}: invalid JSON array: {exc}')
        require(not text[end:].strip(), f'--fc-manifest {path}: unexpected trailing content after JSON array')
        require(isinstance(arr, list), f'--fc-manifest {path}: expected JSON array')
        for idx, entry in enumerate(arr):
            _validate_fc_manifest_entry(entry, path, idx)
        return raw

    if first == '{':
        try:
            first_obj, end = decoder.raw_decode(text, pos)
        except json.JSONDecodeError as exc:
            require(False, f'--fc-manifest {path}: invalid JSON object: {exc}')
        if isinstance(first_obj, dict) and first_obj and next(iter(first_obj)) == 'entries':
            require(not text[end:].strip(), f'--fc-manifest {path}: unexpected trailing content after wrapper object')
            entries = first_obj['entries']
            require(isinstance(entries, list), f'--fc-manifest {path}: "entries" must be a JSON array')
            for idx, entry in enumerate(entries):
                _validate_fc_manifest_entry(entry, path, idx)
            return raw

        _validate_fc_manifest_entry(first_obj, path, 0)
        idx = 1
        pos = end
        while True:
            while pos < n and text[pos] in ' \t\r\n':
                pos += 1
            if pos >= n:
                break
            require(text[pos] == '{', f'--fc-manifest {path}: entry {idx} must be a JSON object')
            try:
                obj, pos = decoder.raw_decode(text, pos)
            except json.JSONDecodeError as exc:
                require(False, f'--fc-manifest {path}: invalid JSONL object at entry {idx}: {exc}')
            _validate_fc_manifest_entry(obj, path, idx)
            idx += 1
        return raw

    require(False, f'--fc-manifest {path}: expected JSON array, {{"entries":[...]}}, or JSONL objects')
    return raw


def ensure_desktop_seed_air_cache_tar(source: Path, mesa_src: Path, mesa_host: Path,
                                      tools: dict, explicit_os_root: Path | None,
                                      seed_cache_dir: Path = DEFAULT_SEED_CACHE_DIR,
                                      framework_relpaths: tuple[str, ...] = CORE_DESKTOP_FRAMEWORK_RELPATHS,
                                      require_explicit_os_root: bool = False,
                                      fc_manifest: Path | None = None) -> Path | None:
    """Build or reuse a deterministic .nmir3 seed tar.gz for the configured OS frameworks."""
    fc_manifest_bytes = validate_fc_manifest(fc_manifest) if fc_manifest is not None else None
    air_dir = source / 'cpp/air-to-nir'
    precomp_cpp = air_dir / 'tools/nm_air_precompile.cpp'
    air_srcs = sorted((air_dir / 'src').glob('*.cpp')) if (air_dir / 'src').is_dir() else []
    if not precomp_cpp.is_file() or not air_srcs:
        return None
    if require_explicit_os_root and explicit_os_root is None:
        print('[INFO] --ios-air-cache requested without --os-root; skipping automatic iOS .nmir3 seed cache',
              flush=True)
        return None

    build_id = air_compiler_build_id(source)
    fc_manifests = [IOS_FC_MANIFEST] if require_explicit_os_root and IOS_FC_MANIFEST.is_file() else []
    compiler_hash = hashlib.sha256(build_id.encode())
    for p in [precomp_cpp, *fc_manifests]:
        compiler_hash.update(p.read_bytes())

    with resolve_macos27_os_root(explicit_os_root) as os_root:
        if os_root is None:
            print('[INFO] No macOS 27.3 OS image mounted or cached; skipping automatic .nmir3 desktop seed cache',
                  flush=True)
            return None

        slices_by_sha: dict[str, tuple[str, bytes]] = {}
        digests_by_dir: dict[Path, list[str]] = {}
        for rel_fw in framework_relpaths:
            fw_dir = os_root / rel_fw
            if not fw_dir.is_dir():
                continue
            for ml in sorted(fw_dir.rglob('*.metallib')):
                if not ml.is_file() or require_explicit_os_root and any(part in IOS_AIR_EXCLUDED for part in ml.parts):
                    continue
                sl = extract_mtlb_slice(ml)
                if sl is None:
                    continue
                digest = hashlib.sha256(sl).hexdigest()
                digests_by_dir.setdefault(ml.parent, []).append(digest)
                if digest not in slices_by_sha:
                    slices_by_sha[digest] = (ml.relative_to(os_root).as_posix(), sl)

        if not slices_by_sha:
            require(explicit_os_root is None,
                    f'No AIR MTLB desktop .metallib files found under --os-root {os_root}')
            return None

        # The function constant values that the OS uses come from the archives it ships for the GPU of V57AP.
        specialized = ios_air_specializations.manifest(
            (archive, digests)
            for directory, digests in digests_by_dir.items()
            for archive in ios_air_specializations.archives(directory)) if require_explicit_os_root else []

        seed_key_hasher = compiler_hash.copy()
        seed_key_hasher.update('\n'.join(specialized).encode())
        for digest in sorted(slices_by_sha):
            seed_key_hasher.update(digest.encode())
        fc_manifest_sha256 = None
        if fc_manifest_bytes is not None:
            fc_manifest_sha256 = hashlib.sha256(fc_manifest_bytes).hexdigest()
            seed_key_hasher.update(b'\0fc-manifest\0')
            seed_key_hasher.update(fc_manifest_bytes)
        seed_key = seed_key_hasher.hexdigest()

        seed_cache_dir.mkdir(parents=True, exist_ok=True)
        cached_tar = seed_cache_dir / f'air-cache-{seed_key[:16]}.tar.gz'
        if cached_tar.is_file() and cached_tar.stat().st_size > 0:
            print(f'Reusing cached macOS 27 desktop .nmir3 seed archive: {cached_tar}', flush=True)
            return cached_tar

        ensure_host_mesa_compiler_archives(mesa_host, mesa_src, tools)
        with tempfile.TemporaryDirectory(prefix='nm-air-seed-', dir=seed_cache_dir) as td:
            td_path = Path(td)
            worker = td_path / 'nm_air_precompile'
            run([
                tools['clang++'], '-isysroot', tools['sdk'], '-std=c++20', '-O3', '-DNDEBUG',
                '-Wall', '-Wextra', '-Werror',
                '-DHAVE_FUNC_ATTRIBUTE_PACKED=1', '-DHAVE___BUILTIN_FFS=1', '-DHAVE___BUILTIN_FFSLL=1', '-DNM_AIR_HAS_MESA=1', f'-DNM_AIR_BUILD_ID="{build_id}"',
                '-DUTIL_ARCH_LITTLE_ENDIAN=1', '-DUTIL_ARCH_BIG_ENDIAN=0',
                '-DHAVE_PTHREAD=1', '-DHAVE_TIMESPEC_GET=1', '-DHAVE_STRUCT_TIMESPEC=1',
                '-I', source / 'schema/include',
                '-I', air_dir / 'include',
                '-I', air_dir / 'src',
                '-isystem', mesa_src / 'include',
                '-isystem', mesa_src / 'src',
                '-isystem', mesa_src / 'src/compiler',
                '-isystem', mesa_src / 'src/compiler/nir',
                '-isystem', mesa_src / 'src/freedreno',
                '-isystem', mesa_src / 'src/freedreno/common',
                '-isystem', mesa_src / 'src/freedreno/ir3',
                '-isystem', mesa_host / 'src',
                '-isystem', mesa_host / 'src/compiler',
                '-isystem', mesa_host / 'src/compiler/nir',
                '-isystem', mesa_host / 'src/freedreno/ir3',
                '-isystem', mesa_host / 'src/freedreno/isa',
                *air_srcs,
                precomp_cpp,
                *[mesa_host / rel for rel in MESA_COMPILER_ARCHIVES],
                '-lpthread', '-lz',
                '-o', worker,
            ])

            if specialized:
                fc_manifests.append(td_path / 'specializations.jsonl')
                fc_manifests[-1].write_text('\n'.join(specialized) + '\n')
            slices_dir = td_path / 'slices'
            out_cache = td_path / 'air-cache'
            slices_dir.mkdir()
            out_cache.mkdir()
            work_items = []
            specialized_counts = collections.Counter(json.loads(line)['metallib_sha256'] for line in specialized)
            for digest in sorted(slices_by_sha):
                rel_path, sl_bytes = slices_by_sha[digest]
                sp = slices_dir / f'{digest}.metallib'
                sp.write_bytes(sl_bytes)
                shards = 8 if len(sl_bytes) >= 1 << 19 or specialized_counts.get(digest, 0) >= 32 else 1
                work_items += [(rel_path, sp, f'{k}/{shards}') for k in range(shards)]

            clean_env = clean_compiler_env()
            clean_env.pop('NM_AIR_FC_MANIFEST', None)
            fc_manifest_args = ['--fc-manifest', str(fc_manifest)] if fc_manifest is not None else []

            def _compile_slice(item):
                rel_path, sp, shard = item
                out = subprocess.check_output(
                    [str(worker), str(sp), '--cache-dir', str(out_cache), '--fs-desc-set-1', '--shard', shard, *fc_manifest_args,
                     *[a for m in fc_manifests for a in ('--fc-manifest', str(m))]],
                    text=True, env=clean_env,
                )
                lines = [ln for ln in out.strip().splitlines() if ln.strip().startswith('{')]
                require(bool(lines), f'nm_air_precompile emitted no JSON summary for {rel_path}')
                return rel_path, json.loads(lines[-1])

            with concurrent.futures.ThreadPoolExecutor(max_workers=min(8, os.cpu_count() or 4)) as pool:
                summaries = list(pool.map(_compile_slice, work_items))

            nmir3_files = sorted(out_cache.rglob('*.nmir3'))
            require(len(nmir3_files) > 0, 'Desktop seed precompilation produced 0 .nmir3 entries')

            tmp_tar = td_path / 'air-cache.tar.gz'
            with gzip_deterministic_tar(tmp_tar) as tf:
                for f in nmir3_files:
                    data = f.read_bytes()
                    ti = tarfile.TarInfo(name=f.relative_to(out_cache).as_posix())
                    ti.size = len(data)
                    ti.mode = 0o644
                    ti.mtime = 0
                    ti.uid = 0
                    ti.gid = 0
                    ti.uname = ''
                    ti.gname = ''
                    tf.addfile(ti, io.BytesIO(data))

            summary_doc = {
                'seed_key': seed_key,
                'mesa_commit': expected_mesa_commit(),
                'unique_mtlb_slices': len(slices_by_sha),
                'nmir3_entries': len(nmir3_files),
                'raw_nmir3_bytes': sum(f.stat().st_size for f in nmir3_files),
                'tar_gz_bytes': tmp_tar.stat().st_size,
                'libraries': [{'path': rel, **rep} for rel, rep in summaries],
            }
            if fc_manifest_sha256 is not None:
                summary_doc['fc_manifest_sha256'] = fc_manifest_sha256
            (seed_cache_dir / f'air-cache-{seed_key[:16]}.json').write_text(json.dumps(summary_doc, indent=2) + '\n')
            os.replace(tmp_tar, cached_tar)
            print(f'Built macOS 27 desktop .nmir3 seed archive ({len(nmir3_files)} entries, '
                  f'{cached_tar.stat().st_size} bytes) at {cached_tar}', flush=True)
            return cached_tar


@contextlib.contextmanager
def gzip_deterministic_tar(path: Path):
    import gzip
    with path.open('wb') as raw_f:
        with gzip.GzipFile(filename='', mode='wb', fileobj=raw_f, compresslevel=9, mtime=0) as gz_f:
            with tarfile.open(mode='w', fileobj=gz_f, format=tarfile.PAX_FORMAT) as tf:
                yield tf


def check_env(mesa_arm64e: Path, mesa_src: Path, target: str = DEFAULT_TARGET):
    checks = {}
    errors = []
    tcfg = TARGET_CONFIG[target]
    sdk_name = tcfg['sdk']

    def record(key, ok, detail):
        checks[key] = {'ok': bool(ok), 'detail': detail}
        if not ok:
            errors.append(f'{key}: {detail}')

    # 1. Xcode / SDK / Private IOGPU (macOS only)
    try:
        sdk = capture(['xcrun', '--sdk', sdk_name, '--show-sdk-path'])
        clang = capture(['xcrun', '--sdk', sdk_name, '--find', 'clang'])
        clangxx = capture(['xcrun', '--sdk', sdk_name, '--find', 'clang++'])
        ar_tool = capture(['xcrun', '--sdk', sdk_name, '--find', 'ar'])
        strip_tool = capture(['xcrun', '--sdk', sdk_name, '--find', 'strip'])
        otool = capture(['xcrun', '--sdk', sdk_name, '--find', 'otool'])
        nm_tool = capture(['xcrun', '--sdk', sdk_name, '--find', 'nm'])
        lipo = capture(['xcrun', '--sdk', sdk_name, '--find', 'lipo'])
        record('xcode_sdk', Path(sdk).is_dir(), f'{sdk_name}: {sdk}')
        record('clang', Path(clang).is_file(), clang)
        record('clang++', Path(clangxx).is_file(), clangxx)
        if tcfg['macos']:
            iogpu = Path(sdk) / 'System/Library/PrivateFrameworks/IOGPU.framework/IOGPU.tbd'
            record('iogpu_tbd', iogpu.is_file(), str(iogpu))
    except Exception as exc:
        sdk = clang = clangxx = ar_tool = strip_tool = otool = nm_tool = lipo = ''
        record('xcode_sdk', False, str(exc))

    # 2. Rust toolchain + rust-src + cargo
    cargo = find_tool('cargo', (str(Path.home() / '.cargo/bin/cargo'),))
    rustup = find_tool('rustup', (str(Path.home() / '.cargo/bin/rustup'),))
    rustc = find_tool('rustc', (str(Path.home() / '.cargo/bin/rustc'),))
    rust_toolchain = resolve_rust_toolchain(rustup)
    record('cargo', bool(cargo), cargo or 'missing')
    if rustup and rustc:
        try:
            tc_args = [f'+{rust_toolchain}'] if rust_toolchain else []
            ver = capture([rustc, *tc_args, '--version'])
            comp_cmd = [rustup, 'component', 'list', '--installed']
            if rust_toolchain:
                comp_cmd += ['--toolchain', rust_toolchain]
            comps = capture(comp_cmd).splitlines()
            has_src = any(c.startswith('rust-src') for c in comps)
            record('rustc_toolchain', bool(ver), f'{ver} (selected={rust_toolchain or "default"})')
            record('rust_src', has_src, ', '.join(comps))
        except Exception as exc:
            record('rustc_toolchain', False, str(exc))
    else:
        record('rustc_toolchain', False, 'rustup or rustc missing')

    # 3. llvm-objcopy + codesign + rust-pac-rewrite.py
    objcopy = find_tool('llvm-objcopy', ('/opt/homebrew/opt/llvm/bin/llvm-objcopy', '/usr/local/opt/llvm/bin/llvm-objcopy'))
    record('llvm_objcopy', bool(objcopy), objcopy or 'missing')
    codesign = shutil.which('codesign') or find_tool('codesign', ('/usr/bin/codesign',))
    record('codesign', bool(codesign), codesign or 'missing')
    pac_rewriter = ROOT / 'scripts/rust-pac-rewrite.py'
    record('rust_pac_rewrite', pac_rewriter.is_file(), str(pac_rewriter))

    # 4. Kernel wire ABI headers (read-only)
    abi_h = ROOT / 'drivers/Adreno740/NativeAdrenoABI.h'
    gop_h = ROOT / 'drivers/GopFramebuffer/NativeGOPWire.h'
    record('native_adreno_abi_h', abi_h.is_file(), str(abi_h))
    record('native_gop_wire_h', gop_h.is_file(), str(gop_h))

    # 5. Mesa compiler source commit pin + prebuilt arm64e static archives
    if (mesa_src / '.git').exists():
        mesa_rev = capture(['git', '-C', mesa_src, 'rev-parse', 'HEAD'])
        record('mesa_src_pin', mesa_rev == expected_mesa_commit(), f'{mesa_rev} (expected {expected_mesa_commit()})')
    else:
        record('mesa_src_pin', False, f'missing Mesa source checkout at {mesa_src}')

    archive_paths = []
    bad_archives = []
    for rel in MESA_COMPILER_ARCHIVES:
        p = mesa_arm64e / rel
        if not p.is_file():
            bad_archives.append(f'{rel}: missing')
            continue
        info = capture([lipo, '-info', p]) if lipo else ''
        if 'arm64e' not in info:
            bad_archives.append(f'{rel}: not arm64e ({info})')
            continue
        archive_paths.append(p)
    record('mesa_arm64e_compiler_archives', len(bad_archives) == 0,
           f'{len(archive_paths)}/{len(MESA_COMPILER_ARCHIVES)} arm64e archives verified'
           if not bad_archives else '; '.join(bad_archives))

    return {
        'ok': len(errors) == 0,
        'errors': errors,
        'checks': checks,
        'tools': {
            'sdk': sdk, 'clang': clang, 'clang++': clangxx, 'ar': ar_tool,
            'strip': strip_tool, 'otool': otool, 'nm': nm_tool, 'lipo': lipo,
            'cargo': cargo, 'rust_toolchain': rust_toolchain, 'llvm_objcopy': objcopy, 'codesign': codesign,
            'rust_pac_rewrite': str(pac_rewriter),
        },
        'mesa_archives': [str(p) for p in archive_paths],
    }


def audit_post_link_macho(exe: Path, otool: str, nm_tool: str, *, allow_exceptions: bool = False):
    """Strict zero-m2v-runtime / zero-Turnip / Switch release Mach-O hygiene validator."""
    header = exe.read_bytes()[:16]
    magic, cputype, subtype = (int.from_bytes(header[0:4], 'little'),
                               int.from_bytes(header[4:8], 'little'),
                               int.from_bytes(header[8:12], 'little'))
    require((magic, cputype, subtype & 0xffffff) == (0xfeedfacf, 0x100000c, 2),
            f'Linked executable is not arm64e Mach-O: {exe}')

    deps = capture([otool, '-L', exe]).splitlines()[1:]
    bad_deps = []
    for line in deps:
        dep = line.strip().split(' ', 1)[0]
        if any(tok in dep.lower() for tok in FORBIDDEN_DYLIB_PATTERNS):
            bad_deps.append(dep)
        elif not (dep.startswith('/System/Library/') or dep.startswith('/usr/lib/')):
            bad_deps.append(f'non-system dylib: {dep}')
    require(not bad_deps, f'Forbidden dylib linkage in NativeAdrenoMetalV2: {bad_deps}')

    load_cmds = capture([otool, '-l', exe])
    has_objc_stubs_section = bool(re.search(r'^\s*sectname\s+__objc_stubs\s*$', load_cmds, re.M))

    undef_lines = capture([nm_tool, '-u', exe]).splitlines()
    exported_lines = capture([nm_tool, '-gU', exe]).splitlines()
    all_lines = capture([nm_tool, exe]).splitlines()

    def _extract_syms(lines):
        return [ln.strip().split()[-1] for ln in lines if ln.strip()]

    undef_syms = _extract_syms(undef_lines)
    exported_syms = _extract_syms(exported_lines)
    all_syms = _extract_syms(all_lines)

    bad_syms = []
    for sym in set(undef_syms) | set(exported_syms) | set(all_syms):
        if any(rx.search(sym) for rx in FORBIDDEN_SYMBOL_REGEXES):
            bad_syms.append(sym)
    require(not bad_syms,
            f'Forbidden m2v-runtime/Vulkan/Turnip symbols in NativeAdrenoMetalV2: {sorted(bad_syms)[:20]}')

    objc_sync_syms = sorted(s for s in set(undef_syms) if s in OBJC_SYNC_SYMBOLS)
    personality_syms = sorted(s for s in set(undef_syms) if s in CXX_OBJC_PERSONALITY_SYMBOLS)
    selector_stub_syms = sorted(s for s in (set(undef_syms) | set(all_syms)) if s.startswith('_objc_msgSend$'))
    selector_stub_count = len(selector_stub_syms) + (1 if has_objc_stubs_section and not selector_stub_syms else 0)

    if not allow_exceptions:
        require(not objc_sync_syms,
                f'Forbidden @synchronized (_objc_sync_*) imports in release NativeAdrenoMetalV2: {objc_sync_syms}')
        require(selector_stub_count == 0 and not has_objc_stubs_section,
                f'Forbidden _objc_msgSend$ selector stubs (__objc_stubs={has_objc_stubs_section}) in release '
                f'NativeAdrenoMetalV2: {selector_stub_syms[:10]}')
        require(not personality_syms,
                f'Forbidden C++/ObjC exception personality imports in release NativeAdrenoMetalV2: {personality_syms}')

    return {
        'dylibs': [l.strip().split(' ', 1)[0] for l in deps if l.strip()],
        'forbidden_symbols': 0,
        'objc_sync_imports': len(objc_sync_syms),
        'objc_msgsend_stubs': selector_stub_count,
        'cxx_objc_personality_imports': len(personality_syms),
    }


def build_bundle(source: Path, out_bundle: Path, mesa_arm64e: Path, mesa_src: Path,
                 rust_crate: str, work: Path, dry_run: bool, air_cache_tar: Path | None = None,
                 debug: bool = False, os_root: Path | None = None, no_seed_cache: bool = False,
                 mesa_host: Path = DEFAULT_MESA_HOST, pagesize: int = DEFAULT_PAGESIZE,
                 target: str = DEFAULT_TARGET, ios_air_cache: bool = False,
                 fc_manifest: Path | None = None):
    require(pagesize in (4096, 16384), f'pagesize must be 4096 or 16384, got {pagesize}')
    require(target in TARGET_CONFIG, f'target must be one of {sorted(TARGET_CONFIG)}, got {target}')
    if fc_manifest is not None:
        validate_fc_manifest(fc_manifest)
    tcfg = TARGET_CONFIG[target]
    rust_triple = tcfg['rust_triple']
    if not dry_run:
        ensure_mesa_compiler_archives(mesa_arm64e, mesa_src, target=target)
    env_report = check_env(mesa_arm64e, mesa_src, target=target)
    require(env_report['ok'], 'Host environment check failed: ' + '; '.join(env_report['errors']))
    tools = env_report['tools']

    require(source.is_dir(), f'NativeMetal source dir not found: {source}')
    objc_dir = source / 'objc/NativeAdrenoMetalV2'
    pm4_dir = source / 'cpp/pm4-a740'
    shim_dir = source / 'cpp/compiler-shim'
    schema_inc = source / 'schema/include'
    rust_manifest = source / 'Cargo.toml'
    if not rust_manifest.is_file():
        rust_manifest = source / 'rust/Cargo.toml'
    pac_c = objc_dir / 'RustPacBoundary.c'

    mm_files = sorted(objc_dir.glob('*.mm')) if objc_dir.is_dir() else []
    objc_cpp_files = sorted(objc_dir.glob('*.cpp')) if objc_dir.is_dir() else []
    pm4_srcs = sorted((pm4_dir / 'src').glob('*.cpp')) if (pm4_dir / 'src').is_dir() else []
    shim_srcs = sorted(p for p in (shim_dir / 'src').glob('*') if p.suffix in ('.c', '.cpp')) if (shim_dir / 'src').is_dir() else []

    require(rust_manifest.is_file(), f'Missing Cargo.toml in {source}')
    require(schema_inc.is_dir(), f'Missing schema/include in {source}')
    require(pac_c.is_file(), f'Missing {pac_c}')
    require(bool(mm_files), f'No Objective-C++ files found in {objc_dir}')
    require(bool(pm4_srcs), f'No C++ sources found in {pm4_dir / "src"}')

    driver_rev = 'unknown'
    if (source / '.git').exists():
        driver_rev = capture(['git', '-C', source, 'rev-parse', 'HEAD'])
    elif (source / '.driver-rev').is_file():
        driver_rev = (source / '.driver-rev').read_text().strip()

    c_flags, cxx_flags, objcxx_flags = compiler_flag_sets(tools['sdk'], debug=debug, target=target)
    print(json.dumps({
        'mode': 'dry-run' if dry_run else 'build',
        'target': target,
        'build_profile': 'debug' if debug else 'release',
        'source': str(source),
        'driver_rev': driver_rev,
        'rust_manifest': str(rust_manifest),
        'rust_crate': rust_crate,
        'rust_triple': rust_triple,
        'rust_toolchain': tools['rust_toolchain'] or 'default',
        'objc_mm_count': len(mm_files),
        'pm4_cpp_count': len(pm4_srcs),
        'compiler_shim_count': len(shim_srcs),
        'out_bundle': str(out_bundle),
    }, indent=2), flush=True)
    if dry_run:
        print('PASS - dry-run verified host environment and NativeMetal source layout', flush=True)
        return

    work.mkdir(parents=True, exist_ok=True)
    obj_dir = work / 'objs'
    if obj_dir.exists():
        shutil.rmtree(obj_dir)
    obj_dir.mkdir(parents=True)

    # 1. Build Rust arm64e staticlib (cleaning workspace crates if source tree or content changed)
    cargo_env = dict(os.environ, RUSTC_BOOTSTRAP='1', SDKROOT=tools['sdk'])
    cargo_env[tcfg['deploy_env']] = tcfg['deploy_ver']
    cargo_target = work / 'cargo-target'
    rust_toolchain = tools['rust_toolchain']
    tc_args = [f'+{rust_toolchain}'] if rust_toolchain else []
    stamp_path, current_stamp = ensure_fresh_rust_workspace(
        work, tools['cargo'], rust_manifest, cargo_target, source, driver_rev, rust_crate, cargo_env,
        rust_triple=rust_triple, rust_toolchain=rust_toolchain)
    run([tools['cargo'], *tc_args, 'build', '--release', '-Z', 'build-std=std,panic_unwind',
         '--target', rust_triple, '--manifest-path', rust_manifest, '-p', rust_crate,
         '--target-dir', cargo_target], env=cargo_env)
    lib_stem = rust_crate.replace('-', '_')
    rust_lib = cargo_target / rust_triple / 'release' / f'lib{lib_stem}.a'
    require(rust_lib.is_file(), f'Expected Rust staticlib not found: {rust_lib}')
    stamp_path.write_text(json.dumps(current_stamp, indent=2, sort_keys=True) + '\n')

    # 2. Rename C callback imports in Rust archive to PAC wrappers
    rust_lib_pac = work / f'lib{lib_stem}_pac.a'
    run([tools['llvm_objcopy'], *[f'--redefine-sym={a}={b}' for a, b in PAC_RENAMES.items()],
         rust_lib, rust_lib_pac])

    # 3. Compile RustPacBoundary.c, cpp/pm4-a740, cpp/compiler-shim, cpp/air-to-nir
    pac_obj = obj_dir / 'RustPacBoundary.o'
    run([tools['clang'], *c_flags, '-std=c11', '-Wall', '-Wextra', '-Werror', '-c', pac_c, '-o', pac_obj])

    pm4_objs = []
    pm4_inc = [
        '-I', schema_inc,
        '-I', pm4_dir / 'include',
        '-I', pm4_dir / 'third_party/mesa-registers/generated',
        '-I', pm4_dir / 'third_party/mesa-registers',
    ]
    for src in pm4_srcs:
        obj = obj_dir / f'pm4_{src.stem}.o'
        run([tools['clang++'], *cxx_flags, '-std=c++20', '-Wall', '-Wextra', '-Werror',
             *pm4_inc, '-c', src, '-o', obj])
        pm4_objs.append(obj)
    pm4_lib = work / 'libpm4_a740.a'
    pm4_lib.unlink(missing_ok=True)
    run([tools['ar'], 'rcs', pm4_lib, *pm4_objs])

    mesa_inc = [
        '-isystem', mesa_src / 'include',
        '-isystem', mesa_src / 'src',
        '-isystem', mesa_src / 'src/compiler',
        '-isystem', mesa_src / 'src/compiler/nir',
        '-isystem', mesa_src / 'src/compiler/spirv',
        '-isystem', mesa_src / 'src/freedreno',
        '-isystem', mesa_src / 'src/freedreno/common',
        '-isystem', mesa_src / 'src/freedreno/ir3',
        '-isystem', mesa_arm64e / 'src',
        '-isystem', mesa_arm64e / 'src/compiler',
        '-isystem', mesa_arm64e / 'src/compiler/nir',
        '-isystem', mesa_arm64e / 'src/compiler/spirv',
        '-isystem', mesa_arm64e / 'src/freedreno/ir3',
        '-isystem', mesa_arm64e / 'src/freedreno/isa',
    ]
    shim_objs = []
    mesa_abi_defs = [
        '-DHAVE_FUNC_ATTRIBUTE_PACKED=1', '-DHAVE___BUILTIN_FFS=1', '-DHAVE___BUILTIN_FFSLL=1',
        '-DNDEBUG',
        '-DUTIL_ARCH_LITTLE_ENDIAN=1',
        '-DUTIL_ARCH_BIG_ENDIAN=0',
        '-DHAVE_PTHREAD=1',
        '-DHAVE_TIMESPEC_GET=1',
        '-DHAVE_STRUCT_TIMESPEC=1',
    ]
    for src in shim_srcs:
        obj = obj_dir / f'shim_{src.stem}.o'
        if src.suffix == '.c':
            run([tools['clang'], *c_flags, '-std=c11', '-DNM_COMPILER_HAS_MESA=1', *mesa_abi_defs,
                 '-I', schema_inc, '-I', shim_dir / 'include', *mesa_inc, '-c', src, '-o', obj])
        else:
            run([tools['clang++'], *cxx_flags, '-std=c++20', '-DNM_COMPILER_HAS_MESA=1', *mesa_abi_defs,
                 '-I', schema_inc, '-I', shim_dir / 'include', *mesa_inc, '-c', src, '-o', obj])
        shim_objs.append(obj)
    shim_lib = None
    if shim_objs:
        shim_lib = work / 'libcompiler_shim.a'
        shim_lib.unlink(missing_ok=True)
        run([tools['ar'], 'rcs', shim_lib, *shim_objs])

    air_dir = source / 'cpp/air-to-nir'
    air_lib = None
    air_srcs = sorted(p for p in (air_dir / 'src').glob('*.cpp')) if (air_dir / 'src').is_dir() else []
    if air_srcs:
        air_build_id = air_compiler_build_id(source)
        air_objs = []
        for src in air_srcs:
            obj = obj_dir / f'air_{src.stem}.o'
            run([tools['clang++'], *cxx_flags, '-std=c++20', '-Wall', '-Wextra', '-Werror',
                 '-DNM_AIR_HAS_MESA=1', f'-DNM_AIR_BUILD_ID="{air_build_id}"', *mesa_abi_defs,
                 '-I', schema_inc, '-I', air_dir / 'include', '-I', air_dir / 'src',
                 *mesa_inc, '-c', src, '-o', obj])
            air_objs.append(obj)
        air_lib = work / 'libair_to_nir.a'
        air_lib.unlink(missing_ok=True)
        run([tools['ar'], 'rcs', air_lib, *air_objs])

    objc_cpp_objs = []
    for src in objc_cpp_files:
        obj = obj_dir / f'objc_{src.stem}.o'
        run([tools['clang++'], *cxx_flags, '-std=c++20', '-Wall', '-Wextra', '-Werror',
             '-I', schema_inc, '-I', objc_dir,
             *(['-I', air_dir / 'include'] if (air_dir / 'include').is_dir() else []),
             '-c', src, '-o', obj])
        objc_cpp_objs.append(obj)

    # 4. Link arm64e MH_BUNDLE
    if out_bundle.exists():
        shutil.rmtree(out_bundle)
    contents_dir = out_bundle / 'Contents' if tcfg['macos'] else out_bundle
    code_dir = contents_dir / 'MacOS' if tcfg['macos'] else out_bundle
    res_dir = contents_dir / 'Resources' if tcfg['macos'] else out_bundle
    code_dir.mkdir(parents=True, exist_ok=True)
    res_dir.mkdir(parents=True, exist_ok=True)
    exe = code_dir / 'NativeAdrenoMetal'
    link_map = work / 'NativeAdrenoMetal.map'

    link_cmd = [
        tools['clang++'], *objcxx_flags, '-std=c++20', '-fobjc-arc', '-Wno-deprecated-declarations', '-bundle',
        '-I', ROOT / 'drivers/Adreno740',
        '-I', ROOT / 'drivers/GopFramebuffer',
        '-I', schema_inc,
        '-I', objc_dir,
        *(['-I', air_dir / 'include'] if (air_dir / 'include').is_dir() else []),
        '-x', 'objective-c++', *mm_files,
        '-x', 'none',
        *objc_cpp_objs, pac_obj, rust_lib_pac, pm4_lib,
        *([shim_lib] if shim_lib else []),
        *([air_lib] if air_lib else []),
        *env_report['mesa_archives'],
        '-Wl,-dead_strip', f'-Wl,-map,{link_map}',
        '-lobjc', '-lz',
        '-framework', 'Foundation', '-framework', 'Metal', '-framework', 'IOSurface',
        *(['-F', f'{tools["sdk"]}/System/Library/PrivateFrameworks', '-framework', 'IOGPU'] if tcfg['macos'] else []),
        '-framework', 'IOKit',
        '-o', exe,
    ]
    run(link_cmd)

    # 5. Rewrite Rust indirect branches & audit pre-strip symbols BEFORE strip & codesign;
    #    keep dSYM beside bundle (if generated under --debug), never inside ramdisk.
    run([sys.executable, tools['rust_pac_rewrite'], exe, link_map, rust_lib_pac.name])
    audit_post_link_macho(exe, tools['otool'], tools['nm'], allow_exceptions=debug)
    run([tools['strip'], '-x', exe])
    dsym = code_dir / 'NativeAdrenoMetal.dSYM'
    if dsym.exists():
        dsym_dst = out_bundle.parent / 'NativeAdrenoMetal.dSYM'
        shutil.rmtree(dsym_dst, ignore_errors=True)
        shutil.move(str(dsym), str(dsym_dst))

    # 6. Emit Info.plist + pre-seeded air-cache + gpu-build.json + page-aligned codesign
    plist_doc = {
        'CFBundleIdentifier': 'org.blu-sharky.NativeAdrenoMetal',
        'CFBundleExecutable': 'NativeAdrenoMetal',
        'CFBundlePackageType': 'BNDL',
        'CFBundleVersion': '1',
        'CFBundleShortVersionString': '1',
        'NSPrincipalClass': 'NativeAdrenoMetalDevice',
    }
    if tcfg['macos']:
        plist_doc['LSMinimumSystemVersion'] = '27.0'
    else:
        plist_doc['MinimumOSVersion'] = '27.0'
    (contents_dir / 'Info.plist').write_bytes(plistlib.dumps(plist_doc, fmt=plistlib.FMT_XML))

    effective_air_tar = air_cache_tar
    if effective_air_tar is None and not no_seed_cache:
        if tcfg['macos']:
            effective_air_tar = ensure_desktop_seed_air_cache_tar(
                source, mesa_src, mesa_host, tools, os_root,
                fc_manifest=fc_manifest)
        elif ios_air_cache:
            host_tools = {
                'sdk': capture(['xcrun', '--sdk', 'macosx', '--show-sdk-path']),
                'clang': capture(['xcrun', '--sdk', 'macosx', '--find', 'clang']),
                'clang++': capture(['xcrun', '--sdk', 'macosx', '--find', 'clang++']),
            }
            effective_air_tar = ensure_desktop_seed_air_cache_tar(
                source, mesa_src, mesa_host, host_tools, os_root,
                seed_cache_dir=DEFAULT_IOS_SEED_CACHE_DIR,
                framework_relpaths=CORE_IOS_FRAMEWORK_RELPATHS,
                require_explicit_os_root=True,
                fc_manifest=fc_manifest)

    air_cache_entries = 0
    air_cache_tar_sha256 = None
    if effective_air_tar is not None:
        require(effective_air_tar.is_file(), f'Missing --air-cache-tar: {effective_air_tar}')
        air_cache_tar_sha256 = hashlib.sha256(effective_air_tar.read_bytes()).hexdigest()
        cache_dst = res_dir / 'air-cache'
        cache_dst.mkdir(parents=True, exist_ok=True)
        with tarfile.open(effective_air_tar, 'r:*') as tf:
            for member in tf.getmembers():
                rel = Path(member.name)
                require(not rel.is_absolute() and '..' not in rel.parts,
                        f'Unsafe tar member path in air-cache: {member.name}')
                require(member.isfile() or member.isdir(),
                        f'Unsupported non-regular tar member in air-cache: {member.name}')
                dst_path = cache_dst / rel
                if member.isdir():
                    dst_path.mkdir(parents=True, exist_ok=True)
                else:
                    dst_path.parent.mkdir(parents=True, exist_ok=True)
                    src_f = tf.extractfile(member)
                    require(src_f is not None, f'Cannot extract {member.name}')
                    dst_path.write_bytes(src_f.read())
                    dst_path.chmod(0o644)
                    if dst_path.suffix == '.nmir3':
                        air_cache_entries += 1
        require(air_cache_entries > 0, f'No .nmir3 entries found in {effective_air_tar}')
        print(f'Seeded {air_cache_entries} precompiled .nmir3 entries into {cache_dst}', flush=True)

    hygiene = audit_post_link_macho(exe, tools['otool'], tools['nm'], allow_exceptions=debug)
    gpu_build = {
        'backend': 'native_adreno740',
        'driver': 'NativeAdrenoMetalV2',
        'driver_rev': driver_rev,
        'target': target,
        'build_mode': 'debug' if debug else 'release',
        'mesa_compiler_commit': expected_mesa_commit(),
        'm2v_runtime': False,
        'turnip_runtime': False,
        'unsigned_executable_sha256': hashlib.sha256(exe.read_bytes()).hexdigest(),
        'linked_dylibs': hygiene['dylibs'],
        'objc_sync_imports': hygiene['objc_sync_imports'],
        'objc_msgsend_stubs': hygiene['objc_msgsend_stubs'],
        'cxx_objc_personality_imports': hygiene['cxx_objc_personality_imports'],
        'air_cache_entries': air_cache_entries,
        'air_cache_tar_sha256': air_cache_tar_sha256,
        'page_size': pagesize,
    }
    (res_dir / 'gpu-build.json').write_text(json.dumps(gpu_build, indent=2) + '\n')

    run([tools['codesign'], '--force', '--sign', '-', '--pagesize', str(pagesize),
         '--identifier', 'org.blu-sharky.NativeAdrenoMetal', out_bundle])
    run([tools['codesign'], '--verify', '--strict', out_bundle])
    sig = subprocess.run([tools['codesign'], '--display', '--verbose=4', str(out_bundle)],
                         check=True, capture_output=True, text=True).stderr
    require(bool(re.search(rf'^Page size={pagesize}$', sig, re.M)), f'Signature must use {pagesize}-byte pages')
    cdhash = re.search(r'^CDHash=([0-9a-f]{40})$', sig, re.M)[1]
    receipt = {
        **gpu_build,
        'cdhash': cdhash,
        'signed_executable_sha256': hashlib.sha256(exe.read_bytes()).hexdigest(),
    }
    (out_bundle.parent / 'bundle-receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(f'PASS - built & verified NativeAdrenoMetalV2 bundle at {out_bundle} '
          f'(CDHash={cdhash}, air_cache_entries={air_cache_entries})', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', choices=('macos27', 'ios27'), default=DEFAULT_TARGET,
                        help='Target OS ABI for NativeAdrenoMetal.bundle (macos27 or ios27)')
    parser.add_argument('--source', type=Path, default=DEFAULT_SOURCE,
                        help='Path to NativeMetal repository checkout (default: $NATIVE_METAL_DIR or drivers/NativeMetal)')
    parser.add_argument('--out', type=Path, default=None,
                        help='Output NativeAdrenoMetal.bundle path')
    parser.add_argument('--air-cache-tar', type=Path, default=None,
                        help='Optional precompiled .nmir3 tar.gz to seed into bundle air-cache')
    parser.add_argument('--os-root', type=Path, default=None,
                        help='Optional mounted macOS 27 OS root for automatic desktop .nmir3 seed precompilation')
    parser.add_argument('--fc-manifest', type=Path, default=None,
                        help='Optional function-constant specialization manifest (JSON/JSONL) for nm_air_precompile')
    parser.add_argument('--no-seed-cache', action='store_true',
                        help='Skip automatic macOS 27 desktop .nmir3 seed cache generation')
    parser.add_argument('--ios-air-cache', action='store_true',
                        help='Opt-in: precompile iOS 27 .nmir3 air-cache from --os-root when --target ios27 (default: off)')
    parser.add_argument('--debug', action='store_true',
                        help='Build with -O2 -g debug flags instead of Switch release hardening (-O3 -fno-exceptions)')
    parser.add_argument('--mesa-arm64e', type=Path, default=None,
                        help='arm64e Mesa compiler build dir')
    parser.add_argument('--mesa-host', type=Path, default=None,
                        help='Host Mesa compiler build dir for offline .nmir3 seed precompilation')
    parser.add_argument('--mesa-src', type=Path, default=None,
                        help='Pinned Mesa source checkout')
    parser.add_argument('--work', type=Path, default=None,
                        help='Temporary build/link directory')
    parser.add_argument('--rust-crate', default='native-metal-v2-ffi',
                        help='Rust staticlib package name')
    parser.add_argument('--pagesize', type=int, choices=(4096, 16384), default=DEFAULT_PAGESIZE,
                        help='Codesign page size in bytes (4096 or 16384; default: $UNIXNU_PAGE_SIZE or 4096)')
    parser.add_argument('--check-env', action='store_true',
                        help='Verify host build environment only')
    parser.add_argument('--dry-run', action='store_true',
                        help='Verify host environment + source layout without building')
    args = parser.parse_args()
    tcfg = TARGET_CONFIG[args.target]
    out_path = (args.out or tcfg['default_out']).expanduser().resolve()
    global MESA_TARGET
    MESA_TARGET = args.target
    mesa_path = (args.mesa_arm64e or tcfg['default_mesa']).expanduser().resolve()
    mesa_src = (args.mesa_src or tcfg['mesa_src']).expanduser().resolve()
    mesa_host = (args.mesa_host or tcfg['mesa_host']).expanduser().resolve()
    work_path = (args.work or tcfg['default_work']).expanduser().resolve()

    if args.check_env:
        report = check_env(mesa_path, mesa_src, target=args.target)
        print(json.dumps(report, indent=2))
        if not report['ok']:
            raise SystemExit(1)
        print(f'PASS - host environment is ready for NativeAdrenoMetalV2 arm64e {args.target} builds')
        return

    build_bundle(
        args.source.expanduser().resolve(),
        out_path,
        mesa_path,
        mesa_src,
        args.rust_crate,
        work_path,
        args.dry_run,
        args.air_cache_tar.expanduser().resolve() if args.air_cache_tar else None,
        debug=args.debug,
        os_root=args.os_root.expanduser().resolve() if args.os_root else None,
        no_seed_cache=args.no_seed_cache,
        mesa_host=mesa_host,
        pagesize=args.pagesize,
        target=args.target,
        ios_air_cache=args.ios_air_cache,
        fc_manifest=args.fc_manifest.expanduser().resolve() if args.fc_manifest else None,
    )


if __name__ == '__main__':
    try:
        main()
    except subprocess.CalledProcessError as error:
        print(f'[ERROR] Command exited with status {error.returncode}', file=sys.stderr)
        raise SystemExit(error.returncode if error.returncode > 0 else 1)
