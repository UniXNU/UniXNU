#!/usr/bin/env python3
"""Build NativeIOA2Audio kernel objects (libNativeIOA2Audio.a + NativeIOA2Audio.late.o).

Follows the standalone NativeIOA2Audio kernel cross-compile contract:
1. Compile src/NativeIOA2Core.c (C11, -Oz, -mkernel -fapple-kext -ffreestanding -mgeneral-regs-only).
2. Assemble abi/<abi>/IOAudio2Bindings.S to IOAudio2Bindings.o.
3. Compile src/NativeIOA2Audio.cpp to assembly (.raw.s) using XNU's IOKit C++ compilation recipe.
4. Post-process with scripts/patch_ioa2_asm.py (strips __DATA,__mod_init_func, exports late init,
   patches unnamed IOAudio2Device PAC discriminators, and optionally validates all 197 slots against
   a local decompressed kernelcache).
5. Assemble NativeIOA2Audio.s to NativeIOA2Audio.late.o and archive NativeIOA2Core.o +
   IOAudio2Bindings.o into libNativeIOA2Audio.a.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kernel_target import ARCH, TRIPLE, check_object

DEFAULT_SOURCE = Path(os.environ.get('NATIVE_IOA2_AUDIO_DIR') or (ROOT / 'drivers/NativeIOA2Audio'))
DEFAULT_OUT = ROOT / 'build/native-ioa2-audio'
DEFAULT_RECIPE = ROOT / 'build/xnu/ios-obj/DEVELOPMENT_ARM64_BCM2837/iokit/DEVELOPMENT/IOPlatformExpert.cpo.json'
DEFAULT_ABI = 'ios27-24A446'


def require(condition: bool, message: str):
    if not condition:
        raise SystemExit(message)


def run(command, *, cwd=None):
    command = [str(part) for part in command]
    result = subprocess.run(command, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if result.returncode:
        raise SystemExit(f'Command failed ({result.returncode}): {" ".join(command)}\n{result.stdout[-3500:]}')
    return result.stdout


def xnu_cpp_command(recipe_path: Path, source: Path, destination: Path, include_dir: Path, extra_flags=()):
    record = json.loads(recipe_path.read_text().strip().rstrip(','))
    arguments = record['arguments']
    command = []
    index = 0
    while index < len(arguments):
        value = arguments[index]
        if value == record['file']:
            command.append(str(source))
        elif value == '-c':
            command.append('-S')
        elif value == '-o':
            command.extend(['-o', str(destination)])
            index += 1
        elif value == '-Xclang' and index + 1 < len(arguments) and arguments[index + 1].startswith('-W'):
            index += 1
        elif not value.startswith('-W'):
            command.append(value)
        index += 1
    if '-S' not in command:
        command.append('-S')
    command.extend([
        '-Oz', '-mgeneral-regs-only',
        '-Wall', '-Wextra', '-Werror', '-Wno-unused-parameter',
        '-Wno-c99-designator', '-Wno-reorder-init-list',
        '-Wno-deprecated-enum-enum-conversion', '-Wno-unnecessary-virtual-specifier',
        '-I', str(include_dir),
        '-I', str(ROOT / '.cache/xnu-work/osfmk'),
        *extra_flags,
    ])
    return command, record['directory']


def sdk_and_tools():
    sdk = os.environ.get('UNIXNU_KERNEL_SDK')
    tools_dir = os.environ.get('UNIXNU_KERNEL_TOOLS')
    if sdk and tools_dir:
        base = Path(tools_dir)
        return Path(sdk), str(base / 'clang'), str(base / 'ar')
    sdk_out = subprocess.check_output(['xcrun', '--sdk', 'iphoneos', '--show-sdk-path'], text=True).strip()
    clang = subprocess.check_output(['xcrun', '--sdk', 'iphoneos', '--find', 'clang'], text=True).strip()
    ar = subprocess.check_output(['xcrun', '--sdk', 'iphoneos', '--find', 'ar'], text=True).strip()
    return Path(sdk_out), clang, ar


def build(source: Path, out: Path, recipe_path: Path, abi: str, kernelcache: Path | None, dry_run: bool):
    require(ARCH == 'arm64e', f'NativeIOA2Audio requires arm64e kernel target, got {ARCH}')
    include_dir = source / 'include'
    core_c = source / 'src/NativeIOA2Core.c'
    driver_cpp = source / 'src/NativeIOA2Audio.cpp'
    bindings_s = source / 'abi' / abi / 'IOAudio2Bindings.S'
    patcher = source / 'scripts/patch_ioa2_asm.py'

    for path in (include_dir, core_c, driver_cpp, bindings_s, patcher):
        require(path.exists(), f'Missing NativeIOA2Audio input: {path}')
    if not dry_run:
        require(recipe_path.is_file(), f'Missing XNU compile recipe (build XNU first): {recipe_path}')
    if kernelcache is not None:
        require(kernelcache.is_file(), f'Missing kernelcache for PAC audit: {kernelcache}')

    if dry_run:
        print(json.dumps({
            'mode': 'dry-run',
            'arch': ARCH,
            'triple': TRIPLE,
            'source': str(source),
            'abi': abi,
            'out': str(out),
            'outputs': [str(out / 'libNativeIOA2Audio.a'), str(out / 'NativeIOA2Audio.late.o')],
        }, indent=2))
        return

    out.mkdir(parents=True, exist_ok=True)
    sdk, clang, ar = sdk_and_tools()

    core_obj = out / 'NativeIOA2Core.o'
    bindings_obj = out / 'IOAudio2Bindings.o'
    raw_asm = out / 'NativeIOA2Audio.raw.s'
    patched_asm = out / 'NativeIOA2Audio.s'
    late_obj = out / 'NativeIOA2Audio.late.o'
    archive = out / 'libNativeIOA2Audio.a'

    # 1. Pure-C freestanding core
    run([
        clang, '-target', TRIPLE, '-isysroot', str(sdk),
        '-std=c11', '-Oz', '-mkernel', '-fapple-kext', '-ffreestanding', '-mgeneral-regs-only',
        '-Wall', '-Wextra', '-Werror',
        '-I', str(include_dir),
        '-c', str(core_c), '-o', str(core_obj),
    ])
    check_object(core_obj.read_bytes(), 'NativeIOA2Core')

    # 2. Target-family IOAudio2Bindings.S
    run([
        clang, '-target', TRIPLE, '-isysroot', str(sdk),
        '-c', str(bindings_s), '-o', str(bindings_obj),
    ])
    check_object(bindings_obj.read_bytes(), 'IOAudio2Bindings')

    # 3. Compile NativeIOA2Audio.cpp to assembly using XNU's IOKit recipe
    cpp_cmd, cpp_cwd = xnu_cpp_command(recipe_path, driver_cpp, raw_asm, include_dir)
    (out / 'compile-command.json').write_text(json.dumps(cpp_cmd, indent=2) + '\n')
    run(cpp_cmd, cwd=cpp_cwd)

    # 4. Patch assembly (strip __mod_init_func, export late init, patch PAC discriminators)
    patch_cmd = [sys.executable, str(patcher), '--in', str(raw_asm), '--out', str(patched_asm)]
    if kernelcache is not None:
        patch_cmd += ['--kernelcache', str(kernelcache)]
    run(patch_cmd)

    # 5. Assemble late-registered object
    run([
        clang, '-target', TRIPLE, '-isysroot', str(sdk),
        '-c', str(patched_asm), '-o', str(late_obj),
    ])
    check_object(late_obj.read_bytes(), 'NativeIOA2Audio')

    # 6. Archive support objects into libNativeIOA2Audio.a (late object linked explicitly)
    archive.unlink(missing_ok=True)
    run([ar, 'rcs', str(archive), str(core_obj), str(bindings_obj)])

    manifest = {
        'component': 'NativeIOA2Audio',
        'abi': abi,
        'triple': TRIPLE,
        'kernelcache_verified': kernelcache is not None,
        'outputs': {
            'libNativeIOA2Audio.a': hashlib.sha256(archive.read_bytes()).hexdigest(),
            'NativeIOA2Audio.late.o': hashlib.sha256(late_obj.read_bytes()).hexdigest(),
        },
    }
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(f'NativeIOA2Audio: -Werror build and {TRIPLE} object audit passed ({archive}, {late_obj})')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=DEFAULT_SOURCE,
                        help='Path to NativeIOA2Audio checkout (default: $NATIVE_IOA2_AUDIO_DIR or drivers/NativeIOA2Audio)')
    parser.add_argument('--out', type=Path, default=DEFAULT_OUT,
                        help='Output directory (default: build/native-ioa2-audio)')
    parser.add_argument('--recipe', type=Path, default=DEFAULT_RECIPE,
                        help='XNU IOKit compile-command JSON recipe')
    parser.add_argument('--abi', default=DEFAULT_ABI,
                        help=f'IOAudio2Family ABI directory under abi/ (default: {DEFAULT_ABI})')
    parser.add_argument('--kernelcache', type=Path, default=None,
                        help='Optional local decompressed kernelcache to audit all 197 PAC vtable discriminators')
    parser.add_argument('--dry-run', action='store_true',
                        help='Validate source layout and print target configuration without compiling')
    args = parser.parse_args()
    build(
        args.source.expanduser().resolve(),
        args.out.expanduser().resolve(),
        args.recipe.expanduser().resolve(),
        args.abi,
        args.kernelcache.expanduser().resolve() if args.kernelcache else None,
        args.dry_run,
    )


if __name__ == '__main__':
    main()
