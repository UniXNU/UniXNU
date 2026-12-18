#!/usr/bin/env python3
"""Unit tests for hybrid 16K/4K page-size plumbing, CI fixes, components catalog, and porting-record rendering."""
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import tomllib
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
from unixnu import config, devicetree, kernel, payload, util


def _load_script(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Hybrid16KAndCoreTests(unittest.TestCase):
    def test_active_page_size_precedence(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cfg_16k = root / 'c16.config'
            cfg_16k.write_text('CONFIG_XNU_ARM64_16K_PAGES=y\n')
            cfg_4k = root / 'c4.config'
            cfg_4k.write_text('CONFIG_XNU_ARM64_16K_PAGES=n\n')
            cfg_unset = root / 'cunset.config'
            cfg_unset.write_text('CONFIG_XNU_OWNER_DATA_MOUNT=y\n')

            ctx_16 = SimpleNamespace(config_path=cfg_16k, board={'arch': {'page_size': 4096}})
            self.assertEqual(config.active_page_size(ctx_16), 16384)

            ctx_4 = SimpleNamespace(config_path=cfg_4k, board={'arch': {'page_size': 16384}})
            self.assertEqual(config.active_page_size(ctx_4), 4096)

            ctx_arch16 = SimpleNamespace(config_path=cfg_unset, board={'arch': {'page_size': 16384}})
            self.assertEqual(config.active_page_size(ctx_arch16), 16384)

            ctx_default = SimpleNamespace(config_path=cfg_unset, board={})
            self.assertEqual(config.active_page_size(ctx_default), 4096)

            ctx_bad = SimpleNamespace(config_path=cfg_unset, board={'arch': {'page_size': 8192}})
            with self.assertRaises(util.Error):
                config.active_page_size(ctx_bad)

    def test_xnu_env_16k_defaults_cs_hash_cache_off(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cfg = root / '.config'
            cfg.write_text('CONFIG_XNU_ARM64_16K_PAGES=y\n')
            dev_cfg_dir = root / 'device/configs'
            dev_cfg_dir.mkdir(parents=True)
            (dev_cfg_dir / 'test_defconfig').write_text('CONFIG_XNU_ARM64_16K_PAGES=y\n')
            ctx = SimpleNamespace(
                config_path=cfg,
                config=config.parse_config(cfg.read_text()),
                config_name='test_defconfig',
                device=root / 'device',
                board={'kernel': {'env': {'XNU_NATIVE_CS_HASH_CACHE': '1'}}},
                need_config=lambda: config.parse_config(cfg.read_text()),
            )
            # Merged .config carries fragment's CS_HASH_CACHE=y, but board defconfig only sets 16K -> defaults to 0.
            cfg.write_text('CONFIG_XNU_NATIVE_CS_HASH_CACHE=y\nCONFIG_XNU_ARM64_16K_PAGES=y\n')
            ctx.config = config.parse_config(cfg.read_text())
            env = kernel.xnu_env(ctx)
            self.assertEqual(env['XNU_ARM64_16K_PAGES'], '1')
            self.assertEqual(env['XNU_NATIVE_CS_HASH_CACHE'], '0')

            # Explicit override in device defconfig is respected.
            (dev_cfg_dir / 'test_defconfig').write_text('CONFIG_XNU_ARM64_16K_PAGES=y\nCONFIG_XNU_NATIVE_CS_HASH_CACHE=y\n')
            cfg.write_text('CONFIG_XNU_ARM64_16K_PAGES=y\nCONFIG_XNU_NATIVE_CS_HASH_CACHE=y\n')
            ctx.config = config.parse_config(cfg.read_text())
            env2 = kernel.xnu_env(ctx)
            self.assertEqual(env2['XNU_ARM64_16K_PAGES'], '1')
            self.assertEqual(env2['XNU_NATIVE_CS_HASH_CACHE'], '1')

    def test_validate_clang_bin_allows_minor_patch_drift_only(self):
        with tempfile.TemporaryDirectory() as td:
            directory = Path(td) / 'bin'
            directory.mkdir()
            for name in util.CLANGPDB_TOOLS:
                p = directory / name
                p.write_text('#!/bin/sh\nexit 0\n')
                p.chmod(0o755)
            with patch.object(util, 'run', side_effect=['clang version 23.1.0', 'LLD 23.1.8']):
                self.assertEqual(util.validate_clang_bin(directory), str(directory.resolve()) + '/')
            with patch.object(util, 'run', side_effect=['clang version 22.1.0', 'LLD 23.1.0']):
                with self.assertRaisesRegex(util.Error, 'matching LLVM and LLD'):
                    util.validate_clang_bin(directory)

    def test_devicetree_memory_size_16gib_and_floor(self):
        props = devicetree.memory_size({'owned_memory_size': '0x400000000'})
        self.assertEqual(props, [('darwinboot-memory-size', struct.pack('<Q', 0x400000000))])

        floor_props = devicetree.memory_floor({
            'owned_memory_size': '0x180000000',
            'owned_memory_excluded_ranges': 64,
            'owned_memory_floor': '0x900000000',
        })
        self.assertEqual(floor_props, [('darwinboot-memory-floor', struct.pack('<Q', 0x900000000))])

        with self.assertRaises(util.Error):
            devicetree.memory_floor({'owned_memory_floor': '0x900000000'})

    def test_payload_check_native_root_configurable_pmgr_symbol(self):
        with tempfile.TemporaryDirectory() as td:
            fake_kernel = Path(td) / 'kernel.macho'
            fake_kernel.write_bytes(b'')
            with patch.object(payload, 'tool', return_value='llvm-nm'), \
                 patch.object(payload, 'run', return_value='0000000000001000 T _custom_board_pmgr\n'):
                payload.check_native_root(fake_kernel, ['native-ufs-root=1', 'pmgr=2'], pmgr_symbol='_custom_board_pmgr')
                payload.check_native_root(fake_kernel, ['native-ufs-root=1', 'pmgr=2'], pmgr_symbol='')

    def test_porting_record_missing_evidence_does_not_raise_keyerror(self):
        pr = _load_script('porting_record', 'scripts/porting-record.py')
        areas = []
        for area_id in pr.AREAS:
            areas.append({
                'id': area_id,
                'status': 'planned',
                'inputs': ['test input'],
                'configuration': ['test config'],
                'procedure': ['test step'],
                'findings': ['test finding'],
                'completion': ['test completion'],
                'limits': ['test limit'],
                'next_action': ['test next'],
                'paths': ['board.toml'],
                'components': [],
                # Deliberately omit 'evidence' key!
            })
        record = {
            'schema_version': 1,
            'device': {'name': 'demo', 'soc': 'sm8550', 'os_profile': 'macos-27.3-26C5035r', 'summary': 'Demo'},
            'area': areas,
        }
        board = {'board': {'name': 'demo', 'soc': 'sm8550', 'os_profile': 'macos-27.3-26C5035r'}, 'components': {'include': []}}
        pr.validate(record, board, 'demo', allow_custom_components=True)
        rendered_en = pr.render(record, 'owner/demo', '0' * 40, zh=False)
        rendered_zh = pr.render(record, 'owner/demo', '0' * 40, zh=True)
        self.assertIn('Collect evidence using the next action.', rendered_en)
        self.assertIn('按下一步操作收集证据。', rendered_zh)

    def test_components_catalog_and_readmes(self):
        catalog = tomllib.loads((ROOT / 'components.toml').read_text())
        by_id = {c['id']: c for c in catalog['component']}
        for required in ('NativeMetal', 'AdrenoMetal', 'NativeIOA2Audio', 'QcomSdx70Baseband', 'QcomIris'):
            self.assertIn(required, by_id)
        self.assertNotIn('legacy_name', by_id['AdrenoMetal'])
        self.assertEqual(by_id['NativeMetal']['build'], ['build-native-metal-plugin.py'])
        self.assertEqual(by_id['NativeIOA2Audio']['build'], ['build-native-ioa2-audio.py'])

        readme_en = (ROOT / 'README.md').read_text(encoding='utf-8')
        readme_zh = (ROOT / 'README.zh-CN.md').read_text(encoding='utf-8')
        self.assertNotIn('\u2014', readme_en)
        self.assertIn('NativeMetal', readme_en)
        self.assertIn('CONFIG_XNU_ARM64_16K_PAGES', readme_en)
        self.assertNotIn('baidu.ma', readme_zh)
        self.assertIn('NativeMetal', readme_zh)

    @unittest.skipUnless(sys.platform == 'darwin', 'apple-auth-compat host build requires macOS')
    def test_apple_auth_compat_host_build_16k(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'auth'
            subprocess.run(
                [sys.executable, str(ROOT / 'scripts/apple-auth-compat/build.py'), str(out), 'host', '--pagesize', '16384', '--skip-anisetted'],
                check=True,
                capture_output=True,
                text=True,
            )
            report = json.loads((out / 'report.json').read_text())
            self.assertTrue(report['built'])
            self.assertEqual(report['page_size'], 16384)
            self.assertIn('lib/libunixnu_ios_auth_compat.dylib', report['files'])
            self.assertIn('daemons/org.unixnu.anisetted.plist', report['files'])


if __name__ == '__main__':
    unittest.main()
