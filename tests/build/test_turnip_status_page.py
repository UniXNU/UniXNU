#!/usr/bin/env python3
"""Host ASan+UBSan qualification of M4.9 R2-1 Turnip RO shared status page seqlock & fast-path decision table + Method 19 wire parity."""
from pathlib import Path
import subprocess
import tempfile
import unittest


C_HARNESS = r'''
#include <assert.h>
#include <pthread.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include "NativeAdrenoABI.h"

typedef enum { VK_SUCCESS = 0, VK_TIMEOUT = 2, VK_ERROR_DEVICE_LOST = -4 } VkResult;

struct mock_world {
   const NativeAdrenoSharedStatus *status_page;
   uint32_t cached_fault_epoch;
   uint32_t cached_suspends;
   uint32_t status_epoch_valid;
   unsigned trap_calls;
   VkResult trap_result;
};

static bool dw_read_shared_status(const struct mock_world *dw, NativeAdrenoSharedStatus *out) {
   const NativeAdrenoSharedStatus *p = dw->status_page;
   if (!p || !out) return false;
   for (int i = 0; i < 4; ++i) {
      uint32_t s1 = __atomic_load_n(&p->seq, __ATOMIC_ACQUIRE);
      if (s1 & 1u) continue;
      out->flags           = __atomic_load_n(&p->flags, __ATOMIC_RELAXED);
      out->submitted       = __atomic_load_n(&p->submitted, __ATOMIC_RELAXED);
      out->global_retired  = __atomic_load_n(&p->global_retired, __ATOMIC_RELAXED);
      out->ring_retired[0] = __atomic_load_n(&p->ring_retired[0], __ATOMIC_RELAXED);
      out->ring_retired[1] = __atomic_load_n(&p->ring_retired[1], __ATOMIC_RELAXED);
      out->fault_epoch     = __atomic_load_n(&p->fault_epoch, __ATOMIC_RELAXED);
      out->suspends        = __atomic_load_n(&p->suspends, __ATOMIC_RELAXED);
      out->recovery_epoch  = __atomic_load_n(&p->recovery_epoch, __ATOMIC_RELAXED);
      __atomic_thread_fence(__ATOMIC_ACQUIRE);
      if (__atomic_load_n(&p->seq, __ATOMIC_RELAXED) == s1) return true;
   }
   return false;
}

static void publish_status(NativeAdrenoSharedStatus *p, uint32_t flags, uint32_t submitted,
                           uint32_t g_ret, uint32_t r0, uint32_t r1,
                           uint32_t fault_epoch, uint32_t suspends, uint32_t rec_epoch) {
   uint32_t s = __atomic_load_n(&p->seq, __ATOMIC_RELAXED);
   __atomic_store_n(&p->seq, s + 1u, __ATOMIC_RELAXED);
   __atomic_thread_fence(__ATOMIC_RELEASE);
   __atomic_store_n(&p->flags, flags, __ATOMIC_RELAXED);
   __atomic_store_n(&p->submitted, submitted, __ATOMIC_RELAXED);
   __atomic_store_n(&p->global_retired, g_ret, __ATOMIC_RELAXED);
   __atomic_store_n(&p->ring_retired[0], r0, __ATOMIC_RELAXED);
   __atomic_store_n(&p->ring_retired[1], r1, __ATOMIC_RELAXED);
   __atomic_store_n(&p->fault_epoch, fault_epoch, __ATOMIC_RELAXED);
   __atomic_store_n(&p->suspends, suspends, __ATOMIC_RELAXED);
   __atomic_store_n(&p->recovery_epoch, rec_epoch, __ATOMIC_RELAXED);
   __atomic_store_n(&p->seq, s + 2u, __ATOMIC_RELEASE);
}

static VkResult wait_fence_fast_or_trap(struct mock_world *dw, uint32_t fence, uint64_t slice) {
   if (fence != 0 && __atomic_load_n(&dw->status_epoch_valid, __ATOMIC_ACQUIRE)) {
      NativeAdrenoSharedStatus s = {};
      if (dw_read_shared_status(dw, &s) &&
          !(s.flags & NativeAdrenoStatusPoisoned) &&
          s.fault_epoch == __atomic_load_n(&dw->cached_fault_epoch, __ATOMIC_RELAXED) &&
          s.suspends == __atomic_load_n(&dw->cached_suspends, __ATOMIC_RELAXED) &&
          (int32_t)(s.submitted - fence) >= 0) {
         if ((int32_t)(s.global_retired - fence) >= 0)
            return VK_SUCCESS;
         if (slice == 0 && (s.flags & NativeAdrenoStatusIrqRetire)) {
            uint32_t max_ring_ret = s.ring_retired[0];
            if ((s.flags & NativeAdrenoStatusPreemption) &&
                (int32_t)(s.ring_retired[1] - max_ring_ret) > 0)
               max_ring_ret = s.ring_retired[1];
            if ((int32_t)(max_ring_ret - fence) < 0)
               return VK_TIMEOUT;
         }
      }
   }
   ++dw->trap_calls;
   return dw->trap_result;
}

static NativeAdrenoSharedStatus g_stress_page;
static volatile int g_stress_stop = 0;

static void *writer_thread(void *arg) {
   (void)arg;
   for (uint32_t v = 1; v <= 100000; ++v) {
      publish_status(&g_stress_page, NativeAdrenoStatusIrqRetire, v, v, v, v, v, v, v);
   }
   __atomic_store_n(&g_stress_stop, 1, __ATOMIC_RELEASE);
   return NULL;
}

int main(void) {
   assert(sizeof(NativeAdrenoSharedStatus) == 64);
   assert(sizeof(NativeAdrenoAbiSubmitAccessLegacy) == 16);
   assert(sizeof(NativeAdrenoAbiSubmitAccess) == 24);
   assert(sizeof(NativeAdrenoAbiSubmitManifest) == 4080);

   NativeAdrenoSharedStatus page = {};
   page.magic = NativeAdrenoStatusPageMagic;
   page.version = NativeAdrenoStatusPageVer;
   struct mock_world dw = { .status_page = &page, .cached_fault_epoch = 3, .cached_suspends = 1, .status_epoch_valid = 1, .trap_calls = 0, .trap_result = VK_SUCCESS };

   // Dual-ring inversion decision table (spec 1.4 case 2)
   publish_status(&page, NativeAdrenoStatusIrqRetire | NativeAdrenoStatusPreemption, 102, 99, 99, 101, 3, 1, 1);
   assert(wait_fence_fast_or_trap(&dw, 99, 0) == VK_SUCCESS && dw.trap_calls == 0);
   assert(wait_fence_fast_or_trap(&dw, 99, 100000) == VK_SUCCESS && dw.trap_calls == 0);
   dw.trap_result = VK_TIMEOUT;
   assert(wait_fence_fast_or_trap(&dw, 100, 0) == VK_TIMEOUT && dw.trap_calls == 1);
   dw.trap_result = VK_SUCCESS;
   assert(wait_fence_fast_or_trap(&dw, 101, 0) == VK_SUCCESS && dw.trap_calls == 2);
   assert(wait_fence_fast_or_trap(&dw, 102, 0) == VK_TIMEOUT && dw.trap_calls == 2);
   dw.trap_result = VK_SUCCESS;
   assert(wait_fence_fast_or_trap(&dw, 102, 5000) == VK_SUCCESS && dw.trap_calls == 3);
   assert(wait_fence_fast_or_trap(&dw, 103, 0) == VK_SUCCESS && dw.trap_calls == 4);
   assert(wait_fence_fast_or_trap(&dw, 0, 0) == VK_SUCCESS && dw.trap_calls == 5);

   // IrqRetire == 0: done fence still 0-trap, in-flight slice==0 MUST trap (zero livelock)
   publish_status(&page, NativeAdrenoStatusPreemption, 102, 99, 99, 101, 3, 1, 1);
   assert(wait_fence_fast_or_trap(&dw, 99, 0) == VK_SUCCESS && dw.trap_calls == 5);
   dw.trap_result = VK_TIMEOUT;
   assert(wait_fence_fast_or_trap(&dw, 102, 0) == VK_TIMEOUT && dw.trap_calls == 6);

   // Poisoned / fault_epoch / suspends mismatch: MUST trap even for retired fence
   publish_status(&page, NativeAdrenoStatusPoisoned, 102, 102, 102, 102, 3, 1, 1);
   dw.trap_result = VK_ERROR_DEVICE_LOST;
   assert(wait_fence_fast_or_trap(&dw, 99, 0) == VK_ERROR_DEVICE_LOST && dw.trap_calls == 7);
   publish_status(&page, NativeAdrenoStatusIrqRetire, 102, 102, 102, 102, 4, 1, 2);
   dw.trap_result = VK_SUCCESS;
   assert(wait_fence_fast_or_trap(&dw, 99, 0) == VK_SUCCESS && dw.trap_calls == 8);
   publish_status(&page, NativeAdrenoStatusIrqRetire, 102, 102, 102, 102, 3, 2, 2);
   assert(wait_fence_fast_or_trap(&dw, 99, 0) == VK_SUCCESS && dw.trap_calls == 9);

   // 32-bit wraparound
   publish_status(&page, NativeAdrenoStatusIrqRetire, 2u, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 3, 1, 1);
   assert(wait_fence_fast_or_trap(&dw, 0xFFFFFFFEu, 0) == VK_SUCCESS && dw.trap_calls == 9);
   assert(wait_fence_fast_or_trap(&dw, 0xFFFFFFFFu, 0) == VK_SUCCESS && dw.trap_calls == 9);
   assert(wait_fence_fast_or_trap(&dw, 1u, 0) == VK_TIMEOUT && dw.trap_calls == 9);
   assert(wait_fence_fast_or_trap(&dw, 2u, 0) == VK_TIMEOUT && dw.trap_calls == 9);

   // Concurrent seqlock writer/reader stress test: ZERO torn snapshots
   g_stress_page.magic = NativeAdrenoStatusPageMagic;
   g_stress_page.version = NativeAdrenoStatusPageVer;
   publish_status(&g_stress_page, NativeAdrenoStatusIrqRetire, 0, 0, 0, 0, 0, 0, 0);
   struct mock_world sdw = { .status_page = &g_stress_page };
   pthread_t th;
   assert(pthread_create(&th, NULL, writer_thread, NULL) == 0);
   unsigned reads = 0;
   while (!__atomic_load_n(&g_stress_stop, __ATOMIC_ACQUIRE)) {
      NativeAdrenoSharedStatus snap = {};
      if (dw_read_shared_status(&sdw, &snap)) {
         assert(snap.submitted == snap.global_retired);
         assert(snap.submitted == snap.ring_retired[0]);
         assert(snap.submitted == snap.ring_retired[1]);
         assert(snap.submitted == snap.fault_epoch);
         assert(snap.submitted == snap.suspends);
         assert(snap.submitted == snap.recovery_epoch);
         ++reads;
      }
   }
   pthread_join(th, NULL);
   assert(reads > 0);
   printf("PASS: M4.9 R2-1 Turnip status page (dual-ring inversion, IRQ/poison/epoch fallback, 32-bit wrap, %u zero-tear seqlock reads)\n", reads);
   return 0;
}
'''


class TurnipStatusPageTest(unittest.TestCase):
    def test_status_page_seqlock_and_fastpath(self):
        root = Path(__file__).resolve().parents[2]
        abi_dir = root / 'drivers/Adreno740'
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / 'test_status_page.cpp'
            exe = Path(td) / 'test_status_page'
            src.write_text(C_HARNESS)
            subprocess.run([
                '/usr/bin/clang++', '-std=c++20', '-Wall', '-Wextra', '-Werror',
                '-fsanitize=address,undefined', '-fno-sanitize-recover=all',
                '-I', str(abi_dir), str(src), '-o', str(exe), '-lpthread',
            ], check=True)
            res = subprocess.run([str(exe)], check=True, capture_output=True, text=True)
            self.assertIn('PASS: M4.9 R2-1 Turnip status page', res.stdout)


if __name__ == '__main__':
    unittest.main()
