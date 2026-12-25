// SPDX-License-Identifier: BSD-2-Clause-Patent
// Generic HID digitizer report coalescing filter.
//
// High-rate touch controllers (e.g. 240-480 Hz) can starve compositors that run
// gesture recognition and rendering on a single thread. This filter:
//   1. Delivers contact-set changes (down, lift, ID/state change) immediately.
//   2. Drops stationary jitter within `deadband` coordinate units of the last
//      delivered report.
//   3. Rate-limits pure movement reports to `rateHz` (0 = unlimited), retaining
//      only the newest held frame until the interval elapses.
#pragma once

#include <stddef.h>
#include <stdint.h>

template <size_t ReportBytes, size_t SlotOffset = 1, size_t SlotStride = 6,
          size_t CountOffset = ReportBytes - 1>
struct TouchCoalesce {
    static_assert(ReportBytes > CountOffset, "CountOffset out of range");
    static_assert(SlotStride >= 6, "SlotStride must hold flags, id, x(u16), y(u16)");

    enum Action { Drop, Deliver, Hold };

    struct Stats {
        uint64_t frames;
        uint64_t delivered;
        uint64_t stillDropped;
        uint64_t held;
        uint64_t flushed;
        uint64_t contactChanges;
    };

    uint8_t sent[ReportBytes] = {};
    uint8_t held[ReportBytes] = {};
    bool haveSent = false;
    bool haveHeld = false;
    uint64_t lastNs = 0;
    uint64_t holdNs = 0;

    static void bump(volatile uint64_t *slot) {
        if (slot) {
            __atomic_add_fetch(slot, 1ull, __ATOMIC_RELAXED);
        }
    }

    static bool sameContacts(const uint8_t *a, const uint8_t *b) {
        const uint8_t count = a[CountOffset];
        if (count != b[CountOffset]) {
            return false;
        }
        if (SlotOffset + size_t(count) * SlotStride > ReportBytes) {
            return false;
        }
        for (size_t i = 0; i < count; ++i) {
            const size_t at = SlotOffset + i * SlotStride;
            if (a[at] != b[at] || a[at + 1] != b[at + 1]) {
                return false;
            }
        }
        return true;
    }

    static unsigned maxDistance(const uint8_t *a, const uint8_t *b) {
        const uint8_t count = a[CountOffset];
        unsigned most = 0;
        for (size_t i = 0; i < count; ++i) {
            for (size_t axis = 0; axis < 2; ++axis) {
                const size_t at = SlotOffset + 2 + i * SlotStride + 2 * axis;
                const unsigned u = unsigned(a[at]) | (unsigned(a[at + 1]) << 8);
                const unsigned v = unsigned(b[at]) | (unsigned(b[at + 1]) << 8);
                const unsigned d = u > v ? u - v : v - u;
                if (d > most) {
                    most = d;
                }
            }
        }
        return most;
    }

    static uint64_t intervalNs(unsigned rateHz) {
        return rateHz ? 1000000000ull / rateHz : 0;
    }

    void remember(const uint8_t *report, uint64_t nowNs, Stats *stats) {
        for (size_t i = 0; i < ReportBytes; ++i) {
            sent[i] = report[i];
        }
        haveSent = true;
        haveHeld = false;
        lastNs = nowNs;
        if (stats) {
            bump(&stats->delivered);
        }
    }

    void reset() {
        haveSent = false;
        haveHeld = false;
    }

    Action offer(const uint8_t *report, uint64_t nowNs, unsigned rateHz,
                 unsigned deadband, Stats *stats = nullptr) {
        if (stats) {
            bump(&stats->frames);
        }
        if (!haveSent || !sameContacts(report, sent)) {
            if (stats) {
                bump(&stats->contactChanges);
            }
            remember(report, nowNs, stats);
            return Deliver;
        }
        if (maxDistance(report, sent) <= deadband) {
            haveHeld = false;
            if (stats) {
                bump(&stats->stillDropped);
            }
            return Drop;
        }
        const uint64_t step = intervalNs(rateHz);
        if (!step || nowNs - lastNs >= step) {
            remember(report, nowNs, stats);
            return Deliver;
        }
        for (size_t i = 0; i < ReportBytes; ++i) {
            held[i] = report[i];
        }
        haveHeld = true;
        holdNs = lastNs + step;
        if (stats) {
            bump(&stats->held);
        }
        return Hold;
    }

    // Deliver the newest held movement frame once its interval elapses, even if
    // the controller stops sending reports.
    bool flush(uint64_t nowNs, unsigned rateHz, uint8_t (&out)[ReportBytes],
               Stats *stats = nullptr) {
        const uint64_t step = intervalNs(rateHz);
        if (!haveHeld || (step && nowNs - lastNs < step)) {
            return false;
        }
        for (size_t i = 0; i < ReportBytes; ++i) {
            out[i] = held[i];
        }
        remember(held, nowNs, stats);
        if (stats) {
            bump(&stats->flushed);
        }
        return true;
    }

    uint64_t dueNs() const {
        return haveHeld ? holdNs : 0;
    }
};
