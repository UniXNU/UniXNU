#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Self-contained host ASan/UBSan & pure-arm64 packaging tests for unixnu-corefp-helper."""
from __future__ import annotations

import json
import os
from pathlib import Path
import platform
import socket
import struct
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[2]
HELPER_DIR = ROOT / "scripts/corefp-helper"

# ---------------------------------------------------------------------------
# Self-contained pure-Python AArch64 ELF64 shared-object (.so) mini-linker.
# Takes an ELF64 .o compiled by stock Apple clang (`-target aarch64-unknown-none-elf
# -fPIC -c`) and emits a genuine 4 KiB-aligned ET_DYN ELF64 .so with PT_LOAD
# (RX + RW), PT_DYNAMIC, PT_GNU_RELRO, DT_SYMTAB, DT_STRTAB, DT_HASH and/or
# DT_GNU_HASH, DT_RELA (RELATIVE/GLOB_DAT/ABS64), DT_JMPREL (JUMP_SLOT),
# optional DT_RELR, DT_INIT, DT_INIT_ARRAY, and DT_FINI_ARRAY.
# Zero external downloads or third-party linkers required.
# ---------------------------------------------------------------------------

SHT_PROGBITS = 1
SHT_SYMTAB = 2
SHT_STRTAB = 3
SHT_RELA = 4
SHT_NOBITS = 8

SHF_WRITE = 0x1
SHF_ALLOC = 0x2
SHF_EXECINSTR = 0x4

PT_LOAD = 1
PT_DYNAMIC = 2
PT_GNU_RELRO = 0x6474E552

PF_X = 0x1
PF_W = 0x2
PF_R = 0x4

DT_NULL = 0
DT_PLTRELSZ = 2
DT_HASH = 4
DT_STRTAB = 5
DT_SYMTAB = 6
DT_RELA = 7
DT_RELASZ = 8
DT_RELAENT = 9
DT_STRSZ = 10
DT_SYMENT = 11
DT_INIT = 12
DT_FINI = 13
DT_PLTREL = 20
DT_JMPREL = 23
DT_INIT_ARRAY = 25
DT_FINI_ARRAY = 26
DT_INIT_ARRAYSZ = 27
DT_FINI_ARRAYSZ = 28
DT_RELRSZ = 35
DT_RELR = 36
DT_RELRENT = 37
DT_GNU_HASH = 0x6FFFFEF5

R_AARCH64_ABS64 = 257
R_AARCH64_ADR_PREL_PG_HI21 = 275
R_AARCH64_ADD_ABS_LO12_NC = 277
R_AARCH64_LDST8_ABS_LO12_NC = 278
R_AARCH64_JUMP26 = 282
R_AARCH64_CALL26 = 283
R_AARCH64_LDST16_ABS_LO12_NC = 284
R_AARCH64_LDST32_ABS_LO12_NC = 285
R_AARCH64_LDST64_ABS_LO12_NC = 286
R_AARCH64_LDST128_ABS_LO12_NC = 299
R_AARCH64_ADR_GOT_PAGE = 311
R_AARCH64_LD64_GOT_LO12_NC = 312
R_AARCH64_GLOB_DAT = 1025
R_AARCH64_JUMP_SLOT = 1026
R_AARCH64_RELATIVE = 1027


def _align_up(val: int, align: int) -> int:
    if align <= 1:
        return val
    return (val + align - 1) & ~(align - 1)


def _sysv_hash(name: bytes) -> int:
    h = 0
    for b in name:
        h = ((h << 4) + b) & 0xFFFFFFFF
        g = h & 0xF0000000
        if g:
            h ^= g >> 24
        h &= ~g
    return h


def _gnu_hash(name: bytes) -> int:
    h = 5381
    for b in name:
        h = (h * 33 + b) & 0xFFFFFFFF
    return h


def _encode_adrp(insn: int, pc: int, target: int) -> int:
    delta = (target & ~0xFFF) - (pc & ~0xFFF)
    imm = delta >> 12
    if imm < -(1 << 20) or imm >= (1 << 20):
        raise ValueError(f"ADRP out of range: pc=0x{pc:x} target=0x{target:x}")
    immlo = imm & 0x3
    immhi = (imm >> 2) & 0x7FFFF
    insn &= ~((0x3 << 29) | (0x7FFFF << 5))
    return insn | (immlo << 29) | (immhi << 5)


def _encode_imm12(insn: int, imm12: int) -> int:
    insn &= ~(0xFFF << 10)
    return insn | ((imm12 & 0xFFF) << 10)


def _encode_b26(insn: int, pc: int, target: int) -> int:
    delta = target - pc
    if (delta & 3) != 0:
        raise ValueError("unaligned branch target")
    imm26 = delta >> 2
    if imm26 < -(1 << 25) or imm26 >= (1 << 25):
        raise ValueError(f"B26 out of range: pc=0x{pc:x} target=0x{target:x}")
    return (insn & 0xFC000000) | (imm26 & 0x03FFFFFF)


def _make_plt_stub(stub_vaddr: int, got_plt_vaddr: int) -> bytes:
    # adrp x16, got_plt_page
    i0 = _encode_adrp(0x90000010, stub_vaddr, got_plt_vaddr)
    # ldr  x16, [x16, #got_plt_off]
    i1 = _encode_imm12(0xF9400210, (got_plt_vaddr & 0xFFF) >> 3)
    # br   x16
    i2 = 0xD61F0200
    # nop
    i3 = 0xD503201F
    return struct.pack("<IIII", i0, i1, i2, i3)


def link_elf64_so(
    obj_bytes: bytes,
    *,
    hash_mode: str = "both",  # "both", "sysv", or "gnu"
    use_relr: bool = False,
    dt_init_symbol: str | None = None,
    dt_fini_symbol: str | None = None,
    share_16k_rx_relro: bool = True,
    force_wx_conflict: bool = False,
) -> bytes:
    """Link an AArch64 ELF64 .o into a 4 KiB-aligned ET_DYN .so."""
    shoff = struct.unpack_from("<Q", obj_bytes, 40)[0]
    shentsize, shnum, shstrndx = struct.unpack_from("<HHH", obj_bytes, 58)
    shdrs = []
    for i in range(shnum):
        fields = struct.unpack_from("<IIQQQQIIQQ", obj_bytes, shoff + i * shentsize)
        shdrs.append({
            "idx": i,
            "name_off": fields[0],
            "type": fields[1],
            "flags": fields[2],
            "addr": fields[3],
            "offset": fields[4],
            "size": fields[5],
            "link": fields[6],
            "info": fields[7],
            "addralign": max(1, fields[8]),
            "entsize": fields[9],
        })
    shstr = obj_bytes[shdrs[shstrndx]["offset"] : shdrs[shstrndx]["offset"] + shdrs[shstrndx]["size"]]

    def cstr(blob: bytes, off: int) -> str:
        end = blob.index(b"\0", off)
        return blob[off:end].decode("utf-8")

    for sh in shdrs:
        sh["name"] = cstr(shstr, sh["name_off"])

    sym_sh = next(s for s in shdrs if s["type"] == SHT_SYMTAB)
    str_sh = shdrs[sym_sh["link"]]
    strtab = obj_bytes[str_sh["offset"] : str_sh["offset"] + str_sh["size"]]

    obj_syms = []
    for i in range(sym_sh["size"] // 24):
        st_name, st_info, st_other, st_shndx, st_value, st_size = struct.unpack_from(
            "<IBBHQQ", obj_bytes, sym_sh["offset"] + i * 24
        )
        obj_syms.append({
            "idx": i,
            "name": cstr(strtab, st_name),
            "bind": st_info >> 4,
            "type": st_info & 0xF,
            "info": st_info,
            "other": st_other,
            "shndx": st_shndx,
            "value": st_value,
            "size": st_size,
        })

    # Partition allocatable input sections into RX, RELRO-init/fini, RW data, and BSS.
    rx_secs = []
    init_array_secs = []
    fini_array_secs = []
    rw_data_secs = []
    bss_secs = []
    rela_by_target: dict[int, list[tuple[int, int, int, int]]] = {}

    for sh in shdrs:
        if sh["type"] == SHT_RELA:
            rels = []
            for i in range(sh["size"] // 24):
                r_off, r_info, r_add = struct.unpack_from("<QQq", obj_bytes, sh["offset"] + i * 24)
                rels.append((r_off, r_info & 0xFFFFFFFF, r_info >> 32, r_add))
            rela_by_target[sh["info"]] = rels
        if not (sh["flags"] & SHF_ALLOC) or sh["size"] == 0:
            continue
        if sh["name"] == ".init_array" or sh["name"].startswith(".init_array."):
            init_array_secs.append(sh)
        elif sh["name"] == ".fini_array" or sh["name"].startswith(".fini_array."):
            fini_array_secs.append(sh)
        elif sh["type"] == SHT_NOBITS:
            bss_secs.append(sh)
        elif sh["flags"] & SHF_WRITE:
            rw_data_secs.append(sh)
        else:
            rx_secs.append(sh)

    # Identify all undefined symbols needing PLT or GOT slots, and exported defined symbols.
    undef_names: list[str] = []
    undef_sym_info: dict[str, int] = {}
    plt_names: list[str] = []
    got_names: list[str] = []
    exported_syms = []

    for rels in rela_by_target.values():
        for _, rtype, sym_idx, _ in rels:
            sym = obj_syms[sym_idx]
            if sym["shndx"] == 0 and sym["name"]:
                if sym["name"] not in undef_sym_info:
                    undef_names.append(sym["name"])
                    undef_sym_info[sym["name"]] = sym["info"]
                if rtype in (R_AARCH64_CALL26, R_AARCH64_JUMP26):
                    if sym["name"] not in plt_names:
                        plt_names.append(sym["name"])
                elif rtype in (R_AARCH64_ADR_GOT_PAGE, R_AARCH64_LD64_GOT_LO12_NC):
                    if sym["name"] not in got_names:
                        got_names.append(sym["name"])
            elif rtype in (R_AARCH64_ADR_GOT_PAGE, R_AARCH64_LD64_GOT_LO12_NC):
                # Local or defined symbol accessed via GOT.
                key = f"__local_sym_{sym_idx}"
                if key not in got_names:
                    got_names.append(key)

    for sym in obj_syms:
        if sym["bind"] in (1, 2) and sym["shndx"] != 0 and sym["shndx"] < len(shdrs) and sym["name"]:
            exported_syms.append(sym)

    # Build .dynsym: index 0 (NULL), then undefined symbols (1..U), then exported symbols (symoffset..N-1).
    # Keeping all undefined symbols before exported symbols matches DT_GNU_HASH's symoffset requirement!
    dynsym_list: list[dict] = [{"name": "", "info": 0, "shndx": 0, "value": 0, "size": 0}]
    undef_dynsym_idx: dict[str, int] = {}
    for name in undef_names:
        undef_dynsym_idx[name] = len(dynsym_list)
        dynsym_list.append({"name": name, "info": undef_sym_info[name], "shndx": 0, "value": 0, "size": 0})

    gnu_symoffset = len(dynsym_list)
    nbuckets = max(1, len(exported_syms))
    # Sort exported symbols by GNU hash bucket so DT_GNU_HASH buckets are contiguous!
    exported_sorted = sorted(exported_syms, key=lambda s: _gnu_hash(s["name"].encode("utf-8")) % nbuckets)
    export_dynsym_idx: dict[str, int] = {}
    for sym in exported_sorted:
        export_dynsym_idx[sym["name"]] = len(dynsym_list)
        dynsym_list.append({
            "name": sym["name"],
            "info": sym["info"],
            "shndx": 1,
            "value": 0,  # filled after layout
            "size": sym["size"],
            "orig_sym": sym,
        })

    # Build .dynstr
    dynstr = bytearray(b"\0")
    name_to_stroff: dict[str, int] = {"": 0}
    for ds in dynsym_list:
        if ds["name"] not in name_to_stroff:
            name_to_stroff[ds["name"]] = len(dynstr)
            dynstr.extend(ds["name"].encode("utf-8") + b"\0")
    dynstr_bytes = bytes(dynstr)

    # Build DT_HASH (SysV)
    sysv_nbucket = max(1, len(dynsym_list))
    sysv_nchain = len(dynsym_list)
    sysv_buckets = [0] * sysv_nbucket
    sysv_chains = [0] * sysv_nchain
    for idx in range(1, len(dynsym_list)):
        h = _sysv_hash(dynsym_list[idx]["name"].encode("utf-8"))
        b = h % sysv_nbucket
        sysv_chains[idx] = sysv_buckets[b]
        sysv_buckets[b] = idx
    sysv_hash_bytes = struct.pack("<II", sysv_nbucket, sysv_nchain) + struct.pack(
        f"<{sysv_nbucket}I", *sysv_buckets
    ) + struct.pack(f"<{sysv_nchain}I", *sysv_chains)

    # Build DT_GNU_HASH
    bloom_size = 1
    bloom_shift = 6
    bloom_word = 0
    gnu_buckets = [0] * nbuckets
    gnu_chains: list[int] = []
    for pos, sym in enumerate(exported_sorted):
        sym_idx = gnu_symoffset + pos
        h = _gnu_hash(sym["name"].encode("utf-8"))
        bloom_word |= (1 << (h & 63)) | (1 << ((h >> bloom_shift) & 63))
        b = h % nbuckets
        if gnu_buckets[b] == 0:
            gnu_buckets[b] = sym_idx
        is_last = (pos + 1 == len(exported_sorted)) or (
            (_gnu_hash(exported_sorted[pos + 1]["name"].encode("utf-8")) % nbuckets) != b
        )
        gnu_chains.append((h & ~1) | (1 if is_last else 0))
    gnu_hash_bytes = (
        struct.pack("<IIIIQ", nbuckets, gnu_symoffset, bloom_size, bloom_shift, bloom_word)
        + struct.pack(f"<{nbuckets}I", *gnu_buckets)
        + struct.pack(f"<{len(gnu_chains)}I", *gnu_chains)
    )

    # Layout Virtual Addresses:
    # Segment 0 (PT_LOAD, PF_R|PF_X, p_align=0x1000): vaddr 0x0000
    #   Ehdr(64) + Phdrs(4*56=224) + .dynsym + .dynstr + .hash/.gnu.hash + .rela.dyn + .rela.plt + .relr.dyn + .text/.rodata + .plt
    # Segment 1 (PT_LOAD, PF_R|PF_W, p_align=0x1000):
    #   RELRO prefix (at 4 KiB boundary right after Seg 0; inside SAME 16 KiB Darwin page when share_16k_rx_relro=True!):
    #     .init_array + .fini_array + .dynamic + .got + .got.plt
    #   Non-RELRO RW suffix (aligned to 16 KiB page boundary unless force_wx_conflict=True!):
    #     .data + .bss
    phnum = 4 if not force_wx_conflict else 3  # PT_LOAD(RX), PT_LOAD(RW), PT_DYNAMIC, [PT_GNU_RELRO]
    cursor = 64 + phnum * 56

    sec_vaddr: dict[int, int] = {}
    rx_blob = bytearray(cursor)  # placeholder for Ehdr + Phdrs

    def append_rx(blob: bytes, align: int = 8) -> int:
        nonlocal cursor
        pad = _align_up(cursor, align) - cursor
        rx_blob.extend(b"\0" * pad)
        cursor += pad
        va = cursor
        rx_blob.extend(blob)
        cursor += len(blob)
        return va

    for sh in rx_secs:
        data = obj_bytes[sh["offset"] : sh["offset"] + sh["size"]]
        sec_vaddr[sh["idx"]] = append_rx(data, max(16, sh["addralign"]))

    plt_vaddr: dict[str, int] = {}
    for name in plt_names:
        plt_vaddr[name] = append_rx(b"\0" * 16, 16)

    dynsym_vaddr = append_rx(b"\0" * (len(dynsym_list) * 24), 8)
    dynstr_vaddr = append_rx(dynstr_bytes, 8)
    sysv_hash_vaddr = append_rx(sysv_hash_bytes, 8) if hash_mode in ("both", "sysv") else 0
    gnu_hash_vaddr = append_rx(gnu_hash_bytes, 8) if hash_mode in ("both", "gnu") else 0

    # Reserve worst-case .rela.dyn, .rela.plt, .relr.dyn slots in Seg 0.
    max_rela_dyn = len(got_names) + sum(len(r) for r in rela_by_target.values()) + 16
    rela_dyn_vaddr = append_rx(b"\0" * (max_rela_dyn * 24), 8)
    rela_plt_vaddr = append_rx(b"\0" * (len(plt_names) * 24), 8)
    relr_dyn_vaddr = append_rx(b"\0" * (max_rela_dyn * 8), 8) if use_relr else 0

    seg0_size = cursor
    if share_16k_rx_relro:
        # Deliberately guarantee Seg 0 (RX) and Seg 1 (RW/RELRO) share a 16 KiB Darwin page!
        if (_align_up(seg0_size, 0x1000) & 0x3FFF) == 0:
            rx_blob.extend(b"\0" * ((_align_up(seg0_size, 0x1000) - seg0_size) + 16))
            cursor = len(rx_blob)
            seg0_size = cursor
        seg1_vaddr = _align_up(seg0_size, 0x1000)
        assert (seg1_vaddr & 0x3FFF) != 0, "expected 4 KiB-aligned Seg 1 sharing a 16 KiB host page with Seg 0"
    else:
        seg1_vaddr = _align_up(seg0_size, 0x4000)

    seg1_blob = bytearray()
    cur1 = seg1_vaddr

    def append_seg1(blob: bytes, align: int = 8) -> int:
        nonlocal cur1
        pad = _align_up(cur1, align) - cur1
        seg1_blob.extend(b"\0" * pad)
        cur1 += pad
        va = cur1
        seg1_blob.extend(blob)
        cur1 += len(blob)
        return va

    init_array_vaddr = 0
    init_array_sz = 0
    if init_array_secs:
        init_array_vaddr = _align_up(cur1, 8)
        for sh in init_array_secs:
            data = obj_bytes[sh["offset"] : sh["offset"] + sh["size"]]
            sec_vaddr[sh["idx"]] = append_seg1(data, 8)
        init_array_sz = cur1 - init_array_vaddr

    fini_array_vaddr = 0
    fini_array_sz = 0
    if fini_array_secs:
        fini_array_vaddr = _align_up(cur1, 8)
        for sh in fini_array_secs:
            data = obj_bytes[sh["offset"] : sh["offset"] + sh["size"]]
            sec_vaddr[sh["idx"]] = append_seg1(data, 8)
        fini_array_sz = cur1 - fini_array_vaddr

    got_vaddr: dict[str, int] = {}
    for key in got_names:
        got_vaddr[key] = append_seg1(b"\0" * 8, 8)

    got_plt_vaddr: dict[str, int] = {}
    for name in plt_names:
        got_plt_vaddr[name] = append_seg1(b"\0" * 8, 8)

    # Reserve PT_DYNAMIC (up to 32 entries) inside RELRO!
    dynamic_vaddr = append_seg1(b"\0" * (32 * 16), 8)
    dynamic_max_sz = 32 * 16

    # Align non-RELRO writable data to 16 KiB boundary (unless force_wx_conflict=True)!
    if not force_wx_conflict:
        relro_end = _align_up(cur1, 0x4000)
        pad_relro = relro_end - cur1
        seg1_blob.extend(b"\0" * pad_relro)
        cur1 = relro_end
    else:
        relro_end = seg1_vaddr

    for sh in rw_data_secs:
        data = obj_bytes[sh["offset"] : sh["offset"] + sh["size"]]
        sec_vaddr[sh["idx"]] = append_seg1(data, max(8, sh["addralign"]))

    seg1_filesz = len(seg1_blob)

    for sh in bss_secs:
        cur1 = _align_up(cur1, max(8, sh["addralign"]))
        sec_vaddr[sh["idx"]] = cur1
        cur1 += sh["size"]

    seg1_memsz = cur1 - seg1_vaddr

    # Patch PLT stubs now that got_plt_vaddr is known.
    for name in plt_names:
        stub = _make_plt_stub(plt_vaddr[name], got_plt_vaddr[name])
        rx_blob[plt_vaddr[name] : plt_vaddr[name] + 16] = stub

    # Helper to resolve an object symbol's static vaddr.
    def obj_sym_vaddr(sym: dict) -> int:
        return sec_vaddr[sym["shndx"]] + sym["value"]

    # Fill exported symbol values in dynsym_list and serialize .dynsym.
    for ds in dynsym_list:
        if "orig_sym" in ds:
            ds["value"] = obj_sym_vaddr(ds["orig_sym"])
    dynsym_bytes = bytearray()
    for ds in dynsym_list:
        dynsym_bytes.extend(
            struct.pack("<IBBHQQ", name_to_stroff[ds["name"]], ds["info"], 0, ds["shndx"], ds["value"], ds["size"])
        )
    rx_blob[dynsym_vaddr : dynsym_vaddr + len(dynsym_bytes)] = dynsym_bytes

    # Build dynamic relocations & patch static PC-relative instructions.
    rela_dyn: list[tuple[int, int, int, int]] = []  # (offset, rtype, sym_idx, addend)
    relr_addrs: list[int] = []
    rela_plt: list[tuple[int, int, int, int]] = []

    for name in plt_names:
        rela_plt.append((got_plt_vaddr[name], R_AARCH64_JUMP_SLOT, undef_dynsym_idx[name], 0))

    for key in got_names:
        if key.startswith("__local_sym_"):
            sym = obj_syms[int(key.split("_")[-1])]
            target_va = obj_sym_vaddr(sym)
            if use_relr:
                struct.pack_into("<Q", seg1_blob, got_vaddr[key] - seg1_vaddr, target_va)
                relr_addrs.append(got_vaddr[key])
            else:
                rela_dyn.append((got_vaddr[key], R_AARCH64_RELATIVE, 0, target_va))
        else:
            rela_dyn.append((got_vaddr[key], R_AARCH64_GLOB_DAT, undef_dynsym_idx[key], 0))

    for target_sec_idx, rels in rela_by_target.items():
        if target_sec_idx not in sec_vaddr:
            continue
        base_va = sec_vaddr[target_sec_idx]
        in_seg0 = base_va < seg0_size
        buf = rx_blob if in_seg0 else seg1_blob
        buf_base = 0 if in_seg0 else seg1_vaddr

        for r_off, rtype, sym_idx, addend in rels:
            pc = base_va + r_off
            pos = pc - buf_base
            sym = obj_syms[sym_idx]

            if rtype in (R_AARCH64_CALL26, R_AARCH64_JUMP26):
                tgt = plt_vaddr[sym["name"]] if sym["shndx"] == 0 else (obj_sym_vaddr(sym) + addend)
                insn = struct.unpack_from("<I", buf, pos)[0]
                struct.pack_into("<I", buf, pos, _encode_b26(insn, pc, tgt))
            elif rtype == R_AARCH64_ADR_PREL_PG_HI21:
                tgt = obj_sym_vaddr(sym) + addend
                insn = struct.unpack_from("<I", buf, pos)[0]
                struct.pack_into("<I", buf, pos, _encode_adrp(insn, pc, tgt))
            elif rtype in (
                R_AARCH64_ADD_ABS_LO12_NC,
                R_AARCH64_LDST8_ABS_LO12_NC,
                R_AARCH64_LDST16_ABS_LO12_NC,
                R_AARCH64_LDST32_ABS_LO12_NC,
                R_AARCH64_LDST64_ABS_LO12_NC,
                R_AARCH64_LDST128_ABS_LO12_NC,
            ):
                shift = {
                    R_AARCH64_ADD_ABS_LO12_NC: 0,
                    R_AARCH64_LDST8_ABS_LO12_NC: 0,
                    R_AARCH64_LDST16_ABS_LO12_NC: 1,
                    R_AARCH64_LDST32_ABS_LO12_NC: 2,
                    R_AARCH64_LDST64_ABS_LO12_NC: 3,
                    R_AARCH64_LDST128_ABS_LO12_NC: 4,
                }[rtype]
                tgt = obj_sym_vaddr(sym) + addend
                insn = struct.unpack_from("<I", buf, pos)[0]
                struct.pack_into("<I", buf, pos, _encode_imm12(insn, (tgt & 0xFFF) >> shift))
            elif rtype == R_AARCH64_ADR_GOT_PAGE:
                key = sym["name"] if sym["shndx"] == 0 else f"__local_sym_{sym_idx}"
                insn = struct.unpack_from("<I", buf, pos)[0]
                struct.pack_into("<I", buf, pos, _encode_adrp(insn, pc, got_vaddr[key]))
            elif rtype == R_AARCH64_LD64_GOT_LO12_NC:
                key = sym["name"] if sym["shndx"] == 0 else f"__local_sym_{sym_idx}"
                insn = struct.unpack_from("<I", buf, pos)[0]
                struct.pack_into("<I", buf, pos, _encode_imm12(insn, (got_vaddr[key] & 0xFFF) >> 3))
            elif rtype == R_AARCH64_ABS64:
                if sym["shndx"] == 0:
                    rela_dyn.append((pc, R_AARCH64_ABS64, undef_dynsym_idx[sym["name"]], addend))
                else:
                    target_va = obj_sym_vaddr(sym) + addend
                    if use_relr and (pc & 7) == 0:
                        struct.pack_into("<Q", buf, pos, target_va)
                        relr_addrs.append(pc)
                    else:
                        rela_dyn.append((pc, R_AARCH64_RELATIVE, 0, target_va))
            else:
                raise ValueError(f"unsupported input relocation type {rtype} for sym {sym['name']}")

    # Serialize .rela.dyn, .rela.plt, and optional .relr.dyn.
    rela_dyn_bytes = bytearray()
    for off, rt, si, add in rela_dyn:
        rela_dyn_bytes.extend(struct.pack("<QQq", off, (si << 32) | rt, add))
    rx_blob[rela_dyn_vaddr : rela_dyn_vaddr + len(rela_dyn_bytes)] = rela_dyn_bytes

    rela_plt_bytes = bytearray()
    for off, rt, si, add in rela_plt:
        rela_plt_bytes.extend(struct.pack("<QQq", off, (si << 32) | rt, add))
    rx_blob[rela_plt_vaddr : rela_plt_vaddr + len(rela_plt_bytes)] = rela_plt_bytes

    relr_entries: list[int] = []
    if use_relr and relr_addrs:
        addrs = sorted(set(relr_addrs))
        i = 0
        while i < len(addrs):
            base = addrs[i]
            relr_entries.append(base)
            where = base + 8
            i += 1
            while i < len(addrs):
                bitmap = 0
                while i < len(addrs) and where <= addrs[i] < where + 63 * 8 and ((addrs[i] - where) & 7) == 0:
                    bit = (addrs[i] - where) // 8
                    bitmap |= 1 << bit
                    i += 1
                if bitmap == 0:
                    break
                relr_entries.append((bitmap << 1) | 1)
                where += 63 * 8
    relr_bytes = struct.pack(f"<{len(relr_entries)}Q", *relr_entries) if relr_entries else b""
    if use_relr and relr_bytes:
        rx_blob[relr_dyn_vaddr : relr_dyn_vaddr + len(relr_bytes)] = relr_bytes

    # Serialize PT_DYNAMIC entries.
    dyn_entries: list[tuple[int, int]] = [
        (DT_SYMTAB, dynsym_vaddr),
        (DT_SYMENT, 24),
        (DT_STRTAB, dynstr_vaddr),
        (DT_STRSZ, len(dynstr_bytes)),
    ]
    if sysv_hash_vaddr:
        dyn_entries.append((DT_HASH, sysv_hash_vaddr))
    if gnu_hash_vaddr:
        dyn_entries.append((DT_GNU_HASH, gnu_hash_vaddr))
    if rela_dyn_bytes:
        dyn_entries.extend([
            (DT_RELA, rela_dyn_vaddr),
            (DT_RELASZ, len(rela_dyn_bytes)),
            (DT_RELAENT, 24),
        ])
    if rela_plt_bytes:
        dyn_entries.extend([
            (DT_JMPREL, rela_plt_vaddr),
            (DT_PLTRELSZ, len(rela_plt_bytes)),
            (DT_PLTREL, DT_RELA),
        ])
    if relr_bytes:
        dyn_entries.extend([
            (DT_RELR, relr_dyn_vaddr),
            (DT_RELRSZ, len(relr_bytes)),
            (DT_RELRENT, 8),
        ])
    if dt_init_symbol:
        init_va = next(ds["value"] for ds in dynsym_list if ds["name"] == dt_init_symbol)
        dyn_entries.append((DT_INIT, init_va))
    if dt_fini_symbol:
        fini_va = next(ds["value"] for ds in dynsym_list if ds["name"] == dt_fini_symbol)
        dyn_entries.append((DT_FINI, fini_va))
    if init_array_sz:
        dyn_entries.extend([(DT_INIT_ARRAY, init_array_vaddr), (DT_INIT_ARRAYSZ, init_array_sz)])
    if fini_array_sz:
        dyn_entries.extend([(DT_FINI_ARRAY, fini_array_vaddr), (DT_FINI_ARRAYSZ, fini_array_sz)])
    dyn_entries.append((DT_NULL, 0))

    dyn_bytes = bytearray()
    for tag, val in dyn_entries:
        dyn_bytes.extend(struct.pack("<qQ", tag, val))
    assert len(dyn_bytes) <= dynamic_max_sz
    seg1_blob[dynamic_vaddr - seg1_vaddr : dynamic_vaddr - seg1_vaddr + len(dyn_bytes)] = dyn_bytes

    # Assemble final ELF file: Seg 0 at file offset 0, Seg 1 at file offset == seg1_vaddr (congruent mod 4 KiB).
    seg1_fileoff = seg1_vaddr
    out = bytearray(seg1_fileoff + seg1_filesz)
    out[: len(rx_blob)] = rx_blob
    out[seg1_fileoff : seg1_fileoff + seg1_filesz] = seg1_blob

    # ELF64 header
    e_ident = bytes([0x7F, ord("E"), ord("L"), ord("F"), 2, 1, 1]) + b"\0" * 9
    ehdr = struct.pack("<16sHHIQQQIHHHHHH", e_ident, 3, 183, 1, 0, 64, 0, 0, 64, 56, phnum, 0, 0, 0)
    out[:64] = ehdr

    phdrs = [
        struct.pack("<IIQQQQQQ", PT_LOAD, PF_R | PF_X, 0, 0, 0, len(rx_blob), len(rx_blob), 0x1000),
        struct.pack("<IIQQQQQQ", PT_LOAD, PF_R | PF_W, seg1_fileoff, seg1_vaddr, seg1_vaddr, seg1_filesz, seg1_memsz, 0x1000),
        struct.pack("<IIQQQQQQ", PT_DYNAMIC, PF_R | PF_W, dynamic_vaddr, dynamic_vaddr, dynamic_vaddr, len(dyn_bytes), len(dyn_bytes), 8),
    ]
    if not force_wx_conflict:
        relro_sz = relro_end - seg1_vaddr
        phdrs.append(struct.pack("<IIQQQQQQ", PT_GNU_RELRO, PF_R, seg1_fileoff, seg1_vaddr, seg1_vaddr, relro_sz, relro_sz, 1))
    for idx, ph in enumerate(phdrs):
        out[64 + idx * 56 : 64 + (idx + 1) * 56] = ph

    return bytes(out)


# ---------------------------------------------------------------------------
# Realistic AArch64 Linux guest ELF C source compiled by Apple clang -c.
# ---------------------------------------------------------------------------

GUEST_ELF_C = r"""
#include <stddef.h>
#include <stdint.h>

// Bionic shim imports (resolved through x18-restoring trampolines)
extern int *__errno(void);
extern uint64_t __stack_chk_guard;
extern void *malloc(size_t sz);
extern void *calloc(size_t n, size_t sz);
extern void *realloc(void *p, size_t sz);
extern void free(void *p);
extern void *memcpy(void *dst, const void *src, size_t n);
extern void *memmove(void *dst, const void *src, size_t n);
extern void *memset(void *dst, int c, size_t n);
extern int memcmp(const void *a, const void *b, size_t n);
extern size_t strlen(const char *s);
extern int strcmp(const char *a, const char *b);
extern int snprintf(char *dst, size_t sz, const char *fmt, ...);
extern int vsnprintf(char *dst, size_t sz, const char *fmt, void *ap);
extern int __android_log_print(int prio, const char *tag, const char *fmt, ...);
extern int open(const char *path, int flags, unsigned int mode);
extern long read(int fd, void *buf, size_t count);
extern long write(int fd, const void *buf, size_t count);
extern int close(int fd);
extern int unlink(const char *path);
extern int stat(const char *path, void *buf);
extern int fstat(int fd, void *buf);
extern int lstat(const char *path, void *buf);
extern void *mmap(void *addr, size_t len, int prot, int flags, int fd, long off);
extern int munmap(void *addr, size_t len);
extern int mprotect(void *addr, size_t len, int prot);
extern int clock_gettime(int clk_id, void *tp);
extern int gettimeofday(void *tv, void *tz);
extern long sysconf(int name);
extern unsigned long getauxval(unsigned long type);
extern long getrandom(void *buf, size_t len, unsigned int flags);
extern int dl_iterate_phdr(int (*cb)(void *, size_t, void *), void *data);
extern void *dlopen(const char *filename, int flags);
extern void *dlsym(void *handle, const char *symbol);
extern int dlclose(void *handle);
extern char *dlerror(void);
extern int __system_property_get(const char *name, char *value);
extern int socket(int domain, int type, int protocol);
extern int ioctl(int fd, unsigned long req, void *arg);
extern int flock(int fd, int op);
extern unsigned int umask(unsigned int mask);
extern int chmod(const char *path, unsigned int mode);
extern void *fopen(const char *path, const char *mode);
extern int fclose(void *fp);
extern int fprintf(void *fp, const char *fmt, ...);
extern int sysinfo(void *info);
extern long syscall(long num, ...);
extern uint8_t __sF[];

extern int pthread_mutex_init(void *m, const void *attr);
extern int pthread_mutex_destroy(void *m);
extern int pthread_mutex_lock(void *m);
extern int pthread_mutex_unlock(void *m);
extern int pthread_mutexattr_init(void *a);
extern int pthread_mutexattr_destroy(void *a);
extern int pthread_mutexattr_settype(void *a, int t);
extern int pthread_cond_init(void *c, const void *attr);
extern int pthread_cond_destroy(void *c);
extern int pthread_cond_wait(void *c, void *m);
extern int pthread_cond_signal(void *c);
extern int pthread_once(int32_t *once_control, void (*init_fn)(void));
extern int pthread_key_create(int32_t *key, void (*dtor)(void *));
extern int pthread_key_delete(int32_t key);
extern void *pthread_getspecific(int32_t key);
extern int pthread_setspecific(int32_t key, const void *val);
extern int pthread_rwlock_init(void *rw, const void *attr);
extern int pthread_rwlock_destroy(void *rw);
extern int pthread_rwlock_rdlock(void *rw);
extern int pthread_rwlock_wrlock(void *rw);
extern int pthread_rwlock_unlock(void *rw);
extern int pthread_create(uint64_t *tid, const void *attr, void *(*fn)(void *), void *arg);
extern int pthread_join(uint64_t tid, void **retval);

// Test callback observing Darwin's restored x18 inside C shim code.
extern uint64_t unixnu_test_observe_x18(void);

// Linux AArch64 struct stat (128 bytes)
struct linux_stat {
    uint64_t st_dev;
    uint64_t st_ino;
    uint32_t st_mode;
    uint32_t st_nlink;
    uint32_t st_uid;
    uint32_t st_gid;
    uint64_t st_rdev;
    uint64_t __pad1;
    int64_t  st_size;
    int32_t  st_blksize;
    int32_t  __pad2;
    int64_t  st_blocks;
    int64_t  st_atime_sec;
    int64_t  st_atime_nsec;
    int64_t  st_mtime_sec;
    int64_t  st_mtime_nsec;
    int64_t  st_ctime_sec;
    int64_t  st_ctime_nsec;
    uint32_t __unused4;
    uint32_t __unused5;
};

struct linux_timespec {
    int64_t tv_sec;
    int64_t tv_nsec;
};

struct linux_timeval {
    int64_t tv_sec;
    int64_t tv_usec;
};

// Large .bss array (must be zero-initialized on load).
static uint8_t g_bss_region[8192];
static uint32_t g_init_trace[8];
static uint32_t g_init_count;
static uint32_t *g_fini_sink;

// Bionic 40-byte static zero-initialized mutex (PTHREAD_MUTEX_INITIALIZER) & 48-byte cond.
static int32_t g_static_mutex[10];
static int32_t g_cond_mutex[10];
static int32_t g_cond_var[12];
static int32_t g_cond_ready;
static int32_t g_once_flag;
static uint32_t g_once_counter;
static uint32_t g_shared_counter;

static int guest_vsnprintf_helper(char *dst, size_t sz, const char *fmt, ...) {
    __builtin_va_list ap;
    __builtin_va_start(ap, fmt);
    int n = vsnprintf(dst, sz, fmt, &ap);
    __builtin_va_end(ap);
    return n;
}

static void *guest_cond_signaler(void *arg) {
    (void)arg;
    pthread_mutex_lock(g_cond_mutex);
    g_cond_ready = 1;
    pthread_cond_signal(g_cond_var);
    pthread_mutex_unlock(g_cond_mutex);
    return (void *)0x99;
}

// R_AARCH64_RELATIVE (string pointer in .data) and R_AARCH64_ABS64 (external fn pointer in .data).
static const char *g_rel_banner = "unixnu-corefp-rel-ok";
void *g_abs64_malloc_ptr = (void *)&malloc;

void guest_dt_init(void) {
    g_init_trace[g_init_count++] = 0x1001u;
}

static void guest_ctor_1(void) {
    g_init_trace[g_init_count++] = 0x2001u;
}

static void guest_ctor_2(void) {
    g_init_trace[g_init_count++] = 0x2002u;
}

static void guest_dtor_1(void) {
    if (g_fini_sink) {
        *g_fini_sink = 0xF101F101u;
    }
}

void guest_dt_fini(void) {
    if (g_fini_sink) {
        *g_fini_sink ^= 0x00FF00FFu;
    }
}

typedef void (*ctor_fn_t)(void);
__attribute__((used, section(".init_array.01"))) static const ctor_fn_t g_init_slot_1 = guest_ctor_1;
__attribute__((used, section(".init_array.02"))) static const ctor_fn_t g_init_slot_2 = guest_ctor_2;
__attribute__((used, section(".fini_array.01"))) static const ctor_fn_t g_fini_slot_1 = guest_dtor_1;

void guest_register_fini_sink(uint32_t *sink) {
    g_fini_sink = sink;
}

uint32_t guest_check_init_and_bss(void) {
    // Verify DT_INIT ran first, then .init_array constructors in order.
    if (g_init_count != 3) return 1;
    if (g_init_trace[0] != 0x1001u || g_init_trace[1] != 0x2001u || g_init_trace[2] != 0x2002u) return 2;

    // Verify all 8192 bytes of .bss started as zero, then verify mutability.
    for (size_t i = 0; i < sizeof(g_bss_region); ++i) {
        if (g_bss_region[i] != 0) return 3;
    }
    g_bss_region[0] = 0x5Au;
    g_bss_region[8191] = 0xA5u;
    if (g_bss_region[0] != 0x5Au || g_bss_region[8191] != 0xA5u) return 4;

    // Verify R_AARCH64_RELATIVE string pointer and R_AARCH64_ABS64 external symbol pointer.
    if (strcmp(g_rel_banner, "unixnu-corefp-rel-ok") != 0) return 5;
    if (g_abs64_malloc_ptr == (void *)0) return 6;

    // Verify R_AARCH64_GLOB_DAT (__stack_chk_guard).
    if (__stack_chk_guard == 0 || (__stack_chk_guard & 0xffULL) != 0) return 7;
    return 0;
}

uint64_t guest_clobber_x18_and_callback(uint64_t clobber_val, uint64_t *out_guest_x18_after) {
    uint64_t observed_darwin_x18 = 0;
    uint64_t guest_after = 0;

    __asm__ volatile("mov x18, %0" : : "r"(clobber_val) : "x18");
    observed_darwin_x18 = unixnu_test_observe_x18();
    __asm__ volatile("mov %0, x18" : "=r"(guest_after));
    if (out_guest_x18_after) {
        *out_guest_x18_after = guest_after;
    }
    // Deliberately trash x18 again right before returning to Darwin.
    uint64_t exit_trash = 0xBAADF00D12345678ULL;
    __asm__ volatile("mov x18, %0" : : "r"(exit_trash) : "x18");
    return observed_darwin_x18;
}

static void guest_once_init(void) {
    // Clobber x18 inside pthread_once callback as well!
    uint64_t trash = 0xCAFEBABE00112233ULL;
    __asm__ volatile("mov x18, %0" : : "r"(trash) : "x18");
    g_once_counter++;
}

static void *guest_thread_worker(void *arg) {
    uint64_t inc = (uint64_t)(uintptr_t)arg;
    uint64_t trash = 0xDEADC0DE55667788ULL;
    __asm__ volatile("mov x18, %0" : : "r"(trash) : "x18");
    for (int i = 0; i < 64; ++i) {
        if (pthread_mutex_lock(g_static_mutex) != 0) return (void *)1;
        g_shared_counter += (uint32_t)inc;
        if (pthread_mutex_unlock(g_static_mutex) != 0) return (void *)2;
    }
    return (void *)0x42;
}

uint32_t guest_test_bionic_shims(void) {
    // 1. __errno on missing file open -> Linux ENOENT (2)
    *__errno() = 0;
    int bad_fd = open("/nonexistent/unixnu-corefp-does-not-exist", 0, 0);
    if (bad_fd != -1 || *__errno() != 2) return 10;

    // 2. ADI storage redirection + Linux O_CREAT|O_RDWR|O_TRUNC (0x242) + stat/fstat/lstat
    const char *adi_path = "/data/data/com.apple.android.music/adi/test_blob.dat";
    int fd = open(adi_path, 0x242, 0600);
    if (fd < 0) return 11;
    const char payload[] = "unixnu-corefp-adi-redirection-37bytes";
    if (write(fd, payload, 37) != 37) { close(fd); return 12; }

    struct linux_stat fst, st, lst;
    memset(&fst, 0xAA, sizeof(fst));
    memset(&st, 0xAA, sizeof(st));
    memset(&lst, 0xAA, sizeof(lst));
    if (fstat(fd, &fst) != 0) { close(fd); return 13; }
    close(fd);
    if (stat(adi_path, &st) != 0) return 14;
    if (lstat(adi_path, &lst) != 0) return 15;
    if (fst.st_size != 37 || st.st_size != 37 || lst.st_size != 37) return 16;
    if ((st.st_mode & 0170000u) != 0100000u) return 17; // S_IFREG
    if (st.st_ino == 0 || st.st_nlink < 1 || st.st_mtime_sec < 1700000000LL) return 18;

    // Verify path traversal escape under redirected ADI prefix is rejected (EACCES=13).
    if (open("/data/data/../../etc/passwd", 0, 0) != -1 || *__errno() != 13) return 19;

    // 3. Heap (malloc/calloc/realloc/free), strings, and AAPCS64 register-variadic snprintf
    char *buf = (char *)malloc(32);
    if (!buf) return 20;
    buf = (char *)realloc(buf, 128);
    if (!buf) return 21;
    int sn = snprintf(buf, 128, "%s:%d:0x%lx", "cfp", -42, 0x1234abcdUL);
    if (sn <= 0 || strcmp(buf, "cfp:-42:0x1234abcd") != 0) { free(buf); return 22; }
    int vsn = guest_vsnprintf_helper(buf, 128, "va=%s:%u", "ok", 777u);
    if (vsn <= 0 || strcmp(buf, "va=ok:777") != 0) { free(buf); return 220; }
    free(buf);

    uint8_t *z = (uint8_t *)calloc(16, 4);
    if (!z) return 23;
    for (int i = 0; i < 64; ++i) {
        if (z[i] != 0) { free(z); return 24; }
    }
    free(z);

    // 4. mmap (Linux MAP_PRIVATE|MAP_ANONYMOUS = 0x22) + mprotect + munmap
    void *m = mmap((void *)0, 16384, 3, 0x22, -1, 0);
    if (m == (void *)-1) return 25;
    memset(m, 0x3C, 16384);
    if (mprotect(m, 16384, 1) != 0) { munmap(m, 16384); return 26; }
    if (((const uint8_t *)m)[4096] != 0x3C) { munmap(m, 16384); return 27; }
    if (munmap(m, 16384) != 0) return 28;

    // 5. Time, sysconf, getauxval, getrandom, dl_iterate_phdr, __android_log_print
    struct linux_timespec ts;
    memset(&ts, 0, sizeof(ts));
    if (clock_gettime(1, &ts) != 0 || (ts.tv_sec == 0 && ts.tv_nsec == 0)) return 29;
    struct linux_timeval tv;
    memset(&tv, 0xEE, sizeof(tv));
    if (gettimeofday(&tv, (void *)0) != 0 || tv.tv_sec < 1700000000LL || tv.tv_usec < 0 || tv.tv_usec >= 1000000LL)
        return 30;
    long ps = sysconf(30); // Linux _SC_PAGESIZE
    if (ps != 16384 && ps != 4096) return 31;
    if (getauxval(6) != (unsigned long)ps) return 32;
    if ((getauxval(16) & 0x3UL) != 0x3UL) return 33; // HWCAP FP|ASIMD
    uint8_t rnd[32];
    memset(rnd, 0, sizeof(rnd));
    if (getrandom(rnd, sizeof(rnd), 0) != 32) return 34;
    uint8_t or_acc = 0;
    for (size_t i = 0; i < sizeof(rnd); ++i) or_acc |= rnd[i];
    if (or_acc == 0) return 35;
    if (dl_iterate_phdr((int (*)(void *, size_t, void *))0, (void *)0) != 0) return 36;
    __android_log_print(4, "corefp-test", "shim-check=%d", 1);

    // 6. pthread_mutex (recursive + static), pthread_rwlock, pthread_once, pthread_key, pthread_create
    int32_t rec_mutex[10];
    uint32_t mattr = 0;
    if (pthread_mutexattr_init(&mattr) != 0) return 40;
    if (pthread_mutexattr_settype(&mattr, 1) != 0) return 41; // Bionic RECURSIVE=1
    if (pthread_mutex_init(rec_mutex, &mattr) != 0) return 42;
    pthread_mutexattr_destroy(&mattr);
    if (pthread_mutex_lock(rec_mutex) != 0 || pthread_mutex_lock(rec_mutex) != 0) return 43;
    if (pthread_mutex_unlock(rec_mutex) != 0 || pthread_mutex_unlock(rec_mutex) != 0) return 44;
    if (pthread_mutex_destroy(rec_mutex) != 0) return 45;

    int32_t rw[14];
    memset(rw, 0, sizeof(rw));
    if (pthread_rwlock_init(rw, (void *)0) != 0) return 46;
    if (pthread_rwlock_rdlock(rw) != 0 || pthread_rwlock_unlock(rw) != 0) return 47;
    if (pthread_rwlock_wrlock(rw) != 0 || pthread_rwlock_unlock(rw) != 0) return 48;
    if (pthread_rwlock_destroy(rw) != 0) return 49;

    if (pthread_once(&g_once_flag, guest_once_init) != 0) return 50;
    if (pthread_once(&g_once_flag, guest_once_init) != 0) return 51;
    if (g_once_counter != 1) return 52;

    int32_t pkey = -1;
    if (pthread_key_create(&pkey, (void (*)(void *))0) != 0) return 53;
    if (pthread_setspecific(pkey, (void *)0x13579BDFULL) != 0) return 54;
    if (pthread_getspecific(pkey) != (void *)0x13579BDFULL) return 55;
    if (pthread_key_delete(pkey) != 0) return 56;

    g_shared_counter = 0;
    uint64_t t1 = 0, t2 = 0;
    if (pthread_create(&t1, (void *)0, guest_thread_worker, (void *)3) != 0) return 57;
    if (pthread_create(&t2, (void *)0, guest_thread_worker, (void *)5) != 0) return 58;
    void *r1 = (void *)0, *r2 = (void *)0;
    if (pthread_join(t1, &r1) != 0 || pthread_join(t2, &r2) != 0) return 59;
    if (r1 != (void *)0x42 || r2 != (void *)0x42) return 60;
    if (g_shared_counter != 64u * (3u + 5u)) return 61;

    // 7. pthread_cond_init/wait/signal/destroy across threads
    if (pthread_cond_init(g_cond_var, (void *)0) != 0) return 62;
    g_cond_ready = 0;
    uint64_t tc = 0;
    if (pthread_create(&tc, (void *)0, guest_cond_signaler, (void *)0) != 0) return 63;
    pthread_mutex_lock(g_cond_mutex);
    while (!g_cond_ready) {
        if (pthread_cond_wait(g_cond_var, g_cond_mutex) != 0) {
            pthread_mutex_unlock(g_cond_mutex);
            return 64;
        }
    }
    pthread_mutex_unlock(g_cond_mutex);
    void *rc_cond = (void *)0;
    if (pthread_join(tc, &rc_cond) != 0 || rc_cond != (void *)0x99) return 65;
    if (pthread_cond_destroy(g_cond_var) != 0) return 66;

    // 8. Android properties, dlopen/dlsym, socket/ioctl (SIOCGIFCONF/SIOCGIFFLAGS/SIOCGIFHWADDR),
    //    flock/umask/chmod, fopen/fprintf/fclose, sysinfo, and Linux syscall numbers.
    char prop_val[92];
    int prop_len = __system_property_get("ro.build.version.sdk", prop_val);
    if (prop_len <= 0 || strcmp(prop_val, "34") != 0) return 67;
    if (__system_property_get("ro.nonexistent.prop", prop_val) != 0) return 68;

    void *h_libc = dlopen("libc.so", 1);
    if (!h_libc) return 69;
    if (!dlsym(h_libc, "malloc")) return 70;
    if (dlclose(h_libc) != 0) return 71;
    if (dlopen("/nonexistent/libNope.so", 1) != (void *)0) return 72;
    if (!dlerror()) return 73;

    int sfd = socket(2, 2, 0); // AF_INET, SOCK_DGRAM
    if (sfd < 0) return 74;
    uint8_t ifreq_buf[40];
    memset(ifreq_buf, 0, sizeof(ifreq_buf));
    struct { int32_t len; int32_t pad; void *buf; } ifc;
    ifc.len = (int32_t)sizeof(ifreq_buf);
    ifc.pad = 0;
    ifc.buf = ifreq_buf;
    if (ioctl(sfd, 0x8912UL, &ifc) != 0 || ifc.len != 40) { close(sfd); return 75; }
    if (strcmp((const char *)ifreq_buf, "wlan0") != 0) { close(sfd); return 76; }
    if (ioctl(sfd, 0x8913UL, ifreq_buf) != 0) { close(sfd); return 77; }
    int16_t ifflags = 0;
    memcpy(&ifflags, ifreq_buf + 16, 2);
    if ((ifflags & 0x0041) != 0x0041) { close(sfd); return 78; } // IFF_UP|IFF_RUNNING
    if (ioctl(sfd, 0x8927UL, ifreq_buf) != 0) { close(sfd); return 79; }
    uint16_t hw_fam = 0;
    memcpy(&hw_fam, ifreq_buf + 16, 2);
    if (hw_fam != 1) { close(sfd); return 80; } // ARPHRD_ETHER
    close(sfd);

    unsigned int old_um = umask(0077u);
    umask(old_um);
    void *fp = fopen("/data/data/com.apple.android.music/files/stdio.txt", "wb");
    if (!fp) return 81;
    if (fprintf(fp, "corefp-%d-%s", 7, "ok") != 11) { fclose(fp); return 82; }
    if (fclose(fp) != 0) return 83;
    if (chmod("/data/data/com.apple.android.music/files/stdio.txt", 0600u) != 0) return 84;
    int lfd = open("/data/data/com.apple.android.music/files/stdio.txt", 0, 0);
    if (lfd < 0) return 85;
    if (flock(lfd, 2) != 0 || flock(lfd, 8) != 0) { close(lfd); return 86; }
    close(lfd);
    (void)unlink("/data/data/com.apple.android.music/files/stdio.txt");

    uint8_t si[112];
    memset(si, 0, sizeof(si));
    if (sysinfo(si) != 0) return 87;
    uint32_t mem_unit = 0;
    memcpy(&mem_unit, si + 104, 4);
    if (mem_unit != 1) return 88;
    if (syscall(178) <= 0) return 89; // Linux SYS_gettid
    if (__sF[0] != 0) return 90;

    return 0;
}

// Clean-room mock NAC & FPS exports exercising stateful IPC sessions through x18 trampoline.
struct mock_session {
    uint32_t magic;
    uint8_t key_byte;
    uint8_t established;
};

int32_t unixnu_nac_init(const uint8_t *cert, uint32_t cert_len, uint64_t *out_ctx, uint8_t *out_req, uint32_t *io_len) {
    uint64_t trash = 0x11223344AABBCCDDULL;
    __asm__ volatile("mov x18, %0" : : "r"(trash) : "x18");
    if (!cert || cert_len == 0 || !out_ctx || !out_req || !io_len || *io_len < 16) return -1;
    struct mock_session *s = (struct mock_session *)calloc(1, sizeof(*s));
    if (!s) return -2;
    s->magic = 0x4E414331u;
    s->key_byte = (uint8_t)(cert[0] ^ 0x5Au);
    *out_ctx = (uint64_t)(uintptr_t)s;
    const char *hdr = "NACREQ:";
    memcpy(out_req, hdr, 7);
    out_req[7] = s->key_byte;
    *io_len = 8;
    return 0;
}

int32_t unixnu_nac_key_est(uint64_t ctx, const uint8_t *resp, uint32_t resp_len) {
    struct mock_session *s = (struct mock_session *)(uintptr_t)ctx;
    if (!s || s->magic != 0x4E414331u || !resp || resp_len == 0) return -1;
    s->key_byte ^= resp[0];
    s->established = 1;
    return 0;
}

int32_t unixnu_nac_sign(uint64_t ctx, const uint8_t *data, uint32_t data_len, uint8_t *out_sig, uint32_t *io_len) {
    struct mock_session *s = (struct mock_session *)(uintptr_t)ctx;
    if (!s || s->magic != 0x4E414331u || !s->established || !out_sig || !io_len || *io_len < 12) return -1;
    uint8_t acc = s->key_byte;
    for (uint32_t i = 0; i < data_len; ++i) {
        acc = (uint8_t)((acc * 33u) ^ data[i]);
    }
    memcpy(out_sig, "NACSIG:", 7);
    out_sig[7] = acc;
    out_sig[8] = (uint8_t)(data_len & 0xffu);
    *io_len = 9;
    return 0;
}

void unixnu_nac_dispose(uint64_t ctx) {
    struct mock_session *s = (struct mock_session *)(uintptr_t)ctx;
    if (s && s->magic == 0x4E414331u) {
        s->magic = 0;
        free(s);
    }
}

int32_t unixnu_fps_spc(const uint8_t *req, uint32_t req_len, uint64_t *out_ctx, uint8_t *out_spc, uint32_t *io_len) {
    if (!req || req_len == 0 || !out_ctx || !out_spc || !io_len || *io_len < 16) return -1;
    struct mock_session *s = (struct mock_session *)calloc(1, sizeof(*s));
    if (!s) return -2;
    s->magic = 0x46505331u;
    s->key_byte = (uint8_t)(req[0] ^ 0xA5u);
    *out_ctx = (uint64_t)(uintptr_t)s;
    memcpy(out_spc, "FPSSPC:", 7);
    out_spc[7] = s->key_byte;
    *io_len = 8;
    return 0;
}

int32_t unixnu_fps_ckc(uint64_t ctx, const uint8_t *ckc, uint32_t ckc_len, uint8_t *out_key, uint32_t *io_len) {
    struct mock_session *s = (struct mock_session *)(uintptr_t)ctx;
    if (!s || s->magic != 0x46505331u || !ckc || ckc_len == 0 || !out_key || !io_len || *io_len < 16) return -1;
    memcpy(out_key, "FPSKEY:", 7);
    out_key[7] = (uint8_t)(s->key_byte ^ ckc[0]);
    *io_len = 8;
    return 0;
}

void unixnu_fps_dispose(uint64_t ctx) {
    struct mock_session *s = (struct mock_session *)(uintptr_t)ctx;
    if (s && s->magic == 0x46505331u) {
        s->magic = 0;
        free(s);
    }
}
"""

# Direct ASan/UBSan C harness exercising elf_loader + x18_trampoline + bionic_shim + malformed ELF rejection.
UNIT_HARNESS_C = r"""
#include "bionic_shim.h"
#include "corefp_ipc.h"
#include "elf_loader.h"
#include "x18_trampoline.h"

#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>

static void expect_malformed(const uint8_t *buf, size_t sz, int expected_err, const char *label) {
    corefp_elf_module_t *mod = NULL;
    char err[256] = {0};
    int rc = corefp_elf_load_from_memory(buf, sz, corefp_bionic_resolve_symbol, NULL, &mod, err, sizeof(err));
    if (rc != expected_err || mod != NULL) {
        fprintf(stderr, "FAIL malformed[%s]: got rc=%d (%s) expected=%d\n", label, rc, err, expected_err);
        exit(1);
    }
}

static void run_fixture_suite(const char *so_path, const char *adi_root, const char *label) {
    assert(corefp_bionic_set_adi_root(adi_root) == 0);
    corefp_elf_module_t *mod = NULL;
    char err[256] = {0};
    int rc = corefp_elf_load_from_file(so_path, corefp_bionic_resolve_symbol, NULL, &mod, err, sizeof(err));
    if (rc != COREFP_ELF_OK || !mod) {
        fprintf(stderr, "FAIL load[%s]: rc=%d err=%s\n", label, rc, err);
        exit(1);
    }

    // 1. Symbol lookup (non-existent symbol must return NULL).
    assert(corefp_elf_lookup_symbol(mod, "does_not_exist_symbol") == NULL);

    void *fn_reg_fini = corefp_elf_lookup_symbol(mod, "guest_register_fini_sink");
    void *fn_init_bss = corefp_elf_lookup_symbol(mod, "guest_check_init_and_bss");
    void *fn_x18 = corefp_elf_lookup_symbol(mod, "guest_clobber_x18_and_callback");
    void *fn_shims = corefp_elf_lookup_symbol(mod, "guest_test_bionic_shims");
    assert(fn_reg_fini && fn_init_bss && fn_x18 && fn_shims);

    uint32_t fini_sink = 0;
    (void)corefp_x18_call1(fn_reg_fini, (uintptr_t)&fini_sink);

    // 2. Verify DT_INIT, DT_INIT_ARRAY, .bss zeroing, RELATIVE, GLOB_DAT, ABS64.
    uint32_t init_rc = (uint32_t)corefp_x18_call0(fn_init_bss);
    if (init_rc != 0) {
        fprintf(stderr, "FAIL init_bss[%s]: rc=%u\n", label, init_rc);
        exit(1);
    }

    // 3. Verify bidirectional x18 preservation with a non-zero synthetic Darwin x18 sentinel!
    const uint64_t darwin_sentinel = 0x1122334455667788ULL;
    const uint64_t guest_clobber = 0xDEADBEEFCAFEBABEULL;
    uint64_t guest_x18_after_cb = 0;
    uint64_t darwin_x18_after_ret = 0;
    uint64_t observed_in_darwin = corefp_x18_call_with_sentinel(
        fn_x18, guest_clobber, (uintptr_t)&guest_x18_after_cb, darwin_sentinel, &darwin_x18_after_ret);
    if (observed_in_darwin != darwin_sentinel ||
        guest_x18_after_cb != guest_clobber ||
        darwin_x18_after_ret != darwin_sentinel) {
        fprintf(stderr,
                "FAIL x18[%s]: observed=0x%llx guest_after=0x%llx darwin_after=0x%llx\n",
                label,
                (unsigned long long)observed_in_darwin,
                (unsigned long long)guest_x18_after_cb,
                (unsigned long long)darwin_x18_after_ret);
        exit(1);
    }

    // 4. Verify all Bionic shims (__errno, stat/fstat/lstat, ADI redirect, malloc, snprintf, pthread_*, etc.).
    uint32_t shim_rc = (uint32_t)corefp_x18_call0(fn_shims);
    if (shim_rc != 0) {
        fprintf(stderr, "FAIL shims[%s]: rc=%u\n", label, shim_rc);
        exit(1);
    }

    // Verify ADI redirected file physically exists under adi_root!
    char expected_adi[512];
    snprintf(expected_adi, sizeof(expected_adi), "%s/data/com.apple.android.music/adi/test_blob.dat", adi_root);
    struct stat host_st;
    assert(stat(expected_adi, &host_st) == 0 && host_st.st_size == 37);

    // 5. Unload and verify DT_FINI_ARRAY + DT_FINI both executed!
    corefp_elf_unload(mod);
    assert(fini_sink == (0xF101F101u ^ 0x00FF00FFu));
    corefp_bionic_cleanup_sync_objects();
}

int main(int argc, char **argv) {
    assert(argc == 6);
    const char *so_both = argv[1];
    const char *so_sysv = argv[2];
    const char *so_gnu_relr = argv[3];
    const char *so_wx_conflict = argv[4];
    const char *adi_root = argv[5];

    corefp_bionic_init();

    run_fixture_suite(so_both, adi_root, "4k-relro-both-hash");
    run_fixture_suite(so_sysv, adi_root, "sysv-hash-only");
    run_fixture_suite(so_gnu_relr, adi_root, "gnu-hash-and-relr");

    // Negative test: W^X conflict when non-RELRO RW shares a 16 KiB host page with RX.
    {
        corefp_elf_module_t *mod = NULL;
        char err[256] = {0};
        int rc = corefp_elf_load_from_file(so_wx_conflict, corefp_bionic_resolve_symbol, NULL, &mod, err, sizeof(err));
        assert(rc == COREFP_ELF_ERR_WX_CONFLICT && mod == NULL);
    }

    // Negative tests: malformed ELF headers, phdrs, dynamic tables, relocations, and unresolved symbols.
    uint8_t tiny[16] = {0x7f, 'E', 'L', 'F'};
    expect_malformed(tiny, sizeof(tiny), COREFP_ELF_ERR_NOT_ELF, "truncated");

    uint8_t bad_magic[64] = {0};
    expect_malformed(bad_magic, sizeof(bad_magic), COREFP_ELF_ERR_NOT_ELF, "bad-magic");

    corefp_elf64_ehdr_t eh;
    memset(&eh, 0, sizeof(eh));
    eh.e_ident[0] = 0x7f; eh.e_ident[1] = 'E'; eh.e_ident[2] = 'L'; eh.e_ident[3] = 'F';
    eh.e_ident[4] = 1; // ELFCLASS32
    eh.e_ident[5] = 1; eh.e_ident[6] = 1;
    eh.e_type = 3; eh.e_machine = 183; eh.e_version = 1; eh.e_ehsize = 64; eh.e_phentsize = 56; eh.e_phnum = 1;
    expect_malformed((const uint8_t *)&eh, sizeof(eh), COREFP_ELF_ERR_UNSUPPORTED_ABI, "elf32");

    eh.e_ident[4] = 2; eh.e_machine = 62; // EM_X86_64
    expect_malformed((const uint8_t *)&eh, sizeof(eh), COREFP_ELF_ERR_UNSUPPORTED_ABI, "x86_64");

    eh.e_machine = 183; eh.e_type = 2; // ET_EXEC
    expect_malformed((const uint8_t *)&eh, sizeof(eh), COREFP_ELF_ERR_UNSUPPORTED_ABI, "et_exec");

    // phoff out of bounds
    eh.e_type = 3; eh.e_phoff = 0x10000;
    expect_malformed((const uint8_t *)&eh, sizeof(eh), COREFP_ELF_ERR_MALFORMED_PHDR, "phoff-oob");

    // p_filesz > p_memsz
    uint8_t bad_ph[64 + 56];
    memset(bad_ph, 0, sizeof(bad_ph));
    eh.e_phoff = 64; eh.e_phnum = 1;
    memcpy(bad_ph, &eh, sizeof(eh));
    corefp_elf64_phdr_t ph;
    memset(&ph, 0, sizeof(ph));
    ph.p_type = COREFP_PT_LOAD; ph.p_flags = COREFP_PF_R;
    ph.p_offset = 0; ph.p_vaddr = 0; ph.p_filesz = 200; ph.p_memsz = 100; ph.p_align = 0x1000;
    memcpy(bad_ph + 64, &ph, sizeof(ph));
    expect_malformed(bad_ph, sizeof(bad_ph), COREFP_ELF_ERR_MALFORMED_PHDR, "filesz-gt-memsz");

    // p_offset + p_filesz overflow / OOB
    ph.p_offset = UINT64_MAX - 16; ph.p_filesz = 32; ph.p_memsz = 32;
    memcpy(bad_ph + 64, &ph, sizeof(ph));
    expect_malformed(bad_ph, sizeof(bad_ph), COREFP_ELF_ERR_MALFORMED_PHDR, "offset-overflow");

    // Unresolved non-weak symbol (supply NULL resolver for valid fixture .so)
    {
        corefp_elf_module_t *mod = NULL;
        char err[256] = {0};
        int rc = corefp_elf_load_from_file(so_both, NULL, NULL, &mod, err, sizeof(err));
        assert(rc == COREFP_ELF_ERR_UNRESOLVED_SYMBOL && mod == NULL);
    }

    // Corrupt PT_DYNAMIC missing DT_NULL and corrupt out-of-bounds DT_RELA
    {
        uint8_t bad_dyn[4096];
        memset(bad_dyn, 0, sizeof(bad_dyn));
        corefp_elf64_ehdr_t h2 = eh;
        h2.e_phoff = 64;
        h2.e_phnum = 2;
        memcpy(bad_dyn, &h2, sizeof(h2));
        corefp_elf64_phdr_t p_load;
        memset(&p_load, 0, sizeof(p_load));
        p_load.p_type = COREFP_PT_LOAD; p_load.p_flags = COREFP_PF_R;
        p_load.p_offset = 0; p_load.p_vaddr = 0; p_load.p_filesz = sizeof(bad_dyn); p_load.p_memsz = sizeof(bad_dyn); p_load.p_align = 0x1000;
        corefp_elf64_phdr_t p_dyn;
        memset(&p_dyn, 0, sizeof(p_dyn));
        p_dyn.p_type = COREFP_PT_DYNAMIC; p_dyn.p_flags = COREFP_PF_R;
        p_dyn.p_offset = 512; p_dyn.p_vaddr = 512; p_dyn.p_filesz = 32; p_dyn.p_memsz = 32; p_dyn.p_align = 8;
        memcpy(bad_dyn + 64, &p_load, sizeof(p_load));
        memcpy(bad_dyn + 64 + 56, &p_dyn, sizeof(p_dyn));
        // Non-zero tags with no DT_NULL terminator
        corefp_elf64_dyn_t d1 = { COREFP_DT_STRSZ, 16 };
        memcpy(bad_dyn + 512, &d1, sizeof(d1));
        memcpy(bad_dyn + 512 + 16, &d1, sizeof(d1));
        expect_malformed(bad_dyn, sizeof(bad_dyn), COREFP_ELF_ERR_MALFORMED_DYNAMIC, "missing-dt-null");

        // Now terminate properly, but add an out-of-bounds DT_RELA
        p_dyn.p_filesz = 64; p_dyn.p_memsz = 64;
        memcpy(bad_dyn + 64 + 56, &p_dyn, sizeof(p_dyn));
        corefp_elf64_dyn_t d_rela = { COREFP_DT_RELA, 0x90000 };
        corefp_elf64_dyn_t d_relasz = { COREFP_DT_RELASZ, 24 };
        corefp_elf64_dyn_t d_null = { COREFP_DT_NULL, 0 };
        memcpy(bad_dyn + 512, &d_rela, sizeof(d_rela));
        memcpy(bad_dyn + 512 + 16, &d_relasz, sizeof(d_relasz));
        memcpy(bad_dyn + 512 + 32, &d_null, sizeof(d_null));
        expect_malformed(bad_dyn, sizeof(bad_dyn), COREFP_ELF_ERR_MALFORMED_RELOC, "rela-oob");
    }

    // Stress-test >1024 concurrent Bionic rwlocks (required by libCoreLSKD.so) and tombstone reuse.
    {
        extern int corefp_shim_pthread_rwlock_init(void *rw, const void *attr);
        extern int corefp_shim_pthread_rwlock_rdlock(void *rw);
        extern int corefp_shim_pthread_rwlock_wrlock(void *rw);
        extern int corefp_shim_pthread_rwlock_unlock(void *rw);
        extern int corefp_shim_pthread_rwlock_destroy(void *rw);
        static uint64_t rw_slots[2048];
        for (size_t i = 0; i < 2048; ++i) {
            assert(corefp_shim_pthread_rwlock_init(&rw_slots[i], NULL) == 0);
            assert(corefp_shim_pthread_rwlock_wrlock(&rw_slots[i]) == 0);
            assert(corefp_shim_pthread_rwlock_unlock(&rw_slots[i]) == 0);
        }
        for (size_t i = 0; i < 1024; ++i) {
            assert(corefp_shim_pthread_rwlock_destroy(&rw_slots[i]) == 0);
        }
        for (size_t i = 1024; i < 2048; ++i) {
            assert(corefp_shim_pthread_rwlock_rdlock(&rw_slots[i]) == 0);
            assert(corefp_shim_pthread_rwlock_unlock(&rw_slots[i]) == 0);
        }
        for (size_t i = 0; i < 1024; ++i) {
            assert(corefp_shim_pthread_rwlock_init(&rw_slots[i], NULL) == 0);
        }
        for (size_t i = 0; i < 2048; ++i) {
            assert(corefp_shim_pthread_rwlock_destroy(&rw_slots[i]) == 0);
        }
        corefp_bionic_cleanup_sync_objects();
    }

    printf("PASS: corefp-helper ELF64 loader + x18 trampoline + Bionic shims + malformed rejection\n");
    return 0;
}
"""

IPC_MAGIC = 0x43465031
IPC_VERSION = 1
OP_PING = 1
OP_STATUS = 2
OP_LOAD_LIB = 3
OP_NAC_INIT = 4
OP_NAC_KEY_EST = 5
OP_NAC_SIGN = 6
OP_FPS_SPC = 7
OP_FPS_CKC = 8

ST_OK = 0
ST_NOT_CONFIGURED = 1
ST_LOAD_FAILED = 4
ST_NO_SESSION = 7


def _ipc_call(sock_path: Path, opcode: int, payload: bytes = b"", session_id: int = 0) -> tuple[int, int, bytes]:
    hdr = struct.pack("<IHHIIII", IPC_MAGIC, IPC_VERSION, opcode, 0, session_id, len(payload), 0)
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
        s.settimeout(5.0)
        s.connect(str(sock_path))
        s.sendall(hdr + payload)
        resp_hdr = b""
        while len(resp_hdr) < 24:
            chunk = s.recv(24 - len(resp_hdr))
            if not chunk:
                raise RuntimeError("EOF reading IPC header")
            resp_hdr += chunk
        magic, ver, r_op, status, r_sid, plen, _ = struct.unpack("<IHHIIII", resp_hdr)
        assert magic == IPC_MAGIC and ver == IPC_VERSION and r_op == opcode
        body = b""
        while len(body) < plen:
            chunk = s.recv(plen - len(body))
            if not chunk:
                raise RuntimeError("EOF reading IPC payload")
            body += chunk
        return status, r_sid, body


def _compile_guest_object(work_dir: Path) -> bytes:
    src = work_dir / "guest_fixture.c"
    obj = work_dir / "guest_fixture.o"
    src.write_text(GUEST_ELF_C, encoding="utf-8")
    subprocess.run(
        [
            "xcrun",
            "clang",
            "-target",
            "aarch64-unknown-none-elf",
            "-fPIC",
            "-O2",
            "-fno-stack-protector",
            "-ffreestanding",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-c",
            str(src),
            "-o",
            str(obj),
        ],
        check=True,
    )
    return obj.read_bytes()


class CoreFPHelperTests(unittest.TestCase):
    def test_pure_arm64_macos27_packaging(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "staged"
            subprocess.run(
                [sys.executable, str(HELPER_DIR / "build.py"), str(out), "macos27"],
                check=True,
            )
            report = json.loads((out / "report.json").read_text(encoding="utf-8"))
            self.assertTrue(report["built"])
            self.assertEqual(report["target"], "macos27")
            self.assertEqual(report["arch"], "arm64")
            self.assertFalse(report["asan"])
            self.assertRegex(report["cdhash"], r"^[0-9a-f]{40}$")

            binary = out / "bin/unixnu-corefp-helper"
            self.assertTrue(binary.is_file())
            lipo = subprocess.check_output(["lipo", "-archs", str(binary)], text=True).strip()
            self.assertEqual(lipo, "arm64")
            self.assertNotEqual(lipo, "arm64e")

            # Verify no arm64e PAC instructions exist in the helper binary.
            subprocess.run(["codesign", "--verify", "--strict", str(binary)], check=True)
            plist = out / "daemons/org.unixnu.corefp-helper.plist"
            self.assertTrue(plist.is_file())
            self.assertIn("daemons/org.unixnu.corefp-helper.plist", report["files"])
            self.assertIn("org.unixnu.corefp-helper", plist.read_text(encoding="utf-8"))

    @unittest.skipUnless(platform.machine() == "arm64", "requires an arm64 macOS host")
    def test_elf_loader_x18_bionic_shims_and_malformed_asan(self) -> None:
        sdk = subprocess.check_output(["xcrun", "--sdk", "macosx", "--show-sdk-path"], text=True).strip()
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            obj_bytes = _compile_guest_object(base)

            so_both = base / "fixture_both.so"
            so_sysv = base / "fixture_sysv.so"
            so_gnu_relr = base / "fixture_gnu_relr.so"
            so_wx = base / "fixture_wx_conflict.so"
            adi_root = base / "adi-root"
            adi_root.mkdir()

            so_both.write_bytes(
                link_elf64_so(
                    obj_bytes,
                    hash_mode="both",
                    dt_init_symbol="guest_dt_init",
                    dt_fini_symbol="guest_dt_fini",
                    share_16k_rx_relro=True,
                )
            )
            so_sysv.write_bytes(
                link_elf64_so(
                    obj_bytes,
                    hash_mode="sysv",
                    dt_init_symbol="guest_dt_init",
                    dt_fini_symbol="guest_dt_fini",
                    share_16k_rx_relro=False,
                )
            )
            so_gnu_relr.write_bytes(
                link_elf64_so(
                    obj_bytes,
                    hash_mode="gnu",
                    use_relr=True,
                    dt_init_symbol="guest_dt_init",
                    dt_fini_symbol="guest_dt_fini",
                    share_16k_rx_relro=True,
                )
            )
            so_wx.write_bytes(
                link_elf64_so(
                    obj_bytes,
                    hash_mode="both",
                    share_16k_rx_relro=True,
                    force_wx_conflict=True,
                )
            )

            harness_src = base / "unit_harness.c"
            harness_exe = base / "unit_harness"
            harness_src.write_text(UNIT_HARNESS_C, encoding="utf-8")

            subprocess.run(
                [
                    "xcrun",
                    "--sdk",
                    "macosx",
                    "clang",
                    "-std=c11",
                    "-target",
                    "arm64-apple-macos",
                    "-isysroot",
                    sdk,
                    "-O1",
                    "-g",
                    "-fsanitize=address,undefined",
                    "-fno-sanitize-recover=all",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    f"-I{HELPER_DIR}",
                    str(HELPER_DIR / "elf_loader.c"),
                    str(HELPER_DIR / "bionic_shim.c"),
                    str(HELPER_DIR / "corefp_ipc.c"),
                    str(HELPER_DIR / "x18_trampoline.S"),
                    str(harness_src),
                    "-o",
                    str(harness_exe),
                ],
                check=True,
            )

            res = subprocess.run(
                [str(harness_exe), str(so_both), str(so_sysv), str(so_gnu_relr), str(so_wx), str(adi_root)],
                capture_output=True,
                text=True,
                timeout=30.0,
            )
            self.assertEqual(res.returncode, 0, f"rc={res.returncode}\nstdout:\n{res.stdout}\nstderr:\n{res.stderr}")
            self.assertIn(
                "PASS: corefp-helper ELF64 loader + x18 trampoline + Bionic shims + malformed rejection",
                res.stdout,
            )

    @unittest.skipUnless(platform.machine() == "arm64", "requires an arm64 macOS host")
    def test_unix_socket_ipc_roundtrip_asan(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            staged = base / "staged-asan"
            subprocess.run(
                [sys.executable, str(HELPER_DIR / "build.py"), str(staged), "host", "--asan"],
                check=True,
            )
            daemon_bin = staged / "bin/unixnu-corefp-helper"

            obj_bytes = _compile_guest_object(base)
            fixture_so = base / "libCoreFP_fixture.so"
            fixture_so.write_bytes(
                link_elf64_so(
                    obj_bytes,
                    hash_mode="both",
                    dt_init_symbol="guest_dt_init",
                    dt_fini_symbol="guest_dt_fini",
                    share_16k_rx_relro=True,
                )
            )
            bad_elf = base / "corrupt.so"
            bad_elf.write_bytes(b"\x7fELF" + b"\x00" * 100)

            sock_path = base / "corefp.sock"
            adi_root = base / "adi"
            adi_root.mkdir()

            proc = subprocess.Popen(
                [
                    str(daemon_bin),
                    "--socket",
                    str(sock_path),
                    "--lib",
                    str(base / "absent_libCoreFP.so"),
                    "--adi-root",
                    str(adi_root),
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            try:
                deadline = time.monotonic() + 5.0
                while not sock_path.exists():
                    if proc.poll() is not None:
                        raise RuntimeError(f"daemon exited early: {proc.stderr.read()}")
                    if time.monotonic() > deadline:
                        raise TimeoutError("timed out waiting for corefp socket")
                    time.sleep(0.02)

                # 1. PING
                st, _, body = _ipc_call(sock_path, OP_PING, b"hello-corefp")
                self.assertEqual(st, ST_OK)
                self.assertEqual(body, b"hello-corefp")

                # 2. STATUS when user-supplied libCoreFP.so is absent -> not_configured
                st, _, body = _ipc_call(sock_path, OP_STATUS)
                self.assertEqual(st, ST_OK)
                status_obj = json.loads(body.decode("utf-8"))
                self.assertEqual(status_obj["state"], "not_configured")
                self.assertEqual(status_obj["arch"], "arm64")
                self.assertFalse(status_obj["lib_loaded"])

                # 3. NAC_INIT & FPS_SPC before library is configured -> ST_NOT_CONFIGURED
                st, _, body = _ipc_call(sock_path, OP_NAC_INIT, b"cert-bytes")
                self.assertEqual(st, ST_NOT_CONFIGURED)
                self.assertEqual(body, b"not_configured")

                st, _, body = _ipc_call(sock_path, OP_FPS_SPC, b"spc-req")
                self.assertEqual(st, ST_NOT_CONFIGURED)
                self.assertEqual(body, b"not_configured")

                # 4. LOAD_LIB on missing path -> ST_NOT_CONFIGURED; malformed -> ST_LOAD_FAILED
                st, _, body = _ipc_call(sock_path, OP_LOAD_LIB, str(base / "missing.so").encode("utf-8"))
                self.assertEqual(st, ST_NOT_CONFIGURED)
                self.assertEqual(body, b"not_configured")

                st, _, body = _ipc_call(sock_path, OP_LOAD_LIB, str(bad_elf).encode("utf-8"))
                self.assertEqual(st, ST_LOAD_FAILED)

                # 5. LOAD_LIB with valid AArch64 fixture .so -> ST_OK & STATUS -> ready
                st, _, body = _ipc_call(sock_path, OP_LOAD_LIB, str(fixture_so).encode("utf-8"))
                self.assertEqual(st, ST_OK, f"LOAD_LIB failed: {body!r}")

                st, _, body = _ipc_call(sock_path, OP_STATUS)
                self.assertEqual(st, ST_OK)
                status_obj = json.loads(body.decode("utf-8"))
                self.assertEqual(status_obj["state"], "ready")
                self.assertTrue(status_obj["lib_loaded"])
                self.assertTrue(all(status_obj["exports"].values()))

                # 6. Full NAC_INIT -> NAC_KEY_EST -> NAC_SIGN round-trip (including 0-byte payload!)
                st, nac_sid, req_blob = _ipc_call(sock_path, OP_NAC_INIT, b"\x21cert")
                self.assertEqual(st, ST_OK)
                self.assertGreater(nac_sid, 0)
                self.assertEqual(req_blob, b"NACREQ:" + bytes([0x21 ^ 0x5A]))

                st, _, _ = _ipc_call(sock_path, OP_NAC_KEY_EST, b"\x0fserver-key", session_id=nac_sid)
                self.assertEqual(st, ST_OK)

                st, _, sig0 = _ipc_call(sock_path, OP_NAC_SIGN, b"", session_id=nac_sid)
                self.assertEqual(st, ST_OK)
                expected_key = 0x21 ^ 0x5A ^ 0x0F
                self.assertEqual(sig0, b"NACSIG:" + bytes([expected_key, 0]))

                st, _, sig1 = _ipc_call(sock_path, OP_NAC_SIGN, b"ids", session_id=nac_sid)
                self.assertEqual(st, ST_OK)
                acc = expected_key
                for b in b"ids":
                    acc = ((acc * 33) ^ b) & 0xFF
                self.assertEqual(sig1, b"NACSIG:" + bytes([acc, 3]))

                # Invalid session id -> ST_NO_SESSION
                st, _, _ = _ipc_call(sock_path, OP_NAC_SIGN, b"x", session_id=99999)
                self.assertEqual(st, ST_NO_SESSION)

                # 7. Full FPS_SPC -> FPS_CKC round-trip
                st, fps_sid, spc = _ipc_call(sock_path, OP_FPS_SPC, b"\x33asset", session_id=0)
                self.assertEqual(st, ST_OK)
                self.assertGreater(fps_sid, 0)
                self.assertEqual(spc, b"FPSSPC:" + bytes([0x33 ^ 0xA5]))

                st, _, key_blob = _ipc_call(sock_path, OP_FPS_CKC, b"\x44ckc", session_id=fps_sid)
                self.assertEqual(st, ST_OK)
                self.assertEqual(key_blob, b"FPSKEY:" + bytes([(0x33 ^ 0xA5) ^ 0x44]))

                # 8. Socket permissions default to 0666 so non-root daemons can connect
                self.assertEqual(os.stat(sock_path).st_mode & 0o777, 0o666)
                self.assertEqual(status_obj.get("socket_mode"), "0666")
                self.assertIn(status_obj.get("device_id_source"), ("iokit", "hostuuid", "fallback"))

                # 9. Extended ADI/FPDI/SAP/KD opcodes report UNSUPPORTED cleanly on fixture ELF
                st_unsupported = 3
                for op in (15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 29, 30, 31, 32, 33, 34):
                    st_ext, _, _ = _ipc_call(sock_path, op, b"\x00" * 16)
                    self.assertEqual(st_ext, st_unsupported, f"opcode {op} expected ST_UNSUPPORTED, got {st_ext}")
                for op in (28, 35, 36, 37):
                    st_dest, _, _ = _ipc_call(sock_path, op, session_id=9999)
                    self.assertEqual(st_dest, ST_NO_SESSION, f"opcode {op} expected ST_NO_SESSION, got {st_dest}")
            finally:
                proc.terminate()
                stdout, stderr = proc.communicate(timeout=10.0)

            self.assertEqual(proc.returncode, 0, f"daemon rc={proc.returncode}\nstdout:\n{stdout}\nstderr:\n{stderr}")
            self.assertFalse(sock_path.exists(), "socket should be unlinked on clean SIGTERM shutdown")

    @unittest.skipUnless(platform.machine() == "arm64", "requires an arm64 macOS host")
    def test_socket_mode_and_device_id_overrides_and_auto_adi_root_asan(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            staged = base / "staged-asan"
            subprocess.run(
                [sys.executable, str(HELPER_DIR / "build.py"), str(staged), "host", "--asan"],
                check=True,
            )
            daemon_bin = staged / "bin/unixnu-corefp-helper"
            sock_path = base / "restricted.sock"
            # Deliberately pass a non-existent nested directory to verify auto-creation.
            adi_root = base / "deep/nested/adi_root"

            proc = subprocess.Popen(
                [
                    str(daemon_bin),
                    "--socket",
                    str(sock_path),
                    "--socket-mode",
                    "0600",
                    "--device-id",
                    "unit-test-device-seed",
                    "--lib",
                    str(base / "absent.so"),
                    "--adi-root",
                    str(adi_root),
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            try:
                deadline = time.monotonic() + 5.0
                while not sock_path.exists():
                    if proc.poll() is not None:
                        raise RuntimeError(f"daemon exited early: {proc.stderr.read()}")
                    if time.monotonic() > deadline:
                        raise TimeoutError("timed out waiting for corefp socket")
                    time.sleep(0.02)

                self.assertTrue(adi_root.is_dir(), "daemon should auto-create missing --adi-root")
                self.assertEqual(os.stat(sock_path).st_mode & 0o777, 0o600)

                st, _, body = _ipc_call(sock_path, OP_STATUS)
                self.assertEqual(st, ST_OK)
                status_obj = json.loads(body.decode("utf-8"))
                self.assertEqual(status_obj["socket_mode"], "0600")
                self.assertEqual(status_obj["device_id_source"], "override")
            finally:
                proc.terminate()
                stdout, stderr = proc.communicate(timeout=10.0)
            self.assertEqual(proc.returncode, 0, f"daemon rc={proc.returncode}\nstdout:\n{stdout}\nstderr:\n{stderr}")

    @unittest.skipUnless(platform.machine() == "arm64", "requires an arm64 macOS host")
    def test_live_staged_apple_corefp_when_present_asan(self) -> None:
        lib_path = ROOT / ".cache/corefp/libCoreFP.so"
        if not lib_path.is_file():
            self.skipTest(f"local proprietary blobs not staged at {lib_path}")

        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            staged = base / "staged-asan"
            subprocess.run(
                [sys.executable, str(HELPER_DIR / "build.py"), str(staged), "host", "--asan"],
                check=True,
            )
            daemon_bin = staged / "bin/unixnu-corefp-helper"
            sock_path = base / "live.sock"
            adi_root = base / "adi_live"

            proc = subprocess.Popen(
                [
                    str(daemon_bin),
                    "--socket",
                    str(sock_path),
                    "--lib",
                    str(lib_path),
                    "--adi-root",
                    str(adi_root),
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            try:
                deadline = time.monotonic() + 5.0
                while not sock_path.exists():
                    if proc.poll() is not None:
                        raise RuntimeError(f"daemon exited early: {proc.stderr.read()}")
                    if time.monotonic() > deadline:
                        raise TimeoutError("timed out waiting for live corefp socket")
                    time.sleep(0.02)

                st, _, body = _ipc_call(sock_path, OP_STATUS)
                self.assertEqual(st, ST_OK)
                status_obj = json.loads(body.decode("utf-8"))
                self.assertTrue(status_obj["lib_loaded"])
                self.assertEqual(status_obj["socket_mode"], "0666")
                mods = status_obj["apple_modules"]
                self.assertTrue(mods["corefp_core"])
                self.assertTrue(mods["sap"])
                self.assertTrue(mods["sap_prime"])
                self.assertTrue(mods["adi"])
                self.assertTrue(mods["adi_prov"])
                self.assertTrue(mods["adi_otp"])
                self.assertTrue(mods["fpdi"])
                self.assertTrue(mods["fpdi_lifecycle"])
                self.assertTrue(mods["kd_fps"])
                self.assertTrue(mods["kd_fps_decrypt"])

                # SAP init -> teardown
                st_si, sap_sid, _ = _ipc_call(sock_path, 9)
                self.assertEqual(st_si, ST_OK)
                self.assertGreater(sap_sid, 0)
                st_st, _, _ = _ipc_call(sock_path, 12, session_id=sap_sid)
                self.assertEqual(st_st, ST_OK)

                # FPDI create -> destroy (real Apple FairPlay Device Identity client request!)
                st_fc, fpdi_sid, fpdi_req = _ipc_call(sock_path, 24)
                self.assertEqual(st_fc, ST_OK)
                self.assertGreater(fpdi_sid, 0)
                self.assertGreaterEqual(len(fpdi_req), 64)
                st_fd, _, _ = _ipc_call(sock_path, 28, session_id=fpdi_sid)
                self.assertEqual(st_fd, ST_OK)

                # KD/FPS live surface: KDCanProcessCKC, invalid-cert rejection, and bounds checks
                st_ck, _, ck_body = _ipc_call(sock_path, 29)
                self.assertEqual(st_ck, ST_OK)
                self.assertEqual(len(ck_body), 4)
                self.assertEqual(struct.unpack("<i", ck_body)[0], 0)

                bad_cert_req = struct.pack("<I", 2598) + (b"\x00" * 2598) + struct.pack("<II", 1, 1)
                st_km, km_sid, km_body = _ipc_call(sock_path, 30, bad_cert_req)
                self.assertEqual(st_km, 5)  # COREFP_STATUS_CRYPTO_FAILED
                self.assertEqual(km_sid, 0)
                self.assertEqual(struct.unpack("<i", km_body)[0], -42679)

                # Malformed KD payloads must be rejected with ST_INVALID_ARG / ST_NO_SESSION
                st_bad_m, _, _ = _ipc_call(sock_path, 30, b"\xff\xff\xff\xff" + b"\x00" * 4)
                self.assertEqual(st_bad_m, 2)  # COREFP_STATUS_INVALID_ARG
                st_bad_spc, _, _ = _ipc_call(sock_path, 31, b"\x00" * 8, session_id=9999)
                self.assertEqual(st_bad_spc, ST_NO_SESSION)
                st_bad_ckc, _, _ = _ipc_call(sock_path, 32, b"\x00" * 16, session_id=9999)
                self.assertEqual(st_bad_ckc, ST_NO_SESSION)
                st_bad_dec, _, _ = _ipc_call(sock_path, 33, b"\x00" * 16, session_id=9999)
                self.assertEqual(st_bad_dec, ST_NO_SESSION)
                st_bad_bat, _, _ = _ipc_call(sock_path, 34, b"\x00" * 16, session_id=9999)
                self.assertEqual(st_bad_bat, ST_NO_SESSION)

                # ADI status & unprovisioned OTP request (expect clean -45061)
                st_as, _, as_body = _ipc_call(sock_path, 14, struct.pack("<Q", 0))
                self.assertEqual(st_as, ST_OK)
                self.assertEqual(len(as_body), 4)
                self.assertEqual(struct.unpack("<i", as_body)[0], -45061)

                st_ao, _, ao_body = _ipc_call(sock_path, 19, struct.pack("<Q", 0))
                self.assertEqual(st_ao, 5)  # COREFP_STATUS_CRYPTO_FAILED
                self.assertEqual(struct.unpack("<i", ao_body)[0], -45061)
            finally:
                proc.terminate()
                stdout, stderr = proc.communicate(timeout=10.0)
            self.assertEqual(proc.returncode, 0, f"live daemon rc={proc.returncode}\nstdout:\n{stdout}\nstderr:\n{stderr}")


if __name__ == "__main__":
    unittest.main()
