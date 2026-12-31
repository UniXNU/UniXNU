"""Unit tests for multi-bank DDR handling in scripts/unixnu/devicetree.py."""
from pathlib import Path
import struct
import tempfile
import unittest

from unixnu import devicetree
from unixnu.util import Error


def _build_fdt(root_props, children):
    """Build a minimal v17 flattened device tree binary without requiring dtc."""
    strings = bytearray()
    string_offsets = {}

    def intern(name):
        if name not in string_offsets:
            string_offsets[name] = len(strings)
            strings.extend(name.encode() + b'\0')
        return string_offsets[name]

    struct_block = bytearray()

    def align4(buf):
        while len(buf) % 4:
            buf.append(0)

    def emit_node(name, props, subnodes):
        struct_block.extend(struct.pack('>I', 1))  # FDT_BEGIN_NODE
        struct_block.extend(name.encode() + b'\0')
        align4(struct_block)
        for key, value in props:
            struct_block.extend(struct.pack('>III', 3, len(value), intern(key)))  # FDT_PROP
            struct_block.extend(value)
            align4(struct_block)
        for cname, cprops, csubs in subnodes:
            emit_node(cname, cprops, csubs)
        struct_block.extend(struct.pack('>I', 2))  # FDT_END_NODE

    emit_node('', root_props, children)
    struct_block.extend(struct.pack('>I', 9))  # FDT_END

    header_size = 40
    mem_rsvmap = b'\0' * 16
    off_mem_rsvmap = header_size
    off_dt_struct = off_mem_rsvmap + len(mem_rsvmap)
    off_dt_strings = off_dt_struct + len(struct_block)
    totalsize = off_dt_strings + len(strings)
    header = struct.pack(
        '>10I',
        0xd00dfeed, totalsize, off_dt_struct, off_dt_strings,
        off_mem_rsvmap, 17, 16, 0, len(strings), len(struct_block),
    )
    return header + mem_rsvmap + bytes(struct_block) + bytes(strings)


def _u32(*vals):
    return b''.join(struct.pack('>I', v) for v in vals)


def _u64_pairs(pairs):
    return b''.join(struct.pack('>QQ', a, b) for a, b in pairs)


def _make_dtb(tmp, memory_nodes):
    cpus = (
        'cpus',
        [('#address-cells', _u32(1)), ('#size-cells', _u32(0)), ('timebase-frequency', _u32(19200000))],
        [('cpu@0', [('device_type', b'cpu\0'), ('compatible', b'arm,armv8\0'), ('reg', _u32(0))], [])],
    )
    fdt = _build_fdt(
        [('compatible', b'vendor,board\0'), ('model', b'Test Board\0'), ('#address-cells', _u32(2)), ('#size-cells', _u32(2))],
        [*memory_nodes, cpus],
    )
    path = Path(tmp) / 'board.dtb'
    path.write_bytes(fdt)
    return path


def _chosen_props(adt_blob):
    def read_node(pos):
        np, nc = struct.unpack_from('<II', adt_blob, pos)
        pos += 8
        props = {}
        for _ in range(np):
            name = adt_blob[pos:pos + 32].split(b'\0', 1)[0].decode()
            length = struct.unpack_from('<I', adt_blob, pos + 32)[0] & 0x7fffffff
            pos += 36
            props[name] = adt_blob[pos:pos + length]
            pos += (length + 3) & ~3
        children = {}
        for _ in range(nc):
            cprops, cchildren, pos = read_node(pos)
            cname = cprops['name'].rstrip(b'\0').decode()
            children[cname] = (cprops, cchildren)
        return props, children, pos

    _, root_children, _ = read_node(0)
    return root_children['chosen'][0]


class DevicetreeMemoryBanksTests(unittest.TestCase):
    def test_single_memory_bank(self):
        with tempfile.TemporaryDirectory() as tmp:
            dtb = _make_dtb(tmp, [('memory@80000000', [('device_type', b'memory\0'), ('reg', _u64_pairs([(0x80000000, 0x200000000)]))], [])])
            adt = devicetree.generate(dtb, {'payload': {'dram_size': '0x200000000'}})
            chosen = _chosen_props(adt)
            self.assertEqual(struct.unpack('<Q', chosen['dram-base'])[0], 0x80000000)
            self.assertEqual(struct.unpack('<Q', chosen['dram-size'])[0], 0x200000000)

    def test_multiple_reg_tuples_in_one_memory_node(self):
        with tempfile.TemporaryDirectory() as tmp:
            dtb = _make_dtb(tmp, [('memory@80000000', [
                ('device_type', b'memory\0'),
                ('reg', _u64_pairs([(0x80000000, 0x180000000), (0x880000000, 0x280000000)])),
            ], [])])
            adt = devicetree.generate(dtb, {'payload': {'dram_size': '0x400000000'}})
            chosen = _chosen_props(adt)
            self.assertEqual(struct.unpack('<Q', chosen['dram-base'])[0], 0x80000000)
            self.assertEqual(struct.unpack('<Q', chosen['dram-size'])[0], 0x400000000)

    def test_multiple_memory_nodes_unordered(self):
        with tempfile.TemporaryDirectory() as tmp:
            dtb = _make_dtb(tmp, [
                ('memory@880000000', [('device_type', b'memory\0'), ('reg', _u64_pairs([(0x880000000, 0x200000000)]))], []),
                ('memory@80000000', [('device_type', b'memory\0'), ('reg', _u64_pairs([(0x80000000, 0x100000000)]))], []),
            ])
            adt = devicetree.generate(dtb, {'payload': {'dram_size': '0x300000000'}})
            chosen = _chosen_props(adt)
            self.assertEqual(struct.unpack('<Q', chosen['dram-base'])[0], 0x80000000)
            self.assertEqual(struct.unpack('<Q', chosen['dram-size'])[0], 0x300000000)

    def test_disabled_memory_node_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            dtb = _make_dtb(tmp, [('memory@80000000', [
                ('device_type', b'memory\0'),
                ('status', b'disabled\0'),
                ('reg', _u64_pairs([(0x80000000, 0x100000000)])),
            ], [])])
            with self.assertRaises(Error):
                devicetree.generate(dtb, {})

    def test_dram_size_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            dtb = _make_dtb(tmp, [('memory@80000000', [
                ('device_type', b'memory\0'),
                ('reg', _u64_pairs([(0x80000000, 0x100000000), (0x880000000, 0x100000000)])),
            ], [])])
            with self.assertRaises(Error):
                devicetree.generate(dtb, {'payload': {'dram_size': '0x100000000'}})


if __name__ == '__main__':
    unittest.main()
