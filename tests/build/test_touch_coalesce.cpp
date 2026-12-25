// SPDX-License-Identifier: BSD-2-Clause-Patent
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>

#include "TouchCoalesce.hpp"

static constexpr size_t kReportBytes = 62;
using Coalescer = TouchCoalesce<kReportBytes>;

static void makeReport(uint8_t (&r)[kReportBytes], unsigned n, const unsigned *ids,
                       const unsigned *state, const unsigned *x, const unsigned *y) {
    std::memset(r, 0, sizeof(r));
    r[0] = 0x1c;
    for (unsigned i = 0; i < n; ++i) {
        uint8_t *s = r + 1 + 6 * i;
        s[0] = static_cast<uint8_t>(state[i]);
        s[1] = static_cast<uint8_t>(ids[i]);
        s[2] = static_cast<uint8_t>(x[i]);
        s[3] = static_cast<uint8_t>(x[i] >> 8);
        s[4] = static_cast<uint8_t>(y[i]);
        s[5] = static_cast<uint8_t>(y[i] >> 8);
    }
    r[kReportBytes - 1] = static_cast<uint8_t>(n);
}

static void oneFinger(uint8_t (&r)[kReportBytes], unsigned x, unsigned y, unsigned state = 7) {
    const unsigned id = 1;
    makeReport(r, 1, &id, &state, &x, &y);
}

int main() {
    Coalescer::Stats stats{};
    const uint64_t ms = 1000000ull;

    {   // Touch down delivered immediately; jitter within deadband dropped.
        Coalescer c;
        uint8_t r[kReportBytes];
        oneFinger(r, 1000, 500);
        assert(c.offer(r, 0, 120, 1, &stats) == Coalescer::Deliver);
        assert(c.offer(r, 2 * ms, 120, 1, &stats) == Coalescer::Drop);
        oneFinger(r, 1001, 499);
        assert(c.offer(r, 4 * ms, 120, 1, &stats) == Coalescer::Drop);
        oneFinger(r, 1000, 500);
        assert(c.offer(r, 5 * ms, 120, 0, &stats) == Coalescer::Drop);
    }
    {   // Moves rate-limited to 120 Hz; newest held frame flushed when due.
        Coalescer c;
        uint8_t r[kReportBytes], out[kReportBytes];
        oneFinger(r, 100, 100);
        assert(c.offer(r, 0, 120, 1, &stats) == Coalescer::Deliver);
        oneFinger(r, 110, 100);
        assert(c.offer(r, 2 * ms, 120, 1, &stats) == Coalescer::Hold);
        oneFinger(r, 120, 100);
        assert(c.offer(r, 4 * ms, 120, 1, &stats) == Coalescer::Hold);
        assert(c.dueNs() == 1000000000ull / 120);
        assert(!c.flush(8 * ms, 120, out, &stats));
        assert(c.flush(9 * ms, 120, out, &stats) && out[3] == 120 && !c.dueNs());
        oneFinger(r, 130, 100);
        assert(c.offer(r, 10 * ms, 120, 1, &stats) == Coalescer::Hold);
        oneFinger(r, 140, 100);
        assert(c.offer(r, 18 * ms, 120, 1, &stats) == Coalescer::Deliver);
        oneFinger(r, 150, 100);
        assert(c.offer(r, 18 * ms + 1, 0, 1, &stats) == Coalescer::Deliver);
    }
    {   // Lift supersedes held move and is delivered immediately.
        Coalescer c;
        uint8_t r[kReportBytes];
        oneFinger(r, 100, 100);
        c.offer(r, 0, 120, 1, &stats);
        oneFinger(r, 140, 100);
        assert(c.offer(r, 1 * ms, 120, 1, &stats) == Coalescer::Hold);
        oneFinger(r, 140, 100, 4);
        assert(c.offer(r, 2 * ms, 120, 1, &stats) == Coalescer::Deliver && !c.dueNs());
    }
    {   // Second finger is a contact change; moving back inside deadband clears held frame.
        Coalescer c;
        uint8_t r[kReportBytes];
        oneFinger(r, 100, 100);
        c.offer(r, 0, 120, 2, &stats);
        const unsigned ids[2] = {1, 2}, st[2] = {7, 7}, x[2] = {100, 900}, y[2] = {100, 400};
        makeReport(r, 2, ids, st, x, y);
        assert(c.offer(r, 1 * ms, 120, 2, &stats) == Coalescer::Deliver);
        const unsigned x2[2] = {100, 910};
        makeReport(r, 2, ids, st, x2, y);
        assert(c.offer(r, 2 * ms, 120, 2, &stats) == Coalescer::Hold);
        makeReport(r, 2, ids, st, x, y);
        assert(c.offer(r, 3 * ms, 120, 2, &stats) == Coalescer::Drop && !c.dueNs());
        c.reset();
        assert(c.offer(r, 4 * ms, 120, 2, &stats) == Coalescer::Deliver);
    }
    {   // 464 Hz swipe capped at 120 Hz.
        Coalescer c;
        uint8_t r[kReportBytes], out[kReportBytes];
        unsigned delivered = 0;
        uint64_t last = 0;
        bool first = true;
        for (unsigned i = 0; i < 464; ++i) {
            const uint64_t now = i * (1000000000ull / 464);
            oneFinger(r, 100 + i * 3, 900);
            bool sent = c.offer(r, now, 120, 1, &stats) == Coalescer::Deliver ||
                        c.flush(now, 120, out, &stats);
            if (sent) {
                assert(first || now - last >= 1000000000ull / 120);
                first = false;
                last = now;
                ++delivered;
            }
        }
        assert(delivered >= 110 && delivered <= 121);
        std::printf("PASS 464 Hz swipe -> %u reports at 120 Hz cap\n", delivered);
    }

    assert(stats.frames && stats.delivered && stats.stillDropped &&
           stats.held && stats.flushed && stats.contactChanges);
    std::puts("PASS TouchCoalesce: all cases passed");
    return 0;
}
