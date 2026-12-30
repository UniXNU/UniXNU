#!/usr/bin/env python3
"""Function constant values for which iOS ships compiled pipelines.

Camera bundles carry a Metal binary archive per GPU next to default.metallib (binaryArchive.g18p for the A19 Pro of V57AP).
QuartzCore keeps its archive as a second architecture of default.metallib, RenderBox and CoreImage in *archive*.metallib files.
For each specialized function an archive keeps a FlatBuffer with the identifier AIRC:

    root          field 2: function
    function      field 0: name, field 2: vector of constants
    constant      field 0: index (uint16), field 1: MTLDataType (uint8), field 2: offset to the value

These are the pipelines the bundles create at run time, so nm_air_precompile compiles the same specializations.
"""

from __future__ import annotations

import argparse
import itertools
import json
import struct
import sys
from pathlib import Path

ARCHIVE = 'binaryArchive.g18p'

# The compositor's shaders exist for full (cpf) and half (cph) precision colour. The archive for the A19 Pro has the former; this device runs
# the latter, and its constants differ from the archive's in the ones that describe the display. Recorded on the device (24A446, 136 shaders):
# 5 is always 1, 34 and 38 are always 0, 39 takes both values.
_DEVICE_SHADERS = {'fixed_frag_lph_cpf': 'fixed_frag_lph_cph', 'backdrop_capture_compute_tile_lph': 'backdrop_capture_compute_tile_lph'}
_DEVICE_CONSTANTS = {5: (1,), 34: (0,), 38: (0,), 39: (0, 1)}


def _device_variants(name, constants):
    """The function and constants this device uses for a pipeline of the archive."""
    if name not in _DEVICE_SHADERS:
        return
    fixed = [(index, _DEVICE_CONSTANTS[index]) for index, _, _ in constants if index in _DEVICE_CONSTANTS]
    for values in itertools.product(*(choices for _, choices in fixed)):
        chosen = {index: value for (index, _), value in zip(fixed, values)}
        yield _DEVICE_SHADERS[name], tuple(
            (index, air_type, chosen[index].to_bytes(len(value), 'little') if index in chosen else value)
            for index, air_type, value in constants)


# First MTLDataType of each family (1 to 4 components follow): NM_AIR_FC_* base type, bytes per component.
_TYPES = {
    3: (8, 4), 16: (9, 2), 29: (6, 4), 33: (7, 4), 37: (4, 2), 41: (5, 2), 45: (2, 1), 49: (3, 1), 53: (1, 1),
    81: (10, 8), 85: (11, 8), 121: (12, 2),
}


def _air_type(data_type: int) -> tuple[int, int]:
    """NM_AIR_FC_MAKE_TYPE value and size in bytes of a MTLDataType."""
    for first, (base, size) in _TYPES.items():
        if first <= data_type < first + 4:
            components = data_type - first + 1
            return base | (components << 8 if components > 1 else 0), components * size
    raise ValueError(f'function constant with MTLDataType {data_type}')


def _u16(d: bytes, at: int) -> int:
    return struct.unpack_from('<H', d, at)[0]


def _u32(d: bytes, at: int) -> int:
    return struct.unpack_from('<I', d, at)[0]


def _field(d: bytes, table: int, index: int) -> int:
    """Position of a table field, 0 when it has its default."""
    vtable = table - struct.unpack_from('<i', d, table)[0]
    if 4 + 2 * index >= _u16(d, vtable):
        return 0
    offset = _u16(d, vtable + 4 + 2 * index)
    return table + offset if offset else 0


def _deref(d: bytes, at: int) -> int:
    return at + _u32(d, at)


def specializations(archive: bytes):
    """Yield (function name, ((index, NM_AIR_FC type, value), ...)) sorted by index, without duplicates."""
    seen = set()
    at = archive.find(b'AIRC')
    while at >= 0:
        root = at - 4 + _u32(archive, at - 4)
        function = _deref(archive, _field(archive, root, 2))
        name_at = _deref(archive, _field(archive, function, 0))
        name = archive[name_at + 4:name_at + 4 + _u32(archive, name_at)].decode()
        constants = []
        list_field = _field(archive, function, 2)
        if list_field:
            vector = _deref(archive, list_field)
            for i in range(_u32(archive, vector)):
                constant = _deref(archive, vector + 4 + 4 * i)
                index_at, type_at, value_at = (_field(archive, constant, k) for k in range(3))
                air_type, size = _air_type(archive[type_at] if type_at else 0)
                value = _deref(archive, value_at)
                constants.append((_u16(archive, index_at) if index_at else 0, air_type, archive[value:value + size]))
        entry = (name, tuple(sorted(constants)))
        if constants and entry not in seen:
            seen.add(entry)
            yield entry
        at = archive.find(b'AIRC', at + 4)


def archives(directory: Path):
    """The files of a framework or bundle directory that hold compiled pipelines."""
    for path in sorted(directory.iterdir()):
        if path.name == ARCHIVE or path.suffix == '.metallib' and path.is_file():
            data = path.read_bytes()
            if b'AIRC' in data:
                yield data


def manifest(archives_and_libraries):
    """nm_air_precompile --fc-manifest lines for pairs of (archive bytes, SHA-256 digests of the AIR libraries beside it)."""
    lines = []
    for archive, digests in archives_and_libraries:
        for name, constants in specializations(archive):
            for fn, fcs in {(name, constants), *_device_variants(name, constants)}:
                for digest in digests:
                    lines.append(json.dumps({
                        'metallib_sha256': digest,
                        'fn': fn,
                        'fcs': [[index, air_type, value.hex()] for index, air_type, value in fcs],
                    }, separators=(',', ':')))
    lines = sorted(set(lines))
    return lines


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('archive', type=Path, nargs='+')
    args = parser.parse_args()
    for path in args.archive:
        entries = list(specializations(path.read_bytes()))
        print(f'{path}: {len(entries)} specializations of {len({name for name, _ in entries})} functions')
    return 0


if __name__ == '__main__':
    sys.exit(main())
