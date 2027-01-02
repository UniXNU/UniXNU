#!/usr/bin/env python3
"""Unit tests for strictly opt-in device hooks (device os-profiles, device: archives, bootimg v4 append_dtb=false, dynamic kit storage)."""
import hashlib
import importlib.util
import json
import os
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))

from unixnu import bootimg, kernel, profiles  # noqa: E402


class OptInDeviceHooksTests(unittest.TestCase):
    def test_profiles_os_fallback_to_device_os_profiles(self):
        with tempfile.TemporaryDirectory() as td:
            dev = Path(td) / 'dev'
            (dev / 'os-profiles/ios-27.0.1-24A446-v57ap').mkdir(parents=True)
            (dev / 'os-profiles/ios-27.0.1-24A446-v57ap/profile.toml').write_text(
                '[os]\narch = "arm64e"\n'
            )
            (dev / 'board.toml').write_text(
                'schema_version = 2\n[board]\nsoc_source = "sm8550"\nos_profile = "ios-27.0.1-24A446-v57ap"\n'
            )
            soc = Path(td) / 'soc'
            soc.mkdir()
            (soc / 'soc.toml').write_text('[soc]\nname = "sm8550"\n')

            ctx = SimpleNamespace(
                root=ROOT,
                device=dev,
                args=SimpleNamespace(os=None),
                raw_board={'board': {'soc_source': 'sm8550', 'os_profile': 'ios-27.0.1-24A446-v57ap'}},
            )
            # Upstream profiles still win for sheng profiles
            self.assertEqual(profiles.resolve_os(ctx, 'ipados-27.0.1-24A446'), 'ipados-27.0.1-24A446')
            self.assertEqual(profiles.resolve_os(ctx, 'macos-27.3-26C5035r'), 'macos-27.3-26C5035r')
            self.assertEqual(profiles.resolve_os(ctx, 'ios-27.0.1-24A446-v57ap'), 'ios-27.0.1-24A446-v57ap')
            self.assertEqual(profiles.resolve_os(ctx, 'ios-27'), 'ios-27.0.1-24A446-v57ap')

            with mock.patch('unixnu.feeds.resolve_soc', return_value=SimpleNamespace(path=soc)):
                loaded = profiles.load(ctx)
            self.assertEqual(ctx.profile_roots['os'], dev / 'os-profiles/ios-27.0.1-24A446-v57ap')
            self.assertEqual(loaded['board']['os_profile'], 'ios-27.0.1-24A446-v57ap')

    def test_resolve_os_with_two_macos_builds(self):
        def resolve(wanted, *configured):
            ctx = SimpleNamespace(root=ROOT, device=Path('/nonexistent'),
                                  raw_board={'os_overrides': {name: {} for name in configured}})
            return profiles.resolve_os(ctx, wanted)
        beta, final = 'macos-27.3-26C5035r', 'macos-27.3.1-26C91'
        self.assertEqual(resolve('macos-27', beta), beta)
        self.assertEqual(resolve('macos-27', final), final)
        self.assertEqual(resolve('macos-27.3'), beta)
        self.assertEqual(resolve('macos-27.3.1'), final)
        with self.assertRaises(profiles.Error):
            resolve('macos-27', beta, final)

    def test_kernel_device_prefix_in_preflight_and_build_archives(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            dev = tmp / 'device'
            tree = tmp / 'tree'
            logs = tmp / 'logs'
            (dev / 'scripts').mkdir(parents=True)
            (tree / 'scripts').mkdir(parents=True)
            logs.mkdir()
            dev_script = dev / 'scripts/build-board-foo.py'
            dev_script.write_text('#!/usr/bin/env python3\n')

            ctx = SimpleNamespace(
                schema_version=2,
                device=dev,
                tree=tree,
                work=tmp / 'work',
                logs=logs,
                modules={},
                component_specs=[],
                board={'kernel': {'archives': ['device:scripts/build-board-foo.py --flag']}, 'payload': {}},
                need_config=lambda: {'XNU_BUILD_ARCHIVES': True},
            )
            with mock.patch('unixnu.root_policies.prepare'):
                kernel.preflight(ctx)

            seen_cmds = []
            with mock.patch.object(kernel, 'run', side_effect=lambda cmd, **kw: seen_cmds.append(cmd)), \
                 mock.patch.object(kernel.components, 'sync_outputs'), \
                 mock.patch.object(kernel, 'xnu_env', return_value={}):
                kernel.build_archives(ctx, {})
            self.assertEqual(seen_cmds, [['python3', str(dev_script), '--flag']])

    def test_bootimg_v4_append_dtb_false_with_embedded_uefi_chunks(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            uefi = tmp / 'uefi'
            (uefi / 'Resources/Configs').mkdir(parents=True)
            (uefi / 'Resources/Scripts').mkdir(parents=True)
            (uefi / 'Resources/Configs/fuxi.toml').write_text(
                '[uefi_fd]\nbase = 0xa8001000\nsize = 0x2000\n'
                '[boot_shim]\nrequires_kernel_header = true\n'
            )
            # Minimal fake mkbootimg.py that REJECTS legacy v0 flags when --header_version >= 3
            (uefi / 'Resources/Scripts/mkbootimg.py').write_text(
                'import argparse, struct\n'
                'from pathlib import Path\n'
                'p = argparse.ArgumentParser()\n'
                'p.add_argument("--kernel", required=True)\n'
                'p.add_argument("--ramdisk", required=True)\n'
                'p.add_argument("-o", required=True)\n'
                'p.add_argument("--header_version", type=int, default=0)\n'
                'p.add_argument("--os_version", default="")\n'
                'p.add_argument("--os_patch_level", default="")\n'
                'p.add_argument("--cmdline", default="")\n'
                'a = p.parse_args()\n'
                'assert a.header_version == 4\n'
                'k = Path(a.kernel).read_bytes()\n'
                'r = Path(a.ramdisk).read_bytes()\n'
                'page = 4096\n'
                'hdr = bytearray(page)\n'
                'hdr[0:8] = b"ANDROID!"\n'
                'struct.pack_into("<4I", hdr, 8, len(k), len(r), 0, 1580)\n'
                'struct.pack_into("<I", hdr, 40, 4)\n'
                'pad = lambda b: b + b"\\x00" * ((-len(b)) % page)\n'
                'Path(a.o).write_bytes(bytes(hdr) + pad(k) + pad(r))\n'
            )
            fd = tmp / 'fuxi.fd'
            fd.write_bytes(b'\xBB' * 0x2000)
            rdk = tmp / 'payload.img'
            rdk.write_bytes(b'UNXNFAT1' + b'\x33' * 4088)
            shim = bytearray(0x1000)
            shim[56:60] = b'ARM\x64'
            struct.pack_into('<QQ', shim, 8, 0xa8001000, len(shim) + 0x2000)

            ctx = SimpleNamespace(
                work=tmp / 'work',
                tree=tmp / 'tree',
                board={
                    'firmware': {'config': 'fuxi'},
                    'bootimg': {
                        'image': {
                            'header_version': 4,
                            'append_dtb': False,
                            'embed_ramdisk_in_kernel': True,
                            'ramdisk_compression': 'uefi-chunks',
                            'kernel_compression': 'none',
                        }
                    },
                },
            )
            out_img = tmp / 'out/boot.img'
            with mock.patch.object(bootimg, 'compile_shim', return_value=bytes(shim)), \
                 mock.patch.object(bootimg.ramdisk_codec, 'encode',
                                   side_effect=lambda src, dst, u, t: dst.write_bytes(src.read_bytes())):
                built = bootimg.build(ctx, uefi, fd, dtb=None, ramdisk=rdk, output=out_img)
            self.assertTrue(built.is_file())
            report = json.loads((out_img.parent / 'boot.json').read_text())
            self.assertEqual(report['header_version'], 4)
            self.assertEqual(report['ramdisk_bytes'], 0)
            self.assertIsNone(report['dtb_sha256'])
            self.assertEqual(report['ramdisk_encoding'], 'uefi-chunks')

    def test_source_storage_dynamic_kit_and_v57ap_policy(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            dev = tmp / 'UniXNU-fuxi'
            tree = tmp / 'tree'
            dev.mkdir(parents=True)
            (dev / 'board.toml').write_text('[board]\nkit = "fuxi"\n')
            pol = dev / 'scripts/policies/ios-27.0.1-24A446-v57ap'
            img_sha = 'bb' * 32
            key = b'\x02' * 395
            key_sha = hashlib.sha256(key).hexdigest()
            for win in ('OS', 'SystemOS'):
                (pol / win).mkdir(parents=True)
                (pol / win / 'trusted-key.bin').write_bytes(key)
                hdr = bytearray(544)
                hdr[56:88] = bytes.fromhex(img_sha)
                (pol / win / 'manifest.bin').write_bytes(bytes(hdr))
                (pol / win / 'verification.json').write_text(json.dumps({
                    'real_c_signature_and_block_verification': True,
                    'image_sha256': img_sha,
                    'volume_uuid': 'AAAAAAAA-BBBB-CCCC-DDDD-EEEEEEEEEEEE',
                    'trusted_key_sha256': key_sha,
                }))
            (tree / 'kits/fuxi').mkdir(parents=True)
            for fn in ('SourceStorage.cpp', 'SourceRootPolicies.cpp', 'SourceRootBinding.cpp', 'BootLog.c',
                       'BootReset.c', 'BootProcessProbe.c', 'BootUiTraceProbe.c', 'BootProcessWorker.c',
                       'BootWatchdogPolicy.c', 'BootDiagExport.c', 'WifiFirmware.c', 'BluetoothFirmware.c'):
                (tree / 'kits/fuxi' / fn).write_text('/* fuxi */\n')
            for rel in ('drivers/ShengUfs/NativeUfs.cpp', 'drivers/RamBlock/NativeRamBlock.cpp',
                        'kits/VerifiedRoot/src/verified_root.c', 'kits/VerifiedRoot/adapters/xnu_crypto.c'):
                p = tree / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text('/* stub */\n')
            (tree / 'kits/VerifiedRoot/include').mkdir(parents=True, exist_ok=True)
            (tree / 'drivers/VirtioMmioBlock').mkdir(parents=True, exist_ok=True)
            (tree / 'refer/IOStorageFamily').mkdir(parents=True, exist_ok=True)
            (tree / 'refer/IOStorageFamily/IOBlockStorageDevice.cpp').write_text(
                'OSDefineMetaClassAndAbstractStructors(IOBlockStorageDevice,IOService)\n'
            )
            (tree / 'scripts').mkdir(parents=True, exist_ok=True)
            for sc in ('build-sheng-source-storage.py', 'build-sheng-source-drivers.py', 'kernel_target.py'):
                (tree / 'scripts' / sc).write_bytes((ROOT / 'scripts' / sc).read_bytes())
            (tree / 'scripts/prepare-storage-headers.py').write_text(
                'def prepare(storage, rev, out):\n    out.mkdir(parents=True, exist_ok=True)\n    return {"stub": True}\n'
            )
            (tree / 'scripts/unixnu').symlink_to(ROOT / 'scripts/unixnu')
            obj = tree / 'build/xnu/ios-obj/DEVELOPMENT_ARM64_BCM2837'
            for rel in ('iokit/DEVELOPMENT/IOPlatformExpert.cpo.json',
                        'osfmk/DEVELOPMENT/startup.o.json',
                        'bsd/DEVELOPMENT/kern_exec.o.json'):
                p = obj / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(json.dumps({'directory': str(tree), 'arguments': ['clang', '-c', 'x.c']}))
            env = dict(os.environ,
                       UNIXNU_DEVICE=str(dev),
                       UNIXNU_IPSW_BUILD='24A446',
                       UNIXNU_OS_PROFILE=str(dev / 'os-profiles/ios-27.0.1-24A446-v57ap/profile.toml'),
                       UNIXNU_XNU_ARCH='arm64e',
                       UNIXNU_IOS_VERSION='27.0',
                       UNIXNU_XNU_TARGET='ios',
                       UNIXNU_ROOT_OS_SHA256=img_sha,
                       UNIXNU_ROOT_OS_UUID='AAAAAAAA-BBBB-CCCC-DDDD-EEEEEEEEEEEE',
                       UNIXNU_ROOT_SYSTEMOS_SHA256=img_sha,
                       UNIXNU_ROOT_SYSTEMOS_UUID='AAAAAAAA-BBBB-CCCC-DDDD-EEEEEEEEEEEE')
            proc = subprocess.run(
                [sys.executable, str(tree / 'scripts/build-sheng-source-storage.py'), '--tree', str(tree), '--check-inputs'],
                env=env, capture_output=True, text=True, check=True,
            )
            self.assertIn('PASS', proc.stdout)

    def test_native_metal_ios_air_cache_flag_default_off(self):
        spec = importlib.util.spec_from_file_location('bnmp', ROOT / 'scripts/build-native-metal-plugin.py')
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        # Verify default parameter is False and requires explicit os_root
        import inspect
        sig = inspect.signature(mod.build_bundle)
        self.assertIn('ios_air_cache', sig.parameters)
        self.assertIs(sig.parameters['ios_air_cache'].default, False)
        self.assertIsNone(mod.ensure_desktop_seed_air_cache_tar(
            Path('/nonexistent'), Path('/nonexistent'), Path('/nonexistent'),
            {}, None, require_explicit_os_root=True,
        ))

    def test_devicetree_emits_optional_extra_platform_nodes_without_affecting_sheng(self):
        from unixnu import devicetree
        with tempfile.TemporaryDirectory() as td:
            dts = Path(td) / 'board.dts'
            dtb = Path(td) / 'board.dtb'
            dts.write_text(
                '/dts-v1/;\n/ {\n'
                '  model = "Test";\n'
                '  compatible = "test,board";\n'
                '  #address-cells = <2>;\n'
                '  #size-cells = <2>;\n'
                '  memory@80000000 { device_type = "memory"; reg = <0x0 0x80000000 0x0 0x40000000>; };\n'
                '  cpus { #address-cells = <1>; #size-cells = <0>; timebase-frequency = <19200000>;\n'
                '    cpu@0 { device_type = "cpu"; compatible = "arm,armv8"; reg = <0x0>; }; };\n'
                '};\n'
            )
            subprocess.run(['dtc', '-I', 'dts', '-O', 'dtb', '-o', str(dtb), str(dts)], check=True)
            base_cfg = {'adt': {'product': {'string': {'model': 'J120AP'}}, 'buttons': {'u32': {'home-button-type': 2}}}}
            with mock.patch('os.urandom', return_value=b'\x42' * 256):
                adt_sheng = devicetree.generate(dtb, base_cfg)
                adt_bb = devicetree.generate(dtb, {
                    'adt': {
                        **base_cfg['adt'],
                        'baseband': {
                            'string': {'compatible': 'baseband,mav23', 'model': 'mav23'},
                            'u32': {'chip-id': 2089185},
                        },
                    }
                })
            self.assertNotIn(b'baseband,mav23\0', adt_sheng)
            self.assertIn(b'baseband,mav23\0', adt_bb)
            self.assertIn(struct.pack('<I', 2089185), adt_bb)


if __name__ == '__main__':
    unittest.main()
