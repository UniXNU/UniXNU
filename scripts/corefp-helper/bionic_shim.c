// SPDX-License-Identifier: BSD-2-Clause-Patent
// Android Bionic AArch64 -> Darwin libSystem ABI translation & symbol resolver.

#include "bionic_shim.h"
#include "elf_loader.h"
#include "x18_trampoline.h"

#include <errno.h>
#include <fcntl.h>
#include <ifaddrs.h>
#include <limits.h>
#include <net/if.h>
#include <net/if_dl.h>
#include <netinet/in.h>
#include <pthread.h>
#include <sched.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/file.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/sysctl.h>
#include <sys/time.h>
#include <time.h>
#include <unistd.h>

// ---------------------------------------------------------------------------
// Per-thread Darwin x18 slot table (read lock-free from x18_trampoline.S).
// ---------------------------------------------------------------------------

corefp_x18_slot_t g_corefp_x18_slots[COREFP_X18_MAX_SLOTS];
static pthread_mutex_t g_x18_slot_lock = PTHREAD_MUTEX_INITIALIZER;

static uint64_t current_tid_key(void) {
    uint64_t v = 0;
    __asm__ volatile("mrs %0, tpidrro_el0" : "=r"(v));
    return v & ~7ULL;
}

void corefp_x18_slot_push(uint64_t darwin_x18) {
    uint64_t tid = current_tid_key();
    pthread_mutex_lock(&g_x18_slot_lock);
    int free_idx = -1;
    for (int i = 0; i < (int)COREFP_X18_MAX_SLOTS; ++i) {
        uint64_t slot_tid = __atomic_load_n(&g_corefp_x18_slots[i].tid, __ATOMIC_RELAXED);
        uint64_t depth = __atomic_load_n(&g_corefp_x18_slots[i].depth, __ATOMIC_RELAXED);
        if (slot_tid == tid && depth > 0) {
            // Update darwin_x18 if re-entering with a fresh value (e.g. sentinel test),
            // and increment depth with release ordering.
            g_corefp_x18_slots[i].darwin_x18 = darwin_x18;
            __atomic_store_n(&g_corefp_x18_slots[i].depth, depth + 1ULL, __ATOMIC_RELEASE);
            pthread_mutex_unlock(&g_x18_slot_lock);
            return;
        }
        if (depth == 0 && free_idx < 0) {
            free_idx = i;
        }
    }
    if (free_idx >= 0) {
        g_corefp_x18_slots[free_idx].darwin_x18 = darwin_x18;
        __atomic_store_n(&g_corefp_x18_slots[free_idx].tid, tid, __ATOMIC_RELEASE);
        __atomic_store_n(&g_corefp_x18_slots[free_idx].depth, 1ULL, __ATOMIC_RELEASE);
    }
    pthread_mutex_unlock(&g_x18_slot_lock);
}

void corefp_x18_slot_pop(void) {
    uint64_t tid = current_tid_key();
    pthread_mutex_lock(&g_x18_slot_lock);
    for (int i = 0; i < (int)COREFP_X18_MAX_SLOTS; ++i) {
        uint64_t slot_tid = __atomic_load_n(&g_corefp_x18_slots[i].tid, __ATOMIC_RELAXED);
        uint64_t depth = __atomic_load_n(&g_corefp_x18_slots[i].depth, __ATOMIC_RELAXED);
        if (slot_tid == tid && depth > 0) {
            uint64_t next_depth = depth - 1ULL;
            __atomic_store_n(&g_corefp_x18_slots[i].depth, next_depth, __ATOMIC_RELEASE);
            if (next_depth == 0) {
                __atomic_store_n(&g_corefp_x18_slots[i].tid, 0ULL, __ATOMIC_RELEASE);
                g_corefp_x18_slots[i].darwin_x18 = 0;
            }
            break;
        }
    }
    pthread_mutex_unlock(&g_x18_slot_lock);
}

// ---------------------------------------------------------------------------
// Global Bionic runtime state: canary, AT_RANDOM, ADI root, errno translation.
// ---------------------------------------------------------------------------

static uintptr_t g_bionic_stack_chk_guard = 0;
static uint8_t g_bionic_at_random[16];
static pthread_once_t g_bionic_init_once = PTHREAD_ONCE_INIT;
static pthread_mutex_t g_adi_root_lock = PTHREAD_MUTEX_INITIALIZER;
static char g_adi_root[PATH_MAX] = "/private/var/db/unixnu-corefp";

static _Thread_local int g_bionic_errno = 0;

static void bionic_init_impl(void) {
    arc4random_buf(&g_bionic_stack_chk_guard, sizeof(g_bionic_stack_chk_guard));
    g_bionic_stack_chk_guard &= ~(uintptr_t)0xffu;
    if (g_bionic_stack_chk_guard == 0) {
        g_bionic_stack_chk_guard = (uintptr_t)0x55aa33cc11223300ULL;
    }
    arc4random_buf(g_bionic_at_random, sizeof(g_bionic_at_random));
}

void corefp_bionic_init(void) {
    pthread_once(&g_bionic_init_once, bionic_init_impl);
}

int corefp_bionic_set_adi_root(const char *root_path) {
    if (!root_path || root_path[0] != '/' || strlen(root_path) >= sizeof(g_adi_root) - 64) {
        return -1;
    }
    pthread_mutex_lock(&g_adi_root_lock);
    size_t len = strlen(root_path);
    while (len > 1 && root_path[len - 1] == '/') {
        len--;
    }
    memcpy(g_adi_root, root_path, len);
    g_adi_root[len] = '\0';
    pthread_mutex_unlock(&g_adi_root_lock);
    return 0;
}

const char *corefp_bionic_get_adi_root(void) {
    return g_adi_root;
}

static bool has_parent_traversal(const char *rel) {
    const char *p = rel;
    while (*p != '\0') {
        while (*p == '/') p++;
        const char *seg = p;
        while (*p != '\0' && *p != '/') p++;
        size_t slen = (size_t)(p - seg);
        if (slen == 2 && seg[0] == '.' && seg[1] == '.') {
            return true;
        }
    }
    return false;
}

int corefp_bionic_translate_path(const char *guest_path, char *out_path, size_t out_size) {
    if (!guest_path || !out_path || out_size == 0 || guest_path[0] == '\0') {
        return -1;
    }
    static const struct {
        const char *prefix;
        const char *subdir;
    } kRedirects[] = {
        {"/data/data/", "data/"},
        {"/data/user/0/", "data/"},
        {"/data/user/", "user/"},
        {"/private/var/db/adi/", "adi/"},
        {"/var/db/adi/", "adi/"},
        {"/adi/", "adi/"},
    };
    static const struct {
        const char *exact;
        const char *subdir;
    } kExactRedirects[] = {
        {"/data/data", "data"},
        {"/data/user/0", "data"},
        {"/private/var/db/adi", "adi"},
        {"/var/db/adi", "adi"},
        {"/adi", "adi"},
    };

    char root_copy[PATH_MAX];
    pthread_mutex_lock(&g_adi_root_lock);
    strlcpy(root_copy, g_adi_root, sizeof(root_copy));
    pthread_mutex_unlock(&g_adi_root_lock);

    for (size_t i = 0; i < sizeof(kExactRedirects) / sizeof(kExactRedirects[0]); ++i) {
        if (strcmp(guest_path, kExactRedirects[i].exact) == 0) {
            int n = snprintf(out_path, out_size, "%s/%s", root_copy, kExactRedirects[i].subdir);
            return (n > 0 && (size_t)n < out_size) ? 0 : -1;
        }
    }
    for (size_t i = 0; i < sizeof(kRedirects) / sizeof(kRedirects[0]); ++i) {
        size_t plen = strlen(kRedirects[i].prefix);
        if (strncmp(guest_path, kRedirects[i].prefix, plen) == 0) {
            const char *rest = guest_path + plen;
            if (has_parent_traversal(rest)) {
                return -1;
            }
            int n = snprintf(out_path, out_size, "%s/%s%s", root_copy, kRedirects[i].subdir, rest);
            return (n > 0 && (size_t)n < out_size) ? 0 : -1;
        }
    }

    size_t len = strlen(guest_path);
    if (len >= out_size) {
        return -1;
    }
    memcpy(out_path, guest_path, len + 1);
    return 0;
}

static int darwin_to_linux_errno(int d_err) {
    if (d_err <= 34) {
        return d_err;
    }
    switch (d_err) {
        case EAGAIN: return 11;        // Linux EAGAIN / EWOULDBLOCK
        case EDEADLK: return 35;       // Linux EDEADLK
        case ENAMETOOLONG: return 36;  // Linux ENAMETOOLONG
        case ENOLCK: return 37;        // Linux ENOLCK
        case ENOSYS: return 38;        // Linux ENOSYS
        case ENOTEMPTY: return 39;     // Linux ENOTEMPTY
        case ELOOP: return 40;         // Linux ELOOP
        case EOVERFLOW: return 75;     // Linux EOVERFLOW
        case EOPNOTSUPP: return 95;    // Linux EOPNOTSUPP
        case EADDRINUSE: return 98;    // Linux EADDRINUSE
        case ECONNRESET: return 104;   // Linux ECONNRESET
        case ETIMEDOUT: return 110;    // Linux ETIMEDOUT
        case ECONNREFUSED: return 111; // Linux ECONNREFUSED
        case EINPROGRESS: return 115;  // Linux EINPROGRESS
        default: return d_err;
    }
}

static void sync_bionic_errno_from_darwin(void) {
    g_bionic_errno = darwin_to_linux_errno(errno);
}

static void set_bionic_linux_errno(int linux_err) {
    g_bionic_errno = linux_err;
}

int *corefp_shim___errno(void) {
    return &g_bionic_errno;
}

void corefp_shim___stack_chk_fail(void) {
    fprintf(stderr, "unixnu-corefp-helper: stack smashing detected in guest ELF\n");
    abort();
}

// ---------------------------------------------------------------------------
// Pointer-keyed Darwin pthread wrapper registries (handles 4-byte-aligned
// smaller Bionic structs and static zero-initialized PTHREAD_*_INITIALIZER).
// ---------------------------------------------------------------------------

#define COREFP_MAX_SYNC_ENTRIES 16384u
#define COREFP_SYNC_TOMBSTONE ((uintptr_t)1u)
#define COREFP_MAX_PTHREAD_KEYS 128u

static inline size_t sync_hash_slot(uintptr_t key) {
    uint64_t h = (uint64_t)(key >> 2u);
    h ^= h >> 33u;
    h *= 0xff51afd7ed558ccdULL;
    h ^= h >> 33u;
    return (size_t)(h & (COREFP_MAX_SYNC_ENTRIES - 1u));
}

typedef struct {
    uintptr_t guest_addr;
    pthread_mutex_t *real;
} mutex_entry_t;

typedef struct {
    uintptr_t guest_addr;
    pthread_cond_t *real;
} cond_entry_t;

typedef struct {
    uintptr_t guest_addr;
    pthread_rwlock_t *real;
} rwlock_entry_t;

typedef struct {
    bool in_use;
    pthread_key_t real_key;
    void (*guest_dtor)(void *);
} key_entry_t;

static pthread_mutex_t g_sync_lock = PTHREAD_MUTEX_INITIALIZER;
static mutex_entry_t g_mutex_table[COREFP_MAX_SYNC_ENTRIES];
static cond_entry_t g_cond_table[COREFP_MAX_SYNC_ENTRIES];
static rwlock_entry_t g_rwlock_table[COREFP_MAX_SYNC_ENTRIES];
static key_entry_t g_key_table[COREFP_MAX_PTHREAD_KEYS];
static pthread_mutex_t g_once_lock = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t g_once_cond = PTHREAD_COND_INITIALIZER;

static pthread_mutex_t *lookup_or_create_mutex(void *guest_mutex, int explicit_type, bool is_explicit_init) {
    if (!guest_mutex) {
        return NULL;
    }
    uintptr_t key = (uintptr_t)guest_mutex;
    if (key <= COREFP_SYNC_TOMBSTONE) {
        return NULL;
    }
    pthread_mutex_lock(&g_sync_lock);
    size_t start = sync_hash_slot(key);
    ssize_t free_idx = -1;
    for (size_t step = 0; step < COREFP_MAX_SYNC_ENTRIES; ++step) {
        size_t i = (start + step) & (COREFP_MAX_SYNC_ENTRIES - 1u);
        uintptr_t cur = g_mutex_table[i].guest_addr;
        if (cur == key) {
            if (!is_explicit_init) {
                pthread_mutex_t *existing = g_mutex_table[i].real;
                pthread_mutex_unlock(&g_sync_lock);
                return existing;
            }
            pthread_mutex_destroy(g_mutex_table[i].real);
            free(g_mutex_table[i].real);
            g_mutex_table[i].guest_addr = COREFP_SYNC_TOMBSTONE;
            g_mutex_table[i].real = NULL;
            free_idx = (ssize_t)i;
            break;
        }
        if (cur == 0u) {
            if (free_idx < 0) free_idx = (ssize_t)i;
            break;
        }
        if (cur == COREFP_SYNC_TOMBSTONE && free_idx < 0) {
            free_idx = (ssize_t)i;
        }
    }
    if (free_idx < 0) {
        pthread_mutex_unlock(&g_sync_lock);
        return NULL;
    }
    int darwin_type = PTHREAD_MUTEX_NORMAL;
    if (is_explicit_init) {
        darwin_type = explicit_type;
    } else {
        uint32_t first_word = 0;
        memcpy(&first_word, guest_mutex, sizeof(first_word));
        if ((first_word & 0xc000u) == 0x4000u) {
            darwin_type = PTHREAD_MUTEX_RECURSIVE;
        } else if ((first_word & 0xc000u) == 0x8000u) {
            darwin_type = PTHREAD_MUTEX_ERRORCHECK;
        }
    }
    pthread_mutex_t *real = (pthread_mutex_t *)calloc(1, sizeof(*real));
    if (!real) {
        pthread_mutex_unlock(&g_sync_lock);
        return NULL;
    }
    pthread_mutexattr_t attr;
    pthread_mutexattr_init(&attr);
    pthread_mutexattr_settype(&attr, darwin_type);
    int rc = pthread_mutex_init(real, &attr);
    pthread_mutexattr_destroy(&attr);
    if (rc != 0) {
        free(real);
        pthread_mutex_unlock(&g_sync_lock);
        return NULL;
    }
    g_mutex_table[free_idx].guest_addr = key;
    g_mutex_table[free_idx].real = real;
    pthread_mutex_unlock(&g_sync_lock);
    return real;
}

int corefp_shim_pthread_mutexattr_init(void *attr) {
    if (!attr) return EINVAL;
    uint32_t zero = 0;
    memcpy(attr, &zero, sizeof(zero));
    return 0;
}

int corefp_shim_pthread_mutexattr_destroy(void *attr) {
    (void)attr;
    return 0;
}

int corefp_shim_pthread_mutexattr_settype(void *attr, int bionic_type) {
    if (!attr) return EINVAL;
    uint32_t t = (uint32_t)bionic_type;
    memcpy(attr, &t, sizeof(t));
    return 0;
}

int corefp_shim_pthread_mutex_init(void *mutex, const void *attr) {
    if (!mutex) return EINVAL;
    int darwin_type = PTHREAD_MUTEX_NORMAL;
    if (attr) {
        uint32_t bionic_type = 0;
        memcpy(&bionic_type, attr, sizeof(bionic_type));
        // Bionic: NORMAL=0, RECURSIVE=1, ERRORCHECK=2.
        if (bionic_type == 1) darwin_type = PTHREAD_MUTEX_RECURSIVE;
        else if (bionic_type == 2) darwin_type = PTHREAD_MUTEX_ERRORCHECK;
    }
    return lookup_or_create_mutex(mutex, darwin_type, true) ? 0 : ENOMEM;
}

int corefp_shim_pthread_mutex_destroy(void *mutex) {
    if (!mutex) return EINVAL;
    uintptr_t key = (uintptr_t)mutex;
    if (key <= COREFP_SYNC_TOMBSTONE) return EINVAL;
    pthread_mutex_lock(&g_sync_lock);
    size_t start = sync_hash_slot(key);
    for (size_t step = 0; step < COREFP_MAX_SYNC_ENTRIES; ++step) {
        size_t i = (start + step) & (COREFP_MAX_SYNC_ENTRIES - 1u);
        uintptr_t cur = g_mutex_table[i].guest_addr;
        if (cur == 0u) break;
        if (cur == key) {
            pthread_mutex_t *real = g_mutex_table[i].real;
            g_mutex_table[i].guest_addr = COREFP_SYNC_TOMBSTONE;
            g_mutex_table[i].real = NULL;
            pthread_mutex_unlock(&g_sync_lock);
            int rc = pthread_mutex_destroy(real);
            free(real);
            return darwin_to_linux_errno(rc);
        }
    }
    pthread_mutex_unlock(&g_sync_lock);
    return 0;
}

int corefp_shim_pthread_mutex_lock(void *mutex) {
    pthread_mutex_t *real = lookup_or_create_mutex(mutex, PTHREAD_MUTEX_NORMAL, false);
    if (!real) return EINVAL;
    return darwin_to_linux_errno(pthread_mutex_lock(real));
}

int corefp_shim_pthread_mutex_trylock(void *mutex) {
    pthread_mutex_t *real = lookup_or_create_mutex(mutex, PTHREAD_MUTEX_NORMAL, false);
    if (!real) return EINVAL;
    return darwin_to_linux_errno(pthread_mutex_trylock(real));
}

int corefp_shim_pthread_mutex_unlock(void *mutex) {
    pthread_mutex_t *real = lookup_or_create_mutex(mutex, PTHREAD_MUTEX_NORMAL, false);
    if (!real) return EINVAL;
    return darwin_to_linux_errno(pthread_mutex_unlock(real));
}

static pthread_cond_t *lookup_or_create_cond(void *guest_cond, bool is_explicit_init) {
    if (!guest_cond) return NULL;
    uintptr_t key = (uintptr_t)guest_cond;
    if (key <= COREFP_SYNC_TOMBSTONE) return NULL;
    pthread_mutex_lock(&g_sync_lock);
    size_t start = sync_hash_slot(key);
    ssize_t free_idx = -1;
    for (size_t step = 0; step < COREFP_MAX_SYNC_ENTRIES; ++step) {
        size_t i = (start + step) & (COREFP_MAX_SYNC_ENTRIES - 1u);
        uintptr_t cur = g_cond_table[i].guest_addr;
        if (cur == key) {
            if (!is_explicit_init) {
                pthread_cond_t *existing = g_cond_table[i].real;
                pthread_mutex_unlock(&g_sync_lock);
                return existing;
            }
            pthread_cond_destroy(g_cond_table[i].real);
            free(g_cond_table[i].real);
            g_cond_table[i].guest_addr = COREFP_SYNC_TOMBSTONE;
            g_cond_table[i].real = NULL;
            free_idx = (ssize_t)i;
            break;
        }
        if (cur == 0u) {
            if (free_idx < 0) free_idx = (ssize_t)i;
            break;
        }
        if (cur == COREFP_SYNC_TOMBSTONE && free_idx < 0) {
            free_idx = (ssize_t)i;
        }
    }
    if (free_idx < 0) {
        pthread_mutex_unlock(&g_sync_lock);
        return NULL;
    }
    pthread_cond_t *real = (pthread_cond_t *)calloc(1, sizeof(*real));
    if (!real || pthread_cond_init(real, NULL) != 0) {
        free(real);
        pthread_mutex_unlock(&g_sync_lock);
        return NULL;
    }
    g_cond_table[free_idx].guest_addr = key;
    g_cond_table[free_idx].real = real;
    pthread_mutex_unlock(&g_sync_lock);
    return real;
}

int corefp_shim_pthread_cond_init(void *cond, const void *attr) {
    (void)attr;
    if (!cond) return EINVAL;
    return lookup_or_create_cond(cond, true) ? 0 : ENOMEM;
}

int corefp_shim_pthread_cond_destroy(void *cond) {
    if (!cond) return EINVAL;
    uintptr_t key = (uintptr_t)cond;
    if (key <= COREFP_SYNC_TOMBSTONE) return EINVAL;
    pthread_mutex_lock(&g_sync_lock);
    size_t start = sync_hash_slot(key);
    for (size_t step = 0; step < COREFP_MAX_SYNC_ENTRIES; ++step) {
        size_t i = (start + step) & (COREFP_MAX_SYNC_ENTRIES - 1u);
        uintptr_t cur = g_cond_table[i].guest_addr;
        if (cur == 0u) break;
        if (cur == key) {
            pthread_cond_t *real = g_cond_table[i].real;
            g_cond_table[i].guest_addr = COREFP_SYNC_TOMBSTONE;
            g_cond_table[i].real = NULL;
            pthread_mutex_unlock(&g_sync_lock);
            int rc = pthread_cond_destroy(real);
            free(real);
            return darwin_to_linux_errno(rc);
        }
    }
    pthread_mutex_unlock(&g_sync_lock);
    return 0;
}

int corefp_shim_pthread_cond_wait(void *cond, void *mutex) {
    pthread_cond_t *c = lookup_or_create_cond(cond, false);
    pthread_mutex_t *m = lookup_or_create_mutex(mutex, PTHREAD_MUTEX_NORMAL, false);
    if (!c || !m) return EINVAL;
    return darwin_to_linux_errno(pthread_cond_wait(c, m));
}

int corefp_shim_pthread_cond_timedwait(void *cond, void *mutex, const struct timespec *abstime) {
    pthread_cond_t *c = lookup_or_create_cond(cond, false);
    pthread_mutex_t *m = lookup_or_create_mutex(mutex, PTHREAD_MUTEX_NORMAL, false);
    if (!c || !m || !abstime) return EINVAL;
    return darwin_to_linux_errno(pthread_cond_timedwait(c, m, abstime));
}

int corefp_shim_pthread_cond_signal(void *cond) {
    pthread_cond_t *c = lookup_or_create_cond(cond, false);
    if (!c) return EINVAL;
    return darwin_to_linux_errno(pthread_cond_signal(c));
}

int corefp_shim_pthread_cond_broadcast(void *cond) {
    pthread_cond_t *c = lookup_or_create_cond(cond, false);
    if (!c) return EINVAL;
    return darwin_to_linux_errno(pthread_cond_broadcast(c));
}

static pthread_rwlock_t *lookup_or_create_rwlock(void *guest_rw, bool is_explicit_init) {
    if (!guest_rw) return NULL;
    uintptr_t key = (uintptr_t)guest_rw;
    if (key <= COREFP_SYNC_TOMBSTONE) return NULL;
    pthread_mutex_lock(&g_sync_lock);
    size_t start = sync_hash_slot(key);
    ssize_t free_idx = -1;
    for (size_t step = 0; step < COREFP_MAX_SYNC_ENTRIES; ++step) {
        size_t i = (start + step) & (COREFP_MAX_SYNC_ENTRIES - 1u);
        uintptr_t cur = g_rwlock_table[i].guest_addr;
        if (cur == key) {
            if (!is_explicit_init) {
                pthread_rwlock_t *existing = g_rwlock_table[i].real;
                pthread_mutex_unlock(&g_sync_lock);
                return existing;
            }
            pthread_rwlock_destroy(g_rwlock_table[i].real);
            free(g_rwlock_table[i].real);
            g_rwlock_table[i].guest_addr = COREFP_SYNC_TOMBSTONE;
            g_rwlock_table[i].real = NULL;
            free_idx = (ssize_t)i;
            break;
        }
        if (cur == 0u) {
            if (free_idx < 0) free_idx = (ssize_t)i;
            break;
        }
        if (cur == COREFP_SYNC_TOMBSTONE && free_idx < 0) {
            free_idx = (ssize_t)i;
        }
    }
    if (free_idx < 0) {
        pthread_mutex_unlock(&g_sync_lock);
        return NULL;
    }
    pthread_rwlock_t *real = (pthread_rwlock_t *)calloc(1, sizeof(*real));
    if (!real || pthread_rwlock_init(real, NULL) != 0) {
        free(real);
        pthread_mutex_unlock(&g_sync_lock);
        return NULL;
    }
    g_rwlock_table[free_idx].guest_addr = key;
    g_rwlock_table[free_idx].real = real;
    pthread_mutex_unlock(&g_sync_lock);
    return real;
}

int corefp_shim_pthread_rwlock_init(void *rw, const void *attr) {
    (void)attr;
    if (!rw) return EINVAL;
    return lookup_or_create_rwlock(rw, true) ? 0 : ENOMEM;
}

int corefp_shim_pthread_rwlock_destroy(void *rw) {
    if (!rw) return EINVAL;
    uintptr_t key = (uintptr_t)rw;
    if (key <= COREFP_SYNC_TOMBSTONE) return EINVAL;
    pthread_mutex_lock(&g_sync_lock);
    size_t start = sync_hash_slot(key);
    for (size_t step = 0; step < COREFP_MAX_SYNC_ENTRIES; ++step) {
        size_t i = (start + step) & (COREFP_MAX_SYNC_ENTRIES - 1u);
        uintptr_t cur = g_rwlock_table[i].guest_addr;
        if (cur == 0u) break;
        if (cur == key) {
            pthread_rwlock_t *real = g_rwlock_table[i].real;
            g_rwlock_table[i].guest_addr = COREFP_SYNC_TOMBSTONE;
            g_rwlock_table[i].real = NULL;
            pthread_mutex_unlock(&g_sync_lock);
            int rc = pthread_rwlock_destroy(real);
            free(real);
            return darwin_to_linux_errno(rc);
        }
    }
    pthread_mutex_unlock(&g_sync_lock);
    return 0;
}

int corefp_shim_pthread_rwlock_rdlock(void *rw) {
    pthread_rwlock_t *r = lookup_or_create_rwlock(rw, false);
    if (!r) return EINVAL;
    return darwin_to_linux_errno(pthread_rwlock_rdlock(r));
}

int corefp_shim_pthread_rwlock_tryrdlock(void *rw) {
    pthread_rwlock_t *r = lookup_or_create_rwlock(rw, false);
    if (!r) return EINVAL;
    return darwin_to_linux_errno(pthread_rwlock_tryrdlock(r));
}

int corefp_shim_pthread_rwlock_wrlock(void *rw) {
    pthread_rwlock_t *r = lookup_or_create_rwlock(rw, false);
    if (!r) return EINVAL;
    return darwin_to_linux_errno(pthread_rwlock_wrlock(r));
}

int corefp_shim_pthread_rwlock_trywrlock(void *rw) {
    pthread_rwlock_t *r = lookup_or_create_rwlock(rw, false);
    if (!r) return EINVAL;
    return darwin_to_linux_errno(pthread_rwlock_trywrlock(r));
}

int corefp_shim_pthread_rwlock_unlock(void *rw) {
    pthread_rwlock_t *r = lookup_or_create_rwlock(rw, false);
    if (!r) return EINVAL;
    return darwin_to_linux_errno(pthread_rwlock_unlock(r));
}

typedef struct {
    void (*guest_dtor)(void *);
    void *value;
} key_wrapped_val_t;

static void wrapped_key_destructor(void *raw) {
    key_wrapped_val_t *box = (key_wrapped_val_t *)raw;
    if (!box) return;
    void (*dtor)(void *) = box->guest_dtor;
    void *val = box->value;
    free(box);
    if (dtor && val) {
        (void)corefp_x18_call1((void *)(uintptr_t)dtor, (uintptr_t)val);
    }
}

int corefp_shim_pthread_key_create(int32_t *out_key, void (*guest_dtor)(void *)) {
    if (!out_key) return EINVAL;
    pthread_mutex_lock(&g_sync_lock);
    for (int i = 0; i < (int)COREFP_MAX_PTHREAD_KEYS; ++i) {
        if (!g_key_table[i].in_use) {
            pthread_key_t real_key;
            int rc = pthread_key_create(&real_key, guest_dtor ? wrapped_key_destructor : NULL);
            if (rc != 0) {
                pthread_mutex_unlock(&g_sync_lock);
                return darwin_to_linux_errno(rc);
            }
            g_key_table[i].in_use = true;
            g_key_table[i].real_key = real_key;
            g_key_table[i].guest_dtor = guest_dtor;
            pthread_mutex_unlock(&g_sync_lock);
            int32_t id = (int32_t)i;
            memcpy(out_key, &id, sizeof(id));
            return 0;
        }
    }
    pthread_mutex_unlock(&g_sync_lock);
    return darwin_to_linux_errno(EAGAIN);
}

int corefp_shim_pthread_key_delete(int32_t key) {
    if (key < 0 || key >= (int32_t)COREFP_MAX_PTHREAD_KEYS) return EINVAL;
    pthread_mutex_lock(&g_sync_lock);
    if (!g_key_table[key].in_use) {
        pthread_mutex_unlock(&g_sync_lock);
        return EINVAL;
    }
    pthread_key_t real_key = g_key_table[key].real_key;
    bool wrapped = g_key_table[key].guest_dtor != NULL;
    g_key_table[key].in_use = false;
    g_key_table[key].guest_dtor = NULL;
    pthread_mutex_unlock(&g_sync_lock);
    if (wrapped) {
        void *cur = pthread_getspecific(real_key);
        if (cur) {
            free(cur);
            pthread_setspecific(real_key, NULL);
        }
    }
    return darwin_to_linux_errno(pthread_key_delete(real_key));
}

void *corefp_shim_pthread_getspecific(int32_t key) {
    if (key < 0 || key >= (int32_t)COREFP_MAX_PTHREAD_KEYS) return NULL;
    pthread_mutex_lock(&g_sync_lock);
    if (!g_key_table[key].in_use) {
        pthread_mutex_unlock(&g_sync_lock);
        return NULL;
    }
    pthread_key_t real_key = g_key_table[key].real_key;
    bool wrapped = g_key_table[key].guest_dtor != NULL;
    pthread_mutex_unlock(&g_sync_lock);
    void *raw = pthread_getspecific(real_key);
    if (!wrapped || !raw) return raw;
    return ((key_wrapped_val_t *)raw)->value;
}

int corefp_shim_pthread_setspecific(int32_t key, const void *value) {
    if (key < 0 || key >= (int32_t)COREFP_MAX_PTHREAD_KEYS) return EINVAL;
    pthread_mutex_lock(&g_sync_lock);
    if (!g_key_table[key].in_use) {
        pthread_mutex_unlock(&g_sync_lock);
        return EINVAL;
    }
    pthread_key_t real_key = g_key_table[key].real_key;
    void (*dtor)(void *) = g_key_table[key].guest_dtor;
    pthread_mutex_unlock(&g_sync_lock);
    if (!dtor) {
        return darwin_to_linux_errno(pthread_setspecific(real_key, value));
    }
    key_wrapped_val_t *old = (key_wrapped_val_t *)pthread_getspecific(real_key);
    if (!value) {
        free(old);
        return darwin_to_linux_errno(pthread_setspecific(real_key, NULL));
    }
    if (old) {
        old->value = (void *)(uintptr_t)value;
        return 0;
    }
    key_wrapped_val_t *box = (key_wrapped_val_t *)malloc(sizeof(*box));
    if (!box) return ENOMEM;
    box->guest_dtor = dtor;
    box->value = (void *)(uintptr_t)value;
    int rc = pthread_setspecific(real_key, box);
    if (rc != 0) {
        free(box);
    }
    return darwin_to_linux_errno(rc);
}

int corefp_shim_pthread_once(void *once_control, void (*init_routine)(void)) {
    if (!once_control || !init_routine) return EINVAL;
    pthread_mutex_lock(&g_once_lock);
    while (true) {
        int32_t state = 0;
        memcpy(&state, once_control, sizeof(state));
        if (state == 2) {
            pthread_mutex_unlock(&g_once_lock);
            return 0;
        }
        if (state == 0) {
            int32_t running = 1;
            memcpy(once_control, &running, sizeof(running));
            pthread_mutex_unlock(&g_once_lock);

            (void)corefp_x18_call0((void *)(uintptr_t)init_routine);

            pthread_mutex_lock(&g_once_lock);
            int32_t done = 2;
            memcpy(once_control, &done, sizeof(done));
            pthread_cond_broadcast(&g_once_cond);
            pthread_mutex_unlock(&g_once_lock);
            return 0;
        }
        pthread_cond_wait(&g_once_cond, &g_once_lock);
    }
}

typedef struct {
    void *(*guest_fn)(void *);
    void *guest_arg;
} guest_thread_ctx_t;

static void *guest_thread_trampoline(void *raw) {
    guest_thread_ctx_t *ctx = (guest_thread_ctx_t *)raw;
    void *(*fn)(void *) = ctx->guest_fn;
    void *arg = ctx->guest_arg;
    free(ctx);
    return (void *)(uintptr_t)corefp_x18_call1((void *)(uintptr_t)fn, (uintptr_t)arg);
}

int corefp_shim_pthread_create(pthread_t *thread, const void *attr, void *(*start_routine)(void *), void *arg) {
    (void)attr;
    if (!thread || !start_routine) return EINVAL;
    guest_thread_ctx_t *ctx = (guest_thread_ctx_t *)malloc(sizeof(*ctx));
    if (!ctx) return ENOMEM;
    ctx->guest_fn = start_routine;
    ctx->guest_arg = arg;
    pthread_t t;
    int rc = pthread_create(&t, NULL, guest_thread_trampoline, ctx);
    if (rc != 0) {
        free(ctx);
        return darwin_to_linux_errno(rc);
    }
    memcpy(thread, &t, sizeof(t));
    return 0;
}

int corefp_shim_pthread_join(pthread_t thread, void **retval) {
    return darwin_to_linux_errno(pthread_join(thread, retval));
}

int corefp_shim_pthread_detach(pthread_t thread) {
    return darwin_to_linux_errno(pthread_detach(thread));
}

pthread_t corefp_shim_pthread_self(void) {
    return pthread_self();
}

int corefp_shim_pthread_equal(pthread_t a, pthread_t b) {
    return pthread_equal(a, b);
}

void corefp_bionic_cleanup_sync_objects(void) {
    pthread_mutex_lock(&g_sync_lock);
    for (size_t i = 0; i < COREFP_MAX_SYNC_ENTRIES; ++i) {
        if (g_mutex_table[i].real) {
            pthread_mutex_destroy(g_mutex_table[i].real);
            free(g_mutex_table[i].real);
            g_mutex_table[i].real = NULL;
        }
        g_mutex_table[i].guest_addr = 0;
        if (g_cond_table[i].real) {
            pthread_cond_destroy(g_cond_table[i].real);
            free(g_cond_table[i].real);
            g_cond_table[i].real = NULL;
        }
        g_cond_table[i].guest_addr = 0;
        if (g_rwlock_table[i].real) {
            pthread_rwlock_destroy(g_rwlock_table[i].real);
            free(g_rwlock_table[i].real);
            g_rwlock_table[i].real = NULL;
        }
        g_rwlock_table[i].guest_addr = 0;
    }
    for (int i = 0; i < (int)COREFP_MAX_PTHREAD_KEYS; ++i) {
        if (g_key_table[i].in_use) {
            if (g_key_table[i].guest_dtor != NULL) {
                void *cur = pthread_getspecific(g_key_table[i].real_key);
                if (cur) {
                    free(cur);
                    pthread_setspecific(g_key_table[i].real_key, NULL);
                }
            }
            pthread_key_delete(g_key_table[i].real_key);
            g_key_table[i].in_use = false;
            g_key_table[i].guest_dtor = NULL;
        }
    }
    pthread_mutex_unlock(&g_sync_lock);
}

// ---------------------------------------------------------------------------
// Time shims (translating Linux clockid_t and timeval layout).
// ---------------------------------------------------------------------------

int corefp_shim_clock_gettime(int linux_clk_id, struct timespec *tp) {
    if (!tp) {
        set_bionic_linux_errno(EFAULT);
        return -1;
    }
    clockid_t d_clk;
    switch (linux_clk_id) {
        case 0: // CLOCK_REALTIME
        case 5: // CLOCK_REALTIME_COARSE
            d_clk = CLOCK_REALTIME;
            break;
        case 1: // CLOCK_MONOTONIC
        case 6: // CLOCK_MONOTONIC_COARSE
            d_clk = CLOCK_MONOTONIC;
            break;
        case 2: // CLOCK_PROCESS_CPUTIME_ID
            d_clk = CLOCK_PROCESS_CPUTIME_ID;
            break;
        case 3: // CLOCK_THREAD_CPUTIME_ID
            d_clk = CLOCK_THREAD_CPUTIME_ID;
            break;
        case 4: // CLOCK_MONOTONIC_RAW
            d_clk = CLOCK_MONOTONIC_RAW;
            break;
        case 7: // CLOCK_BOOTTIME
            d_clk = CLOCK_MONOTONIC;
            break;
        default:
            set_bionic_linux_errno(EINVAL);
            return -1;
    }
    if (clock_gettime(d_clk, tp) != 0) {
        sync_bionic_errno_from_darwin();
        return -1;
    }
    return 0;
}

int corefp_shim_gettimeofday(corefp_linux_timeval_t *tv, void *tz) {
    struct timeval dtv;
    if (gettimeofday(&dtv, tz) != 0) {
        sync_bionic_errno_from_darwin();
        return -1;
    }
    if (tv) {
        tv->tv_sec = (int64_t)dtv.tv_sec;
        tv->tv_usec = (int64_t)dtv.tv_usec;
    }
    return 0;
}

time_t corefp_shim_time(time_t *tloc) {
    time_t r = time(tloc);
    if (r == (time_t)-1) {
        sync_bionic_errno_from_darwin();
    }
    return r;
}

time_t corefp_shim_mktime(struct tm *tm_val) {
    if (!tm_val) {
        set_bionic_linux_errno(EINVAL);
        return (time_t)-1;
    }
    time_t r = mktime(tm_val);
    if (r == (time_t)-1) {
        sync_bionic_errno_from_darwin();
    }
    return r;
}

int corefp_shim_nanosleep(const struct timespec *req, struct timespec *rem) {
    int rc = nanosleep(req, rem);
    if (rc != 0) sync_bionic_errno_from_darwin();
    return rc;
}

int corefp_shim_usleep(useconds_t usec) {
    int rc = usleep(usec);
    if (rc != 0) sync_bionic_errno_from_darwin();
    return rc;
}

unsigned int corefp_shim_sleep(unsigned int seconds) {
    return sleep(seconds);
}

// ---------------------------------------------------------------------------
// Filesystem, stat layout translation, open flags translation, ADI redirection.
// ---------------------------------------------------------------------------

static void convert_darwin_stat_to_linux(const struct stat *dst, corefp_linux_stat_t *lst) {
    memset(lst, 0, sizeof(*lst));
    lst->st_dev = (uint64_t)(uint32_t)dst->st_dev;
    lst->st_ino = (uint64_t)dst->st_ino;
    lst->st_mode = (uint32_t)dst->st_mode;
    lst->st_nlink = (uint32_t)dst->st_nlink;
    lst->st_uid = (uint32_t)dst->st_uid;
    lst->st_gid = (uint32_t)dst->st_gid;
    lst->st_rdev = (uint64_t)(uint32_t)dst->st_rdev;
    lst->st_size = (int64_t)dst->st_size;
    lst->st_blksize = (int32_t)dst->st_blksize;
    lst->st_blocks = (int64_t)dst->st_blocks;
    lst->st_atime_sec = (int64_t)dst->st_atimespec.tv_sec;
    lst->st_atime_nsec = (int64_t)dst->st_atimespec.tv_nsec;
    lst->st_mtime_sec = (int64_t)dst->st_mtimespec.tv_sec;
    lst->st_mtime_nsec = (int64_t)dst->st_mtimespec.tv_nsec;
    lst->st_ctime_sec = (int64_t)dst->st_ctimespec.tv_sec;
    lst->st_ctime_nsec = (int64_t)dst->st_ctimespec.tv_nsec;
}

int corefp_shim_stat(const char *path, corefp_linux_stat_t *buf) {
    if (!path || !buf) {
        set_bionic_linux_errno(EFAULT);
        return -1;
    }
    char translated[PATH_MAX];
    if (corefp_bionic_translate_path(path, translated, sizeof(translated)) != 0) {
        set_bionic_linux_errno(EACCES);
        return -1;
    }
    struct stat st;
    if (stat(translated, &st) != 0) {
        sync_bionic_errno_from_darwin();
        return -1;
    }
    convert_darwin_stat_to_linux(&st, buf);
    return 0;
}

int corefp_shim_lstat(const char *path, corefp_linux_stat_t *buf) {
    if (!path || !buf) {
        set_bionic_linux_errno(EFAULT);
        return -1;
    }
    char translated[PATH_MAX];
    if (corefp_bionic_translate_path(path, translated, sizeof(translated)) != 0) {
        set_bionic_linux_errno(EACCES);
        return -1;
    }
    struct stat st;
    if (lstat(translated, &st) != 0) {
        sync_bionic_errno_from_darwin();
        return -1;
    }
    convert_darwin_stat_to_linux(&st, buf);
    return 0;
}

int corefp_shim_fstat(int fd, corefp_linux_stat_t *buf) {
    if (!buf) {
        set_bionic_linux_errno(EFAULT);
        return -1;
    }
    struct stat st;
    if (fstat(fd, &st) != 0) {
        sync_bionic_errno_from_darwin();
        return -1;
    }
    convert_darwin_stat_to_linux(&st, buf);
    return 0;
}

int corefp_shim_fstatat(int dirfd, const char *path, corefp_linux_stat_t *buf, int linux_flags) {
    if (!path || !buf) {
        set_bionic_linux_errno(EFAULT);
        return -1;
    }
    int d_dirfd = (dirfd == -100) ? AT_FDCWD : dirfd; // Linux AT_FDCWD == -100
    int d_flags = ((linux_flags & 0x100) != 0) ? AT_SYMLINK_NOFOLLOW : 0;
    char translated[PATH_MAX];
    if (path[0] == '/') {
        if (corefp_bionic_translate_path(path, translated, sizeof(translated)) != 0) {
            set_bionic_linux_errno(EACCES);
            return -1;
        }
        path = translated;
    }
    struct stat st;
    if (fstatat(d_dirfd, path, &st, d_flags) != 0) {
        sync_bionic_errno_from_darwin();
        return -1;
    }
    convert_darwin_stat_to_linux(&st, buf);
    return 0;
}

static int linux_to_darwin_oflags(int lf) {
    int df = lf & 3; // O_RDONLY / O_WRONLY / O_RDWR
    if (lf & 0x000040) df |= O_CREAT;
    if (lf & 0x000080) df |= O_EXCL;
    if (lf & 0x000100) df |= O_NOCTTY;
    if (lf & 0x000200) df |= O_TRUNC;
    if (lf & 0x000400) df |= O_APPEND;
    if (lf & 0x000800) df |= O_NONBLOCK;
    if (lf & 0x004000) df |= O_DIRECTORY;
    if (lf & 0x008000) df |= O_NOFOLLOW;
    if (lf & 0x080000) df |= O_CLOEXEC;
    if (lf & 0x101000) df |= O_SYNC;
    return df;
}

static void ensure_parent_dirs(const char *path) {
    char tmp[PATH_MAX];
    size_t len = strlen(path);
    if (len == 0 || len >= sizeof(tmp)) return;
    memcpy(tmp, path, len + 1);
    for (char *p = tmp + 1; *p != '\0'; ++p) {
        if (*p == '/') {
            *p = '\0';
            (void)mkdir(tmp, 0700);
            *p = '/';
        }
    }
}

int corefp_shim_open(const char *path, int linux_flags, unsigned int mode) {
    if (!path) {
        set_bionic_linux_errno(EFAULT);
        return -1;
    }
    char translated[PATH_MAX];
    if (corefp_bionic_translate_path(path, translated, sizeof(translated)) != 0) {
        set_bionic_linux_errno(EACCES);
        return -1;
    }
    int df = linux_to_darwin_oflags(linux_flags);
    if ((df & O_CREAT) != 0 && strcmp(translated, path) != 0) {
        ensure_parent_dirs(translated);
    }
    int fd = open(translated, df, (mode_t)(mode & 07777u));
    if (fd < 0) {
        sync_bionic_errno_from_darwin();
    }
    return fd;
}

int corefp_shim_openat(int dirfd, const char *path, int linux_flags, unsigned int mode) {
    if (!path) {
        set_bionic_linux_errno(EFAULT);
        return -1;
    }
    int d_dirfd = (dirfd == -100) ? AT_FDCWD : dirfd;
    int df = linux_to_darwin_oflags(linux_flags);
    char translated[PATH_MAX];
    if (path[0] == '/') {
        if (corefp_bionic_translate_path(path, translated, sizeof(translated)) != 0) {
            set_bionic_linux_errno(EACCES);
            return -1;
        }
        if ((df & O_CREAT) != 0 && strcmp(translated, path) != 0) {
            ensure_parent_dirs(translated);
        }
        path = translated;
    }
    int fd = openat(d_dirfd, path, df, (mode_t)(mode & 07777u));
    if (fd < 0) {
        sync_bionic_errno_from_darwin();
    }
    return fd;
}

ssize_t corefp_shim_read(int fd, void *buf, size_t count) {
    ssize_t n = read(fd, buf, count);
    if (n < 0) sync_bionic_errno_from_darwin();
    return n;
}

ssize_t corefp_shim_pread(int fd, void *buf, size_t count, off_t offset) {
    ssize_t n = pread(fd, buf, count, offset);
    if (n < 0) sync_bionic_errno_from_darwin();
    return n;
}

ssize_t corefp_shim_write(int fd, const void *buf, size_t count) {
    ssize_t n = write(fd, buf, count);
    if (n < 0) sync_bionic_errno_from_darwin();
    return n;
}

int corefp_shim_close(int fd) {
    int rc = close(fd);
    if (rc != 0) sync_bionic_errno_from_darwin();
    return rc;
}

off_t corefp_shim_lseek(int fd, off_t offset, int whence) {
    off_t r = lseek(fd, offset, whence);
    if (r == (off_t)-1) sync_bionic_errno_from_darwin();
    return r;
}

int corefp_shim_ftruncate(int fd, off_t length) {
    int rc = ftruncate(fd, length);
    if (rc != 0) sync_bionic_errno_from_darwin();
    return rc;
}

int corefp_shim_unlink(const char *path) {
    char translated[PATH_MAX];
    if (corefp_bionic_translate_path(path, translated, sizeof(translated)) != 0) {
        set_bionic_linux_errno(EACCES);
        return -1;
    }
    int rc = unlink(translated);
    if (rc != 0) sync_bionic_errno_from_darwin();
    return rc;
}

int corefp_shim_mkdir(const char *path, mode_t mode) {
    char translated[PATH_MAX];
    if (corefp_bionic_translate_path(path, translated, sizeof(translated)) != 0) {
        set_bionic_linux_errno(EACCES);
        return -1;
    }
    if (strcmp(translated, path) != 0) {
        ensure_parent_dirs(translated);
    }
    int rc = mkdir(translated, mode);
    if (rc != 0) sync_bionic_errno_from_darwin();
    return rc;
}

int corefp_shim_rename(const char *oldpath, const char *newpath) {
    char t_old[PATH_MAX], t_new[PATH_MAX];
    if (corefp_bionic_translate_path(oldpath, t_old, sizeof(t_old)) != 0 ||
        corefp_bionic_translate_path(newpath, t_new, sizeof(t_new)) != 0) {
        set_bionic_linux_errno(EACCES);
        return -1;
    }
    int rc = rename(t_old, t_new);
    if (rc != 0) sync_bionic_errno_from_darwin();
    return rc;
}

int corefp_shim_access(const char *path, int mode) {
    char translated[PATH_MAX];
    if (corefp_bionic_translate_path(path, translated, sizeof(translated)) != 0) {
        set_bionic_linux_errno(EACCES);
        return -1;
    }
    int rc = access(translated, mode);
    if (rc != 0) sync_bionic_errno_from_darwin();
    return rc;
}

int corefp_shim_chmod(const char *path, mode_t mode) {
    char translated[PATH_MAX];
    if (corefp_bionic_translate_path(path, translated, sizeof(translated)) != 0) {
        set_bionic_linux_errno(EACCES);
        return -1;
    }
    int rc = chmod(translated, mode);
    if (rc != 0) sync_bionic_errno_from_darwin();
    return rc;
}

mode_t corefp_shim_umask(mode_t mask) {
    return umask(mask);
}

int corefp_shim_flock(int fd, int operation) {
    int rc = flock(fd, operation);
    if (rc != 0) sync_bionic_errno_from_darwin();
    return rc;
}

// ---------------------------------------------------------------------------
// Linux AArch64 socket() and network ioctl() translation (SIOCGIFCONF /
// SIOCGIFFLAGS / SIOCGIFHWADDR used by Android CoreFP hardware fingerprinting).
// ---------------------------------------------------------------------------

typedef struct corefp_linux_sockaddr {
    uint16_t l_family;
    uint8_t l_data[14];
} corefp_linux_sockaddr_t;

typedef struct corefp_linux_ifreq {
    char l_name[16];
    union {
        corefp_linux_sockaddr_t l_addr;
        corefp_linux_sockaddr_t l_hwaddr;
        int16_t l_flags;
        uint8_t raw[24];
    } u;
} corefp_linux_ifreq_t;

typedef struct corefp_linux_ifconf {
    int32_t l_len;
    int32_t _pad;
    void *l_buf;
} corefp_linux_ifconf_t;

_Static_assert(sizeof(corefp_linux_sockaddr_t) == 16, "Linux sockaddr must be 16 bytes");
_Static_assert(sizeof(corefp_linux_ifreq_t) == 40, "Linux AArch64 ifreq must be 40 bytes");
_Static_assert(sizeof(corefp_linux_ifconf_t) == 16, "Linux AArch64 ifconf must be 16 bytes");

static void query_primary_mac_and_ipv4(uint8_t out_mac[6], uint8_t out_ipv4[4]) {
    // Deterministic fallback LAA MAC and loopback IPv4 if no active en0 interface is found.
    static const uint8_t kFallbackMac[6] = {0x02, 0x55, 0x4e, 0x58, 0x00, 0x01};
    static const uint8_t kFallbackIp[4] = {10, 0, 0, 2};
    memcpy(out_mac, kFallbackMac, 6);
    memcpy(out_ipv4, kFallbackIp, 4);

    struct ifaddrs *ifas = NULL;
    if (getifaddrs(&ifas) != 0 || !ifas) {
        return;
    }
    bool have_mac = false;
    bool have_ip = false;
    for (struct ifaddrs *ifa = ifas; ifa != NULL; ifa = ifa->ifa_next) {
        if (!ifa->ifa_name || !ifa->ifa_addr) continue;
        bool is_en0 = (strcmp(ifa->ifa_name, "en0") == 0);
        if (ifa->ifa_addr->sa_family == AF_LINK && (!have_mac || is_en0)) {
            const struct sockaddr_dl *sdl = (const struct sockaddr_dl *)(const void *)ifa->ifa_addr;
            if (sdl->sdl_alen == 6) {
                const uint8_t *ll = (const uint8_t *)LLADDR(sdl);
                bool non_zero = false;
                for (int k = 0; k < 6; ++k) {
                    if (ll[k] != 0) non_zero = true;
                }
                if (non_zero) {
                    memcpy(out_mac, ll, 6);
                    have_mac = true;
                }
            }
        } else if (ifa->ifa_addr->sa_family == AF_INET && (!have_ip || is_en0)) {
            if ((ifa->ifa_flags & IFF_LOOPBACK) == 0) {
                const struct sockaddr_in *sin = (const struct sockaddr_in *)(const void *)ifa->ifa_addr;
                memcpy(out_ipv4, &sin->sin_addr.s_addr, 4);
                have_ip = true;
            }
        }
    }
    freeifaddrs(ifas);
}

int corefp_shim_socket(int linux_domain, int linux_type, int protocol) {
    int d_domain = linux_domain;
    if (linux_domain == 10) {
        d_domain = AF_INET6;
    } else if (linux_domain == 16) {
        // AF_NETLINK has no Darwin equivalent.
        set_bionic_linux_errno(97); // Linux EAFNOSUPPORT
        return -1;
    }
    bool nonblock = (linux_type & 0x000800) != 0;
    bool cloexec = (linux_type & 0x080000) != 0;
    int d_type = linux_type & 0xff;
    int fd = socket(d_domain, d_type, protocol);
    if (fd < 0) {
        sync_bionic_errno_from_darwin();
        return -1;
    }
    if (cloexec) {
        (void)fcntl(fd, F_SETFD, FD_CLOEXEC);
    }
    if (nonblock) {
        int fl = fcntl(fd, F_GETFL, 0);
        if (fl >= 0) (void)fcntl(fd, F_SETFL, fl | O_NONBLOCK);
    }
    return fd;
}

int corefp_shim_ioctl(int fd, unsigned long linux_req, void *arg) {
    (void)fd;
    if (!arg) {
        set_bionic_linux_errno(EFAULT);
        return -1;
    }
    switch (linux_req) {
        case 0x8912UL: { // Linux SIOCGIFCONF
            corefp_linux_ifconf_t ifc;
            memcpy(&ifc, arg, sizeof(ifc));
            if (ifc.l_buf == NULL) {
                ifc.l_len = (int32_t)sizeof(corefp_linux_ifreq_t);
                memcpy(arg, &ifc, sizeof(ifc));
                return 0;
            }
            if (ifc.l_len < (int32_t)sizeof(corefp_linux_ifreq_t)) {
                ifc.l_len = 0;
                memcpy(arg, &ifc, sizeof(ifc));
                return 0;
            }
            uint8_t mac[6], ipv4[4];
            query_primary_mac_and_ipv4(mac, ipv4);
            corefp_linux_ifreq_t req;
            memset(&req, 0, sizeof(req));
            strlcpy(req.l_name, "wlan0", sizeof(req.l_name));
            req.u.l_addr.l_family = 2; // Linux AF_INET
            memcpy(req.u.l_addr.l_data + 2, ipv4, 4);
            memcpy(ifc.l_buf, &req, sizeof(req));
            ifc.l_len = (int32_t)sizeof(corefp_linux_ifreq_t);
            memcpy(arg, &ifc, sizeof(ifc));
            return 0;
        }
        case 0x8913UL: { // Linux SIOCGIFFLAGS
            corefp_linux_ifreq_t req;
            memcpy(&req, arg, sizeof(req));
            // Linux IFF_UP(0x1) | IFF_BROADCAST(0x2) | IFF_RUNNING(0x40) | IFF_MULTICAST(0x1000)
            req.u.l_flags = (int16_t)0x1043;
            memcpy(arg, &req, sizeof(req));
            return 0;
        }
        case 0x8927UL: { // Linux SIOCGIFHWADDR
            uint8_t mac[6], ipv4[4];
            query_primary_mac_and_ipv4(mac, ipv4);
            corefp_linux_ifreq_t req;
            memcpy(&req, arg, sizeof(req));
            memset(&req.u.l_hwaddr, 0, sizeof(req.u.l_hwaddr));
            req.u.l_hwaddr.l_family = 1; // Linux ARPHRD_ETHER
            memcpy(req.u.l_hwaddr.l_data, mac, 6);
            memcpy(arg, &req, sizeof(req));
            return 0;
        }
        case 0x541BUL: { // Linux FIONREAD
            int avail = 0;
            if (ioctl(fd, FIONREAD, &avail) != 0) {
                sync_bionic_errno_from_darwin();
                return -1;
            }
            memcpy(arg, &avail, sizeof(avail));
            return 0;
        }
        default:
            set_bionic_linux_errno(ENOTTY);
            return -1;
    }
}

// ---------------------------------------------------------------------------
// Bionic stdio (__sF sentinel array + fopen/fclose/fflush/fputc/fwrite).
// ---------------------------------------------------------------------------

// Bionic LP64 sizeof(struct __sFILE) == 152 bytes; __sF[0..2] = stdin/stdout/stderr.
#define COREFP_BIONIC_FILE_SIZE 152u
static uint8_t g_bionic_sF[3u * COREFP_BIONIC_FILE_SIZE];

static FILE *translate_bionic_file(void *guest_fp) {
    if (!guest_fp) return NULL;
    uintptr_t p = (uintptr_t)guest_fp;
    uintptr_t base = (uintptr_t)g_bionic_sF;
    if (p == base) return stdin;
    if (p == base + COREFP_BIONIC_FILE_SIZE) return stdout;
    if (p == base + 2u * COREFP_BIONIC_FILE_SIZE) return stderr;
    return (FILE *)guest_fp;
}

FILE *corefp_shim_fopen(const char *path, const char *mode) {
    if (!path || !mode) {
        set_bionic_linux_errno(EFAULT);
        return NULL;
    }
    char translated[PATH_MAX];
    if (corefp_bionic_translate_path(path, translated, sizeof(translated)) != 0) {
        set_bionic_linux_errno(EACCES);
        return NULL;
    }
    if ((strchr(mode, 'w') || strchr(mode, 'a')) && strcmp(translated, path) != 0) {
        ensure_parent_dirs(translated);
    }
    FILE *fp = fopen(translated, mode);
    if (!fp) sync_bionic_errno_from_darwin();
    return fp;
}

int corefp_shim_fclose(void *guest_fp) {
    FILE *fp = translate_bionic_file(guest_fp);
    if (!fp) return EOF;
    if (fp == stdin || fp == stdout || fp == stderr) return 0;
    int rc = fclose(fp);
    if (rc != 0) sync_bionic_errno_from_darwin();
    return rc;
}

int corefp_shim_fflush(void *guest_fp) {
    FILE *fp = guest_fp ? translate_bionic_file(guest_fp) : NULL;
    int rc = fflush(fp);
    if (rc != 0) sync_bionic_errno_from_darwin();
    return rc;
}

int corefp_shim_fputc(int c, void *guest_fp) {
    FILE *fp = translate_bionic_file(guest_fp);
    if (!fp) return EOF;
    return fputc(c, fp);
}

size_t corefp_shim_fwrite(const void *ptr, size_t size, size_t nmemb, void *guest_fp) {
    FILE *fp = translate_bionic_file(guest_fp);
    if (!fp) return 0;
    return fwrite(ptr, size, nmemb, fp);
}

// ---------------------------------------------------------------------------
// Memory mapping & heap shims.
// ---------------------------------------------------------------------------

void *corefp_shim_mmap(void *addr, size_t length, int prot, int linux_flags, int fd, off_t offset) {
    int d_flags = 0;
    if (linux_flags & 0x01) d_flags |= MAP_SHARED;
    if (linux_flags & 0x02) d_flags |= MAP_PRIVATE;
    if (linux_flags & 0x10) d_flags |= MAP_FIXED;
    if (linux_flags & 0x20) d_flags |= MAP_ANON;
    void *p = mmap(addr, length, prot, d_flags, fd, offset);
    if (p == MAP_FAILED) {
        sync_bionic_errno_from_darwin();
    }
    return p;
}

int corefp_shim_munmap(void *addr, size_t length) {
    int rc = munmap(addr, length);
    if (rc != 0) sync_bionic_errno_from_darwin();
    return rc;
}

int corefp_shim_mprotect(void *addr, size_t length, int prot) {
    int rc = mprotect(addr, length, prot);
    if (rc != 0) sync_bionic_errno_from_darwin();
    return rc;
}

void *corefp_shim_malloc(size_t sz) {
    void *p = malloc(sz);
    if (!p && sz > 0) sync_bionic_errno_from_darwin();
    return p;
}

void *corefp_shim_calloc(size_t count, size_t sz) {
    void *p = calloc(count, sz);
    if (!p && count > 0 && sz > 0) sync_bionic_errno_from_darwin();
    return p;
}

void *corefp_shim_realloc(void *ptr, size_t sz) {
    void *p = realloc(ptr, sz);
    if (!p && sz > 0) sync_bionic_errno_from_darwin();
    return p;
}

void corefp_shim_free(void *ptr) {
    free(ptr);
}

int corefp_shim_posix_memalign(void **memptr, size_t alignment, size_t size) {
    return darwin_to_linux_errno(posix_memalign(memptr, alignment, size));
}

// ---------------------------------------------------------------------------
// Memory / string / fortified helpers.
// ---------------------------------------------------------------------------

void *corefp_shim_memcpy(void *dst, const void *src, size_t n) { return memcpy(dst, src, n); }
void *corefp_shim_memmove(void *dst, const void *src, size_t n) { return memmove(dst, src, n); }
void *corefp_shim_memset(void *dst, int c, size_t n) { return memset(dst, c, n); }
int corefp_shim_memcmp(const void *a, const void *b, size_t n) { return memcmp(a, b, n); }
void *corefp_shim_memchr(const void *s, int c, size_t n) { return memchr(s, c, n); }
void *corefp_shim_memmem(const void *h, size_t hlen, const void *n, size_t nlen) { return memmem(h, hlen, n, nlen); }
size_t corefp_shim_strlen(const char *s) { return strlen(s); }
size_t corefp_shim_strnlen(const char *s, size_t maxlen) { return strnlen(s, maxlen); }
int corefp_shim_strcmp(const char *a, const char *b) { return strcmp(a, b); }
int corefp_shim_strncmp(const char *a, const char *b, size_t n) { return strncmp(a, b, n); }
char *corefp_shim_strcpy(char *dst, const char *src) { return strcpy(dst, src); }
char *corefp_shim_strncpy(char *dst, const char *src, size_t n) { return strncpy(dst, src, n); }
size_t corefp_shim_strlcpy(char *dst, const char *src, size_t n) { return strlcpy(dst, src, n); }
char *corefp_shim_strcat(char *dst, const char *src) { return strcat(dst, src); }
char *corefp_shim_strncat(char *dst, const char *src, size_t n) { return strncat(dst, src, n); }
char *corefp_shim_strchr(const char *s, int c) { return strchr(s, c); }
char *corefp_shim_strrchr(const char *s, int c) { return strrchr(s, c); }
char *corefp_shim_strstr(const char *h, const char *n) { return strstr(h, n); }
char *corefp_shim_strdup(const char *s) { return strdup(s); }
int corefp_shim_strcoll(const char *a, const char *b) { return strcoll(a, b); }
size_t corefp_shim_strcspn(const char *s, const char *reject) { return strcspn(s, reject); }
size_t corefp_shim_strspn(const char *s, const char *accept) { return strspn(s, accept); }
char *corefp_shim_strpbrk(const char *s, const char *accept) { return strpbrk(s, accept); }
char *corefp_shim_strtok(char *s, const char *delim) { return strtok(s, delim); }
size_t corefp_shim_strxfrm(char *dst, const char *src, size_t n) { return strxfrm(dst, src, n); }
char *corefp_shim_strerror(int errnum) { return strerror(errnum); }
int corefp_shim_atoi(const char *s) { return s ? atoi(s) : 0; }
long long corefp_shim_atoll(const char *s) { return s ? atoll(s) : 0LL; }

void *corefp_shim___memcpy_chk(void *dst, const void *src, size_t n, size_t dstlen) {
    if (n > dstlen) corefp_shim___stack_chk_fail();
    return memcpy(dst, src, n);
}

void *corefp_shim___memmove_chk(void *dst, const void *src, size_t n, size_t dstlen) {
    if (n > dstlen) corefp_shim___stack_chk_fail();
    return memmove(dst, src, n);
}

void *corefp_shim___memset_chk(void *dst, int c, size_t n, size_t dstlen) {
    if (n > dstlen) corefp_shim___stack_chk_fail();
    return memset(dst, c, n);
}

void *corefp_shim___memchr_chk(const void *s, int c, size_t n, size_t slen) {
    if (n > slen) corefp_shim___stack_chk_fail();
    return memchr(s, c, n);
}

size_t corefp_shim___strlen_chk(const char *s, size_t slen) {
    size_t n = strnlen(s, slen);
    if (n == slen) corefp_shim___stack_chk_fail();
    return n;
}

// ---------------------------------------------------------------------------
// Linux AAPCS64 variadic printf/vsnprintf engine (handles register-passed
// variadic arguments from Linux AArch64 ELFs on Darwin arm64).
// ---------------------------------------------------------------------------

typedef struct {
    bool from_frame;
    const corefp_aapcs64_va_frame_t *frame;
    unsigned gr_idx;
    unsigned vr_idx;
    const uint64_t *stack_ptr;
    corefp_linux_va_list_t vl;
} aapcs64_va_cursor_t;

static uint64_t va_next_gp(aapcs64_va_cursor_t *c) {
    if (c->from_frame) {
        if (c->gr_idx < 8) {
            return c->frame->x[c->gr_idx++];
        }
        uint64_t v = 0;
        memcpy(&v, c->stack_ptr, sizeof(v));
        c->stack_ptr++;
        return v;
    }
    if (c->vl.__gr_offs < 0) {
        const uint8_t *slot = (const uint8_t *)c->vl.__gr_top + c->vl.__gr_offs;
        c->vl.__gr_offs += 8;
        uint64_t v = 0;
        memcpy(&v, slot, sizeof(v));
        return v;
    }
    const uint8_t *sp = (const uint8_t *)c->vl.__stack;
    c->vl.__stack = (void *)(uintptr_t)(sp + 8);
    uint64_t v = 0;
    memcpy(&v, sp, sizeof(v));
    return v;
}

static double va_next_fp(aapcs64_va_cursor_t *c) {
    if (c->from_frame) {
        if (c->vr_idx < 8) {
            return c->frame->d[c->vr_idx++];
        }
        double v = 0.0;
        memcpy(&v, c->stack_ptr, sizeof(v));
        c->stack_ptr++;
        return v;
    }
    if (c->vl.__vr_offs < 0) {
        const uint8_t *slot = (const uint8_t *)c->vl.__vr_top + c->vl.__vr_offs;
        c->vl.__vr_offs += 16;
        double v = 0.0;
        memcpy(&v, slot, sizeof(v));
        return v;
    }
    const uint8_t *sp = (const uint8_t *)c->vl.__stack;
    c->vl.__stack = (void *)(uintptr_t)(sp + 8);
    double v = 0.0;
    memcpy(&v, sp, sizeof(v));
    return v;
}

static int format_aapcs64(char *dst, size_t dst_size, const char *fmt, aapcs64_va_cursor_t *cur) {
    if (!fmt) return -1;
    size_t total = 0;
    const char *p = fmt;

    while (*p != '\0') {
        if (*p != '%') {
            if (dst && dst_size > 0 && total + 1 < dst_size) {
                dst[total] = *p;
            }
            total++;
            p++;
            continue;
        }
        if (p[1] == '%') {
            if (dst && dst_size > 0 && total + 1 < dst_size) {
                dst[total] = '%';
            }
            total++;
            p += 2;
            continue;
        }

        // Build a single self-contained format specifier in spec_buf (replacing '*' width/prec).
        char spec_buf[64];
        size_t sp_len = 0;
        spec_buf[sp_len++] = *p++;
        while (*p && strchr("-+ #0", *p)) {
            if (sp_len + 1 < sizeof(spec_buf)) spec_buf[sp_len++] = *p;
            p++;
        }
        if (*p == '*') {
            int w = (int)va_next_gp(cur);
            int wn = snprintf(spec_buf + sp_len, sizeof(spec_buf) - sp_len, "%d", w);
            if (wn > 0 && sp_len + (size_t)wn < sizeof(spec_buf)) sp_len += (size_t)wn;
            p++;
        } else {
            while (*p >= '0' && *p <= '9') {
                if (sp_len + 1 < sizeof(spec_buf)) spec_buf[sp_len++] = *p;
                p++;
            }
        }
        if (*p == '.') {
            if (sp_len + 1 < sizeof(spec_buf)) spec_buf[sp_len++] = *p;
            p++;
            if (*p == '*') {
                int pr = (int)va_next_gp(cur);
                int pn = snprintf(spec_buf + sp_len, sizeof(spec_buf) - sp_len, "%d", pr);
                if (pn > 0 && sp_len + (size_t)pn < sizeof(spec_buf)) sp_len += (size_t)pn;
                p++;
            } else {
                while (*p >= '0' && *p <= '9') {
                    if (sp_len + 1 < sizeof(spec_buf)) spec_buf[sp_len++] = *p;
                    p++;
                }
            }
        }

        enum { LEN_DEF, LEN_HH, LEN_H, LEN_L, LEN_LL, LEN_Z } len_mod = LEN_DEF;
        if (p[0] == 'l' && p[1] == 'l') {
            len_mod = LEN_LL;
            if (sp_len + 2 < sizeof(spec_buf)) { spec_buf[sp_len++] = 'l'; spec_buf[sp_len++] = 'l'; }
            p += 2;
        } else if (p[0] == 'h' && p[1] == 'h') {
            len_mod = LEN_HH;
            if (sp_len + 2 < sizeof(spec_buf)) { spec_buf[sp_len++] = 'h'; spec_buf[sp_len++] = 'h'; }
            p += 2;
        } else if (p[0] == 'l' || p[0] == 'h' || p[0] == 'z' || p[0] == 't' || p[0] == 'j') {
            if (p[0] == 'l') len_mod = LEN_L;
            else if (p[0] == 'h') len_mod = LEN_H;
            else len_mod = LEN_Z;
            if (sp_len + 1 < sizeof(spec_buf)) spec_buf[sp_len++] = *p;
            p++;
        }

        char conv = *p;
        if (conv == '\0') break;
        p++;
        if (sp_len + 2 >= sizeof(spec_buf)) continue;
        spec_buf[sp_len++] = conv;
        spec_buf[sp_len] = '\0';

        char piece[256];
        char *heap_piece = NULL;
        const char *emit = piece;
        int n = 0;

        switch (conv) {
            case 'd':
            case 'i': {
                uint64_t raw = va_next_gp(cur);
                if (len_mod == LEN_LL) n = snprintf(piece, sizeof(piece), spec_buf, (long long)raw);
                else if (len_mod == LEN_L || len_mod == LEN_Z) n = snprintf(piece, sizeof(piece), spec_buf, (long)raw);
                else n = snprintf(piece, sizeof(piece), spec_buf, (int)raw);
                break;
            }
            case 'u':
            case 'x':
            case 'X':
            case 'o': {
                uint64_t raw = va_next_gp(cur);
                if (len_mod == LEN_LL) n = snprintf(piece, sizeof(piece), spec_buf, (unsigned long long)raw);
                else if (len_mod == LEN_L || len_mod == LEN_Z) n = snprintf(piece, sizeof(piece), spec_buf, (unsigned long)raw);
                else n = snprintf(piece, sizeof(piece), spec_buf, (unsigned int)raw);
                break;
            }
            case 'c': {
                uint64_t raw = va_next_gp(cur);
                n = snprintf(piece, sizeof(piece), spec_buf, (int)raw);
                break;
            }
            case 'p': {
                void *ptr = (void *)(uintptr_t)va_next_gp(cur);
                n = snprintf(piece, sizeof(piece), spec_buf, ptr);
                break;
            }
            case 's': {
                const char *s = (const char *)(uintptr_t)va_next_gp(cur);
                if (!s) s = "(null)";
                n = snprintf(piece, sizeof(piece), spec_buf, s);
                if (n >= (int)sizeof(piece)) {
                    heap_piece = (char *)malloc((size_t)n + 1);
                    if (heap_piece) {
                        snprintf(heap_piece, (size_t)n + 1, spec_buf, s);
                        emit = heap_piece;
                    }
                }
                break;
            }
            case 'f':
            case 'F':
            case 'e':
            case 'E':
            case 'g':
            case 'G': {
                double dv = va_next_fp(cur);
                n = snprintf(piece, sizeof(piece), spec_buf, dv);
                break;
            }
            default:
                piece[0] = '%';
                piece[1] = conv;
                piece[2] = '\0';
                n = 2;
                break;
        }

        if (n > 0) {
            size_t avail = (emit == heap_piece) ? (size_t)n : ((size_t)n < sizeof(piece) ? (size_t)n : sizeof(piece) - 1);
            if (dst && dst_size > 0 && total + 1 < dst_size) {
                size_t room = dst_size - 1 - total;
                size_t copy = avail < room ? avail : room;
                memcpy(dst + total, emit, copy);
            }
            total += (size_t)n;
        }
        free(heap_piece);
    }

    if (dst && dst_size > 0) {
        size_t nul_pos = (total < dst_size) ? total : (dst_size - 1);
        dst[nul_pos] = '\0';
    }
    return (int)total;
}

int corefp_shim_snprintf_va(const corefp_aapcs64_va_frame_t *frame) {
    char *dst = (char *)(uintptr_t)frame->x[0];
    size_t sz = (size_t)frame->x[1];
    const char *fmt = (const char *)(uintptr_t)frame->x[2];
    aapcs64_va_cursor_t cur;
    memset(&cur, 0, sizeof(cur));
    cur.from_frame = true;
    cur.frame = frame;
    cur.gr_idx = 3;
    cur.vr_idx = 0;
    cur.stack_ptr = frame->stack_args;
    return format_aapcs64(dst, sz, fmt, &cur);
}

int corefp_shim___snprintf_chk_va(const corefp_aapcs64_va_frame_t *frame) {
    // __snprintf_chk(char *dst, size_t maxlen, int flag, size_t slen, const char *fmt, ...)
    char *dst = (char *)(uintptr_t)frame->x[0];
    size_t maxlen = (size_t)frame->x[1];
    size_t slen = (size_t)frame->x[3];
    const char *fmt = (const char *)(uintptr_t)frame->x[4];
    if (maxlen > slen) corefp_shim___stack_chk_fail();
    aapcs64_va_cursor_t cur;
    memset(&cur, 0, sizeof(cur));
    cur.from_frame = true;
    cur.frame = frame;
    cur.gr_idx = 5;
    cur.vr_idx = 0;
    cur.stack_ptr = frame->stack_args;
    return format_aapcs64(dst, maxlen, fmt, &cur);
}

int corefp_shim_vsnprintf(char *dst, size_t sz, const char *fmt, const corefp_linux_va_list_t *ap) {
    if (!ap) return -1;
    aapcs64_va_cursor_t cur;
    memset(&cur, 0, sizeof(cur));
    cur.from_frame = false;
    memcpy(&cur.vl, ap, sizeof(cur.vl));
    return format_aapcs64(dst, sz, fmt, &cur);
}

int corefp_shim___vsnprintf_chk(char *dst,
                                size_t maxlen,
                                int flag,
                                size_t slen,
                                const char *fmt,
                                const corefp_linux_va_list_t *ap) {
    (void)flag;
    if (maxlen > slen) corefp_shim___stack_chk_fail();
    return corefp_shim_vsnprintf(dst, maxlen, fmt, ap);
}

int corefp_shim___vsprintf_chk(char *dst,
                               int flag,
                               size_t slen,
                               const char *fmt,
                               const corefp_linux_va_list_t *ap) {
    (void)flag;
    if (!dst || !ap) return -1;
    int n = corefp_shim_vsnprintf(dst, slen, fmt, ap);
    if (n >= 0 && (size_t)n >= slen) corefp_shim___stack_chk_fail();
    return n;
}

int corefp_shim_vasprintf(char **strp, const char *fmt, const corefp_linux_va_list_t *ap) {
    if (!strp || !fmt || !ap) return -1;
    *strp = NULL;
    int needed = corefp_shim_vsnprintf(NULL, 0, fmt, ap);
    if (needed < 0) return -1;
    char *buf = (char *)malloc((size_t)needed + 1u);
    if (!buf) {
        set_bionic_linux_errno(ENOMEM);
        return -1;
    }
    int n = corefp_shim_vsnprintf(buf, (size_t)needed + 1u, fmt, ap);
    if (n < 0) {
        free(buf);
        return -1;
    }
    *strp = buf;
    return n;
}

int corefp_shim_vfprintf(void *guest_fp, const char *fmt, const corefp_linux_va_list_t *ap) {
    FILE *fp = translate_bionic_file(guest_fp);
    if (!fp || !fmt || !ap) return -1;
    char stack_buf[512];
    int n = corefp_shim_vsnprintf(stack_buf, sizeof(stack_buf), fmt, ap);
    if (n < 0) return -1;
    if ((size_t)n < sizeof(stack_buf)) {
        size_t w = fwrite(stack_buf, 1, (size_t)n, fp);
        return (w == (size_t)n) ? n : -1;
    }
    char *heap_buf = (char *)malloc((size_t)n + 1u);
    if (!heap_buf) return -1;
    int n2 = corefp_shim_vsnprintf(heap_buf, (size_t)n + 1u, fmt, ap);
    int res = -1;
    if (n2 >= 0) {
        size_t w = fwrite(heap_buf, 1, (size_t)n2, fp);
        res = (w == (size_t)n2) ? n2 : -1;
    }
    free(heap_buf);
    return res;
}

int corefp_shim_fprintf_va(const corefp_aapcs64_va_frame_t *frame) {
    FILE *fp = translate_bionic_file((void *)(uintptr_t)frame->x[0]);
    const char *fmt = (const char *)(uintptr_t)frame->x[1];
    if (!fp || !fmt) return -1;
    aapcs64_va_cursor_t cur;
    memset(&cur, 0, sizeof(cur));
    cur.from_frame = true;
    cur.frame = frame;
    cur.gr_idx = 2;
    cur.vr_idx = 0;
    cur.stack_ptr = frame->stack_args;
    char stack_buf[512];
    int n = format_aapcs64(stack_buf, sizeof(stack_buf), fmt, &cur);
    if (n < 0) return -1;
    if ((size_t)n < sizeof(stack_buf)) {
        size_t w = fwrite(stack_buf, 1, (size_t)n, fp);
        return (w == (size_t)n) ? n : -1;
    }
    // Re-format into a heap buffer with a fresh cursor.
    memset(&cur, 0, sizeof(cur));
    cur.from_frame = true;
    cur.frame = frame;
    cur.gr_idx = 2;
    cur.vr_idx = 0;
    cur.stack_ptr = frame->stack_args;
    char *heap_buf = (char *)malloc((size_t)n + 1u);
    if (!heap_buf) return -1;
    int n2 = format_aapcs64(heap_buf, (size_t)n + 1u, fmt, &cur);
    int res = -1;
    if (n2 >= 0) {
        size_t w = fwrite(heap_buf, 1, (size_t)n2, fp);
        res = (w == (size_t)n2) ? n2 : -1;
    }
    free(heap_buf);
    return res;
}

void corefp_shim_android_set_abort_message(const char *msg) {
    if (msg) {
        fprintf(stderr, "unixnu-corefp-helper: guest abort: %s\n", msg);
    }
}

void corefp_shim_openlog(const char *ident, int option, int facility) {
    (void)ident;
    (void)option;
    (void)facility;
}

void corefp_shim_syslog_va(const corefp_aapcs64_va_frame_t *frame) {
    int prio = (int)frame->x[0];
    const char *fmt = (const char *)(uintptr_t)frame->x[1];
    if (!fmt) return;
    char buf[512];
    aapcs64_va_cursor_t cur;
    memset(&cur, 0, sizeof(cur));
    cur.from_frame = true;
    cur.frame = frame;
    cur.gr_idx = 2;
    cur.vr_idx = 0;
    cur.stack_ptr = frame->stack_args;
    (void)format_aapcs64(buf, sizeof(buf), fmt, &cur);
    fprintf(stderr, "[corefp/syslog:%d] %s\n", prio, buf);
}

void corefp_shim_closelog(void) {}

int corefp_shim___android_log_write(int prio, const char *tag, const char *msg) {
    (void)prio;
    return fprintf(stderr, "[corefp/%s] %s\n", tag ? tag : "?", msg ? msg : "");
}

int corefp_shim___android_log_print_va(const corefp_aapcs64_va_frame_t *frame) {
    int prio = (int)frame->x[0];
    const char *tag = (const char *)(uintptr_t)frame->x[1];
    const char *fmt = (const char *)(uintptr_t)frame->x[2];
    char buf[512];
    aapcs64_va_cursor_t cur;
    memset(&cur, 0, sizeof(cur));
    cur.from_frame = true;
    cur.frame = frame;
    cur.gr_idx = 3;
    cur.vr_idx = 0;
    cur.stack_ptr = frame->stack_args;
    int n = format_aapcs64(buf, sizeof(buf), fmt, &cur);
    (void)corefp_shim___android_log_write(prio, tag, buf);
    return n;
}

int corefp_shim___android_log_vprint(int prio, const char *tag, const char *fmt, const corefp_linux_va_list_t *ap) {
    char buf[512];
    int n = corefp_shim_vsnprintf(buf, sizeof(buf), fmt, ap);
    (void)corefp_shim___android_log_write(prio, tag, buf);
    return n;
}

// ---------------------------------------------------------------------------
// Runtime introspection, entropy, and linker stubs.
// ---------------------------------------------------------------------------

int corefp_shim_dl_iterate_phdr(int (*callback)(void *, size_t, void *), void *data) {
    (void)callback;
    (void)data;
    return 0;
}

// ---------------------------------------------------------------------------
// Guest ELF module registry & Android dlopen/dlsym/dlclose/dlerror shims.
// ---------------------------------------------------------------------------

#define COREFP_MAX_ELF_MODULES 32u

typedef struct {
    bool in_use;
    bool owned_by_registry;
    char path[PATH_MAX];
    char basename[256];
    corefp_elf_module_t *mod;
} elf_mod_slot_t;

static pthread_mutex_t g_mod_lock = PTHREAD_MUTEX_INITIALIZER;
static elf_mod_slot_t g_elf_modules[COREFP_MAX_ELF_MODULES];
static char g_lib_dir[PATH_MAX] = "";
static int g_synthetic_libc_handle = 0x4c494243;
static _Thread_local char g_dlerror_buf[256];
static _Thread_local bool g_dlerror_pending = false;

static const char *path_basename_c(const char *p) {
    if (!p) return "";
    const char *slash = strrchr(p, '/');
    return slash ? (slash + 1) : p;
}

static void set_dlerror(const char *msg) {
    if (!msg) {
        g_dlerror_pending = false;
        g_dlerror_buf[0] = '\0';
        return;
    }
    strlcpy(g_dlerror_buf, msg, sizeof(g_dlerror_buf));
    g_dlerror_pending = true;
}

int corefp_bionic_set_lib_dir(const char *dir_path) {
    if (!dir_path || dir_path[0] == '\0' || strlen(dir_path) >= sizeof(g_lib_dir)) {
        return -1;
    }
    pthread_mutex_lock(&g_mod_lock);
    strlcpy(g_lib_dir, dir_path, sizeof(g_lib_dir));
    size_t len = strlen(g_lib_dir);
    while (len > 1 && g_lib_dir[len - 1] == '/') {
        g_lib_dir[--len] = '\0';
    }
    pthread_mutex_unlock(&g_mod_lock);
    return 0;
}

const char *corefp_bionic_get_lib_dir(void) {
    return g_lib_dir;
}

int corefp_bionic_register_module(const char *path, corefp_elf_module_t *mod, bool owned_by_registry) {
    if (!path || !mod) return -1;
    pthread_mutex_lock(&g_mod_lock);
    int free_idx = -1;
    for (int i = 0; i < (int)COREFP_MAX_ELF_MODULES; ++i) {
        if (g_elf_modules[i].in_use && g_elf_modules[i].mod == mod) {
            pthread_mutex_unlock(&g_mod_lock);
            return 0;
        }
        if (!g_elf_modules[i].in_use && free_idx < 0) {
            free_idx = i;
        }
    }
    if (free_idx < 0) {
        pthread_mutex_unlock(&g_mod_lock);
        return -1;
    }
    g_elf_modules[free_idx].in_use = true;
    g_elf_modules[free_idx].owned_by_registry = owned_by_registry;
    strlcpy(g_elf_modules[free_idx].path, path, sizeof(g_elf_modules[free_idx].path));
    strlcpy(g_elf_modules[free_idx].basename, path_basename_c(path), sizeof(g_elf_modules[free_idx].basename));
    g_elf_modules[free_idx].mod = mod;
    pthread_mutex_unlock(&g_mod_lock);
    return 0;
}

void corefp_bionic_unregister_module(corefp_elf_module_t *mod) {
    if (!mod) return;
    pthread_mutex_lock(&g_mod_lock);
    for (int i = 0; i < (int)COREFP_MAX_ELF_MODULES; ++i) {
        if (g_elf_modules[i].in_use && g_elf_modules[i].mod == mod) {
            memset(&g_elf_modules[i], 0, sizeof(g_elf_modules[i]));
            break;
        }
    }
    pthread_mutex_unlock(&g_mod_lock);
}

void corefp_bionic_unload_dlopen_modules(void) {
    corefp_elf_module_t *to_unload[COREFP_MAX_ELF_MODULES];
    size_t n = 0;
    pthread_mutex_lock(&g_mod_lock);
    for (int i = (int)COREFP_MAX_ELF_MODULES - 1; i >= 0; --i) {
        if (g_elf_modules[i].in_use && g_elf_modules[i].owned_by_registry) {
            to_unload[n++] = g_elf_modules[i].mod;
            memset(&g_elf_modules[i], 0, sizeof(g_elf_modules[i]));
        }
    }
    pthread_mutex_unlock(&g_mod_lock);
    for (size_t i = 0; i < n; ++i) {
        corefp_elf_unload(to_unload[i]);
    }
}

static corefp_elf_module_t *find_registered_module_by_name(const char *filename) {
    if (!filename || filename[0] == '\0') return NULL;
    const char *base = path_basename_c(filename);
    corefp_elf_module_t *found = NULL;
    pthread_mutex_lock(&g_mod_lock);
    for (int i = 0; i < (int)COREFP_MAX_ELF_MODULES; ++i) {
        if (!g_elf_modules[i].in_use) continue;
        if (strcmp(g_elf_modules[i].path, filename) == 0 ||
            strcmp(g_elf_modules[i].basename, base) == 0) {
            found = g_elf_modules[i].mod;
            break;
        }
    }
    pthread_mutex_unlock(&g_mod_lock);
    return found;
}

static bool is_registered_module_ptr(void *handle) {
    if (!handle) return false;
    bool found = false;
    pthread_mutex_lock(&g_mod_lock);
    for (int i = 0; i < (int)COREFP_MAX_ELF_MODULES; ++i) {
        if (g_elf_modules[i].in_use && g_elf_modules[i].mod == handle) {
            found = true;
            break;
        }
    }
    pthread_mutex_unlock(&g_mod_lock);
    return found;
}

static void *lookup_in_registered_modules(const char *symbol) {
    corefp_elf_module_t *mods[COREFP_MAX_ELF_MODULES];
    size_t n = 0;
    pthread_mutex_lock(&g_mod_lock);
    for (int i = 0; i < (int)COREFP_MAX_ELF_MODULES; ++i) {
        if (g_elf_modules[i].in_use && g_elf_modules[i].mod) {
            mods[n++] = g_elf_modules[i].mod;
        }
    }
    pthread_mutex_unlock(&g_mod_lock);
    for (size_t i = 0; i < n; ++i) {
        void *sym = corefp_elf_lookup_symbol(mods[i], symbol);
        if (sym) return sym;
    }
    return NULL;
}

static bool is_system_bionic_soname(const char *base) {
    return strcmp(base, "libc.so") == 0 || strcmp(base, "libdl.so") == 0 ||
           strcmp(base, "libm.so") == 0 || strcmp(base, "liblog.so") == 0 ||
           strcmp(base, "libz.so") == 0 || strcmp(base, "libstdc++.so") == 0 ||
           strcmp(base, "libc++.so") == 0 || strcmp(base, "libandroid.so") == 0;
}

void *corefp_shim_dlopen(const char *filename, int flags) {
    (void)flags;
    set_dlerror(NULL);
    if (!filename || filename[0] == '\0') {
        return &g_synthetic_libc_handle;
    }
    const char *base = path_basename_c(filename);
    if (is_system_bionic_soname(base)) {
        return &g_synthetic_libc_handle;
    }
    corefp_elf_module_t *existing = find_registered_module_by_name(filename);
    if (existing) {
        return existing;
    }

    char candidate[PATH_MAX];
    bool have_candidate = false;
    struct stat st;
    if (filename[0] == '/' && stat(filename, &st) == 0 && S_ISREG(st.st_mode)) {
        strlcpy(candidate, filename, sizeof(candidate));
        have_candidate = true;
    } else {
        char dir_copy[PATH_MAX];
        pthread_mutex_lock(&g_mod_lock);
        strlcpy(dir_copy, g_lib_dir, sizeof(dir_copy));
        pthread_mutex_unlock(&g_mod_lock);
        if (dir_copy[0] != '\0') {
            int n = snprintf(candidate, sizeof(candidate), "%s/%s", dir_copy, base);
            if (n > 0 && (size_t)n < sizeof(candidate) && stat(candidate, &st) == 0 && S_ISREG(st.st_mode)) {
                have_candidate = true;
            }
        }
    }
    if (!have_candidate) {
        char msg[256];
        snprintf(msg, sizeof(msg), "dlopen: library not found: %s", filename);
        set_dlerror(msg);
        return NULL;
    }

    corefp_elf_module_t *mod = NULL;
    char err_buf[256] = {0};
    int rc = corefp_elf_load_from_file(candidate, corefp_bionic_resolve_symbol, NULL, &mod, err_buf, sizeof(err_buf));
    if (rc != COREFP_ELF_OK || !mod) {
        char msg[256];
        snprintf(msg, sizeof(msg), "dlopen(%s) failed: %s", candidate, err_buf);
        set_dlerror(msg);
        return NULL;
    }
    if (corefp_bionic_register_module(candidate, mod, true) != 0) {
        corefp_elf_unload(mod);
        set_dlerror("dlopen: module registry full");
        return NULL;
    }
    return mod;
}

static void *resolve_bionic_only(const char *name);

void *corefp_shim_dlsym(void *handle, const char *symbol) {
    set_dlerror(NULL);
    if (!symbol || symbol[0] == '\0') {
        set_dlerror("dlsym: invalid symbol");
        return NULL;
    }
    if (handle == NULL || handle == &g_synthetic_libc_handle || handle == (void *)(intptr_t)-1) {
        void *from_elf = lookup_in_registered_modules(symbol);
        if (from_elf) return from_elf;
        void *from_shim = resolve_bionic_only(symbol);
        if (from_shim) return from_shim;
        set_dlerror("dlsym: symbol not found");
        return NULL;
    }
    if (is_registered_module_ptr(handle)) {
        void *sym = corefp_elf_lookup_symbol((const corefp_elf_module_t *)handle, symbol);
        if (sym) return sym;
    }
    set_dlerror("dlsym: symbol not found in handle");
    return NULL;
}

int corefp_shim_dlclose(void *handle) {
    (void)handle;
    // Keep dlopen'd guest ELFs resident until corefp_bionic_unload_dlopen_modules() so late calls remain safe.
    return 0;
}

char *corefp_shim_dlerror(void) {
    if (!g_dlerror_pending) return NULL;
    g_dlerror_pending = false;
    return g_dlerror_buf;
}

// ---------------------------------------------------------------------------
// Android system properties (__system_property_get) & Linux sysinfo / syscall.
// ---------------------------------------------------------------------------

int corefp_shim___system_property_get(const char *name, char *value) {
    if (!value) return 0;
    value[0] = '\0';
    if (!name || name[0] == '\0') return 0;

    static const struct {
        const char *key;
        const char *val;
    } kProps[] = {
        {"ro.serialno", "UXSN0000SHENG"},
        {"ro.boot.serialno", "UXSN0000SHENG"},
        {"ro.product.model", "24018RPACC"},
        {"ro.product.brand", "Xiaomi"},
        {"ro.product.manufacturer", "Xiaomi"},
        {"ro.product.device", "sheng"},
        {"ro.product.name", "sheng"},
        {"ro.hardware", "qcom"},
        {"ro.board.platform", "kalama"},
        {"ro.build.version.release", "14"},
        {"ro.build.version.sdk", "34"},
        {"ro.build.id", "UKQ1.231003.002"},
        {"ro.build.type", "user"},
        {"ro.build.tags", "release-keys"},
        {"ro.build.fingerprint", "Xiaomi/sheng/sheng:14/UKQ1.231003.002/V816:user/release-keys"},
        {"ro.debuggable", "0"},
        {"ro.secure", "1"},
        {"persist.sys.timezone", "UTC"},
    };
    for (size_t i = 0; i < sizeof(kProps) / sizeof(kProps[0]); ++i) {
        if (strcmp(name, kProps[i].key) == 0) {
            size_t len = strlcpy(value, kProps[i].val, 92u);
            return (int)(len < 92u ? len : 91u);
        }
    }
    return 0;
}

long corefp_shim_sysconf(int linux_name) {
    // Linux AArch64 / Bionic _SC_* values differ from Darwin!
    switch (linux_name) {
        case 2:  // _SC_CLK_TCK
            return sysconf(_SC_CLK_TCK);
        case 30: // Linux _SC_PAGESIZE / _SC_PAGE_SIZE (Darwin is 29!)
            return sysconf(_SC_PAGESIZE);
        case 83: // Linux _SC_NPROCESSORS_CONF
        case 84: // Linux _SC_NPROCESSORS_ONLN
            return sysconf(_SC_NPROCESSORS_ONLN);
        default:
            set_bionic_linux_errno(EINVAL);
            return -1;
    }
}

int corefp_shim_getpagesize(void) {
    long ps = sysconf(_SC_PAGESIZE);
    return ps > 0 ? (int)ps : 16384;
}

typedef struct corefp_linux_sysinfo {
    int64_t uptime;
    uint64_t loads[3];
    uint64_t totalram;
    uint64_t freeram;
    uint64_t sharedram;
    uint64_t bufferram;
    uint64_t totalswap;
    uint64_t freeswap;
    uint16_t procs;
    uint16_t pad;
    uint32_t _pad2;
    uint64_t totalhigh;
    uint64_t freehigh;
    uint32_t mem_unit;
    uint32_t _pad3;
} corefp_linux_sysinfo_t;

_Static_assert(sizeof(corefp_linux_sysinfo_t) == 112, "Linux AArch64 struct sysinfo must be 112 bytes");

int corefp_shim_sysinfo(corefp_linux_sysinfo_t *info) {
    if (!info) {
        set_bionic_linux_errno(EFAULT);
        return -1;
    }
    memset(info, 0, sizeof(*info));
    struct timespec ts;
    if (clock_gettime(CLOCK_MONOTONIC, &ts) == 0) {
        info->uptime = (int64_t)ts.tv_sec;
    }
    uint64_t memsize = 0;
    size_t msz = sizeof(memsize);
    if (sysctlbyname("hw.memsize", &memsize, &msz, NULL, 0) == 0 && memsize > 0) {
        info->totalram = memsize;
        info->freeram = memsize / 2u;
    } else {
        info->totalram = 4ULL * 1024ULL * 1024ULL * 1024ULL;
        info->freeram = 2ULL * 1024ULL * 1024ULL * 1024ULL;
    }
    info->procs = 64;
    info->mem_unit = 1;
    return 0;
}

long corefp_shim_syscall(long number,
                         uint64_t a0,
                         uint64_t a1,
                         uint64_t a2,
                         uint64_t a3,
                         uint64_t a4,
                         uint64_t a5) {
    (void)a3;
    (void)a4;
    (void)a5;
    switch (number) {
        case 113: // Linux AArch64 SYS_clock_gettime
            return (long)corefp_shim_clock_gettime((int)a0, (struct timespec *)(uintptr_t)a1);
        case 172: // Linux AArch64 SYS_getpid
            return (long)getpid();
        case 178: { // Linux AArch64 SYS_gettid
            uint64_t tid = 0;
            (void)pthread_threadid_np(NULL, &tid);
            return (long)(tid & 0x7fffffffu);
        }
        case 278: // Linux AArch64 SYS_getrandom
            if (!a0 && a1 > 0) {
                set_bionic_linux_errno(EFAULT);
                return -1;
            }
            if (a1 > 0) arc4random_buf((void *)(uintptr_t)a0, (size_t)a1);
            return (long)a1;
        default:
            (void)a2;
            set_bionic_linux_errno(38); // Linux ENOSYS
            return -1;
    }
}

unsigned long corefp_shim_getauxval(unsigned long type) {
    corefp_bionic_init();
    switch (type) {
        case 6: { // AT_PAGESZ
            long ps = sysconf(_SC_PAGESIZE);
            return ps > 0 ? (unsigned long)ps : 16384UL;
        }
        case 16: // AT_HWCAP (FP | ASIMD | AES | PMULL | SHA1 | SHA2 | CRC32)
            return 0xffUL;
        case 23: // AT_SECURE
            return 0UL;
        case 25: // AT_RANDOM
            return (unsigned long)(uintptr_t)g_bionic_at_random;
        case 26: // AT_HWCAP2
            return 0UL;
        default:
            set_bionic_linux_errno(ENOENT);
            return 0UL;
    }
}

uint32_t corefp_shim_arc4random(void) { return arc4random(); }
void corefp_shim_arc4random_buf(void *buf, size_t nbytes) { arc4random_buf(buf, nbytes); }
uint32_t corefp_shim_arc4random_uniform(uint32_t upper) { return arc4random_uniform(upper); }

ssize_t corefp_shim_getrandom(void *buf, size_t buflen, unsigned int flags) {
    (void)flags;
    if (!buf && buflen > 0) {
        set_bionic_linux_errno(EFAULT);
        return -1;
    }
    if (buflen > 0) {
        arc4random_buf(buf, buflen);
    }
    return (ssize_t)buflen;
}

pid_t corefp_shim_getpid(void) { return getpid(); }
pid_t corefp_shim_gettid(void) {
    uint64_t tid = 0;
    (void)pthread_threadid_np(NULL, &tid);
    return (pid_t)(tid & 0x7fffffffu);
}
uid_t corefp_shim_getuid(void) { return getuid(); }
uid_t corefp_shim_geteuid(void) { return geteuid(); }
char *corefp_shim_getenv(const char *name) { return name ? getenv(name) : NULL; }
void corefp_shim_abort(void) { abort(); }
int corefp_shim_sched_yield(void) { return sched_yield(); }

int corefp_shim___register_atfork(void (*prepare)(void), void (*parent)(void), void (*child)(void), void *dso) {
    (void)prepare;
    (void)parent;
    (void)child;
    (void)dso;
    return 0;
}

int corefp_shim___cxa_atexit(void (*func)(void *), void *arg, void *dso_handle) {
    (void)func;
    (void)arg;
    (void)dso_handle;
    return 0;
}

void corefp_shim___cxa_finalize(void *dso_handle) {
    (void)dso_handle;
}

uint64_t corefp_shim_test_observe_x18(void) {
    return corefp_x18_read_current();
}

// ---------------------------------------------------------------------------
// Extern declarations for all x18-restoring trampoline symbols in x18_trampoline.S
// ---------------------------------------------------------------------------

#define DECL_TRAMP(sym) extern void corefp_tramp_##sym(void)

DECL_TRAMP(__errno);
DECL_TRAMP(__stack_chk_fail);
DECL_TRAMP(__android_log_write);
DECL_TRAMP(__android_log_vprint);
DECL_TRAMP(__android_log_print);
DECL_TRAMP(android_set_abort_message);
DECL_TRAMP(openlog);
DECL_TRAMP(syslog);
DECL_TRAMP(closelog);
DECL_TRAMP(pthread_mutex_init);
DECL_TRAMP(pthread_mutex_destroy);
DECL_TRAMP(pthread_mutex_lock);
DECL_TRAMP(pthread_mutex_trylock);
DECL_TRAMP(pthread_mutex_unlock);
DECL_TRAMP(pthread_mutexattr_init);
DECL_TRAMP(pthread_mutexattr_destroy);
DECL_TRAMP(pthread_mutexattr_settype);
DECL_TRAMP(pthread_cond_init);
DECL_TRAMP(pthread_cond_destroy);
DECL_TRAMP(pthread_cond_wait);
DECL_TRAMP(pthread_cond_timedwait);
DECL_TRAMP(pthread_cond_signal);
DECL_TRAMP(pthread_cond_broadcast);
DECL_TRAMP(pthread_key_create);
DECL_TRAMP(pthread_key_delete);
DECL_TRAMP(pthread_getspecific);
DECL_TRAMP(pthread_setspecific);
DECL_TRAMP(pthread_once);
DECL_TRAMP(pthread_create);
DECL_TRAMP(pthread_join);
DECL_TRAMP(pthread_detach);
DECL_TRAMP(pthread_self);
DECL_TRAMP(pthread_equal);
DECL_TRAMP(pthread_rwlock_init);
DECL_TRAMP(pthread_rwlock_destroy);
DECL_TRAMP(pthread_rwlock_rdlock);
DECL_TRAMP(pthread_rwlock_tryrdlock);
DECL_TRAMP(pthread_rwlock_wrlock);
DECL_TRAMP(pthread_rwlock_trywrlock);
DECL_TRAMP(pthread_rwlock_unlock);
DECL_TRAMP(clock_gettime);
DECL_TRAMP(gettimeofday);
DECL_TRAMP(time);
DECL_TRAMP(mktime);
DECL_TRAMP(nanosleep);
DECL_TRAMP(usleep);
DECL_TRAMP(sleep);
DECL_TRAMP(stat);
DECL_TRAMP(fstat);
DECL_TRAMP(lstat);
DECL_TRAMP(fstatat);
DECL_TRAMP(open);
DECL_TRAMP(openat);
DECL_TRAMP(read);
DECL_TRAMP(pread);
DECL_TRAMP(write);
DECL_TRAMP(close);
DECL_TRAMP(lseek);
DECL_TRAMP(ftruncate);
DECL_TRAMP(unlink);
DECL_TRAMP(mkdir);
DECL_TRAMP(rename);
DECL_TRAMP(access);
DECL_TRAMP(chmod);
DECL_TRAMP(umask);
DECL_TRAMP(flock);
DECL_TRAMP(socket);
DECL_TRAMP(ioctl);
DECL_TRAMP(fopen);
DECL_TRAMP(fclose);
DECL_TRAMP(fflush);
DECL_TRAMP(fputc);
DECL_TRAMP(fwrite);
DECL_TRAMP(fprintf);
DECL_TRAMP(vfprintf);
DECL_TRAMP(mmap);
DECL_TRAMP(munmap);
DECL_TRAMP(mprotect);
DECL_TRAMP(malloc);
DECL_TRAMP(calloc);
DECL_TRAMP(realloc);
DECL_TRAMP(free);
DECL_TRAMP(posix_memalign);
DECL_TRAMP(memcpy);
DECL_TRAMP(memmove);
DECL_TRAMP(memset);
DECL_TRAMP(memcmp);
DECL_TRAMP(memchr);
DECL_TRAMP(memmem);
DECL_TRAMP(strlen);
DECL_TRAMP(strnlen);
DECL_TRAMP(strcmp);
DECL_TRAMP(strncmp);
DECL_TRAMP(strcpy);
DECL_TRAMP(strncpy);
DECL_TRAMP(strlcpy);
DECL_TRAMP(strcat);
DECL_TRAMP(strncat);
DECL_TRAMP(strchr);
DECL_TRAMP(strrchr);
DECL_TRAMP(strstr);
DECL_TRAMP(strdup);
DECL_TRAMP(strcoll);
DECL_TRAMP(strcspn);
DECL_TRAMP(strspn);
DECL_TRAMP(strpbrk);
DECL_TRAMP(strtok);
DECL_TRAMP(strxfrm);
DECL_TRAMP(strerror);
DECL_TRAMP(atoi);
DECL_TRAMP(atoll);
DECL_TRAMP(snprintf);
DECL_TRAMP(vsnprintf);
DECL_TRAMP(vasprintf);
DECL_TRAMP(__memcpy_chk);
DECL_TRAMP(__memmove_chk);
DECL_TRAMP(__memset_chk);
DECL_TRAMP(__memchr_chk);
DECL_TRAMP(__strlen_chk);
DECL_TRAMP(__vsnprintf_chk);
DECL_TRAMP(__vsprintf_chk);
DECL_TRAMP(__snprintf_chk);
DECL_TRAMP(dl_iterate_phdr);
DECL_TRAMP(dlopen);
DECL_TRAMP(dlsym);
DECL_TRAMP(dlclose);
DECL_TRAMP(dlerror);
DECL_TRAMP(__system_property_get);
DECL_TRAMP(sysconf);
DECL_TRAMP(getpagesize);
DECL_TRAMP(sysinfo);
DECL_TRAMP(syscall);
DECL_TRAMP(getauxval);
DECL_TRAMP(arc4random);
DECL_TRAMP(arc4random_buf);
DECL_TRAMP(arc4random_uniform);
DECL_TRAMP(getrandom);
DECL_TRAMP(getpid);
DECL_TRAMP(gettid);
DECL_TRAMP(getuid);
DECL_TRAMP(geteuid);
DECL_TRAMP(getenv);
DECL_TRAMP(abort);
DECL_TRAMP(sched_yield);
DECL_TRAMP(__register_atfork);
DECL_TRAMP(__cxa_atexit);
DECL_TRAMP(__cxa_finalize);
DECL_TRAMP(test_observe_x18);

#undef DECL_TRAMP

typedef struct {
    const char *name;
    void *addr;
} shim_entry_t;

#define SHIM_FN(sym) { #sym, (void *)(uintptr_t)corefp_tramp_##sym }

static void *resolve_bionic_only(const char *name) {
    if (strcmp(name, "__stack_chk_guard") == 0) {
        return &g_bionic_stack_chk_guard;
    }
    if (strcmp(name, "__sF") == 0) {
        return g_bionic_sF;
    }

    static const shim_entry_t kTable[] = {
        SHIM_FN(__errno),
        SHIM_FN(__stack_chk_fail),
        SHIM_FN(__android_log_write),
        SHIM_FN(__android_log_vprint),
        SHIM_FN(__android_log_print),
        SHIM_FN(android_set_abort_message),
        SHIM_FN(openlog),
        SHIM_FN(syslog),
        SHIM_FN(closelog),
        SHIM_FN(pthread_mutex_init),
        SHIM_FN(pthread_mutex_destroy),
        SHIM_FN(pthread_mutex_lock),
        SHIM_FN(pthread_mutex_trylock),
        SHIM_FN(pthread_mutex_unlock),
        SHIM_FN(pthread_mutexattr_init),
        SHIM_FN(pthread_mutexattr_destroy),
        SHIM_FN(pthread_mutexattr_settype),
        SHIM_FN(pthread_cond_init),
        SHIM_FN(pthread_cond_destroy),
        SHIM_FN(pthread_cond_wait),
        SHIM_FN(pthread_cond_timedwait),
        SHIM_FN(pthread_cond_signal),
        SHIM_FN(pthread_cond_broadcast),
        SHIM_FN(pthread_key_create),
        SHIM_FN(pthread_key_delete),
        SHIM_FN(pthread_getspecific),
        SHIM_FN(pthread_setspecific),
        SHIM_FN(pthread_once),
        SHIM_FN(pthread_create),
        SHIM_FN(pthread_join),
        SHIM_FN(pthread_detach),
        SHIM_FN(pthread_self),
        SHIM_FN(pthread_equal),
        SHIM_FN(pthread_rwlock_init),
        SHIM_FN(pthread_rwlock_destroy),
        SHIM_FN(pthread_rwlock_rdlock),
        SHIM_FN(pthread_rwlock_tryrdlock),
        SHIM_FN(pthread_rwlock_wrlock),
        SHIM_FN(pthread_rwlock_trywrlock),
        SHIM_FN(pthread_rwlock_unlock),
        SHIM_FN(clock_gettime),
        SHIM_FN(gettimeofday),
        SHIM_FN(time),
        SHIM_FN(mktime),
        SHIM_FN(nanosleep),
        SHIM_FN(usleep),
        SHIM_FN(sleep),
        SHIM_FN(stat),
        SHIM_FN(fstat),
        SHIM_FN(lstat),
        SHIM_FN(fstatat),
        SHIM_FN(open),
        SHIM_FN(openat),
        SHIM_FN(read),
        SHIM_FN(pread),
        SHIM_FN(write),
        SHIM_FN(close),
        SHIM_FN(lseek),
        SHIM_FN(ftruncate),
        SHIM_FN(unlink),
        SHIM_FN(mkdir),
        SHIM_FN(rename),
        SHIM_FN(access),
        SHIM_FN(chmod),
        SHIM_FN(umask),
        SHIM_FN(flock),
        SHIM_FN(socket),
        SHIM_FN(ioctl),
        SHIM_FN(fopen),
        SHIM_FN(fclose),
        SHIM_FN(fflush),
        SHIM_FN(fputc),
        SHIM_FN(fwrite),
        SHIM_FN(fprintf),
        SHIM_FN(vfprintf),
        SHIM_FN(mmap),
        SHIM_FN(munmap),
        SHIM_FN(mprotect),
        SHIM_FN(malloc),
        SHIM_FN(calloc),
        SHIM_FN(realloc),
        SHIM_FN(free),
        SHIM_FN(posix_memalign),
        SHIM_FN(memcpy),
        SHIM_FN(memmove),
        SHIM_FN(memset),
        SHIM_FN(memcmp),
        SHIM_FN(memchr),
        SHIM_FN(memmem),
        SHIM_FN(strlen),
        SHIM_FN(strnlen),
        SHIM_FN(strcmp),
        SHIM_FN(strncmp),
        SHIM_FN(strcpy),
        SHIM_FN(strncpy),
        SHIM_FN(strlcpy),
        SHIM_FN(strcat),
        SHIM_FN(strncat),
        SHIM_FN(strchr),
        SHIM_FN(strrchr),
        SHIM_FN(strstr),
        SHIM_FN(strdup),
        SHIM_FN(strcoll),
        SHIM_FN(strcspn),
        SHIM_FN(strspn),
        SHIM_FN(strpbrk),
        SHIM_FN(strtok),
        SHIM_FN(strxfrm),
        SHIM_FN(strerror),
        SHIM_FN(atoi),
        SHIM_FN(atoll),
        SHIM_FN(snprintf),
        SHIM_FN(vsnprintf),
        SHIM_FN(vasprintf),
        SHIM_FN(__memcpy_chk),
        SHIM_FN(__memmove_chk),
        SHIM_FN(__memset_chk),
        SHIM_FN(__memchr_chk),
        SHIM_FN(__strlen_chk),
        SHIM_FN(__vsnprintf_chk),
        SHIM_FN(__vsprintf_chk),
        SHIM_FN(__snprintf_chk),
        SHIM_FN(dl_iterate_phdr),
        SHIM_FN(dlopen),
        SHIM_FN(dlsym),
        SHIM_FN(dlclose),
        SHIM_FN(dlerror),
        SHIM_FN(__system_property_get),
        SHIM_FN(sysconf),
        SHIM_FN(getpagesize),
        SHIM_FN(sysinfo),
        SHIM_FN(syscall),
        SHIM_FN(getauxval),
        SHIM_FN(arc4random),
        SHIM_FN(arc4random_buf),
        SHIM_FN(arc4random_uniform),
        SHIM_FN(getrandom),
        SHIM_FN(getpid),
        SHIM_FN(gettid),
        SHIM_FN(getuid),
        SHIM_FN(geteuid),
        SHIM_FN(getenv),
        SHIM_FN(abort),
        SHIM_FN(sched_yield),
        SHIM_FN(__register_atfork),
        SHIM_FN(__cxa_atexit),
        SHIM_FN(__cxa_finalize),
        { "unixnu_test_observe_x18", (void *)(uintptr_t)corefp_tramp_test_observe_x18 },
    };

    for (size_t i = 0; i < sizeof(kTable) / sizeof(kTable[0]); ++i) {
        if (strcmp(name, kTable[i].name) == 0) {
            return kTable[i].addr;
        }
    }
    return NULL;
}

void *corefp_bionic_resolve_symbol(const char *name, void *user_ctx) {
    (void)user_ctx;
    if (!name) return NULL;
    corefp_bionic_init();

    // Check registered guest ELF modules first (e.g. libFPDIFor3P.so exports needed by libstoreapi.so).
    void *guest = lookup_in_registered_modules(name);
    if (guest) {
        return guest;
    }
    return resolve_bionic_only(name);
}

#undef SHIM_FN
