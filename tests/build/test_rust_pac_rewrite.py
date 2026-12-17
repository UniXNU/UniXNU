"""Unittest wrapper and CLI integration test for scripts/rust-pac-rewrite.py."""
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / 'scripts/rust-pac-rewrite.py'
UNIT_SCRIPT = ROOT / 'scripts/test-rust-pac-rewrite.py'


def enc_blr(rn: int) -> int:
    return 0xD63F0000 | (rn << 5)


def enc_br(rn: int) -> int:
    return 0xD61F0000 | (rn << 5)


def enc_ret() -> int:
    return 0xD65F03C0


def enc_adr(rd: int, imm_bytes: int) -> int:
    immlo = imm_bytes & 3
    immhi = (imm_bytes >> 2) & 0x7FFFF
    return 0x10000000 | (immlo << 29) | (immhi << 5) | rd


def enc_add_shifted64(rd: int, rn: int, rm: int, lsl: int = 2) -> int:
    return 0x8B000000 | (rm << 16) | ((lsl & 0x3F) << 10) | (rn << 5) | rd


def enc_ldrh_reg_lsl1(rt: int, rn: int, rm: int) -> int:
    return 0x78607800 | (rm << 16) | (rn << 5) | rt


def enc_ldr64_uimm(rt: int, rn: int, byte_off: int) -> int:
    return 0xF9400000 | (((byte_off >> 3) & 0xFFF) << 10) | (rn << 5) | rt


def enc_mov64(rd: int, rm: int) -> int:
    return 0xAA0003E0 | (rm << 16) | rd


def enc_lsr64(rd: int, rn: int, shift: int) -> int:
    return 0xD340FC00 | ((shift & 0x3F) << 16) | (rn << 5) | rd


def build_synthetic_macho_and_map(functions: list[tuple[str, int, list[int]]], vmaddr: int = 0x10000):
    text_fileoff = 0x100
    text_vmaddr = vmaddr + text_fileoff

    words: list[int] = []
    sym_lines: list[str] = []
    tramp_addrs: dict[int, int] = {}

    for reg in range(30):
        pc = text_vmaddr + len(words) * 4
        tramp_addrs[reg] = pc
        words.extend([0xD503201F, 0xDAC143F0, enc_br(16)])
        sym_lines.append(f'0x{pc:08X}\t0x0000000C\t[  1] _nmb_pac_call_x{reg}')

    fn_meta: dict[str, tuple[int, int]] = {}
    for name, obj_idx, fn_words in functions:
        pc = text_vmaddr + len(words) * 4
        off = text_fileoff + len(words) * 4
        size = len(fn_words) * 4
        fn_meta[name] = (pc, off)
        words.extend(fn_words)
        sym_lines.append(f'0x{pc:08X}\t0x{size:08X}\t[  {obj_idx}] {name}')

    text_size = len(words) * 4
    total_size = text_fileoff + text_size
    image = bytearray(total_size)

    # mach_header_64 + LC_SEGMENT_64(__TEXT, nsects=1) + section_64(__TEXT,__text)
    struct.pack_into('<IIIIIIII', image, 0, 0xFEEDFACF, 0x0100000C, 0x80000002, 8, 1, 72 + 80, 0, 0)
    struct.pack_into(
        '<II16sQQQQIIII',
        image,
        32,
        0x19,
        72 + 80,
        b'__TEXT\x00' + b'\x00' * 9,
        vmaddr,
        total_size,
        0,
        total_size,
        5,
        5,
        1,
        0,
    )
    struct.pack_into(
        '<16s16sQQIIIIIIII',
        image,
        32 + 72,
        b'__text\x00' + b'\x00' * 9,
        b'__TEXT\x00' + b'\x00' * 9,
        text_vmaddr,
        text_size,
        text_fileoff,
        2,
        0,
        0,
        0x80000400,
        0,
        0,
        0,
    )
    for idx, w in enumerate(words):
        struct.pack_into('<I', image, text_fileoff + idx * 4, w)

    link_map = '\n'.join([
        '# Path: test.bundle',
        '# Arch: arm64e',
        '# Object files:',
        '[  1] /tmp/RustPacBoundary.o',
        '[  2] /tmp/libnative_metal_v2_ffi_pac.a(rust_mod.o)',
        '# Sections:',
        '# Address\tSize\tSegment\tSection',
        f'0x{text_vmaddr:08X}\t0x{text_size:08X}\t__TEXT\t__text',
        '# Symbols:',
        '# Address\tSize\tFile\tName',
        *sym_lines,
        '',
    ])
    return image, link_map, tramp_addrs, fn_meta


def expected_branch(is_blr: bool, pc: int, target: int) -> int:
    delta = (target - pc) >> 2
    return (0x94000000 if is_blr else 0x14000000) | (delta & 0x3FFFFFF)


class RustPacRewriteTests(unittest.TestCase):
    def test_upstream_unit_suite_passes(self):
        proc = subprocess.run([sys.executable, str(UNIT_SCRIPT)], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn('PASS: all rust-pac-rewrite.py unit tests', proc.stdout)

    def test_cli_rewrites_and_audits_macho_image(self):
        functions = [
            ('_c_helper_untouched', 1, [enc_blr(8), enc_br(3)]),
            ('_rust_calls', 2, [enc_blr(8), enc_ldr64_uimm(3, 8, 24), enc_br(3)]),
            ('_rust_jt_compressed', 2, [
                enc_lsr64(16, 8, 32),
                enc_adr(9, 20),
                enc_ldrh_reg_lsl1(10, 11, 8),
                enc_add_shifted64(9, 9, 10, lsl=2),
                enc_mov64(20, 21),
                enc_br(9),
                enc_ret(),
            ]),
        ]
        image, link_map, tramps, fn_meta = build_synthetic_macho_and_map(functions)
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            img_path = td_path / 'NativeAdrenoMetal'
            map_path = td_path / 'NativeAdrenoMetal.map'
            img_path.write_bytes(image)
            map_path.write_text(link_map)

            proc = subprocess.run(
                [sys.executable, str(SCRIPT), str(img_path), str(map_path), 'libnative_metal_v2_ffi_pac.a'],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn('1 blr, 1 br (tail-calls), 1 jump-table br preserved', proc.stdout)

            rewritten = img_path.read_bytes()
            c_pc, c_off = fn_meta['_c_helper_untouched']
            self.assertEqual(struct.unpack_from('<I', rewritten, c_off)[0], enc_blr(8))
            self.assertEqual(struct.unpack_from('<I', rewritten, c_off + 4)[0], enc_br(3))
            r_pc, r_off = fn_meta['_rust_calls']
            self.assertEqual(struct.unpack_from('<I', rewritten, r_off)[0], expected_branch(True, r_pc, tramps[8]))
            self.assertEqual(struct.unpack_from('<I', rewritten, r_off + 8)[0], expected_branch(False, r_pc + 8, tramps[3]))
            jt_pc, jt_off = fn_meta['_rust_jt_compressed']
            self.assertEqual(struct.unpack_from('<I', rewritten, jt_off + 20)[0], enc_br(9))

            audit = subprocess.run(
                [sys.executable, str(SCRIPT), '--audit-only', str(img_path), str(map_path), 'libnative_metal_v2_ffi_pac.a'],
                capture_output=True,
                text=True,
            )
            self.assertEqual(audit.returncode, 0, audit.stdout + audit.stderr)
            self.assertIn('AUDIT PASS: 1 jump-table br preserved, 1 tail-call br + 1 blr', audit.stdout)

    def test_cli_fails_closed_on_x30(self):
        functions = [('_rust_bad_x30', 2, [enc_blr(30)])]
        image, link_map, _, _ = build_synthetic_macho_and_map(functions)
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            img_path = td_path / 'NativeAdrenoMetal'
            map_path = td_path / 'NativeAdrenoMetal.map'
            img_path.write_bytes(image)
            map_path.write_text(link_map)
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), str(img_path), str(map_path), 'libnative_metal_v2_ffi_pac.a'],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn('x30', proc.stderr + proc.stdout)


if __name__ == '__main__':
    unittest.main()
