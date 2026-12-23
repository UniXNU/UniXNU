"""Android boot image: gzip(BootShim + UEFI FD) with the device tree appended, plus an optional ramdisk.

Inputs are a Mu-Silicium checkout (BootShim sources, Resources/Configs/<device>.toml, mkbootimg.py),
the built firmware volume and a compiled device tree. The image is meant for "fastboot boot" only.
The result is verified by unpacking it again; the output is deterministic.
"""
import gzip
import hashlib
import json
import shutil
import struct
import tempfile
import zlib
from pathlib import Path

from . import boot_template
from .config import load_toml
from . import ramdisk as ramdisk_codec
from .util import Error, log, run, sha256_file, tool

DEFAULTS = {'header_version': 0, 'base': 0, 'kernel_offset': 0x8000, 'tags_offset': 0x1e00000, 'pagesize': 4096}
MKBOOTIMG_FLAGS = ('base', 'kernel_offset', 'tags_offset', 'pagesize', 'header_version', 'os_version',
                   'os_patch_level', 'ramdisk_offset', 'second_offset', 'cmdline')


def compile_shim(uefi, base, size, requires_header, scratch):
    clang, objcopy, nm = tool('clang'), tool('llvm-objcopy', 'brew install llvm'), tool('llvm-nm', 'brew install llvm')
    source = uefi / 'BootShim/BootShim.S'
    if not source.is_file():
        raise Error(f'{source} missing: --uefi must be a Mu-Silicium checkout')
    obj = scratch / 'shim.o'
    run([clang, '--target=aarch64-none-elf', '-c', f'-DFD_BASE={base}', f'-DFD_SIZE={size}',
         f'-DREQUIRES_KERNEL_HEADER={int(requires_header)}', source, '-o', obj], capture=True)
    run([objcopy, '-O', 'binary', obj, scratch / 'shim.bin'], capture=True)
    shim = (scratch / 'shim.bin').read_bytes()
    symbols = run([nm, '-n', obj], capture=True)
    offset = next((int(line.split()[0], 16) for line in symbols.splitlines() if line.endswith(' _Payload')), None)
    if offset != len(shim):
        raise Error('a literal pool or padding separates the _Payload label from the appended firmware volume')
    if requires_header and (shim[56:60] != b'ARM\x64' or struct.unpack_from('<QQ', shim, 8) != (base, len(shim) + size)):
        raise Error('the ARM64 image header does not describe the shim plus the firmware volume')
    return shim


def patch_dtb(dtb, nodes, scratch):
    """Add device-tree nodes the stock bootloader expects (board.toml [[bootimg.dtb_node]])."""
    if not nodes:
        return dtb
    fdtput, fdtget = tool('fdtput', 'brew install dtc'), tool('fdtget', 'brew install dtc')
    work = scratch / 'device.dtb'
    work.write_bytes(dtb)
    for node in nodes:
        run([fdtput, '-c', work, node['path']], capture=True)
        for prop in node.get('props', []):
            values = prop['value'] if isinstance(prop['value'], list) else [prop['value']]
            run([fdtput, '-t', prop.get('type', 's'), work, node['path'], prop['name'], *[str(v) for v in values]], capture=True)
            got = run([fdtget, '-t', prop.get('type', 's'), work, node['path'], prop['name']], capture=True).split()
            kind = prop.get('type', 's')
            if kind in ('x', 'i', 'u') and [int(v, 16 if kind == 'x' else 10) for v in got] != [int(str(v), 0) for v in values]:
                raise Error(f'dtb node {node["path"]} property {prop["name"]} did not round-trip')
    return work.read_bytes()


def settings(ctx, uefi):
    fw = ctx.board.get('firmware', {})
    config = load_toml(uefi / 'Resources/Configs' / f'{fw["config"]}.toml') if fw.get('config') else {}
    values = dict(DEFAULTS)
    values.update(config.get('boot_image', {}))
    values.update(ctx.board.get('bootimg', {}).get('image', {}))
    fd = config.get('uefi_fd', {})
    return values, fd.get('base'), fd.get('size'), config.get('boot_shim', {}).get('requires_kernel_header', True), config


def build(ctx, uefi, fd, dtb, ramdisk=None, output=None):
    log('bootimg')
    image, base, size, requires_header, config = settings(ctx, uefi)
    template = ctx.board.get('bootimg', {}).get('template')
    append_dtb = bool(image.get('append_dtb', True))
    mkbootimg = uefi / 'Resources/Scripts/mkbootimg.py'
    if not mkbootimg.is_file():
        raise Error(f'{mkbootimg} missing: --uefi must be a Mu-Silicium checkout')
    if not fd or not Path(fd).is_file():
        raise Error(f'firmware volume not found: {fd}; run ./unixnu build firmware --uefi {uefi}')
    # A qualified template or append_dtb=false image does not require an appended device tree.
    if not template and append_dtb and (not dtb or not Path(dtb).is_file()):
        raise Error(f'device tree (--dtb) not found: {dtb}')
    firmware = Path(fd).read_bytes()
    if base is None or size is None:
        raise Error('the Mu-Silicium device config has no [uefi_fd] base and size')
    if len(firmware) != size:
        raise Error(f'firmware volume is {len(firmware):#x} bytes, the device config says {size:#x}')
    out = Path(output) if output else ctx.work / 'boot/boot.img'
    out.parent.mkdir(parents=True, exist_ok=True)
    compatibility = {}
    with tempfile.TemporaryDirectory(prefix='unixnu-bootimg-') as scratch_name:
        scratch = Path(scratch_name)
        if template:
            shim, firmware, tree, template_image, compatibility = boot_template.prepare(ctx, template, firmware)
            image.update(template_image)
            log('bootimg: using qualified firmware transport with the current DarwinBoot loader')
        else:
            shim = compile_shim(uefi, base, size, requires_header, scratch)
            if append_dtb:
                tree = patch_dtb(Path(dtb).read_bytes(), ctx.board.get('bootimg', {}).get('dtb_node', []), scratch)
                if tree[:4] != b'\xd0\x0d\xfe\xed' or struct.unpack_from('>I', tree, 4)[0] != len(tree):
                    raise Error('invalid compiled device tree')
            else:
                tree = b''
        combined = shim + firmware
        decoded_size = Path(ramdisk).stat().st_size if ramdisk else 0
        if ramdisk:
            ramdisk_path = Path(ramdisk)
            if not ramdisk_path.is_file():
                raise Error(f'ramdisk not found: {ramdisk_path}')
        else:
            ramdisk_path = scratch / 'ramdisk'
            ramdisk_path.write_bytes(b'')
        encoding = image.get('ramdisk_compression', 'none')
        if encoding == 'uefi-chunks' and decoded_size:
            packed_ramdisk = scratch / 'ramdisk.packed'
            ramdisk_codec.encode(ramdisk_path, packed_ramdisk, uefi, ctx.tree if hasattr(ctx, 'tree') else ctx.work)
            ramdisk_path = packed_ramdisk
        elif encoding not in ('none', 'uefi-chunks'):
            raise Error(f'unsupported ramdisk_compression: {encoding}')
        maximum = image.get('ramdisk_max_bytes')
        if maximum and ramdisk_path.stat().st_size > maximum:
            raise Error(f'encoded ramdisk exceeds the board limit of {maximum} bytes')
        # Optional v4 embedded UNXNFAT1 transport: append the packed payload directly
        # after BootShim + FD, update ARM64 image_size so ABL copies the full span,
        # and leave the Android boot v4 ramdisk slot empty.
        embedded = bool(image.get('embed_ramdisk_in_kernel'))
        if embedded and ramdisk_path.stat().st_size:
            if image.get('header_version', 0) < 3:
                raise Error('embed_ramdisk_in_kernel requires boot header_version >= 3')
            payload_bytes = ramdisk_path.read_bytes()
            if payload_bytes[:8] != b'UNXNFAT1':
                raise Error('embed_ramdisk_in_kernel requires a UNXNFAT1 packed ramdisk')
            pad = (-len(payload_bytes)) & 0xfff
            if pad:
                payload_bytes += b'\x00' * pad
            combined_buf = bytearray(combined + payload_bytes)
            if len(combined_buf) >= 60 and combined_buf[56:60] == b'ARM\x64':
                struct.pack_into('<Q', combined_buf, 0x10, len(combined_buf))
            combined = bytes(combined_buf)
            ramdisk_path = scratch / 'empty-ramdisk'
            ramdisk_path.write_bytes(b'')
        # [bootimg.image] kernel_compression selects the kernel encoding. The
        # default keeps the gzip convention; "none" writes the uncompressed
        # BootShim and firmware blob, which is useful when a vendor ABL is
        # suspected of mishandling the compressed stream.
        compression = str(image.get('kernel_compression', 'gzip')).lower()
        if compression not in ('gzip', 'none'):
            raise Error(f'unsupported kernel_compression: {compression}')
        kernel = (gzip.compress(combined, mtime=0) if compression == 'gzip' else combined) + tree
        kernel_path = scratch / (('Image.gz-dtb' if compression == 'gzip' else 'Image-dtb'))
        kernel_path.write_bytes(kernel)
        candidate = scratch / 'boot.img'
        command = ['python3', mkbootimg, '--kernel', kernel_path, '--ramdisk', ramdisk_path, '-o', candidate]
        flags = ('header_version', 'os_version', 'os_patch_level', 'cmdline') if image.get('header_version', 0) >= 3 else MKBOOTIMG_FLAGS
        for key in flags:
            if key in image:
                command += [f'--{key}', str(image[key])]
        run(command, capture=True)
        limit = ctx.board.get('bootimg', {}).get('max_image_bytes')
        if limit is not None and (not isinstance(limit, int) or limit <= 0 or candidate.stat().st_size > limit):
            raise Error(f'boot image is {candidate.stat().st_size} bytes, exceeding the qualified limit {limit}')
        report = verify(candidate, combined, tree, ramdisk_path, image, compression)
        report.update(ramdisk_encoding=encoding, ramdisk_decoded_bytes=decoded_size)
        # Publish only the fully verified image; a failed repack leaves the previous image intact.
        with tempfile.NamedTemporaryFile(prefix='.boot-', dir=out.parent, delete=False) as handle:
            pending = Path(handle.name)
        try:
            shutil.copyfile(candidate, pending)
            pending.replace(out)
        finally:
            pending.unlink(missing_ok=True)
    report.update(image_sha256=sha256_file(out), image_bytes=out.stat().st_size, fd_sha256=sha256_file(fd),
                  dtb_sha256=hashlib.sha256(tree).hexdigest() if tree else None, shim_bytes=len(shim), hardware_tested=False,
                  compatibility=compatibility, selected_fd_sha256=hashlib.sha256(firmware).hexdigest())
    (out.parent / 'boot.json').write_text(json.dumps(report, indent=2) + '\n')
    log(f'bootimg: {out} ({out.stat().st_size} bytes)')
    return out


def verify(path, combined, tree, ramdisk_path, image, compression='gzip'):
    """Unpack the image and compare every part with its input."""
    data = Path(path).read_bytes()
    if data[:8] != b'ANDROID!':
        raise Error('boot image magic missing')
    # header_version sits at offset 40 in both the v0 and the v3/v4 layouts.
    version = struct.unpack_from('<I', data, 40)[0]
    if version != image['header_version']:
        raise Error('boot image header does not match the requested parameters')
    page = image['pagesize']
    if version >= 3:
        # v3/v4 drop the load addresses and the second stage: the kernel follows a
        # header_size-padded header and the ramdisk follows the kernel.
        kernel_size, ramdisk_size, _os_version, header_size = struct.unpack_from('<4I', data, 8)
        kernel_address = tags = 0
        start = page * max(1, -(-header_size // page))
        ramdisk_start = start + page * (-(-kernel_size // page))
    else:
        kernel_size, kernel_address, ramdisk_size, ramdisk_address, second_size, _, tags, header_page, _, encoded_os = struct.unpack_from('<10I', data, 8)
        if second_size or header_page != page:
            raise Error('boot image header does not match the requested parameters')
        if kernel_address != image['base'] + image['kernel_offset'] or tags != image['base'] + image['tags_offset']:
            raise Error('boot image load addresses do not match the requested offsets')
        expected_ramdisk_address = image['base'] + image.get('ramdisk_offset', 0x1000000) if ramdisk_size else 0
        if ramdisk_address != expected_ramdisk_address:
            raise Error('boot image ramdisk address does not match the requested offset')
        if 'encoded_os_version' in image and encoded_os != image['encoded_os_version']:
            raise Error('boot image OS metadata differs from the qualified template')
        start = page
        ramdisk_start = page * (1 + -(-kernel_size // page))
    kernel = data[start:start + kernel_size]
    if compression == 'gzip':
        unpacker = zlib.decompressobj(16 + zlib.MAX_WBITS)
        if unpacker.decompress(kernel) != combined or not unpacker.eof or unpacker.unused_data != tree:
            raise Error('gzip, firmware and appended device tree do not round-trip')
    elif kernel != combined + tree:
        raise Error('firmware and appended device tree do not round-trip')
    if data[ramdisk_start:ramdisk_start + ramdisk_size] != Path(ramdisk_path).read_bytes():
        raise Error('ramdisk bytes differ')
    return {'kernel_sha256': hashlib.sha256(kernel).hexdigest(), 'ramdisk_bytes': ramdisk_size,
            'header_version': version, 'kernel_address': hex(kernel_address), 'tags_address': hex(tags)}
