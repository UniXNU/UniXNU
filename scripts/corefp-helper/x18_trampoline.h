// SPDX-License-Identifier: BSD-2-Clause-Patent
// Pure-arm64 Darwin <-> Linux AArch64 x18 register preservation trampolines.
//
// Darwin reserves x18 as a platform register; Linux/Android AArch64 treats x18
// as a caller-saved scratch register. Every entry into foreign ELF code saves
// Darwin's x18 (and records it in a per-thread table keyed by tpidrro_el0), and
// every callback from foreign ELF code into a Darwin Bionic shim restores the
// thread's Darwin x18 in pure assembly before executing any Darwin C code.

#ifndef UNIXNU_COREFP_X18_TRAMPOLINE_H
#define UNIXNU_COREFP_X18_TRAMPOLINE_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define COREFP_X18_MAX_SLOTS 64u

// Fixed-layout per-thread slot read directly from assembly in x18_trampoline.S.
// Offsets MUST remain: tid=0, darwin_x18=8, depth=16, reserved=24 (size=32).
typedef struct corefp_x18_slot {
    uint64_t tid;
    uint64_t darwin_x18;
    uint64_t depth;
    uint64_t reserved;
} corefp_x18_slot_t;

_Static_assert(sizeof(corefp_x18_slot_t) == 32, "corefp_x18_slot_t must be 32 bytes");
_Static_assert(offsetof(corefp_x18_slot_t, tid) == 0, "tid offset mismatch");
_Static_assert(offsetof(corefp_x18_slot_t, darwin_x18) == 8, "darwin_x18 offset mismatch");
_Static_assert(offsetof(corefp_x18_slot_t, depth) == 16, "depth offset mismatch");

extern corefp_x18_slot_t g_corefp_x18_slots[COREFP_X18_MAX_SLOTS];

// Register/unregister the current thread's Darwin x18 around guest execution.
// Called by x18_trampoline.S while Darwin's x18 is valid.
void corefp_x18_slot_push(uint64_t darwin_x18);
void corefp_x18_slot_pop(void);

// Captures Linux AAPCS64 register state on entry to variadic Bionic shims
// (snprintf, __android_log_print, etc.), where Linux passes variadic arguments
// in x0..x7 / d0..d7 first while Darwin passes variadic arguments on the stack.
typedef struct corefp_aapcs64_va_frame {
    uint64_t x[8];
    double d[8];
    const uint64_t *stack_args;
} corefp_aapcs64_va_frame_t;

_Static_assert(offsetof(corefp_aapcs64_va_frame_t, x) == 0, "x offset mismatch");
_Static_assert(offsetof(corefp_aapcs64_va_frame_t, d) == 64, "d offset mismatch");
_Static_assert(offsetof(corefp_aapcs64_va_frame_t, stack_args) == 128, "stack_args offset mismatch");

// Core Host (Darwin) -> Guest (Linux AArch64 ELF) call trampoline.
uint64_t corefp_x18_call8(void *fn,
                          uint64_t a0,
                          uint64_t a1,
                          uint64_t a2,
                          uint64_t a3,
                          uint64_t a4,
                          uint64_t a5,
                          uint64_t a6,
                          uint64_t a7);

// Test helper: temporarily sets x18 = sentinel_x18, calls corefp_x18_call8(fn, a0, a1, ...),
// captures x18 immediately after return into *out_x18_after, and restores original x18.
uint64_t corefp_x18_call_with_sentinel(void *fn,
                                       uint64_t a0,
                                       uint64_t a1,
                                       uint64_t sentinel_x18,
                                       uint64_t *out_x18_after);

// Reads the hardware x18 register directly (used by tests to verify callback restoration).
uint64_t corefp_x18_read_current(void);

static inline uint64_t corefp_x18_call0(void *fn) {
    return corefp_x18_call8(fn, 0, 0, 0, 0, 0, 0, 0, 0);
}

static inline uint64_t corefp_x18_call1(void *fn, uint64_t a0) {
    return corefp_x18_call8(fn, a0, 0, 0, 0, 0, 0, 0, 0);
}

static inline uint64_t corefp_x18_call2(void *fn, uint64_t a0, uint64_t a1) {
    return corefp_x18_call8(fn, a0, a1, 0, 0, 0, 0, 0, 0);
}

static inline uint64_t corefp_x18_call3(void *fn, uint64_t a0, uint64_t a1, uint64_t a2) {
    return corefp_x18_call8(fn, a0, a1, a2, 0, 0, 0, 0, 0);
}

static inline uint64_t corefp_x18_call4(void *fn, uint64_t a0, uint64_t a1, uint64_t a2, uint64_t a3) {
    return corefp_x18_call8(fn, a0, a1, a2, a3, 0, 0, 0, 0);
}

static inline uint64_t corefp_x18_call5(void *fn,
                                        uint64_t a0,
                                        uint64_t a1,
                                        uint64_t a2,
                                        uint64_t a3,
                                        uint64_t a4) {
    return corefp_x18_call8(fn, a0, a1, a2, a3, a4, 0, 0, 0);
}

static inline uint64_t corefp_x18_call6(void *fn,
                                        uint64_t a0,
                                        uint64_t a1,
                                        uint64_t a2,
                                        uint64_t a3,
                                        uint64_t a4,
                                        uint64_t a5) {
    return corefp_x18_call8(fn, a0, a1, a2, a3, a4, a5, 0, 0);
}

static inline uint64_t corefp_x18_call7(void *fn,
                                        uint64_t a0,
                                        uint64_t a1,
                                        uint64_t a2,
                                        uint64_t a3,
                                        uint64_t a4,
                                        uint64_t a5,
                                        uint64_t a6) {
    return corefp_x18_call8(fn, a0, a1, a2, a3, a4, a5, a6, 0);
}

#ifdef __cplusplus
}
#endif

#endif  // UNIXNU_COREFP_X18_TRAMPOLINE_H
