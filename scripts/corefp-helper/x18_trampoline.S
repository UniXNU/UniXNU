// SPDX-License-Identifier: BSD-2-Clause-Patent
// Pure-arm64 (non-arm64e) Darwin <-> Linux AArch64 x18 trampolines.

.text

// uint64_t corefp_x18_read_current(void)
.globl _corefp_x18_read_current
.p2align 2
_corefp_x18_read_current:
    mov     x0, x18
    ret

// uint64_t corefp_x18_call8(void *fn,
//                           uint64_t a0, uint64_t a1, uint64_t a2, uint64_t a3,
//                           uint64_t a4, uint64_t a5, uint64_t a6, uint64_t a7)
// On Darwin/AAPCS64 entry: x0=fn, x1=a0 .. x7=a6, [sp,#0]=a7.
.globl _corefp_x18_call8
.p2align 2
_corefp_x18_call8:
    ldr     x9, [sp, #0]
    sub     sp, sp, #112
    stp     x29, x30, [sp, #0]
    stp     x19, x20, [sp, #16]
    stp     x1, x2, [sp, #32]
    stp     x3, x4, [sp, #48]
    stp     x5, x6, [sp, #64]
    stp     x7, x9, [sp, #80]
    mov     x29, sp

    mov     x19, x0
    mov     x20, x18

    // Record Darwin's x18 for this thread while Darwin's x18 is still valid.
    mov     x0, x20
    bl      _corefp_x18_slot_push

    // Load guest arguments a0..a7 into x0..x7 and call Linux AArch64 ELF code.
    ldp     x0, x1, [sp, #32]
    ldp     x2, x3, [sp, #48]
    ldp     x4, x5, [sp, #64]
    ldp     x6, x7, [sp, #80]
    blr     x19

    // Restore Darwin's x18 immediately before invoking any Darwin C code.
    mov     x18, x20
    stp     x0, x1, [sp, #96]
    bl      _corefp_x18_slot_pop
    ldp     x0, x1, [sp, #96]

    ldp     x19, x20, [sp, #16]
    ldp     x29, x30, [sp, #0]
    add     sp, sp, #112
    ret

// uint64_t corefp_x18_call_with_sentinel(void *fn,
//                                        uint64_t a0, uint64_t a1,
//                                        uint64_t sentinel_x18,
//                                        uint64_t *out_x18_after)
.globl _corefp_x18_call_with_sentinel
.p2align 2
_corefp_x18_call_with_sentinel:
    sub     sp, sp, #48
    stp     x29, x30, [sp, #0]
    stp     x19, x20, [sp, #16]
    str     x21, [sp, #32]
    mov     x29, sp

    mov     x19, x18
    mov     x20, x4
    mov     x21, x3

    // Install sentinel value in x18, then invoke corefp_x18_call8.
    mov     x18, x21
    sub     sp, sp, #16
    str     xzr, [sp, #0]
    mov     x3, #0
    mov     x4, #0
    mov     x5, #0
    mov     x6, #0
    mov     x7, #0
    bl      _corefp_x18_call8
    add     sp, sp, #16

    cbz     x20, 1f
    str     x18, [x20]
1:
    mov     x18, x19

    ldr     x21, [sp, #32]
    ldp     x19, x20, [sp, #16]
    ldp     x29, x30, [sp, #0]
    add     sp, sp, #48
    ret

// Shared lock-free x18 restoration macro used by both standard and variadic
// callback trampolines. Clobbers ONLY x9, x10, x11, x12, x13, x14.
// Preserves x0..x8, x16, x17, q0..q7.
.macro RESTORE_DARWIN_X18_FROM_SLOTS
    mrs     x9, tpidrro_el0
    and     x9, x9, #~7
    adrp    x10, _g_corefp_x18_slots@PAGE
    add     x10, x10, _g_corefp_x18_slots@PAGEOFF
    mov     w11, #64
90:
    ldar    x12, [x10]
    cmp     x12, x9
    b.ne    91f
    add     x13, x10, #16
    ldar    x14, [x13]
    cbz     x14, 91f
    ldr     x18, [x10, #8]
    b       92f
91:
    add     x10, x10, #32
    subs    w11, w11, #1
    b.ne    90b
    mov     x18, #0
92:
.endm

// Standard Guest (Linux ELF) -> Host (Darwin Bionic Shim) callback bridge.
// Input: x16 = target C shim function; x0..x7, x8, q0..q7 = guest args.
.p2align 2
L_corefp_x18_callback_common:
    stp     x29, x30, [sp, #-32]!
    str     x18, [sp, #16]
    mov     x29, sp

    RESTORE_DARWIN_X18_FROM_SLOTS
    blr     x16

    ldr     x18, [sp, #16]
    ldp     x29, x30, [sp], #32
    ret

// Variadic Guest (Linux AAPCS64 ELF) -> Host (Darwin C handler) callback bridge.
// Captures x0..x7, d0..d7, and caller SP into corefp_aapcs64_va_frame_t on stack,
// restores Darwin's x18, and invokes x16(const corefp_aapcs64_va_frame_t *frame).
.p2align 2
L_corefp_x18_variadic_common:
    mov     x17, sp
    sub     sp, sp, #176
    stp     x0, x1, [sp, #0]
    stp     x2, x3, [sp, #16]
    stp     x4, x5, [sp, #32]
    stp     x6, x7, [sp, #48]
    stp     d0, d1, [sp, #64]
    stp     d2, d3, [sp, #80]
    stp     d4, d5, [sp, #96]
    stp     d6, d7, [sp, #112]
    str     x17, [sp, #128]
    str     x18, [sp, #136]
    stp     x29, x30, [sp, #144]
    add     x29, sp, #144

    RESTORE_DARWIN_X18_FROM_SLOTS
    mov     x0, sp
    blr     x16

    ldr     x18, [sp, #136]
    ldp     x29, x30, [sp, #144]
    add     sp, sp, #176
    ret

.macro COREFP_SHIM_TRAMP tramp_name, c_target
.globl _\tramp_name
.p2align 2
_\tramp_name:
    adrp    x16, _\c_target@PAGE
    add     x16, x16, _\c_target@PAGEOFF
    b       L_corefp_x18_callback_common
.endm

.macro COREFP_VA_TRAMP tramp_name, c_target
.globl _\tramp_name
.p2align 2
_\tramp_name:
    adrp    x16, _\c_target@PAGE
    add     x16, x16, _\c_target@PAGEOFF
    b       L_corefp_x18_variadic_common
.endm

// Errno & diagnostics
COREFP_SHIM_TRAMP corefp_tramp___errno,               corefp_shim___errno
COREFP_SHIM_TRAMP corefp_tramp___stack_chk_fail,      corefp_shim___stack_chk_fail
COREFP_SHIM_TRAMP corefp_tramp___android_log_write,   corefp_shim___android_log_write
COREFP_SHIM_TRAMP corefp_tramp___android_log_vprint,  corefp_shim___android_log_vprint
COREFP_VA_TRAMP   corefp_tramp___android_log_print,   corefp_shim___android_log_print_va
COREFP_SHIM_TRAMP corefp_tramp_android_set_abort_message, corefp_shim_android_set_abort_message
COREFP_SHIM_TRAMP corefp_tramp_openlog,               corefp_shim_openlog
COREFP_VA_TRAMP   corefp_tramp_syslog,                corefp_shim_syslog_va
COREFP_SHIM_TRAMP corefp_tramp_closelog,              corefp_shim_closelog

// Threading (pthread_*)
COREFP_SHIM_TRAMP corefp_tramp_pthread_mutex_init,        corefp_shim_pthread_mutex_init
COREFP_SHIM_TRAMP corefp_tramp_pthread_mutex_destroy,     corefp_shim_pthread_mutex_destroy
COREFP_SHIM_TRAMP corefp_tramp_pthread_mutex_lock,        corefp_shim_pthread_mutex_lock
COREFP_SHIM_TRAMP corefp_tramp_pthread_mutex_trylock,     corefp_shim_pthread_mutex_trylock
COREFP_SHIM_TRAMP corefp_tramp_pthread_mutex_unlock,      corefp_shim_pthread_mutex_unlock
COREFP_SHIM_TRAMP corefp_tramp_pthread_mutexattr_init,    corefp_shim_pthread_mutexattr_init
COREFP_SHIM_TRAMP corefp_tramp_pthread_mutexattr_destroy, corefp_shim_pthread_mutexattr_destroy
COREFP_SHIM_TRAMP corefp_tramp_pthread_mutexattr_settype, corefp_shim_pthread_mutexattr_settype
COREFP_SHIM_TRAMP corefp_tramp_pthread_cond_init,         corefp_shim_pthread_cond_init
COREFP_SHIM_TRAMP corefp_tramp_pthread_cond_destroy,      corefp_shim_pthread_cond_destroy
COREFP_SHIM_TRAMP corefp_tramp_pthread_cond_wait,         corefp_shim_pthread_cond_wait
COREFP_SHIM_TRAMP corefp_tramp_pthread_cond_timedwait,    corefp_shim_pthread_cond_timedwait
COREFP_SHIM_TRAMP corefp_tramp_pthread_cond_signal,       corefp_shim_pthread_cond_signal
COREFP_SHIM_TRAMP corefp_tramp_pthread_cond_broadcast,    corefp_shim_pthread_cond_broadcast
COREFP_SHIM_TRAMP corefp_tramp_pthread_key_create,        corefp_shim_pthread_key_create
COREFP_SHIM_TRAMP corefp_tramp_pthread_key_delete,        corefp_shim_pthread_key_delete
COREFP_SHIM_TRAMP corefp_tramp_pthread_getspecific,       corefp_shim_pthread_getspecific
COREFP_SHIM_TRAMP corefp_tramp_pthread_setspecific,       corefp_shim_pthread_setspecific
COREFP_SHIM_TRAMP corefp_tramp_pthread_once,              corefp_shim_pthread_once
COREFP_SHIM_TRAMP corefp_tramp_pthread_create,            corefp_shim_pthread_create
COREFP_SHIM_TRAMP corefp_tramp_pthread_join,              corefp_shim_pthread_join
COREFP_SHIM_TRAMP corefp_tramp_pthread_detach,            corefp_shim_pthread_detach
COREFP_SHIM_TRAMP corefp_tramp_pthread_self,              corefp_shim_pthread_self
COREFP_SHIM_TRAMP corefp_tramp_pthread_equal,             corefp_shim_pthread_equal
COREFP_SHIM_TRAMP corefp_tramp_pthread_rwlock_init,       corefp_shim_pthread_rwlock_init
COREFP_SHIM_TRAMP corefp_tramp_pthread_rwlock_destroy,    corefp_shim_pthread_rwlock_destroy
COREFP_SHIM_TRAMP corefp_tramp_pthread_rwlock_rdlock,     corefp_shim_pthread_rwlock_rdlock
COREFP_SHIM_TRAMP corefp_tramp_pthread_rwlock_tryrdlock,  corefp_shim_pthread_rwlock_tryrdlock
COREFP_SHIM_TRAMP corefp_tramp_pthread_rwlock_wrlock,     corefp_shim_pthread_rwlock_wrlock
COREFP_SHIM_TRAMP corefp_tramp_pthread_rwlock_trywrlock,  corefp_shim_pthread_rwlock_trywrlock
COREFP_SHIM_TRAMP corefp_tramp_pthread_rwlock_unlock,     corefp_shim_pthread_rwlock_unlock

// Time
COREFP_SHIM_TRAMP corefp_tramp_clock_gettime,             corefp_shim_clock_gettime
COREFP_SHIM_TRAMP corefp_tramp_gettimeofday,              corefp_shim_gettimeofday
COREFP_SHIM_TRAMP corefp_tramp_time,                      corefp_shim_time
COREFP_SHIM_TRAMP corefp_tramp_mktime,                    corefp_shim_mktime
COREFP_SHIM_TRAMP corefp_tramp_nanosleep,                 corefp_shim_nanosleep
COREFP_SHIM_TRAMP corefp_tramp_usleep,                    corefp_shim_usleep
COREFP_SHIM_TRAMP corefp_tramp_sleep,                     corefp_shim_sleep

// Filesystem, stdio, sockets & stat
COREFP_SHIM_TRAMP corefp_tramp_stat,                      corefp_shim_stat
COREFP_SHIM_TRAMP corefp_tramp_fstat,                     corefp_shim_fstat
COREFP_SHIM_TRAMP corefp_tramp_lstat,                     corefp_shim_lstat
COREFP_SHIM_TRAMP corefp_tramp_fstatat,                   corefp_shim_fstatat
COREFP_SHIM_TRAMP corefp_tramp_open,                      corefp_shim_open
COREFP_SHIM_TRAMP corefp_tramp_openat,                    corefp_shim_openat
COREFP_SHIM_TRAMP corefp_tramp_read,                      corefp_shim_read
COREFP_SHIM_TRAMP corefp_tramp_pread,                     corefp_shim_pread
COREFP_SHIM_TRAMP corefp_tramp_write,                     corefp_shim_write
COREFP_SHIM_TRAMP corefp_tramp_close,                     corefp_shim_close
COREFP_SHIM_TRAMP corefp_tramp_lseek,                     corefp_shim_lseek
COREFP_SHIM_TRAMP corefp_tramp_ftruncate,                 corefp_shim_ftruncate
COREFP_SHIM_TRAMP corefp_tramp_unlink,                    corefp_shim_unlink
COREFP_SHIM_TRAMP corefp_tramp_mkdir,                     corefp_shim_mkdir
COREFP_SHIM_TRAMP corefp_tramp_rename,                    corefp_shim_rename
COREFP_SHIM_TRAMP corefp_tramp_access,                    corefp_shim_access
COREFP_SHIM_TRAMP corefp_tramp_chmod,                     corefp_shim_chmod
COREFP_SHIM_TRAMP corefp_tramp_umask,                     corefp_shim_umask
COREFP_SHIM_TRAMP corefp_tramp_flock,                     corefp_shim_flock
COREFP_SHIM_TRAMP corefp_tramp_socket,                    corefp_shim_socket
COREFP_SHIM_TRAMP corefp_tramp_ioctl,                     corefp_shim_ioctl
COREFP_SHIM_TRAMP corefp_tramp_fopen,                     corefp_shim_fopen
COREFP_SHIM_TRAMP corefp_tramp_fclose,                    corefp_shim_fclose
COREFP_SHIM_TRAMP corefp_tramp_fflush,                    corefp_shim_fflush
COREFP_SHIM_TRAMP corefp_tramp_fputc,                     corefp_shim_fputc
COREFP_SHIM_TRAMP corefp_tramp_fwrite,                    corefp_shim_fwrite
COREFP_VA_TRAMP   corefp_tramp_fprintf,                   corefp_shim_fprintf_va
COREFP_SHIM_TRAMP corefp_tramp_vfprintf,                  corefp_shim_vfprintf

// Memory mapping & heap
COREFP_SHIM_TRAMP corefp_tramp_mmap,                      corefp_shim_mmap
COREFP_SHIM_TRAMP corefp_tramp_munmap,                    corefp_shim_munmap
COREFP_SHIM_TRAMP corefp_tramp_mprotect,                  corefp_shim_mprotect
COREFP_SHIM_TRAMP corefp_tramp_malloc,                    corefp_shim_malloc
COREFP_SHIM_TRAMP corefp_tramp_calloc,                    corefp_shim_calloc
COREFP_SHIM_TRAMP corefp_tramp_realloc,                   corefp_shim_realloc
COREFP_SHIM_TRAMP corefp_tramp_free,                      corefp_shim_free
COREFP_SHIM_TRAMP corefp_tramp_posix_memalign,            corefp_shim_posix_memalign

// Memory / string / formatting
COREFP_SHIM_TRAMP corefp_tramp_memcpy,                    corefp_shim_memcpy
COREFP_SHIM_TRAMP corefp_tramp_memmove,                   corefp_shim_memmove
COREFP_SHIM_TRAMP corefp_tramp_memset,                    corefp_shim_memset
COREFP_SHIM_TRAMP corefp_tramp_memcmp,                    corefp_shim_memcmp
COREFP_SHIM_TRAMP corefp_tramp_memchr,                    corefp_shim_memchr
COREFP_SHIM_TRAMP corefp_tramp_memmem,                    corefp_shim_memmem
COREFP_SHIM_TRAMP corefp_tramp_strlen,                    corefp_shim_strlen
COREFP_SHIM_TRAMP corefp_tramp_strnlen,                   corefp_shim_strnlen
COREFP_SHIM_TRAMP corefp_tramp_strcmp,                    corefp_shim_strcmp
COREFP_SHIM_TRAMP corefp_tramp_strncmp,                   corefp_shim_strncmp
COREFP_SHIM_TRAMP corefp_tramp_strcpy,                    corefp_shim_strcpy
COREFP_SHIM_TRAMP corefp_tramp_strncpy,                   corefp_shim_strncpy
COREFP_SHIM_TRAMP corefp_tramp_strlcpy,                   corefp_shim_strlcpy
COREFP_SHIM_TRAMP corefp_tramp_strcat,                    corefp_shim_strcat
COREFP_SHIM_TRAMP corefp_tramp_strncat,                   corefp_shim_strncat
COREFP_SHIM_TRAMP corefp_tramp_strchr,                    corefp_shim_strchr
COREFP_SHIM_TRAMP corefp_tramp_strrchr,                   corefp_shim_strrchr
COREFP_SHIM_TRAMP corefp_tramp_strstr,                    corefp_shim_strstr
COREFP_SHIM_TRAMP corefp_tramp_strdup,                    corefp_shim_strdup
COREFP_SHIM_TRAMP corefp_tramp_strcoll,                   corefp_shim_strcoll
COREFP_SHIM_TRAMP corefp_tramp_strcspn,                   corefp_shim_strcspn
COREFP_SHIM_TRAMP corefp_tramp_strspn,                    corefp_shim_strspn
COREFP_SHIM_TRAMP corefp_tramp_strpbrk,                   corefp_shim_strpbrk
COREFP_SHIM_TRAMP corefp_tramp_strtok,                    corefp_shim_strtok
COREFP_SHIM_TRAMP corefp_tramp_strxfrm,                   corefp_shim_strxfrm
COREFP_SHIM_TRAMP corefp_tramp_strerror,                  corefp_shim_strerror
COREFP_SHIM_TRAMP corefp_tramp_atoi,                      corefp_shim_atoi
COREFP_SHIM_TRAMP corefp_tramp_atoll,                     corefp_shim_atoll
COREFP_VA_TRAMP   corefp_tramp_snprintf,                  corefp_shim_snprintf_va
COREFP_SHIM_TRAMP corefp_tramp_vsnprintf,                 corefp_shim_vsnprintf
COREFP_SHIM_TRAMP corefp_tramp_vasprintf,                 corefp_shim_vasprintf
COREFP_SHIM_TRAMP corefp_tramp___memcpy_chk,              corefp_shim___memcpy_chk
COREFP_SHIM_TRAMP corefp_tramp___memmove_chk,             corefp_shim___memmove_chk
COREFP_SHIM_TRAMP corefp_tramp___memset_chk,              corefp_shim___memset_chk
COREFP_SHIM_TRAMP corefp_tramp___memchr_chk,              corefp_shim___memchr_chk
COREFP_SHIM_TRAMP corefp_tramp___strlen_chk,              corefp_shim___strlen_chk
COREFP_SHIM_TRAMP corefp_tramp___vsnprintf_chk,           corefp_shim___vsnprintf_chk
COREFP_SHIM_TRAMP corefp_tramp___vsprintf_chk,            corefp_shim___vsprintf_chk
COREFP_VA_TRAMP   corefp_tramp___snprintf_chk,            corefp_shim___snprintf_chk_va

// Runtime / system / entropy / dynamic linker stubs
COREFP_SHIM_TRAMP corefp_tramp_dl_iterate_phdr,           corefp_shim_dl_iterate_phdr
COREFP_SHIM_TRAMP corefp_tramp_dlopen,                    corefp_shim_dlopen
COREFP_SHIM_TRAMP corefp_tramp_dlsym,                     corefp_shim_dlsym
COREFP_SHIM_TRAMP corefp_tramp_dlclose,                   corefp_shim_dlclose
COREFP_SHIM_TRAMP corefp_tramp_dlerror,                   corefp_shim_dlerror
COREFP_SHIM_TRAMP corefp_tramp___system_property_get,     corefp_shim___system_property_get
COREFP_SHIM_TRAMP corefp_tramp_sysconf,                   corefp_shim_sysconf
COREFP_SHIM_TRAMP corefp_tramp_getpagesize,               corefp_shim_getpagesize
COREFP_SHIM_TRAMP corefp_tramp_sysinfo,                   corefp_shim_sysinfo
COREFP_SHIM_TRAMP corefp_tramp_syscall,                   corefp_shim_syscall
COREFP_SHIM_TRAMP corefp_tramp_getauxval,                 corefp_shim_getauxval
COREFP_SHIM_TRAMP corefp_tramp_arc4random,                corefp_shim_arc4random
COREFP_SHIM_TRAMP corefp_tramp_arc4random_buf,            corefp_shim_arc4random_buf
COREFP_SHIM_TRAMP corefp_tramp_arc4random_uniform,        corefp_shim_arc4random_uniform
COREFP_SHIM_TRAMP corefp_tramp_getrandom,                 corefp_shim_getrandom
COREFP_SHIM_TRAMP corefp_tramp_getpid,                    corefp_shim_getpid
COREFP_SHIM_TRAMP corefp_tramp_gettid,                    corefp_shim_gettid
COREFP_SHIM_TRAMP corefp_tramp_getuid,                    corefp_shim_getuid
COREFP_SHIM_TRAMP corefp_tramp_geteuid,                   corefp_shim_geteuid
COREFP_SHIM_TRAMP corefp_tramp_getenv,                    corefp_shim_getenv
COREFP_SHIM_TRAMP corefp_tramp_abort,                     corefp_shim_abort
COREFP_SHIM_TRAMP corefp_tramp_sched_yield,               corefp_shim_sched_yield
COREFP_SHIM_TRAMP corefp_tramp___register_atfork,         corefp_shim___register_atfork
COREFP_SHIM_TRAMP corefp_tramp___cxa_atexit,              corefp_shim___cxa_atexit
COREFP_SHIM_TRAMP corefp_tramp___cxa_finalize,            corefp_shim___cxa_finalize
COREFP_SHIM_TRAMP corefp_tramp_test_observe_x18,          corefp_shim_test_observe_x18
