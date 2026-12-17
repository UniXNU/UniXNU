// SPDX-License-Identifier: BSD-2-Clause-Patent
// Android Bionic AArch64 -> Darwin libSystem ABI translation & symbol resolver.

#ifndef UNIXNU_COREFP_BIONIC_SHIM_H
#define UNIXNU_COREFP_BIONIC_SHIM_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

// Linux AArch64 (asm-generic/stat.h) 128-byte struct stat layout expected by Bionic.
typedef struct corefp_linux_stat {
    uint64_t st_dev;
    uint64_t st_ino;
    uint32_t st_mode;
    uint32_t st_nlink;
    uint32_t st_uid;
    uint32_t st_gid;
    uint64_t st_rdev;
    uint64_t __pad1;
    int64_t st_size;
    int32_t st_blksize;
    int32_t __pad2;
    int64_t st_blocks;
    int64_t st_atime_sec;
    int64_t st_atime_nsec;
    int64_t st_mtime_sec;
    int64_t st_mtime_nsec;
    int64_t st_ctime_sec;
    int64_t st_ctime_nsec;
    uint32_t __unused4;
    uint32_t __unused5;
} corefp_linux_stat_t;

_Static_assert(sizeof(corefp_linux_stat_t) == 128, "Linux AArch64 struct stat must be 128 bytes");
_Static_assert(offsetof(corefp_linux_stat_t, st_ino) == 8, "st_ino offset mismatch");
_Static_assert(offsetof(corefp_linux_stat_t, st_mode) == 16, "st_mode offset mismatch");
_Static_assert(offsetof(corefp_linux_stat_t, st_nlink) == 20, "st_nlink offset mismatch");
_Static_assert(offsetof(corefp_linux_stat_t, st_size) == 48, "st_size offset mismatch");
_Static_assert(offsetof(corefp_linux_stat_t, st_blocks) == 64, "st_blocks offset mismatch");
_Static_assert(offsetof(corefp_linux_stat_t, st_mtime_sec) == 88, "st_mtime_sec offset mismatch");

// Linux AArch64 struct timeval (16 bytes; tv_usec is 64-bit long on LP64 Linux vs 32-bit on Darwin).
typedef struct corefp_linux_timeval {
    int64_t tv_sec;
    int64_t tv_usec;
} corefp_linux_timeval_t;

// Linux AArch64 va_list representation (AAPCS64 §7.1.4).
typedef struct corefp_linux_va_list {
    void *__stack;
    void *__gr_top;
    void *__vr_top;
    int __gr_offs;
    int __vr_offs;
} corefp_linux_va_list_t;

// Initialize stack canary, AT_RANDOM bytes, and default ADI root. Safe to call repeatedly.
void corefp_bionic_init(void);

// Configure the root directory where Android ADI / app storage paths are redirected.
// Returns 0 on success, -1 on invalid path.
int corefp_bionic_set_adi_root(const char *root_path);
const char *corefp_bionic_get_adi_root(void);

// Translate a guest path, redirecting Android ADI/data prefixes under adi_root and rejecting '..' escapes.
// Returns 0 on success, -1 if rejected or out of buffer space.
int corefp_bionic_translate_path(const char *guest_path, char *out_path, size_t out_size);

// Forward declaration for guest ELF module registration (dlopen/dlsym/sibling resolution).
typedef struct corefp_elf_module corefp_elf_module_t;

// Configure directory searched when guest ELF calls dlopen("libFoo.so", ...).
int corefp_bionic_set_lib_dir(const char *dir_path);
const char *corefp_bionic_get_lib_dir(void);

// Register/unregister a loaded guest ELF module so dlsym() and sibling ELF imports resolve to it.
int corefp_bionic_register_module(const char *path, corefp_elf_module_t *mod, bool owned_by_registry);
void corefp_bionic_unregister_module(corefp_elf_module_t *mod);
void corefp_bionic_unload_dlopen_modules(void);

// ELF symbol resolver matching corefp_elf_resolver_fn.
// Checks registered guest ELF modules first, then returns x18-restoring trampoline entry points
// for Bionic libc functions or data addresses for data symbols.
void *corefp_bionic_resolve_symbol(const char *name, void *user_ctx);

// Release any remaining allocated Darwin pthread sync wrappers (called on clean shutdown/unload).
void corefp_bionic_cleanup_sync_objects(void);

#ifdef __cplusplus
}
#endif

#endif  // UNIXNU_COREFP_BIONIC_SHIM_H
