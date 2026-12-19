#!/usr/bin/env python3
"""Host tests for macos-owner-volume-group-vfs.patch (Plan B VFS virtual volume group)."""
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
PROFILE_DIR = ROOT / 'profiles/os/macos-27.3-26C5035r'
SERIES = PROFILE_DIR / 'patches/xnu/series'
PATCH = PROFILE_DIR / 'patches/xnu-12377/macos-owner-volume-group-vfs.patch'


def extract_vfs_subr_section() -> str:
    text = PATCH.read_text()
    start = text.index('diff --git a/bsd/vfs/vfs_subr.c b/bsd/vfs/vfs_subr.c')
    next_idx = text.find('diff --git ', start + 1)
    return text[start:next_idx] if next_idx != -1 else text[start:]


def extract_core_c() -> str:
    """Extract the verbatim pure C core from the vfs_subr.c hunk of the patch."""
    section = extract_vfs_subr_section()
    added = '\n'.join(
        line[1:]
        for line in section.splitlines()
        if line.startswith('+') and not line.startswith('+++')
    )
    begin = added.index('/* NATIVE_VG_VFS_CORE_BEGIN */')
    end_marker = '/* NATIVE_VG_VFS_CORE_END */'
    end = added.index(end_marker, begin) + len(end_marker)
    return added[begin:end] + '\n'


def extract_full_vfs_subr_vg() -> str:
    """Extract the complete VFS VG implementation (core + runtime + sysctl) from vfs_subr.c."""
    section = extract_vfs_subr_section()
    added = '\n'.join(
        line[1:]
        for line in section.splitlines()
        if line.startswith('+') and not line.startswith('+++')
    )
    begin = added.index('/* NATIVE_VG_VFS_CORE_BEGIN */')
    end_marker = 'NULL, 0, sysctl_vfs_owner_vg_vfs, "A", "");'
    end = added.index(end_marker, begin) + len(end_marker)
    return added[begin:end] + '\n'


HOST_C_PREFIX = r'''
#include <assert.h>
#include <errno.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXPATHLEN 1024

struct direntry {
	uint64_t d_ino;
	uint64_t d_seekoff;
	uint16_t d_reclen;
	uint16_t d_namlen;
	uint8_t  d_type;
	char     d_name[MAXPATHLEN];
};
'''


HOST_C_TESTS = r'''
static void
test_encode_idempotency_and_ranges(void)
{
	const uint64_t samples[] = {
		0ULL,
		1ULL,
		2ULL,
		3ULL,
		0x10ULL,
		0x17ULL,
		0x26f3ULL,
		0x4838ULL,
		0x02192487ULL,
		0x7FFFFFFFULL,
		0xFFFFFFFFULL,
		0x0FFFFFFF00000000ULL,
		0x0FFFFFFF00000001ULL,
		0x0FFFFFFF00000002ULL,
		0x0FFFFFFF00000017ULL,
		0x0FFFFFFF00000019ULL,
		0x0FFFFFFF000b512cULL,
		0x0FFFFFFFFFFFFFFFULL,
		0x0FFFFFFE00000000ULL,
		0x0FFFFFFE00000002ULL,
		0x0FFFFFFE00000010ULL,
		0x0FFFFFFEFFFFFFFFULL,
		0x0FFFFFFD00000000ULL,
		0x0FFFFFFD00000002ULL,
		0x0FFFFFFD00000010ULL,
		0x0FFFFFFDFFFFFFFFULL,
		0x0FFFFFFC00000005ULL,
		0x123456789ABCDEF0ULL,
		0x8000000000000001ULL,
		UINT64_MAX,
	};
	const enum native_vg_role roles[] = {
		NATIVE_VG_ROLE_NONE,
		NATIVE_VG_ROLE_SYS_TOP,
		NATIVE_VG_ROLE_SYS_BASE,
		NATIVE_VG_ROLE_DATA,
	};

	for (size_t r = 0; r < sizeof(roles) / sizeof(roles[0]); r++) {
		for (size_t i = 0; i < sizeof(samples) / sizeof(samples[0]); i++) {
			bool a1 = false, a2 = false;
			uint64_t e1 = native_vg_encode_ino_pure(roles[r], samples[i], &a1);
			uint64_t e2 = native_vg_encode_ino_pure(roles[r], e1, &a2);
			assert(e1 == e2);
			assert(a1 == a2);
		}
	}

	/* Spot-check exact Apple Silicon + tablet encoding rules. */
	bool anom = true;
	assert(native_vg_encode_ino_pure(NATIVE_VG_ROLE_SYS_TOP, 0ULL, &anom) == 0ULL && !anom);
	assert(native_vg_encode_ino_pure(NATIVE_VG_ROLE_SYS_TOP, 2ULL, &anom) == 2ULL && !anom);
	assert(native_vg_encode_ino_pure(NATIVE_VG_ROLE_SYS_TOP, 0x10ULL, &anom) == 0x0FFFFFFE00000010ULL && !anom);
	assert(native_vg_encode_ino_pure(NATIVE_VG_ROLE_SYS_TOP, 0xFFFFFFFFULL, &anom) == 0x0FFFFFFEFFFFFFFFULL && !anom);
	assert(native_vg_encode_ino_pure(NATIVE_VG_ROLE_SYS_TOP, 0x0FFFFFFF00000019ULL, &anom) == 0x0FFFFFFF00000019ULL && anom);

	assert(native_vg_encode_ino_pure(NATIVE_VG_ROLE_SYS_BASE, 0ULL, &anom) == 0ULL && !anom);
	assert(native_vg_encode_ino_pure(NATIVE_VG_ROLE_SYS_BASE, 2ULL, &anom) == 2ULL && !anom);
	assert(native_vg_encode_ino_pure(NATIVE_VG_ROLE_SYS_BASE, 0x0FFFFFFF00000019ULL, &anom) == 0x0FFFFFFF00000019ULL && !anom);
	assert(native_vg_encode_ino_pure(NATIVE_VG_ROLE_SYS_BASE, 0x0FFFFFFF000b512cULL, &anom) == 0x0FFFFFFF000b512cULL && !anom);
	assert(native_vg_encode_ino_pure(NATIVE_VG_ROLE_SYS_BASE, 0x10ULL, &anom) == 0x0FFFFFFD00000010ULL && !anom);
	assert(native_vg_encode_ino_pure(NATIVE_VG_ROLE_SYS_BASE, 0xFFFFFFFFULL, &anom) == 0x0FFFFFFDFFFFFFFFULL && !anom);
	assert(native_vg_encode_ino_pure(NATIVE_VG_ROLE_SYS_BASE, NATIVE_VG_DATA_ROOT_INO, &anom) == NATIVE_VG_DATA_ROOT_INO && anom);
	assert(native_vg_encode_ino_pure(NATIVE_VG_ROLE_SYS_BASE, 0x0FFFFFFE00000010ULL, &anom) == 0x0FFFFFFE00000010ULL && anom);

	assert(native_vg_encode_ino_pure(NATIVE_VG_ROLE_DATA, 0ULL, &anom) == 0ULL && !anom);
	assert(native_vg_encode_ino_pure(NATIVE_VG_ROLE_DATA, 2ULL, &anom) == NATIVE_VG_DATA_ROOT_INO && !anom);
	assert(native_vg_encode_ino_pure(NATIVE_VG_ROLE_DATA, NATIVE_VG_DATA_ROOT_INO, &anom) == NATIVE_VG_DATA_ROOT_INO && !anom);
	assert(native_vg_encode_ino_pure(NATIVE_VG_ROLE_DATA, 0x26f3ULL, &anom) == 0x26f3ULL && !anom);
	assert(native_vg_encode_ino_pure(NATIVE_VG_ROLE_DATA, 0xFFFFFFFFULL, &anom) == 0xFFFFFFFFULL && !anom);
	assert(native_vg_encode_ino_pure(NATIVE_VG_ROLE_DATA, 0x0FFFFFFF00000017ULL, &anom) == 0x0FFFFFFF00000017ULL && anom);
	assert(native_vg_encode_ino_pure(NATIVE_VG_ROLE_DATA, 0x0FFFFFFE00000010ULL, &anom) == 0x0FFFFFFE00000010ULL && anom);

	/* Positive int64_t sign invariant across all valid encoded IDs. */
	const uint64_t valid_lows[] = { 1ULL, 2ULL, 3ULL, 0x10ULL, 0x26f3ULL, 0x02192487ULL, 0x7FFFFFFFULL, 0xFFFFFFFFULL };
	for (size_t i = 0; i < sizeof(valid_lows) / sizeof(valid_lows[0]); i++) {
		uint64_t v = valid_lows[i];
		uint64_t et = native_vg_encode_ino_pure(NATIVE_VG_ROLE_SYS_TOP, v, &anom);
		assert(!anom && (int64_t)et > 0);
		uint64_t eb = native_vg_encode_ino_pure(NATIVE_VG_ROLE_SYS_BASE, v, &anom);
		assert(!anom && (int64_t)eb > 0);
		uint64_t ed = native_vg_encode_ino_pure(NATIVE_VG_ROLE_DATA, v, &anom);
		assert(!anom && (int64_t)ed > 0);
		if (v != 2ULL) {
			uint64_t en = native_vg_encode_ino_pure(NATIVE_VG_ROLE_SYS_BASE, NATIVE_VG_SYS_BASE_NATIVE | v, &anom);
			assert(!anom && (int64_t)en > 0);
		}
	}
}

static void
test_bijection_disjointness_and_decode_roundtrip(void)
{
	struct item {
		enum native_vg_role src_role;
		uint64_t raw_ino;
		uint64_t encoded;
		bool expect_root;
		enum native_vg_role expect_target;
	};
	const uint64_t low_ids[] = { 1ULL, 3ULL, 0x10ULL, 0x19ULL, 0x26f3ULL, 0x000b512cULL, 0xFFFFFFFFULL };
	struct item items[64];
	size_t n = 0;

	/* Unified "/" root (ino=2) */
	items[n++] = (struct item){ NATIVE_VG_ROLE_SYS_TOP, 2ULL, native_vg_encode_ino_pure(NATIVE_VG_ROLE_SYS_TOP, 2ULL, NULL), true, NATIVE_VG_ROLE_SYS_TOP };
	/* Data root (ino=2 -> 0x0FFFFFFF00000002) */
	items[n++] = (struct item){ NATIVE_VG_ROLE_DATA, 2ULL, native_vg_encode_ino_pure(NATIVE_VG_ROLE_DATA, 2ULL, NULL), true, NATIVE_VG_ROLE_DATA };

	for (size_t i = 0; i < sizeof(low_ids) / sizeof(low_ids[0]); i++) {
		uint64_t v = low_ids[i];
		items[n++] = (struct item){ NATIVE_VG_ROLE_SYS_TOP, v, native_vg_encode_ino_pure(NATIVE_VG_ROLE_SYS_TOP, v, NULL), false, NATIVE_VG_ROLE_SYS_TOP };
		items[n++] = (struct item){ NATIVE_VG_ROLE_SYS_BASE, NATIVE_VG_SYS_BASE_NATIVE | v, native_vg_encode_ino_pure(NATIVE_VG_ROLE_SYS_BASE, NATIVE_VG_SYS_BASE_NATIVE | v, NULL), false, NATIVE_VG_ROLE_SYS_BASE };
		items[n++] = (struct item){ NATIVE_VG_ROLE_SYS_BASE, v, native_vg_encode_ino_pure(NATIVE_VG_ROLE_SYS_BASE, v, NULL), false, NATIVE_VG_ROLE_SYS_BASE };
		items[n++] = (struct item){ NATIVE_VG_ROLE_DATA, v, native_vg_encode_ino_pure(NATIVE_VG_ROLE_DATA, v, NULL), false, NATIVE_VG_ROLE_DATA };
	}

	/* Pairwise disjoint encoded IDs across all mounts and domains. */
	for (size_t i = 0; i < n; i++) {
		for (size_t j = i + 1; j < n; j++) {
			assert(items[i].encoded != items[j].encoded);
		}
	}

	/* Round-trip decode from all 3 lookup roles (realfsid = 0). */
	const enum native_vg_role lookup_roles[] = {
		NATIVE_VG_ROLE_SYS_TOP,
		NATIVE_VG_ROLE_SYS_BASE,
		NATIVE_VG_ROLE_DATA,
	};
	for (size_t l = 0; l < 3; l++) {
		enum native_vg_role lr = lookup_roles[l];
		for (size_t i = 0; i < n; i++) {
			enum native_vg_role target = NATIVE_VG_ROLE_NONE;
			uint64_t raw = 0;
			bool use_root = false;
			int err = native_vg_decode_route(lr, items[i].encoded, 0, &target, &raw, &use_root);
			if (items[i].encoded == NATIVE_VG_DATA_ROOT_INO && lr != NATIVE_VG_ROLE_DATA) {
				assert(err == ENOENT);
			} else {
				assert(err == 0);
				assert(target == items[i].expect_target);
				assert(raw == items[i].raw_ino);
				assert(use_root == items[i].expect_root);
			}
		}
	}

	/* realfsid != 0 (FSOPT_ISREALFSID) on objid=2 keeps lookup_role's own root. */
	for (size_t l = 0; l < 3; l++) {
		enum native_vg_role target = NATIVE_VG_ROLE_NONE;
		uint64_t raw = 0;
		bool use_root = false;
		assert(native_vg_decode_route(lookup_roles[l], 2ULL, 1, &target, &raw, &use_root) == 0);
		assert(target == lookup_roles[l] && raw == 2ULL && use_root == true);
	}

	/* Error cases must return ENOENT cleanly. */
	const uint64_t bad_ids[] = {
		0ULL,
		0x0FFFFFFE00000000ULL,
		0x0FFFFFFE00000002ULL,
		0x0FFFFFFD00000000ULL,
		0x0FFFFFFD00000002ULL,
		0x0FFFFFFF00000000ULL,
		0x0FFFFFFC00000010ULL,
		0x1000000000000001ULL,
		0x8000000000000010ULL,
		UINT64_MAX,
	};
	for (size_t i = 0; i < sizeof(bad_ids) / sizeof(bad_ids[0]); i++) {
		for (size_t l = 0; l < 3; l++) {
			enum native_vg_role target = NATIVE_VG_ROLE_NONE;
			uint64_t raw = 0;
			bool use_root = false;
			assert(native_vg_decode_route(lookup_roles[l], bad_ids[i], 0, &target, &raw, &use_root) == ENOENT);
		}
	}
	enum native_vg_role target = NATIVE_VG_ROLE_NONE;
	uint64_t raw = 0;
	bool use_root = false;
	assert(native_vg_decode_route(NATIVE_VG_ROLE_NONE, 2ULL, 0, &target, &raw, &use_root) == ENOENT);
	assert(native_vg_decode_route(NATIVE_VG_ROLE_DATA, 2ULL, 0, NULL, &raw, &use_root) == ENOENT);
	assert(native_vg_decode_route(NATIVE_VG_ROLE_DATA, 2ULL, 0, &target, NULL, &use_root) == ENOENT);
	assert(native_vg_decode_route(NATIVE_VG_ROLE_DATA, 2ULL, 0, &target, &raw, NULL) == ENOENT);
}

static size_t
append_dirent(uint8_t *buf, size_t off, uint64_t ino, uint64_t seekoff, uint8_t type, const char *name)
{
	size_t hdr = offsetof(struct direntry, d_name);
	size_t nlen = strlen(name);
	size_t rec = (hdr + nlen + 1 + 7) & ~(size_t)7;
	memset(buf + off, 0, rec);
	struct direntry de;
	memset(&de, 0, hdr);
	de.d_ino = ino;
	de.d_seekoff = seekoff;
	de.d_reclen = (uint16_t)rec;
	de.d_namlen = (uint16_t)nlen;
	de.d_type = type;
	memcpy(buf + off, &de, hdr);
	memcpy(buf + off + hdr, name, nlen + 1);
	return off + rec;
}

static void
test_direntry_rewriter(void)
{
	uint8_t buf[1024];
	memset(buf, 0xAA, sizeof(buf));
	size_t off = 0;
	size_t o0 = off; off = append_dirent(buf, off, 2ULL, 0x1111ULL, 4, ".");
	size_t o1 = off; off = append_dirent(buf, off, 2ULL, 0x2222ULL, 4, "..");
	size_t o2 = off; off = append_dirent(buf, off, 0x10ULL, 0x3333ULL, 4, "System");
	size_t o3 = off; off = append_dirent(buf, off, 0ULL, 0x4444ULL, 0, "deleted");
	size_t o4 = off; off = append_dirent(buf, off, 0x20ULL, 0x5555ULL, 4, "Library");
	size_t o5 = off; off = append_dirent(buf, off, 0x0FFFFFFE00000099ULL, 0x6666ULL, 8, "already");
	size_t o6 = off; off = append_dirent(buf, off, 0x1234000000000001ULL, 0x7777ULL, 8, "anom");

	uint64_t rewritten = 99, anom = 99;
	size_t consumed = native_vg_rewrite_direntries64(buf, off, NATIVE_VG_ROLE_SYS_TOP, &rewritten, &anom);
	assert(consumed == off);
	assert(rewritten == 2ULL); /* System and Library */
	assert(anom == 1ULL);      /* anom */

	const struct { size_t pos; uint64_t exp_ino; uint64_t exp_seek; const char *name; } check[] = {
		{ o0, 2ULL, 0x1111ULL, "." },
		{ o1, 2ULL, 0x2222ULL, ".." },
		{ o2, 0x0FFFFFFE00000010ULL, 0x3333ULL, "System" },
		{ o3, 0ULL, 0x4444ULL, "deleted" },
		{ o4, 0x0FFFFFFE00000020ULL, 0x5555ULL, "Library" },
		{ o5, 0x0FFFFFFE00000099ULL, 0x6666ULL, "already" },
		{ o6, 0x1234000000000001ULL, 0x7777ULL, "anom" },
	};
	for (size_t i = 0; i < sizeof(check) / sizeof(check[0]); i++) {
		uint64_t got_ino = 0, got_seek = 0;
		memcpy(&got_ino, buf + check[i].pos + offsetof(struct direntry, d_ino), sizeof(got_ino));
		memcpy(&got_seek, buf + check[i].pos + offsetof(struct direntry, d_seekoff), sizeof(got_seek));
		assert(got_ino == check[i].exp_ino);
		assert(got_seek == check[i].exp_seek);
		assert(strcmp((const char *)(buf + check[i].pos + offsetof(struct direntry, d_name)), check[i].name) == 0);
	}

	/* Idempotency on second pass: zero rewrites. */
	uint64_t rewritten2 = 99, anom2 = 99;
	assert(native_vg_rewrite_direntries64(buf, off, NATIVE_VG_ROLE_SYS_TOP, &rewritten2, &anom2) == off);
	assert(rewritten2 == 0ULL && anom2 == 1ULL);

	/* Malformed buffers: reclen=0 (must terminate!), reclen < min_rec, truncated trailing entry, NULL/0. */
	uint8_t bad[64];
	memset(bad, 0, sizeof(bad));
	assert(native_vg_rewrite_direntries64(bad, sizeof(bad), NATIVE_VG_ROLE_SYS_TOP, &rewritten, &anom) == 0);
	assert(rewritten == 0 && anom == 0);

	uint16_t small_rec = 8;
	memcpy(bad + offsetof(struct direntry, d_reclen), &small_rec, sizeof(small_rec));
	assert(native_vg_rewrite_direntries64(bad, sizeof(bad), NATIVE_VG_ROLE_SYS_TOP, &rewritten, &anom) == 0);

	uint16_t huge_rec = 128;
	memcpy(bad + offsetof(struct direntry, d_reclen), &huge_rec, sizeof(huge_rec));
	assert(native_vg_rewrite_direntries64(bad, sizeof(bad), NATIVE_VG_ROLE_SYS_TOP, &rewritten, &anom) == 0);

	/* Valid record followed by truncated trailing bytes. */
	uint8_t mix[128];
	size_t m = append_dirent(mix, 0, 0x42ULL, 0x9999ULL, 8, "ok");
	memset(mix + m, 0x55, 10);
	assert(native_vg_rewrite_direntries64(mix, m + 10, NATIVE_VG_ROLE_SYS_TOP, &rewritten, &anom) == m);
	assert(rewritten == 1ULL && anom == 0ULL);
	uint64_t got_ino = 0;
	memcpy(&got_ino, mix + offsetof(struct direntry, d_ino), sizeof(got_ino));
	assert(got_ino == 0x0FFFFFFE00000042ULL);

	assert(native_vg_rewrite_direntries64(NULL, 64, NATIVE_VG_ROLE_SYS_TOP, &rewritten, &anom) == 0);
	assert(native_vg_rewrite_direntries64(mix, 0, NATIVE_VG_ROLE_SYS_TOP, &rewritten, &anom) == 0);
	assert(native_vg_rewrite_direntries64(mix, m, NATIVE_VG_ROLE_NONE, &rewritten, &anom) == 0);
}

int
main(void)
{
	test_encode_idempotency_and_ranges();
	test_bijection_disjointness_and_decode_roundtrip();
	test_direntry_rewriter();
	puts("PASS: owner-vg-vfs core C tests");
	return 0;
}
'''


class OwnerVolumeGroupVfsTest(unittest.TestCase):
    def test_patch_series_ordering_and_static_invariants(self):
        self.assertTrue(PATCH.is_file(), f'missing patch: {PATCH}')
        entries = [
            line.strip()
            for line in SERIES.read_text().splitlines()
            if line.strip() and not line.strip().startswith('#')
        ]
        vg_vfs_entry = '../xnu-12377/macos-owner-volume-group-vfs.patch'
        self.assertEqual(entries.count(vg_vfs_entry), 1)
        self.assertGreater(
            entries.index(vg_vfs_entry),
            entries.index('../xnu-12377/macos-owner-volume-group.patch'),
        )
        if '../xnu-12377/macos-materialize-library-apple.patch' in entries:
            self.assertGreater(
                entries.index(vg_vfs_entry),
                entries.index('../xnu-12377/macos-materialize-library-apple.patch'),
            )

        text = PATCH.read_text()
        diff_body = text[text.index('diff --git'):]
        added = '\n'.join(
            line[1:]
            for line in diff_body.splitlines()
            if line.startswith('+') and not line.startswith('+++')
        )

        # All 7 required XNU source files must be patched.
        for file_hdr in (
            '--- a/bsd/kern/kern_exec.c',
            '--- a/bsd/vfs/vfs_subr.c',
            '--- a/bsd/vfs/kpi_vfs.c',
            '--- a/bsd/vfs/vfs_attrlist.c',
            '--- a/bsd/vfs/vfs_syscalls.c',
            '--- a/bsd/vfs/vfs_lookup.c',
            '--- a/bsd/vfs/vfs_vnops.c',
        ):
            self.assertIn(file_hdr, diff_body)

        # Default disabled (owner-vg-vfs=0) and key architectural hooks.
        for marker in (
            'static TUNABLE(uint32_t, native_owner_vg_vfs, "owner-vg-vfs", 0);',
            'static struct native_vg_ctx * _Atomic native_vg_ctx_ptr;',
            'MNT_DONTBROWSE',
            'vfs_setmntsystemdata(data_mount)',
            'VOL_CAP_FMT_VOL_GROUPS',
            'native_vg_on_unmount(mp)',
            'native_vg_encode_vattr(',
            'native_vg_pack_data_fsid(',
            'mount_t pack_mp = is_realdev ?',
            '(needsrealdev != 0 || native_vg_mount_role(vp->v_mount) == 0)',
            'native_vg_vget(',
            'native_vg_rewrite_dirent64_buf(',
            'mount_list_lock();',
            'mount_iterref(scan, 1)',
            'vfs_busy(target_mp, LK_NOWAIT)',
            'mount_iterdrop(target_mp)',
            'vfs_unbusy(target_mp)',
            '__DATA_CONST,__const',
            'SYSCTL_PROC(_vfs, OID_AUTO, owner_vg_vfs,',
        ):
            self.assertIn(marker, added)

        # Single consolidated sysctl node (never 4 separate SYSCTL_* nodes).
        sysctl_defs = re.findall(r'\bSYSCTL_(?:PROC|INT|UINT|LONG|QUAD|STRING|OID)\s*\(', added)
        self.assertEqual(len(sysctl_defs), 1, f'expected 1 consolidated SYSCTL node, found {sysctl_defs}')

        # Must never cache bare dereferenceable mount_t pointers in ctx or call panic().
        ctx_start = added.index('struct native_vg_ctx {')
        ctx_end = added.index('};', ctx_start) + 2
        ctx_body = added[ctx_start:ctx_end]
        self.assertNotIn('mount_t', ctx_body)
        self.assertNotIn('struct mount', ctx_body)
        self.assertNotIn('panic(', added)

    def test_arm64e_core_segment_budget(self):
        core_src = extract_core_c()
        src = (
            '#include <stdatomic.h>\n'
            + HOST_C_PREFIX
            + '\n'
            + core_src
            + r'''
static void * _Atomic test_ctx_ptr;
static const char test_fmt[] __attribute__((section("__DATA_CONST,__const"))) =
    "%u vget=%llu dirent=%llu anom=%llu";

uint64_t keep_encode(enum native_vg_role r, uint64_t ino, bool *a) {
	return native_vg_encode_ino_pure(r, ino, a);
}
int keep_decode(enum native_vg_role lr, uint64_t id, int rf, enum native_vg_role *tr, uint64_t *ri, bool *ur) {
	return native_vg_decode_route(lr, id, rf, tr, ri, ur);
}
size_t keep_rewrite(void *b, size_t n, enum native_vg_role r, uint64_t *rw, uint64_t *an) {
	return native_vg_rewrite_direntries64(b, n, r, rw, an);
}
const char *keep_meta(void **out) {
	*out = atomic_load_explicit(&test_ctx_ptr, memory_order_acquire);
	return test_fmt;
}
'''
        )
        with tempfile.TemporaryDirectory(prefix='vg-vfs-size-') as td:
            c_path = Path(td) / 'vg_core.c'
            o_path = Path(td) / 'vg_core.o'
            c_path.write_text(src)
            subprocess.run(
                [
                    'clang',
                    '-arch', 'arm64e',
                    '-std=c11',
                    '-O2',
                    '-Wall', '-Wextra', '-Werror',
                    '-Wshorten-64-to-32',
                    '-Wsign-conversion',
                    '-Wstrict-prototypes',
                    '-c', str(c_path),
                    '-o', str(o_path),
                ],
                check=True,
            )
            size_out = subprocess.check_output(['size', '-m', str(o_path)], text=True)

        sections = {}
        for m in re.finditer(r'Section \(([^,]+),\s*([^)]+)\):\s*(\d+)', size_out):
            sections[(m.group(1).strip(), m.group(2).strip())] = int(m.group(3))

        data_bytes = sum(v for (seg, _), v in sections.items() if seg == '__DATA')
        self.assertLessEqual(data_bytes, 8, f'expected <= 8 B in __DATA, got {data_bytes} B:\n{size_out}')
        self.assertEqual(sections.get(('__TEXT', '__cstring'), 0), 0, f'expected 0 B in __TEXT,__cstring:\n{size_out}')
        self.assertGreater(sections.get(('__DATA_CONST', '__const'), 0), 0)

    def test_host_c_core_asan_ubsan(self):
        core_src = extract_core_c()
        driver = HOST_C_PREFIX + '\n' + core_src + '\n' + HOST_C_TESTS
        with tempfile.TemporaryDirectory(prefix='vg-vfs-host-') as td:
            c_path = Path(td) / 'vg_vfs_test.c'
            exe_path = Path(td) / 'vg_vfs_test'
            c_path.write_text(driver)
            build = subprocess.run(
                [
                    'clang',
                    '-std=c11',
                    '-O1', '-g',
                    '-Wall', '-Wextra', '-Werror',
                    '-fsanitize=address,undefined',
                    '-fno-omit-frame-pointer',
                    str(c_path),
                    '-o', str(exe_path),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(build.returncode, 0, f'compile failed:\n{build.stderr}')
            run = subprocess.run([str(exe_path)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, f'run failed:\n{run.stderr}')
            self.assertIn('PASS: owner-vg-vfs core C tests', run.stdout)

    def test_host_runtime_state_machine_asan_ubsan(self):
        full_vg = extract_full_vfs_subr_vg()
        harness = r'''
#include <assert.h>
#include <errno.h>
#include <stdatomic.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/queue.h>

#define MAXPATHLEN 1024
#ifndef __unused
#define __unused __attribute__((unused))
#endif
#ifndef __probable
#define __probable(x)   __builtin_expect(!!(x), 1)
#endif
#ifndef __improbable
#define __improbable(x) __builtin_expect(!!(x), 0)
#endif

#define MNTK_UNMOUNT 0x01000000U
#define MNT_LDEAD    0x00000020U
#define MNT_LUNMOUNT 0x00000002U
#define LK_NOWAIT    0x00000010
#define Z_WAITOK     0x0000
#define Z_ZERO       0x0004

typedef int64_t ino64_t;
typedef struct { int32_t val[2]; } fsid_t;
typedef struct vnode *vnode_t;
typedef struct mount *mount_t;
typedef struct vfs_context *vfs_context_t;

struct direntry {
	uint64_t d_ino;
	uint64_t d_seekoff;
	uint16_t d_reclen;
	uint16_t d_namlen;
	uint8_t  d_type;
	char     d_name[MAXPATHLEN];
};

struct vfsstatfs { fsid_t f_fsid; };
struct mount {
	TAILQ_ENTRY(mount) mnt_list;
	struct vfsstatfs mnt_vfsstat;
	uint32_t mnt_kern_flag;
	uint32_t mnt_lflag;
	int id;
	int iterref_fail;
	int busy_fail;
};
struct vnode {
	mount_t mp;
	uint64_t ino;
	bool is_root;
};
struct vnode_attr {
	uint64_t va_active;
	uint64_t va_supported;
	uint64_t va_fileid;
	uint64_t va_linkid;
	uint64_t va_parentid;
	uint32_t va_fsid;
	fsid_t   va_fsid64;
	uint32_t va_devid;
};

#define VNODE_ATTR_va_fileid   (1ULL << 0)
#define VNODE_ATTR_va_linkid   (1ULL << 1)
#define VNODE_ATTR_va_parentid (1ULL << 2)
#define VNODE_ATTR_va_fsid     (1ULL << 3)
#define VNODE_ATTR_va_fsid64   (1ULL << 4)
#define VNODE_ATTR_va_devid    (1ULL << 5)
#define VATTR_IS_ACTIVE(v, a)    (((v)->va_active & VNODE_ATTR_ ## a) != 0)
#define VATTR_IS_SUPPORTED(v, a) (((v)->va_supported & VNODE_ATTR_ ## a) != 0)
#define VATTR_RETURN(v, a, x)    do { (v)->a = (x); (v)->va_supported |= VNODE_ATTR_ ## a; } while (0)

#define os_atomic_load(p, m)        atomic_load_explicit((p), memory_order_acquire)
#define os_atomic_store(p, v, m)    atomic_store_explicit((p), (v), memory_order_release)
#define os_atomic_inc(p, m)         atomic_fetch_add_explicit((p), 1ULL, memory_order_relaxed)
#define os_atomic_add(p, v, m)      atomic_fetch_add_explicit((p), (v), memory_order_relaxed)

#define TUNABLE(t, v, k, d) t v = (d)
struct sysctl_oid { int dummy; };
struct sysctl_req { char out[128]; size_t outlen; };
#define SYSCTL_OUT(req, buf, len) ({ \
	size_t __n = (len) < sizeof((req)->out) ? (len) : sizeof((req)->out); \
	memcpy((req)->out, (buf), __n); \
	(req)->outlen = __n; \
	0; \
})
#define SYSCTL_PROC(p, n, name, k, a1, a2, fn, fmt, desc) \
	static int (*const g_sysctl_handler)(struct sysctl_oid *, void *, int, struct sysctl_req *) = (fn)

static TAILQ_HEAD(, mount) mountlist = TAILQ_HEAD_INITIALIZER(mountlist);
static int g_list_lock = 0;
static int g_iterref_bal = 0;
static int g_busy_bal = 0;
static int g_max_concurrent_busy = 0;
static int g_kalloc_cnt = 0;
static bool g_kalloc_fail = false;
static struct vnode g_res_vp;

static void *kalloc_data(size_t sz, int fl) {
	(void)fl;
	if (g_kalloc_fail) return NULL;
	g_kalloc_cnt++;
	return calloc(1, sz);
}
static void mount_list_lock(void) {
	/* Never hold any mount's mnt_rwlock when acquiring mount_list_lock in native_vg_vget! */
	assert(g_list_lock == 0 && g_busy_bal == 0);
	g_list_lock++;
}
static void mount_list_unlock(void) { assert(g_list_lock == 1); g_list_lock--; }
static int mount_iterref(mount_t mp, int locked) {
	assert(locked == 1 && g_list_lock == 1);
	if (mp->iterref_fail) return EBUSY;
	g_iterref_bal++;
	return 0;
}
static void mount_iterdrop(mount_t mp) { (void)mp; g_iterref_bal--; assert(g_iterref_bal >= 0); }
static int vfs_busy(mount_t mp, int flags) {
	assert(flags == LK_NOWAIT && g_list_lock == 0);
	if (mp->busy_fail) return EBUSY;
	g_busy_bal++;
	if (g_busy_bal > g_max_concurrent_busy) {
		g_max_concurrent_busy = g_busy_bal;
	}
	/* Strictly forbid nested vfs_busy across two mounts (AB-BA mnt_rwlock deadlock guard). */
	assert(g_busy_bal == 1);
	return 0;
}
static void vfs_unbusy(mount_t mp) { (void)mp; g_busy_bal--; assert(g_busy_bal >= 0); }
static int VFS_ROOT(mount_t mp, vnode_t *vpp, vfs_context_t ctx) {
	(void)ctx;
	g_res_vp = (struct vnode){ .mp = mp, .ino = 2, .is_root = true };
	*vpp = &g_res_vp;
	return 0;
}
static int VFS_VGET(mount_t mp, ino64_t ino, vnode_t *vpp, vfs_context_t ctx) {
	(void)ctx;
	g_res_vp = (struct vnode){ .mp = mp, .ino = (uint64_t)ino, .is_root = false };
	*vpp = &g_res_vp;
	return 0;
}
''' + '\n' + full_vg + r'''
static int call_vg_vget(mount_t mp, uint64_t objid, int realfsid, vnode_t *vpp) {
	/* Simulate mount_lookupby_volfsid(..., 1) acquiring caller's vfs_busy(mp). */
	g_busy_bal++;
	if (g_busy_bal > g_max_concurrent_busy) {
		g_max_concurrent_busy = g_busy_bal;
	}
	assert(g_busy_bal == 1);
	int err = native_vg_vget(mp, objid, realfsid, vpp, NULL);
	/* native_vg_vget must consume caller's busy ref on every exit path! */
	assert(g_list_lock == 0 && g_iterref_bal == 0 && g_busy_bal == 0);
	return err;
}

static void read_sysctl(char *dst, size_t n) {
	struct sysctl_req req;
	memset(&req, 0, sizeof(req));
	assert(g_sysctl_handler(NULL, NULL, 0, &req) == 0);
	assert(req.outlen > 0 && req.outlen <= n);
	memcpy(dst, req.out, req.outlen);
}

int main(void) {
	struct mount sys_top  = { .mnt_vfsstat = { .f_fsid = { .val = { 0x01000013, 26 } } }, .id = 1 };
	struct mount sys_base = { .mnt_vfsstat = { .f_fsid = { .val = { 0x01000011, 26 } } }, .id = 2 };
	struct mount data_mp  = { .mnt_vfsstat = { .f_fsid = { .val = { 0x01000012, 26 } } }, .id = 3 };
	struct mount other_mp = { .mnt_vfsstat = { .f_fsid = { .val = { 0x01000099, 26 } } }, .id = 4 };
	TAILQ_INSERT_TAIL(&mountlist, &sys_base, mnt_list);
	TAILQ_INSERT_TAIL(&mountlist, &sys_top, mnt_list);
	TAILQ_INSERT_TAIL(&mountlist, &data_mp, mnt_list);
	TAILQ_INSERT_TAIL(&mountlist, &other_mp, mnt_list);

	char sbuf[128];

	/* 1. Default owner-vg-vfs=0: disabled, zero kalloc, zero interference. */
	assert(!native_vg_vfs_enabled());
	assert(!native_vg_vfs_activate(&sys_top, &sys_base, &data_mp));
	assert(g_kalloc_cnt == 0);
	assert(native_vg_mount_role(&sys_top) == 0);
	assert(native_vg_mount_role(&data_mp) == 0);
	read_sysctl(sbuf, sizeof(sbuf));
	assert(strcmp(sbuf, "0 vget=0 dirent=0 anom=0") == 0);

	/* 2. OOM on activate stays safely deactivated. */
	native_owner_vg_vfs = 1;
	assert(native_vg_vfs_enabled());
	g_kalloc_fail = true;
	assert(!native_vg_vfs_activate(&sys_top, &sys_base, &data_mp));
	assert(native_vg_mount_role(&data_mp) == 0);
	g_kalloc_fail = false;

	/* 3. Activate 3-mount volume group. */
	assert(native_vg_vfs_activate(&sys_top, &sys_base, &data_mp));
	assert(g_kalloc_cnt == 1);
	assert(native_vg_mount_role(&sys_top) == NATIVE_VG_ROLE_SYS_TOP);
	assert(native_vg_mount_role(&sys_base) == NATIVE_VG_ROLE_SYS_BASE);
	assert(native_vg_mount_role(&data_mp) == NATIVE_VG_ROLE_DATA);
	assert(native_vg_mount_role(&other_mp) == NATIVE_VG_ROLE_NONE);
	assert(native_vg_mount_role(NULL) == NATIVE_VG_ROLE_NONE);

	fsid_t dfsid = {{0}};
	assert(native_vg_get_data_fsid(&dfsid));
	assert(dfsid.val[0] == 0x01000012 && dfsid.val[1] == 26);

	/* 4. vnode_getattr encoding: normal vs VA_REALFSID. */
	struct vnode_attr va = {
		.va_active = VNODE_ATTR_va_fileid | VNODE_ATTR_va_parentid | VNODE_ATTR_va_fsid | VNODE_ATTR_va_fsid64 | VNODE_ATTR_va_devid,
		.va_supported = VNODE_ATTR_va_fileid | VNODE_ATTR_va_parentid | VNODE_ATTR_va_fsid | VNODE_ATTR_va_fsid64 | VNODE_ATTR_va_devid,
		.va_fileid = 0x10ULL,
		.va_parentid = 2ULL,
		.va_fsid = 0x01000013,
		.va_fsid64 = { .val = { 0x01000013, 26 } },
		.va_devid = 0x01000013,
	};
	native_vg_encode_vattr(&sys_top, &va, false);
	assert(va.va_fileid == 0x0FFFFFFE00000010ULL);
	assert(va.va_parentid == 2ULL);
	assert(va.va_fsid == 0x01000012 && va.va_fsid64.val[0] == 0x01000012 && va.va_devid == 0x01000012);

	/* With realfsid=true: IDs still encoded, fsid preserved. */
	va.va_fileid = 0x10ULL;
	va.va_fsid = 0x01000013;
	va.va_fsid64.val[0] = 0x01000013;
	va.va_devid = 0x01000013;
	native_vg_encode_vattr(&sys_top, &va, true);
	assert(va.va_fileid == 0x0FFFFFFE00000010ULL);
	assert(va.va_fsid == 0x01000013 && va.va_fsid64.val[0] == 0x01000013 && va.va_devid == 0x01000013);

	/* Non-VG mount completely untouched. */
	struct vnode_attr ova = { .va_active = VNODE_ATTR_va_fileid | VNODE_ATTR_va_fsid,
		.va_supported = VNODE_ATTR_va_fileid | VNODE_ATTR_va_fsid, .va_fileid = 2ULL, .va_fsid = 0x01000099 };
	native_vg_encode_vattr(&other_mp, &ova, false);
	assert(ova.va_fileid == 2ULL && ova.va_fsid == 0x01000099);

	/* 5. Cross-volume native_vg_vget with strict max_concurrent_busy == 1 & lock/ref/busy balance. */
	vnode_t vp = NULL;
	assert(call_vg_vget(&data_mp, 2ULL, 0, &vp) == 0 && vp->mp == &sys_top && vp->is_root);
	assert(call_vg_vget(&data_mp, NATIVE_VG_DATA_ROOT_INO, 0, &vp) == 0 && vp->mp == &data_mp && vp->is_root);
	assert(call_vg_vget(&sys_top, NATIVE_VG_DATA_ROOT_INO, 0, &vp) == ENOENT);
	assert(call_vg_vget(&data_mp, 0x0FFFFFFE00000010ULL, 0, &vp) == 0 && vp->mp == &sys_top && vp->ino == 0x10ULL);
	assert(call_vg_vget(&data_mp, 0x0FFFFFFF00000019ULL, 0, &vp) == 0 && vp->mp == &sys_base && vp->ino == 0x0FFFFFFF00000019ULL);
	assert(call_vg_vget(&sys_top, 0x26f3ULL, 0, &vp) == 0 && vp->mp == &data_mp && vp->ino == 0x26f3ULL);
	assert(call_vg_vget(&data_mp, 2ULL, 1, &vp) == 0 && vp->mp == &data_mp && vp->is_root);
	assert(g_max_concurrent_busy == 1);

	/* Busy / unmounting target mount must fail cleanly with ENOENT and balanced locks/refs. */
	sys_base.busy_fail = 1;
	assert(call_vg_vget(&data_mp, 0x0FFFFFFF00000019ULL, 0, &vp) == ENOENT);
	sys_base.busy_fail = 0;

	data_mp.mnt_kern_flag |= MNTK_UNMOUNT;
	assert(call_vg_vget(&sys_top, 0x26f3ULL, 0, &vp) == ENOENT);
	data_mp.mnt_kern_flag &= ~MNTK_UNMOUNT;

	/* 6. Sysctl output reflects active=1 and exact cross-volume vget / dirent / anom counts. */
	/* Cross-volume calls above: data->sys_top(2), data->sys_top(0x10), data->sys_base(0x19), sys_top->data(0x26f3) = 4 */
	uint8_t dbuf[64];
	memset(dbuf, 0, sizeof(dbuf));
	struct direntry de = { .d_ino = 0x10ULL, .d_seekoff = 1, .d_reclen = 32, .d_namlen = 3, .d_type = 4 };
	memcpy(dbuf, &de, offsetof(struct direntry, d_name));
	memcpy(dbuf + offsetof(struct direntry, d_name), "usr", 4);
	native_vg_rewrite_dirent64_buf(dbuf, 32, NATIVE_VG_ROLE_SYS_TOP);
	(void)native_vg_encode_ino(NATIVE_VG_ROLE_DATA, 0x1234000000000001ULL); /* 1 anomaly */
	read_sysctl(sbuf, sizeof(sbuf));
	assert(strcmp(sbuf, "1 vget=4 dirent=1 anom=1") == 0);

	/* 7. Unmount of non-VG mount keeps VG active; unmount of ANY VG member deactivates immediately! */
	native_vg_on_unmount(&other_mp);
	assert(native_vg_mount_role(&data_mp) == NATIVE_VG_ROLE_DATA);
	native_vg_on_unmount(&data_mp);
	assert(native_vg_mount_role(&sys_top) == 0);
	assert(native_vg_mount_role(&sys_base) == 0);
	assert(native_vg_mount_role(&data_mp) == 0);
	assert(!native_vg_get_data_fsid(&dfsid));
	assert(call_vg_vget(&data_mp, 2ULL, 0, &vp) == ENOENT);
	read_sysctl(sbuf, sizeof(sbuf));
	assert(strcmp(sbuf, "0 vget=4 dirent=1 anom=1") == 0);

	/* Verify unmount of sys_top or sys_base also deactivates (defense against freed mount_t aliasing). */
	assert(native_vg_vfs_activate(&sys_top, &sys_base, &data_mp));
	assert(native_vg_mount_role(&data_mp) == NATIVE_VG_ROLE_DATA);
	native_vg_on_unmount(&sys_top);
	assert(native_vg_mount_role(&data_mp) == 0);

	assert(native_vg_vfs_activate(&sys_top, &sys_base, &data_mp));
	assert(native_vg_mount_role(&data_mp) == NATIVE_VG_ROLE_DATA);
	native_vg_on_unmount(&sys_base);
	assert(native_vg_mount_role(&data_mp) == 0);

	/* 8. Single-layer root (base_mount == NULL) works cleanly with max_concurrent_busy == 1. */
	assert(native_vg_vfs_activate(&sys_top, NULL, &data_mp));
	assert(native_vg_mount_role(&sys_base) == 0);
	assert(call_vg_vget(&data_mp, 0x0FFFFFFF00000019ULL, 0, &vp) == ENOENT);
	assert(g_max_concurrent_busy == 1);

	free(atomic_load_explicit(&native_vg_ctx_ptr, memory_order_relaxed));
	puts("PASS: owner-vg-vfs runtime state machine");
	return 0;
}
'''
        with tempfile.TemporaryDirectory(prefix='vg-vfs-rt-') as td:
            c_path = Path(td) / 'vg_vfs_rt.c'
            exe_path = Path(td) / 'vg_vfs_rt'
            c_path.write_text(harness)
            build = subprocess.run(
                [
                    'clang',
                    '-std=c11',
                    '-O1', '-g',
                    '-Wall', '-Wextra', '-Werror',
                    '-fsanitize=address,undefined',
                    '-fno-omit-frame-pointer',
                    str(c_path),
                    '-o', str(exe_path),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(build.returncode, 0, f'compile failed:\n{build.stderr}')
            run = subprocess.run([str(exe_path)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, f'run failed:\n{run.stderr}')
            self.assertIn('PASS: owner-vg-vfs runtime state machine', run.stdout)


if __name__ == '__main__':
    unittest.main()
