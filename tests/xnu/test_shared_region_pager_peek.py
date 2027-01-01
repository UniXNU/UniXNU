#!/usr/bin/env python3
"""Run the 4 KiB shared region peek and its caller's result handling from the assembled XNU source in a host fixture.

Usage: python3 tests/xnu/test_shared_region_pager_peek.py --source TREE/.cache/xnu-work/osfmk/vm/vm_shared_region_pager.c
The fixture replaces vm_fault_page() with a stub that follows its lock and paging reference rules, not the code under test.
"""
import argparse
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

FIXTURE = r'''
#include <assert.h>
#include <mach/kern_return.h>
#include <mach/message.h>
#include <mach/vm_prot.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#undef PAGE_SIZE
#undef PAGE_SHIFT
#define PAGE_SIZE 4096
#define PAGE_SHIFT 12
#define OS_FALLTHROUGH __attribute__((fallthrough))
#define VM_PAGE_NULL ((vm_page_t)0)
#define VM_PAGE_OBJECT(p) ((p)->object)
#define VM_PAGE_GET_PHYS_PAGE(p) ((p)->phys)
#define VM_PAGE_FREE(p) ((p)->busy = false)
#define VM_PAGE_ON_SPECULATIVE_Q 1
#define panic(...) abort()

typedef struct vm_object { int locked, paging; bool code_signed; } *vm_object_t;
typedef struct vm_page { vm_object_t object; unsigned phys; bool busy, vmp_cs_tainted; int vmp_q_state; } *vm_page_t;
typedef struct { vm_object_t srp_backing_object; } *shared_region_pager_t;
struct vm_object_fault_info { int interruptible; };
typedef uint64_t vm_object_offset_t, pmap_paddr_t;
typedef enum { VM_FAULT_SUCCESS, VM_FAULT_RETRY, VM_FAULT_INTERRUPTED, VM_FAULT_MEMORY_SHORTAGE,
    VM_FAULT_MEMORY_ERROR, VM_FAULT_SUCCESS_NO_VM_PAGE, VM_FAULT_BUSY } vm_fault_return_t;

/* want: result of the peek; request: result of the data request, which counts a slide error only when it is KERN_MEMORY_ERROR */
static const struct { const char *name; vm_fault_return_t first; bool in_top, tainted, waited; kern_return_t want, request; } cases[] = {
    { "page read from the file",         VM_FAULT_SUCCESS,            false, false, false, KERN_SUCCESS, KERN_SUCCESS },
    { "page already in the top object",  VM_FAULT_SUCCESS,            true,  false, false, KERN_SUCCESS, KERN_SUCCESS },
    { "retry, then success",             VM_FAULT_RETRY,              false, false, false, KERN_SUCCESS, KERN_SUCCESS },
    { "memory short, then success",      VM_FAULT_MEMORY_SHORTAGE,    false, false, true,  KERN_SUCCESS, KERN_SUCCESS },
    { "interrupted read",                VM_FAULT_INTERRUPTED,        false, false, false, MACH_SEND_INTERRUPTED, MACH_SEND_INTERRUPTED },
    { "interrupted wait for memory",     VM_FAULT_MEMORY_SHORTAGE,    false, false, false, MACH_SEND_INTERRUPTED, MACH_SEND_INTERRUPTED },
    { "busy page, caller must not wait", VM_FAULT_BUSY,               false, false, false, KERN_ALREADY_WAITING, KERN_ALREADY_WAITING },
    { "I/O error",                       VM_FAULT_MEMORY_ERROR,       false, false, false, KERN_MEMORY_ERROR, KERN_MEMORY_ERROR },
    { "no VM page",                      VM_FAULT_SUCCESS_NO_VM_PAGE, false, false, false, KERN_MEMORY_ERROR, KERN_MEMORY_ERROR },
    { "bad signature",                   VM_FAULT_SUCCESS,            false, true,  false, KERN_CODESIGN_ERROR, KERN_MEMORY_ERROR },
}, *now;
static struct vm_object top = { .code_signed = true }, file = { .code_signed = true };
static struct vm_page page, placeholder;
static uint8_t ram[PAGE_SIZE];
static int faults;
static const bool panic_on_dyld_issue = false;
static uint64_t shared_region_pager_slid, shared_region_pager_slid_error;

static void vm_object_lock(vm_object_t o) { assert(!o->locked); o->locked = 1; }
static void vm_object_unlock(vm_object_t o) { assert(o->locked); o->locked = 0; }
static void vm_object_paging_begin(vm_object_t o) { assert(o->locked); o->paging++; }
static void vm_object_paging_end(vm_object_t o) { assert(o->locked && o->paging > 0); o->paging--; }
static void vm_page_grab_prime(void) {}
static void vm_page_lockspin_queues(void) {}
static void vm_page_unlock_queues(void) {}
static void vm_page_speculate(vm_page_t p, int new) { (void)new; p->vmp_q_state = VM_PAGE_ON_SPECULATIVE_Q; }
static void vm_page_wakeup_done(vm_object_t o, vm_page_t p) { assert(o->locked && p->object == o); p->busy = false; }
static bool vm_page_wait(int interruptible) { (void)interruptible; return now->waited; }
static uintptr_t phystokv(pmap_paddr_t a) { assert(a == 0); return (uintptr_t)ram; }
static void vm_page_validate_cs_mapped(vm_page_t p, int size, int off, const void *v) {
    (void)size; (void)off; (void)v; p->vmp_cs_tainted = now->tainted;
}
static vm_fault_return_t vm_fault_page(vm_object_t o, vm_object_offset_t off, vm_prot_t type, int resident, int lookup,
    vm_prot_t *prot, vm_page_t *result, vm_page_t *top_page, int *fault_type, kern_return_t *error, int no_zero_fill,
    struct vm_object_fault_info *info, void *ctx) {
    (void)type; (void)resident; (void)lookup; (void)prot; (void)fault_type; (void)error; (void)no_zero_fill; (void)info; (void)ctx;
    assert(o == &top && o->locked && o->paging == 1 && off == 0x5000);
    const vm_fault_return_t r = faults++ ? VM_FAULT_SUCCESS : now->first;
    if (r == VM_FAULT_SUCCESS_NO_VM_PAGE) return r;             /* lock and paging reference stay with the caller */
    if (r != VM_FAULT_SUCCESS || !now->in_top) vm_object_unlock(o);
    if (r != VM_FAULT_SUCCESS) { o->paging--; return r; }       /* both are consumed */
    if (!now->in_top) {                                         /* a busy placeholder keeps the reference on the top object */
        placeholder = (struct vm_page){ .object = o, .busy = true };
        vm_object_lock(&file); vm_object_paging_begin(&file);
    }
    page = (struct vm_page){ .object = now->in_top ? o : &file, .busy = true };
    *result = &page; *top_page = now->in_top ? VM_PAGE_NULL : &placeholder;
    return r;
}
'''
MAIN = r'''
int main(int argc, char **argv) {
    static uint8_t buffer[PAGE_SIZE], untouched[PAGE_SIZE];
    if (argc < 2) { for (size_t i = 0; i < sizeof(cases) / sizeof(*cases); i++) puts(cases[i].name); return 0; }
    now = &cases[atoi(argv[1])];
    memset(ram, 0x5a, sizeof(ram));
    struct vm_object_fault_info info = { 0 };
    struct { vm_object_t srp_backing_object; } pager = { &top };
    const kern_return_t kr = shared_region_pager_peek((shared_region_pager_t)&pager, 0x5000, buffer, &info);
    assert(!memcmp(buffer, kr == KERN_SUCCESS ? ram : untouched, PAGE_SIZE));
    assert(!top.locked && !file.locked && !top.paging && !file.paging && !page.busy && !placeholder.busy);
    const kern_return_t request = data_request_part(kr);
    printf("peek 0x%x, expected 0x%x; request 0x%x, expected 0x%x; %llu slide errors\n", kr, now->want, request, now->request,
        shared_region_pager_slid_error);
    return kr != now->want || request != now->request || shared_region_pager_slid_error != (request == KERN_MEMORY_ERROR) ||
        shared_region_pager_slid != (request == KERN_SUCCESS);
}
'''


def one(pattern: str, source: str) -> str:
    found = re.findall(pattern, source, re.M | re.S)
    if len(found) != 1:
        raise ValueError(f"Expected one match, found {len(found)}: {pattern}")
    return found[0]


class SharedRegionPeekTest(unittest.TestCase):
    source = None

    def test_results(self):
        if self.source is None:
            self.skipTest("Run this file with --source pointing to the patched vm_shared_region_pager.c")
        peek = one(r"^static kern_return_t\nshared_region_pager_peek\(.*?^}\n", self.source)
        # What the data request does with the result of a part, up to the end of its loop body.
        handling = one(r"^\t+kr = shared_region_pager_slide_part\([^;]*;\n(.*?^\t+continue;)", self.source)
        caller = ("static kern_return_t data_request_part(kern_return_t kr) {\n    kern_return_t retval = KERN_SUCCESS;\n"
                  "    for (int i = 0; i < 1; i++) {\n" + handling + "\n    }\n    goto done;\ndone:\n    return retval;\n}\n")
        with tempfile.TemporaryDirectory() as directory:
            program, binary = Path(directory, "peek.c"), Path(directory, "peek")
            program.write_text(FIXTURE + peek + caller + MAIN)
            subprocess.run(["clang", "-std=gnu11", "-O1", "-g", "-Wall", "-Wextra", "-Werror", "-fsanitize=address,undefined",
                            "-fno-sanitize-recover=all", str(program), "-o", str(binary)], check=True)
            for i, case in enumerate(subprocess.run([binary], check=True, capture_output=True, text=True).stdout.splitlines()):
                with self.subTest(case):
                    run = subprocess.run([binary, str(i)], capture_output=True, text=True)
                    self.assertEqual(run.returncode, 0, run.stdout + run.stderr[:600])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    options, arguments = parser.parse_known_args()
    SharedRegionPeekTest.source = options.source.read_text()
    unittest.main(argv=[sys.argv[0], *arguments])
