#!/usr/bin/env python3
"""Decode one WindowServer phase1.ring into cumulative JSON samples, ordered by sequence."""
import argparse
import json
from pathlib import Path
import re
import sys

SLOT = 4096
SLOTS = 128
WIDTH = {"RT3": 48, "IC3": 48, "TU1": 37, "TU2": 36, "PF1": 12, "VW1": 5}
CAUSES = "HostMemory DmaBuf DmaBufs Dedicated Surface Spilled Linear LinearFeatures Pitch RenderReach Alignment ImageMemory".split()
DIRECTIONS = ("readback_count", "readback_bytes", "upload_count", "upload_bytes")
SUMMARY = """version bound_dispatches address_dispatches rendering_interrupts pass_start pass_home blit
dispatch_hazard upload segment_end other_barriers attachment_loop_reads unslotted_attachment_reads
attachment_read_copies attachment_read_copy_bytes draw_known_plain draw_declared_fetch draw_loop
draw_shadow draw_unresolved encoder_plain encoder_mixed encoder_feedback alloc_owned alloc_owned_ns
alloc_import alloc_import_ns alloc_other alloc_other_ns upload_count upload_bytes readback_count readback_bytes
host_bytes linear_bytes linear_features_bytes pitch_bytes render_reach_bytes alignment_bytes image_memory_bytes other_bytes
host_up_bytes linear_up_bytes linear_features_up_bytes pitch_up_bytes render_reach_up_bytes alignment_up_bytes image_memory_up_bytes""".split()
TURNIP = """version passes gmem tuner_not_run tuner_gmem tuner_sysmem static_feedback dynamic_feedback
non_fb_barrier tile_fit empty_area tess xfb_or_query no_binning force_sysmem_requested
observed_static_alone observed_static_alone_kpx static_and_barrier linear_color_passes ubwc_view_uses
non_ubwc_view_uses kernel_alloc_attempts host_import_attempts host_import_ns pass_stamps early_exit_unassessed
exit_tile exit_empty exit_tess exit_encoder_disable exit_xfb exit_query exit_force_gmem exit_no_binning
exit_transient_gmem exit_force_sysmem exit_autotune""".split()
TURNIP2 = """version pid proc_role tagged_passes untagged_passes initial_passes resumed_passes
plain_total plain_gmem plain_only_static_fb plain_static_and_barrier plain_large_total plain_large_only_static_fb plain_kpx_total plain_kpx_only_static_fb
feedback_total feedback_gmem feedback_only_static_fb feedback_static_and_barrier feedback_large_total feedback_large_only_static_fb feedback_kpx_total feedback_kpx_only_static_fb
unresolved_total unresolved_only_static_fb unresolved_large_total unresolved_kpx_total
empty_total empty_only_static_fb empty_large_total empty_kpx_total
fusible_tagged_passes fusible_tagged_gmem fusible_tagged_only_static_fb
corr_ring_total_written corr_ring_dropped""".split()
PF1 = """version adjacent_render_pairs fusible_pairs fusible_area_kpx fusible_est_saved_bytes
reject_body_unsafe reject_geometry_mismatch reject_attachment_mismatch reject_load_store_action
reject_resolve_or_ineligible broken_by_non_render dontcare_store_attachments""".split()
VIEWS = "encoder_unresolved view_ro view_rw view_unknown fullscreen_bgra_stride".split()


if tuple(map(len, (SUMMARY, TURNIP, TURNIP2, PF1, VIEWS))) != (WIDTH["RT3"], WIDTH["TU1"], WIDTH["TU2"], WIDTH["PF1"], WIDTH["VW1"]) or len(CAUSES)*len(DIRECTIONS) != WIDTH["IC3"]:
    raise ValueError("field names and wire schema disagree")


def checksum(data):
    value = 2166136261
    for byte in data:
        value = ((value ^ byte) * 16777619) & 0xffffffff
    return value


def decode(slot):
    if len(slot) != SLOT:
        raise ValueError("short slot")
    payload = slot.rstrip(b"\0")
    body, footer, empty = payload.rsplit(b"\n", 2)
    body += b"\n"
    end = re.fullmatch(rb"P1E ([0-9a-f]{16}) ([0-9a-f]{8})", footer)
    if empty or not end or checksum(body) != int(end[2], 16):
        raise ValueError("incomplete sample or checksum mismatch")
    head, *pages = body.decode("ascii").splitlines()
    start = re.fullmatch(r"P1B ([0-9a-f]{16}) ([0-9a-f]{16}) ([0-9a-f])", head)
    if not start or start[1].encode() != end[1]:
        raise ValueError("header and footer disagree")
    mask = int(start[3], 16)
    expected = (
        (["RT3", "IC3"] if mask & 1 else [])
        + (["TU1"] if mask & 2 else [])
        + (["TU2"] if mask & 4 else [])
        + (["PF1"] if mask & 8 else [])
        + ["VW1"]
    )
    words = {}
    for tag in expected:
        values = []
        for offset in range(0, WIDTH[tag], 3):
            if not pages:
                raise ValueError("missing page")
            line = pages.pop(0)
            pattern = rf"{tag} {offset:02x} ([0-9a-f]{{16}}) ([0-9a-f]{{16}}) ([0-9a-f]{{16}})"
            page = re.fullmatch(pattern, line)
            if not page:
                raise ValueError("invalid or out-of-order page")
            values.extend(int(x, 16) for x in page.groups())
        if any(values[WIDTH[tag]:]):
            raise ValueError("nonzero padding")
        words[tag] = values[:WIDTH[tag]]
    if (
        pages
        or ("RT3" in words and words["RT3"][0] != 3)
        or ("TU1" in words and words["TU1"][0] != 1)
        or ("TU2" in words and words["TU2"][0] != 2)
        or ("PF1" in words and words["PF1"][0] != 1)
    ):
        raise ValueError("unexpected pages or schema")
    result = dict(sequence=int(start[1], 16), uptime_us=int(start[2], 16), rt_available=bool(mask & 1),
                  turnip_available=bool(mask & 2), tu2_available=bool(mask & 4), pf1_available=bool(mask & 8),
                  views=dict(zip(VIEWS, words["VW1"])))
    if not mask & 1:
        result["views"]["encoder_unresolved"] = None
    if mask & 1:
        result["RT3"] = dict(zip(SUMMARY, words["RT3"]))
        result["imported_copies"] = {cause: dict(zip(DIRECTIONS, words["IC3"][4*i:4*i+4]))
                                      for i, cause in enumerate(CAUSES)}
    if mask & 2:
        result["TU1"] = dict(zip(TURNIP, words["TU1"]))
    if mask & 4:
        result["TU2"] = dict(zip(TURNIP2, words["TU2"]))
    if mask & 8:
        result["PF1"] = dict(zip(PF1, words["PF1"]))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ring", type=Path)
    args = parser.parse_args()
    samples, invalid = [], False
    with args.ring.open("rb") as stream:
        for index in range(SLOTS):
            slot = stream.read(SLOT)
            if not slot:
                break
            if not any(slot):
                continue
            try:
                sample = decode(slot)
                if (sample["sequence"]-1) % SLOTS != index:
                    raise ValueError("sequence does not match slot")
                samples.append(sample)
            except (ValueError, UnicodeError) as exc:
                print(f"slot {index}: {exc}", file=sys.stderr)
                invalid = True
        if stream.read(1):
            parser.error("ring exceeds 128 slots")
    for sample in sorted(samples, key=lambda row: row["sequence"]):
        print(json.dumps(sample, separators=(",", ":")))
    sys.exit(int(invalid or not samples))
