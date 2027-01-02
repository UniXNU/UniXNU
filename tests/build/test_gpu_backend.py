"""GPU backend selection (native NativeMetal default on macOS 27 vs m2v fallback) and Shader Cache install cleanup."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
from unixnu import cli, runtime
from unixnu.config import parse_config
from unixnu.util import Error

ROOT = Path(__file__).resolve().parents[2]
IDENTITY = '2A5E9027-D9E1-40F9-983C-41BD3F1994F5'


def write_seed(path: Path):
    block = bytearray(4096)
    block[32:36] = b'APSB'
    block[240:256] = uuid.UUID(IDENTITY).bytes
    path.write_bytes(
        struct.pack('<8sIIQQ', b'DBRDISK1', 1, 4096, 4096, 1)
        + struct.pack('<QQ', 0, 4096)
        + block
    )


class GpuBackendSelectionTests(unittest.TestCase):
    def test_precedence_cli_over_env_over_board_over_default(self):
        macos_spec = {'target': 'macos27'}
        ios27_spec = {'target': 'ios27'}
        ios17_spec = {'target': 'ios'}

        # Target defaults: native on macos27 and ios27, m2v on legacy ios17/ios26
        self.assertEqual(runtime.resolve_gpu_backend(argparse.Namespace(gpu_backend=None), macos_spec, {}), 'native')
        self.assertEqual(runtime.resolve_gpu_backend(argparse.Namespace(gpu_backend=None), ios27_spec, {}), 'native')
        self.assertEqual(runtime.resolve_gpu_backend(argparse.Namespace(gpu_backend=None), ios17_spec, {}), 'm2v')

        # board.toml overrides macos27 default
        board_m2v = {'target': 'macos27', 'gpu_backend': 'm2v'}
        self.assertEqual(runtime.resolve_gpu_backend(argparse.Namespace(gpu_backend=None), board_m2v, {}), 'm2v')

        # UNIXNU_GPU_BACKEND overrides board.toml
        board_native = {'target': 'macos27', 'gpu_backend': 'native'}
        self.assertEqual(
            runtime.resolve_gpu_backend(argparse.Namespace(gpu_backend=None), board_native, {'UNIXNU_GPU_BACKEND': 'm2v'}),
            'm2v',
        )
        self.assertEqual(
            runtime.resolve_gpu_backend(argparse.Namespace(gpu_backend=None), board_m2v, {'UNIXNU_GPU_BACKEND': 'native'}),
            'native',
        )

        # --gpu-backend CLI flag overrides UNIXNU_GPU_BACKEND and board.toml
        parsed = cli.parser().parse_args(['build', 'payload', '--gpu-backend', 'm2v'])
        self.assertEqual(parsed.gpu_backend, 'm2v')
        self.assertEqual(
            runtime.resolve_gpu_backend(parsed, board_native, {'UNIXNU_GPU_BACKEND': 'native'}),
            'm2v',
        )

        # Reject invalid backend and native on legacy non-27 targets
        with self.assertRaisesRegex(Error, 'gpu_backend must be native or m2v'):
            runtime.resolve_gpu_backend(argparse.Namespace(gpu_backend=None), macos_spec, {'UNIXNU_GPU_BACKEND': 'bogus'})
        with self.assertRaisesRegex(Error, 'requires target macos27 or ios27'):
            runtime.resolve_gpu_backend(argparse.Namespace(gpu_backend='native'), ios17_spec, {})

    def _run_prepare_for_backend(self, gpu_backend=None, env_override=None, board_backend=None):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            (out / 'runtime').mkdir()
            (out / 'logs').mkdir()
            seed_path = out / 'runtime/data.dbr'
            write_seed(seed_path)
            cfg = out / '.config'
            cfg.write_text(f'CONFIG_XNU_OWNER_DATA_MOUNT=y\nCONFIG_XNU_OWNER_DATA_VOLUME_UUID="{IDENTITY}"\n')
            spec = {
                'tool': 'scripts/build-boot-runtime.py',
                'target': 'macos27',
                'build': '26C5035r',
                'gpu_addon': True,
                'trust_components': ['StaticTrustCache'],
            }
            if board_backend is not None:
                spec['gpu_backend'] = board_backend
            ctx = argparse.Namespace(
                board={
                    'payload': {'runtime': spec},
                    'userdata': {
                        'windows': [
                            {'name': 'OS', 'component': 'OS'},
                            {'name': 'SystemOS', 'component': 'Cryptex1,SystemOS'},
                            {'name': 'App', 'component': 'Cryptex1,AppOS'},
                        ]
                    },
                },
                tree=ROOT,
                device=out,
                work=out,
                logs=out / 'logs',
                config_path=cfg,
                need_config=lambda: parse_config(cfg.read_text()),
                args=argparse.Namespace(
                    data_ramdisk=str(seed_path),
                    owner_trust_cache=None,
                    trust_cache=None,
                    gpu_addon=None,
                    gpu_backend=gpu_backend,
                    init_data=False,
                ),
            )
            captured = {}
            disk_calls = []

            def fake_disk_image(component):
                disk_calls.append(component)
                return Path(f'/{component}.dmg')

            def fake_run(command, **kwargs):
                req_file = Path(command[-1])
                req = json.loads(req_file.read_text())
                captured.update(req)
                addon_out = Path(req['output']) / 'gpuaddon.bin'
                trust_out = Path(req['output']) / 'owner-trust.bundle'
                addon_out.write_bytes(b'NGPUADD2')
                trust_out.write_bytes(b'trust')
                (Path(req['output']) / 'generated.json').write_text(json.dumps({
                    'data_ramdisk': req['data_ramdisk'],
                    'gpu_addon': str(addon_out),
                    'trust_cache': str(trust_out),
                }))

            env = dict(os.environ)
            env.pop('UNIXNU_GPU_BACKEND', None)
            if env_override is not None:
                env['UNIXNU_GPU_BACKEND'] = env_override
            with patch.dict(os.environ, env, clear=True), \
                 patch.object(runtime, 'Ipsw') as mock_ipsw, \
                 patch.object(runtime, 'run', side_effect=fake_run):
                mock_ipsw.return_value.disk_image.side_effect = fake_disk_image
                mock_ipsw.return_value.extract.side_effect = lambda name: Path(f'/{name}.im4p')
                runtime.prepare(ctx, kernel_build=True)
            return captured, disk_calls

    def test_macos27_native_default_skips_prime_images(self):
        captured, disk_calls = self._run_prepare_for_backend()
        self.assertEqual(captured['gpu_backend'], 'native')
        self.assertNotIn('prime_images', captured)
        self.assertEqual(disk_calls, ['OS'])

    def test_macos27_m2v_fallback_populates_prime_images(self):
        captured, disk_calls = self._run_prepare_for_backend(env_override='m2v', board_backend='native')
        self.assertEqual(captured['gpu_backend'], 'm2v')
        self.assertEqual([item['name'] for item in captured['prime_images']], ['OS', 'SystemOS', 'App'])
        self.assertEqual(disk_calls, ['OS', 'OS', 'Cryptex1,SystemOS', 'Cryptex1,AppOS'])

    def test_shader_cache_install_command_cleans_symlink_and_exits_zero_when_absent(self):
        text = (ROOT / 'scripts/build-boot-runtime.py').read_text()
        match = re.search(r"command = \(\"source='/Library/GPUBundles/Shader Cache\.app'; \"\s*(.+?)\)\n\s*\(jobs / 'org\.unixnu\.shader-cache\.install\.plist'\)", text, re.S)
        self.assertIsNotNone(match)
        script_body = eval('("source=\'/Library/GPUBundles/Shader Cache.app\'; " ' + match.group(1) + ')')
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            src = root / 'GPUBundles/Shader Cache.app'
            dst = root / 'Applications/Shader Cache.app'
            (root / 'Applications').mkdir(parents=True)
            dst.symlink_to('/Library/GPUBundles/Shader Cache.app')
            rewritten = (script_body
                         .replace('/Library/GPUBundles/Shader Cache.app', str(src))
                         .replace('/Applications/Shader Cache.app', str(dst))
                         .replace('/bin/mkdir -p /Applications', f'/bin/mkdir -p "{root / "Applications"}"'))
            res = subprocess.run(['/bin/sh', '-c', rewritten], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertFalse(dst.is_symlink())
            self.assertFalse(dst.exists())


def _load_native_plugin_builder():
    spec = importlib.util.spec_from_file_location(
        'build_native_metal_plugin',
        ROOT / 'scripts/build-native-metal-plugin.py',
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class NativeMetalPluginHardeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.builder = _load_native_plugin_builder()

    def test_arch_flags_are_opt_in_and_preserve_quoted_arguments(self):
        for debug in (False, True):
            with self.subTest(debug=debug), patch.dict(os.environ, {}, clear=True):
                defaults = self.builder.compiler_flag_sets('/FakeSDK', debug=debug)
                os.environ['NM_ARCH_FLAGS'] = '-march=armv8.5-a "-DTEST=two words"'
                custom = self.builder.compiler_flag_sets('/FakeSDK', debug=debug)
                for old, new in zip(defaults, custom):
                    index = old.index('/FakeSDK') + 1
                    self.assertNotIn('-march=armv8.5-a', old)
                    self.assertEqual(new, old[:index] + ['-march=armv8.5-a', '-DTEST=two words'] + old[index:])

    def test_release_and_debug_compiler_flag_sets(self):
        c_flags, cxx_flags, objcxx_flags = self.builder.compiler_flag_sets('/FakeSDK', debug=False)
        for required in ('-O3', '-DNDEBUG', '-fno-exceptions', '-fno-unwind-tables',
                         '-fno-asynchronous-unwind-tables', '-fno-stack-protector'):
            self.assertIn(required, c_flags)
            self.assertIn(required, cxx_flags)
            self.assertIn(required, objcxx_flags)
        for required_cxx in ('-fno-cxx-exceptions', '-fno-rtti', '-fvisibility-inlines-hidden'):
            self.assertIn(required_cxx, cxx_flags)
            self.assertIn(required_cxx, objcxx_flags)
        for required_mm in ('-fno-objc-exceptions', '-fno-objc-arc-exceptions', '-fno-objc-msgsend-selector-stubs'):
            self.assertIn(required_mm, objcxx_flags)
            self.assertNotIn(required_mm, cxx_flags)

        dbg_c, dbg_cxx, dbg_mm = self.builder.compiler_flag_sets('/FakeSDK', debug=True)
        self.assertIn('-O2', dbg_c)
        self.assertIn('-g', dbg_mm)
        self.assertNotIn('-fno-exceptions', dbg_cxx)

        ios_c, ios_cxx, ios_mm = self.builder.compiler_flag_sets('/FakeIosSDK', debug=False, target='ios27')
        self.assertIn('arm64e-apple-ios27.0', ios_c)
        self.assertIn('arm64e-apple-ios27.0', ios_cxx)
        self.assertIn('arm64e-apple-ios27.0', ios_mm)

    def test_seed_framework_relpaths_are_relative_and_cover_desktop_apps(self):
        rels = self.builder.CORE_DESKTOP_FRAMEWORK_RELPATHS
        self.assertTrue(all(not Path(r).is_absolute() for r in rels))
        joined = '\n'.join(rels)
        for fw in (
            'SkyLight.framework',
            'QuartzCore.framework',
            'RenderBox.framework',
            'CoreImage.framework',
            'MediaCoreUI.framework',
            'CoreUI.framework',
            'IconRendering.framework',
            'SwiftUI.framework',
            'WebKit.framework',
            'WebCore.framework',
            'NeutrinoCore.framework',
            'PhotoImaging.framework',
            'PhotosUICore.framework',
            'VideoToolbox.framework',
            'CoreMedia.framework',
        ):
            self.assertIn(fw, joined)

    def test_extract_mtlb_slice_raw_fat32_and_gpu_archive_rejection(self):
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            mtlb_v1 = b'MTLB' + struct.pack('<HHHHHH', 1, 2, 7, 0, 27, 0) + bytes(88 - 16)
            mtlb_v2 = b'MTLB' + struct.pack('<HHHHHH', 1, 2, 8, 0, 27, 3) + bytes(88 - 16)

            raw_p = td_path / 'raw.metallib'
            raw_p.write_bytes(mtlb_v2)
            self.assertEqual(self.builder.extract_mtlb_slice(raw_p), mtlb_v2)

            # FAT32 container with one non-MTLB GPU binary slice + two MTLB slices -> selects highest version
            gpu_bin = b'AGX!' * 24
            off0 = 8 + 3 * 20
            off1 = off0 + len(gpu_bin)
            off2 = off1 + len(mtlb_v1)
            fat = (
                struct.pack('>II', 0xcafebabe, 3)
                + struct.pack('>IIIII', 0x01000013, 0, off0, len(gpu_bin), 0)
                + struct.pack('>IIIII', 0x01000017, 0, off1, len(mtlb_v1), 0)
                + struct.pack('>IIIII', 0x01000017, 0, off2, len(mtlb_v2), 0)
                + gpu_bin + mtlb_v1 + mtlb_v2
            )
            fat_p = td_path / 'fat.metallib'
            fat_p.write_bytes(fat)
            self.assertEqual(self.builder.extract_mtlb_slice(fat_p), mtlb_v2)

            # Pure GPU binary FAT32 archive without any MTLB slice -> None
            only_gpu = (
                struct.pack('>II', 0xcafebabe, 1)
                + struct.pack('>IIIII', 0x01000013, 0, 28, len(gpu_bin), 0)
                + gpu_bin
            )
            gpu_p = td_path / 'archive_bin.metallib'
            gpu_p.write_bytes(only_gpu)
            self.assertIsNone(self.builder.extract_mtlb_slice(gpu_p))

    @unittest.skipUnless(sys.platform == 'darwin', 'Mach-O clang/otool/nm audit test requires macOS')
    def test_audit_post_link_macho_enforces_release_hygiene(self):
        sdk = subprocess.check_output(['xcrun', '--sdk', 'macosx', '--show-sdk-path'], text=True).strip()
        clangxx = subprocess.check_output(['xcrun', '--sdk', 'macosx', '--find', 'clang++'], text=True).strip()
        otool = subprocess.check_output(['xcrun', '--sdk', 'macosx', '--find', 'otool'], text=True).strip()
        nm_tool = subprocess.check_output(['xcrun', '--sdk', 'macosx', '--find', 'nm'], text=True).strip()
        _, _, objcxx_flags = self.builder.compiler_flag_sets(sdk, debug=False)

        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)

            # 1. Clean hardened arm64e MH_BUNDLE passes with zero sync/stubs/personality
            clean_mm = td_path / 'clean.mm'
            clean_exe = td_path / 'CleanBundle'
            clean_mm.write_text(
                '#import <Foundation/Foundation.h>\n'
                'extern "C" int nm_test_entry(NSString *s) { return (int)[s length]; }\n'
            )
            subprocess.run([clangxx, *objcxx_flags, '-std=c++20', '-fobjc-arc', '-bundle',
                            str(clean_mm), '-framework', 'Foundation', '-o', str(clean_exe)], check=True)
            report = self.builder.audit_post_link_macho(clean_exe, otool, nm_tool, allow_exceptions=False)
            self.assertEqual(report['objc_sync_imports'], 0)
            self.assertEqual(report['objc_msgsend_stubs'], 0)
            self.assertEqual(report['cxx_objc_personality_imports'], 0)
            self.assertEqual(report['forbidden_symbols'], 0)

            # 2. @synchronized (_objc_sync_enter) or selector stubs rejected in release mode
            sync_mm = td_path / 'sync.mm'
            sync_exe = td_path / 'SyncBundle'
            sync_mm.write_text(
                '#import <Foundation/Foundation.h>\n'
                'extern "C" int nm_sync_entry(id obj) { @synchronized(obj) { return (int)[obj hash]; } }\n'
            )
            subprocess.run([clangxx, '-target', 'arm64e-apple-macos27.0', '-isysroot', sdk,
                            '-O2', '-std=c++20', '-fobjc-arc', '-bundle',
                            str(sync_mm), '-framework', 'Foundation', '-o', str(sync_exe)], check=True)
            with self.assertRaises(SystemExit):
                self.builder.audit_post_link_macho(sync_exe, otool, nm_tool, allow_exceptions=False)
            dbg_report = self.builder.audit_post_link_macho(sync_exe, otool, nm_tool, allow_exceptions=True)
            self.assertGreater(dbg_report['objc_sync_imports'], 0)

            # 3. Vulkan / Turnip / m2v symbols rejected in all modes
            vk_mm = td_path / 'vk.mm'
            vk_exe = td_path / 'VkBundle'
            vk_mm.write_text('extern "C" void vkCreateDevice(void) {}\n')
            subprocess.run([clangxx, *objcxx_flags, '-std=c++20', '-fobjc-arc', '-bundle',
                            str(vk_mm), '-o', str(vk_exe)], check=True)
            with self.assertRaises(SystemExit):
                self.builder.audit_post_link_macho(vk_exe, otool, nm_tool, allow_exceptions=True)

    def test_rust_source_stamp_and_workspace_clean_on_worktree_or_content_change(self):
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            wt_a = td_path / 'NativeMetal-wt-a'
            wt_b = td_path / 'NativeMetal-wt-b'
            for wt in (wt_a, wt_b):
                (wt / 'rust/metal-plan/src').mkdir(parents=True)
                (wt / 'schema/rust/src').mkdir(parents=True)
                (wt / 'Cargo.toml').write_text('[workspace]\nmembers = ["schema/rust", "rust/metal-plan"]\n')
                (wt / 'rust/metal-plan/Cargo.toml').write_text('[package]\nname = "metal-plan"\n')
                (wt / 'rust/metal-plan/src/lib.rs').write_text('pub const SLICE: usize = 16384;\n')
                (wt / 'schema/rust/Cargo.toml').write_text('[package]\nname = "native-metal-schema"\n')
                (wt / 'schema/rust/src/lib.rs').write_text('pub const ABI_VER: u32 = 1;\n')

            stamp_a = self.builder.compute_rust_source_stamp(wt_a, '037bb3e')
            stamp_b_same_content = self.builder.compute_rust_source_stamp(wt_b, '037bb3e')
            self.assertEqual(stamp_a['content_sha256'], stamp_b_same_content['content_sha256'])
            self.assertNotEqual(stamp_a, stamp_b_same_content)

            # Simulate editing a Rust file in wt_b with an OLDER mtime than wt_a's build artifacts
            rs_b = wt_b / 'rust/metal-plan/src/lib.rs'
            rs_b.write_text('pub const SLICE: usize = 4096;\n')
            os.utime(rs_b, (1_700_000_000, 1_700_000_000))
            stamp_b_edited = self.builder.compute_rust_source_stamp(wt_b, 'd5b1834')
            self.assertNotEqual(stamp_b_same_content['content_sha256'], stamp_b_edited['content_sha256'])

            work = td_path / 'work'
            cargo_target = work / 'cargo-target'
            cargo_target.mkdir(parents=True)
            clean_calls = []

            def fake_run(cmd, env=None, cwd=None):
                clean_calls.append(([str(c) for c in cmd], dict(env or {})))

            orig_run = self.builder.run
            self.builder.run = fake_run
            try:
                # 1. Missing stamp with existing cargo-target triggers clean of the 4 workspace crates
                stamp_path, cur = self.builder.ensure_fresh_rust_workspace(
                    work, '/fake/cargo', wt_a / 'Cargo.toml', cargo_target,
                    wt_a, '037bb3e', 'native-metal-v2-ffi', {'RUSTC_BOOTSTRAP': '1'},
                )
                self.assertEqual(len(clean_calls), 1)
                cmd0, _ = clean_calls[0]
                self.assertEqual(cmd0[:6], ['/fake/cargo', '+1.98.0', 'clean', '--release', '--target', 'arm64e-apple-darwin'])
                for crate in ('native-metal-schema', 'metal-plan', 'backend-xnu-adreno', 'native-metal-v2-ffi'):
                    self.assertIn(crate, cmd0)
                stamp_path.write_text(json.dumps(cur, indent=2, sort_keys=True) + '\n')

                # 2. Repeat build from identical source/rev/content skips clean
                clean_calls.clear()
                self.builder.ensure_fresh_rust_workspace(
                    work, '/fake/cargo', wt_a / 'Cargo.toml', cargo_target,
                    wt_a, '037bb3e', 'native-metal-v2-ffi', {'RUSTC_BOOTSTRAP': '1'},
                )
                self.assertEqual(len(clean_calls), 0)

                # 3. Switching to wt_b (even with older .rs mtime) unlinks old stamp and triggers clean
                stamp_path, cur_b = self.builder.ensure_fresh_rust_workspace(
                    work, '/fake/cargo', wt_b / 'Cargo.toml', cargo_target,
                    wt_b, 'd5b1834', 'native-metal-v2-ffi', {'RUSTC_BOOTSTRAP': '1'},
                )
                self.assertEqual(len(clean_calls), 1)
                self.assertFalse(stamp_path.exists())
            finally:
                self.builder.run = orig_run


if __name__ == '__main__':
    unittest.main()
