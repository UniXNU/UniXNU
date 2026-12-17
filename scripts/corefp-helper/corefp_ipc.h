// SPDX-License-Identifier: BSD-2-Clause-Patent
// Framed Unix-domain socket IPC protocol and server/client for unixnu-corefp-helper.

#ifndef UNIXNU_COREFP_IPC_H
#define UNIXNU_COREFP_IPC_H

#include "elf_loader.h"

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define COREFP_IPC_MAGIC 0x43465031u /* "CFP1" */
#define COREFP_IPC_VERSION 1u
#define COREFP_IPC_MAX_PAYLOAD (4u * 1024u * 1024u)
#define COREFP_DEFAULT_SOCKET_PATH "/private/var/run/unixnu-corefp-helper.sock"
#define COREFP_DEFAULT_LIB_PATH "/private/var/ngpu/lib/corefp/libCoreFP.so"
#define COREFP_DEFAULT_SOCKET_MODE 0666u

typedef enum corefp_ipc_opcode {
    COREFP_OP_PING = 1,
    COREFP_OP_STATUS = 2,
    COREFP_OP_LOAD_LIB = 3,
    COREFP_OP_NAC_INIT = 4,
    COREFP_OP_NAC_KEY_EST = 5,
    COREFP_OP_NAC_SIGN = 6,
    COREFP_OP_FPS_SPC = 7,
    COREFP_OP_FPS_CKC = 8,
    COREFP_OP_SAP_INIT = 9,
    COREFP_OP_SAP_EXCHANGE = 10,
    COREFP_OP_SAP_SIGN = 11,
    COREFP_OP_SAP_TEARDOWN = 12,
    COREFP_OP_FPDI_VERSION = 13,
    COREFP_OP_ADI_STATUS = 14,
    COREFP_OP_SAP_PRIME = 15,
    COREFP_OP_SAP_PROCESS_RESPONSE = 16,
    COREFP_OP_ADI_PROV_START = 17,
    COREFP_OP_ADI_PROV_END = 18,
    COREFP_OP_ADI_OTP_REQUEST = 19,
    COREFP_OP_ADI_SYNC = 20,
    COREFP_OP_ADI_ERASE = 21,
    COREFP_OP_ADI_GET_ROUTING = 22,
    COREFP_OP_ADI_SET_ROUTING = 23,
    COREFP_OP_FPDI_CREATE = 24,
    COREFP_OP_FPDI_INIT = 25,
    COREFP_OP_FPDI_SETUP = 26,
    COREFP_OP_FPDI_SIGN = 27,
    COREFP_OP_FPDI_DESTROY = 28,
    COREFP_OP_KD_CAN_PROCESS_CKC = 29,
    COREFP_OP_KD_GEN_MOVIE_ID = 30,
    COREFP_OP_KD_GEN_SPC = 31,
    COREFP_OP_KD_PROCESS_CKC = 32,
    COREFP_OP_KD_DECRYPT_SAMPLE = 33,
    COREFP_OP_KD_DECRYPT_BATCH = 34,
    COREFP_OP_KD_DESTROY_MOVIE_ID = 35,
    COREFP_OP_KD_DESTROY_EXCHANGE = 36,
    COREFP_OP_KD_DESTROY_DECRYPT = 37,
} corefp_ipc_opcode_t;

typedef enum corefp_ipc_status {
    COREFP_STATUS_OK = 0,
    COREFP_STATUS_NOT_CONFIGURED = 1,
    COREFP_STATUS_INVALID_ARG = 2,
    COREFP_STATUS_UNSUPPORTED = 3,
    COREFP_STATUS_LOAD_FAILED = 4,
    COREFP_STATUS_CRYPTO_FAILED = 5,
    COREFP_STATUS_INTERNAL_ERROR = 6,
    COREFP_STATUS_NO_SESSION = 7,
} corefp_ipc_status_t;

typedef struct corefp_ipc_header {
    uint32_t magic;
    uint16_t version;
    uint16_t opcode;
    uint32_t status;
    uint32_t session_id;
    uint32_t payload_len;
    uint32_t reserved;
} corefp_ipc_header_t;

_Static_assert(sizeof(corefp_ipc_header_t) == 24, "corefp_ipc_header_t must be 24 bytes");

typedef struct corefp_ipc_server corefp_ipc_server_t;

// Create/destroy server state (without binding socket yet; allows direct unit tests too).
corefp_ipc_server_t *corefp_ipc_server_create(const char *adi_root);
void corefp_ipc_server_destroy(corefp_ipc_server_t *srv);

// Configure Unix socket permission bits (defaults to COREFP_DEFAULT_SOCKET_MODE = 0666 so
// non-root daemons such as identityservicesd, Music.app, and _fpsd can connect when the
// LaunchDaemon runs as root).
void corefp_ipc_server_set_socket_mode(corefp_ipc_server_t *srv, uint32_t mode);

// Override deterministic device identity seed (primarily for reproducible host tests).
void corefp_ipc_server_set_device_id(corefp_ipc_server_t *srv, const char *device_id);

// Attempt to load an AArch64 ELF library into the server.
// Returns COREFP_STATUS_OK, COREFP_STATUS_NOT_CONFIGURED (if absent), or COREFP_STATUS_LOAD_FAILED.
uint32_t corefp_ipc_server_load_lib(corefp_ipc_server_t *srv,
                                    const char *lib_path,
                                    char *err_buf,
                                    size_t err_buf_size);

// Bind Unix-domain socket and serve requests until *stop_flag != 0 or max_requests handled (0 = unlimited).
int corefp_ipc_server_run(corefp_ipc_server_t *srv,
                          const char *socket_path,
                          uint32_t max_requests,
                          volatile int *stop_flag);

// Low-level framed I/O helpers & blocking client round-trip over Unix socket.
int corefp_ipc_write_frame(int fd, const corefp_ipc_header_t *hdr, const uint8_t *payload);
int corefp_ipc_read_frame(int fd, corefp_ipc_header_t *out_hdr, uint8_t **out_payload);

int corefp_ipc_client_call(const char *socket_path,
                           uint16_t opcode,
                           uint32_t session_id,
                           const uint8_t *req_payload,
                           uint32_t req_len,
                           corefp_ipc_header_t *out_resp_hdr,
                           uint8_t **out_resp_payload);

#ifdef __cplusplus
}
#endif

#endif  // UNIXNU_COREFP_IPC_H
