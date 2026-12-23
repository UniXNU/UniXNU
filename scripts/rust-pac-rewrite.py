#!/usr/bin/env python3
"""Route inter-procedural indirect branches in linked Rust arm64e code through PAC-stripping trampolines.

  rust-pac-rewrite.py IMAGE MAP ARCHIVE_NAME

rustc's arm64e code invokes signed C/ObjC/vtable function pointers with plain blr/br, which faults on
arm64e unless routed through _nmb_pac_call_xN (mov x16, xN; xpaci x16; br x16).

CRITICAL AAPCS64 INVARIANT:
x16 (IP0) is scratch across inter-procedural calls/tail-calls, NOT across intra-function jump tables.
Therefore:
  - Every `blr Xn` (n != 30) is rewritten to `bl _nmb_pac_call_xN`.
  - Every `br Xn` is decoded backward within its enclosing symbol/basic block:
      * Verified LLVM intra-function jump-table branches (adr Xn, base + ldrb/ldrh/ldrsw + add Xn, Xn, ...)
        are LEFT UNTOUCHED (unsigned PC-relative local targets; preserves live x16).
      * Verified inter-procedural tail-call branches (epilogue, 64-bit pointer load / bl-result, or leaf
        function-pointer argument x0..x7) are rewritten to `b _nmb_pac_call_xN`.
      * Any unclassified `br Xn` or any `blr/br x30` FAILS CLOSED so silent miscompilation cannot ship.
"""
from __future__ import annotations

import re
import struct
import sys
from pathlib import Path


def _sxt(val: int, bits: int) -> int:
    sign = 1 << (bits - 1)
    return (val & (sign - 1)) - (val & sign)


def is_ctrl_barrier(w: int, allow_bl: bool = False) -> bool:
    """True if instruction breaks straight-line control flow when scanning backward."""
    if (w & 0xFC000000) == 0x14000000:  # B
        return True
    if (w & 0xFC000000) == 0x94000000:  # BL
        return not allow_bl
    if (w & 0xFF000010) == 0x54000000:  # B.cond
        return True
    if (w & 0x7E000000) == 0x34000000:  # CBZ/CBNZ
        return True
    if (w & 0x7E000000) == 0x36000000:  # TBZ/TBNZ
        return True
    if (w & 0xFE000000) == 0xD6000000:  # BR/BLR/RET/ERET/DRPS
        return True
    return False


def decode_adr(w: int, pc: int) -> tuple[int, int] | None:
    if (w & 0x9F000000) != 0x10000000:
        return None
    rd = w & 31
    imm21 = _sxt((((w >> 5) & 0x7FFFF) << 2) | ((w >> 29) & 3), 21)
    return rd, pc + imm21


def decode_adrp(w: int, pc: int) -> tuple[int, int] | None:
    if (w & 0x9F000000) != 0x90000000:
        return None
    rd = w & 31
    imm21 = _sxt((((w >> 5) & 0x7FFFF) << 2) | ((w >> 29) & 3), 21)
    return rd, (pc & ~0xFFF) + (imm21 << 12)


def decode_add_imm(w: int) -> tuple[int, int, int] | None:
    """64-bit ADD (immediate): Rd, Rn, imm."""
    if (w & 0xFF800000) != 0x91000000:
        return None
    rd = w & 31
    rn = (w >> 5) & 31
    imm12 = (w >> 10) & 0xFFF
    sh = (w >> 22) & 1
    return rd, rn, imm12 << (12 if sh else 0)


def decode_mov_reg(w: int) -> tuple[int, int] | None:
    """64-bit MOV Xd, Xm (ORR Xd, XZR, Xm)."""
    if (w & 0xFFE0FFE0) != 0xAA0003E0:
        return None
    return w & 31, (w >> 16) & 31


def decode_jt_add(w: int, reg: int) -> tuple[int, str] | None:
    """Match jump-table address calculation targeting X[reg]. Returns (offset_reg, mode) or None."""
    # ADD Xd, Xn, Xm, LSL #imm6
    if (w & 0xFF200000) == 0x8B000000:
        rd = w & 31
        rn = (w >> 5) & 31
        rm = (w >> 16) & 31
        shift = (w >> 22) & 3
        imm6 = (w >> 10) & 63
        if rd == reg and rn == reg and shift == 0:
            if imm6 == 2:
                return rm, 'scaled4'
            if imm6 == 0:
                return rm, 'byte'
    # ADD Xd, Xn, Wm, UXTW #2 / SXTW #0
    if (w & 0xFFE00000) == 0x8B200000:
        rd = w & 31
        rn = (w >> 5) & 31
        rm = (w >> 16) & 31
        opt = (w >> 13) & 7
        imm3 = (w >> 10) & 7
        if rd == reg and rn == reg:
            if opt == 2 and imm3 == 2:  # UXTW #2
                return rm, 'scaled4'
            if opt == 6 and imm3 == 0:  # SXTW #0
                return rm, 'byte'
    return None


def decode_jt_load(w: int, xm: int, mode: str) -> tuple[int, int] | None:
    """Match table element load into Xm/Wm. Returns (table_base_reg, elem_bytes) or None."""
    rt = w & 31
    if rt != xm:
        return None
    rn = (w >> 5) & 31
    if mode == 'scaled4':
        if (w & 0xFFE00C00) == 0x38600800:  # LDRB Wt, [Xn, Xm/Wm...]
            return rn, 1
        if (w & 0xFFE00C00) == 0x78600800:  # LDRH Wt, [Xn, Xm/Wm...]
            return rn, 2
    elif mode == 'byte':
        if (w & 0xFFE00C00) == 0xB8A00800:  # LDRSW Xt, [Xn, Xm/Wm...]
            return rn, 4
    return None


def is_definitely_non_writing(w: int, reg: int) -> bool:
    """True when instruction provably does NOT write GPR `reg` (0..30)."""
    # Explicit non-writing hints (NOP/YIELD/WFE/WFI/SEV/SEVL/ESB/CSDB/BTI) and barriers ONLY.
    # Deliberately excludes PACIA1716/AUTIA1716 (writes x17), PACIASP/AUTIASP/XPACLRI (writes x30).
    if w in (0xD503201F, 0xD503203F, 0xD503205F, 0xD503207F, 0xD503209F, 0xD50320BF,
             0xD503221F, 0xD503229F) or (w & 0xFFFFFF3F) == 0xD503241F or (w & 0xFFFFF000) == 0xD5033000:
        return True
    # Pure stores (unsigned offset, unscaled, register offset — NO pre/post writeback)
    if (w & 0x3BC00000) == 0x39000000:
        return True
    if (w & 0x3BE00C00) == 0x38000000:
        return True
    if (w & 0x3BE00C00) == 0x38200800:
        return True
    # STP / STNP (signed offset, or pre/post-index with Rn != reg)
    if (w & 0x3E400000) == 0x28000000:
        writeback = ((w >> 23) & 3) in (1, 3)
        return not writeback or ((w >> 5) & 31) != reg
    # Pre/post-index single stores (write only Rn)
    if (w & 0x3BE00400) == 0x38000400:
        return ((w >> 5) & 31) != reg
    # SIMD/FP loads & stores without writeback do not write GPRs
    if (w & 0x3F000000) == 0x3D000000 or (w & 0x3FC00000) == 0x2D000000 or (w & 0x3FC00000) == 0x2D400000:
        return True
    # CMP/CMN/TST / ADDS/SUBS/ANDS to XZR/WZR (Rd == 31)
    if (w & 31) == 31 and (
        (w & 0x1F000000) == 0x11000000 or
        (w & 0x1F200000) == 0x0B000000 or
        (w & 0x1FE00000) == 0x0B200000 or
        (w & 0x7F800000) == 0x72000000 or
        (w & 0x7F200000) == 0x6A000000
    ):
        return True
    rd = w & 31
    if rd != reg:
        # LDP / LDNP: check Rt2 != reg and (if pre/post-index) Rn != reg
        if (w & 0x3E400000) == 0x28400000:
            rt2 = (w >> 10) & 31
            rn = (w >> 5) & 31
            writeback = ((w >> 23) & 3) in (1, 3)
            return rt2 != reg and (not writeback or rn != reg)
        # Single loads (unsigned offset, unscaled, reg offset, literal; opc != 0 includes signed ldrsb/ldrsh/ldrsw) — no writeback
        if (w & 0x00C00000) != 0 and (
            (w & 0x3B000000) == 0x39000000 or
            (w & 0x3B200C00) == 0x38000000 or
            (w & 0x3B200C00) == 0x38200800
        ):
            return True
        if (w & 0x3F000000) == 0x18000000:  # LDR/LDRSW/PRFM literal
            return True
        # Pre/post-index single loads (writes Rt and Rn)
        if (w & 0x00C00000) != 0 and (w & 0x3B200400) == 0x38000400:
            return ((w >> 5) & 31) != reg
        # Common pure 1-dest GPR instructions
        if ((w & 0x1F000000) == 0x11000000 or  # ADD/SUB imm
            (w & 0x1F200000) == 0x0B000000 or  # ADD/SUB shifted
            (w & 0x1FE00000) == 0x0B200000 or  # ADD/SUB extended
            (w & 0x1F000000) == 0x12000000 or  # Logical imm
            (w & 0x1F000000) == 0x0A000000 or  # Logical shifted / MOV
            (w & 0x1F800000) == 0x13000000 or  # Bitfield
            (w & 0x7F800000) == 0x13800000 or  # EXTR
            (w & 0x1FE00000) == 0x1A800000 or  # CSEL/CSINC/CSINV/CSNEG
            (w & 0x7FE00000) == 0x1AC00000 or  # Data-processing 2-source (UDIV/SDIV/LSLV/...)
            (w & 0x7FE00000) == 0x5AC00000 or  # Data-processing 1-source (RBIT/REV/CLZ/CLS)
            (w & 0x1F800000) == 0x12800000 or  # MOVZ/MOVN/MOVK
            (w & 0x1F000000) == 0x10000000 or  # ADR/ADRP
            (w & 0x1FE00000) == 0x1B000000):   # MADD/MSUB/MUL
            return True
    return False


def is_64bit_ptr_load(w: int, reg: int) -> bool:
    """True if instruction loads a 64-bit value into X[reg]."""
    rt = w & 31
    if rt == reg:
        if (w & 0xFFC00000) == 0xF9400000:  # LDR Xt, [Xn, #uimm]
            return True
        if (w & 0xFFE00C00) == 0xF8600800:  # LDR Xt, [Xn, Xm...]
            return True
        if (w & 0xFFE00C00) in (0xF8400000, 0xF8400400, 0xF8400C00):  # LDUR / pre / post
            return True
        if (w & 0xFFFFFC00) == 0xC8DFFC00:  # LDAR Xt, [Xn]
            return True
        if (w & 0xFF000000) == 0x58000000:  # LDR Xt, literal
            return True
    # 64-bit LDP / LDNP (opc == 2, V == 0, L == 1)
    if (w & 0xFE400000) == 0xA8400000:
        rt2 = (w >> 10) & 31
        if rt == reg or rt2 == reg:
            return True
    return False


def is_epilogue_insn(w: int) -> bool:
    """True if instruction restores LR (x30) or tears down stack frame (ADD sp, sp, #imm)."""
    if (w & 0xFF8003FF) == 0x910003FF:  # ADD sp, sp, #imm
        return True
    if (w & 0xFE400000) == 0xA8400000 and (w & 31) == 29 and ((w >> 10) & 31) == 30:  # LDP x29, x30
        return True
    if is_64bit_ptr_load(w, 30):
        return True
    return False


def read_word(data: bytes | bytearray, pc: int, vmaddr: int, fileoff: int) -> int:
    return struct.unpack_from('<I', data, pc - vmaddr + fileoff)[0]


def verify_jump_table_br(
    data: bytes | bytearray,
    pc: int,
    reg: int,
    sym_start: int,
    sym_end: int,
    vmaddr: int,
    fileoff: int,
    text_sections: list[tuple[int, int, int]],
    max_lookback: int = 24,
) -> bool:
    """Strictly verify that `br X[reg]` at `pc` is an LLVM intra-function jump-table dispatch."""
    add_pc = None
    xm = None
    mode = None
    cur = pc - 4
    steps = 0
    while cur >= sym_start and steps < max_lookback:
        w = read_word(data, cur, vmaddr, fileoff)
        if is_ctrl_barrier(w):
            return False
        m = decode_jt_add(w, reg)
        if m is not None:
            add_pc = cur
            xm, mode = m
            break
        if not is_definitely_non_writing(w, reg):
            return False
        cur -= 4
        steps += 1
    if add_pc is None or xm is None or mode is None:
        return False

    base_addr = None
    tab_reg = None
    elem_bytes = None
    ld_pc = None
    cur = add_pc - 4
    steps = 0
    while cur >= sym_start and steps < max_lookback and (base_addr is None or tab_reg is None):
        w = read_word(data, cur, vmaddr, fileoff)
        if is_ctrl_barrier(w):
            break
        if base_addr is None:
            adr = decode_adr(w, cur)
            if adr is not None and adr[0] == reg:
                cand_base = adr[1]
                if (cand_base & 3) != 0 or not (sym_start <= cand_base < sym_end):
                    return False
                base_addr = cand_base
                cur -= 4
                steps += 1
                continue
            if not is_definitely_non_writing(w, reg):
                return False
        if tab_reg is None:
            ld = decode_jt_load(w, xm, mode)
            if ld is not None:
                tab_reg, elem_bytes = ld
                ld_pc = cur
                cur -= 4
                steps += 1
                continue
            if not is_definitely_non_writing(w, xm):
                return False
        cur -= 4
        steps += 1

    if base_addr is None or tab_reg is None or elem_bytes is None or ld_pc is None:
        return False

    # Start table-base lookback directly before ld_pc so adrp+add scheduled between adr and ldrb/ldrh/ldrsw is found.
    tab_add_off = None
    tab_addr = None
    tcur = ld_pc - 4
    tsteps = 0
    while tcur >= sym_start and tsteps < 12:
        w = read_word(data, tcur, vmaddr, fileoff)
        if is_ctrl_barrier(w):
            break
        adr = decode_adr(w, tcur)
        if adr is not None and adr[0] == tab_reg:
            tab_addr = adr[1] + (tab_add_off or 0)
            break
        ai = decode_add_imm(w)
        if tab_add_off is None and ai is not None and ai[0] == tab_reg and ai[1] == tab_reg:
            tab_add_off = ai[2]
            tcur -= 4
            tsteps += 1
            continue
        ap = decode_adrp(w, tcur)
        if ap is not None and ap[0] == tab_reg:
            tab_addr = ap[1] + (tab_add_off or 0)
            break
        if not is_definitely_non_writing(w, tab_reg):
            break
        tcur -= 4
        tsteps += 1

    if tab_addr is not None:
        sec_hit = None
        for s_addr, s_size, s_off in text_sections:
            if s_addr <= tab_addr and tab_addr + elem_bytes <= s_addr + s_size:
                sec_hit = (s_addr, s_size, s_off)
                break
        if sec_hit is None:
            return False
        e0_off = sec_hit[2] + (tab_addr - sec_hit[0])
        if elem_bytes == 1:
            tgt0 = base_addr + (data[e0_off] << 2)
        elif elem_bytes == 2:
            tgt0 = base_addr + (struct.unpack_from('<H', data, e0_off)[0] << 2)
        else:
            tgt0 = base_addr + struct.unpack_from('<i', data, e0_off)[0]
        if (tgt0 & 3) != 0 or not (sym_start <= tgt0 < sym_end):
            return False

    return True


def decode_any_jt_add(w: int, reg: int) -> bool:
    """Match jump-table-like `add X[reg], Xn, Xm/Wm, (lsl #2|lsl #0|uxtw #2|sxtw #0)` even when rn != reg."""
    if (w & 0xFF200000) == 0x8B000000:
        rd = w & 31
        shift = (w >> 22) & 3
        imm6 = (w >> 10) & 63
        if rd == reg and shift == 0 and imm6 in (0, 2):
            return True
    if (w & 0xFFE00000) == 0x8B200000:
        rd = w & 31
        opt = (w >> 13) & 7
        imm3 = (w >> 10) & 7
        if rd == reg and ((opt == 2 and imm3 == 2) or (opt == 6 and imm3 == 0)):
            return True
    return False


def has_jt_add_before_br(
    data: bytes | bytearray,
    pc: int,
    reg: int,
    sym_start: int,
    vmaddr: int,
    fileoff: int,
    max_lookback: int = 24,
) -> bool:
    """True when `br X[reg]` is directly fed by a jump-table-like `add X[reg], Xn, Xm, ...` in the same BB."""
    cur = pc - 4
    steps = 0
    while cur >= sym_start and steps < max_lookback:
        w = read_word(data, cur, vmaddr, fileoff)
        if is_ctrl_barrier(w):
            return False
        if decode_any_jt_add(w, reg):
            return True
        if not is_definitely_non_writing(w, reg):
            return False
        cur -= 4
        steps += 1
    return False


def verify_tail_call_br(
    data: bytes | bytearray,
    pc: int,
    reg: int,
    sym_start: int,
    sym_name: str,
    vmaddr: int,
    fileoff: int,
    max_lookback: int = 32,
) -> str | None:
    """Verify `br X[reg]` is an inter-procedural tail call. Returns reason string or None."""
    # T1: Epilogue right before br Xn (in same basic block)
    cur = pc - 4
    steps = 0
    while cur >= sym_start and steps < 16:
        w = read_word(data, cur, vmaddr, fileoff)
        if is_ctrl_barrier(w):
            break
        if is_epilogue_insn(w):
            return 'epilogue'
        cur -= 4
        steps += 1

    # T2: Direct/moved 64-bit pointer load or `bl` return value into `reg`
    # T3: Leaf thunk using untouched ABI argument register x0..x7
    tracked = reg
    cur = pc - 4
    steps = 0
    while cur >= sym_start and steps < max_lookback:
        w = read_word(data, cur, vmaddr, fileoff)
        if (w & 0xFC000000) == 0x94000000:  # BL
            if tracked == 0:
                return 'bl_ret_x0'
            break
        if (w & 0x7E000000) == 0x34000000:  # CBZ/CBNZ null-check
            cur -= 4
            steps += 1
            continue
        if is_ctrl_barrier(w):
            break
        if is_64bit_ptr_load(w, tracked):
            return 'ptr_load'
        mv = decode_mov_reg(w)
        if mv is not None and mv[0] == tracked:
            tracked = mv[1]
            cur -= 4
            steps += 1
            continue
        if not is_definitely_non_writing(w, tracked):
            return None
        cur -= 4
        steps += 1

    if cur < sym_start:
        if 0 <= tracked <= 7:
            return 'leaf_arg'
        if 'OUTLINED_FUNCTION_' in sym_name and (0 <= tracked <= 17 or 19 <= tracked <= 28):
            return 'outlined_tail_call'
    return None


def rewrite_image_bytes(
    data: bytearray,
    symbols: list[tuple[int, int, int, str]],
    rust_files: set[int],
    text_lo: int,
    text_hi: int,
    vmaddr: int,
    fileoff: int,
    text_sections: list[tuple[int, int, int]],
    data_in_code: list[tuple[int, int]] | None = None,
) -> dict[str, int]:
    dice = data_in_code or []
    tramp: dict[int, int] = {}
    for address, size, index, name in symbols:
        m = re.fullmatch(r'_nmb_pac_call_x(\d+)', name)
        if m:
            tramp[int(m.group(1))] = address
    if sorted(tramp) != list(range(30)):
        raise RuntimeError('trampolines missing: %s' % sorted(set(range(30)) - set(tramp)))

    counts = {'blr': 0, 'br': 0, 'jump_table': 0}
    seen_pcs: set[int] = set()

    for address, size, index, name in iter_rust_code_symbols(symbols, rust_files, text_lo, text_hi):
        sym_end = min(address + size, text_hi)
        for pc in range(address, sym_end, 4):
            if pc in seen_pcs or _pc_in_ranges(pc, dice):
                continue
            seen_pcs.add(pc)
            off = pc - vmaddr + fileoff
            word = struct.unpack_from('<I', data, off)[0]
            kind = {0xD63F0000: 'blr', 0xD61F0000: 'br'}.get(word & 0xFFFFFC1F)
            if not kind:
                continue
            reg = (word >> 5) & 31
            if reg == 30:
                raise RuntimeError(f'FAIL-CLOSED: {kind} x30 at {pc:#x} in {name} cannot safely route through bl/b thunk')
            if reg == 31:
                raise RuntimeError(f'FAIL-CLOSED: {kind} xzr at {pc:#x} in {name}')

            if kind == 'br':
                if verify_jump_table_br(data, pc, reg, address, sym_end, vmaddr, fileoff, text_sections):
                    counts['jump_table'] += 1
                    continue
                if has_jt_add_before_br(data, pc, reg, address, vmaddr, fileoff):
                    raise RuntimeError(
                        f'FAIL-CLOSED: unverified jump-table-like add+br x{reg} at {pc:#x} in {name}'
                    )
                tc_reason = verify_tail_call_br(data, pc, reg, address, name, vmaddr, fileoff)
                if tc_reason is None:
                    win_lo = max(address, pc - 16)
                    words = ' '.join(f'{read_word(data, a, vmaddr, fileoff):08x}' for a in range(win_lo, pc + 4, 4))
                    raise RuntimeError(
                        f'FAIL-CLOSED: unclassified br x{reg} at {pc:#x} in {name} [{address:#x}..{sym_end:#x}) words=[{words}]'
                    )

            target = tramp[reg]
            if (target & 3) != 0:
                raise RuntimeError(f'unaligned trampoline target {target:#x}')
            diff = target - pc
            if not -(1 << 27) <= diff < (1 << 27):
                raise RuntimeError(f'trampoline out of branch range at {pc:#x} -> {target:#x}')
            delta = diff >> 2
            patched = (0x94000000 if kind == 'blr' else 0x14000000) | (delta & 0x3FFFFFF)
            struct.pack_into('<I', data, off, patched)
            verify_w = struct.unpack_from('<I', data, off)[0]
            verify_tgt = pc + (_sxt(verify_w & 0x3FFFFFF, 26) << 2)
            if verify_tgt != target:
                raise RuntimeError(f'branch encode mismatch at {pc:#x}: got {verify_tgt:#x}, want {target:#x}')
            counts[kind] += 1

    return counts


def _pc_in_ranges(pc: int, ranges: list[tuple[int, int]]) -> bool:
    for lo, hi in ranges:
        if lo <= pc < hi:
            return True
    return False


def iter_rust_code_symbols(
    symbols: list[tuple[int, int, int, str]],
    rust_files: set[int],
    text_lo: int,
    text_hi: int,
) -> list[tuple[int, int, int, str]]:
    out = [
        (a, sz, idx, name) for a, sz, idx, name in symbols
        if idx in rust_files and text_lo <= a < text_hi and sz > 0 and (a & 3) == 0
        and not re.match(r'^([lL]?(JTI|CPI)(?:\d|$)|anon(?:\.|$))', name)
    ]
    out.sort(key=lambda s: (s[0], -s[1]))
    return out


def parse_macho_text(data: bytes | bytearray) -> tuple[int, int, list[tuple[int, int, int]], list[tuple[int, int]]]:
    ncmds = struct.unpack_from('<I', data, 16)[0]
    at = 32
    segment = None
    text_sections: list[tuple[int, int, int]] = []
    dice_raw: list[tuple[int, int]] = []
    for _ in range(ncmds):
        cmd, size = struct.unpack_from('<II', data, at)
        if cmd == 0x19 and data[at + 8:at + 24].rstrip(b'\0') == b'__TEXT':
            vmaddr, vmsize, fileoff = struct.unpack_from('<QQQ', data, at + 24)
            segment = (vmaddr, fileoff)
            nsects = struct.unpack_from('<I', data, at + 64)[0]
            sat = at + 72
            for _ in range(nsects):
                s_addr, s_size, s_off = struct.unpack_from('<QQI', data, sat + 32)
                text_sections.append((s_addr, s_size, s_off))
                sat += 80
        elif cmd == 0x29 and size >= 16:  # LC_DATA_IN_CODE
            doff, dsize = struct.unpack_from('<II', data, at + 8)
            for epos in range(doff, min(doff + dsize, len(data) - 7), 8):
                e_off, e_len, _ = struct.unpack_from('<IHH', data, epos)
                if e_len > 0:
                    dice_raw.append((e_off, e_len))
        at += size
    if segment is None:
        raise RuntimeError('no __TEXT segment in Mach-O image')
    data_in_code = [
        (segment[0] + (e_off - segment[1]), segment[0] + (e_off - segment[1]) + e_len)
        for e_off, e_len in dice_raw if e_off >= segment[1]
    ]
    return segment[0], segment[1], text_sections, data_in_code


def parse_link_map(link_map: str, archive: str):
    files, text, symbols, part = set(), None, [], None
    for line in link_map.splitlines():
        if line.startswith('# Object files:'): part = 'files'; continue
        if line.startswith('# Sections:'): part = 'sections'; continue
        if line.startswith('# Symbols:'): part = 'symbols'; continue
        if line.startswith('# Dead Stripped'): part = None; continue
        if line.startswith('#') or not line.strip(): continue
        if part == 'files':
            m = re.match(r'\[\s*(\d+)\]\s+(.*)$', line)
            if m and archive in m.group(2):
                files.add(int(m.group(1)))
        elif part == 'sections':
            f = line.split()
            if len(f) >= 4 and f[2] == '__TEXT' and f[3] == '__text':
                text = (int(f[0], 16), int(f[1], 16))
        elif part == 'symbols':
            m = re.match(r'(0x[0-9A-Fa-f]+)\s+(0x[0-9A-Fa-f]+)\s+\[\s*(\d+)\]\s+(.*)$', line)
            if m:
                symbols.append((int(m.group(1), 16), int(m.group(2), 16), int(m.group(3)), m.group(4)))
    if not files or not text:
        raise RuntimeError(f'the map names no object of {archive} or no __TEXT,__text')
    return files, text[0], text[0] + text[1], symbols


def audit_no_rewritten_jump_tables(
    data: bytes | bytearray,
    symbols: list[tuple[int, int, int, str]],
    rust_files: set[int],
    text_lo: int,
    text_hi: int,
    vmaddr: int,
    fileoff: int,
    text_sections: list[tuple[int, int, int]],
    data_in_code: list[tuple[int, int]] | None = None,
) -> dict[str, int]:
    """Post-rewrite audit: assert ZERO jump-table br sites point at _nmb_pac_call_xN."""
    dice = data_in_code or []
    tramp_by_addr: dict[int, int] = {}
    for address, _, _, name in symbols:
        m = re.fullmatch(r'_nmb_pac_call_x(\d+)', name)
        if m:
            tramp_by_addr[address] = int(m.group(1))
    seen_pcs: set[int] = set()
    stats = {'preserved_jt': 0, 'rewritten_br': 0, 'rewritten_blr': 0}
    for address, size, index, name in iter_rust_code_symbols(symbols, rust_files, text_lo, text_hi):
        sym_end = min(address + size, text_hi)
        for pc in range(address, sym_end, 4):
            if pc in seen_pcs or _pc_in_ranges(pc, dice):
                continue
            seen_pcs.add(pc)
            w = read_word(data, pc, vmaddr, fileoff)
            if (w & 0xFFFFFC1F) == 0xD61F0000:
                reg = (w >> 5) & 31
                if not verify_jump_table_br(data, pc, reg, address, sym_end, vmaddr, fileoff, text_sections):
                    raise RuntimeError(f'AUDIT FAIL: unrewritten non-jump-table br x{reg} at {pc:#x} in {name}')
                stats['preserved_jt'] += 1
            elif (w & 0xFFFFFC1F) == 0xD63F0000:
                reg = (w >> 5) & 31
                raise RuntimeError(f'AUDIT FAIL: unrewritten blr x{reg} at {pc:#x} in {name}')
            elif (w & 0xFC000000) in (0x14000000, 0x94000000):
                tgt = pc + (_sxt(w & 0x3FFFFFF, 26) << 2)
                if tgt in tramp_by_addr:
                    reg = tramp_by_addr[tgt]
                    if (w & 0xFC000000) == 0x14000000:
                        if verify_jump_table_br(data, pc, reg, address, sym_end, vmaddr, fileoff, text_sections):
                            raise RuntimeError(
                                f'AUDIT FAIL: jump-table br x{reg} was rewritten to _nmb_pac_call_x{reg} at {pc:#x} in {name}'
                            )
                        stats['rewritten_br'] += 1
                    else:
                        stats['rewritten_blr'] += 1
    return stats


def main() -> int:
    args = sys.argv[1:]
    audit_only = False
    if args and args[0] == '--audit-only':
        audit_only = True
        args = args[1:]
    if len(args) != 3:
        sys.exit(__doc__)
    image_path = Path(args[0])
    link_map = Path(args[1]).read_text(errors='replace')
    archive = args[2]
    data = bytearray(image_path.read_bytes())
    files, lo, hi, symbols = parse_link_map(link_map, archive)
    vmaddr, fileoff, text_sections, data_in_code = parse_macho_text(data)
    if audit_only:
        audit = audit_no_rewritten_jump_tables(data, symbols, files, lo, hi, vmaddr, fileoff, text_sections, data_in_code)
        print(
            f"AUDIT PASS: {audit['preserved_jt']} jump-table br preserved, "
            f"{audit['rewritten_br']} tail-call br + {audit['rewritten_blr']} blr routed through PAC trampolines"
        )
        return 0
    counts = rewrite_image_bytes(data, symbols, files, lo, hi, vmaddr, fileoff, text_sections, data_in_code)
    audit = audit_no_rewritten_jump_tables(data, symbols, files, lo, hi, vmaddr, fileoff, text_sections, data_in_code)
    if (audit['preserved_jt'] != counts['jump_table'] or
            audit['rewritten_br'] != counts['br'] or
            audit['rewritten_blr'] != counts['blr']):
        raise RuntimeError(f'AUDIT MISMATCH: counts={counts} audit={audit}')
    image_path.write_bytes(data)
    print(
        'PASS: Rust indirect branches routed through PAC trampolines: '
        f"{counts['blr']} blr, {counts['br']} br (tail-calls), "
        f"{counts['jump_table']} jump-table br preserved ({len(files)} objects; "
        f"audit={audit['preserved_jt']} jt / {audit['rewritten_br']} br / {audit['rewritten_blr']} blr)"
    )
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except RuntimeError as exc:
        sys.exit(f'ERROR: {exc}')
