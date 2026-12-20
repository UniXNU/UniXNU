#!/usr/bin/env python3
"""Verify the macOS 27.3 kernel /Library/Apple materializer patch, segment budget, and VFS state machine."""
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
PROFILE_DIR = ROOT / 'profiles/os/macos-27.3-26C5035r'
SERIES = PROFILE_DIR / 'patches/xnu/series'
PATCH = PROFILE_DIR / 'patches/xnu-12377/macos-materialize-library-apple.patch'


def extract_kern_exec_materializer() -> str:
    """Extract the exact C materializer implementation added to bsd/kern/kern_exec.c by the patch."""
    text = PATCH.read_text()
    marker = 'diff --git a/bsd/kern/kern_exec.c b/bsd/kern/kern_exec.c'
    next_diff = 'diff --git a/bsd/vfs/vfs_syscalls.c b/bsd/vfs/vfs_syscalls.c'
    start = text.index(marker)
    end = text.index(next_diff, start)
    section = text[start:end]
    added = [
        line[1:]
        for line in section.splitlines()
        if line.startswith('+') and not line.startswith('+++')
    ]
    src = '\n'.join(added)
    begin = src.index('#define MLA_RO ')
    finish_anchor = '\tkfree_data(c.w, sizeof(*c.w));\n\tvnode_put(src);\n}\n'
    finish = src.index(finish_anchor, begin) + len(finish_anchor)
    return src[begin:finish]


KERNEL_STUB_HEADER = r'''
#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>
#include <string.h>
#include <errno.h>

#define MAXPATHLEN 1024
#define NULLVP ((vnode_t)0)
#define AT_FDCWD (-2)
#define FREAD 0x0001
#define FWRITE 0x0002
#define O_NOFOLLOW 0x0100
#define O_CREAT 0x0200
#define O_TRUNC 0x0400
#define O_EXCL 0x0800
#define VNODE_LOOKUP_NOFOLLOW 0x01
#define VNODE_READDIR_EXTENDED 0x0001
#define IO_UNIT 0x0001
#define IO_NOAUTH 0x8000
#define MNT_WAIT 1
#define RENAME_SWAP 0x00000002
#define XATTR_NOSECURITY 0x0008
#define SF_RESTRICTED 0x00080000
#define Z_WAITOK 0x0000

typedef uint32_t uid_t;
typedef uint32_t gid_t;
typedef uint16_t mode_t;
typedef int64_t off_t;
typedef uint64_t user_addr_t;
typedef uint64_t user_size_t;
typedef int64_t user_ssize_t;
typedef unsigned int u_int;
typedef int errno_t;
typedef struct vnode *vnode_t;
typedef struct mount *mount_t;
typedef struct vfs_context *vfs_context_t;
typedef struct uio *uio_t;

enum vtype { VNON, VREG, VDIR, VBLK, VCHR, VLNK, VSOCK, VFIFO, VBAD };
enum uio_rw { UIO_READ, UIO_WRITE };
enum uio_seg { UIO_USERSPACE = 0, UIO_SYSSPACE = 2 };

#ifndef CAST_USER_ADDR_T
#define CAST_USER_ADDR_T(x) ((user_addr_t)(uintptr_t)(x))
#endif
#define UIO_STACKBUF(name, n) char name[128]

struct direntry {
	uint64_t d_ino;
	uint64_t d_seekoff;
	uint16_t d_reclen;
	uint16_t d_namlen;
	uint8_t  d_type;
	char     d_name[MAXPATHLEN];
};

struct vnode_attr {
	uint64_t va_supported;
	uint64_t va_active;
	int      va_vaflags;
	uid_t    va_uid;
	gid_t    va_gid;
	mode_t   va_mode;
	uint32_t va_flags;
};

#define VNODE_ATTR_va_uid   (1ULL << 0)
#define VNODE_ATTR_va_gid   (1ULL << 1)
#define VNODE_ATTR_va_mode  (1ULL << 2)
#define VNODE_ATTR_va_flags (1ULL << 3)
#define VATTR_INIT(v) do { (v)->va_supported = (v)->va_active = 0ULL; (v)->va_vaflags = 0; } while (0)
#define VATTR_WANTED(v, a) ((v)->va_active |= VNODE_ATTR_ ## a)
#define VATTR_SET(v, a, x) do { (v)->a = (x); (v)->va_active |= VNODE_ATTR_ ## a; } while (0)
#define VATTR_IS_SUPPORTED(v, a) (((v)->va_supported & VNODE_ATTR_ ## a) != 0)

extern int PE_parse_boot_argn(const char *, void *, int);
extern int printf(const char *, ...);
extern void *kalloc_data(size_t, int);
extern void kfree_data(void *, size_t);
extern vfs_context_t vfs_context_kernel(void);
extern int vnode_lookup(const char *, int, vnode_t *, vfs_context_t);
extern int vnode_put(vnode_t);
extern enum vtype vnode_vtype(vnode_t);
extern mount_t vnode_mount(vnode_t);
extern int vnode_getattr(vnode_t, struct vnode_attr *, vfs_context_t);
extern int vnode_setattr(vnode_t, struct vnode_attr *, vfs_context_t);
extern errno_t vnode_open(const char *, int, int, int, vnode_t *, vfs_context_t);
extern errno_t vnode_close(vnode_t, int, vfs_context_t);
extern int VNOP_OPEN(vnode_t, int, vfs_context_t);
extern int VNOP_CLOSE(vnode_t, int, vfs_context_t);
extern int VNOP_READ(vnode_t, uio_t, int, vfs_context_t);
extern int VNOP_WRITE(vnode_t, uio_t, int, vfs_context_t);
extern int VNOP_READLINK(vnode_t, uio_t, vfs_context_t);
extern int VNOP_FSYNC(vnode_t, int, vfs_context_t);
extern errno_t vnode_readdir64(vnode_t, uio_t, int, int *, int *, vfs_context_t);
extern int vn_getxattr(vnode_t, const char *, uio_t, size_t *, int, vfs_context_t);
extern int vn_setxattr(vnode_t, const char *, uio_t, int, vfs_context_t);
extern uio_t uio_createwithbuffer(int, off_t, int, int, void *, size_t);
extern void uio_reset(uio_t, off_t, int, int);
extern int uio_addiov(uio_t, user_addr_t, user_size_t);
extern user_ssize_t uio_resid(uio_t);
extern off_t uio_offset(uio_t);
extern int unlink1(vfs_context_t, vnode_t, user_addr_t, enum uio_seg, int);
extern int mkdir1at(vfs_context_t, user_addr_t, struct vnode_attr *, int, enum uio_seg);
extern int symlinkat_internal(vfs_context_t, user_addr_t, int, user_addr_t, enum uio_seg);
extern int renameat_internal(vfs_context_t, int, user_addr_t, int, user_addr_t, int, u_int);
extern int rmdirat_internal(vfs_context_t, int, user_addr_t, enum uio_seg, int);
'''


HOST_HARNESS_PREFIX = r'''
#define _DARWIN_C_SOURCE 1
#include <assert.h>
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

/* Rename XNU VFS constants/types that do not collide with host headers. */
#define MAXPATHLEN 1024
#define NULLVP ((vnode_t)0)
#ifndef FREAD
#define FREAD 0x0001
#endif
#ifndef FWRITE
#define FWRITE 0x0002
#endif
#define VNODE_LOOKUP_NOFOLLOW 0x01
#define VNODE_READDIR_EXTENDED 0x0001
#define IO_UNIT 0x0001
#define IO_NOAUTH 0x8000
#define MNT_WAIT 1
#define XATTR_NOSECURITY 0x0008
#ifndef SF_RESTRICTED
#define SF_RESTRICTED 0x00080000
#endif
#ifndef UF_COMPRESSED
#define UF_COMPRESSED 0x00000020
#endif
#define Z_WAITOK 0x0000

typedef uint64_t user_addr_t;
typedef uint64_t user_size_t;
typedef int64_t user_ssize_t;
typedef unsigned int u_int;
typedef int errno_t;
typedef struct sim_vnode *vnode_t;
typedef struct sim_mount *mount_t;
typedef struct sim_ctx *vfs_context_t;
typedef struct sim_uio *uio_t;

enum vtype { VNON, VREG, VDIR, VBLK, VCHR, VLNK, VSOCK, VFIFO, VBAD };
enum uio_rw { UIO_READ, UIO_WRITE };
enum uio_seg { UIO_USERSPACE = 0, UIO_SYSSPACE = 2 };

#ifndef CAST_USER_ADDR_T
#define CAST_USER_ADDR_T(x) ((user_addr_t)(uintptr_t)(x))
#endif

struct sim_uio {
	off_t off;
	int rw;
	void *buf;
	size_t len;
	user_ssize_t resid;
};
#define UIO_STACKBUF(name, n) struct sim_uio name[1]

struct direntry {
	uint64_t d_ino;
	uint64_t d_seekoff;
	uint16_t d_reclen;
	uint16_t d_namlen;
	uint8_t  d_type;
	char     d_name[MAXPATHLEN];
};

struct vnode_attr {
	uint64_t va_supported;
	uint64_t va_active;
	int      va_vaflags;
	uid_t    va_uid;
	gid_t    va_gid;
	mode_t   va_mode;
	uint32_t va_flags;
};

#define VNODE_ATTR_va_uid   (1ULL << 0)
#define VNODE_ATTR_va_gid   (1ULL << 1)
#define VNODE_ATTR_va_mode  (1ULL << 2)
#define VNODE_ATTR_va_flags (1ULL << 3)
#define VATTR_INIT(v) do { (v)->va_supported = (v)->va_active = 0ULL; (v)->va_vaflags = 0; } while (0)
#define VATTR_WANTED(v, a) ((v)->va_active |= VNODE_ATTR_ ## a)
#define VATTR_SET(v, a, x) do { (v)->a = (x); (v)->va_active |= VNODE_ATTR_ ## a; } while (0)
#define VATTR_IS_SUPPORTED(v, a) (((v)->va_supported & VNODE_ATTR_ ## a) != 0)

struct sim_mount {
	int id;
	bool rdonly;
};

struct sim_ctx {
	int magic;
};

struct sim_vnode {
	char vpath[MAXPATHLEN];
	char hpath[MAXPATHLEN];
	ino_t ino;
	enum vtype type;
	mount_t mnt;
	int fd;
	bool opened;
	bool from_vnode_open;
	int open_mode;
};

struct inode_meta {
	bool used;
	ino_t ino;
	uid_t uid;
	gid_t gid;
	mode_t mode;
	uint32_t flags;
	bool has_rootless;
	size_t rootless_len;
	uint8_t rootless_val[MAXPATHLEN];
};

#define MAX_META 4096
#define MAX_LOG 4096

static struct sim_mount g_mnt_sys  = { .id = 1, .rdonly = true };
static struct sim_mount g_mnt_data = { .id = 2, .rdonly = false };
static struct sim_ctx   g_kctx     = { .magic = 0x51a7c0de };

static char g_sys_base[MAXPATHLEN];
static char g_data_base[MAXPATHLEN];
static struct inode_meta g_meta[MAX_META];

static bool g_bootarg_present = false;
static int  g_bootarg_val = 1;
static bool g_same_mount = false;
static bool g_small_readdir = false;
static bool g_short_rw = false;

/* Resource leak counters */
static int g_live_vnodes = 0;
static int g_live_opens  = 0;
static int g_live_kalloc = 0;
static int g_total_kalloc = 0;
static int g_total_mkdir  = 0;
static int g_total_rename = 0;
static int g_total_copy_writes = 0;
static int g_total_fsyncs = 0;

/* Fault injection */
static const char *g_fail_op = NULL;
static int g_fail_after = 0;
static int g_fail_errno = EIO;
static int g_op_hits = 0;

/* Event trace for bottom-up SF_RESTRICTED & RENAME_SWAP ordering assertions */
static char g_trace[MAX_LOG][256];
static int  g_trace_n = 0;

static void trace_add(const char *kind, const char *path) {
	if (g_trace_n < MAX_LOG) {
		snprintf(g_trace[g_trace_n++], sizeof(g_trace[0]), "%s:%s", kind, path);
	}
}

static bool maybe_fail(const char *op) {
	if (g_fail_op != NULL && strcmp(g_fail_op, op) == 0) {
		g_op_hits++;
		if (g_op_hits == g_fail_after) {
			return true;
		}
	}
	return false;
}

static struct inode_meta *meta_find(ino_t ino, bool create) {
	for (int i = 0; i < MAX_META; i++) {
		if (g_meta[i].used && g_meta[i].ino == ino) {
			return &g_meta[i];
		}
	}
	if (!create) return NULL;
	for (int i = 0; i < MAX_META; i++) {
		if (!g_meta[i].used) {
			memset(&g_meta[i], 0, sizeof(g_meta[i]));
			g_meta[i].used = true;
			g_meta[i].ino = ino;
			return &g_meta[i];
		}
	}
	abort();
}

static void sim_reset_state(const char *sys_base, const char *data_base) {
	snprintf(g_sys_base, sizeof(g_sys_base), "%s", sys_base);
	snprintf(g_data_base, sizeof(g_data_base), "%s", data_base);
	memset(g_meta, 0, sizeof(g_meta));
	g_bootarg_present = false;
	g_bootarg_val = 1;
	g_same_mount = false;
	g_small_readdir = false;
	g_short_rw = false;
	g_live_vnodes = 0;
	g_live_opens = 0;
	g_live_kalloc = 0;
	g_total_kalloc = 0;
	g_total_mkdir = 0;
	g_total_rename = 0;
	g_total_copy_writes = 0;
	g_total_fsyncs = 0;
	g_fail_op = NULL;
	g_fail_after = 0;
	g_fail_errno = EIO;
	g_op_hits = 0;
	g_trace_n = 0;
}

static void assert_no_leaks(void) {
	if (g_live_vnodes != 0 || g_live_opens != 0 || g_live_kalloc != 0) {
		fprintf(stderr, "LEAK DETECTED: vnodes=%d opens=%d kalloc=%d\n",
		    g_live_vnodes, g_live_opens, g_live_kalloc);
		abort();
	}
}

static int translate_path(const char *vpath, char *hpath, size_t hsz, mount_t *mnt_out) {
	const char *data_pfx = "/System/Volumes/Data";
	const char *sys_pfx  = "/System/Library";
	if (strncmp(vpath, data_pfx, strlen(data_pfx)) == 0 &&
	    (vpath[strlen(data_pfx)] == '/' || vpath[strlen(data_pfx)] == '\0')) {
		int n = snprintf(hpath, hsz, "%s%s", g_data_base, vpath);
		if (n < 0 || (size_t)n >= hsz) return ENAMETOOLONG;
		if (mnt_out) *mnt_out = &g_mnt_data;
		return 0;
	}
	if (strncmp(vpath, sys_pfx, strlen(sys_pfx)) == 0 &&
	    (vpath[strlen(sys_pfx)] == '/' || vpath[strlen(sys_pfx)] == '\0')) {
		int n = snprintf(hpath, hsz, "%s%s", g_sys_base, vpath);
		if (n < 0 || (size_t)n >= hsz) return ENAMETOOLONG;
		if (mnt_out) *mnt_out = g_same_mount ? &g_mnt_data : &g_mnt_sys;
		return 0;
	}
	return ENOENT;
}

static int check_parent_unrestricted(const char *vpath) {
	char parent[MAXPATHLEN];
	snprintf(parent, sizeof(parent), "%s", vpath);
	char *sl = strrchr(parent, '/');
	if (!sl || sl == parent) return 0;
	*sl = '\0';
	char hp[MAXPATHLEN];
	mount_t mnt = NULL;
	int err = translate_path(parent, hp, sizeof(hp), &mnt);
	if (err) return err;
	if (mnt->rdonly) return EROFS;
	struct stat st;
	if (lstat(hp, &st) != 0) return errno;
	struct inode_meta *im = meta_find(st.st_ino, false);
	if (im && (im->flags & SF_RESTRICTED)) {
		return EPERM;
	}
	return 0;
}

static enum vtype mode_to_vtype(mode_t m) {
	if (S_ISDIR(m))  return VDIR;
	if (S_ISREG(m))  return VREG;
	if (S_ISLNK(m))  return VLNK;
	if (S_ISFIFO(m)) return VFIFO;
	if (S_ISSOCK(m)) return VSOCK;
	if (S_ISBLK(m))  return VBLK;
	if (S_ISCHR(m))  return VCHR;
	return VNON;
}

/* Kernel API shims */
int PE_parse_boot_argn(const char *arg, void *buf, int len) {
	assert(strcmp(arg, "materialize-library-apple") == 0);
	assert(len == (int)sizeof(int));
	if (!g_bootarg_present) return 0;
	*(int *)buf = g_bootarg_val;
	return 1;
}

void *kalloc_data(size_t sz, int flags) {
	(void)flags;
	if (maybe_fail("kalloc_data")) return NULL;
	void *p = malloc(sz);
	assert(p != NULL);
	g_live_kalloc++;
	g_total_kalloc++;
	return p;
}

void kfree_data(void *p, size_t sz) {
	(void)sz;
	assert(p != NULL);
	g_live_kalloc--;
	free(p);
}

vfs_context_t vfs_context_kernel(void) {
	return &g_kctx;
}

uio_t uio_createwithbuffer(int iovcnt, off_t off, int spacetype, int rw, void *buf, size_t sz) {
	assert(iovcnt == 1);
	assert(spacetype == UIO_SYSSPACE);
	assert(sz >= sizeof(struct sim_uio));
	uio_t u = (uio_t)buf;
	u->off = off;
	u->rw = rw;
	u->buf = NULL;
	u->len = 0;
	u->resid = 0;
	return u;
}

void uio_reset(uio_t u, off_t off, int spacetype, int rw) {
	assert(u != NULL);
	assert(spacetype == UIO_SYSSPACE);
	u->off = off;
	u->rw = rw;
	u->buf = NULL;
	u->len = 0;
	u->resid = 0;
}

int uio_addiov(uio_t u, user_addr_t base, user_size_t len) {
	assert(u != NULL);
	u->buf = (void *)(uintptr_t)base;
	u->len = (size_t)len;
	u->resid = (user_ssize_t)len;
	return 0;
}

user_ssize_t uio_resid(uio_t u) { return u->resid; }
off_t uio_offset(uio_t u) { return u->off; }

int vnode_lookup(const char *path, int flags, vnode_t *vpp, vfs_context_t ctx) {
	assert(ctx == &g_kctx);
	char hp[MAXPATHLEN];
	mount_t mnt = NULL;
	int err = translate_path(path, hp, sizeof(hp), &mnt);
	if (err) return err;
	struct stat st;
	int rc = (flags & VNODE_LOOKUP_NOFOLLOW) ? lstat(hp, &st) : stat(hp, &st);
	if (rc != 0) return errno;
	vnode_t vp = calloc(1, sizeof(*vp));
	assert(vp != NULL);
	snprintf(vp->vpath, sizeof(vp->vpath), "%s", path);
	snprintf(vp->hpath, sizeof(vp->hpath), "%s", hp);
	vp->ino = st.st_ino;
	vp->type = mode_to_vtype(st.st_mode);
	vp->mnt = mnt;
	vp->fd = -1;
	g_live_vnodes++;
	*vpp = vp;
	return 0;
}

int vnode_put(vnode_t vp) {
	assert(vp != NULL);
	assert(!vp->opened);
	assert(vp->fd == -1);
	g_live_vnodes--;
	free(vp);
	return 0;
}

enum vtype vnode_vtype(vnode_t vp) { return vp->type; }
mount_t vnode_mount(vnode_t vp) { return vp->mnt; }

int vnode_getattr(vnode_t vp, struct vnode_attr *va, vfs_context_t ctx) {
	assert(ctx == &g_kctx);
	if (maybe_fail("vnode_getattr")) return g_fail_errno;
	struct stat st;
	if (lstat(vp->hpath, &st) != 0) return errno;
	struct inode_meta *im = meta_find(vp->ino, false);
	va->va_supported = 0;
	if (va->va_active & VNODE_ATTR_va_uid) {
		va->va_uid = im ? im->uid : st.st_uid;
		va->va_supported |= VNODE_ATTR_va_uid;
	}
	if (va->va_active & VNODE_ATTR_va_gid) {
		va->va_gid = im ? im->gid : st.st_gid;
		va->va_supported |= VNODE_ATTR_va_gid;
	}
	if (va->va_active & VNODE_ATTR_va_mode) {
		va->va_mode = (mode_t)((im && im->mode ? im->mode : st.st_mode) & 07777);
		va->va_supported |= VNODE_ATTR_va_mode;
	}
	if (va->va_active & VNODE_ATTR_va_flags) {
		va->va_flags = im ? im->flags : 0;
		va->va_supported |= VNODE_ATTR_va_flags;
	}
	return 0;
}

int vnode_setattr(vnode_t vp, struct vnode_attr *va, vfs_context_t ctx) {
	assert(ctx == &g_kctx);
	if (vp->mnt->rdonly) return EROFS;
	if (maybe_fail("vnode_setattr")) return g_fail_errno;
	struct inode_meta *im = meta_find(vp->ino, true);
	if (va->va_active & VNODE_ATTR_va_uid) {
		im->uid = va->va_uid;
		va->va_supported |= VNODE_ATTR_va_uid;
	}
	if (va->va_active & VNODE_ATTR_va_gid) {
		im->gid = va->va_gid;
		va->va_supported |= VNODE_ATTR_va_gid;
	}
	if (va->va_active & VNODE_ATTR_va_mode) {
		im->mode = (mode_t)(va->va_mode & 07777);
		if (vp->type != VLNK) {
			(void)chmod(vp->hpath, im->mode);
		}
		va->va_supported |= VNODE_ATTR_va_mode;
	}
	if (va->va_active & VNODE_ATTR_va_flags) {
		uint32_t oldf = im->flags;
		im->flags = va->va_flags;
		va->va_supported |= VNODE_ATTR_va_flags;
		if (!(oldf & SF_RESTRICTED) && (im->flags & SF_RESTRICTED)) {
			trace_add(vp->type == VDIR ? "SET_RESTRICTED_DIR" : "SET_RESTRICTED_LEAF", vp->vpath);
		} else if ((oldf & SF_RESTRICTED) && !(im->flags & SF_RESTRICTED)) {
			trace_add("CLEAR_RESTRICTED", vp->vpath);
		}
	}
	return 0;
}

errno_t vnode_open(const char *path, int fmode, int cmode, int flags, vnode_t *vpp, vfs_context_t ctx) {
	assert(ctx == &g_kctx);
	(void)flags;
	if (maybe_fail("vnode_open")) return g_fail_errno;
	char hp[MAXPATHLEN];
	mount_t mnt = NULL;
	int err = translate_path(path, hp, sizeof(hp), &mnt);
	if (err) return err;
	if (fmode & (O_CREAT | FWRITE)) {
		if (mnt->rdonly) return EROFS;
		err = check_parent_unrestricted(path);
		if (err) return err;
	}
	int ofl = 0;
	if ((fmode & (FREAD | FWRITE)) == (FREAD | FWRITE)) ofl |= O_RDWR;
	else if (fmode & FWRITE) ofl |= O_WRONLY;
	else ofl |= O_RDONLY;
	if (fmode & O_CREAT) ofl |= O_CREAT;
	if (fmode & O_EXCL) ofl |= O_EXCL;
	if (fmode & O_TRUNC) ofl |= O_TRUNC;
	if (fmode & O_NOFOLLOW) ofl |= O_NOFOLLOW;
	int fd = open(hp, ofl, (mode_t)cmode);
	if (fd < 0) return errno;
	struct stat st;
	if (fstat(fd, &st) != 0) {
		int e = errno;
		close(fd);
		return e;
	}
	struct inode_meta *im = meta_find(st.st_ino, true);
	if (!im->mode) im->mode = (mode_t)(st.st_mode & 07777);
	vnode_t vp = calloc(1, sizeof(*vp));
	assert(vp != NULL);
	snprintf(vp->vpath, sizeof(vp->vpath), "%s", path);
	snprintf(vp->hpath, sizeof(vp->hpath), "%s", hp);
	vp->ino = st.st_ino;
	vp->type = mode_to_vtype(st.st_mode);
	vp->mnt = mnt;
	vp->fd = fd;
	vp->opened = true;
	vp->from_vnode_open = true;
	vp->open_mode = fmode & (FREAD | FWRITE);
	g_live_vnodes++;
	g_live_opens++;
	*vpp = vp;
	return 0;
}

errno_t vnode_close(vnode_t vp, int flags, vfs_context_t ctx) {
	assert(ctx == &g_kctx);
	assert(vp != NULL && vp->opened && vp->from_vnode_open);
	assert((flags & (FREAD | FWRITE)) == vp->open_mode);
	close(vp->fd);
	vp->fd = -1;
	vp->opened = false;
	g_live_opens--;
	g_live_vnodes--;
	free(vp);
	return 0;
}

int VNOP_OPEN(vnode_t vp, int mode, vfs_context_t ctx) {
	assert(ctx == &g_kctx);
	assert(vp != NULL && !vp->opened);
	assert(mode == FREAD);
	if (maybe_fail("VNOP_OPEN")) return g_fail_errno;
	int fd = open(vp->hpath, O_RDONLY | O_NOFOLLOW);
	if (fd < 0) return errno;
	vp->fd = fd;
	vp->opened = true;
	vp->open_mode = mode;
	g_live_opens++;
	return 0;
}

int VNOP_CLOSE(vnode_t vp, int fflag, vfs_context_t ctx) {
	assert(ctx == &g_kctx);
	assert(vp != NULL && vp->opened && !vp->from_vnode_open);
	assert(fflag == vp->open_mode);
	close(vp->fd);
	vp->fd = -1;
	vp->opened = false;
	g_live_opens--;
	return 0;
}

int VNOP_READ(vnode_t vp, uio_t u, int ioflag, vfs_context_t ctx) {
	assert(ctx == &g_kctx);
	assert(vp != NULL && vp->opened && (vp->open_mode & FREAD));
	assert(u->rw == UIO_READ);
	assert((ioflag & IO_NOAUTH) != 0);
	if (maybe_fail("VNOP_READ")) return g_fail_errno;
	size_t req = (size_t)u->resid;
	if (g_short_rw && req > 7000) req = 7000;
	ssize_t n = pread(vp->fd, u->buf, req, u->off);
	if (n < 0) return errno;
	u->off += n;
	u->resid -= n;
	return 0;
}

int VNOP_WRITE(vnode_t vp, uio_t u, int ioflag, vfs_context_t ctx) {
	assert(ctx == &g_kctx);
	assert(vp != NULL && vp->opened && (vp->open_mode & FWRITE));
	assert(u->rw == UIO_WRITE);
	assert((ioflag & IO_NOAUTH) != 0);
	if (vp->mnt->rdonly) return EROFS;
	if (maybe_fail("VNOP_WRITE")) return g_fail_errno;
	size_t req = (size_t)u->resid;
	if (g_short_rw && req > 3500) req = 3500;
	ssize_t n = pwrite(vp->fd, u->buf, req, u->off);
	if (n < 0) return errno;
	u->off += n;
	u->resid -= n;
	g_total_copy_writes++;
	return 0;
}

int VNOP_READLINK(vnode_t vp, uio_t u, vfs_context_t ctx) {
	assert(ctx == &g_kctx);
	assert(vp != NULL && vp->type == VLNK);
	assert(u->rw == UIO_READ);
	if (maybe_fail("VNOP_READLINK")) return g_fail_errno;
	ssize_t n = readlink(vp->hpath, (char *)u->buf, (size_t)u->resid);
	if (n < 0) return errno;
	u->resid -= n;
	return 0;
}

int VNOP_FSYNC(vnode_t vp, int waitfor, vfs_context_t ctx) {
	assert(ctx == &g_kctx);
	assert(waitfor == MNT_WAIT);
	assert(vp != NULL);
	g_total_fsyncs++;
	return 0;
}

static int cmp_str(const void *a, const void *b) {
	const char *sa = *(const char * const *)a;
	const char *sb = *(const char * const *)b;
	return strcmp(sa, sb);
}

errno_t vnode_readdir64(vnode_t vp, uio_t u, int flags, int *eofflag, int *numdirent, vfs_context_t ctx) {
	assert(ctx == &g_kctx);
	assert(vp != NULL && vp->opened && vp->type == VDIR);
	assert((flags & VNODE_READDIR_EXTENDED) != 0);
	if (maybe_fail("vnode_readdir64")) return g_fail_errno;
	DIR *d = opendir(vp->hpath);
	if (!d) return errno;
	char **names = NULL;
	size_t n = 0, cap = 0;
	struct dirent *ent;
	while ((ent = readdir(d)) != NULL) {
		if (n == cap) {
			cap = cap ? cap * 2 : 32;
			names = realloc(names, cap * sizeof(char *));
			assert(names != NULL);
		}
		names[n++] = strdup(ent->d_name);
	}
	closedir(d);
	if (n > 1) qsort(names, n, sizeof(char *), cmp_str);

	size_t cap_bytes = (size_t)u->resid;
	if (g_small_readdir && cap_bytes > 256) cap_bytes = 256;
	size_t hdr = offsetof(struct direntry, d_name);
	size_t pos = 0;
	int count = 0;
	size_t idx = (size_t)u->off;
	while (idx < n) {
		size_t nl = strlen(names[idx]);
		size_t rec = (hdr + nl + 1 + 7) & ~(size_t)7;
		if (pos + rec > cap_bytes) break;
		struct direntry de;
		memset(&de, 0, hdr);
		de.d_ino = (uint64_t)(idx + 1);
		de.d_seekoff = (uint64_t)(idx + 1);
		de.d_reclen = (uint16_t)rec;
		de.d_namlen = (uint16_t)nl;
		de.d_type = 0; /* Deliberately DT_UNKNOWN so materializer never trusts d_type alone */
		memset((uint8_t *)u->buf + pos, 0, rec);
		memcpy((uint8_t *)u->buf + pos, &de, hdr);
		memcpy((uint8_t *)u->buf + pos + hdr, names[idx], nl + 1);
		pos += rec;
		idx++;
		count++;
	}
	for (size_t i = 0; i < n; i++) free(names[i]);
	free(names);
	u->off = (off_t)idx;
	u->resid -= (user_ssize_t)pos;
	*numdirent = count;
	*eofflag = (idx >= n) ? 1 : 0;
	return 0;
}

int vn_getxattr(vnode_t vp, const char *name, uio_t u, size_t *size, int options, vfs_context_t ctx) {
	assert(ctx == &g_kctx);
	assert((options & XATTR_NOSECURITY) != 0);
	if (strcmp(name, "com.apple.rootless") != 0) return ENOATTR;
	struct inode_meta *im = meta_find(vp->ino, false);
	if (!im || !im->has_rootless) return ENOATTR;
	if (size) *size = im->rootless_len;
	if (u != NULL && im->rootless_len > 0) {
		assert((size_t)u->resid >= im->rootless_len);
		memcpy(u->buf, im->rootless_val, im->rootless_len);
		u->resid -= (user_ssize_t)im->rootless_len;
	}
	return 0;
}

int vn_setxattr(vnode_t vp, const char *name, uio_t u, int options, vfs_context_t ctx) {
	assert(ctx == &g_kctx);
	assert((options & XATTR_NOSECURITY) != 0);
	if (vp->mnt->rdonly) return EROFS;
	if (strcmp(name, "com.apple.rootless") != 0) return ENOTSUP;
	struct inode_meta *im = meta_find(vp->ino, true);
	if (im->flags & SF_RESTRICTED) return EPERM;
	size_t n = (size_t)u->resid;
	assert(n <= sizeof(im->rootless_val));
	im->has_rootless = true;
	im->rootless_len = n;
	if (n > 0) memcpy(im->rootless_val, u->buf, n);
	u->resid = 0;
	trace_add("SET_XATTR_ROOTLESS", vp->vpath);
	return 0;
}

int mkdir1at(vfs_context_t ctx, user_addr_t path_u, struct vnode_attr *vap, int fd, enum uio_seg seg) {
	assert(ctx == &g_kctx);
	assert(fd == AT_FDCWD && seg == UIO_SYSSPACE);
	if (maybe_fail("mkdir1at")) return g_fail_errno;
	const char *path = (const char *)(uintptr_t)path_u;
	char hp[MAXPATHLEN];
	mount_t mnt = NULL;
	int err = translate_path(path, hp, sizeof(hp), &mnt);
	if (err) return err;
	if (mnt->rdonly) return EROFS;
	err = check_parent_unrestricted(path);
	if (err) return err;
	mode_t mode = (vap->va_active & VNODE_ATTR_va_mode) ? vap->va_mode : 0755;
	if (mkdir(hp, mode) != 0) return errno;
	struct stat st;
	if (lstat(hp, &st) == 0) {
		struct inode_meta *im = meta_find(st.st_ino, true);
		im->mode = (mode_t)(mode & 07777);
	}
	g_total_mkdir++;
	return 0;
}

int symlinkat_internal(vfs_context_t ctx, user_addr_t target_u, int fd, user_addr_t link_u, enum uio_seg seg) {
	assert(ctx == &g_kctx);
	assert(fd == AT_FDCWD && seg == UIO_SYSSPACE);
	if (maybe_fail("symlinkat_internal")) return g_fail_errno;
	const char *target = (const char *)(uintptr_t)target_u;
	const char *linkp  = (const char *)(uintptr_t)link_u;
	char hp[MAXPATHLEN];
	mount_t mnt = NULL;
	int err = translate_path(linkp, hp, sizeof(hp), &mnt);
	if (err) return err;
	if (mnt->rdonly) return EROFS;
	err = check_parent_unrestricted(linkp);
	if (err) return err;
	if (symlink(target, hp) != 0) return errno;
	struct stat st;
	if (lstat(hp, &st) == 0) {
		struct inode_meta *im = meta_find(st.st_ino, true);
		im->mode = 0755;
	}
	return 0;
}

int unlink1(vfs_context_t ctx, vnode_t start_dvp, user_addr_t path_u, enum uio_seg seg, int flags) {
	assert(ctx == &g_kctx);
	assert(start_dvp == NULLVP && seg == UIO_SYSSPACE && flags == 0);
	if (maybe_fail("unlink1")) return g_fail_errno;
	const char *path = (const char *)(uintptr_t)path_u;
	char hp[MAXPATHLEN];
	mount_t mnt = NULL;
	int err = translate_path(path, hp, sizeof(hp), &mnt);
	if (err) return err;
	if (mnt->rdonly) return EROFS;
	err = check_parent_unrestricted(path);
	if (err) return err;
	struct stat st;
	if (lstat(hp, &st) != 0) return errno;
	struct inode_meta *im = meta_find(st.st_ino, false);
	if (im && (im->flags & SF_RESTRICTED)) return EPERM;
	if (unlink(hp) != 0) return errno;
	return 0;
}

int rmdirat_internal(vfs_context_t ctx, int fd, user_addr_t path_u, enum uio_seg seg, int flags) {
	assert(ctx == &g_kctx);
	assert(fd == AT_FDCWD && seg == UIO_SYSSPACE && flags == 0);
	if (maybe_fail("rmdirat_internal")) return g_fail_errno;
	const char *path = (const char *)(uintptr_t)path_u;
	char hp[MAXPATHLEN];
	mount_t mnt = NULL;
	int err = translate_path(path, hp, sizeof(hp), &mnt);
	if (err) return err;
	if (mnt->rdonly) return EROFS;
	err = check_parent_unrestricted(path);
	if (err) return err;
	struct stat st;
	if (lstat(hp, &st) != 0) return errno;
	struct inode_meta *im = meta_find(st.st_ino, false);
	if (im && (im->flags & SF_RESTRICTED)) return EPERM;
	if (rmdir(hp) != 0) return errno;
	return 0;
}

int renameat_internal(vfs_context_t ctx, int fromfd, user_addr_t from_u, int tofd, user_addr_t to_u, int seg, u_int uflags) {
	assert(ctx == &g_kctx);
	assert(fromfd == AT_FDCWD && tofd == AT_FDCWD && seg == UIO_SYSSPACE);
	assert(uflags == RENAME_SWAP);
	if (maybe_fail("renameat_internal")) return g_fail_errno;
	const char *from = (const char *)(uintptr_t)from_u;
	const char *to   = (const char *)(uintptr_t)to_u;
	char hf[MAXPATHLEN], ht[MAXPATHLEN];
	mount_t mf = NULL, mt = NULL;
	int err = translate_path(from, hf, sizeof(hf), &mf);
	if (err) return err;
	err = translate_path(to, ht, sizeof(ht), &mt);
	if (err) return err;
	if (mf != mt || mf->rdonly) return EXDEV;
	struct stat sf;
	if (lstat(hf, &sf) != 0) return errno;
	struct inode_meta *imf = meta_find(sf.st_ino, false);
	/* Verify Apple.copy root was NOT prematurely marked SF_RESTRICTED before RENAME_SWAP. */
	assert(!(imf && (imf->flags & SF_RESTRICTED)));
	if (renamex_np(hf, ht, RENAME_SWAP) != 0) return errno;
	g_total_rename++;
	trace_add("RENAME_SWAP", to);
	return 0;
}
'''


HOST_HARNESS_TESTS = r'''
/* ===== HOST TEST SUITE ===== */
static void host_mkdir_p(const char *path) {
	char tmp[MAXPATHLEN];
	snprintf(tmp, sizeof(tmp), "%s", path);
	for (char *p = tmp + 1; *p; p++) {
		if (*p == '/') {
			*p = '\0';
			(void)mkdir(tmp, 0755);
			*p = '/';
		}
	}
	(void)mkdir(tmp, 0755);
}

static void host_set_meta(const char *hpath, uid_t uid, gid_t gid, mode_t mode, uint32_t flags) {
	struct stat st;
	assert(lstat(hpath, &st) == 0);
	struct inode_meta *im = meta_find(st.st_ino, true);
	im->uid = uid;
	im->gid = gid;
	im->mode = mode;
	im->flags = flags;
	if (!S_ISLNK(st.st_mode)) {
		assert(chmod(hpath, mode) == 0);
	}
}

static void host_set_rootless(const char *hpath, const char *val) {
	struct stat st;
	assert(lstat(hpath, &st) == 0);
	struct inode_meta *im = meta_find(st.st_ino, true);
	im->has_rootless = true;
	im->rootless_len = val ? strlen(val) : 0;
	if (im->rootless_len > 0) {
		memcpy(im->rootless_val, val, im->rootless_len);
	}
}

static void host_write_file(const char *hpath, const void *data, size_t len) {
	int fd = open(hpath, O_CREAT | O_TRUNC | O_WRONLY, 0644);
	assert(fd >= 0);
	size_t off = 0;
	while (off < len) {
		ssize_t n = write(fd, (const uint8_t *)data + off, len - off);
		assert(n > 0);
		off += (size_t)n;
	}
	close(fd);
}

static void host_read_all(const char *hpath, uint8_t *buf, size_t expected_len) {
	struct stat st;
	assert(lstat(hpath, &st) == 0);
	assert(S_ISREG(st.st_mode));
	assert((size_t)st.st_size == expected_len);
	int fd = open(hpath, O_RDONLY);
	assert(fd >= 0);
	size_t off = 0;
	while (off < expected_len) {
		ssize_t n = read(fd, buf + off, expected_len - off);
		assert(n > 0);
		off += (size_t)n;
	}
	close(fd);
}

static void build_fixture(const char *root, char *sys_dir, char *data_dir,
    char *tmpl_apple, char *data_apple, char *data_copy, const char *rootless_val) {
	snprintf(sys_dir, MAXPATHLEN, "%s/sys", root);
	snprintf(data_dir, MAXPATHLEN, "%s/data", root);
	sim_reset_state(sys_dir, data_dir);

	snprintf(tmpl_apple, MAXPATHLEN, "%s/System/Library/Templates/Data/Library/Apple", sys_dir);
	snprintf(data_apple, MAXPATHLEN, "%s/System/Volumes/Data/Library/Apple", data_dir);
	snprintf(data_copy, MAXPATHLEN, "%s/System/Volumes/Data/Library/Apple.copy", data_dir);

	char data_lib[MAXPATHLEN];
	snprintf(data_lib, sizeof(data_lib), "%s/System/Volumes/Data/Library", data_dir);
	host_mkdir_p(tmpl_apple);
	host_mkdir_p(data_lib);
	host_set_meta(tmpl_apple, 0, 0, 0755, SF_RESTRICTED);
	if (rootless_val != NULL) {
		host_set_rootless(tmpl_apple, rootless_val);
	}

	/* Deep nested bundle hierarchy with mixed SF_RESTRICTED, modes, uid/gid, multi-chunk & compressed files, and symlinks */
	char p[MAXPATHLEN];
	snprintf(p, sizeof(p), "%s/System/Library/CoreServices/XProtect.bundle/Contents/MacOS", tmpl_apple);
	host_mkdir_p(p);
	snprintf(p, sizeof(p), "%s/System", tmpl_apple);
	host_set_meta(p, 0, 0, 0755, SF_RESTRICTED);
	snprintf(p, sizeof(p), "%s/System/Library", tmpl_apple);
	host_set_meta(p, 0, 0, 0755, SF_RESTRICTED);
	snprintf(p, sizeof(p), "%s/System/Library/CoreServices", tmpl_apple);
	host_set_meta(p, 0, 0, 0755, SF_RESTRICTED);
	snprintf(p, sizeof(p), "%s/System/Library/CoreServices/XProtect.bundle", tmpl_apple);
	host_set_meta(p, 0, 0, 0755, SF_RESTRICTED);
	snprintf(p, sizeof(p), "%s/System/Library/CoreServices/XProtect.bundle/Contents", tmpl_apple);
	host_set_meta(p, 0, 0, 0755, SF_RESTRICTED);
	snprintf(p, sizeof(p), "%s/System/Library/CoreServices/XProtect.bundle/Contents/MacOS", tmpl_apple);
	host_set_meta(p, 0, 0, 0755, SF_RESTRICTED);

	/* Unrestricted directory (verify SF_RESTRICTED is NOT spuriously added when absent in source) */
	snprintf(p, sizeof(p), "%s/usr/share", tmpl_apple);
	host_mkdir_p(p);
	snprintf(p, sizeof(p), "%s/usr", tmpl_apple);
	host_set_meta(p, 0, 0, 0755, 0);
	snprintf(p, sizeof(p), "%s/usr/share", tmpl_apple);
	host_set_meta(p, 0, 80, 0750, 0);

	/* 1. Multi-chunk 150 KiB binary (tests >64 KiB loop + UF_COMPRESSED stripping + 0755 exec mode) */
	uint8_t *big = malloc(150000);
	assert(big != NULL);
	for (size_t i = 0; i < 150000; i++) big[i] = (uint8_t)((i * 131 + 17) & 0xff);
	snprintf(p, sizeof(p), "%s/System/Library/CoreServices/XProtect.bundle/Contents/MacOS/XProtect", tmpl_apple);
	host_write_file(p, big, 150000);
	host_set_meta(p, 0, 0, 0755, SF_RESTRICTED | UF_COMPRESSED);
	free(big);

	/* 2. 0-byte file + 0444 read-only file + custom uid/gid */
	snprintf(p, sizeof(p), "%s/System/Library/CoreServices/XProtect.bundle/Contents/empty", tmpl_apple);
	host_write_file(p, "", 0);
	host_set_meta(p, 0, 0, 0644, SF_RESTRICTED);

	snprintf(p, sizeof(p), "%s/usr/share/readonly.crt", tmpl_apple);
	host_write_file(p, "CERT-DATA", 9);
	host_set_meta(p, 501, 20, 0444, 0);

	/* 3. Many sibling files in usr/share to force multi-chunk vnode_readdir64 when g_small_readdir=true */
	for (int i = 0; i < 18; i++) {
		char content[32];
		snprintf(content, sizeof(content), "item-%02d", i);
		snprintf(p, sizeof(p), "%s/usr/share/file_%02d.txt", tmpl_apple, i);
		host_write_file(p, content, strlen(content));
		host_set_meta(p, 0, 0, 0644, SF_RESTRICTED);
	}

	/* 4. Internal symlinks: relative bundle link, parent-relative link, dangling link, circular self-link */
	snprintf(p, sizeof(p), "%s/System/Library/CoreServices/XProtect.bundle/Current", tmpl_apple);
	assert(symlink("Contents/MacOS/XProtect", p) == 0);
	host_set_meta(p, 0, 0, 0755, SF_RESTRICTED);

	snprintf(p, sizeof(p), "%s/usr/share/rel_parent", tmpl_apple);
	assert(symlink("../../System/Library/CoreServices", p) == 0);
	host_set_meta(p, 0, 80, 0755, 0);

	snprintf(p, sizeof(p), "%s/usr/share/dangling", tmpl_apple);
	assert(symlink("does/not/exist", p) == 0);
	host_set_meta(p, 0, 0, 0755, SF_RESTRICTED);

	snprintf(p, sizeof(p), "%s/usr/share/self_loop", tmpl_apple);
	assert(symlink("self_loop", p) == 0);
	host_set_meta(p, 0, 0, 0755, SF_RESTRICTED);

	/* Initial Data/Library/Apple symlink -> sealed template */
	assert(symlink("/System/Library/Templates/Data/Library/Apple", data_apple) == 0);
}

static int trace_index_of(const char *needle) {
	for (int i = 0; i < g_trace_n; i++) {
		if (strcmp(g_trace[i], needle) == 0) return i;
	}
	return -1;
}

static void assert_symlink_intact(const char *data_apple, const char *data_copy) {
	struct stat st;
	assert(lstat(data_apple, &st) == 0);
	assert(S_ISLNK(st.st_mode));
	char target[MAXPATHLEN];
	ssize_t n = readlink(data_apple, target, sizeof(target) - 1);
	assert(n > 0);
	target[n] = '\0';
	assert(strcmp(target, "/System/Library/Templates/Data/Library/Apple") == 0);
	assert(lstat(data_copy, &st) != 0 && errno == ENOENT);
}

static void test_full_materialization_and_idempotency(const char *base) {
	char root[MAXPATHLEN], sys_d[MAXPATHLEN], data_d[MAXPATHLEN];
	char tmpl_a[MAXPATHLEN], data_a[MAXPATHLEN], data_c[MAXPATHLEN], p[MAXPATHLEN];
	snprintf(root, sizeof(root), "%s/t1_full", base);
	build_fixture(root, sys_d, data_d, tmpl_a, data_a, data_c, "");
	g_small_readdir = true;
	g_short_rw = true;

	native_owner_macos_materialize_library_apple();
	assert_no_leaks();

	/* Apple is now a real VDIR, Apple.copy is gone */
	struct stat st;
	assert(lstat(data_a, &st) == 0 && S_ISDIR(st.st_mode));
	assert(lstat(data_c, &st) != 0 && errno == ENOENT);

	/* Root metadata + 0-byte com.apple.rootless xattr + SF_RESTRICTED */
	struct inode_meta *rm = meta_find(st.st_ino, false);
	assert(rm != NULL);
	assert(rm->uid == 0 && rm->gid == 0 && rm->mode == 0755);
	assert(rm->flags == SF_RESTRICTED);
	assert(rm->has_rootless && rm->rootless_len == 0);

	/* Verify 150 KiB binary contents, 0755 mode, SF_RESTRICTED kept, UF_COMPRESSED stripped */
	snprintf(p, sizeof(p), "%s/System/Library/CoreServices/XProtect.bundle/Contents/MacOS/XProtect", data_a);
	uint8_t *got = malloc(150000);
	assert(got != NULL);
	host_read_all(p, got, 150000);
	for (size_t i = 0; i < 150000; i++) assert(got[i] == (uint8_t)((i * 131 + 17) & 0xff));
	free(got);
	assert(lstat(p, &st) == 0);
	struct inode_meta *bm = meta_find(st.st_ino, false);
	assert(bm != NULL && bm->mode == 0755 && bm->flags == SF_RESTRICTED);

	/* Verify 0-byte file and 0444 read-only file with custom uid/gid */
	snprintf(p, sizeof(p), "%s/System/Library/CoreServices/XProtect.bundle/Contents/empty", data_a);
	assert(lstat(p, &st) == 0 && S_ISREG(st.st_mode) && st.st_size == 0);
	assert(meta_find(st.st_ino, false)->flags == SF_RESTRICTED);

	snprintf(p, sizeof(p), "%s/usr/share/readonly.crt", data_a);
	uint8_t cert[9];
	host_read_all(p, cert, 9);
	assert(memcmp(cert, "CERT-DATA", 9) == 0);
	assert(lstat(p, &st) == 0);
	struct inode_meta *cm = meta_find(st.st_ino, false);
	assert(cm != NULL && cm->uid == 501 && cm->gid == 20 && cm->mode == 0444 && cm->flags == 0);

	/* Verify unrestricted dir stayed unrestricted */
	snprintf(p, sizeof(p), "%s/usr/share", data_a);
	assert(lstat(p, &st) == 0 && S_ISDIR(st.st_mode));
	struct inode_meta *um = meta_find(st.st_ino, false);
	assert(um != NULL && um->uid == 0 && um->gid == 80 && um->mode == 0750 && um->flags == 0);

	/* Verify all 18 multi-chunk sibling files */
	for (int i = 0; i < 18; i++) {
		char exp[32];
		uint8_t act[32];
		snprintf(exp, sizeof(exp), "item-%02d", i);
		snprintf(p, sizeof(p), "%s/usr/share/file_%02d.txt", data_a, i);
		host_read_all(p, act, strlen(exp));
		assert(memcmp(act, exp, strlen(exp)) == 0);
	}

	/* Verify all 4 symlinks preserved verbatim (NOT followed) with flags */
	const struct { const char *rel; const char *target; uint32_t fl; } links[] = {
		{ "System/Library/CoreServices/XProtect.bundle/Current", "Contents/MacOS/XProtect", SF_RESTRICTED },
		{ "usr/share/rel_parent", "../../System/Library/CoreServices", 0 },
		{ "usr/share/dangling", "does/not/exist", SF_RESTRICTED },
		{ "usr/share/self_loop", "self_loop", SF_RESTRICTED },
	};
	for (size_t i = 0; i < sizeof(links) / sizeof(links[0]); i++) {
		char lt[MAXPATHLEN];
		snprintf(p, sizeof(p), "%s/%s", data_a, links[i].rel);
		assert(lstat(p, &st) == 0 && S_ISLNK(st.st_mode));
		ssize_t ln = readlink(p, lt, sizeof(lt) - 1);
		assert(ln > 0);
		lt[ln] = '\0';
		assert(strcmp(lt, links[i].target) == 0);
		assert(meta_find(st.st_ino, false)->flags == links[i].fl);
	}

	/* Verify strict bottom-up SF_RESTRICTED ordering + RENAME_SWAP before root SF_RESTRICTED */
	int idx_xattr  = trace_index_of("SET_XATTR_ROOTLESS:/System/Volumes/Data/Library/Apple.copy");
	int idx_macos  = trace_index_of("SET_RESTRICTED_DIR:/System/Volumes/Data/Library/Apple.copy/System/Library/CoreServices/XProtect.bundle/Contents/MacOS");
	int idx_cont   = trace_index_of("SET_RESTRICTED_DIR:/System/Volumes/Data/Library/Apple.copy/System/Library/CoreServices/XProtect.bundle/Contents");
	int idx_bundle = trace_index_of("SET_RESTRICTED_DIR:/System/Volumes/Data/Library/Apple.copy/System/Library/CoreServices/XProtect.bundle");
	int idx_cs     = trace_index_of("SET_RESTRICTED_DIR:/System/Volumes/Data/Library/Apple.copy/System/Library/CoreServices");
	int idx_lib    = trace_index_of("SET_RESTRICTED_DIR:/System/Volumes/Data/Library/Apple.copy/System/Library");
	int idx_sys    = trace_index_of("SET_RESTRICTED_DIR:/System/Volumes/Data/Library/Apple.copy/System");
	int idx_swap   = trace_index_of("RENAME_SWAP:/System/Volumes/Data/Library/Apple");
	int idx_root   = trace_index_of("SET_RESTRICTED_DIR:/System/Volumes/Data/Library/Apple");
	assert(idx_xattr >= 0 && idx_macos > idx_xattr);
	assert(idx_macos < idx_cont && idx_cont < idx_bundle && idx_bundle < idx_cs && idx_cs < idx_lib && idx_lib < idx_sys);
	assert(idx_sys < idx_swap && idx_swap < idx_root);
	assert(trace_index_of("SET_RESTRICTED_DIR:/System/Volumes/Data/Library/Apple.copy") == -1);

	/* Idempotent second boot: add a user CLT marker inside Apple/usr and re-run */
	snprintf(p, sizeof(p), "%s/usr/clt_marker", data_a);
	host_write_file(p, "CLT-OK", 6);
	int prev_kalloc = g_total_kalloc, prev_mkdir = g_total_mkdir, prev_rename = g_total_rename, prev_writes = g_total_copy_writes;
	native_owner_macos_materialize_library_apple();
	assert_no_leaks();
	assert(g_total_kalloc == prev_kalloc);
	assert(g_total_mkdir == prev_mkdir);
	assert(g_total_rename == prev_rename);
	assert(g_total_copy_writes == prev_writes);
	uint8_t mk[6];
	host_read_all(p, mk, 6);
	assert(memcmp(mk, "CLT-OK", 6) == 0);
}

static void test_nonempty_rootless_xattr_and_restricted_orig_symlink(const char *base) {
	char root[MAXPATHLEN], sys_d[MAXPATHLEN], data_d[MAXPATHLEN];
	char tmpl_a[MAXPATHLEN], data_a[MAXPATHLEN], data_c[MAXPATHLEN];
	snprintf(root, sizeof(root), "%s/t2_xattr_rsym", base);
	build_fixture(root, sys_d, data_d, tmpl_a, data_a, data_c, "AppleCustomStorageClass");
	/* Original symlink itself has SF_RESTRICTED set */
	host_set_meta(data_a, 0, 0, 0755, SF_RESTRICTED);

	native_owner_macos_materialize_library_apple();
	assert_no_leaks();

	struct stat st;
	assert(lstat(data_a, &st) == 0 && S_ISDIR(st.st_mode));
	assert(lstat(data_c, &st) != 0 && errno == ENOENT);
	struct inode_meta *rm = meta_find(st.st_ino, false);
	assert(rm != NULL && rm->has_rootless);
	assert(rm->rootless_len == strlen("AppleCustomStorageClass"));
	assert(memcmp(rm->rootless_val, "AppleCustomStorageClass", rm->rootless_len) == 0);
}

static void test_post_swap_crash_recovery(const char *base) {
	char root[MAXPATHLEN], sys_d[MAXPATHLEN], data_d[MAXPATHLEN];
	char tmpl_a[MAXPATHLEN], data_a[MAXPATHLEN], data_c[MAXPATHLEN], p[MAXPATHLEN];
	snprintf(root, sizeof(root), "%s/t3_crash_rec", base);
	build_fixture(root, sys_d, data_d, tmpl_a, data_a, data_c, "");

	/* Simulate crash immediately after RENAME_SWAP: Apple is already VDIR (without SF_RESTRICTED yet),
	 * Apple.copy is the swapped-out old symlink (with SF_RESTRICTED). */
	assert(unlink(data_a) == 0);
	assert(mkdir(data_a, 0755) == 0);
	host_set_meta(data_a, 0, 0, 0755, 0);
	snprintf(p, sizeof(p), "%s/existing", data_a);
	host_write_file(p, "KEEP", 4);
	assert(symlink("/System/Library/Templates/Data/Library/Apple", data_c) == 0);
	host_set_meta(data_c, 0, 0, 0755, SF_RESTRICTED);

	native_owner_macos_materialize_library_apple();
	assert_no_leaks();

	struct stat st;
	assert(lstat(data_a, &st) == 0 && S_ISDIR(st.st_mode));
	assert(meta_find(st.st_ino, false)->flags == SF_RESTRICTED);
	assert(lstat(data_c, &st) != 0 && errno == ENOENT);
	assert(g_total_kalloc == 0); /* Did not re-copy tree */
	uint8_t keep[4];
	host_read_all(p, keep, 4);
	assert(memcmp(keep, "KEEP", 4) == 0);
}

static void test_stale_copy_cleanup(const char *base) {
	char root[MAXPATHLEN], sys_d[MAXPATHLEN], data_d[MAXPATHLEN];
	char tmpl_a[MAXPATHLEN], data_a[MAXPATHLEN], data_c[MAXPATHLEN], p[MAXPATHLEN];

	/* 4a: Stale nested VDIR Apple.copy with SF_RESTRICTED on dirs, files, and symlinks */
	snprintf(root, sizeof(root), "%s/t4a_stale_dir", base);
	build_fixture(root, sys_d, data_d, tmpl_a, data_a, data_c, "");
	snprintf(p, sizeof(p), "%s/old_dir/nested", data_c);
	host_mkdir_p(p);
	snprintf(p, sizeof(p), "%s/old_dir/nested/junk.bin", data_c);
	host_write_file(p, "STALE", 5);
	host_set_meta(p, 0, 0, 0644, SF_RESTRICTED);
	snprintf(p, sizeof(p), "%s/old_dir/old_lnk", data_c);
	assert(symlink("broken", p) == 0);
	host_set_meta(p, 0, 0, 0755, SF_RESTRICTED);
	snprintf(p, sizeof(p), "%s/old_dir/nested", data_c);
	host_set_meta(p, 0, 0, 0755, SF_RESTRICTED);
	snprintf(p, sizeof(p), "%s/old_dir", data_c);
	host_set_meta(p, 0, 0, 0755, SF_RESTRICTED);
	host_set_meta(data_c, 0, 0, 0755, SF_RESTRICTED);

	native_owner_macos_materialize_library_apple();
	assert_no_leaks();
	struct stat st;
	assert(lstat(data_a, &st) == 0 && S_ISDIR(st.st_mode));
	assert(lstat(data_c, &st) != 0 && errno == ENOENT);
	snprintf(p, sizeof(p), "%s/old_dir", data_a);
	assert(lstat(p, &st) != 0 && errno == ENOENT);

	/* 4b: Stale VREG Apple.copy with SF_RESTRICTED */
	snprintf(root, sizeof(root), "%s/t4b_stale_file", base);
	build_fixture(root, sys_d, data_d, tmpl_a, data_a, data_c, "");
	host_write_file(data_c, "STALE-FILE", 10);
	host_set_meta(data_c, 0, 0, 0644, SF_RESTRICTED);

	native_owner_macos_materialize_library_apple();
	assert_no_leaks();
	assert(lstat(data_a, &st) == 0 && S_ISDIR(st.st_mode));
	assert(lstat(data_c, &st) != 0 && errno == ENOENT);
}

static void test_fault_injection_rollbacks(const char *base) {
	/* First measure how many vnode_setattr calls happen before the 3rd Pass-2 subdir SF_RESTRICTED. */
	int pass2_setattr_hit = 0;
	{
		char root[MAXPATHLEN], sys_d[MAXPATHLEN], data_d[MAXPATHLEN];
		char tmpl_a[MAXPATHLEN], data_a[MAXPATHLEN], data_c[MAXPATHLEN];
		snprintf(root, sizeof(root), "%s/t5_probe", base);
		build_fixture(root, sys_d, data_d, tmpl_a, data_a, data_c, "");
		/* Count vnode_setattr calls during Pass 1 + 2 Pass-2 subdir locks */
		g_fail_op = "vnode_setattr";
		g_fail_after = 99999; /* never fail, just count */
		native_owner_macos_materialize_library_apple();
		assert_no_leaks();
		/* Total vnode_setattr = Pass 1 dirs+files+links + 6 Pass 2 subdirs + 1 post-swap root.
		 * Failing 3 calls before total hits right in the middle of Pass 2 (after 3+ subdirs are SF_RESTRICTED). */
		assert(g_op_hits > 10);
		pass2_setattr_hit = g_op_hits - 3;
	}

	const struct { const char *tag; const char *op; int after; int err; bool expect_pass2_clear; } cases[] = {
		{ "kalloc_oom",      "kalloc_data",        1, ENOMEM, false },
		{ "mkdir_root",      "mkdir1at",           1, ENOSPC, false },
		{ "mkdir_nested",    "mkdir1at",           4, ENOSPC, false },
		{ "open_dst",        "vnode_open",         3, ENOSPC, false },
		{ "read_mid",        "VNOP_READ",          2, EIO,    false },
		{ "write_mid",       "VNOP_WRITE",         2, ENOSPC, false },
		{ "readlink_fail",   "VNOP_READLINK",      2, EIO,    false },
		{ "symlink_fail",    "symlinkat_internal", 2, ENOSPC, false },
		{ "setattr_pass2",   "vnode_setattr",      pass2_setattr_hit, EIO, true },
		{ "rename_swap",     "renameat_internal",  1, EIO,    true  },
	};
	for (size_t i = 0; i < sizeof(cases) / sizeof(cases[0]); i++) {
		char root[MAXPATHLEN], sys_d[MAXPATHLEN], data_d[MAXPATHLEN];
		char tmpl_a[MAXPATHLEN], data_a[MAXPATHLEN], data_c[MAXPATHLEN];
		snprintf(root, sizeof(root), "%s/t5_fault_%s", base, cases[i].tag);
		build_fixture(root, sys_d, data_d, tmpl_a, data_a, data_c, "");
		g_fail_op = cases[i].op;
		g_fail_after = cases[i].after;
		g_fail_errno = cases[i].err;

		native_owner_macos_materialize_library_apple();
		assert_no_leaks();
		assert(g_op_hits >= cases[i].after); /* Prove fault actually fired */
		if (cases[i].expect_pass2_clear) {
			/* Prove deeper subdirs had SF_RESTRICTED set before fault and cleared during rollback */
			int saw_set_dir = 0, saw_clear = 0;
			for (int t = 0; t < g_trace_n; t++) {
				if (strncmp(g_trace[t], "SET_RESTRICTED_DIR:", 19) == 0) saw_set_dir++;
				if (strncmp(g_trace[t], "CLEAR_RESTRICTED:", 17) == 0) saw_clear++;
			}
			assert(saw_set_dir >= 2);
			assert(saw_clear >= saw_set_dir);
		}
		assert_symlink_intact(data_a, data_c);
	}
}

static void test_unsupported_vtype_and_guards(const char *base) {
	char root[MAXPATHLEN], sys_d[MAXPATHLEN], data_d[MAXPATHLEN];
	char tmpl_a[MAXPATHLEN], data_a[MAXPATHLEN], data_c[MAXPATHLEN], p[MAXPATHLEN];
	struct stat st;

	/* 6a: Unsupported VFIFO in template triggers rollback and preserves symlink */
	snprintf(root, sizeof(root), "%s/t6a_vfifo", base);
	build_fixture(root, sys_d, data_d, tmpl_a, data_a, data_c, "");
	snprintf(p, sizeof(p), "%s/usr/share/bad_fifo", tmpl_a);
	assert(mkfifo(p, 0644) == 0);
	native_owner_macos_materialize_library_apple();
	assert_no_leaks();
	assert_symlink_intact(data_a, data_c);

	/* 6b: Boot-arg opt-out materialize-library-apple=0 */
	snprintf(root, sizeof(root), "%s/t6b_bootarg", base);
	build_fixture(root, sys_d, data_d, tmpl_a, data_a, data_c, "");
	g_bootarg_present = true;
	g_bootarg_val = 0;
	native_owner_macos_materialize_library_apple();
	assert_no_leaks();
	assert(g_total_kalloc == 0);
	assert_symlink_intact(data_a, data_c);

	/* 6c: Missing Data/Library/Apple */
	snprintf(root, sizeof(root), "%s/t6c_missing_dst", base);
	build_fixture(root, sys_d, data_d, tmpl_a, data_a, data_c, "");
	assert(unlink(data_a) == 0);
	native_owner_macos_materialize_library_apple();
	assert_no_leaks();
	assert(g_total_kalloc == 0);
	assert(lstat(data_a, &st) != 0 && errno == ENOENT);

	/* 6d: Data/Library/Apple is VREG (not VDIR/VLNK) */
	snprintf(root, sizeof(root), "%s/t6d_dst_vreg", base);
	build_fixture(root, sys_d, data_d, tmpl_a, data_a, data_c, "");
	assert(unlink(data_a) == 0);
	host_write_file(data_a, "REG", 3);
	native_owner_macos_materialize_library_apple();
	assert_no_leaks();
	assert(g_total_kalloc == 0);
	assert(lstat(data_a, &st) == 0 && S_ISREG(st.st_mode));

	/* 6e: Template missing */
	snprintf(root, sizeof(root), "%s/t6e_missing_src", base);
	build_fixture(root, sys_d, data_d, tmpl_a, data_a, data_c, "");
	snprintf(g_sys_base, sizeof(g_sys_base), "%s/nonexistent_sys", root);
	native_owner_macos_materialize_library_apple();
	assert_no_leaks();
	assert(g_total_kalloc == 0);
	assert_symlink_intact(data_a, data_c);

	/* 6f: Template on same mount as Data */
	snprintf(root, sizeof(root), "%s/t6f_same_mnt", base);
	build_fixture(root, sys_d, data_d, tmpl_a, data_a, data_c, "");
	g_same_mount = true;
	native_owner_macos_materialize_library_apple();
	assert_no_leaks();
	assert(g_total_kalloc == 0);
	assert_symlink_intact(data_a, data_c);

	/* 6g: Template is not a VDIR (is VREG) */
	snprintf(root, sizeof(root), "%s/t6g_src_vreg", base);
	build_fixture(root, sys_d, data_d, tmpl_a, data_a, data_c, "");
	snprintf(p, sizeof(p), "%s/alt_sys/System/Library/Templates/Data/Library", root);
	host_mkdir_p(p);
	snprintf(p, sizeof(p), "%s/alt_sys/System/Library/Templates/Data/Library/Apple", root);
	host_write_file(p, "NOT-A-DIR", 9);
	snprintf(g_sys_base, sizeof(g_sys_base), "%s/alt_sys", root);
	native_owner_macos_materialize_library_apple();
	assert_no_leaks();
	assert(g_total_kalloc == 0);
	assert_symlink_intact(data_a, data_c);
}

int main(int argc, char **argv) {
	assert(argc == 2);
	test_full_materialization_and_idempotency(argv[1]);
	test_nonempty_rootless_xattr_and_restricted_orig_symlink(argv[1]);
	test_post_swap_crash_recovery(argv[1]);
	test_stale_copy_cleanup(argv[1]);
	test_fault_injection_rollbacks(argv[1]);
	test_unsupported_vtype_and_guards(argv[1]);
	printf("ALL MATERIALIZE_LIBRARY_APPLE HOST TESTS PASSED\n");
	return 0;
}
'''


class Macos27MaterializeLibraryAppleTest(unittest.TestCase):
    def test_patch_wiring_and_structure(self):
        self.assertTrue(PATCH.is_file(), f'missing patch: {PATCH}')
        entries = [
            line.strip()
            for line in SERIES.read_text().splitlines()
            if line.strip() and not line.strip().startswith('#')
        ]
        self.assertEqual(
            entries.count('../xnu-12377/macos-materialize-library-apple.patch'),
            1,
            'macos-materialize-library-apple.patch must appear exactly once in patches/xnu/series',
        )

        text = PATCH.read_text()
        diff_body = text[text.index('diff --git'):]
        for marker in (
            '--- a/bsd/kern/kern_exec.c',
            '+++ b/bsd/kern/kern_exec.c',
            '--- a/bsd/vfs/vfs_syscalls.c',
            '+++ b/bsd/vfs/vfs_syscalls.c',
            'native_owner_macos_materialize_library_apple(',
            'vfs_context_kernel()',
            'RENAME_SWAP',
            'XATTR_NOSECURITY',
            'kalloc_data(',
            'kfree_data(',
            '__DATA_CONST,__const',
            'int mkdir1at(',
            'int symlinkat_internal(',
            'int renameat_internal(',
            'int rmdirat_internal(',
        ):
            self.assertIn(marker, diff_body)

        # Must never mutate csr_config or use initproc's user-labeled vfs_context_current()
        added_ke = extract_kern_exec_materializer()
        self.assertNotIn('csr_config', added_ke)
        self.assertNotIn('vfs_context_current', added_ke)
        self.assertNotIn('panic(', added_ke)

    def test_arm64e_macho_segment_budget(self):
        fn_src = extract_kern_exec_materializer()
        src = (
            KERNEL_STUB_HEADER
            + '\n'
            + fn_src
            + '\nvoid mla_keep_entry(void) { native_owner_macos_materialize_library_apple(); }\n'
        )
        with tempfile.TemporaryDirectory(prefix='mla-size-') as td:
            c_path = Path(td) / 'mla.c'
            o_path = Path(td) / 'mla.o'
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
                    '-Wformat-security',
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

        # 0 B in __DATA (no mutable globals; com.apple.kernel has only +120 B __DATA slack)
        data_bytes = sum(v for (seg, _), v in sections.items() if seg == '__DATA')
        self.assertEqual(data_bytes, 0, f'expected 0 B in __DATA, got {data_bytes} B:\n{size_out}')

        # 0 B in __TEXT,__cstring (all strings must live in __DATA_CONST,__const)
        cstring_bytes = sections.get(('__TEXT', '__cstring'), 0)
        self.assertEqual(cstring_bytes, 0, f'expected 0 B in __TEXT,__cstring, got {cstring_bytes} B:\n{size_out}')

        # Strings placed in __DATA_CONST,__const
        dc_bytes = sections.get(('__DATA_CONST', '__const'), 0)
        self.assertGreater(dc_bytes, 0, f'expected strings in __DATA_CONST,__const:\n{size_out}')

        # Compact code size (__text lands in __TEXT_EXEC in XNU)
        text_bytes = sections.get(('__TEXT', '__text'), 0)
        self.assertGreater(text_bytes, 0)
        self.assertLessEqual(text_bytes, 4600, f'expected compact __text <= 4600 B, got {text_bytes} B:\n{size_out}')

    def test_host_vfs_state_machine_asan_ubsan(self):
        fn_src = extract_kern_exec_materializer()
        driver_src = HOST_HARNESS_PREFIX + '\n' + fn_src + '\n' + HOST_HARNESS_TESTS
        with tempfile.TemporaryDirectory(prefix='mla-host-') as td:
            td_path = Path(td)
            c_path = td_path / 'mla_host_test.c'
            exe_path = td_path / 'mla_host_test'
            work_root = td_path / 'fixtures'
            work_root.mkdir()
            c_path.write_text(driver_src)

            subprocess.run(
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
                check=True,
            )
            res = subprocess.run(
                [str(exe_path), str(work_root)],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn('ALL MATERIALIZE_LIBRARY_APPLE HOST TESTS PASSED', res.stdout)


if __name__ == '__main__':
    unittest.main()
