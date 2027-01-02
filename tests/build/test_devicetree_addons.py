#!/usr/bin/env python3
"""Unit tests for auto_serial, disjoint DRAM, boot_files, and arm64e series paths."""
import json
import os
from pathlib import Path
import runpy
import shutil
import stat
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
from unixnu import devicetree
from unixnu.util import Error


def parse_adt_node(data, offset=0):
    prop_count, child_count = struct.unpack_from('<II', data, offset)
    pos = offset + 8
    props = {}
    for _ in range(prop_count):
        name = data[pos:pos + 32].split(b'\0', 1)[0].decode('ascii')
        length = struct.unpack_from('<I', data, pos + 32)[0] & 0x7fffffff
        pos += 36
        props[name] = data[pos:pos + length]
        pos += (length + 3) & ~3
    children = {}
    for _ in range(child_count):
        cprops, ckids, pos = parse_adt_node(data, pos)
        cname = cprops['name'].rstrip(b'\0').decode('ascii')
        children[cname] = (cprops, ckids)
    return props, children, pos


def compile_dts(tmpdir: Path, name: str, memory_reg: str) -> Path:
    dts = tmpdir / f'{name}.dts'
    dtb = tmpdir / f'{name}.dtb'
    dts.write_text(f'''/dts-v1/;
/ {{
    #address-cells = <2>;
    #size-cells = <2>;
    compatible = "test,board";
    model = "Test Board";
    memory@80000000 {{
        device_type = "memory";
        reg = <{memory_reg}>;
    }};
    cpus {{
        #address-cells = <1>;
        #size-cells = <0>;
        timebase-frequency = <24000000>;
        cpu@0 {{
            device_type = "cpu";
            compatible = "arm,cortex-a55";
            reg = <0>;
        }};
    }};
    soc {{
        #address-cells = <2>;
        #size-cells = <2>;
        ranges;
        mmio@10000000 {{
            compatible = "test,mmio";
            reg = <0 0x10000000 0 0x1000>;
            unixnu,adt-name = "mmio";
        }};
    }};
}};
''')
    subprocess.run(['dtc', '-q', '-I', 'dts', '-O', 'dtb', '-o', str(dtb), str(dts)], check=True)
    return dtb


class StandaloneAdtTests(unittest.TestCase):
    def config(self, profile):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            os_profile = root / 'profile.toml'
            board = root / 'board.toml'
            os_profile.write_text(profile)
            board.write_text("""
[board]
os_profile = "other"
[payload.adt]
chip_id = "8142"
unique_chip_id = "required"
[os_overrides.target]
remove = ["payload.adt.root_match_volume_uuid"]
[os_overrides.target.payload.adt]
chip_id = "6050"
owned_memory_excluded_ranges = 64
owned_memory_outside_ranges = 64
[os_overrides.other.payload.adt]
chip_id = "9999"
""")
            script = ROOT / 'scripts/make-adt.py'
            args = [str(script), '--os-profile', str(os_profile), '--board', str(board),
                    '--dtb', str(root / 'board.dtb'), '--output', str(root / 'out.adt')]
            with patch.object(sys, 'argv', args), patch.object(devicetree, 'generate', return_value=b'') as gen:
                runpy.run_path(str(script), run_name='__main__')
            return gen.call_args.args[1]

    def test_selected_os_overrides_and_removals(self):
        cfg = self.config('[os]\nname = "target"\n[payload.adt]\nroot_match_volume_uuid = "unused"\n')
        self.assertEqual(cfg['payload']['adt'], dict(chip_id='6050', unique_chip_id='required',
                                                    owned_memory_excluded_ranges=64,
                                                    owned_memory_outside_ranges=64))
        self.assertNotIn('os_overrides', cfg)

    def test_unmatched_os_keeps_defaults(self):
        cfg = self.config('[os]\nname = "unknown"\n')
        self.assertEqual(cfg['payload']['adt'], dict(chip_id='8142', unique_chip_id='required'))

    def test_unnamed_input_does_not_guess_from_board(self):
        cfg = self.config('')
        self.assertEqual(cfg['payload']['adt']['chip_id'], '8142')


class HardwarePropertyTests(unittest.TestCase):
    def test_declarations_convert_big_endian_cells_without_exporting_metadata(self):
        entry = devicetree.FdtNode('panel', properties={
            'unixnu,adt-u32': b'width\0height\0', 'width': struct.pack('>I', 800), 'height': struct.pack('>I', 600),
            'unixnu,adt-u64': b'buffer-base\0', 'buffer-base': struct.pack('>II', 1, 0x20000000),
            'unixnu,adt-u32-array': b'channels\0', 'channels': struct.pack('>III', 0, 2, 3),
            'unlisted': bytes(4),
        })
        self.assertEqual(dict(devicetree.hardware_properties(entry, {})), {
            'width': struct.pack('<I', 800), 'height': struct.pack('<I', 600),
            'buffer-base': struct.pack('<Q', 0x120000000), 'channels': struct.pack('<III', 0, 2, 3),
        })

    def test_rejects_conflicting_missing_and_malformed_properties(self):
        for props, error in [
            ({'unixnu,adt-u32': b'reg\0'}, 'conflicting'),
            ({'unixnu,adt-u32': b'x\0', 'unixnu,adt-u64': b'x\0'}, 'conflicting'),
            ({'unixnu,adt-u32': b'x\0'}, 'missing'),
            ({'unixnu,adt-u64': b'x\0', 'x': bytes(4)}, 'invalid cell count'),
            ({'unixnu,adt-u32-array': b'x\0', 'x': b''}, 'nonempty'),
        ]:
            with self.subTest(props=props), self.assertRaisesRegex(Error, error):
                devicetree.hardware_properties(devicetree.FdtNode('panel', properties=props), {})


class AutoSerialTests(unittest.TestCase):
    def test_disabled_returns_empty(self):
        self.assertEqual(devicetree.device_serial_properties({}), [])

    def test_env_vars_bypass_store(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp) / 'local/device-serial.json'
            with patch.dict(os.environ, {
                'UNIXNU_SERIAL_NUMBER': 'ABC123DEF4',
                'UNIXNU_MLB_SERIAL_NUMBER': 'ABC123DEF456789GH',
            }, clear=False):
                os.environ.pop('UNIXNU_SERIAL_STORE', None)
                props = dict(devicetree.device_serial_properties({'auto_serial': True}, device=tmp))
            self.assertEqual(props['serial-number'].rstrip(b'\0'), b'ABC123DEF4')
            self.assertEqual(props['mlb-serial-number'].rstrip(b'\0'), b'ABC123DEF456789GH')
            self.assertFalse(store.exists())

    def test_persists_with_0600_and_supports_store_override(self):
        with tempfile.TemporaryDirectory() as tmp:
            override = Path(tmp) / 'custom/serial.json'
            with patch.dict(os.environ, {'UNIXNU_SERIAL_STORE': str(override)}, clear=False):
                os.environ.pop('UNIXNU_SERIAL_NUMBER', None)
                os.environ.pop('UNIXNU_MLB_SERIAL_NUMBER', None)
                first = dict(devicetree.device_serial_properties({'auto_serial': True}, device=tmp))
                second = dict(devicetree.device_serial_properties({'auto_serial': True}, device=tmp))
            self.assertEqual(first, second)
            self.assertTrue(override.is_file())
            self.assertEqual(stat.S_IMODE(override.stat().st_mode), 0o600)
            saved = json.loads(override.read_text())
            self.assertEqual(len(saved['serial_number']), 10)
            self.assertEqual(len(saved['mlb_serial_number']), 17)

    def test_unwritable_store_falls_back_without_crash(self):
        with tempfile.TemporaryDirectory() as tmp:
            blocker = Path(tmp) / 'not-a-dir'
            blocker.write_text('file')
            with patch.dict(os.environ, {'UNIXNU_SERIAL_STORE': str(blocker / 'serial.json')}, clear=False):
                os.environ.pop('UNIXNU_SERIAL_NUMBER', None)
                os.environ.pop('UNIXNU_MLB_SERIAL_NUMBER', None)
                props = dict(devicetree.device_serial_properties({'auto_serial': True}))
            self.assertEqual(len(props['serial-number']), 32)
            self.assertEqual(len(props['mlb-serial-number']), 32)


@unittest.skipUnless(shutil.which('dtc'), 'dtc required')
class DevicetreeGenerateTests(unittest.TestCase):
    def test_boot_files_reject_invalid_tables_and_duplicate_adt_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dtb = compile_dts(root, 'single', '0 0x80000000 0 0x10000000')
            blob = root / 'blob.bin'
            blob.write_bytes(b'data')
            for files, chosen, error in [
                (['blob.bin'], {}, 'must be a table'),
                ({'blob': 42}, {}, 'requires a file path'),
                ({'name': str(blob)}, {}, 'invalid ADT property name'),
                ({'blob': str(blob)}, {'boot-payload': {}}, 'conflicts with'),
            ]:
                cfg = {'payload': {'adt': {'boot_files': files}}, 'adt': {'chosen': chosen}}
                with self.subTest(files=files), self.assertRaisesRegex(Error, error):
                    devicetree.generate(dtb, cfg, tree=root)
            with blob.open('wb') as stream:
                stream.truncate(16 * 1024 * 1024 + 1)
            with self.assertRaisesRegex(Error, 'invalid size'):
                devicetree.generate(dtb, {'payload': {'adt': {'boot_files': {'blob': str(blob)}}}}, tree=root)

    def test_disjoint_dram_validation_and_boot_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dtb_disjoint = compile_dts(root, 'disjoint', '0 0x80000000 0 0x10000000 0x1 0x0 0 0x20000000')
            dtb_overlap = compile_dts(root, 'overlap', '0 0x80000000 0 0x20000000 0 0x90000000 0 0x10000000')

            with self.assertRaisesRegex(Error, 'Disjoint DRAM'):
                devicetree.generate(dtb_disjoint, {'payload': {'adt': {}}})

            with self.assertRaisesRegex(Error, 'overlap'):
                devicetree.generate(dtb_overlap, {
                    'payload': {'dram_size': '0x30000000', 'adt': {'owned_memory_excluded_ranges': 8}},
                })

            with self.assertRaisesRegex(Error, 'outside the valid physical DRAM size'):
                devicetree.generate(dtb_disjoint, {
                    'payload': {'dram_size': '0x20000000', 'adt': {'owned_memory_excluded_ranges': 8}},
                })

            with self.assertRaisesRegex(Error, 'outside the valid physical DRAM size'):
                devicetree.generate(dtb_disjoint, {
                    'payload': {'dram_size': '0xffffffffc0000000', 'adt': {'owned_memory_excluded_ranges': 8}},
                })

            fw_real = root / 'build/fw.bin'
            fw_real.parent.mkdir(parents=True)
            fw_real.write_bytes(b'fw-bytes')
            fw_link = root / 'build/fw-link.bin'
            fw_link.symlink_to(fw_real)
            cfg = {
                'payload': {
                    'dram_size': '0x30000000',
                    'adt': {
                        'owned_memory_excluded_ranges': 8,
                        'auto_serial': True,
                        'boot_files': {
                            'test-fw': '{tree}/build/fw.bin',
                            'test-link': '{tree}/build/fw-link.bin',
                        },
                    },
                },
                'adt': {'root': {'string': {'serial-number': 'EXPLICIT01'}}},
            }
            with patch.dict(os.environ, {'UNIXNU_SERIAL_STORE': str(root / 'serial.json')}, clear=False):
                os.environ.pop('UNIXNU_SERIAL_NUMBER', None)
                os.environ.pop('UNIXNU_MLB_SERIAL_NUMBER', None)
                adt = devicetree.generate(dtb_disjoint, cfg, tree=root, device=root)
            rprops, rkids, _ = parse_adt_node(adt)
            self.assertEqual(rprops['serial-number'].rstrip(b'\0'), b'EXPLICIT01')
            self.assertIn('mlb-serial-number', rprops)
            _, ckids, _ = parse_adt_node(adt)
            chosen_props, chosen_kids = ckids['chosen']
            self.assertEqual(struct.unpack('<Q', chosen_props['dram-size'])[0], 0x30000000)
            bp_props, _ = chosen_kids['boot-payload']
            self.assertEqual(bp_props['test-fw'], b'fw-bytes')
            self.assertEqual(bp_props['test-link'], b'fw-bytes')

            with self.assertRaisesRegex(Error, 'requires a build tree path'):
                devicetree.generate(dtb_disjoint, cfg, tree=None)

            empty = root / 'build/empty.bin'
            empty.write_bytes(b'')
            cfg_empty = {'payload': {'dram_size': '0x30000000', 'adt': {
                'owned_memory_excluded_ranges': 8, 'boot_files': {'e': '{tree}/build/empty.bin'}}}}
            with self.assertRaisesRegex(Error, 'invalid size'):
                devicetree.generate(dtb_disjoint, cfg_empty, tree=root)

            cfg_miss = {'payload': {'dram_size': '0x30000000', 'adt': {
                'owned_memory_excluded_ranges': 8, 'boot_files': {'m': '{tree}/build/missing.bin'}}}}
            with self.assertRaisesRegex(Error, 'missing'):
                devicetree.generate(dtb_disjoint, cfg_miss, tree=root)


class SeriesPathsTests(unittest.TestCase):
    def test_arm64e_series_entries_exist(self):
        series = ROOT / 'profiles/arch/arm64e/patches/xnu/series'
        for num, line in enumerate(series.read_text().splitlines(), 1):
            entry = line.strip()
            if not entry or entry.startswith('#'):
                continue
            self.assertTrue((series.parent / entry).is_file(), f'{series}:{num}: missing {entry}')


if __name__ == '__main__':
    unittest.main()
