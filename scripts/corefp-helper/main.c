// SPDX-License-Identifier: BSD-2-Clause-Patent
// Pure-arm64 (non-arm64e) Unix-domain socket daemon hosting user-provided AArch64 ELF CoreFP.

#include "bionic_shim.h"
#include "corefp_ipc.h"

#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static volatile int g_stop_requested = 0;

static void handle_signal(int sig) {
    (void)sig;
    g_stop_requested = 1;
}

static void print_usage(const char *prog) {
    fprintf(stderr,
            "Usage: %s [--socket PATH] [--socket-mode OCTAL] [--lib PATH] [--adi-root PATH] "
            "[--device-id ID] [--max-requests N]\n",
            prog ? prog : "unixnu-corefp-helper");
}

int main(int argc, char **argv) {
    const char *socket_path = COREFP_DEFAULT_SOCKET_PATH;
    const char *lib_path = NULL;
    const char *adi_root = NULL;
    const char *device_id = NULL;
    uint32_t socket_mode = COREFP_DEFAULT_SOCKET_MODE;
    uint32_t max_requests = 0;

    for (int i = 1; i < argc; ++i) {
        if (strcmp(argv[i], "--socket") == 0 && i + 1 < argc) {
            socket_path = argv[++i];
        } else if (strcmp(argv[i], "--socket-mode") == 0 && i + 1 < argc) {
            char *end = NULL;
            unsigned long mode = strtoul(argv[++i], &end, 8);
            if (!end || *end != '\0' || mode == 0 || mode > 0777ul) {
                fprintf(stderr, "invalid --socket-mode (expected octal 0001..0777)\n");
                return 2;
            }
            socket_mode = (uint32_t)mode;
        } else if (strcmp(argv[i], "--lib") == 0 && i + 1 < argc) {
            lib_path = argv[++i];
        } else if (strcmp(argv[i], "--adi-root") == 0 && i + 1 < argc) {
            adi_root = argv[++i];
        } else if (strcmp(argv[i], "--device-id") == 0 && i + 1 < argc) {
            device_id = argv[++i];
        } else if (strcmp(argv[i], "--max-requests") == 0 && i + 1 < argc) {
            unsigned long v = strtoul(argv[++i], NULL, 10);
            max_requests = (uint32_t)v;
        } else if (strcmp(argv[i], "--help") == 0 || strcmp(argv[i], "-h") == 0) {
            print_usage(argv[0]);
            return 0;
        } else {
            fprintf(stderr, "unknown or incomplete argument: %s\n", argv[i]);
            print_usage(argv[0]);
            return 2;
        }
    }

    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_handler = handle_signal;
    sigemptyset(&sa.sa_mask);
    (void)sigaction(SIGINT, &sa, NULL);
    (void)sigaction(SIGTERM, &sa, NULL);
    (void)signal(SIGPIPE, SIG_IGN);

    corefp_ipc_server_t *srv = corefp_ipc_server_create(adi_root);
    if (!srv) {
        fprintf(stderr, "unixnu-corefp-helper: failed to initialize server\n");
        return 1;
    }
    corefp_ipc_server_set_socket_mode(srv, socket_mode);
    if (device_id && device_id[0] != '\0') {
        corefp_ipc_server_set_device_id(srv, device_id);
    }

    // Attempt initial library load; absence is non-fatal (not_configured).
    // If --lib was omitted, probe persistent Data storage first, then the read-only runtime addon.
    const char *candidates[3] = {NULL, NULL, NULL};
    size_t candidate_count = 0;
    if (lib_path && lib_path[0] != '\0') {
        candidates[candidate_count++] = lib_path;
    } else {
        candidates[candidate_count++] = "/private/var/db/unixnu-corefp/lib/libCoreFP.so";
        candidates[candidate_count++] = COREFP_DEFAULT_LIB_PATH;
    }
    bool loaded = false;
    for (size_t i = 0; i < candidate_count; ++i) {
        char err[256] = {0};
        uint32_t st = corefp_ipc_server_load_lib(srv, candidates[i], err, sizeof(err));
        if (st == COREFP_STATUS_OK) {
            loaded = true;
            break;
        }
        if (st != COREFP_STATUS_NOT_CONFIGURED) {
            fprintf(stderr, "unixnu-corefp-helper: failed to load %s: %s\n", candidates[i], err);
        }
    }
    if (!loaded) {
        fprintf(stderr, "unixnu-corefp-helper: libCoreFP.so absent; running in not_configured state\n");
    }

    int rc = corefp_ipc_server_run(srv, socket_path, max_requests, &g_stop_requested);
    corefp_ipc_server_destroy(srv);
    return rc == 0 ? 0 : 1;
}
