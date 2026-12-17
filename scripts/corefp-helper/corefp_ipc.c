// SPDX-License-Identifier: BSD-2-Clause-Patent
// Framed Unix-domain socket IPC protocol and stateful session dispatcher for unixnu-corefp-helper.

#include "corefp_ipc.h"
#include "bionic_shim.h"
#include "elf_loader.h"
#include "x18_trampoline.h"

#include <CommonCrypto/CommonDigest.h>
#include <dlfcn.h>
#include <errno.h>
#include <limits.h>
#include <poll.h>
#include <signal.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/un.h>
#include <time.h>
#include <unistd.h>

#define COREFP_MAX_SESSIONS 64u
#define COREFP_OUT_BUF_SIZE (64u * 1024u)

typedef enum {
    SESSION_NONE = 0,
    SESSION_NAC = 1,
    SESSION_FPS = 2,
    SESSION_SAP = 3,
    SESSION_ADI_PROV = 4,
    SESSION_FPDI = 5,
    SESSION_KD_MOVIE_ID = 6,
    SESSION_KD_EXCHANGE = 7,
    SESSION_KD_DECRYPT = 8,
} session_kind_t;

// Apple FairPlayHWInfo_ (24 bytes: uint32_t IDLength + uint8_t ID[20]).
typedef struct corefp_hw_info {
    uint32_t id_length;
    uint8_t id[20];
} corefp_hw_info_t;

_Static_assert(sizeof(corefp_hw_info_t) == 24, "FairPlayHWInfo_ must be 24 bytes");

typedef struct {
    uint32_t id;
    session_kind_t kind;
    uint64_t guest_ctx;
    corefp_hw_info_t hw_info;
    bool active;
} corefp_session_t;

struct corefp_ipc_server {
    corefp_elf_module_t *mod;
    corefp_elf_module_t *mod_fpdi;
    corefp_elf_module_t *mod_adi;
    corefp_elf_module_t *mod_lskd;
    corefp_elf_module_t *mod_storeapi;
    char lib_path[PATH_MAX];
    char last_error[256];

    // Raw CoreFP Android / macOS core dispatch exports present in libCoreFP.so.
    bool corefp_core_present;

    // Resolved guest ELF entrypoints (all invoked strictly through corefp_x18_call*).
    void *fn_nac_init;
    void *fn_nac_key_est;
    void *fn_nac_sign;
    void *fn_nac_dispose;
    void *fn_nac_free;
    bool nac_apple_abi;

    void *fn_fps_spc;
    void *fn_fps_ckc;
    void *fn_fps_dispose;

    // Real Apple FootHill FairPlay SAP wrappers (via libstoreapi.so -> libCoreFP.so).
    void *fn_fp_load_lib;
    void *fn_fp_set_android_id;
    void *fn_sap_init;
    void *fn_sap_exchange;
    void *fn_sap_sign;
    void *fn_sap_teardown;
    void *fn_sap_prime;
    void *fn_sap_process_resp;
    void *fn_fp_dispose_storage;

    // Real Apple CoreADI wrappers (via libstoreapi.so -> libCoreADI.so).
    void *fn_adi_load_lib;
    void *fn_adi_set_android_id;
    void *fn_adi_set_prov_path;
    void *fn_adi_is_provisioned;
    void *fn_adi_prov_start;
    void *fn_adi_prov_end;
    void *fn_adi_prov_destroy;
    void *fn_adi_otp_request;
    void *fn_adi_sync;
    void *fn_adi_erase;
    void *fn_adi_dispose;
    void *fn_adi_get_routing;
    void *fn_adi_set_routing;
    void *fn_adi_teardown;

    // Real Apple FPDI exports (libFPDIFor3P.so).
    void *fn_fpdi_get_version;
    void *fn_fpdi_attr_init;
    void *fn_fpdi_attr_set_privacy;
    void *fn_fpdi_attr_set_attest;
    void *fn_fpdi_attr_set_prime;
    void *fn_fpdi_attr_destroy;
    void *fn_fpdi_create;
    void *fn_fpdi_init;
    void *fn_fpdi_setup;
    void *fn_fpdi_sign;
    void *fn_fpdi_destroy;
    void *fn_fpdi_data_destroy;

    // Real Apple KD/FPS exports (libstoreapi.so -> libCoreLSKD.so).
    void *fn_kd_set_android_id;
    void *fn_kd_can_process_ckc;
    void *fn_kd_gen_movie_id;
    void *fn_kd_destroy_movie_id;
    void *fn_kd_gen_req_spc_movie_id;
    void *fn_kd_gen_spc;
    void *fn_kd_is_valid_exchange;
    void *fn_kd_destroy_exchange;
    void *fn_kd_proc_ckc;
    void *fn_kd_is_valid_decrypt;
    void *fn_kd_decrypt_sample;
    void *fn_kd_destroy_decrypt;
    void *fn_kd_dispose_storage;

    // Socket permissions and deterministic per-device FairPlay/ADI identity.
    mode_t socket_mode;
    char device_id_override[128];
    const char *device_id_source;
    char android_id[17];
    corefp_hw_info_t default_hw_info;

    corefp_session_t sessions[COREFP_MAX_SESSIONS];
    uint32_t next_session_id;
};

static int write_all(int fd, const uint8_t *buf, size_t len) {
    size_t off = 0;
    while (off < len) {
        ssize_t n = write(fd, buf + off, len - off);
        if (n < 0) {
            if (errno == EINTR) continue;
            return -1;
        }
        if (n == 0) return -1;
        off += (size_t)n;
    }
    return 0;
}

static int read_all(int fd, uint8_t *buf, size_t len) {
    size_t off = 0;
    while (off < len) {
        ssize_t n = read(fd, buf + off, len - off);
        if (n < 0) {
            if (errno == EINTR) continue;
            return -1;
        }
        if (n == 0) return -1;
        off += (size_t)n;
    }
    return 0;
}

int corefp_ipc_write_frame(int fd, const corefp_ipc_header_t *hdr, const uint8_t *payload) {
    if (fd < 0 || !hdr || hdr->payload_len > COREFP_IPC_MAX_PAYLOAD) {
        return -1;
    }
    if (hdr->payload_len > 0 && !payload) {
        return -1;
    }
    if (write_all(fd, (const uint8_t *)hdr, sizeof(*hdr)) != 0) {
        return -1;
    }
    if (hdr->payload_len > 0 && write_all(fd, payload, hdr->payload_len) != 0) {
        return -1;
    }
    return 0;
}

int corefp_ipc_read_frame(int fd, corefp_ipc_header_t *out_hdr, uint8_t **out_payload) {
    if (fd < 0 || !out_hdr || !out_payload) {
        return -1;
    }
    *out_payload = NULL;
    corefp_ipc_header_t hdr;
    if (read_all(fd, (uint8_t *)&hdr, sizeof(hdr)) != 0) {
        return -1;
    }
    if (hdr.magic != COREFP_IPC_MAGIC || hdr.version != COREFP_IPC_VERSION ||
        hdr.payload_len > COREFP_IPC_MAX_PAYLOAD) {
        return -1;
    }
    uint8_t *buf = NULL;
    if (hdr.payload_len > 0) {
        buf = (uint8_t *)malloc(hdr.payload_len + 1u);
        if (!buf) {
            return -1;
        }
        if (read_all(fd, buf, hdr.payload_len) != 0) {
            free(buf);
            return -1;
        }
        buf[hdr.payload_len] = '\0';
    }
    *out_hdr = hdr;
    *out_payload = buf;
    return 0;
}

static void clear_sessions(corefp_ipc_server_t *srv) {
    for (size_t i = 0; i < COREFP_MAX_SESSIONS; ++i) {
        if (!srv->sessions[i].active) continue;
        if (srv->sessions[i].kind == SESSION_NAC && srv->fn_nac_dispose && srv->sessions[i].guest_ctx != 0) {
            (void)corefp_x18_call1(srv->fn_nac_dispose, srv->sessions[i].guest_ctx);
        } else if (srv->sessions[i].kind == SESSION_FPS && srv->fn_fps_dispose && srv->sessions[i].guest_ctx != 0) {
            (void)corefp_x18_call1(srv->fn_fps_dispose, srv->sessions[i].guest_ctx);
        } else if (srv->sessions[i].kind == SESSION_SAP && srv->fn_sap_teardown && srv->sessions[i].guest_ctx != 0) {
            (void)corefp_x18_call1(srv->fn_sap_teardown, srv->sessions[i].guest_ctx);
        } else if (srv->sessions[i].kind == SESSION_ADI_PROV && srv->fn_adi_prov_destroy &&
                   srv->sessions[i].guest_ctx != 0) {
            (void)corefp_x18_call1(srv->fn_adi_prov_destroy, (uint32_t)srv->sessions[i].guest_ctx);
        } else if (srv->sessions[i].kind == SESSION_FPDI && srv->fn_fpdi_destroy &&
                   srv->sessions[i].guest_ctx != 0) {
            void *fpdi_ctx = (void *)(uintptr_t)srv->sessions[i].guest_ctx;
            (void)corefp_x18_call1(srv->fn_fpdi_destroy, (uintptr_t)&fpdi_ctx);
        } else if (srv->sessions[i].kind == SESSION_KD_MOVIE_ID && srv->fn_kd_destroy_movie_id &&
                   srv->sessions[i].guest_ctx != 0) {
            (void)corefp_x18_call1(srv->fn_kd_destroy_movie_id, srv->sessions[i].guest_ctx);
        } else if (srv->sessions[i].kind == SESSION_KD_EXCHANGE && srv->fn_kd_destroy_exchange &&
                   srv->sessions[i].guest_ctx != 0) {
            (void)corefp_x18_call1(srv->fn_kd_destroy_exchange, srv->sessions[i].guest_ctx);
        } else if (srv->sessions[i].kind == SESSION_KD_DECRYPT && srv->fn_kd_destroy_decrypt &&
                   srv->sessions[i].guest_ctx != 0) {
            (void)corefp_x18_call1(srv->fn_kd_destroy_decrypt, srv->sessions[i].guest_ctx);
        }
        memset(&srv->sessions[i], 0, sizeof(srv->sessions[i]));
    }
}

static corefp_session_t *alloc_session(corefp_ipc_server_t *srv, session_kind_t kind, uint64_t guest_ctx) {
    for (size_t i = 0; i < COREFP_MAX_SESSIONS; ++i) {
        if (!srv->sessions[i].active) {
            uint32_t id = ++srv->next_session_id;
            if (id == 0) id = ++srv->next_session_id;
            srv->sessions[i].id = id;
            srv->sessions[i].kind = kind;
            srv->sessions[i].guest_ctx = guest_ctx;
            memset(&srv->sessions[i].hw_info, 0, sizeof(srv->sessions[i].hw_info));
            srv->sessions[i].active = true;
            return &srv->sessions[i];
        }
    }
    return NULL;
}

static corefp_session_t *find_session(corefp_ipc_server_t *srv, uint32_t id, session_kind_t kind) {
    if (id == 0) return NULL;
    for (size_t i = 0; i < COREFP_MAX_SESSIONS; ++i) {
        if (srv->sessions[i].active && srv->sessions[i].id == id && srv->sessions[i].kind == kind) {
            return &srv->sessions[i];
        }
    }
    return NULL;
}

static void unload_one(corefp_elf_module_t **slot) {
    if (*slot) {
        corefp_bionic_unregister_module(*slot);
        corefp_elf_unload(*slot);
        *slot = NULL;
    }
}

static void unload_current_module(corefp_ipc_server_t *srv) {
    clear_sessions(srv);
    // Unload dependents in reverse order before unloading base libraries.
    unload_one(&srv->mod_storeapi);
    unload_one(&srv->mod_lskd);
    unload_one(&srv->mod_adi);
    unload_one(&srv->mod_fpdi);
    unload_one(&srv->mod);
    corefp_bionic_unload_dlopen_modules();

    srv->lib_path[0] = '\0';
    srv->corefp_core_present = false;
    srv->fn_nac_init = NULL;
    srv->fn_nac_key_est = NULL;
    srv->fn_nac_sign = NULL;
    srv->fn_nac_dispose = NULL;
    srv->fn_nac_free = NULL;
    srv->nac_apple_abi = false;
    srv->fn_fps_spc = NULL;
    srv->fn_fps_ckc = NULL;
    srv->fn_fps_dispose = NULL;
    srv->fn_fp_load_lib = NULL;
    srv->fn_fp_set_android_id = NULL;
    srv->fn_sap_init = NULL;
    srv->fn_sap_exchange = NULL;
    srv->fn_sap_sign = NULL;
    srv->fn_sap_teardown = NULL;
    srv->fn_sap_prime = NULL;
    srv->fn_sap_process_resp = NULL;
    srv->fn_fp_dispose_storage = NULL;
    srv->fn_adi_load_lib = NULL;
    srv->fn_adi_set_android_id = NULL;
    srv->fn_adi_set_prov_path = NULL;
    srv->fn_adi_is_provisioned = NULL;
    srv->fn_adi_prov_start = NULL;
    srv->fn_adi_prov_end = NULL;
    srv->fn_adi_prov_destroy = NULL;
    srv->fn_adi_otp_request = NULL;
    srv->fn_adi_sync = NULL;
    srv->fn_adi_erase = NULL;
    srv->fn_adi_dispose = NULL;
    srv->fn_adi_get_routing = NULL;
    srv->fn_adi_set_routing = NULL;
    srv->fn_adi_teardown = NULL;
    srv->fn_fpdi_get_version = NULL;
    srv->fn_fpdi_attr_init = NULL;
    srv->fn_fpdi_attr_set_privacy = NULL;
    srv->fn_fpdi_attr_set_attest = NULL;
    srv->fn_fpdi_attr_set_prime = NULL;
    srv->fn_fpdi_attr_destroy = NULL;
    srv->fn_fpdi_create = NULL;
    srv->fn_fpdi_init = NULL;
    srv->fn_fpdi_setup = NULL;
    srv->fn_fpdi_sign = NULL;
    srv->fn_fpdi_destroy = NULL;
    srv->fn_fpdi_data_destroy = NULL;
    srv->fn_kd_set_android_id = NULL;
    srv->fn_kd_can_process_ckc = NULL;
    srv->fn_kd_gen_movie_id = NULL;
    srv->fn_kd_destroy_movie_id = NULL;
    srv->fn_kd_gen_req_spc_movie_id = NULL;
    srv->fn_kd_gen_spc = NULL;
    srv->fn_kd_is_valid_exchange = NULL;
    srv->fn_kd_destroy_exchange = NULL;
    srv->fn_kd_proc_ckc = NULL;
    srv->fn_kd_is_valid_decrypt = NULL;
    srv->fn_kd_decrypt_sample = NULL;
    srv->fn_kd_destroy_decrypt = NULL;
    srv->fn_kd_dispose_storage = NULL;
}

static corefp_elf_module_t *try_load_sibling(const char *dir, const char *soname) {
    if (!dir || dir[0] == '\0' || !soname) return NULL;
    char full[PATH_MAX];
    int n = snprintf(full, sizeof(full), "%s/%s", dir, soname);
    if (n <= 0 || (size_t)n >= sizeof(full)) return NULL;
    struct stat st;
    if (stat(full, &st) != 0 || !S_ISREG(st.st_mode)) return NULL;
    corefp_elf_module_t *sib = NULL;
    char sib_err[256] = {0};
    int rc = corefp_elf_load_from_file(full, corefp_bionic_resolve_symbol, NULL, &sib, sib_err, sizeof(sib_err));
    if (rc != COREFP_ELF_OK || !sib) {
        fprintf(stderr, "unixnu-corefp-helper: optional sibling %s skipped: %s\n", soname, sib_err);
        return NULL;
    }
    if (corefp_bionic_register_module(full, sib, false) != 0) {
        corefp_elf_unload(sib);
        return NULL;
    }
    return sib;
}

static int mkdir_p(const char *path, mode_t mode) {
    if (!path || path[0] == '\0') return -1;
    char tmp[PATH_MAX];
    size_t len = strlcpy(tmp, path, sizeof(tmp));
    if (len == 0 || len >= sizeof(tmp)) return -1;
    while (len > 1 && tmp[len - 1] == '/') {
        tmp[--len] = '\0';
    }
    for (char *p = tmp + 1; *p != '\0'; ++p) {
        if (*p == '/') {
            *p = '\0';
            if (mkdir(tmp, mode) != 0 && errno != EEXIST) {
                return -1;
            }
            *p = '/';
        }
    }
    if (mkdir(tmp, mode) != 0 && errno != EEXIST) {
        return -1;
    }
    return 0;
}

static bool read_iokit_chosen_identity(uint8_t out_seed[32]) {
    void *io = dlopen("/System/Library/Frameworks/IOKit.framework/IOKit", RTLD_LAZY | RTLD_LOCAL);
    void *cf = dlopen("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation", RTLD_LAZY | RTLD_LOCAL);
    if (!io || !cf) {
        if (io) dlclose(io);
        if (cf) dlclose(cf);
        return false;
    }

    typedef uint32_t (*entry_from_path_fn)(uint32_t, const char *);
    typedef const void *(*create_prop_fn)(uint32_t, const void *, const void *, uint32_t);
    typedef int (*obj_release_fn)(uint32_t);
    typedef const void *(*cfstr_create_fn)(const void *, const char *, uint32_t);
    typedef unsigned long (*cf_typeid_fn)(const void *);
    typedef unsigned long (*cf_data_tid_fn)(void);
    typedef long (*cf_data_len_fn)(const void *);
    typedef const uint8_t *(*cf_data_ptr_fn)(const void *);
    typedef void (*cf_release_fn)(const void *);

    entry_from_path_fn fn_entry = (entry_from_path_fn)dlsym(io, "IORegistryEntryFromPath");
    create_prop_fn fn_prop = (create_prop_fn)dlsym(io, "IORegistryEntryCreateCFProperty");
    obj_release_fn fn_rel_io = (obj_release_fn)dlsym(io, "IOObjectRelease");
    cfstr_create_fn fn_cfstr = (cfstr_create_fn)dlsym(cf, "CFStringCreateWithCString");
    cf_typeid_fn fn_tid = (cf_typeid_fn)dlsym(cf, "CFGetTypeID");
    cf_data_tid_fn fn_dtid = (cf_data_tid_fn)dlsym(cf, "CFDataGetTypeID");
    cf_data_len_fn fn_dlen = (cf_data_len_fn)dlsym(cf, "CFDataGetLength");
    cf_data_ptr_fn fn_dptr = (cf_data_ptr_fn)dlsym(cf, "CFDataGetBytePtr");
    cf_release_fn fn_cfrel = (cf_release_fn)dlsym(cf, "CFRelease");

    bool ok = false;
    if (fn_entry && fn_prop && fn_rel_io && fn_cfstr && fn_tid && fn_dtid && fn_dlen && fn_dptr && fn_cfrel) {
        uint32_t chosen = fn_entry(0u, "IODeviceTree:/chosen");
        if (chosen != 0u) {
            CC_SHA256_CTX ctx;
            CC_SHA256_Init(&ctx);
            static const char kDomain[] = "unixnu.corefp.iokit.v1:";
            CC_SHA256_Update(&ctx, kDomain, (CC_LONG)(sizeof(kDomain) - 1u));
            unsigned long data_tid = fn_dtid();
            static const char *const kKeys[] = {"unique-chip-id", "mac-address-wifi0"};
            size_t found = 0;
            for (size_t i = 0; i < sizeof(kKeys) / sizeof(kKeys[0]); ++i) {
                const void *key = fn_cfstr(NULL, kKeys[i], 0x08000100u);
                if (!key) continue;
                const void *val = fn_prop(chosen, key, NULL, 0u);
                fn_cfrel(key);
                if (val) {
                    if (fn_tid(val) == data_tid) {
                        long n = fn_dlen(val);
                        const uint8_t *p = fn_dptr(val);
                        if (n > 0 && n <= 256 && p) {
                            CC_SHA256_Update(&ctx, kKeys[i], (CC_LONG)strlen(kKeys[i]));
                            CC_SHA256_Update(&ctx, p, (CC_LONG)n);
                            found++;
                        }
                    }
                    fn_cfrel(val);
                }
            }
            fn_rel_io(chosen);
            if (found > 0) {
                CC_SHA256_Final(out_seed, &ctx);
                ok = true;
            }
        }
    }
    dlclose(io);
    dlclose(cf);
    return ok;
}

static void derive_device_identity(corefp_ipc_server_t *srv) {
    uint8_t seed[CC_SHA256_DIGEST_LENGTH];
    memset(seed, 0, sizeof(seed));

    if (srv->device_id_override[0] != '\0') {
        CC_SHA256(srv->device_id_override, (CC_LONG)strlen(srv->device_id_override), seed);
        srv->device_id_source = "override";
    } else if (read_iokit_chosen_identity(seed)) {
        srv->device_id_source = "iokit";
    } else {
        unsigned char host_uuid[16];
        struct timespec wait_ts = {0, 0};
        if (gethostuuid(host_uuid, &wait_ts) == 0) {
            CC_SHA256(host_uuid, (CC_LONG)sizeof(host_uuid), seed);
            srv->device_id_source = "hostuuid";
        } else {
            static const char kFallback[] = "unixnu-sheng-corefp-default";
            CC_SHA256(kFallback, (CC_LONG)(sizeof(kFallback) - 1u), seed);
            srv->device_id_source = "fallback";
        }
    }

    // Domain-separated 16 lowercase hex chars for Android ID (SAP + ADI).
    uint8_t aid_hash[CC_SHA256_DIGEST_LENGTH];
    CC_SHA256_CTX aid_ctx;
    CC_SHA256_Init(&aid_ctx);
    static const char kAidDom[] = "unixnu.corefp.android_id:";
    CC_SHA256_Update(&aid_ctx, kAidDom, (CC_LONG)(sizeof(kAidDom) - 1u));
    CC_SHA256_Update(&aid_ctx, seed, (CC_LONG)sizeof(seed));
    CC_SHA256_Final(aid_hash, &aid_ctx);
    static const char kHex[] = "0123456789abcdef";
    for (size_t i = 0; i < 8u; ++i) {
        srv->android_id[i * 2u] = kHex[(aid_hash[i] >> 4) & 0x0fu];
        srv->android_id[i * 2u + 1u] = kHex[aid_hash[i] & 0x0fu];
    }
    srv->android_id[16] = '\0';

    // Domain-separated 6-byte locally administered unicast hardware ID for FairPlayHWInfo_.
    uint8_t hw_hash[CC_SHA256_DIGEST_LENGTH];
    CC_SHA256_CTX hw_ctx;
    CC_SHA256_Init(&hw_ctx);
    static const char kHwDom[] = "unixnu.corefp.hw_info:";
    CC_SHA256_Update(&hw_ctx, kHwDom, (CC_LONG)(sizeof(kHwDom) - 1u));
    CC_SHA256_Update(&hw_ctx, seed, (CC_LONG)sizeof(seed));
    CC_SHA256_Final(hw_hash, &hw_ctx);
    memset(&srv->default_hw_info, 0, sizeof(srv->default_hw_info));
    srv->default_hw_info.id_length = 6u;
    srv->default_hw_info.id[0] = (uint8_t)((hw_hash[0] & 0xfeu) | 0x02u);
    memcpy(&srv->default_hw_info.id[1], &hw_hash[1], 5u);
}

static void derive_default_hw_info(const corefp_ipc_server_t *srv, corefp_hw_info_t *out) {
    if (srv && srv->default_hw_info.id_length > 0) {
        *out = srv->default_hw_info;
        return;
    }
    memset(out, 0, sizeof(*out));
    out->id_length = 6u;
    static const uint8_t kDefaultId[6] = {0x02, 0x55, 0x4e, 0x58, 0x73, 0x68};
    memcpy(out->id, kDefaultId, 6u);
}

void corefp_ipc_server_set_socket_mode(corefp_ipc_server_t *srv, uint32_t mode) {
    if (!srv) return;
    uint32_t masked = mode & 0777u;
    srv->socket_mode = (mode_t)(masked != 0u ? masked : COREFP_DEFAULT_SOCKET_MODE);
}

void corefp_ipc_server_set_device_id(corefp_ipc_server_t *srv, const char *device_id) {
    if (!srv) return;
    if (device_id && device_id[0] != '\0') {
        strlcpy(srv->device_id_override, device_id, sizeof(srv->device_id_override));
    } else {
        srv->device_id_override[0] = '\0';
    }
    derive_device_identity(srv);
    if (srv->fn_fp_set_android_id) {
        (void)corefp_x18_call2(srv->fn_fp_set_android_id, (uintptr_t)srv->android_id, 16u);
    }
    if (srv->fn_adi_set_android_id) {
        (void)corefp_x18_call2(srv->fn_adi_set_android_id, (uintptr_t)srv->android_id, 16u);
    }
    if (srv->fn_kd_set_android_id) {
        (void)corefp_x18_call2(srv->fn_kd_set_android_id, (uintptr_t)srv->android_id, 16u);
    }
}

corefp_ipc_server_t *corefp_ipc_server_create(const char *adi_root) {
    corefp_bionic_init();
    if (adi_root && adi_root[0] != '\0') {
        if (corefp_bionic_set_adi_root(adi_root) != 0) {
            return NULL;
        }
        (void)mkdir_p(adi_root, 0755);
    }
    corefp_ipc_server_t *srv = (corefp_ipc_server_t *)calloc(1, sizeof(*srv));
    if (!srv) return NULL;
    srv->socket_mode = (mode_t)COREFP_DEFAULT_SOCKET_MODE;
    derive_device_identity(srv);
    return srv;
}

void corefp_ipc_server_destroy(corefp_ipc_server_t *srv) {
    if (!srv) return;
    unload_current_module(srv);
    free(srv);
    corefp_bionic_cleanup_sync_objects();
}

uint32_t corefp_ipc_server_load_lib(corefp_ipc_server_t *srv,
                                    const char *lib_path,
                                    char *err_buf,
                                    size_t err_buf_size) {
    if (!srv || !lib_path || lib_path[0] == '\0' || strlen(lib_path) >= PATH_MAX) {
        if (err_buf && err_buf_size > 0) snprintf(err_buf, err_buf_size, "invalid_lib_path");
        return COREFP_STATUS_INVALID_ARG;
    }

    struct stat st;
    if (stat(lib_path, &st) != 0) {
        if (errno == ENOENT) {
            if (err_buf && err_buf_size > 0) snprintf(err_buf, err_buf_size, "not_configured");
            snprintf(srv->last_error, sizeof(srv->last_error), "not_configured");
            return COREFP_STATUS_NOT_CONFIGURED;
        }
        if (err_buf && err_buf_size > 0) snprintf(err_buf, err_buf_size, "stat failed: errno=%d", errno);
        return COREFP_STATUS_LOAD_FAILED;
    }

    char dir_buf[PATH_MAX] = "";
    const char *slash = strrchr(lib_path, '/');
    if (slash && slash > lib_path) {
        size_t dlen = (size_t)(slash - lib_path);
        if (dlen < sizeof(dir_buf)) {
            memcpy(dir_buf, lib_path, dlen);
            dir_buf[dlen] = '\0';
        }
    } else if (slash == lib_path) {
        strlcpy(dir_buf, "/", sizeof(dir_buf));
    }

    char load_err[256] = {0};
    corefp_elf_module_t *mod = NULL;
    int rc = corefp_elf_load_from_file(lib_path, corefp_bionic_resolve_symbol, NULL, &mod, load_err, sizeof(load_err));
    if (rc != COREFP_ELF_OK) {
        snprintf(srv->last_error, sizeof(srv->last_error), "%s: %s", corefp_elf_error_string(rc), load_err);
        if (err_buf && err_buf_size > 0) snprintf(err_buf, err_buf_size, "%s", srv->last_error);
        return COREFP_STATUS_LOAD_FAILED;
    }

    unload_current_module(srv);
    srv->mod = mod;
    strlcpy(srv->lib_path, lib_path, sizeof(srv->lib_path));
    srv->last_error[0] = '\0';
    if (dir_buf[0] != '\0') {
        (void)corefp_bionic_set_lib_dir(dir_buf);
    }
    (void)corefp_bionic_register_module(lib_path, mod, false);

    // Check for authentic Apple CoreFP dispatch exports (Android & macOS share these 6 symbols).
    srv->corefp_core_present = (corefp_elf_lookup_symbol(mod, "YlCJ3lg") != NULL &&
                                corefp_elf_lookup_symbol(mod, "X46O5IeS") != NULL &&
                                corefp_elf_lookup_symbol(mod, "WIn9UJ86JKdV4dM") != NULL &&
                                corefp_elf_lookup_symbol(mod, "dku592fbFAj") != NULL &&
                                corefp_elf_lookup_symbol(mod, "lxpgvVMLd0S7uRl") != NULL);

    // If authentic CoreFP is loaded and sibling Android Apple Music libraries exist in the same
    // directory, load them in dependency order so FootHill SAP / CoreADI / FPDI / KD wrappers work.
    if (srv->corefp_core_present && dir_buf[0] != '\0') {
        srv->mod_fpdi = try_load_sibling(dir_buf, "libFPDIFor3P.so");
        srv->mod_adi = try_load_sibling(dir_buf, "libCoreADI.so");
        srv->mod_lskd = try_load_sibling(dir_buf, "libCoreLSKD.so");
        srv->mod_storeapi = try_load_sibling(dir_buf, "libstoreapi.so");

        if (srv->mod_fpdi) {
            srv->fn_fpdi_get_version = corefp_elf_lookup_symbol(srv->mod_fpdi, "mgEO6xAoal");
            srv->fn_fpdi_attr_init = corefp_elf_lookup_symbol(srv->mod_fpdi, "jsf09djfs0df");
            srv->fn_fpdi_attr_set_privacy = corefp_elf_lookup_symbol(srv->mod_fpdi, "gh876ew23");
            srv->fn_fpdi_attr_set_attest = corefp_elf_lookup_symbol(srv->mod_fpdi, "RXm4IJLE3xR");
            srv->fn_fpdi_attr_set_prime = corefp_elf_lookup_symbol(srv->mod_fpdi, "FPDIAttrSetPrimeMode");
            srv->fn_fpdi_attr_destroy = corefp_elf_lookup_symbol(srv->mod_fpdi, "fdf324tt5");
            srv->fn_fpdi_create = corefp_elf_lookup_symbol(srv->mod_fpdi, "d2234hmbdf");
            srv->fn_fpdi_init = corefp_elf_lookup_symbol(srv->mod_fpdi, "g9000sds9");
            srv->fn_fpdi_setup = corefp_elf_lookup_symbol(srv->mod_fpdi, "fsmklk123");
            srv->fn_fpdi_sign = corefp_elf_lookup_symbol(srv->mod_fpdi, "sdfspp103e9rf");
            srv->fn_fpdi_destroy = corefp_elf_lookup_symbol(srv->mod_fpdi, "sldksmfm1n");
            srv->fn_fpdi_data_destroy = corefp_elf_lookup_symbol(srv->mod_fpdi, "pspdoawubd0");
        }
        if (srv->mod_storeapi) {
            srv->fn_fp_load_lib = corefp_elf_lookup_symbol(srv->mod_storeapi, "N8jdR29h");
            srv->fn_fp_set_android_id = corefp_elf_lookup_symbol(srv->mod_storeapi, "bsawCXd");
            srv->fn_sap_init = corefp_elf_lookup_symbol(srv->mod_storeapi, "cp2g1b9ro");
            srv->fn_sap_exchange = corefp_elf_lookup_symbol(srv->mod_storeapi, "Mib5yocT");
            srv->fn_sap_sign = corefp_elf_lookup_symbol(srv->mod_storeapi, "Fc3vhtJDvr");
            srv->fn_sap_teardown = corefp_elf_lookup_symbol(srv->mod_storeapi, "IPaI1oem5iL");
            srv->fn_sap_prime = corefp_elf_lookup_symbol(srv->mod_storeapi, "jfkdDAjba3jd");
            srv->fn_sap_process_resp = corefp_elf_lookup_symbol(srv->mod_storeapi, "gLg1CWr7p");
            srv->fn_fp_dispose_storage = corefp_elf_lookup_symbol(srv->mod_storeapi, "jEHf8Xzsv8K");

            srv->fn_adi_load_lib = corefp_elf_lookup_symbol(srv->mod_storeapi, "kq56gsgHG6");
            srv->fn_adi_set_android_id = corefp_elf_lookup_symbol(srv->mod_storeapi, "Sph98paBcz");
            srv->fn_adi_set_prov_path = corefp_elf_lookup_symbol(srv->mod_storeapi, "nf92ngaK92");
            srv->fn_adi_is_provisioned = corefp_elf_lookup_symbol(srv->mod_storeapi, "aslgmuibau");
            srv->fn_adi_prov_start = corefp_elf_lookup_symbol(srv->mod_storeapi, "rsegvyrt87");
            srv->fn_adi_prov_end = corefp_elf_lookup_symbol(srv->mod_storeapi, "uv5t6nhkui");
            srv->fn_adi_prov_destroy = corefp_elf_lookup_symbol(srv->mod_storeapi, "fy34trz2st");
            srv->fn_adi_otp_request = corefp_elf_lookup_symbol(srv->mod_storeapi, "qi864985u0");
            srv->fn_adi_sync = corefp_elf_lookup_symbol(srv->mod_storeapi, "tn46gtiuhw");
            srv->fn_adi_erase = corefp_elf_lookup_symbol(srv->mod_storeapi, "p435tmhbla");
            srv->fn_adi_dispose = corefp_elf_lookup_symbol(srv->mod_storeapi, "jk24uiwqrg");
            srv->fn_adi_get_routing = corefp_elf_lookup_symbol(srv->mod_storeapi, "jkag7Bg01u");
            srv->fn_adi_set_routing = corefp_elf_lookup_symbol(srv->mod_storeapi, "gJa8aF901k");
            srv->fn_adi_teardown = corefp_elf_lookup_symbol(srv->mod_storeapi, "madsvsfvjk");

            srv->fn_kd_set_android_id = corefp_elf_lookup_symbol(srv->mod_storeapi, "hgBR8sd3n7ox0");
            srv->fn_kd_can_process_ckc = corefp_elf_lookup_symbol(srv->mod_storeapi, "ZZUDP2EEn9tLDQ");
            srv->fn_kd_gen_movie_id = corefp_elf_lookup_symbol(srv->mod_storeapi, "Qhl17oSYJtCJIxM");
            srv->fn_kd_destroy_movie_id = corefp_elf_lookup_symbol(srv->mod_storeapi, "MzdSdcDIXg8COV");
            srv->fn_kd_gen_req_spc_movie_id = corefp_elf_lookup_symbol(srv->mod_storeapi, "sWBoEyhXQd6FTiLw");
            srv->fn_kd_gen_spc = corefp_elf_lookup_symbol(srv->mod_storeapi, "jomCL4mkolcRMRSf");
            srv->fn_kd_is_valid_exchange = corefp_elf_lookup_symbol(srv->mod_storeapi, "PqUfoAiCUu");
            srv->fn_kd_destroy_exchange = corefp_elf_lookup_symbol(srv->mod_storeapi, "JE2f6WCx");
            srv->fn_kd_proc_ckc = corefp_elf_lookup_symbol(srv->mod_storeapi, "C956s6fM");
            srv->fn_kd_is_valid_decrypt = corefp_elf_lookup_symbol(srv->mod_storeapi, "jSNXSLgDwR");
            srv->fn_kd_decrypt_sample = corefp_elf_lookup_symbol(srv->mod_storeapi, "NfcRKVnxuKZy04KWbdFu71Ou");
            srv->fn_kd_destroy_decrypt = corefp_elf_lookup_symbol(srv->mod_storeapi, "N8pdwAfn");
            srv->fn_kd_dispose_storage = corefp_elf_lookup_symbol(srv->mod_storeapi, "Ud5PNQt99i");

            // Bind FootHill FairPlay wrapper to libCoreFP.so (triggers dlopen/dlsym through our registry).
            if (srv->fn_fp_load_lib) {
                (void)corefp_x18_call1(srv->fn_fp_load_lib, (uintptr_t)lib_path);
            }
            if (srv->fn_fp_set_android_id) {
                (void)corefp_x18_call2(srv->fn_fp_set_android_id, (uintptr_t)srv->android_id, 16u);
            }
            if (srv->fn_kd_set_android_id) {
                (void)corefp_x18_call2(srv->fn_kd_set_android_id, (uintptr_t)srv->android_id, 16u);
            }
            if (srv->mod_adi && srv->fn_adi_load_lib) {
                char adi_lib_path[PATH_MAX];
                if (snprintf(adi_lib_path, sizeof(adi_lib_path), "%s/libCoreADI.so", dir_buf) < (int)sizeof(adi_lib_path)) {
                    (void)corefp_x18_call1(srv->fn_adi_load_lib, (uintptr_t)adi_lib_path);
                }
                if (srv->fn_adi_set_prov_path) {
                    const char *adi_root = corefp_bionic_get_adi_root();
                    (void)mkdir_p(adi_root, 0755);
                    (void)corefp_x18_call1(srv->fn_adi_set_prov_path, (uintptr_t)adi_root);
                }
                if (srv->fn_adi_set_android_id) {
                    (void)corefp_x18_call2(srv->fn_adi_set_android_id, (uintptr_t)srv->android_id, 16u);
                }
            }
        }
    }

    // Resolve clean-room wrapper exports first; fall back to Apple-named NAC exports if present.
    srv->fn_nac_init = corefp_elf_lookup_symbol(mod, "unixnu_nac_init");
    srv->fn_nac_key_est = corefp_elf_lookup_symbol(mod, "unixnu_nac_key_est");
    srv->fn_nac_sign = corefp_elf_lookup_symbol(mod, "unixnu_nac_sign");
    srv->fn_nac_dispose = corefp_elf_lookup_symbol(mod, "unixnu_nac_dispose");
    srv->nac_apple_abi = false;

    if (!srv->fn_nac_init) {
        void *apple_init = corefp_elf_lookup_symbol(mod, "NACInit");
        if (apple_init) {
            srv->fn_nac_init = apple_init;
            srv->fn_nac_key_est = corefp_elf_lookup_symbol(mod, "NACKeyEstablishment");
            srv->fn_nac_sign = corefp_elf_lookup_symbol(mod, "NACSign");
            srv->fn_nac_dispose = corefp_elf_lookup_symbol(mod, "NACDispose");
            srv->fn_nac_free = corefp_elf_lookup_symbol(mod, "NACFree");
            srv->nac_apple_abi = true;
        }
    }

    srv->fn_fps_spc = corefp_elf_lookup_symbol(mod, "unixnu_fps_spc");
    srv->fn_fps_ckc = corefp_elf_lookup_symbol(mod, "unixnu_fps_ckc");
    srv->fn_fps_dispose = corefp_elf_lookup_symbol(mod, "unixnu_fps_dispose");

    if (err_buf && err_buf_size > 0) {
        snprintf(err_buf, err_buf_size, "loaded");
    }
    return COREFP_STATUS_OK;
}

static void json_escape(const char *src, char *dst, size_t dst_sz) {
    size_t out = 0;
    if (!src) src = "";
    for (size_t i = 0; src[i] != '\0' && out + 2 < dst_sz; ++i) {
        char c = src[i];
        if (c == '"' || c == '\\') {
            dst[out++] = '\\';
            dst[out++] = c;
        } else if ((unsigned char)c >= 0x20u && (unsigned char)c < 0x7fu) {
            dst[out++] = c;
        }
    }
    if (dst_sz > 0) dst[out] = '\0';
}

static void handle_request(corefp_ipc_server_t *srv,
                           const corefp_ipc_header_t *req,
                           const uint8_t *req_payload,
                           corefp_ipc_header_t *resp,
                           uint8_t **resp_payload) {
    memset(resp, 0, sizeof(*resp));
    resp->magic = COREFP_IPC_MAGIC;
    resp->version = COREFP_IPC_VERSION;
    resp->opcode = req->opcode;
    resp->session_id = req->session_id;
    *resp_payload = NULL;

    switch (req->opcode) {
        case COREFP_OP_PING: {
            const uint8_t *src = (req->payload_len > 0 && req_payload) ? req_payload : (const uint8_t *)"PONG";
            uint32_t len = (req->payload_len > 0 && req_payload) ? req->payload_len : 4u;
            uint8_t *copy = (uint8_t *)malloc(len);
            if (!copy) {
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            memcpy(copy, src, len);
            resp->status = COREFP_STATUS_OK;
            resp->payload_len = len;
            *resp_payload = copy;
            return;
        }

        case COREFP_OP_STATUS: {
            char esc_lib[PATH_MAX * 2];
            char esc_adi[PATH_MAX * 2];
            json_escape(srv->lib_path, esc_lib, sizeof(esc_lib));
            json_escape(corefp_bionic_get_adi_root(), esc_adi, sizeof(esc_adi));
            size_t cap = 1024 + strlen(esc_lib) + strlen(esc_adi);
            char *json = (char *)malloc(cap);
            if (!json) {
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            int n = snprintf(
                json, cap,
                "{\"state\":\"%s\",\"arch\":\"arm64\",\"lib_loaded\":%s,\"lib_path\":\"%s\","
                "\"adi_root\":\"%s\",\"socket_mode\":\"%04o\",\"device_id_source\":\"%s\","
                "\"exports\":{\"nac_init\":%s,\"nac_key_est\":%s,"
                "\"nac_sign\":%s,\"fps_spc\":%s,\"fps_ckc\":%s},"
                "\"apple_modules\":{\"corefp_core\":%s,\"sap\":%s,\"sap_prime\":%s,"
                "\"adi\":%s,\"adi_prov\":%s,\"adi_otp\":%s,"
                "\"fpdi\":%s,\"fpdi_lifecycle\":%s,\"kd_fps\":%s,\"kd_fps_decrypt\":%s}}",
                srv->mod ? "ready" : "not_configured",
                srv->mod ? "true" : "false",
                esc_lib,
                esc_adi,
                (unsigned int)(srv->socket_mode & 0777u),
                srv->device_id_source ? srv->device_id_source : "fallback",
                srv->fn_nac_init ? "true" : "false",
                srv->fn_nac_key_est ? "true" : "false",
                srv->fn_nac_sign ? "true" : "false",
                srv->fn_fps_spc ? "true" : "false",
                srv->fn_fps_ckc ? "true" : "false",
                srv->corefp_core_present ? "true" : "false",
                (srv->fn_sap_init && srv->fn_sap_exchange) ? "true" : "false",
                (srv->fn_sap_prime && srv->fn_sap_process_resp) ? "true" : "false",
                (srv->mod_adi && srv->fn_adi_is_provisioned) ? "true" : "false",
                (srv->mod_adi && srv->fn_adi_prov_start && srv->fn_adi_prov_end) ? "true" : "false",
                (srv->mod_adi && srv->fn_adi_otp_request && srv->fn_adi_sync) ? "true" : "false",
                srv->fn_fpdi_get_version ? "true" : "false",
                (srv->fn_fpdi_create && srv->fn_fpdi_init && srv->fn_fpdi_setup && srv->fn_fpdi_sign &&
                 srv->fn_fpdi_destroy)
                    ? "true"
                    : "false",
                (srv->fn_kd_gen_spc && srv->fn_kd_proc_ckc) ? "true" : "false",
                (srv->fn_kd_gen_req_spc_movie_id && srv->fn_kd_proc_ckc && srv->fn_kd_decrypt_sample &&
                 srv->fn_kd_dispose_storage)
                    ? "true"
                    : "false");
            if (n < 0 || (size_t)n >= cap) {
                free(json);
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            resp->status = COREFP_STATUS_OK;
            resp->payload_len = (uint32_t)n;
            *resp_payload = (uint8_t *)json;
            return;
        }

        case COREFP_OP_LOAD_LIB: {
            if (!req_payload || req->payload_len == 0 || req->payload_len >= PATH_MAX) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            // Reject embedded NUL bytes inside path.
            size_t slen = strnlen((const char *)req_payload, req->payload_len);
            if (slen == 0 || (slen < req->payload_len && slen + 1 < req->payload_len)) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            char path_buf[PATH_MAX];
            memcpy(path_buf, req_payload, slen);
            path_buf[slen] = '\0';

            char err_msg[256] = {0};
            uint32_t st = corefp_ipc_server_load_lib(srv, path_buf, err_msg, sizeof(err_msg));
            resp->status = st;
            size_t mlen = strlen(err_msg);
            if (mlen > 0) {
                uint8_t *msg = (uint8_t *)malloc(mlen);
                if (msg) {
                    memcpy(msg, err_msg, mlen);
                    resp->payload_len = (uint32_t)mlen;
                    *resp_payload = msg;
                }
            }
            return;
        }

        case COREFP_OP_NAC_INIT: {
            if (!srv->mod) {
                const char *msg = "not_configured";
                uint8_t *buf = (uint8_t *)strdup(msg);
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                if (buf) {
                    resp->payload_len = (uint32_t)strlen(msg);
                    *resp_payload = buf;
                }
                return;
            }
            if (!srv->fn_nac_init) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            uint64_t guest_ctx = 0;
            uint8_t *out_buf = NULL;
            uint32_t out_len = 0;
            int32_t rc = -1;

            if (!srv->nac_apple_abi) {
                out_buf = (uint8_t *)malloc(COREFP_OUT_BUF_SIZE);
                if (!out_buf) {
                    resp->status = COREFP_STATUS_INTERNAL_ERROR;
                    return;
                }
                out_len = COREFP_OUT_BUF_SIZE;
                rc = (int32_t)corefp_x18_call5(srv->fn_nac_init,
                                               (uintptr_t)req_payload,
                                               (uint64_t)req->payload_len,
                                               (uintptr_t)&guest_ctx,
                                               (uintptr_t)out_buf,
                                               (uintptr_t)&out_len);
                if (rc != 0 || out_len > COREFP_OUT_BUF_SIZE) {
                    free(out_buf);
                    resp->status = COREFP_STATUS_CRYPTO_FAILED;
                    return;
                }
            } else {
                void *apple_ctx = NULL;
                uint8_t *apple_req = NULL;
                uint32_t apple_len = 0;
                rc = (int32_t)corefp_x18_call5(srv->fn_nac_init,
                                               (uintptr_t)req_payload,
                                               (uint64_t)req->payload_len,
                                               (uintptr_t)&apple_ctx,
                                               (uintptr_t)&apple_req,
                                               (uintptr_t)&apple_len);
                if (rc != 0 || apple_len > COREFP_IPC_MAX_PAYLOAD || (apple_len > 0 && !apple_req)) {
                    if (apple_req && srv->fn_nac_free) (void)corefp_x18_call1(srv->fn_nac_free, (uintptr_t)apple_req);
                    if (apple_ctx && srv->fn_nac_dispose) (void)corefp_x18_call1(srv->fn_nac_dispose, (uintptr_t)apple_ctx);
                    resp->status = COREFP_STATUS_CRYPTO_FAILED;
                    return;
                }
                guest_ctx = (uintptr_t)apple_ctx;
                if (apple_len > 0) {
                    out_buf = (uint8_t *)malloc(apple_len);
                    if (!out_buf) {
                        if (srv->fn_nac_free) (void)corefp_x18_call1(srv->fn_nac_free, (uintptr_t)apple_req);
                        if (srv->fn_nac_dispose) (void)corefp_x18_call1(srv->fn_nac_dispose, guest_ctx);
                        resp->status = COREFP_STATUS_INTERNAL_ERROR;
                        return;
                    }
                    memcpy(out_buf, apple_req, apple_len);
                    out_len = apple_len;
                }
                if (apple_req && srv->fn_nac_free) {
                    (void)corefp_x18_call1(srv->fn_nac_free, (uintptr_t)apple_req);
                }
            }

            corefp_session_t *sess = alloc_session(srv, SESSION_NAC, guest_ctx);
            if (!sess) {
                if (srv->fn_nac_dispose && guest_ctx != 0) {
                    (void)corefp_x18_call1(srv->fn_nac_dispose, guest_ctx);
                }
                free(out_buf);
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            resp->status = COREFP_STATUS_OK;
            resp->session_id = sess->id;
            resp->payload_len = out_len;
            *resp_payload = (out_len > 0) ? out_buf : NULL;
            if (out_len == 0) free(out_buf);
            return;
        }

        case COREFP_OP_NAC_KEY_EST: {
            if (!srv->mod) {
                const char *msg = "not_configured";
                uint8_t *buf = (uint8_t *)strdup(msg);
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                if (buf) {
                    resp->payload_len = (uint32_t)strlen(msg);
                    *resp_payload = buf;
                }
                return;
            }
            if (!srv->fn_nac_key_est) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            corefp_session_t *sess = find_session(srv, req->session_id, SESSION_NAC);
            if (!sess) {
                resp->status = COREFP_STATUS_NO_SESSION;
                return;
            }
            int32_t rc = (int32_t)corefp_x18_call3(srv->fn_nac_key_est,
                                                   sess->guest_ctx,
                                                   (uintptr_t)req_payload,
                                                   (uint64_t)req->payload_len);
            resp->status = (rc == 0) ? COREFP_STATUS_OK : COREFP_STATUS_CRYPTO_FAILED;
            return;
        }

        case COREFP_OP_NAC_SIGN: {
            if (!srv->mod) {
                const char *msg = "not_configured";
                uint8_t *buf = (uint8_t *)strdup(msg);
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                if (buf) {
                    resp->payload_len = (uint32_t)strlen(msg);
                    *resp_payload = buf;
                }
                return;
            }
            if (!srv->fn_nac_sign) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            corefp_session_t *sess = find_session(srv, req->session_id, SESSION_NAC);
            if (!sess) {
                resp->status = COREFP_STATUS_NO_SESSION;
                return;
            }
            uint8_t *out_buf = NULL;
            uint32_t out_len = 0;
            if (!srv->nac_apple_abi) {
                out_buf = (uint8_t *)malloc(COREFP_OUT_BUF_SIZE);
                if (!out_buf) {
                    resp->status = COREFP_STATUS_INTERNAL_ERROR;
                    return;
                }
                out_len = COREFP_OUT_BUF_SIZE;
                int32_t rc = (int32_t)corefp_x18_call5(srv->fn_nac_sign,
                                                       sess->guest_ctx,
                                                       (uintptr_t)req_payload,
                                                       (uint64_t)req->payload_len,
                                                       (uintptr_t)out_buf,
                                                       (uintptr_t)&out_len);
                if (rc != 0 || out_len > COREFP_OUT_BUF_SIZE) {
                    free(out_buf);
                    resp->status = COREFP_STATUS_CRYPTO_FAILED;
                    return;
                }
            } else {
                uint8_t *apple_sig = NULL;
                uint32_t apple_len = 0;
                int32_t rc = (int32_t)corefp_x18_call5(srv->fn_nac_sign,
                                                       sess->guest_ctx,
                                                       (uintptr_t)req_payload,
                                                       (uint64_t)req->payload_len,
                                                       (uintptr_t)&apple_sig,
                                                       (uintptr_t)&apple_len);
                if (rc != 0 || apple_len > COREFP_IPC_MAX_PAYLOAD || (apple_len > 0 && !apple_sig)) {
                    if (apple_sig && srv->fn_nac_free) (void)corefp_x18_call1(srv->fn_nac_free, (uintptr_t)apple_sig);
                    resp->status = COREFP_STATUS_CRYPTO_FAILED;
                    return;
                }
                if (apple_len > 0) {
                    out_buf = (uint8_t *)malloc(apple_len);
                    if (!out_buf) {
                        if (srv->fn_nac_free) (void)corefp_x18_call1(srv->fn_nac_free, (uintptr_t)apple_sig);
                        resp->status = COREFP_STATUS_INTERNAL_ERROR;
                        return;
                    }
                    memcpy(out_buf, apple_sig, apple_len);
                    out_len = apple_len;
                }
                if (apple_sig && srv->fn_nac_free) {
                    (void)corefp_x18_call1(srv->fn_nac_free, (uintptr_t)apple_sig);
                }
            }
            resp->status = COREFP_STATUS_OK;
            resp->payload_len = out_len;
            *resp_payload = (out_len > 0) ? out_buf : NULL;
            if (out_len == 0) free(out_buf);
            return;
        }

        case COREFP_OP_FPS_SPC: {
            if (!srv->mod) {
                const char *msg = "not_configured";
                uint8_t *buf = (uint8_t *)strdup(msg);
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                if (buf) {
                    resp->payload_len = (uint32_t)strlen(msg);
                    *resp_payload = buf;
                }
                return;
            }
            if (!srv->fn_fps_spc) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            uint64_t guest_ctx = 0;
            uint8_t *out_buf = (uint8_t *)malloc(COREFP_OUT_BUF_SIZE);
            if (!out_buf) {
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            uint32_t out_len = COREFP_OUT_BUF_SIZE;
            int32_t rc = (int32_t)corefp_x18_call5(srv->fn_fps_spc,
                                                   (uintptr_t)req_payload,
                                                   (uint64_t)req->payload_len,
                                                   (uintptr_t)&guest_ctx,
                                                   (uintptr_t)out_buf,
                                                   (uintptr_t)&out_len);
            if (rc != 0 || out_len > COREFP_OUT_BUF_SIZE) {
                free(out_buf);
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                return;
            }
            corefp_session_t *sess = alloc_session(srv, SESSION_FPS, guest_ctx);
            if (!sess) {
                if (srv->fn_fps_dispose && guest_ctx != 0) {
                    (void)corefp_x18_call1(srv->fn_fps_dispose, guest_ctx);
                }
                free(out_buf);
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            resp->status = COREFP_STATUS_OK;
            resp->session_id = sess->id;
            resp->payload_len = out_len;
            *resp_payload = (out_len > 0) ? out_buf : NULL;
            if (out_len == 0) free(out_buf);
            return;
        }

        case COREFP_OP_FPS_CKC: {
            if (!srv->mod) {
                const char *msg = "not_configured";
                uint8_t *buf = (uint8_t *)strdup(msg);
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                if (buf) {
                    resp->payload_len = (uint32_t)strlen(msg);
                    *resp_payload = buf;
                }
                return;
            }
            if (!srv->fn_fps_ckc) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            corefp_session_t *sess = find_session(srv, req->session_id, SESSION_FPS);
            if (!sess) {
                resp->status = COREFP_STATUS_NO_SESSION;
                return;
            }
            uint8_t *out_buf = (uint8_t *)malloc(COREFP_OUT_BUF_SIZE);
            if (!out_buf) {
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            uint32_t out_len = COREFP_OUT_BUF_SIZE;
            int32_t rc = (int32_t)corefp_x18_call5(srv->fn_fps_ckc,
                                                   sess->guest_ctx,
                                                   (uintptr_t)req_payload,
                                                   (uint64_t)req->payload_len,
                                                   (uintptr_t)out_buf,
                                                   (uintptr_t)&out_len);
            if (rc != 0 || out_len > COREFP_OUT_BUF_SIZE) {
                free(out_buf);
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                return;
            }
            resp->status = COREFP_STATUS_OK;
            resp->payload_len = out_len;
            *resp_payload = (out_len > 0) ? out_buf : NULL;
            if (out_len == 0) free(out_buf);
            return;
        }

        case COREFP_OP_SAP_INIT: {
            if (!srv->mod) {
                const char *msg = "not_configured";
                uint8_t *buf = (uint8_t *)strdup(msg);
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                if (buf) {
                    resp->payload_len = (uint32_t)strlen(msg);
                    *resp_payload = buf;
                }
                return;
            }
            if (!srv->fn_sap_init) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            corefp_hw_info_t hw;
            if (req->payload_len >= 1 && req->payload_len <= 20 && req_payload) {
                memset(&hw, 0, sizeof(hw));
                hw.id_length = req->payload_len;
                memcpy(hw.id, req_payload, req->payload_len);
            } else {
                derive_default_hw_info(srv, &hw);
            }
            uint64_t sap_ctx = 0;
            int32_t rc = (int32_t)corefp_x18_call2(srv->fn_sap_init, (uintptr_t)&sap_ctx, (uintptr_t)&hw);
            if (rc != 0 || sap_ctx == 0) {
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                uint8_t *eb = (uint8_t *)malloc(4);
                if (eb) {
                    memcpy(eb, &rc, 4);
                    resp->payload_len = 4;
                    *resp_payload = eb;
                }
                return;
            }
            corefp_session_t *sess = alloc_session(srv, SESSION_SAP, sap_ctx);
            if (!sess) {
                if (srv->fn_sap_teardown) (void)corefp_x18_call1(srv->fn_sap_teardown, sap_ctx);
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            sess->hw_info = hw;
            resp->status = COREFP_STATUS_OK;
            resp->session_id = sess->id;
            return;
        }

        case COREFP_OP_SAP_EXCHANGE: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_sap_exchange) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            corefp_session_t *sess = find_session(srv, req->session_id, SESSION_SAP);
            if (!sess) {
                resp->status = COREFP_STATUS_NO_SESSION;
                return;
            }
            if (!req_payload || req->payload_len < 4u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            uint32_t sap_version = 0;
            memcpy(&sap_version, req_payload, 4u);
            const uint8_t *in_bytes = req_payload + 4u;
            uint32_t in_len = req->payload_len - 4u;
            uint8_t *guest_out = NULL;
            uint32_t guest_out_len = 0;
            uint32_t ret_val = 0;
            int32_t rc = (int32_t)corefp_x18_call8(srv->fn_sap_exchange,
                                                   (uint64_t)sap_version,
                                                   (uintptr_t)&sess->hw_info,
                                                   sess->guest_ctx,
                                                   (uintptr_t)in_bytes,
                                                   (uint64_t)in_len,
                                                   (uintptr_t)&guest_out,
                                                   (uintptr_t)&guest_out_len,
                                                   (uintptr_t)&ret_val);
            if (rc != 0 || guest_out_len > COREFP_IPC_MAX_PAYLOAD - 4u || (guest_out_len > 0 && !guest_out)) {
                if (guest_out && srv->fn_fp_dispose_storage) {
                    (void)corefp_x18_call1(srv->fn_fp_dispose_storage, (uintptr_t)guest_out);
                }
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                uint8_t *eb = (uint8_t *)malloc(4);
                if (eb) {
                    memcpy(eb, &rc, 4);
                    resp->payload_len = 4;
                    *resp_payload = eb;
                }
                return;
            }
            uint8_t *out_buf = (uint8_t *)malloc(4u + guest_out_len);
            if (!out_buf) {
                if (guest_out && srv->fn_fp_dispose_storage) {
                    (void)corefp_x18_call1(srv->fn_fp_dispose_storage, (uintptr_t)guest_out);
                }
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            memcpy(out_buf, &ret_val, 4u);
            if (guest_out_len > 0) {
                memcpy(out_buf + 4u, guest_out, guest_out_len);
            }
            if (guest_out && srv->fn_fp_dispose_storage) {
                (void)corefp_x18_call1(srv->fn_fp_dispose_storage, (uintptr_t)guest_out);
            }
            resp->status = COREFP_STATUS_OK;
            resp->payload_len = 4u + guest_out_len;
            *resp_payload = out_buf;
            return;
        }

        case COREFP_OP_SAP_SIGN: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_sap_sign) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            corefp_session_t *sess = find_session(srv, req->session_id, SESSION_SAP);
            if (!sess) {
                resp->status = COREFP_STATUS_NO_SESSION;
                return;
            }
            uint8_t *sig = NULL;
            uint32_t sig_len = 0;
            int32_t rc = (int32_t)corefp_x18_call5(srv->fn_sap_sign,
                                                   sess->guest_ctx,
                                                   (uintptr_t)req_payload,
                                                   (uint64_t)req->payload_len,
                                                   (uintptr_t)&sig,
                                                   (uintptr_t)&sig_len);
            if (rc != 0 || sig_len > COREFP_IPC_MAX_PAYLOAD || (sig_len > 0 && !sig)) {
                if (sig && srv->fn_fp_dispose_storage) {
                    (void)corefp_x18_call1(srv->fn_fp_dispose_storage, (uintptr_t)sig);
                }
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                return;
            }
            uint8_t *out_buf = sig_len > 0 ? (uint8_t *)malloc(sig_len) : NULL;
            if (sig_len > 0 && !out_buf) {
                if (sig && srv->fn_fp_dispose_storage) {
                    (void)corefp_x18_call1(srv->fn_fp_dispose_storage, (uintptr_t)sig);
                }
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            if (sig_len > 0) {
                memcpy(out_buf, sig, sig_len);
            }
            if (sig && srv->fn_fp_dispose_storage) {
                (void)corefp_x18_call1(srv->fn_fp_dispose_storage, (uintptr_t)sig);
            }
            resp->status = COREFP_STATUS_OK;
            resp->payload_len = sig_len;
            *resp_payload = out_buf;
            return;
        }

        case COREFP_OP_SAP_TEARDOWN: {
            corefp_session_t *sess = find_session(srv, req->session_id, SESSION_SAP);
            if (!sess) {
                resp->status = COREFP_STATUS_NO_SESSION;
                return;
            }
            if (srv->fn_sap_teardown && sess->guest_ctx != 0) {
                (void)corefp_x18_call1(srv->fn_sap_teardown, sess->guest_ctx);
            }
            memset(sess, 0, sizeof(*sess));
            resp->status = COREFP_STATUS_OK;
            return;
        }

        case COREFP_OP_FPDI_VERSION: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_fpdi_get_version) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            uint32_t kind = 1u;
            if (req->payload_len >= 4u && req_payload) {
                memcpy(&kind, req_payload, 4u);
            }
            uint32_t ver[3] = {0, 0, 0};
            int32_t rc = (int32_t)corefp_x18_call4(srv->fn_fpdi_get_version,
                                                   (uint64_t)kind,
                                                   (uintptr_t)&ver[0],
                                                   (uintptr_t)&ver[1],
                                                   (uintptr_t)&ver[2]);
            if (rc != 0) {
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                uint8_t *eb = (uint8_t *)malloc(4u);
                if (eb) {
                    memcpy(eb, &rc, 4u);
                    resp->payload_len = 4u;
                    *resp_payload = eb;
                }
                return;
            }
            uint8_t *out_buf = (uint8_t *)malloc(sizeof(ver));
            if (!out_buf) {
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            memcpy(out_buf, ver, sizeof(ver));
            resp->status = COREFP_STATUS_OK;
            resp->payload_len = (uint32_t)sizeof(ver);
            *resp_payload = out_buf;
            return;
        }

        case COREFP_OP_ADI_STATUS: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_adi_is_provisioned) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            uint64_t ds_id = 0;
            if (req->payload_len >= 8u && req_payload) {
                memcpy(&ds_id, req_payload, 8u);
            }
            int32_t rc = (int32_t)corefp_x18_call1(srv->fn_adi_is_provisioned, ds_id);
            uint8_t *out_buf = (uint8_t *)malloc(4u);
            if (!out_buf) {
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            memcpy(out_buf, &rc, 4u);
            resp->status = COREFP_STATUS_OK;
            resp->payload_len = 4u;
            *resp_payload = out_buf;
            return;
        }

        case COREFP_OP_SAP_PRIME: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_sap_prime) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            corefp_session_t *sess = find_session(srv, req->session_id, SESSION_SAP);
            if (!sess) {
                resp->status = COREFP_STATUS_NO_SESSION;
                return;
            }
            if (!req_payload || req->payload_len < 4u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            uint32_t action = 0;
            memcpy(&action, req_payload, 4u);
            const uint8_t *in_bytes = req_payload + 4u;
            uint32_t in_len = req->payload_len - 4u;
            uint8_t *guest_out = NULL;
            uint32_t guest_out_len = 0;
            int32_t rc = (int32_t)corefp_x18_call6(srv->fn_sap_prime,
                                                   sess->guest_ctx,
                                                   (uint64_t)action,
                                                   (uintptr_t)in_bytes,
                                                   (uint64_t)in_len,
                                                   (uintptr_t)&guest_out,
                                                   (uintptr_t)&guest_out_len);
            if (rc != 0 || guest_out_len > COREFP_IPC_MAX_PAYLOAD || (guest_out_len > 0 && !guest_out)) {
                if (guest_out && srv->fn_fp_dispose_storage) {
                    (void)corefp_x18_call1(srv->fn_fp_dispose_storage, (uintptr_t)guest_out);
                }
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                uint8_t *eb = (uint8_t *)malloc(4u);
                if (eb) {
                    memcpy(eb, &rc, 4u);
                    resp->payload_len = 4u;
                    *resp_payload = eb;
                }
                return;
            }
            uint8_t *out_buf = guest_out_len > 0 ? (uint8_t *)malloc(guest_out_len) : NULL;
            if (guest_out_len > 0 && !out_buf) {
                if (guest_out && srv->fn_fp_dispose_storage) {
                    (void)corefp_x18_call1(srv->fn_fp_dispose_storage, (uintptr_t)guest_out);
                }
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            if (guest_out_len > 0) {
                memcpy(out_buf, guest_out, guest_out_len);
            }
            if (guest_out && srv->fn_fp_dispose_storage) {
                (void)corefp_x18_call1(srv->fn_fp_dispose_storage, (uintptr_t)guest_out);
            }
            resp->status = COREFP_STATUS_OK;
            resp->payload_len = guest_out_len;
            *resp_payload = out_buf;
            return;
        }

        case COREFP_OP_SAP_PROCESS_RESPONSE: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_sap_process_resp) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            corefp_session_t *sess = find_session(srv, req->session_id, SESSION_SAP);
            if (!sess) {
                resp->status = COREFP_STATUS_NO_SESSION;
                return;
            }
            if (!req_payload || req->payload_len < 4u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            uint32_t hdr_len = 0;
            memcpy(&hdr_len, req_payload, 4u);
            if (hdr_len > req->payload_len - 4u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            const uint8_t *hdr_bytes = req_payload + 4u;
            const uint8_t *body_bytes = hdr_bytes + hdr_len;
            uint32_t body_len = (req->payload_len - 4u) - hdr_len;
            int32_t rc = (int32_t)corefp_x18_call5(srv->fn_sap_process_resp,
                                                   sess->guest_ctx,
                                                   (uintptr_t)hdr_bytes,
                                                   (uint64_t)hdr_len,
                                                   (uintptr_t)body_bytes,
                                                   (uint64_t)body_len);
            if (rc != 0) {
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                uint8_t *eb = (uint8_t *)malloc(4u);
                if (eb) {
                    memcpy(eb, &rc, 4u);
                    resp->payload_len = 4u;
                    *resp_payload = eb;
                }
                return;
            }
            resp->status = COREFP_STATUS_OK;
            return;
        }

        case COREFP_OP_ADI_PROV_START: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_adi_prov_start) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            if (!req_payload || req->payload_len < 8u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            uint64_t ds_id = 0;
            memcpy(&ds_id, req_payload, 8u);
            const uint8_t *spim = req_payload + 8u;
            uint32_t spim_len = req->payload_len - 8u;
            uint8_t *cpim = NULL;
            uint32_t cpim_len = 0;
            uint32_t adi_sess = 0;
            int32_t rc = (int32_t)corefp_x18_call6(srv->fn_adi_prov_start,
                                                   ds_id,
                                                   (uintptr_t)spim,
                                                   (uint64_t)spim_len,
                                                   (uintptr_t)&cpim,
                                                   (uintptr_t)&cpim_len,
                                                   (uintptr_t)&adi_sess);
            if (rc != 0 || cpim_len > COREFP_IPC_MAX_PAYLOAD || (cpim_len > 0 && !cpim)) {
                if (cpim && srv->fn_adi_dispose) {
                    (void)corefp_x18_call1(srv->fn_adi_dispose, (uintptr_t)cpim);
                }
                if (adi_sess != 0 && srv->fn_adi_prov_destroy) {
                    (void)corefp_x18_call1(srv->fn_adi_prov_destroy, adi_sess);
                }
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                uint8_t *eb = (uint8_t *)malloc(4u);
                if (eb) {
                    memcpy(eb, &rc, 4u);
                    resp->payload_len = 4u;
                    *resp_payload = eb;
                }
                return;
            }
            uint8_t *out_buf = cpim_len > 0 ? (uint8_t *)malloc(cpim_len) : NULL;
            if (cpim_len > 0 && !out_buf) {
                if (cpim && srv->fn_adi_dispose) {
                    (void)corefp_x18_call1(srv->fn_adi_dispose, (uintptr_t)cpim);
                }
                if (adi_sess != 0 && srv->fn_adi_prov_destroy) {
                    (void)corefp_x18_call1(srv->fn_adi_prov_destroy, adi_sess);
                }
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            if (cpim_len > 0) {
                memcpy(out_buf, cpim, cpim_len);
            }
            if (cpim && srv->fn_adi_dispose) {
                (void)corefp_x18_call1(srv->fn_adi_dispose, (uintptr_t)cpim);
            }
            corefp_session_t *sess = alloc_session(srv, SESSION_ADI_PROV, (uint64_t)adi_sess);
            if (!sess) {
                free(out_buf);
                if (adi_sess != 0 && srv->fn_adi_prov_destroy) {
                    (void)corefp_x18_call1(srv->fn_adi_prov_destroy, adi_sess);
                }
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            resp->status = COREFP_STATUS_OK;
            resp->session_id = sess->id;
            resp->payload_len = cpim_len;
            *resp_payload = out_buf;
            return;
        }

        case COREFP_OP_ADI_PROV_END: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_adi_prov_end) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            corefp_session_t *sess = find_session(srv, req->session_id, SESSION_ADI_PROV);
            if (!sess) {
                resp->status = COREFP_STATUS_NO_SESSION;
                return;
            }
            if (!req_payload || req->payload_len < 4u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            uint32_t ptm_len = 0;
            memcpy(&ptm_len, req_payload, 4u);
            if (ptm_len > req->payload_len - 4u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            const uint8_t *ptm = req_payload + 4u;
            const uint8_t *tk = ptm + ptm_len;
            uint32_t tk_len = (req->payload_len - 4u) - ptm_len;
            uint32_t adi_sess = (uint32_t)sess->guest_ctx;
            int32_t rc = (int32_t)corefp_x18_call5(srv->fn_adi_prov_end,
                                                   adi_sess,
                                                   (uintptr_t)ptm,
                                                   (uint64_t)ptm_len,
                                                   (uintptr_t)tk,
                                                   (uint64_t)tk_len);
            if (rc != 0 && adi_sess != 0 && srv->fn_adi_prov_destroy) {
                (void)corefp_x18_call1(srv->fn_adi_prov_destroy, adi_sess);
            }
            memset(sess, 0, sizeof(*sess));
            if (rc != 0) {
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                uint8_t *eb = (uint8_t *)malloc(4u);
                if (eb) {
                    memcpy(eb, &rc, 4u);
                    resp->payload_len = 4u;
                    *resp_payload = eb;
                }
                return;
            }
            resp->status = COREFP_STATUS_OK;
            return;
        }

        case COREFP_OP_ADI_OTP_REQUEST: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_adi_otp_request) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            if (!req_payload || req->payload_len < 8u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            uint64_t ds_id = 0;
            memcpy(&ds_id, req_payload, 8u);
            uint8_t *mid = NULL;
            uint32_t mid_len = 0;
            uint8_t *otp = NULL;
            uint32_t otp_len = 0;
            int32_t rc = (int32_t)corefp_x18_call5(srv->fn_adi_otp_request,
                                                   ds_id,
                                                   (uintptr_t)&mid,
                                                   (uintptr_t)&mid_len,
                                                   (uintptr_t)&otp,
                                                   (uintptr_t)&otp_len);
            if (rc != 0 || mid_len > COREFP_IPC_MAX_PAYLOAD - 4u ||
                otp_len > COREFP_IPC_MAX_PAYLOAD - 4u - mid_len ||
                (mid_len > 0 && !mid) || (otp_len > 0 && !otp)) {
                if (mid && srv->fn_adi_dispose) (void)corefp_x18_call1(srv->fn_adi_dispose, (uintptr_t)mid);
                if (otp && srv->fn_adi_dispose) (void)corefp_x18_call1(srv->fn_adi_dispose, (uintptr_t)otp);
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                uint8_t *eb = (uint8_t *)malloc(4u);
                if (eb) {
                    memcpy(eb, &rc, 4u);
                    resp->payload_len = 4u;
                    *resp_payload = eb;
                }
                return;
            }
            uint32_t total = 4u + mid_len + otp_len;
            uint8_t *out_buf = (uint8_t *)malloc(total);
            if (!out_buf) {
                if (mid && srv->fn_adi_dispose) (void)corefp_x18_call1(srv->fn_adi_dispose, (uintptr_t)mid);
                if (otp && srv->fn_adi_dispose) (void)corefp_x18_call1(srv->fn_adi_dispose, (uintptr_t)otp);
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            memcpy(out_buf, &mid_len, 4u);
            if (mid_len > 0) memcpy(out_buf + 4u, mid, mid_len);
            if (otp_len > 0) memcpy(out_buf + 4u + mid_len, otp, otp_len);
            if (mid && srv->fn_adi_dispose) (void)corefp_x18_call1(srv->fn_adi_dispose, (uintptr_t)mid);
            if (otp && srv->fn_adi_dispose) (void)corefp_x18_call1(srv->fn_adi_dispose, (uintptr_t)otp);
            resp->status = COREFP_STATUS_OK;
            resp->payload_len = total;
            *resp_payload = out_buf;
            return;
        }

        case COREFP_OP_ADI_SYNC: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_adi_sync) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            if (!req_payload || req->payload_len < 8u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            uint64_t ds_id = 0;
            memcpy(&ds_id, req_payload, 8u);
            const uint8_t *sim = req_payload + 8u;
            uint32_t sim_len = req->payload_len - 8u;
            uint8_t *mid = NULL;
            uint32_t mid_len = 0;
            uint8_t *srm = NULL;
            uint32_t srm_len = 0;
            int32_t rc = (int32_t)corefp_x18_call7(srv->fn_adi_sync,
                                                   ds_id,
                                                   (uintptr_t)sim,
                                                   (uint64_t)sim_len,
                                                   (uintptr_t)&mid,
                                                   (uintptr_t)&mid_len,
                                                   (uintptr_t)&srm,
                                                   (uintptr_t)&srm_len);
            if (rc != 0 || mid_len > COREFP_IPC_MAX_PAYLOAD - 4u ||
                srm_len > COREFP_IPC_MAX_PAYLOAD - 4u - mid_len ||
                (mid_len > 0 && !mid) || (srm_len > 0 && !srm)) {
                if (mid && srv->fn_adi_dispose) (void)corefp_x18_call1(srv->fn_adi_dispose, (uintptr_t)mid);
                if (srm && srv->fn_adi_dispose) (void)corefp_x18_call1(srv->fn_adi_dispose, (uintptr_t)srm);
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                uint8_t *eb = (uint8_t *)malloc(4u);
                if (eb) {
                    memcpy(eb, &rc, 4u);
                    resp->payload_len = 4u;
                    *resp_payload = eb;
                }
                return;
            }
            uint32_t total = 4u + mid_len + srm_len;
            uint8_t *out_buf = (uint8_t *)malloc(total);
            if (!out_buf) {
                if (mid && srv->fn_adi_dispose) (void)corefp_x18_call1(srv->fn_adi_dispose, (uintptr_t)mid);
                if (srm && srv->fn_adi_dispose) (void)corefp_x18_call1(srv->fn_adi_dispose, (uintptr_t)srm);
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            memcpy(out_buf, &mid_len, 4u);
            if (mid_len > 0) memcpy(out_buf + 4u, mid, mid_len);
            if (srm_len > 0) memcpy(out_buf + 4u + mid_len, srm, srm_len);
            if (mid && srv->fn_adi_dispose) (void)corefp_x18_call1(srv->fn_adi_dispose, (uintptr_t)mid);
            if (srm && srv->fn_adi_dispose) (void)corefp_x18_call1(srv->fn_adi_dispose, (uintptr_t)srm);
            resp->status = COREFP_STATUS_OK;
            resp->payload_len = total;
            *resp_payload = out_buf;
            return;
        }

        case COREFP_OP_ADI_ERASE: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_adi_erase) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            if (!req_payload || req->payload_len < 8u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            uint64_t ds_id = 0;
            memcpy(&ds_id, req_payload, 8u);
            int32_t rc = (int32_t)corefp_x18_call1(srv->fn_adi_erase, ds_id);
            if (rc != 0) {
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                uint8_t *eb = (uint8_t *)malloc(4u);
                if (eb) {
                    memcpy(eb, &rc, 4u);
                    resp->payload_len = 4u;
                    *resp_payload = eb;
                }
                return;
            }
            resp->status = COREFP_STATUS_OK;
            return;
        }

        case COREFP_OP_ADI_GET_ROUTING: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_adi_get_routing) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            if (!req_payload || req->payload_len < 8u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            uint64_t ds_id = 0;
            memcpy(&ds_id, req_payload, 8u);
            uint64_t routing = 0;
            int32_t rc = (int32_t)corefp_x18_call2(srv->fn_adi_get_routing, ds_id, (uintptr_t)&routing);
            if (rc != 0) {
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                uint8_t *eb = (uint8_t *)malloc(4u);
                if (eb) {
                    memcpy(eb, &rc, 4u);
                    resp->payload_len = 4u;
                    *resp_payload = eb;
                }
                return;
            }
            uint8_t *out_buf = (uint8_t *)malloc(8u);
            if (!out_buf) {
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            memcpy(out_buf, &routing, 8u);
            resp->status = COREFP_STATUS_OK;
            resp->payload_len = 8u;
            *resp_payload = out_buf;
            return;
        }

        case COREFP_OP_ADI_SET_ROUTING: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_adi_set_routing) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            if (!req_payload || req->payload_len < 16u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            uint64_t ds_id = 0;
            uint64_t routing = 0;
            memcpy(&ds_id, req_payload, 8u);
            memcpy(&routing, req_payload + 8u, 8u);
            int32_t rc = (int32_t)corefp_x18_call2(srv->fn_adi_set_routing, ds_id, routing);
            if (rc != 0) {
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                uint8_t *eb = (uint8_t *)malloc(4u);
                if (eb) {
                    memcpy(eb, &rc, 4u);
                    resp->payload_len = 4u;
                    *resp_payload = eb;
                }
                return;
            }
            resp->status = COREFP_STATUS_OK;
            return;
        }

        case COREFP_OP_FPDI_CREATE: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_fpdi_create) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            if (req->payload_len != 0u && req->payload_len != 12u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            void *attr = NULL;
            if (req->payload_len == 12u && req_payload && srv->fn_fpdi_attr_init) {
                uint32_t privacy_level = 0;
                uint32_t attest_mode = 0;
                uint32_t prime_mode = 0;
                memcpy(&privacy_level, req_payload, 4u);
                memcpy(&attest_mode, req_payload + 4u, 4u);
                memcpy(&prime_mode, req_payload + 8u, 4u);
                int32_t arc = (int32_t)corefp_x18_call1(srv->fn_fpdi_attr_init, (uintptr_t)&attr);
                if (arc == 0 && attr) {
                    if (privacy_level != 0u && srv->fn_fpdi_attr_set_privacy) {
                        (void)corefp_x18_call2(srv->fn_fpdi_attr_set_privacy, (uintptr_t)attr, privacy_level);
                    }
                    if (attest_mode != 0u && srv->fn_fpdi_attr_set_attest) {
                        (void)corefp_x18_call2(srv->fn_fpdi_attr_set_attest, (uintptr_t)attr, attest_mode);
                    }
                    if (prime_mode != 0u && srv->fn_fpdi_attr_set_prime) {
                        (void)corefp_x18_call2(srv->fn_fpdi_attr_set_prime, (uintptr_t)attr, prime_mode);
                    }
                }
            }
            void *fpdi_ctx = NULL;
            uint8_t *req_buf = NULL;
            uint32_t req_len = 0;
            int32_t rc = (int32_t)corefp_x18_call4(srv->fn_fpdi_create,
                                                   (uintptr_t)&fpdi_ctx,
                                                   (uintptr_t)attr,
                                                   (uintptr_t)&req_buf,
                                                   (uintptr_t)&req_len);
            if (attr && srv->fn_fpdi_attr_destroy) {
                (void)corefp_x18_call1(srv->fn_fpdi_attr_destroy, (uintptr_t)&attr);
            }
            if (rc != 0 || !fpdi_ctx || req_len > COREFP_IPC_MAX_PAYLOAD || (req_len > 0 && !req_buf)) {
                if (req_buf && srv->fn_fpdi_data_destroy) {
                    (void)corefp_x18_call1(srv->fn_fpdi_data_destroy, (uintptr_t)&req_buf);
                }
                if (fpdi_ctx && srv->fn_fpdi_destroy) {
                    (void)corefp_x18_call1(srv->fn_fpdi_destroy, (uintptr_t)&fpdi_ctx);
                }
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                uint8_t *eb = (uint8_t *)malloc(4u);
                if (eb) {
                    memcpy(eb, &rc, 4u);
                    resp->payload_len = 4u;
                    *resp_payload = eb;
                }
                return;
            }
            uint8_t *out_buf = req_len > 0 ? (uint8_t *)malloc(req_len) : NULL;
            if (req_len > 0 && !out_buf) {
                if (req_buf && srv->fn_fpdi_data_destroy) {
                    (void)corefp_x18_call1(srv->fn_fpdi_data_destroy, (uintptr_t)&req_buf);
                }
                if (fpdi_ctx && srv->fn_fpdi_destroy) {
                    (void)corefp_x18_call1(srv->fn_fpdi_destroy, (uintptr_t)&fpdi_ctx);
                }
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            if (req_len > 0) memcpy(out_buf, req_buf, req_len);
            if (req_buf && srv->fn_fpdi_data_destroy) {
                (void)corefp_x18_call1(srv->fn_fpdi_data_destroy, (uintptr_t)&req_buf);
            }
            corefp_session_t *sess = alloc_session(srv, SESSION_FPDI, (uintptr_t)fpdi_ctx);
            if (!sess) {
                free(out_buf);
                if (fpdi_ctx && srv->fn_fpdi_destroy) {
                    (void)corefp_x18_call1(srv->fn_fpdi_destroy, (uintptr_t)&fpdi_ctx);
                }
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            resp->status = COREFP_STATUS_OK;
            resp->session_id = sess->id;
            resp->payload_len = req_len;
            *resp_payload = out_buf;
            return;
        }

        case COREFP_OP_FPDI_INIT: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_fpdi_init) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            corefp_session_t *sess = find_session(srv, req->session_id, SESSION_FPDI);
            if (!sess) {
                resp->status = COREFP_STATUS_NO_SESSION;
                return;
            }
            uint8_t *out_ptr = NULL;
            uint32_t out_len = 0;
            int32_t rc = (int32_t)corefp_x18_call5(srv->fn_fpdi_init,
                                                   sess->guest_ctx,
                                                   (uintptr_t)req_payload,
                                                   (uint64_t)req->payload_len,
                                                   (uintptr_t)&out_ptr,
                                                   (uintptr_t)&out_len);
            if (rc != 0 || out_len > COREFP_IPC_MAX_PAYLOAD || (out_len > 0 && !out_ptr)) {
                if (out_ptr && srv->fn_fpdi_data_destroy) {
                    (void)corefp_x18_call1(srv->fn_fpdi_data_destroy, (uintptr_t)&out_ptr);
                }
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                uint8_t *eb = (uint8_t *)malloc(4u);
                if (eb) {
                    memcpy(eb, &rc, 4u);
                    resp->payload_len = 4u;
                    *resp_payload = eb;
                }
                return;
            }
            uint8_t *out_buf = out_len > 0 ? (uint8_t *)malloc(out_len) : NULL;
            if (out_len > 0 && !out_buf) {
                if (out_ptr && srv->fn_fpdi_data_destroy) {
                    (void)corefp_x18_call1(srv->fn_fpdi_data_destroy, (uintptr_t)&out_ptr);
                }
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            if (out_len > 0) memcpy(out_buf, out_ptr, out_len);
            if (out_ptr && srv->fn_fpdi_data_destroy) {
                (void)corefp_x18_call1(srv->fn_fpdi_data_destroy, (uintptr_t)&out_ptr);
            }
            resp->status = COREFP_STATUS_OK;
            resp->payload_len = out_len;
            *resp_payload = out_buf;
            return;
        }

        case COREFP_OP_FPDI_SETUP: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_fpdi_setup) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            corefp_session_t *sess = find_session(srv, req->session_id, SESSION_FPDI);
            if (!sess) {
                resp->status = COREFP_STATUS_NO_SESSION;
                return;
            }
            if (!req_payload || req->payload_len == 0u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            int32_t rc = (int32_t)corefp_x18_call3(srv->fn_fpdi_setup,
                                                   sess->guest_ctx,
                                                   (uintptr_t)req_payload,
                                                   (uint64_t)req->payload_len);
            if (rc != 0) {
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                uint8_t *eb = (uint8_t *)malloc(4u);
                if (eb) {
                    memcpy(eb, &rc, 4u);
                    resp->payload_len = 4u;
                    *resp_payload = eb;
                }
                return;
            }
            resp->status = COREFP_STATUS_OK;
            return;
        }

        case COREFP_OP_FPDI_SIGN: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_fpdi_sign) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            corefp_session_t *sess = find_session(srv, req->session_id, SESSION_FPDI);
            if (!sess) {
                resp->status = COREFP_STATUS_NO_SESSION;
                return;
            }
            if (!req_payload || req->payload_len == 0u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            uint8_t *sig_ptr = NULL;
            uint32_t sig_len = 0;
            int32_t rc = (int32_t)corefp_x18_call5(srv->fn_fpdi_sign,
                                                   sess->guest_ctx,
                                                   (uintptr_t)req_payload,
                                                   (uint64_t)req->payload_len,
                                                   (uintptr_t)&sig_ptr,
                                                   (uintptr_t)&sig_len);
            if (rc != 0 || sig_len > COREFP_IPC_MAX_PAYLOAD || (sig_len > 0 && !sig_ptr)) {
                if (sig_ptr && srv->fn_fpdi_data_destroy) {
                    (void)corefp_x18_call1(srv->fn_fpdi_data_destroy, (uintptr_t)&sig_ptr);
                }
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                uint8_t *eb = (uint8_t *)malloc(4u);
                if (eb) {
                    memcpy(eb, &rc, 4u);
                    resp->payload_len = 4u;
                    *resp_payload = eb;
                }
                return;
            }
            uint8_t *out_buf = sig_len > 0 ? (uint8_t *)malloc(sig_len) : NULL;
            if (sig_len > 0 && !out_buf) {
                if (sig_ptr && srv->fn_fpdi_data_destroy) {
                    (void)corefp_x18_call1(srv->fn_fpdi_data_destroy, (uintptr_t)&sig_ptr);
                }
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            if (sig_len > 0) memcpy(out_buf, sig_ptr, sig_len);
            if (sig_ptr && srv->fn_fpdi_data_destroy) {
                (void)corefp_x18_call1(srv->fn_fpdi_data_destroy, (uintptr_t)&sig_ptr);
            }
            resp->status = COREFP_STATUS_OK;
            resp->payload_len = sig_len;
            *resp_payload = out_buf;
            return;
        }

        case COREFP_OP_FPDI_DESTROY: {
            corefp_session_t *sess = find_session(srv, req->session_id, SESSION_FPDI);
            if (!sess) {
                resp->status = COREFP_STATUS_NO_SESSION;
                return;
            }
            if (srv->fn_fpdi_destroy && sess->guest_ctx != 0) {
                void *fpdi_ctx = (void *)(uintptr_t)sess->guest_ctx;
                (void)corefp_x18_call1(srv->fn_fpdi_destroy, (uintptr_t)&fpdi_ctx);
            }
            memset(sess, 0, sizeof(*sess));
            resp->status = COREFP_STATUS_OK;
            return;
        }

        case COREFP_OP_KD_CAN_PROCESS_CKC: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_kd_can_process_ckc) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            int32_t rc = (int32_t)corefp_x18_call0(srv->fn_kd_can_process_ckc);
            uint8_t *out_buf = (uint8_t *)malloc(4u);
            if (!out_buf) {
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            memcpy(out_buf, &rc, 4u);
            resp->status = COREFP_STATUS_OK;
            resp->payload_len = 4u;
            *resp_payload = out_buf;
            return;
        }

        case COREFP_OP_KD_GEN_MOVIE_ID: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_kd_gen_movie_id) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            if (!req_payload || req->payload_len < 8u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            uint32_t data_len = 0;
            memcpy(&data_len, req_payload, 4u);
            if (data_len > req->payload_len - 8u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            const uint8_t *data_ptr = data_len > 0u ? (req_payload + 4u) : NULL;
            size_t ver_off = 4u + (size_t)data_len;
            uint32_t ver_count = 0;
            memcpy(&ver_count, req_payload + ver_off, 4u);
            if (ver_count > 16u || ver_off + 4u + (size_t)ver_count * 4u != (size_t)req->payload_len) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            int32_t versions[16];
            if (ver_count > 0u) {
                memcpy(versions, req_payload + ver_off + 4u, (size_t)ver_count * 4u);
            }
            uint64_t movie_id = 0;
            int32_t rc = (int32_t)corefp_x18_call5(srv->fn_kd_gen_movie_id,
                                                   (uintptr_t)data_ptr,
                                                   data_len,
                                                   (uintptr_t)(ver_count > 0u ? versions : NULL),
                                                   ver_count,
                                                   (uintptr_t)&movie_id);
            if (rc != 0) {
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                uint8_t *eb = (uint8_t *)malloc(4u);
                if (eb) {
                    memcpy(eb, &rc, 4u);
                    resp->payload_len = 4u;
                    *resp_payload = eb;
                }
                return;
            }
            corefp_session_t *sess = alloc_session(srv, SESSION_KD_MOVIE_ID, movie_id);
            if (!sess) {
                if (movie_id != 0 && srv->fn_kd_destroy_movie_id) {
                    (void)corefp_x18_call1(srv->fn_kd_destroy_movie_id, movie_id);
                }
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            uint8_t *out_buf = (uint8_t *)malloc(8u);
            if (!out_buf) {
                if (movie_id != 0 && srv->fn_kd_destroy_movie_id) {
                    (void)corefp_x18_call1(srv->fn_kd_destroy_movie_id, movie_id);
                }
                memset(sess, 0, sizeof(*sess));
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            memcpy(out_buf, &movie_id, 8u);
            resp->status = COREFP_STATUS_OK;
            resp->session_id = sess->id;
            resp->payload_len = 8u;
            *resp_payload = out_buf;
            return;
        }

        case COREFP_OP_KD_GEN_SPC: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_kd_gen_req_spc_movie_id || !srv->fn_kd_dispose_storage) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            uint64_t movie_id = 0;
            if (req->session_id != 0u) {
                corefp_session_t *msess = find_session(srv, req->session_id, SESSION_KD_MOVIE_ID);
                if (!msess) {
                    resp->status = COREFP_STATUS_NO_SESSION;
                    return;
                }
                movie_id = msess->guest_ctx;
            }
            if (!req_payload || req->payload_len < 8u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            uint32_t buf1_len = 0;
            memcpy(&buf1_len, req_payload, 4u);
            if (buf1_len > req->payload_len - 8u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            const uint8_t *buf1 = buf1_len > 0u ? (req_payload + 4u) : NULL;
            size_t b2_off = 4u + (size_t)buf1_len;
            uint32_t buf2_len = 0;
            memcpy(&buf2_len, req_payload + b2_off, 4u);
            if (b2_off + 4u + (size_t)buf2_len != (size_t)req->payload_len) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            const uint8_t *buf2 = buf2_len > 0u ? (req_payload + b2_off + 4u) : NULL;

            uint8_t *spc_ptr = NULL;
            uint32_t spc_len = 0;
            uint64_t exchange_ctx = 0;
            int32_t rc = (int32_t)corefp_x18_call8(srv->fn_kd_gen_req_spc_movie_id,
                                                   movie_id,
                                                   (uintptr_t)buf1,
                                                   buf1_len,
                                                   (uintptr_t)buf2,
                                                   buf2_len,
                                                   (uintptr_t)&spc_ptr,
                                                   (uintptr_t)&spc_len,
                                                   (uintptr_t)&exchange_ctx);
            if (rc != 0 || spc_len == 0u || spc_len > COREFP_IPC_MAX_PAYLOAD || !spc_ptr || exchange_ctx == 0u) {
                if (spc_ptr) {
                    (void)corefp_x18_call1(srv->fn_kd_dispose_storage, (uintptr_t)spc_ptr);
                }
                if (exchange_ctx != 0u && srv->fn_kd_destroy_exchange) {
                    (void)corefp_x18_call1(srv->fn_kd_destroy_exchange, exchange_ctx);
                }
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                uint8_t *eb = (uint8_t *)malloc(4u);
                if (eb) {
                    memcpy(eb, &rc, 4u);
                    resp->payload_len = 4u;
                    *resp_payload = eb;
                }
                return;
            }
            uint8_t *out_buf = (uint8_t *)malloc(spc_len);
            if (!out_buf) {
                (void)corefp_x18_call1(srv->fn_kd_dispose_storage, (uintptr_t)spc_ptr);
                if (srv->fn_kd_destroy_exchange) {
                    (void)corefp_x18_call1(srv->fn_kd_destroy_exchange, exchange_ctx);
                }
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            memcpy(out_buf, spc_ptr, spc_len);
            (void)corefp_x18_call1(srv->fn_kd_dispose_storage, (uintptr_t)spc_ptr);

            corefp_session_t *ex_sess = alloc_session(srv, SESSION_KD_EXCHANGE, exchange_ctx);
            if (!ex_sess) {
                free(out_buf);
                if (srv->fn_kd_destroy_exchange) {
                    (void)corefp_x18_call1(srv->fn_kd_destroy_exchange, exchange_ctx);
                }
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            resp->status = COREFP_STATUS_OK;
            resp->session_id = ex_sess->id;
            resp->payload_len = spc_len;
            *resp_payload = out_buf;
            return;
        }

        case COREFP_OP_KD_PROCESS_CKC: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_kd_proc_ckc) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            corefp_session_t *ex_sess = find_session(srv, req->session_id, SESSION_KD_EXCHANGE);
            if (!ex_sess) {
                resp->status = COREFP_STATUS_NO_SESSION;
                return;
            }
            if (!req_payload || req->payload_len == 0u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            uint64_t decrypt_ctx = 0;
            int32_t rc = (int32_t)corefp_x18_call4(srv->fn_kd_proc_ckc,
                                                   ex_sess->guest_ctx,
                                                   (uintptr_t)req_payload,
                                                   req->payload_len,
                                                   (uintptr_t)&decrypt_ctx);
            if (rc != 0 || decrypt_ctx == 0u) {
                if (decrypt_ctx != 0u && srv->fn_kd_destroy_decrypt) {
                    (void)corefp_x18_call1(srv->fn_kd_destroy_decrypt, decrypt_ctx);
                }
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                uint8_t *eb = (uint8_t *)malloc(4u);
                if (eb) {
                    memcpy(eb, &rc, 4u);
                    resp->payload_len = 4u;
                    *resp_payload = eb;
                }
                return;
            }
            corefp_session_t *dec_sess = alloc_session(srv, SESSION_KD_DECRYPT, decrypt_ctx);
            if (!dec_sess) {
                if (srv->fn_kd_destroy_decrypt) {
                    (void)corefp_x18_call1(srv->fn_kd_destroy_decrypt, decrypt_ctx);
                }
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            resp->status = COREFP_STATUS_OK;
            resp->session_id = dec_sess->id;
            return;
        }

        case COREFP_OP_KD_DECRYPT_SAMPLE: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_kd_decrypt_sample) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            corefp_session_t *dec_sess = find_session(srv, req->session_id, SESSION_KD_DECRYPT);
            if (!dec_sess) {
                resp->status = COREFP_STATUS_NO_SESSION;
                return;
            }
            // Request: u32 flags | u32 sample_len | u8 src_sample[sample_len]
            // C ABI: KDDecryptOneSampleiTunes(decrypt_ctx, flags, const uint8_t *src, uint8_t *dst, uint32_t len)
            if (!req_payload || req->payload_len < 8u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            uint32_t flags = 0;
            uint32_t samp_len = 0;
            memcpy(&flags, req_payload, 4u);
            memcpy(&samp_len, req_payload + 4u, 4u);
            if (samp_len == 0u || 8u + (size_t)samp_len != (size_t)req->payload_len) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            const uint8_t *src_ptr = req_payload + 8u;
            uint8_t *out_buf = (uint8_t *)calloc(1u, samp_len);
            if (!out_buf) {
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            int32_t rc = (int32_t)corefp_x18_call5(srv->fn_kd_decrypt_sample,
                                                   dec_sess->guest_ctx,
                                                   flags,
                                                   (uintptr_t)src_ptr,
                                                   (uintptr_t)out_buf,
                                                   samp_len);
            if (rc != 0) {
                free(out_buf);
                resp->status = COREFP_STATUS_CRYPTO_FAILED;
                uint8_t *eb = (uint8_t *)malloc(4u);
                if (eb) {
                    memcpy(eb, &rc, 4u);
                    resp->payload_len = 4u;
                    *resp_payload = eb;
                }
                return;
            }
            resp->status = COREFP_STATUS_OK;
            resp->payload_len = samp_len;
            *resp_payload = out_buf;
            return;
        }

        case COREFP_OP_KD_DECRYPT_BATCH: {
            if (!srv->mod) {
                resp->status = COREFP_STATUS_NOT_CONFIGURED;
                return;
            }
            if (!srv->fn_kd_decrypt_sample) {
                resp->status = COREFP_STATUS_UNSUPPORTED;
                return;
            }
            corefp_session_t *dec_sess = find_session(srv, req->session_id, SESSION_KD_DECRYPT);
            if (!dec_sess) {
                resp->status = COREFP_STATUS_NO_SESSION;
                return;
            }
            // Request: u32 flags | u32 sample_count | (u32 sample_len | u8 src_sample[sample_len]) * sample_count
            if (!req_payload || req->payload_len < 8u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            uint32_t flags = 0;
            uint32_t sample_count = 0;
            memcpy(&flags, req_payload, 4u);
            memcpy(&sample_count, req_payload + 4u, 4u);
            if (sample_count == 0u || sample_count > 4096u) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            // Pass 1: validate framing & compute exact output size.
            size_t off = 8u;
            size_t total_out = 0u;
            for (uint32_t i = 0; i < sample_count; ++i) {
                if (off + 4u > (size_t)req->payload_len) {
                    resp->status = COREFP_STATUS_INVALID_ARG;
                    return;
                }
                uint32_t samp_len = 0;
                memcpy(&samp_len, req_payload + off, 4u);
                off += 4u;
                if (samp_len == 0u || off + (size_t)samp_len > (size_t)req->payload_len) {
                    resp->status = COREFP_STATUS_INVALID_ARG;
                    return;
                }
                off += (size_t)samp_len;
                if (total_out > COREFP_IPC_MAX_PAYLOAD - 4u ||
                    (size_t)samp_len > COREFP_IPC_MAX_PAYLOAD - total_out - 4u) {
                    resp->status = COREFP_STATUS_INVALID_ARG;
                    return;
                }
                total_out += 4u + (size_t)samp_len;
            }
            if (off != (size_t)req->payload_len) {
                resp->status = COREFP_STATUS_INVALID_ARG;
                return;
            }
            uint8_t *out_buf = (uint8_t *)calloc(1u, total_out);
            if (!out_buf) {
                resp->status = COREFP_STATUS_INTERNAL_ERROR;
                return;
            }
            // Pass 2: decrypt each sample from req_payload directly into out_buf.
            off = 8u;
            size_t out_off = 0u;
            for (uint32_t i = 0; i < sample_count; ++i) {
                uint32_t samp_len = 0;
                memcpy(&samp_len, req_payload + off, 4u);
                off += 4u;
                const uint8_t *src = req_payload + off;
                off += (size_t)samp_len;
                memcpy(out_buf + out_off, &samp_len, 4u);
                out_off += 4u;
                uint8_t *dst = out_buf + out_off;
                int32_t rc = (int32_t)corefp_x18_call5(srv->fn_kd_decrypt_sample,
                                                       dec_sess->guest_ctx,
                                                       flags,
                                                       (uintptr_t)src,
                                                       (uintptr_t)dst,
                                                       samp_len);
                if (rc != 0) {
                    free(out_buf);
                    resp->status = COREFP_STATUS_CRYPTO_FAILED;
                    uint8_t *eb = (uint8_t *)malloc(8u);
                    if (eb) {
                        memcpy(eb, &rc, 4u);
                        memcpy(eb + 4u, &i, 4u);
                        resp->payload_len = 8u;
                        *resp_payload = eb;
                    }
                    return;
                }
                out_off += (size_t)samp_len;
            }
            resp->status = COREFP_STATUS_OK;
            resp->payload_len = (uint32_t)total_out;
            *resp_payload = out_buf;
            return;
        }

        case COREFP_OP_KD_DESTROY_MOVIE_ID: {
            corefp_session_t *sess = find_session(srv, req->session_id, SESSION_KD_MOVIE_ID);
            if (!sess) {
                resp->status = COREFP_STATUS_NO_SESSION;
                return;
            }
            if (srv->fn_kd_destroy_movie_id && sess->guest_ctx != 0u) {
                (void)corefp_x18_call1(srv->fn_kd_destroy_movie_id, sess->guest_ctx);
            }
            memset(sess, 0, sizeof(*sess));
            resp->status = COREFP_STATUS_OK;
            return;
        }

        case COREFP_OP_KD_DESTROY_EXCHANGE: {
            corefp_session_t *sess = find_session(srv, req->session_id, SESSION_KD_EXCHANGE);
            if (!sess) {
                resp->status = COREFP_STATUS_NO_SESSION;
                return;
            }
            if (srv->fn_kd_destroy_exchange && sess->guest_ctx != 0u) {
                (void)corefp_x18_call1(srv->fn_kd_destroy_exchange, sess->guest_ctx);
            }
            memset(sess, 0, sizeof(*sess));
            resp->status = COREFP_STATUS_OK;
            return;
        }

        case COREFP_OP_KD_DESTROY_DECRYPT: {
            corefp_session_t *sess = find_session(srv, req->session_id, SESSION_KD_DECRYPT);
            if (!sess) {
                resp->status = COREFP_STATUS_NO_SESSION;
                return;
            }
            if (srv->fn_kd_destroy_decrypt && sess->guest_ctx != 0u) {
                (void)corefp_x18_call1(srv->fn_kd_destroy_decrypt, sess->guest_ctx);
            }
            memset(sess, 0, sizeof(*sess));
            resp->status = COREFP_STATUS_OK;
            return;
        }

        default:
            resp->status = COREFP_STATUS_UNSUPPORTED;
            return;
    }
}

int corefp_ipc_server_run(corefp_ipc_server_t *srv,
                          const char *socket_path,
                          uint32_t max_requests,
                          volatile int *stop_flag) {
    if (!srv || !socket_path || socket_path[0] == '\0') {
        return -1;
    }
    struct sockaddr_un addr;
    memset(&addr, 0, sizeof(addr));
    if (strlen(socket_path) >= sizeof(addr.sun_path)) {
        return -1;
    }

    int listen_fd = socket(AF_UNIX, SOCK_STREAM, 0);
    if (listen_fd < 0) {
        return -1;
    }
    (void)unlink(socket_path);
    addr.sun_family = AF_UNIX;
    strlcpy(addr.sun_path, socket_path, sizeof(addr.sun_path));

    if (bind(listen_fd, (struct sockaddr *)&addr, sizeof(addr)) != 0) {
        close(listen_fd);
        return -1;
    }
    (void)chmod(socket_path, srv->socket_mode ? srv->socket_mode : (mode_t)COREFP_DEFAULT_SOCKET_MODE);
    if (listen(listen_fd, 16) != 0) {
        close(listen_fd);
        (void)unlink(socket_path);
        return -1;
    }

    uint32_t handled = 0;
    while ((!stop_flag || *stop_flag == 0) && (max_requests == 0 || handled < max_requests)) {
        struct pollfd pfd;
        pfd.fd = listen_fd;
        pfd.events = POLLIN;
        pfd.revents = 0;
        int prc = poll(&pfd, 1, 200);
        if (prc < 0) {
            if (errno == EINTR) continue;
            break;
        }
        if (prc == 0) {
            continue;
        }
        int client_fd = accept(listen_fd, NULL, NULL);
        if (client_fd < 0) {
            if (errno == EINTR) continue;
            break;
        }
        int one = 1;
        (void)setsockopt(client_fd, SOL_SOCKET, SO_NOSIGPIPE, &one, sizeof(one));

        // Serve one or more framed requests on this connection until EOF or max_requests.
        while ((!stop_flag || *stop_flag == 0) && (max_requests == 0 || handled < max_requests)) {
            corefp_ipc_header_t req;
            uint8_t *req_payload = NULL;
            if (corefp_ipc_read_frame(client_fd, &req, &req_payload) != 0) {
                break;
            }
            corefp_ipc_header_t resp;
            uint8_t *resp_payload = NULL;
            handle_request(srv, &req, req_payload, &resp, &resp_payload);
            free(req_payload);
            int wrc = corefp_ipc_write_frame(client_fd, &resp, resp_payload);
            free(resp_payload);
            handled++;
            if (wrc != 0) {
                break;
            }
        }
        close(client_fd);
    }

    close(listen_fd);
    (void)unlink(socket_path);
    return 0;
}

int corefp_ipc_client_call(const char *socket_path,
                           uint16_t opcode,
                           uint32_t session_id,
                           const uint8_t *req_payload,
                           uint32_t req_len,
                           corefp_ipc_header_t *out_resp_hdr,
                           uint8_t **out_resp_payload) {
    if (!socket_path || !out_resp_hdr || !out_resp_payload) {
        return -1;
    }
    struct sockaddr_un addr;
    memset(&addr, 0, sizeof(addr));
    if (strlen(socket_path) >= sizeof(addr.sun_path)) {
        return -1;
    }
    int fd = socket(AF_UNIX, SOCK_STREAM, 0);
    if (fd < 0) {
        return -1;
    }
    int one = 1;
    (void)setsockopt(fd, SOL_SOCKET, SO_NOSIGPIPE, &one, sizeof(one));

    addr.sun_family = AF_UNIX;
    strlcpy(addr.sun_path, socket_path, sizeof(addr.sun_path));
    if (connect(fd, (struct sockaddr *)&addr, sizeof(addr)) != 0) {
        close(fd);
        return -1;
    }

    corefp_ipc_header_t req;
    memset(&req, 0, sizeof(req));
    req.magic = COREFP_IPC_MAGIC;
    req.version = COREFP_IPC_VERSION;
    req.opcode = opcode;
    req.session_id = session_id;
    req.payload_len = req_len;

    int rc = corefp_ipc_write_frame(fd, &req, req_payload);
    if (rc == 0) {
        rc = corefp_ipc_read_frame(fd, out_resp_hdr, out_resp_payload);
    }
    close(fd);
    return rc;
}
