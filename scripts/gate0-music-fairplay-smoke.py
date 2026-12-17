#!/usr/bin/env python3
"""Gate 0 host smoke test for Apple Music Phase B native FairPlay Streaming.

Verifies the full pipeline on the host Mac before integrating into Music.app:
  1. Launch pure-arm64 unixnu-corefp-helper against local UniXNU/.cache/corefp/libCoreFP.so.
  2. Fetch Apple Music HLS manifest (m3u8), FairPlay certificate, and encrypted fMP4
     init + media segments via webPlayback (token read only from env APPLE_MUSIC_USER_TOKEN,
     never logged or persisted).
  3. Generate FPS v2 SPC via unixnu-corefp-helper (KD_GEN_MOVIE_ID + KD_GEN_SPC).
  4. Exchange SPC -> CKC with Apple's FairPlay KSM (acquireWebPlaybackLicense / fpsRequest).
  5. Process CKC (KD_PROCESS_CKC) and decrypt real fMP4 audio samples (KD_DECRYPT_BATCH).
  6. Remux decrypted clear samples into a standard .m4a (replacing enca -> mp4a/alac,
     stripping sinf/senc/saiz/saio) and decode to 16-bit PCM via afinfo + afconvert
     to prove valid, non-silent audio output.

Usage:
  # Hermetic offline self-test (verifies helper IPC, m3u8 parser, fMP4 parser/remuxer):
  python3 scripts/gate0-music-fairplay-smoke.py --self-test

  # Live Apple KSM smoke test (token passed only via environment variable):
  APPLE_MUSIC_USER_TOKEN="<token>" python3 scripts/gate0-music-fairplay-smoke.py --adam-id 1440857786
"""

from __future__ import annotations

import argparse
import base64
import gzip
import hashlib
import json
import math
import os
import re
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import wave
from pathlib import Path
from typing import Any

WORKSPACE_ROOT = Path(__file__).resolve().parents[1]
HELPER_DIR = WORKSPACE_ROOT / "UniXNU/scripts/corefp-helper"
DEFAULT_COREFP_LIB = WORKSPACE_ROOT / "UniXNU/.cache/corefp/libCoreFP.so"
DEFAULT_FPS_CERT_URL = "https://s.mzstatic.com/skdtool_2021_certbundle.bin"

IPC_MAGIC = 0x43465031
IPC_VERSION = 1
OP_STATUS = 2
OP_KD_CAN_PROCESS_CKC = 29
OP_KD_GEN_MOVIE_ID = 30
OP_KD_GEN_SPC = 31
OP_KD_PROCESS_CKC = 32
OP_KD_DECRYPT_SAMPLE = 33
OP_KD_DECRYPT_BATCH = 34
OP_KD_DESTROY_MOVIE_ID = 35
OP_KD_DESTROY_EXCHANGE = 36
OP_KD_DESTROY_DECRYPT = 37

ST_OK = 0


# ---------------------------------------------------------------------------
# unixnu-corefp-helper Unix-domain socket client
# ---------------------------------------------------------------------------

class CoreFPClient:
    def __init__(self, sock_path: Path) -> None:
        self.sock_path = sock_path

    def call(self, opcode: int, payload: bytes = b"", session_id: int = 0) -> tuple[int, int, bytes]:
        hdr = struct.pack("<IHHIIII", IPC_MAGIC, IPC_VERSION, opcode, 0, session_id, len(payload), 0)
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
            s.settimeout(15.0)
            s.connect(str(self.sock_path))
            s.sendall(hdr + payload)
            raw_hdr = _recv_exact(s, 24)
            magic, ver, _op, st, sid, plen, _res = struct.unpack("<IHHIIII", raw_hdr)
            if magic != IPC_MAGIC or ver != IPC_VERSION:
                raise RuntimeError(f"bad IPC header magic={magic:#x} ver={ver}")
            body = _recv_exact(s, plen) if plen else b""
            return st, sid, body

    def kd_gen_movie_id(self, cert: bytes, versions: list[int] | None = None) -> tuple[int, int, int]:
        vers = versions if versions is not None else [1]
        req = struct.pack("<I", len(cert)) + cert + struct.pack("<I", len(vers))
        if vers:
            req += struct.pack(f"<{len(vers)}i", *vers)
        st, sid, body = self.call(OP_KD_GEN_MOVIE_ID, req)
        if st != ST_OK:
            rc = struct.unpack("<i", body)[0] if len(body) == 4 else st
            return st, 0, rc
        movie_id = struct.unpack("<Q", body)[0]
        return st, sid, movie_id

    def kd_gen_spc(self, movie_sid: int, extra: bytes, asset_id: bytes) -> tuple[int, int, bytes]:
        req = struct.pack("<I", len(extra)) + extra + struct.pack("<I", len(asset_id)) + asset_id
        return self.call(OP_KD_GEN_SPC, req, session_id=movie_sid)

    def kd_process_ckc(self, exchange_sid: int, ckc: bytes) -> tuple[int, int, bytes]:
        return self.call(OP_KD_PROCESS_CKC, ckc, session_id=exchange_sid)

    def kd_decrypt_sample(self, decrypt_sid: int, flags: int, sample: bytes) -> tuple[int, bytes]:
        req = struct.pack("<II", flags, len(sample)) + sample
        st, _sid, body = self.call(OP_KD_DECRYPT_SAMPLE, req, session_id=decrypt_sid)
        return st, body

    def kd_decrypt_batch(self, decrypt_sid: int, flags: int, samples: list[bytes]) -> tuple[int, list[bytes], bytes]:
        chunks = [struct.pack("<II", flags, len(samples))]
        for sample in samples:
            chunks.append(struct.pack("<I", len(sample)))
            chunks.append(sample)
        st, _sid, body = self.call(OP_KD_DECRYPT_BATCH, b"".join(chunks), session_id=decrypt_sid)
        if st != ST_OK:
            return st, [], body
        out: list[bytes] = []
        off = 0
        for _ in range(len(samples)):
            slen = struct.unpack_from("<I", body, off)[0]
            off += 4
            out.append(body[off : off + slen])
            off += slen
        if off != len(body):
            raise RuntimeError(f"batch decrypt length mismatch: consumed {off} of {len(body)}")
        return ST_OK, out, b""


def _recv_exact(sock: socket.socket, n: int) -> bytes:
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise EOFError("unexpected EOF from unixnu-corefp-helper")
        buf.extend(chunk)
    return bytes(buf)


# ---------------------------------------------------------------------------
# Minimal HLS m3u8 parser (master & media playlists)
# ---------------------------------------------------------------------------

def parse_attr_list(raw: str) -> dict[str, str]:
    attrs: dict[str, str] = {}
    for m in re.finditer(r'([A-Z0-9-]+)=("([^"]*)"|[^,]*)', raw):
        attrs[m.group(1)] = m.group(3) if m.group(3) is not None else m.group(2)
    return attrs


def parse_m3u8(text: str, base_url: str) -> dict[str, Any]:
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    variants: list[dict[str, Any]] = []
    keys: list[dict[str, str]] = []
    init_seg: dict[str, Any] | None = None
    segments: list[dict[str, Any]] = []
    pending_byterange: tuple[int, int | None] | None = None
    last_range_end = 0
    pending_dur = 0.0

    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("#EXT-X-STREAM-INF:"):
            attrs = parse_attr_list(line[len("#EXT-X-STREAM-INF:") :])
            if i + 1 < len(lines) and not lines[i + 1].startswith("#"):
                variants.append({"attrs": attrs, "url": urllib.parse.urljoin(base_url, lines[i + 1])})
                i += 1
        elif line.startswith("#EXT-X-MEDIA:"):
            attrs = parse_attr_list(line[len("#EXT-X-MEDIA:") :])
            if attrs.get("TYPE") == "AUDIO" and "URI" in attrs:
                variants.append({"attrs": attrs, "url": urllib.parse.urljoin(base_url, attrs["URI"])})
        elif line.startswith("#EXT-X-KEY:"):
            keys.append(parse_attr_list(line[len("#EXT-X-KEY:") :]))
        elif line.startswith("#EXT-X-MAP:"):
            attrs = parse_attr_list(line[len("#EXT-X-MAP:") :])
            br = None
            if "BYTERANGE" in attrs:
                br = _parse_byterange(attrs["BYTERANGE"], 0)
            init_seg = {"url": urllib.parse.urljoin(base_url, attrs["URI"]), "range": br}
        elif line.startswith("#EXT-X-BYTERANGE:"):
            pending_byterange = _parse_byterange(line[len("#EXT-X-BYTERANGE:") :], last_range_end)
            if pending_byterange:
                last_range_end = pending_byterange[1] + 1
        elif line.startswith("#EXTINF:"):
            m = re.match(r"#EXTINF:([0-9.]+)", line)
            pending_dur = float(m.group(1)) if m else 0.0
        elif not line.startswith("#"):
            segments.append(
                {
                    "url": urllib.parse.urljoin(base_url, line),
                    "range": pending_byterange,
                    "dur": pending_dur,
                }
            )
            pending_byterange = None
            pending_dur = 0.0
        i += 1

    return {
        "is_master": bool(variants) and not bool(segments),
        "variants": variants,
        "keys": keys,
        "init": init_seg,
        "segments": segments,
    }


def _parse_byterange(spec: str, prev_end: int) -> tuple[int, int]:
    if "@" in spec:
        length_s, offset_s = spec.split("@", 1)
        length, offset = int(length_s), int(offset_s)
    else:
        length, offset = int(spec), prev_end
    return (offset, offset + length - 1)


# ---------------------------------------------------------------------------
# Minimal ISO-BMFF (fMP4) parser + clear remuxer (CBCS / SAMPLE-AES)
# ---------------------------------------------------------------------------

CONTAINER_BOXES = {b"moov", b"trak", b"mdia", b"minf", b"stbl", b"edts", b"moof", b"traf", b"mvex", b"sinf", b"schi"}


def iter_boxes(buf: bytes, start: int = 0, end: int | None = None):
    if end is None:
        end = len(buf)
    pos = start
    while pos + 8 <= end:
        size, btype = struct.unpack_from(">I4s", buf, pos)
        hdr = 8
        if size == 1:
            if pos + 16 > end:
                break
            size = struct.unpack_from(">Q", buf, pos + 8)[0]
            hdr = 16
        elif size == 0:
            size = end - pos
        if size < hdr or pos + size > end:
            break
        yield btype, pos, pos + hdr, pos + size
        pos += size


def _audio_sample_entry_header_len(buf: bytes, ds: int, pe: int) -> int:
    # AudioSampleEntry: 6 reserved + 2 data_ref_idx + 2 version + ...
    # v0 = 28 bytes, v1 = 44 bytes (+16), v2 = 64 bytes (+36).
    if ds + 10 > pe:
        return 28
    ver = struct.unpack_from(">H", buf, ds + 8)[0]
    if ver == 1:
        return 44
    if ver == 2:
        return 64
    return 28


PIFF_SENC_UUID = bytes.fromhex("a2394f525a9b4f14a2446c427c648df4")


def dump_box_tree(buf: bytes, s: int = 0, e: int | None = None, depth: int = 0, out: list[str] | None = None) -> list[str]:
    if out is None:
        out = []
    if e is None:
        e = len(buf)
    for btype, p, ds, pe in iter_boxes(buf, s, e):
        name = btype.decode("latin1", "replace")
        size = pe - p
        extra = ""
        if btype in (b"schm", b"frma", b"tenc", b"iviv", b"priv", b"saiz", b"saio", b"senc", b"trun", b"tfhd"):
            sample_hex = buf[ds : min(pe, ds + 40)].hex()
            extra = f" hex={sample_hex}"
        elif btype == b"uuid" and ds + 16 <= pe:
            extra = f" uuid={buf[ds:ds+16].hex()} hex={buf[ds+16:min(pe, ds+48)].hex()}"
        out.append(f"{'  ' * depth}{name} ({size}B){extra}")
        if btype in CONTAINER_BOXES:
            dump_box_tree(buf, ds, pe, depth + 1, out)
        elif btype == b"stsd" and ds + 8 <= pe:
            dump_box_tree(buf, ds + 8, pe, depth + 1, out)
        elif btype in (b"enca", b"mp4a", b"alac", b"ec-3", b"ac-3", b"fLaC"):
            hlen = _audio_sample_entry_header_len(buf, ds, pe)
            if ds + hlen <= pe:
                dump_box_tree(buf, ds + hlen, pe, depth + 1, out)
    return out


def parse_init_segment(init_bytes: bytes) -> dict[str, Any]:
    info: dict[str, Any] = {
        "orig_format": None,
        "scheme_type": None,
        "default_iv_size": 0,
        "default_constant_iv": b"",
        "default_crypt_blocks": 0,
        "default_skip_blocks": 0,
        "default_sample_size": 0,
        "default_sample_duration": 0,
    }

    def walk(s: int, e: int) -> None:
        for btype, _p, ds, pe in iter_boxes(init_bytes, s, e):
            if btype in CONTAINER_BOXES:
                walk(ds, pe)
            elif btype == b"stsd":
                if ds + 8 <= pe:
                    walk_sample_entries(ds + 8, pe)
            elif btype == b"trex":
                if ds + 24 <= pe:
                    _, _tid, _ddi, def_dur, def_sz, _df = struct.unpack_from(">IIIIII", init_bytes, ds)
                    info["default_sample_duration"] = def_dur
                    info["default_sample_size"] = def_sz
            elif btype == b"frma":
                if ds + 4 <= pe:
                    info["orig_format"] = init_bytes[ds : ds + 4]
            elif btype == b"schm":
                if ds + 8 <= pe:
                    info["scheme_type"] = init_bytes[ds + 4 : ds + 8]
            elif btype == b"iviv":
                if pe - ds in (8, 16):
                    info["default_constant_iv"] = init_bytes[ds:pe]
            elif btype == b"tenc":
                if ds + 24 <= pe:
                    ver = init_bytes[ds]
                    crypt_skip = init_bytes[ds + 5]
                    if ver >= 1:
                        info["default_crypt_blocks"] = (crypt_skip >> 4) & 0xF
                        info["default_skip_blocks"] = crypt_skip & 0xF
                    per_sample_iv_size = init_bytes[ds + 7]
                    info["default_iv_size"] = per_sample_iv_size
                    if per_sample_iv_size == 0 and ds + 25 <= pe:
                        civ_len = init_bytes[ds + 24]
                        info["default_constant_iv"] = init_bytes[ds + 25 : ds + 25 + civ_len]

    def walk_sample_entries(s: int, e: int) -> None:
        for btype, _p, ds, pe in iter_boxes(init_bytes, s, e):
            if btype in (b"enca", b"mp4a", b"alac", b"ec-3", b"ac-3", b"fLaC"):
                hlen = _audio_sample_entry_header_len(init_bytes, ds, pe)
                if ds + hlen <= pe:
                    walk(ds + hlen, pe)

    walk(0, len(init_bytes))
    return info


def parse_media_segment(seg_bytes: bytes, init_info: dict[str, Any]) -> dict[str, Any]:
    """Parse one fMP4 media segment (moof + mdat) into sample slices & per-sample IVs."""
    moof_start = moof_end = 0
    mdat_data_start = mdat_end = 0
    for btype, p, ds, pe in iter_boxes(seg_bytes):
        if btype == b"moof" and moof_end == 0:
            moof_start, moof_end = p, pe
        elif btype == b"mdat" and mdat_end == 0:
            mdat_data_start, mdat_end = ds, pe
    if moof_end == 0 or mdat_end == 0:
        raise RuntimeError("media segment missing moof or mdat")

    default_sample_size = init_info.get("default_sample_size", 0)
    data_offset = None
    sample_sizes: list[int] = []
    senc_ivs: list[bytes] = []
    senc_subsamples: list[list[tuple[int, int]]] = []
    saiz_default_size = 0
    saiz_sizes: list[int] = []
    saio_offsets: list[int] = []
    senc_box_raw: tuple[int, int] | None = None

    def parse_senc_payload(s_start: int, s_end: int) -> None:
        vf, count = struct.unpack_from(">II", seg_bytes, s_start)
        flags = vf & 0xFFFFFF
        use_subsamples = bool(flags & 0x02)
        iv_sz = init_info.get("default_iv_size", 0)
        rem = s_end - (s_start + 8)
        if iv_sz == 0 and count > 0:
            if not use_subsamples and rem == count * 16:
                iv_sz = 16
            elif not use_subsamples and rem == count * 8:
                iv_sz = 8
            elif saiz_default_size in (8, 16) and not use_subsamples:
                iv_sz = saiz_default_size
            elif use_subsamples and saiz_sizes and len(saiz_sizes) == count:
                # Infer IV size from first sample's auxiliary info length - subsample table
                pass
        off = s_start + 8
        for _ in range(count):
            iv = seg_bytes[off : off + iv_sz] if iv_sz else init_info.get("default_constant_iv", b"")
            off += iv_sz
            senc_ivs.append(iv)
            subs: list[tuple[int, int]] = []
            if use_subsamples and off + 2 <= s_end:
                sub_cnt = struct.unpack_from(">H", seg_bytes, off)[0]
                off += 2
                for _j in range(sub_cnt):
                    clr, enc = struct.unpack_from(">HI", seg_bytes, off)
                    off += 6
                    subs.append((clr, enc))
            senc_subsamples.append(subs)

    def walk_moof(s: int, e: int) -> None:
        nonlocal default_sample_size, data_offset, saiz_default_size, senc_box_raw
        for btype, _p, ds, pe in iter_boxes(seg_bytes, s, e):
            if btype in CONTAINER_BOXES:
                walk_moof(ds, pe)
            elif btype == b"tfhd":
                vf = struct.unpack_from(">I", seg_bytes, ds)[0]
                flags = vf & 0xFFFFFF
                off = ds + 8  # skip vf + track_ID
                if flags & 0x000001:
                    off += 8  # base_data_offset
                if flags & 0x000002:
                    off += 4  # sample_description_index
                if flags & 0x000008:
                    off += 4  # default_sample_duration
                if flags & 0x000010 and off + 4 <= pe:
                    default_sample_size = struct.unpack_from(">I", seg_bytes, off)[0]
            elif btype == b"saiz":
                vf = struct.unpack_from(">I", seg_bytes, ds)[0]
                flags = vf & 0xFFFFFF
                off = ds + 4
                if flags & 1:
                    off += 8  # aux_info_type + aux_info_type_parameter
                if off + 5 <= pe:
                    saiz_default_size = seg_bytes[off]
                    scount = struct.unpack_from(">I", seg_bytes, off + 1)[0]
                    off += 5
                    if saiz_default_size == 0 and off + scount <= pe:
                        saiz_sizes.extend(seg_bytes[off : off + scount])
            elif btype == b"saio":
                vf = struct.unpack_from(">I", seg_bytes, ds)[0]
                ver = (vf >> 24) & 0xFF
                flags = vf & 0xFFFFFF
                off = ds + 4
                if flags & 1:
                    off += 8
                if off + 4 <= pe:
                    ecnt = struct.unpack_from(">I", seg_bytes, off)[0]
                    off += 4
                    for _ in range(ecnt):
                        if ver == 0 and off + 4 <= pe:
                            saio_offsets.append(struct.unpack_from(">I", seg_bytes, off)[0])
                            off += 4
                        elif ver == 1 and off + 8 <= pe:
                            saio_offsets.append(struct.unpack_from(">Q", seg_bytes, off)[0])
                            off += 8
            elif btype == b"trun":
                vf, count = struct.unpack_from(">II", seg_bytes, ds)
                flags = vf & 0xFFFFFF
                off = ds + 8
                if flags & 0x000001:
                    data_offset = struct.unpack_from(">i", seg_bytes, off)[0]
                    off += 4
                if flags & 0x000004:
                    off += 4  # first_sample_flags
                for _ in range(count):
                    if flags & 0x000100:
                        off += 4  # duration
                    if flags & 0x000200:
                        sz = struct.unpack_from(">I", seg_bytes, off)[0]
                        off += 4
                    else:
                        sz = default_sample_size
                    if flags & 0x000400:
                        off += 4  # sample_flags
                    if flags & 0x000800:
                        off += 4  # cts_offset
                    sample_sizes.append(sz)
            elif btype == b"senc":
                senc_box_raw = (ds, pe)
            elif btype == b"uuid" and ds + 16 <= pe and seg_bytes[ds : ds + 16] == PIFF_SENC_UUID:
                senc_box_raw = (ds + 16, pe)

    walk_moof(moof_start + 8, moof_end)
    if senc_box_raw is not None:
        parse_senc_payload(senc_box_raw[0], senc_box_raw[1])
    elif saio_offsets and (saiz_default_size in (8, 16) or saiz_sizes):
        # Auxiliary sample info referenced by saio + saiz without an explicit senc box
        cur_aux = moof_start + saio_offsets[0]
        for idx in range(len(sample_sizes)):
            asz = saiz_default_size if saiz_default_size else (saiz_sizes[idx] if idx < len(saiz_sizes) else 0)
            if asz >= 8 and cur_aux + asz <= len(seg_bytes):
                senc_ivs.append(seg_bytes[cur_aux : cur_aux + min(16, asz)])
                senc_subsamples.append([])
                cur_aux += asz
    base_off = (moof_start + data_offset) if data_offset is not None else mdat_data_start
    samples: list[dict[str, Any]] = []
    cur = base_off
    const_iv = init_info.get("default_constant_iv", b"")
    for idx, sz in enumerate(sample_sizes):
        iv = senc_ivs[idx] if idx < len(senc_ivs) else const_iv
        subs = senc_subsamples[idx] if idx < len(senc_subsamples) else []
        samples.append(
            {
                "offset": cur,
                "size": sz,
                "iv": iv,
                "subsamples": subs,
                "data": seg_bytes[cur : cur + sz],
            }
        )
        cur += sz

    return {
        "moof_start": moof_start,
        "moof_end": moof_end,
        "mdat_data_start": mdat_data_start,
        "mdat_end": mdat_end,
        "samples": samples,
    }


def _pack_box(btype: bytes, payload: bytes) -> bytes:
    return struct.pack(">I4s", 8 + len(payload), btype) + payload


def rewrite_init_clear(init_bytes: bytes, orig_format: bytes) -> bytes:
    """Rewrite init segment: change enca -> orig_format (mp4a/alac) and strip sinf/pssh."""
    def rebuild(s: int, e: int) -> bytes:
        out = bytearray()
        for btype, p, ds, pe in iter_boxes(init_bytes, s, e):
            if btype in (b"sinf", b"pssh"):
                continue
            if btype in CONTAINER_BOXES:
                out.extend(_pack_box(btype, rebuild(ds, pe)))
            elif btype == b"stsd":
                hdr = init_bytes[ds : ds + 8]
                out.extend(_pack_box(btype, hdr + rebuild_stsd_entries(ds + 8, pe)))
            else:
                out.extend(init_bytes[p:pe])
        return bytes(out)

    def rebuild_stsd_entries(s: int, e: int) -> bytes:
        out = bytearray()
        for btype, p, ds, pe in iter_boxes(init_bytes, s, e):
            if btype == b"enca":
                hlen = _audio_sample_entry_header_len(init_bytes, ds, pe)
                if ds + hlen <= pe:
                    audio_hdr = init_bytes[ds : ds + hlen]
                    children = rebuild(ds + hlen, pe)
                    out.extend(_pack_box(orig_format, audio_hdr + children))
                else:
                    out.extend(init_bytes[p:pe])
            else:
                out.extend(init_bytes[p:pe])
        return bytes(out)

    return rebuild(0, len(init_bytes))


def rewrite_media_segment_clear(seg_bytes: bytes, parsed: dict[str, Any], clear_samples: list[bytes]) -> bytes:
    """Replace encrypted sample bytes in mdat and strip senc/saiz/saio from moof (updating trun data_offset)."""
    # First build a copy of seg_bytes with decrypted mdat payload
    mdat_payload = bytearray(seg_bytes[parsed["mdat_data_start"] : parsed["mdat_end"]])
    for samp, clr in zip(parsed["samples"], clear_samples):
        if len(clr) != samp["size"]:
            raise RuntimeError(f"sample size mismatch: {len(clr)} vs {samp['size']}")
        rel = samp["offset"] - parsed["mdat_data_start"]
        mdat_payload[rel : rel + len(clr)] = clr
    new_mdat = _pack_box(b"mdat", bytes(mdat_payload))

    # Rebuild moof without senc/saiz/saio/pssh, then adjust trun data_offset by delta_moof_size
    old_moof_len = parsed["moof_end"] - parsed["moof_start"]

    def rebuild_moof(s: int, e: int, delta: int) -> bytes:
        out = bytearray()
        for btype, p, ds, pe in iter_boxes(seg_bytes, s, e):
            if btype in (b"senc", b"saiz", b"saio", b"pssh"):
                continue
            if btype in CONTAINER_BOXES:
                out.extend(_pack_box(btype, rebuild_moof(ds, pe, delta)))
            elif btype == b"trun" and delta != 0:
                payload = bytearray(seg_bytes[ds:pe])
                vf = struct.unpack_from(">I", payload, 0)[0]
                if vf & 0x000001:
                    old_off = struct.unpack_from(">i", payload, 8)[0]
                    struct.pack_into(">i", payload, 8, old_off + delta)
                out.extend(_pack_box(btype, bytes(payload)))
            else:
                out.extend(seg_bytes[p:pe])
        return bytes(out)

    draft_moof = _pack_box(b"moof", rebuild_moof(parsed["moof_start"] + 8, parsed["moof_end"], 0))
    delta = len(draft_moof) - old_moof_len
    final_moof = _pack_box(b"moof", rebuild_moof(parsed["moof_start"] + 8, parsed["moof_end"], delta))
    return final_moof + new_mdat


# ---------------------------------------------------------------------------
# Apple Music webPlayback & FairPlay KSM HTTP helpers
# ---------------------------------------------------------------------------

def _curl_request(
    url: str,
    method: str = "GET",
    headers: dict[str, str] | None = None,
    body: bytes | None = None,
    timeout: int = 15,
) -> bytes:
    """Fallback HTTP client via /usr/bin/curl passing headers on stdin (-K -) so secrets never enter argv."""
    cfg_lines = [
        f'url = "{url}"',
        f'request = "{method}"',
    ]
    for k, v in (headers or {}).items():
        safe_v = v.replace("\\", "\\\\").replace('"', '\\"')
        cfg_lines.append(f'header = "{k}: {safe_v}"')
    cmd = [
        "/usr/bin/curl",
        "-sS",
        "-L",
        "--compressed",
        "--max-time",
        str(timeout),
        "--connect-timeout",
        "8",
        "-w",
        "\n%{http_code}",
        "-K",
        "-",
    ]
    with tempfile.TemporaryDirectory() as td:
        body_path = None
        if body is not None:
            body_path = Path(td) / "body.bin"
            body_path.write_bytes(body)
            cfg_lines.append(f'data-binary = "@{body_path}"')
        res = subprocess.run(
            cmd,
            input=("\n".join(cfg_lines) + "\n").encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    if res.returncode != 0:
        raise RuntimeError(f"curl failed ({res.returncode}): {res.stderr.decode('utf-8', 'ignore').strip()[:200]}")
    raw, _, code_b = res.stdout.rpartition(b"\n")
    code = int(code_b.decode("ascii", "ignore") or "0")
    if code >= 400:
        raise RuntimeError(f"HTTP {code} from {urllib.parse.urlparse(url).path}: {raw.decode('utf-8', 'ignore')[:300]}")
    return raw


def _maybe_gunzip(raw: bytes, content_encoding: str = "") -> bytes:
    if ("gzip" in content_encoding.lower() or raw[:2] == b"\x1f\x8b") and len(raw) >= 2:
        try:
            return gzip.decompress(raw)
        except Exception:
            return raw
    return raw


def http_get(url: str, headers: dict[str, str] | None = None, byte_range: tuple[int, int] | None = None) -> bytes:
    hdrs = dict(headers or {})
    if byte_range is not None:
        hdrs["Range"] = f"bytes={byte_range[0]}-{byte_range[1]}"
    else:
        hdrs.setdefault("Accept-Encoding", "gzip")
    req = urllib.request.Request(url, headers=hdrs, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            raw = resp.read()
            return _maybe_gunzip(raw, resp.headers.get("Content-Encoding", ""))
    except Exception as e:
        if isinstance(e, urllib.error.HTTPError):
            raise
        return _curl_request(url, method="GET", headers=hdrs, timeout=15)


def http_post_json(url: str, payload: dict[str, Any], headers: dict[str, str]) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8")
    hdrs = {"Content-Type": "application/json", "Accept": "application/json", "Accept-Encoding": "gzip", **headers}
    req = urllib.request.Request(url, data=data, headers=hdrs, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = _maybe_gunzip(resp.read(), resp.headers.get("Content-Encoding", ""))
            return json.loads(raw.decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = _maybe_gunzip(e.read(), e.headers.get("Content-Encoding", "")).decode("utf-8", "ignore")[:300]
        raise RuntimeError(f"HTTP {e.code} from {urllib.parse.urlparse(url).path}: {body}") from e
    except Exception:
        raw = _curl_request(url, method="POST", headers=hdrs, body=data, timeout=15)
        return json.loads(raw.decode("utf-8"))


def _jwt_valid(tok: str) -> bool:
    parts = tok.split(".")
    if len(parts) != 3:
        return False
    try:
        pad = "=" * ((4 - len(parts[1]) % 4) % 4)
        pl = json.loads(base64.urlsafe_b64decode(parts[1] + pad))
        exp = pl.get("exp")
        return isinstance(exp, (int, float)) and exp > (time.time() + 3600)
    except Exception:
        return False


def fetch_public_developer_token() -> str:
    env_tok = os.environ.get("APPLE_MUSIC_DEV_TOKEN", "").strip()
    if env_tok:
        return env_tok
    cache_path = Path("/tmp/gate0_apple_dev_jwt.txt")
    if cache_path.is_file():
        cached = cache_path.read_text("utf-8", "ignore").strip()
        if _jwt_valid(cached):
            print("  using cached public developer JWT (/tmp/gate0_apple_dev_jwt.txt)", flush=True)
            return cached
    ua = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15"}
    print("  GET https://music.apple.com/ ...", flush=True)
    html = http_get("https://music.apple.com/", ua).decode("utf-8", "ignore")
    raw_scripts = re.findall(r'<script[^>]+src="([^"]+\.js)"', html, re.IGNORECASE)
    scripts = sorted(raw_scripts, key=lambda s: (0 if "index" in s else 1))
    re_jwt = re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}")
    for src in scripts[:6]:
        url = urllib.parse.urljoin("https://music.apple.com/", src)
        print(f"  GET {src} ...", flush=True)
        try:
            js = http_get(url, ua).decode("utf-8", "ignore")
        except Exception:
            continue
        for m in re_jwt.finditer(js):
            if _jwt_valid(m.group(0)):
                try:
                    cache_path.write_text(m.group(0), encoding="utf-8")
                except Exception:
                    pass
                return m.group(0)
    raise RuntimeError("could not extract valid public developer JWT from music.apple.com JS")


# ---------------------------------------------------------------------------
# Verification helpers
# ---------------------------------------------------------------------------

def verify_clear_m4a_with_afconvert(m4a_path: Path, wav_path: Path) -> dict[str, Any]:
    afinfo_out = subprocess.check_output(["afinfo", str(m4a_path)], text=True, stderr=subprocess.STDOUT)
    subprocess.run(
        ["afconvert", "-f", "WAVE", "-d", "LEI16", str(m4a_path), str(wav_path)],
        check=True,
        capture_output=True,
        text=True,
    )
    with wave.open(str(wav_path), "rb") as wf:
        ch = wf.getnchannels()
        sr = wf.getframerate()
        nf = wf.getnframes()
        raw = wf.readframes(nf)
    samples = struct.unpack(f"<{len(raw) // 2}h", raw)
    peak = max((abs(s) for s in samples), default=0)
    rms = math.sqrt(sum(s * s for s in samples) / max(1, len(samples)))
    return {
        "channels": ch,
        "sample_rate": sr,
        "frames": nf,
        "duration_sec": round(nf / max(1, sr), 3),
        "peak_i16": peak,
        "rms_i16": round(rms, 1),
        "afinfo_summary": " | ".join(l.strip() for l in afinfo_out.splitlines() if any(k in l for k in ["Data format:", "estimated duration:", "audio bytes"])),
    }


def start_helper(base: Path, lib_path: Path, use_asan: bool) -> tuple[subprocess.Popen[str], Path]:
    staged = base / "helper-staged"
    cmd = [sys.executable, str(HELPER_DIR / "build.py"), str(staged), "host"]
    if use_asan:
        cmd.append("--asan")
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    sock_path = base / "corefp.sock"
    adi_root = base / "adi"
    proc = subprocess.Popen(
        [
            str(staged / "bin/unixnu-corefp-helper"),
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
    deadline = time.monotonic() + 8.0
    while not sock_path.exists():
        if proc.poll() is not None:
            raise RuntimeError(f"helper exited early ({proc.returncode}): {proc.stderr.read()}")
        if time.monotonic() > deadline:
            proc.terminate()
            raise TimeoutError("timed out waiting for unixnu-corefp-helper socket")
        time.sleep(0.02)
    return proc, sock_path


# ---------------------------------------------------------------------------
# Offline self-test
# ---------------------------------------------------------------------------

def run_self_test(lib_path: Path) -> int:
    # 1. Test m3u8 parser
    sample_m3u8 = """#EXTM3U
#EXT-X-VERSION:7
#EXT-X-TARGETDURATION:6
#EXT-X-KEY:METHOD=SAMPLE-AES,URI="skd://itunes.apple.com/P000000001/s1/e1",KEYFORMAT="com.apple.streamingkeydelivery",KEYFORMATVERSIONS="1"
#EXT-X-MAP:URI="init.mp4",BYTERANGE="512@0"
#EXTINF:4.0,
#EXT-X-BYTERANGE:1024@512
seg1.m4s
"""
    parsed_m = parse_m3u8(sample_m3u8, "https://example.com/audio/prog.m3u8")
    assert not parsed_m["is_master"]
    assert parsed_m["keys"][0]["URI"] == "skd://itunes.apple.com/P000000001/s1/e1"
    assert parsed_m["init"]["range"] == (0, 511)
    assert parsed_m["segments"][0]["range"] == (512, 1535)

    # 2. Test fMP4 init/media parser + clear remuxer on synthetic CBCS boxes
    tenc_payload = bytes([1, 0, 0, 0, 0, 0x00, 1, 0]) + (b"\xAA" * 16) + bytes([16]) + (b"\x11" * 16)
    sinf_box = _pack_box(
        b"sinf",
        _pack_box(b"frma", b"mp4a")
        + _pack_box(b"schm", b"\x00\x00\x00\x00cbcs\x00\x01\x00\x00")
        + _pack_box(b"schi", _pack_box(b"tenc", tenc_payload)),
    )
    esds_box = _pack_box(b"esds", b"\x00" * 16)
    enca_box = _pack_box(b"enca", (b"\x00" * 28) + esds_box + sinf_box)
    stsd_box = _pack_box(b"stsd", struct.pack(">II", 0, 1) + enca_box)
    init_bytes = _pack_box(b"ftyp", b"M4A \x00\x00\x00\x00M4A ") + _pack_box(b"moov", _pack_box(b"trak", _pack_box(b"mdia", _pack_box(b"minf", _pack_box(b"stbl", stsd_box)))))
    init_info = parse_init_segment(init_bytes)
    assert init_info["orig_format"] == b"mp4a"
    assert init_info["scheme_type"] == b"cbcs"
    assert init_info["default_constant_iv"] == b"\x11" * 16

    clear_init = rewrite_init_clear(init_bytes, b"mp4a")
    assert b"enca" not in clear_init and b"sinf" not in clear_init and b"mp4a" in clear_init

    s1, s2 = b"CIPHER_SAMPLE_01", b"CIPHER_SAMPLE_02"
    senc_box = _pack_box(b"senc", struct.pack(">II", 0, 2))
    # Build trun with data_offset + sample_size flags (0x000201)
    trun_placeholder = _pack_box(b"trun", struct.pack(">IIiII", 0x000201, 2, 0, len(s1), len(s2)))
    traf_box = _pack_box(b"traf", trun_placeholder + senc_box)
    moof_len = 8 + len(traf_box)
    trun_real = _pack_box(b"trun", struct.pack(">IIiII", 0x000201, 2, moof_len + 8, len(s1), len(s2)))
    seg_bytes = _pack_box(b"moof", _pack_box(b"traf", trun_real + senc_box)) + _pack_box(b"mdat", s1 + s2)
    seg_parsed = parse_media_segment(seg_bytes, init_info)
    assert [x["data"] for x in seg_parsed["samples"]] == [s1, s2]
    assert [x["iv"] for x in seg_parsed["samples"]] == [b"\x11" * 16, b"\x11" * 16]

    c1, c2 = b"CLEAR__SAMPLE_01", b"CLEAR__SAMPLE_02"
    clear_seg = rewrite_media_segment_clear(seg_bytes, seg_parsed, [c1, c2])
    assert b"senc" not in clear_seg
    seg_parsed2 = parse_media_segment(clear_seg, init_info)
    assert [x["data"] for x in seg_parsed2["samples"]] == [c1, c2]

    # 3. Test live helper startup + SPC v2 generation if local CoreFP blobs & cert exist
    if lib_path.is_file():
        with tempfile.TemporaryDirectory() as td:
            proc, sock = start_helper(Path(td), lib_path, use_asan=True)
            try:
                cli = CoreFPClient(sock)
                st, _, body = cli.call(OP_STATUS)
                assert st == ST_OK
                st_obj = json.loads(body.decode("utf-8"))
                assert st_obj["apple_modules"]["kd_fps_decrypt"] is True
                st_ck, _, ck_body = cli.call(OP_KD_CAN_PROCESS_CKC)
                assert st_ck == ST_OK and struct.unpack("<i", ck_body)[0] == 0
                cert_cache = Path("/tmp/skdtool_2021_certbundle.bin")
                if cert_cache.is_file():
                    cert = cert_cache.read_bytes()
                    st_m, mid_sid, mid_val = cli.kd_gen_movie_id(cert, [1])
                    assert st_m == ST_OK and mid_sid > 0 and mid_val != 0
                    st_s, ex_sid, spc = cli.kd_gen_spc(mid_sid, b"", b"skd://itunes.apple.com/P000000001/s1/e1")
                    assert st_s == ST_OK and ex_sid > 0 and len(spc) > 304
                    ver = struct.unpack_from(">I", spc, 0)[0]
                    tllv_len = struct.unpack_from(">I", spc, 300)[0]
                    assert ver == 2 and 304 + tllv_len == len(spc)
                    cli.call(OP_KD_DESTROY_EXCHANGE, session_id=ex_sid)
                    cli.call(OP_KD_DESTROY_MOVIE_ID, session_id=mid_sid)
            finally:
                proc.terminate()
                proc.communicate(timeout=10)
            assert proc.returncode == 0
    print("PASS: gate0-music-fairplay-smoke --self-test")
    return 0


# ---------------------------------------------------------------------------
# Live Apple Music KSM smoke test (Gate 0)
# ---------------------------------------------------------------------------

def run_live_smoke(args: argparse.Namespace) -> int:
    user_token = os.environ.get("APPLE_MUSIC_USER_TOKEN", "").strip()
    if "%" in user_token:
        user_token = urllib.parse.unquote(user_token)
    if not user_token:
        print("ERROR: set APPLE_MUSIC_USER_TOKEN in environment (never passed on argv or logged).", file=sys.stderr)
        return 2
    if not args.lib.is_file():
        print(f"ERROR: CoreFP library not found at {args.lib}", file=sys.stderr)
        return 2

    print("[1/6] Fetching public Apple Music developer token...", flush=True)
    dev_token = args.dev_token.strip() if args.dev_token else fetch_public_developer_token()
    auth_headers = {
        "Authorization": f"Bearer {dev_token}",
        "X-Apple-Music-User-Token": user_token,
        "Origin": "https://music.apple.com",
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15",
    }

    print(f"[2/6] Requesting webPlayback for adamId={args.adam_id}...", flush=True)
    wp = http_post_json(
        "https://play.music.apple.com/WebObjects/MZPlay.woa/wa/webPlayback",
        {"salableAdamId": str(args.adam_id)},
        auth_headers,
    )
    songs = wp.get("songList") or []
    if not songs:
        wp = http_post_json(
            "https://play.music.apple.com/WebObjects/MZPlay.woa/wa/webPlayback",
            {"subscriptionAdamId": str(args.adam_id)},
            auth_headers,
        )
        songs = wp.get("songList") or []
    if not songs:
        print(f"ERROR: webPlayback returned no songList (failureType={wp.get('failureType')})", file=sys.stderr)
        return 1
    song = songs[0]
    assets = song.get("assets") or []
    flavors = [a.get("flavor") for a in assets]
    print(f"  songId={song.get('songId')} assets={len(assets)} flavors={flavors} has_hls_playlist={bool(song.get('hls-playlist-url'))}")

    chosen = None
    prefer = args.flavor.lower()
    if prefer and prefer != "auto":
        for a in assets:
            fl = str(a.get("flavor", "")).lower()
            if prefer in fl and a.get("URL"):
                chosen = a
                break
    if not chosen:
        # Prefer FairPlay CBCS assets (cbcp*) highest bitrate, or alac if present
        cbcp_assets = []
        for a in assets:
            fl = str(a.get("flavor", ""))
            if not a.get("URL"):
                continue
            if "alac" in fl.lower():
                cbcp_assets.append((99999, a))
            else:
                m_br = re.search(r"cbcp(\d+)", fl, re.IGNORECASE)
                if m_br:
                    cbcp_assets.append((int(m_br.group(1)), a))
        if cbcp_assets:
            cbcp_assets.sort(key=lambda x: x[0], reverse=True)
            chosen = cbcp_assets[0][1]
    if not chosen and song.get("hls-playlist-url"):
        chosen = {"flavor": "hls-playlist-url", "URL": song["hls-playlist-url"]}
    if not chosen:
        for a in assets:
            if a.get("URL"):
                chosen = a
                break
    if not chosen:
        print("ERROR: no playable asset URL in webPlayback response", file=sys.stderr)
        return 1
    print(f"  chosen flavor={chosen.get('flavor')} host={urllib.parse.urlparse(chosen['URL']).netloc}")

    cert_url = args.cert_url or song.get("hls-key-cert-url") or DEFAULT_FPS_CERT_URL
    ksm_url = args.ksm_url or song.get("hls-key-server-url") or "https://play.itunes.apple.com/WebObjects/MZPlay.woa/wa/acquireWebPlaybackLicense"
    print(f"  cert_url={cert_url}")
    print(f"  ksm_url={ksm_url}")

    cert_sep = "&" if "?" in cert_url else "?"
    cert_bytes = http_get(f"{cert_url}{cert_sep}t={int(time.time() * 1000)}")
    # Handle base64-encoded cert JSON or raw DER
    if cert_bytes.startswith(b"{"):
        j = json.loads(cert_bytes.decode("utf-8"))
        cert_bytes = base64.b64decode(j.get("cert", ""))
    if cert_bytes.startswith(b"<?xml"):
        raise RuntimeError(f"cert_url returned XML instead of DER certificate: {cert_bytes[:120]!r}")
    print(f"  cert_len={len(cert_bytes)} sha1={hashlib.sha1(cert_bytes).hexdigest()[:16]}...")

    print("[3/6] Fetching HLS playlist & init + first media segment...")
    m3u8_url = args.m3u8_url or chosen["URL"]
    m3u8_text = http_get(m3u8_url).decode("utf-8", "ignore")
    parsed_m = parse_m3u8(m3u8_text, m3u8_url)
    if parsed_m["is_master"]:
        chosen_var = parsed_m["variants"][0]
        for v in parsed_m["variants"]:
            codecs = v["attrs"].get("CODECS", "").lower()
            if prefer == "alac" and "alac" in codecs:
                chosen_var = v
                break
        print(f"  master -> media variant attrs={chosen_var['attrs']}")
        m3u8_url = chosen_var["url"]
        m3u8_text = http_get(m3u8_url).decode("utf-8", "ignore")
        parsed_m = parse_m3u8(m3u8_text, m3u8_url)

    fps_key = None
    for k in parsed_m["keys"]:
        if "streamingkeydelivery" in k.get("KEYFORMAT", "").lower() or k.get("URI", "").startswith("skd://"):
            fps_key = k
            break
    if not fps_key:
        print(f"ERROR: no FairPlay skd:// key found in m3u8 keys={parsed_m['keys']}", file=sys.stderr)
        return 1
    skd_uri = fps_key["URI"]
    hls_iv = b""
    if "IV" in fps_key:
        iv_hex = fps_key["IV"].lower().removeprefix("0x")
        if len(iv_hex) == 32:
            hls_iv = bytes.fromhex(iv_hex)
    print(f"  FPS key METHOD={fps_key.get('METHOD')} KEYFORMAT={fps_key.get('KEYFORMAT')} URI={skd_uri} has_hls_iv={bool(hls_iv)}")

    init_bytes = http_get(parsed_m["init"]["url"], byte_range=parsed_m["init"]["range"]) if parsed_m["init"] else b""
    seg0 = parsed_m["segments"][0]
    seg0_bytes = http_get(seg0["url"], byte_range=seg0["range"])
    init_info = parse_init_segment(init_bytes)
    if not init_info["default_constant_iv"] and hls_iv:
        init_info["default_constant_iv"] = hls_iv
    seg_parsed = parse_media_segment(seg0_bytes, init_info)
    moof_count = sum(1 for bt, _, _, _ in iter_boxes(seg0_bytes) if bt == b"moof")
    non_empty_ivs = sum(1 for s in seg_parsed["samples"] if s["iv"])
    print(
        f"  init={len(init_bytes)} B (orig={init_info['orig_format']} scheme={init_info['scheme_type']} "
        f"iv_sz={init_info['default_iv_size']} const_iv={len(init_info['default_constant_iv'])}B "
        f"pattern={init_info['default_crypt_blocks']}:{init_info['default_skip_blocks']}) "
        f"seg0={len(seg0_bytes)} B moofs={moof_count} samples={len(seg_parsed['samples'])} ivs_found={non_empty_ivs}",
        flush=True,
    )
    print("  init boxes:", " | ".join(dump_box_tree(init_bytes)), flush=True)
    print("  moof boxes:", " | ".join(dump_box_tree(seg0_bytes, seg_parsed["moof_start"], seg_parsed["moof_end"])), flush=True)

    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        print("[4/6] Starting unixnu-corefp-helper and generating FPS v2 SPC...")
        proc, sock = start_helper(base, args.lib, use_asan=not args.no_asan)
        try:
            cli = CoreFPClient(sock)
            st_m, mid_sid, mid_val = cli.kd_gen_movie_id(cert_bytes, [1])
            if st_m != ST_OK:
                print(f"ERROR: KD_GEN_MOVIE_ID failed st={st_m} rc={mid_val}", file=sys.stderr)
                return 1
            print(f"  KD_GEN_MOVIE_ID OK: sid={mid_sid} movie_id={mid_val:#x}")

            # Try asset ID formats: full skd:// URI first, then base64-decoded URI tail, then UTF-8 tail
            asset_candidates = [
                ("skd_uri_utf8", skd_uri.encode("utf-8")),
            ]
            tail = skd_uri.split("://", 1)[-1]
            try:
                dec_tail = base64.b64decode(tail)
                if dec_tail:
                    asset_candidates.append(("skd_tail_b64", dec_tail))
            except Exception:
                pass
            asset_candidates.append(("skd_tail_utf8", tail.encode("utf-8")))

            ckc_bytes = b""
            ex_sid_ok = 0
            for label, asset_id_bytes in asset_candidates:
                st_s, ex_sid, spc = cli.kd_gen_spc(mid_sid, b"", asset_id_bytes)
                if st_s != ST_OK:
                    rc = struct.unpack("<i", spc)[0] if len(spc) == 4 else st_s
                    print(f"  KD_GEN_SPC [{label}] failed rc={rc}")
                    continue
                print(f"  KD_GEN_SPC [{label}] OK: spc_len={len(spc)} ver={struct.unpack_from('>I', spc, 0)[0]}")
                print("[5/6] Exchanging SPC -> CKC with Apple KSM...")
                spc_b64 = base64.b64encode(spc).decode("ascii")
                req_variants = [
                    (
                        "web_fps",
                        {
                            "challenge": spc_b64,
                            "key-system": "com.apple.fps",
                            "uri": skd_uri,
                            "adamId": str(song.get("songId") or args.adam_id),
                            "isLibrary": False,
                            "user-initiated": True,
                        },
                    ),
                    (
                        "streaming_request",
                        {
                            "streaming-request": {
                                "version": 1,
                                "streaming-keys": [
                                    {
                                        "id": 0,
                                        "challenge": spc_b64,
                                        "uri": skd_uri,
                                        "key-system": "com.apple.fps",
                                        "lease-action": "start",
                                    }
                                ],
                            }
                        },
                    ),
                ]
                for rname, req_body in req_variants:
                    try:
                        ksm_resp = http_post_json(ksm_url, req_body, auth_headers)
                    except RuntimeError as e:
                        print(f"  KSM [{label}/{rname}] HTTP error: {e}")
                        continue
                    item = (
                        ((ksm_resp.get("streaming-response") or {}).get("streaming-keys") or [None])[0]
                        or ((ksm_resp.get("fairplay-streaming-response") or {}).get("streaming-keys") or [None])[0]
                        or (ksm_resp.get("license-responses") or [None])[0]
                        or ksm_resp
                    )
                    lic_b64 = (item or {}).get("license") or (item or {}).get("ckc")
                    status_val = (item or {}).get("status")
                    err_code = (item or {}).get("errorCode")
                    print(f"  KSM [{label}/{rname}] status={status_val} errorCode={err_code} has_license={bool(lic_b64)} keys={sorted((item or {}).keys())}")
                    if lic_b64 and (status_val in (None, 0)):
                        ckc_bytes = base64.b64decode(lic_b64)
                        ex_sid_ok = ex_sid
                        break
                if ckc_bytes:
                    break
                cli.call(OP_KD_DESTROY_EXCHANGE, session_id=ex_sid)

            if not ckc_bytes:
                print("ERROR: Apple KSM did not return a valid CKC", file=sys.stderr)
                return 1

            st_c, dec_sid, ckc_err = cli.kd_process_ckc(ex_sid_ok, ckc_bytes)
            if st_c != ST_OK:
                rc = struct.unpack("<i", ckc_err)[0] if len(ckc_err) == 4 else st_c
                print(f"ERROR: KD_PROCESS_CKC failed st={st_c} rc={rc}", file=sys.stderr)
                return 1
            print(f"  KD_PROCESS_CKC OK! ckc_len={len(ckc_bytes)} decrypt_sid={dec_sid}")

            print("[6/6] Decrypting fMP4 samples via KD_DECRYPT_BATCH and verifying PCM via afconvert...", flush=True)
            raw_samples = [s["data"] for s in seg_parsed["samples"]]
            # Print non-sensitive container/header diagnostics (esds + first few sample headers)
            for btype, _p, ds, pe in iter_boxes(init_bytes):
                if btype == b"moov":
                    idx_esds = init_bytes.find(b"esds", ds, pe)
                    if idx_esds >= 4:
                        esds_sz = struct.unpack_from(">I", init_bytes, idx_esds - 4)[0]
                        print(f"  esds ({esds_sz}B): {init_bytes[idx_esds + 4 : idx_esds - 4 + esds_sz].hex()}", flush=True)
            for si in range(min(10, len(raw_samples))):
                if si < 3 or len(raw_samples[si]) > 32:
                    print(f"  raw sample[{si}] len={len(raw_samples[si])} hex[:24]={raw_samples[si][:24].hex()}", flush=True)
                    if si >= 3:
                        break

            # Quick single-sample flags bit probe (powers of 2 + small ints)
            accepted_flags: list[int] = []
            probe_s = raw_samples[0]
            for fcand in [0, 1, 2, 3, 4, 5, 6, 7, 8, 16, 32, 64, 128, 256, 512, 1024]:
                st_p, body_p = cli.kd_decrypt_sample(dec_sid, fcand, probe_s)
                if st_p == ST_OK:
                    accepted_flags.append(fcand)
                else:
                    rc_p = struct.unpack("<i", body_p)[0] if len(body_p) == 4 else st_p
                    if rc_p != -42650:
                        print(f"  probe flags={fcand}: rc={rc_p}", flush=True)
            print(f"  accepted flags on sample[0]: {accepted_flags}", flush=True)

            # Check whether src[0..15] is ignored clear leader or used as IV for src[16..]
            if 1 in accepted_flags:
                st_a, out_a = cli.kd_decrypt_sample(dec_sid, 1, (b"\x00" * 16) + probe_s)
                st_b, out_b = cli.kd_decrypt_sample(dec_sid, 1, (b"\xff" * 16) + probe_s)
                if st_a == ST_OK and st_b == ST_OK:
                    da, db = out_a[16:32], out_b[16:32]
                    xor_ab = bytes(x ^ y for x, y in zip(da, db))
                    print(f"  prepend16 probe: out(00)[16:32]={da.hex()} out(ff)[16:32]={db.hex()} xor={xor_ab.hex()}", flush=True)

            total_sample_bytes = sum(len(d) for d in raw_samples)
            chosen_mode: str | None = None
            clear_samples: list[bytes] = []

            # Candidate modes for each accepted flag:
            # 1) direct: pass sample directly (16B clear leader handled by KD)
            # 2) prepend16_zero: prepend 16 zero bytes so KD decrypts from byte 0 of sample (CKC IV)
            # 3) concat_direct / concat_prepend16: decrypt entire mdat as one buffer
            mode_specs: list[tuple[str, int, str]] = []
            for f in (accepted_flags or [1]):
                mode_specs.append((f"f{f}_direct", f, "direct"))
                mode_specs.append((f"f{f}_prepend16", f, "prepend16"))
                mode_specs.append((f"f{f}_concat_direct", f, "concat_direct"))
                mode_specs.append((f"f{f}_concat_prepend16", f, "concat_prepend16"))

            clear_init = rewrite_init_clear(init_bytes, init_info["orig_format"] or b"mp4a")
            for mname, flags, kind in mode_specs:
                t0 = time.monotonic()
                if kind == "direct":
                    st_b, dec_list, err_b = cli.kd_decrypt_batch(dec_sid, flags, raw_samples)
                elif kind == "prepend16":
                    # Only prepend16 for samples >= 16 bytes (samples < 16 bytes cannot hold a full AES block)
                    padded = [((b"\x00" * 16) + s) if len(s) >= 16 else s for s in raw_samples]
                    st_b, dec_padded, err_b = cli.kd_decrypt_batch(dec_sid, flags, padded)
                    dec_list = [d[16:] if len(s) >= 16 else d for d, s in zip(dec_padded, raw_samples)] if st_b == ST_OK else []
                elif kind == "concat_direct":
                    blob = b"".join(raw_samples)
                    st_b, dec_blob = cli.kd_decrypt_sample(dec_sid, flags, blob)
                    err_b = dec_blob
                    dec_list = []
                    if st_b == ST_OK:
                        off = 0
                        for s in raw_samples:
                            dec_list.append(dec_blob[off : off + len(s)])
                            off += len(s)
                else:  # concat_prepend16
                    blob = (b"\x00" * 16) + b"".join(raw_samples)
                    st_b, dec_blob = cli.kd_decrypt_sample(dec_sid, flags, blob)
                    err_b = dec_blob
                    dec_list = []
                    if st_b == ST_OK:
                        dec_blob = dec_blob[16:]
                        off = 0
                        for s in raw_samples:
                            dec_list.append(dec_blob[off : off + len(s)])
                            off += len(s)
                dt_ms = (time.monotonic() - t0) * 1000.0
                if st_b != ST_OK:
                    rc = struct.unpack("<i", err_b[:4])[0] if len(err_b) >= 4 else st_b
                    print(f"  [{mname}] decrypt failed rc={rc}", flush=True)
                    continue
                mbps = (total_sample_bytes / (1024 * 1024)) / max(dt_ms / 1000.0, 1e-6)
                clear_seg = rewrite_media_segment_clear(seg0_bytes, seg_parsed, dec_list)
                m4a_path = base / f"gate0_{mname}.m4a"
                wav_path = base / f"gate0_{mname}.wav"
                m4a_path.write_bytes(clear_init + clear_seg)
                first_big = next((i for i, s in enumerate(dec_list) if i > 0 and len(s) > 32), 0)
                try:
                    stats = verify_clear_m4a_with_afconvert(m4a_path, wav_path)
                    print(
                        f"  [{mname}] ({dt_ms:.1f} ms, {mbps:.1f} MiB/s) s0[:16]={dec_list[0][:16].hex()} "
                        f"s{first_big}[:16]={dec_list[first_big][:16].hex()} decoded PCM: {stats}",
                        flush=True,
                    )
                    if stats["frames"] > 0 and stats["peak_i16"] > 0:
                        chosen_mode = mname
                        clear_samples = dec_list
                        if args.save_preview:
                            Path(args.save_preview).write_bytes(clear_init + clear_seg)
                            print(f"  Saved preview .m4a to {args.save_preview}", flush=True)
                        break
                except subprocess.CalledProcessError as ce:
                    af_out = ""
                    try:
                        af_out = subprocess.check_output(["afinfo", str(m4a_path)], text=True, stderr=subprocess.STDOUT)
                        af_out = " | ".join(l.strip() for l in af_out.splitlines() if "Data format:" in l or "estimated duration:" in l)
                    except Exception:
                        pass
                    print(
                        f"  [{mname}] ({dt_ms:.1f} ms) s0[:16]={dec_list[0][:16].hex()} s{first_big}[:16]={dec_list[first_big][:16].hex()} "
                        f"afinfo=[{af_out}] afconvert failed: {ce.stderr.strip()[:120]}",
                        flush=True,
                    )

            cli.call(OP_KD_DESTROY_DECRYPT, session_id=dec_sid)
            cli.call(OP_KD_DESTROY_EXCHANGE, session_id=ex_sid_ok)
            cli.call(OP_KD_DESTROY_MOVIE_ID, session_id=mid_sid)

            if chosen_mode is None or not clear_samples:
                print("FAIL: could not decode valid non-silent PCM with any mode", file=sys.stderr)
                return 1
            print(f"PASS: Gate 0 END-TO-END FairPlay Streaming decryption SUCCEEDED (mode={chosen_mode}, samples={len(clear_samples)})!")
            return 0
        finally:
            proc.terminate()
            _out, err = proc.communicate(timeout=10)
            if proc.returncode != 0:
                print(f"WARNING: helper exited with rc={proc.returncode}\n{err[:600]}", file=sys.stderr)


def main() -> int:
    ap = argparse.ArgumentParser(description="Gate 0 Apple Music Phase B FairPlay Streaming smoke test")
    ap.add_argument("--self-test", action="store_true", help="Run offline hermetic self-test")
    ap.add_argument("--adam-id", default="1440857786", help="Apple Music catalog track adamId for live test")
    ap.add_argument("--flavor", default="auto", help="Preferred asset flavor substring (default: auto -> alac/cbcp)")
    ap.add_argument("--dev-token", default="", help="Optional Apple Music developer JWT override")
    ap.add_argument("--m3u8-url", default="", help="Optional direct HLS m3u8 URL override")
    ap.add_argument("--cert-url", default="", help="Optional FairPlay cert URL override")
    ap.add_argument("--ksm-url", default="", help="Optional FairPlay KSM URL override")
    ap.add_argument("--lib", type=Path, default=DEFAULT_COREFP_LIB, help="Path to libCoreFP.so")
    ap.add_argument("--no-asan", action="store_true", help="Disable ASan on helper during live test")
    ap.add_argument("--save-preview", default="", help="Optional disposable /tmp/*.m4a output path")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test(args.lib)
    return run_live_smoke(args)


if __name__ == "__main__":
    raise SystemExit(main())
