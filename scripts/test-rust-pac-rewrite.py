#!/usr/bin/env python3
"""Unit tests for jump-table-aware, fail-closed rust-pac-rewrite.py."""
import importlib.util
import struct
from pathlib import Path

rp = Path(__file__).resolve().with_name('rust-pac-rewrite.py')
spec = importlib.util.spec_from_file_location('rust_pac_rewrite', rp)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def enc_adr(rd: int, pc: int, target: int) -> int:
    imm = target - pc
    immlo = imm & 3
    immhi = (imm >> 2) & 0x7FFFF
    return 0x10000000 | (immlo << 29) | (immhi << 5) | rd


def enc_add_lsl(rd: int, rn: int, rm: int, shift_imm: int) -> int:
    return 0x8B000000 | (rm << 16) | (shift_imm << 10) | (rn << 5) | rd


def enc_ldrb_reg(rt: int, rn: int, rm: int) -> int:
    return 0x38606800 | (rm << 16) | (rn << 5) | rt


def enc_ldrh_reg(rt: int, rn: int, rm: int) -> int:
    return 0x78607800 | (rm << 16) | (rn << 5) | rt


def enc_ldrsw_reg(rt: int, rn: int, rm: int) -> int:
    return 0xB8A07800 | (rm << 16) | (rn << 5) | rt


def enc_br(rn: int) -> int:
    return 0xD61F0000 | (rn << 5)


def enc_blr(rn: int) -> int:
    return 0xD63F0000 | (rn << 5)


def enc_str_uimm_w(rt: int, rn: int, imm_bytes: int) -> int:
    return 0xB9000000 | ((imm_bytes >> 2) << 10) | (rn << 5) | rt


def enc_ldr_x_uimm(rt: int, rn: int, imm_bytes: int) -> int:
    return 0xF9400000 | ((imm_bytes >> 3) << 10) | (rn << 5) | rt


def enc_mov_x(rd: int, rm: int) -> int:
    return 0xAA0003E0 | (rm << 16) | rd


def enc_bl(pc: int, tgt: int) -> int:
    return 0x94000000 | (((tgt - pc) >> 2) & 0x3FFFFFF)


def enc_add_sp(imm: int) -> int:
    return 0x910003FF | (imm << 10)


def enc_nop() -> int:
    return 0xD503201F


def make_env(insns: list[int], sym_name: str = '_rust_fn', sym_base: int = 0x1000, extra_const: bytes = b''):
    # Trampolines at 0x2000 + 4*i
    buf = bytearray(0x4000)
    for i, w in enumerate(insns):
        struct.pack_into('<I', buf, sym_base + 4 * i, w)
    if extra_const:
        buf[0x3000:0x3000 + len(extra_const)] = extra_const
    syms = [(0x2000 + 4 * r, 4, 2, f'_nmb_pac_call_x{r}') for r in range(30)]
    syms.append((sym_base, len(insns) * 4, 1, sym_name))
    secs = [(0x1000, 0x2000, 0x1000), (0x3000, 0x1000, 0x3000)]
    return buf, syms, secs


# 1. Compressed ldrh jump table with scheduled str between add and br (exact prepare_batch_impl shape)
base = 0x1000
insns = [
    enc_adr(9, base + 0, base + 20),       # adr x9, base+20
    enc_ldrh_reg(10, 11, 8),               # ldrh w10, [x11, x8, lsl #1]
    enc_add_lsl(9, 9, 10, 2),              # add x9, x9, x10, lsl #2
    enc_str_uimm_w(3, 31, 0x1a8),          # str w3, [sp, #0x1a8]
    enc_br(9),                             # br x9
    enc_nop(),                             # target at base+20
]
buf, syms, secs = make_env(insns)
c = mod.rewrite_image_bytes(buf, syms, {1}, 0x1000, 0x3000, 0, 0, secs)
assert c == {'blr': 0, 'br': 0, 'jump_table': 1}, c
assert struct.unpack_from('<I', buf, base + 16)[0] == enc_br(9)
a = mod.audit_no_rewritten_jump_tables(buf, syms, {1}, 0x1000, 0x3000, 0, 0, secs)
assert a == {'preserved_jt': 1, 'rewritten_br': 0, 'rewritten_blr': 0}, a

# 2. Compressed ldrb jump table targeting x16 (cd770 shape)
insns2 = [
    enc_adr(16, base + 0, base + 16),
    enc_ldrb_reg(17, 12, 14),
    enc_add_lsl(16, 16, 17, 2),
    enc_br(16),
    enc_nop(),
]
buf, syms, secs = make_env(insns2)
c = mod.rewrite_image_bytes(buf, syms, {1}, 0x1000, 0x3000, 0, 0, secs)
assert c == {'blr': 0, 'br': 0, 'jump_table': 1}, c
assert struct.unpack_from('<I', buf, base + 12)[0] == enc_br(16)

# 3. 32-bit ldrsw signed byte-offset jump table
insns3 = [
    enc_adr(9, base + 0, base + 16),
    enc_ldrsw_reg(10, 11, 8),
    enc_add_lsl(9, 9, 10, 0),
    enc_br(9),
    enc_nop(),
]
buf, syms, secs = make_env(insns3)
c = mod.rewrite_image_bytes(buf, syms, {1}, 0x1000, 0x3000, 0, 0, secs)
assert c == {'blr': 0, 'br': 0, 'jump_table': 1}, c

# 4. Tail calls: ptr_load, epilogue, bl_ret_x0, leaf_arg, outlined_tail_call + blr
for label, tc_insns, sname in [
    ('ptr_load', [enc_ldr_x_uimm(8, 0, 0), enc_br(8)], '_tc_ldr'),
    ('epilogue', [enc_add_sp(0x40), enc_br(3)], '_tc_epi'),
    ('bl_ret', [enc_bl(base, base + 0x100), enc_mov_x(1, 0), enc_br(1)], '_tc_bl'),
    ('leaf_arg', [enc_br(0)], '_tc_leaf'),
    ('outlined', [enc_mov_x(0, 21), enc_br(8)], '_OUTLINED_FUNCTION_1'),
    ('outlined_callee_saved', [enc_mov_x(0, 19), enc_mov_x(1, 20), enc_br(23)], '_OUTLINED_FUNCTION_38'),
]:
    buf, syms, secs = make_env(tc_insns, sym_name=sname)
    c = mod.rewrite_image_bytes(buf, syms, {1}, 0x1000, 0x3000, 0, 0, secs)
    assert c == {'blr': 0, 'br': 1, 'jump_table': 0}, (label, c)
    a = mod.audit_no_rewritten_jump_tables(buf, syms, {1}, 0x1000, 0x3000, 0, 0, secs)
    assert a == {'preserved_jt': 0, 'rewritten_br': 1, 'rewritten_blr': 0}, (label, a)

# 5. Fail-closed negatives
for label, bad_insns in [
    ('blr_x30', [enc_blr(30)]),
    ('br_x30', [enc_br(30)]),
    ('unclassified_br', [enc_nop(), enc_br(12)]),
    ('adr_outside_sym', [enc_adr(9, base, base + 0x400), enc_ldrh_reg(10, 11, 8), enc_add_lsl(9, 9, 10, 2), enc_br(9)]),
    ('clobbered_between_add_br', [enc_adr(9, base, base + 20), enc_ldrh_reg(10, 11, 8), enc_add_lsl(9, 9, 10, 2), enc_mov_x(9, 15), enc_br(9), enc_nop()]),
]:
    buf, syms, secs = make_env(bad_insns)
    try:
        mod.rewrite_image_bytes(buf, syms, {1}, 0x1000, 0x3000, 0, 0, secs)
        raise AssertionError(f'Expected fail-closed error for {label}')
    except RuntimeError:
        pass

# 6. Audit catches manually corrupted jump table (b _nmb_pac_call_x9)
buf, syms, secs = make_env(insns)
delta = ((0x2000 + 4 * 9) - (base + 16)) >> 2
struct.pack_into('<I', buf, base + 16, 0x14000000 | (delta & 0x3FFFFFF))
try:
    mod.audit_no_rewritten_jump_tables(buf, syms, {1}, 0x1000, 0x3000, 0, 0, secs)
    raise AssertionError('Audit should reject rewritten jump table!')
except RuntimeError:
    pass

# 7. PACIA1716 / AUTIA1716 / PACIASP / AUTIASP must NOT be treated as non-writing hints
assert not mod.is_definitely_non_writing(0xD503211F, 17)  # PACIA1716
assert not mod.is_definitely_non_writing(0xD503219F, 17)  # AUTIA1716
assert not mod.is_definitely_non_writing(0xD503233F, 30)  # PACIASP
assert not mod.is_definitely_non_writing(0xD50323BF, 30)  # AUTIASP
assert mod.is_definitely_non_writing(0xD503201F, 17)      # NOP
assert mod.is_definitely_non_writing(0xD503245F, 17)      # BTI c
assert mod.is_definitely_non_writing(0xA9BF7BFD, 8)       # STP x29, x30, [sp, #-16]! (Rn=sp != 8)
assert not mod.is_definitely_non_writing(0xA9BF0509, 8)   # STP x9, x1, [x8, #-16]! (Rn=x8 == 8)
assert mod.is_definitely_non_writing(0xF8008520, 8)       # STR x0, [x9], #8 (Rn=x9 != 8)
assert not mod.is_definitely_non_writing(0xF8008500, 8)   # STR x0, [x8], #8 (Rn=x8 == 8)
assert mod.is_definitely_non_writing(0xF8408520, 8)       # LDR x0, [x9], #8 (Rt=0, Rn=9 != 8)
assert not mod.is_definitely_non_writing(0xF8408500, 8)   # LDR x0, [x8], #8 (Rn=8 == 8)
assert mod.is_definitely_non_writing(0x58000040, 8)       # LDR x0, literal (Rt=0 != 8)
assert mod.is_definitely_non_writing(0x93C10C20, 8)       # EXTR x0, x1, x1, #3 (Rd=0 != 8)
assert mod.is_definitely_non_writing(0x9AC20820, 8)       # UDIV x0, x1, x2 (Rd=0 != 8)
assert mod.is_definitely_non_writing(0xDAC01020, 8)       # CLZ x0, x1 (Rd=0 != 8)

# 8. adrp+add scheduled BETWEEN adr and ldrh (requires tcur = ld_pc - 4) + bad table entry rejected
def enc_adrp(rd, pc, target_page):
    imm = (target_page >> 12) - (pc >> 12)
    immlo = imm & 3
    immhi = (imm >> 2) & 0x7FFFF
    return 0x90000000 | (immlo << 29) | (immhi << 5) | rd

def enc_add_imm(rd, rn, imm12):
    return 0x91000000 | ((imm12 & 0xFFF) << 10) | (rn << 5) | rd

insns_between = [
    enc_adr(9, base + 0, base + 24),
    enc_adrp(11, base + 4, 0x1000),
    enc_add_imm(11, 11, 0x800),
    enc_ldrh_reg(10, 11, 8),
    enc_add_lsl(9, 9, 10, 2),
    enc_br(9),
    enc_nop(),
]
buf, syms, secs = make_env(insns_between)
struct.pack_into('<H', buf, 0x1800, 0)  # entry[0]=0 -> base+24 inside sym
c = mod.rewrite_image_bytes(buf, syms, {1}, 0x1000, 0x3000, 0, 0, secs)
assert c == {'blr': 0, 'br': 0, 'jump_table': 1}, c
# Corrupt entry[0] -> out of sym -> MUST fail closed (not misclassified as tail call even with outlined name!)
buf_bad, syms_bad, secs_bad = make_env(insns_between, sym_name='_OUTLINED_FUNCTION_9')
struct.pack_into('<H', buf_bad, 0x1800, 0x4000)
try:
    mod.rewrite_image_bytes(buf_bad, syms_bad, {1}, 0x1000, 0x3000, 0, 0, secs_bad)
    raise AssertionError('Expected fail-closed error for broken JT in outlined symbol')
except RuntimeError:
    pass

# 9. lJTI symbol skipped in BOTH rewrite and audit, and data_in_code range skipped cleanly
buf_jti, syms_jti, secs_jti = make_env([enc_nop(), enc_br(12)], sym_name='lJTI0_0')
c = mod.rewrite_image_bytes(buf_jti, syms_jti, {1}, 0x1000, 0x3000, 0, 0, secs_jti)
a = mod.audit_no_rewritten_jump_tables(buf_jti, syms_jti, {1}, 0x1000, 0x3000, 0, 0, secs_jti)
assert c == {'blr': 0, 'br': 0, 'jump_table': 0} and a == {'preserved_jt': 0, 'rewritten_br': 0, 'rewritten_blr': 0}
buf_dice, syms_dice, secs_dice = make_env([enc_nop(), enc_br(12)])
c = mod.rewrite_image_bytes(buf_dice, syms_dice, {1}, 0x1000, 0x3000, 0, 0, secs_dice, data_in_code=[(base + 4, base + 8)])
a = mod.audit_no_rewritten_jump_tables(buf_dice, syms_dice, {1}, 0x1000, 0x3000, 0, 0, secs_dice, data_in_code=[(base + 4, base + 8)])
assert c == {'blr': 0, 'br': 0, 'jump_table': 0} and a == {'preserved_jt': 0, 'rewritten_br': 0, 'rewritten_blr': 0}

print('PASS: all rust-pac-rewrite.py unit tests (ldrb/ldrh/ldrsw JT, 5 tail-call classes, PAC hint guard, adrp-between-adr-ldrh, broken-JT fail-closed, lJTI/LC_DATA_IN_CODE audit parity)')
