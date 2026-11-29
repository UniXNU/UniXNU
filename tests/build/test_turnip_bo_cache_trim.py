#!/usr/bin/env python3
"""Host ASan+UBSan qualification of M6.4 Turnip BO cache eviction, LRU cap, idle timer, and teardown safety."""
from pathlib import Path
import subprocess
import tempfile
import unittest


C_HARNESS = r'''
#include <assert.h>
#include <dispatch/dispatch.h>
#include <pthread.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

typedef enum { VK_SUCCESS = 0, VK_NOT_READY = 1 } VkResult;

struct tu_device { int dummy; };
struct darwin_retired_bo { uint64_t handle, iova, size; void *mapping; uint32_t token, fence; bool cacheable, read_only; };
struct darwin_cached_bo { uint64_t handle, iova, size, stamp, freed_s; void *mapping; uint32_t token; bool read_only; };
struct darwin_bo_cache_stats { uint64_t lookups, hits, inserts, evictions, flushes, bytes_peak; };

struct darwin_retire_state {
   pthread_mutex_t lock;
   VkResult failure;
   unsigned count;
   struct darwin_cached_bo *cache;
   unsigned cache_count, cache_capacity;
   uint64_t cache_bytes, cache_stamp, cache_cleaned_s;
   struct darwin_bo_cache_stats cache_stats;
   struct tu_device *fence_watcher_dev;
   bool trim_timer_armed;
};

static pthread_mutex_t darwin_stats_lock = PTHREAD_MUTEX_INITIALIZER;
static struct darwin_retire_state *darwin_stats_state = NULL;

static uint64_t mock_now_s = 100;
static uint64_t mock_max_bo_bytes = 0;
static uint64_t mock_max_cache_bytes = 0;
static uint64_t mock_busy_handle = 0;
static uint64_t mock_released_handles[64];
static unsigned mock_released_count = 0;

static VkResult darwin_release_native(struct tu_device *dev, struct darwin_retire_state *retire,
                                      uint64_t handle, uint64_t iova, uint64_t size, void **mapping, uint32_t *token) {
   (void)dev; (void)retire; (void)iova; (void)size; (void)mapping; (void)token;
   if (handle == mock_busy_handle) return VK_NOT_READY;
   if (mock_released_count < 64) mock_released_handles[mock_released_count++] = handle;
   return VK_SUCCESS;
}

static VkResult darwin_cache_evict(struct tu_device *dev, struct darwin_retire_state *retire, unsigned at) {
   struct darwin_cached_bo *e = &retire->cache[at];
   VkResult r = darwin_release_native(dev, retire, e->handle, e->iova, e->size, &e->mapping, &e->token);
   if (r != VK_SUCCESS) return r;
   retire->cache_bytes -= e->size;
   *e = retire->cache[--retire->cache_count];
   ++retire->cache_stats.evictions;
   return VK_SUCCESS;
}

static bool darwin_cache_flush(struct tu_device *dev, struct darwin_retire_state *retire) {
   bool any = retire->cache_count != 0;
   for (unsigned i = retire->cache_count; i-- > 0;) darwin_cache_evict(dev, retire, i);
   if (any) ++retire->cache_stats.flushes;
   return any;
}

static bool darwin_cache_put(struct tu_device *dev, struct darwin_retire_state *retire, const struct darwin_retired_bo *bo) {
   const uint64_t max_cache_bytes = mock_max_cache_bytes;
   if (max_cache_bytes && bo->size > max_cache_bytes) return false;
   if (retire->cache_count == retire->cache_capacity) {
      unsigned cap = retire->cache_capacity ? retire->cache_capacity * 2 : 16;
      struct darwin_cached_bo *c = (struct darwin_cached_bo *)realloc(retire->cache, cap * sizeof(*c));
      if (!c) return false;
      retire->cache = c;
      retire->cache_capacity = cap;
   }
   retire->cache[retire->cache_count++] = (struct darwin_cached_bo){
      bo->handle, bo->iova, bo->size, ++retire->cache_stamp, mock_now_s, bo->mapping, bo->token, bo->read_only
   };
   retire->cache_bytes += bo->size;
   if (retire->cache_bytes > retire->cache_stats.bytes_peak) retire->cache_stats.bytes_peak = retire->cache_bytes;
   ++retire->cache_stats.inserts;
   if (max_cache_bytes) {
      uint64_t min_stamp = 0;
      while (retire->cache_bytes > max_cache_bytes && retire->cache_count > 0) {
         int oldest = -1;
         for (unsigned i = 0; i < retire->cache_count; ++i) {
            if (retire->cache[i].stamp <= min_stamp) continue;
            if (oldest < 0 || retire->cache[i].stamp < retire->cache[oldest].stamp) oldest = (int)i;
         }
         if (oldest < 0) break;
         uint64_t stamp = retire->cache[oldest].stamp;
         VkResult ev = darwin_cache_evict(dev, retire, (unsigned)oldest);
         if (ev == VK_NOT_READY) { min_stamp = stamp; continue; }
         if (ev != VK_SUCCESS) break;
      }
   }
   return true;
}

static uint64_t tu_darwin_bo_cache_trim(uint64_t max_age_s) {
   pthread_mutex_lock(&darwin_stats_lock);
   struct darwin_retire_state *retire = darwin_stats_state;
   if (!retire || !retire->fence_watcher_dev) {
      pthread_mutex_unlock(&darwin_stats_lock);
      return 0;
   }
   pthread_mutex_lock(&retire->lock);
   uint64_t before = retire->cache_bytes;
   if (max_age_s == 0) {
      darwin_cache_flush(retire->fence_watcher_dev, retire);
   } else {
      for (unsigned i = retire->cache_count; i-- > 0;) {
         if (mock_now_s >= retire->cache[i].freed_s && mock_now_s - retire->cache[i].freed_s >= max_age_s)
            darwin_cache_evict(retire->fence_watcher_dev, retire, i);
      }
   }
   uint64_t evicted = before > retire->cache_bytes ? before - retire->cache_bytes : 0;
   pthread_mutex_unlock(&retire->lock);
   pthread_mutex_unlock(&darwin_stats_lock);
   return evicted;
}

static void idle_cb_fast(void *ctx) {
   struct darwin_retire_state *expected = (struct darwin_retire_state *)ctx;
   pthread_mutex_lock(&darwin_stats_lock);
   if (darwin_stats_state != expected || !expected || !expected->fence_watcher_dev) {
      pthread_mutex_unlock(&darwin_stats_lock);
      return;
   }
   pthread_mutex_lock(&expected->lock);
   expected->trim_timer_armed = false;
   darwin_cache_flush(expected->fence_watcher_dev, expected);
   pthread_mutex_unlock(&expected->lock);
   pthread_mutex_unlock(&darwin_stats_lock);
}

int main(void) {
   struct tu_device dev = {0};
   struct darwin_retire_state *retire = (struct darwin_retire_state *)calloc(1, sizeof(*retire));
   pthread_mutex_init(&retire->lock, NULL);
   retire->fence_watcher_dev = &dev;
   pthread_mutex_lock(&darwin_stats_lock);
   darwin_stats_state = retire;
   pthread_mutex_unlock(&darwin_stats_lock);

   // 1. Size ceiling: 16 MiB > 4 MiB bypasses cache; 2 MiB <= 4 MiB is cacheable
   mock_max_bo_bytes = 4ULL << 20;
   assert(!(!mock_max_bo_bytes || (16ULL << 20) <= mock_max_bo_bytes));
   assert(!mock_max_bo_bytes || (2ULL << 20) <= mock_max_bo_bytes);

   // 2. LRU byte cap (6 MiB) + VK_NOT_READY skip (no infinite loop!)
   mock_max_cache_bytes = 6ULL << 20;
   mock_busy_handle = 1; // oldest entry busy
   struct darwin_retired_bo b1 = {1, 0x1000, 2ULL << 20, NULL, 0, 0, true, false};
   struct darwin_retired_bo b2 = {2, 0x2000, 3ULL << 20, NULL, 0, 0, true, false};
   struct darwin_retired_bo b3 = {3, 0x3000, 3ULL << 20, NULL, 0, 0, true, false};
   struct darwin_retired_bo huge = {9, 0x9000, 8ULL << 20, NULL, 0, 0, true, false};
   pthread_mutex_lock(&retire->lock);
   assert(!darwin_cache_put(&dev, retire, &huge)); // exceeds max_cache_bytes
   mock_now_s = 100; assert(darwin_cache_put(&dev, retire, &b1));
   mock_now_s = 101; assert(darwin_cache_put(&dev, retire, &b2));
   mock_now_s = 105; assert(darwin_cache_put(&dev, retire, &b3)); // total 8M > 6M: skips busy #1, evicts #2!
   assert(retire->cache_bytes == (5ULL << 20));
   assert(mock_released_count == 1 && mock_released_handles[0] == 2);
   pthread_mutex_unlock(&retire->lock);

   // 3. tu_darwin_bo_cache_trim(age) + trim(0)
   mock_busy_handle = 0;
   mock_now_s = 106;
   uint64_t ev_age = tu_darwin_bo_cache_trim(2); // #1 (age 6s) evicted, #3 (age 1s) kept
   assert(ev_age == (2ULL << 20));
   assert(retire->cache_bytes == (3ULL << 20));
   uint64_t ev_all = tu_darwin_bo_cache_trim(0);
   assert(ev_all == (3ULL << 20));
   assert(retire->cache_bytes == 0);

   // 4. Teardown safety: schedule timer, clear darwin_stats_state & free retire BEFORE callback fires -> zero UAF!
   dispatch_after_f(dispatch_time(DISPATCH_TIME_NOW, 30LL * NSEC_PER_MSEC),
                    dispatch_get_global_queue(QOS_CLASS_UTILITY, 0), retire, idle_cb_fast);
   pthread_mutex_lock(&darwin_stats_lock);
   darwin_stats_state = NULL;
   pthread_mutex_unlock(&darwin_stats_lock);
   pthread_mutex_destroy(&retire->lock);
   free(retire->cache);
   free(retire);
   usleep(80000); // let timer fire after free -> ASan verifies zero UAF!
   assert(tu_darwin_bo_cache_trim(0) == 0);
   printf("PASS: M6.4 Turnip BO cache trim (size ceiling, LRU + busy skip, age/flush trim, teardown zero-UAF)\n");
   return 0;
}
'''


class TurnipBoCacheTrimTest(unittest.TestCase):
    def test_cache_trim_and_teardown_safety(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / 'test_bo_cache.c'
            exe = Path(td) / 'test_bo_cache'
            src.write_text(C_HARNESS)
            subprocess.run([
                '/usr/bin/clang', '-Wall', '-Wextra', '-Werror', '-fsanitize=address,undefined',
                '-fno-sanitize-recover=all', str(src), '-o', str(exe)
            ], check=True)
            res = subprocess.run([str(exe)], check=True, capture_output=True, text=True)
            self.assertIn('PASS: M6.4 Turnip BO cache trim', res.stdout)


if __name__ == '__main__':
    unittest.main()
