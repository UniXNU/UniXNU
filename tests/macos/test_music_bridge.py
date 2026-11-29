#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Host and arm64e build + end-to-end behavioral tests for MusicBridge.mm + in-process MusicEmeController."""
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import plistlib
import signal
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[2]
TESTS_DIR = Path(__file__).resolve().parent

SIDECAR_TEST_SPEC = importlib.util.spec_from_file_location(
    "test_music_sidecar_mod", TESTS_DIR / "test_music_sidecar.py"
)
assert SIDECAR_TEST_SPEC and SIDECAR_TEST_SPEC.loader
SIDECAR_TEST = importlib.util.module_from_spec(SIDECAR_TEST_SPEC)
SIDECAR_TEST_SPEC.loader.exec_module(SIDECAR_TEST)

HARNESS_MM = r"""
#import <AVFoundation/AVFoundation.h>
#import <CoreMedia/CoreMedia.h>
#import <Foundation/Foundation.h>
#import <assert.h>

extern "C" void unixnu_music_bridge_install_for_testing(void);

@interface ITAVAsset : NSObject
@property (nonatomic, copy) NSString *assetURL;
@property (nonatomic, strong) AVURLAsset *avAsset;
@property (nonatomic, assign) int loadOriginalCount;
- (void)loadAVAsset;
@end

@implementation ITAVAsset
- (AVURLAsset *)avAsset {
    if (!_avAsset) {
        [self loadAVAsset];
    }
    return _avAsset;
}
- (void)loadAVAsset {
    self.loadOriginalCount += 1;
    if (self.assetURL.length > 0) {
        NSURL *u = [self.assetURL hasPrefix:@"/"] ? [NSURL fileURLWithPath:self.assetURL] : [NSURL URLWithString:self.assetURL];
        if (u) {
            self.avAsset = [AVURLAsset URLAssetWithURL:u options:nil];
        }
    }
}
@end

@interface ITMPAVItem : NSObject
@property (nonatomic, assign) int64_t storeSubscriptionAdamID;
@property (nonatomic, assign) int64_t storeItemInt64ID;
@property (nonatomic, assign) double durationFromExternalMetadata;
@property (nonatomic, assign) BOOL isHLSAsset;
@property (nonatomic, copy) NSString *sourceURLString;
@property (nonatomic, strong) ITAVAsset *itavAsset;
@property (nonatomic, strong) AVURLAsset *asset;
@property (nonatomic, strong) AVPlayerItem *playerItem;
@property (nonatomic, assign) int hlsSetupCalls;
@property (nonatomic, assign) int protectedPrepCalls;
- (void)setupForHLSStreaming:(id)asset contentKeyStore:(id)store isOfflineHLS:(BOOL)offline;
- (void)prepareProtectedContent;
- (void)createAVAsset;
- (void)createAVPlayerItem;
- (void)_didBecomeActivePlayerItem;
- (void)_didResignActivePlayerItem;
@end

@implementation ITMPAVItem
- (void)setupForHLSStreaming:(id)asset contentKeyStore:(id)store isOfflineHLS:(BOOL)offline {
    (void)asset; (void)store; (void)offline;
    self.hlsSetupCalls += 1;
}
- (void)prepareProtectedContent {
    self.protectedPrepCalls += 1;
}
- (void)createAVAsset {
    self.itavAsset = [[ITAVAsset alloc] init];
    self.itavAsset.assetURL = self.sourceURLString;
    AVURLAsset *a = [self.itavAsset avAsset];
    if (self.isHLSAsset) {
        [self setupForHLSStreaming:a contentKeyStore:nil isOfflineHLS:NO];
    }
    self.asset = a;
}
- (void)createAVPlayerItem {
    self.playerItem = [AVPlayerItem playerItemWithAsset:self.asset];
    if (!self.isHLSAsset) {
        [self prepareProtectedContent];
    }
}
- (void)_didBecomeActivePlayerItem {}
- (void)_didResignActivePlayerItem {}
@end

@interface MPCPlaybackEngine : NSObject
- (void)setRelativeVolume:(float)v;
@end
@implementation MPCPlaybackEngine
- (void)setRelativeVolume:(float)v { (void)v; }
@end

static void spinRunLoop(double seconds) {
    [[NSRunLoop currentRunLoop] runUntilDate:[NSDate dateWithTimeIntervalSinceNow:seconds]];
}

int main(void) {
    @autoreleasepool {
        unixnu_music_bridge_install_for_testing();

        // 1. Encrypted streaming catalog item -> replaced with silent local WAV, zero FairPlay HLS setup!
        ITMPAVItem *streamItem = [[ITMPAVItem alloc] init];
        streamItem.storeSubscriptionAdamID = 1440857781;
        streamItem.durationFromExternalMetadata = 3.0;
        streamItem.isHLSAsset = YES;
        streamItem.sourceURLString = @"https://aod-ssl.itunes.apple.com/encrypted/master.m3u8";
        [streamItem createAVAsset];
        [streamItem createAVPlayerItem];

        assert(streamItem.hlsSetupCalls == 0);
        assert(streamItem.protectedPrepCalls == 0);
        assert(streamItem.itavAsset.loadOriginalCount == 0);
        assert(streamItem.asset != nil);
        assert(streamItem.asset.URL.isFileURL);
        assert([streamItem.asset.URL.path containsString:@"unixnu-music-silence-"]);

        // 2. Purchased DRM-free local WAV file WITH storeItemInt64ID > 0 -> must force unbridged and play natively!
        NSString *localWav = [NSTemporaryDirectory() stringByAppendingPathComponent:@"native_local_test.wav"];
        NSMutableData *wd = [NSMutableData dataWithLength:44 + 8000];
        uint8_t *b = (uint8_t *)wd.mutableBytes;
        memcpy(b, "RIFF", 4); *(uint32_t *)(b + 4) = 36 + 8000; memcpy(b + 8, "WAVEfmt ", 8);
        *(uint32_t *)(b + 16) = 16; *(uint16_t *)(b + 20) = 1; *(uint16_t *)(b + 22) = 1;
        *(uint32_t *)(b + 24) = 8000; *(uint32_t *)(b + 28) = 8000; *(uint16_t *)(b + 32) = 1; *(uint16_t *)(b + 34) = 8;
        memcpy(b + 36, "data", 4); *(uint32_t *)(b + 40) = 8000;
        memset(b + 44, 0x80, 8000);
        [wd writeToFile:localWav atomically:YES];

        ITMPAVItem *localItem = [[ITMPAVItem alloc] init];
        localItem.storeItemInt64ID = 999888777;
        localItem.isHLSAsset = NO;
        localItem.sourceURLString = [[NSURL fileURLWithPath:localWav] absoluteString];
        [localItem createAVAsset];
        [localItem createAVPlayerItem];
        assert(localItem.itavAsset.loadOriginalCount == 1);
        assert(localItem.protectedPrepCalls == 1);
        assert([localItem.asset.URL.path isEqualToString:localWav]);

        // 3. Foreign animated-artwork AVPlayer/AVQueuePlayer BEFORE primary AVQueuePlayer starts:
        NSURL *localWavURL = [NSURL fileURLWithPath:localWav];
        AVQueuePlayer *foreignQueueBefore = [AVQueuePlayer queuePlayerWithItems:@[
            [AVPlayerItem playerItemWithURL:localWavURL]
        ]];
        AVPlayer *foreignPlainBefore = [AVPlayer playerWithPlayerItem:[AVPlayerItem playerItemWithURL:localWavURL]];
        [foreignQueueBefore setMuted:YES];
        [foreignQueueBefore setVolume:0.0f];
        [foreignQueueBefore play];
        [foreignQueueBefore setRate:1.0f];
        [foreignPlainBefore setMuted:YES];
        [foreignPlainBefore setVolume:0.0f];
        [foreignPlainBefore play];
        [foreignPlainBefore setRate:1.0f];
        spinRunLoop(0.15);
        [foreignPlainBefore setRate:0.0f];
        [foreignPlainBefore pause];
        [foreignPlainBefore replaceCurrentItemWithPlayerItem:nil];
        spinRunLoop(0.10);

        // 4. Paused restore on launch (_didBecomeActivePlayerItem while paused) must NOT auto-play until [qp play]!
        AVQueuePlayer *qp = [AVQueuePlayer queuePlayerWithItems:@[streamItem.playerItem]];
        [streamItem _didBecomeActivePlayerItem];
        spinRunLoop(0.35);

        [foreignQueueBefore setRate:0.0f];
        [foreignQueueBefore pause];
        [foreignQueueBefore replaceCurrentItemWithPlayerItem:nil];
        spinRunLoop(0.20);

        [qp play];
        spinRunLoop(0.35);

        MPCPlaybackEngine *eng = [[MPCPlaybackEngine alloc] init];
        [eng setRelativeVolume:0.65f];
        spinRunLoop(0.20);

        // 5. Foreign animated-artwork AVPlayer & AVQueuePlayer DURING active bridged playback:
        AVQueuePlayer *foreignQueueDuring = [AVQueuePlayer queuePlayerWithItems:@[
            [AVPlayerItem playerItemWithURL:localWavURL]
        ]];
        AVPlayer *foreignPlainDuring = [AVPlayer playerWithPlayerItem:[AVPlayerItem playerItemWithURL:localWavURL]];
        [foreignQueueDuring setMuted:YES];
        [foreignQueueDuring setVolume:0.0f];
        [foreignQueueDuring play];
        [foreignQueueDuring setRate:1.0f];
        [foreignPlainDuring setMuted:YES];
        [foreignPlainDuring setVolume:0.0f];
        [foreignPlainDuring play];
        [foreignPlainDuring setRate:1.0f];
        spinRunLoop(0.20);
        [foreignQueueDuring setRate:0.0f];
        [foreignQueueDuring pause];
        [foreignQueueDuring replaceCurrentItemWithPlayerItem:nil];
        [foreignPlainDuring setRate:0.0f];
        [foreignPlainDuring pause];
        [foreignPlainDuring replaceCurrentItemWithPlayerItem:nil];
        spinRunLoop(0.25);

        [qp seekToTime:CMTimeMakeWithSeconds(1.4, 1000) completionHandler:^(BOOL finished) { (void)finished; }];
        spinRunLoop(0.35);

        // 6. Primary AVQueuePlayer stop paths STILL send stop:
        AVPlayerItem *plainPrimaryUnbridged = [AVPlayerItem playerItemWithURL:localWavURL];
        [streamItem _didResignActivePlayerItem];
        [qp replaceCurrentItemWithPlayerItem:plainPrimaryUnbridged];
        [qp setVolume:0.0f];
        spinRunLoop(0.30);

        ITMPAVItem *streamItem2 = [[ITMPAVItem alloc] init];
        streamItem2.storeSubscriptionAdamID = 1591180619;
        streamItem2.durationFromExternalMetadata = 3.0;
        streamItem2.isHLSAsset = YES;
        streamItem2.sourceURLString = @"https://aod-ssl.itunes.apple.com/encrypted/master2.m3u8";
        [streamItem2 createAVAsset];
        [streamItem2 createAVPlayerItem];
        [qp replaceCurrentItemWithPlayerItem:streamItem2.playerItem];
        [streamItem2 _didBecomeActivePlayerItem];
        [qp play];
        spinRunLoop(0.35);
        [qp pause];
        spinRunLoop(0.25);
        [streamItem2 _didResignActivePlayerItem];
        [qp replaceCurrentItemWithPlayerItem:nil];
        spinRunLoop(0.30);

        ITMPAVItem *streamItem3 = [[ITMPAVItem alloc] init];
        streamItem3.storeSubscriptionAdamID = 1690729808;
        streamItem3.durationFromExternalMetadata = 3.0;
        streamItem3.isHLSAsset = YES;
        streamItem3.sourceURLString = @"https://aod-ssl.itunes.apple.com/encrypted/master3.m3u8";
        [streamItem3 createAVAsset];
        [streamItem3 createAVPlayerItem];
        [qp replaceCurrentItemWithPlayerItem:streamItem3.playerItem];
        [streamItem3 _didBecomeActivePlayerItem];
        [qp play];
        spinRunLoop(0.35);
        [streamItem3 _didResignActivePlayerItem];
        [qp replaceCurrentItemWithPlayerItem:localItem.playerItem];
        [localItem _didBecomeActivePlayerItem];
        spinRunLoop(0.30);

        [[NSFileManager defaultManager] removeItemAtPath:localWav error:nil];
    }
    return 0;
}
"""


LIFECYCLE_HARNESS_MM = r"""
#import <Foundation/Foundation.h>
#include <assert.h>
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

extern "C" void unixnu_music_bridge_install_for_testing(void);
extern "C" void unixnu_music_bridge_warmup_for_testing(void);
extern "C" int unixnu_music_bridge_spawned_chrome_pid_for_testing(void);

static double monoSec(void) {
    struct timespec ts {};
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec + (double)ts.tv_nsec * 1e-9;
}

static void spinRunLoop(double seconds) {
    [[NSRunLoop currentRunLoop] runUntilDate:[NSDate dateWithTimeIntervalSinceNow:seconds]];
}

static bool waitForFile(const char *path, double seconds) {
    for (int i = 0; i < (int)(seconds * 25); ++i) {
        if (access(path, R_OK) == 0) return true;
        spinRunLoop(0.04);
    }
    return false;
}

int main(int argc, char **argv) {
    @autoreleasepool {
        assert(argc >= 3);
        const char *mode = argv[1];
        const char *record = argv[2];
        unixnu_music_bridge_install_for_testing();

        if (strcmp(mode, "p11_gate_and_env") == 0) {
            // Simulate Music.app's in-process DYLD_INSERT_LIBRARIES environment so we verify ChildEnv strips it.
            setenv("DYLD_INSERT_LIBRARIES", "/usr/lib/libunixnu_music_bridge.dylib", 1);
            // 1. Before NSApplicationDidFinishLaunchingNotification: Chrome MUST NOT be spawned!
            unixnu_music_bridge_warmup_for_testing();
            spinRunLoop(0.45);
            assert(access(record, R_OK) != 0);
            assert(unixnu_music_bridge_spawned_chrome_pid_for_testing() == 0);

            // 2. Once NSApplicationDidFinishLaunchingNotification fires, delayed warmup spawns Chrome with scrubbed env.
            [[NSNotificationCenter defaultCenter] postNotificationName:@"NSApplicationDidFinishLaunchingNotification"
                                                                object:nil];
            assert(waitForFile(record, 5.0));
            return 0;
        }

        if (strcmp(mode, "exit_reaps_chrome") == 0) {
            [[NSNotificationCenter defaultCenter] postNotificationName:@"NSApplicationDidFinishLaunchingNotification"
                                                                object:nil];
            assert(waitForFile(record, 5.0));
            int cpid = 0;
            for (int i = 0; i < 40 && cpid <= 1; ++i) {
                cpid = unixnu_music_bridge_spawned_chrome_pid_for_testing();
                if (cpid <= 1) usleep(25000);
            }
            assert(cpid > 1);
            assert(kill(cpid, 0) == 0);
            printf("SPAWNED_PID=%d\n", cpid);
            fflush(stdout);

            double t0 = monoSec();
            [[NSNotificationCenter defaultCenter] postNotificationName:@"NSApplicationWillTerminateNotification"
                                                                object:nil];
            double dt = monoSec() - t0;
            printf("TERM_SEC=%.4f\n", dt);
            fflush(stdout);
            assert(dt < 0.45);
            assert(kill(cpid, 0) != 0 && errno == ESRCH);
            return 0;
        }
    }
    return 2;
}
"""


CLOCK_HARNESS_MM = r"""
#import <Foundation/Foundation.h>
#include <assert.h>
#include <math.h>
#include <stdio.h>

struct UniXNUClockSyncStateC {
    double lead;
    int flags;  // bit 0: leadCheckPending, bit 1: followUpAllowed, bit 2: postPlaySyncPending
    double graceUntil;
    double cooldownUntil;
    double playingSince;
    double driftSince;
    int driftSign;
};

struct UniXNUBufferHoldStateC {
    int active;
    double targetStart;
    double sinceMono;
    double lastPinMono;
};

extern "C" void unixnu_music_bridge_clock_sync_init_for_testing(UniXNUClockSyncStateC *state);
extern "C" int unixnu_music_bridge_clock_sync_step_v2_for_testing(
    UniXNUClockSyncStateC *state, double localTime, double chromeTime, double sampleAgeSec,
    int chromePlaying, int idMatch, double nowMono, double *target);
extern "C" int unixnu_music_bridge_buffer_hold_step_for_testing(
    UniXNUBufferHoldStateC *state, int wantPlaying, int chromePlayingThisTrack, int trackEnded,
    double localTime, double nowMono, double *pinTarget);
extern "C" int unixnu_music_bridge_clock_sync_step_for_testing(double *lead, int *leadCheckPending, double *graceUntil,
                                                                double localTime, double chromeTime, double sampleAgeSec,
                                                                int chromePlaying, int idMatch, double nowMono,
                                                                double *target);
extern "C" double unixnu_music_bridge_initial_seek_lead_for_testing(void);
extern "C" int unixnu_music_bridge_play_state_action_for_testing(int wantPlaying, int idMatch, int sidecarLoading,
                                                                 int chromeState, double mismatchSeconds,
                                                                 double secondsSinceLastResend);
extern "C" int unixnu_music_bridge_should_resend_load_for_testing(int authorized, int idMatch, int sidecarLoading,
                                                                  int wantPlaying, double secondsSinceLastLoad);
extern "C" double unixnu_music_bridge_sample_age_for_testing(double sampledAt, double nowWall);

struct SimResult {
    int seeks;
    double finalOffset;
    double minFreshGap;
};

static SimResult simulate(double initialOffset, double stall, bool quantize) {
    double lead = unixnu_music_bridge_initial_seek_lead_for_testing();
    int pending = 0;
    double grace = 0.0, local = initialOffset, stallUntil = -1.0;
    double snapVal = 0.0, snapAt = 0.0, nextSnap = 0.0, nextPoll = 0.25;
    unsigned seed = 1;
    int seeks = 0;
    for (int i = 1; i <= 6000; ++i) {
        double t = i * 0.01;
        if (t >= stallUntil) {
            local += 0.01;
        }
        if (t >= nextSnap) {
            snapVal = quantize ? round(t) : t;
            snapAt = t;
            seed = seed * 1103515245u + 12345u;
            nextSnap = t + 0.20 + (double)((seed >> 8) % 80) / 1000.0;
        }
        if (t >= nextPoll) {
            nextPoll = t + 0.25;
            double target = 0.0;
            if (unixnu_music_bridge_clock_sync_step_for_testing(&lead, &pending, &grace, local, snapVal, t - snapAt, 1, 1,
                                                               t, &target)) {
                ++seeks;
                local = target;
                stallUntil = t + stall;
            }
        }
    }
    return SimResult{seeks, local - 60.0, 999.0};
}

static SimResult simulate_v2(double initialOffset, double stall, bool quantize, bool armPostPlay) {
    UniXNUClockSyncStateC st {};
    unixnu_music_bridge_clock_sync_init_for_testing(&st);
    if (armPostPlay) {
        st.flags |= 4;
    }
    double local = initialOffset, stallUntil = -1.0;
    double snapVal = 0.0, snapAt = 0.0, nextSnap = 0.0, nextPoll = 0.25;
    unsigned seed = 1;
    int seeks = 0;
    double lastFreshSeek = -100.0;
    double minFreshGap = 999.0;
    for (int i = 1; i <= 6000; ++i) {
        double t = i * 0.01;
        if (t >= stallUntil) {
            local += 0.01;
        }
        if (t >= nextSnap) {
            snapVal = quantize ? round(t) : t;
            snapAt = t;
            seed = seed * 1103515245u + 12345u;
            nextSnap = t + 0.20 + (double)((seed >> 8) % 80) / 1000.0;
        }
        if (t >= nextPoll) {
            nextPoll = t + 0.25;
            double target = 0.0;
            int wasFollowUp = ((st.flags & 1) != 0 && (st.flags & 2) != 0) ? 1 : 0;
            if (unixnu_music_bridge_clock_sync_step_v2_for_testing(&st, local, snapVal, t - snapAt, 1, 1, t, &target)) {
                ++seeks;
                int isFresh = (st.flags & 2) != 0;
                if (isFresh && !wasFollowUp) {
                    if (lastFreshSeek >= 0.0) {
                        double gap = t - lastFreshSeek;
                        if (gap < minFreshGap) {
                            minFreshGap = gap;
                        }
                    }
                    lastFreshSeek = t;
                }
                local = target;
                stallUntil = t + stall;
            }
        }
    }
    return SimResult{seeks, local - 60.0, minFreshGap};
}

int main(void) {
    @autoreleasepool {
        SimResult q = simulate(0.0, 0.0, true), f = simulate(0.0, 0.0, false);
        SimResult ahead = simulate(2.0, 0.7, false), behind = simulate(-2.0, 0.7, false);
        SimResult heavy = simulate(2.0, 1.2, false), qahead = simulate(2.0, 0.7, true);
        printf("seeks quantized=%d fractional=%d ahead=%d(%.2f) behind=%d(%.2f) heavy=%d(%.2f) qahead=%d(%.2f)\n", q.seeks,
               f.seeks, ahead.seeks, ahead.finalOffset, behind.seeks, behind.finalOffset, heavy.seeks, heavy.finalOffset,
               qahead.seeks, qahead.finalOffset);
        assert(q.seeks == 0);
        assert(f.seeks == 0);
        assert(ahead.seeks <= 2 && fabs(ahead.finalOffset) < 0.3);
        assert(behind.seeks <= 2 && fabs(behind.finalOffset) < 0.3);
        assert(heavy.seeks <= 2 && fabs(heavy.finalOffset) < 0.3);
        assert(qahead.seeks <= 3 && fabs(qahead.finalOffset) < 0.7);

        SimResult v2Live = simulate_v2(0.85, 0.55, false, true);
        SimResult v2Q = simulate_v2(0.0, 0.0, true, false);
        SimResult v2Heavy = simulate_v2(0.85, 1.2, false, true);
        SimResult v2Extreme = simulate_v2(2.0, 1.8, false, true);
        printf("v2 live=%d(%.3f) quant=%d heavy=%d(%.3f) extreme=%d(gap=%.2f)\n",
               v2Live.seeks, v2Live.finalOffset, v2Q.seeks, v2Heavy.seeks, v2Heavy.finalOffset,
               v2Extreme.seeks, v2Extreme.minFreshGap);
        assert(v2Live.seeks == 1 && fabs(v2Live.finalOffset) < 0.08);
        assert(v2Q.seeks == 0);
        assert(v2Heavy.seeks <= 2 && fabs(v2Heavy.finalOffset) < 0.25);
        assert(v2Extreme.minFreshGap >= 5.9);

        double target = -1.0;
        UniXNUClockSyncStateC pp {};
        unixnu_music_bridge_clock_sync_init_for_testing(&pp);
        assert(unixnu_music_bridge_clock_sync_step_v2_for_testing(&pp, 10.0, 10.0, 0.0, 0, 1, 100.0, &target) == 0);
        assert((pp.flags & 4) != 0);
        assert(unixnu_music_bridge_clock_sync_step_v2_for_testing(&pp, 10.85, 10.0, 0.0, 1, 1, 101.0, &target) == 0);
        assert((pp.flags & 4) != 0);
        assert(unixnu_music_bridge_clock_sync_step_v2_for_testing(&pp, 11.45, 10.6, 0.0, 1, 1, 101.6, &target) == 0);
        assert((pp.flags & 4) != 0);
        assert(unixnu_music_bridge_clock_sync_step_v2_for_testing(&pp, 11.70, 10.85, 0.0, 1, 1, 101.85, &target) == 1);
        assert((pp.flags & 4) == 0);
        assert(fabs(target - (10.85 + pp.lead)) < 1e-9);

        UniXNUClockSyncStateC ppSmall {};
        unixnu_music_bridge_clock_sync_init_for_testing(&ppSmall);
        ppSmall.flags |= 4;
        assert(unixnu_music_bridge_clock_sync_step_v2_for_testing(&ppSmall, 10.10, 10.0, 0.0, 1, 1, 200.0, &target) == 0);
        assert(unixnu_music_bridge_clock_sync_step_v2_for_testing(&ppSmall, 10.95, 10.8, 0.0, 1, 1, 200.85, &target) == 0);
        assert((ppSmall.flags & 4) == 0);

        UniXNUClockSyncStateC ss {};
        unixnu_music_bridge_clock_sync_init_for_testing(&ss);
        assert(unixnu_music_bridge_clock_sync_step_v2_for_testing(&ss, 20.40, 20.0, 0.0, 1, 1, 300.0, &target) == 0);
        assert(unixnu_music_bridge_clock_sync_step_v2_for_testing(&ss, 21.40, 21.0, 0.0, 1, 1, 301.0, &target) == 0);
        assert(unixnu_music_bridge_clock_sync_step_v2_for_testing(&ss, 22.50, 22.0, 0.0, 1, 1, 302.0, &target) == 0);
        assert(unixnu_music_bridge_clock_sync_step_v2_for_testing(&ss, 23.00, 22.5, 0.0, 1, 1, 302.5, &target) == 0);
        assert(unixnu_music_bridge_clock_sync_step_v2_for_testing(&ss, 23.20, 22.7, 0.0, 1, 1, 302.7, &target) == 1);
        assert(unixnu_music_bridge_clock_sync_step_v2_for_testing(&ss, 25.20, 25.20, 0.0, 1, 1, 304.8, &target) == 0);
        assert(unixnu_music_bridge_clock_sync_step_v2_for_testing(&ss, 29.00, 27.00, 0.0, 1, 1, 307.0, &target) == 0);
        assert(unixnu_music_bridge_clock_sync_step_v2_for_testing(&ss, 31.00, 29.00, 0.0, 1, 1, 308.8, &target) == 1);

        UniXNUBufferHoldStateC bh {1, 42.5, 500.0, -1.0};
        double pin = -1.0;
        assert(unixnu_music_bridge_buffer_hold_step_for_testing(&bh, 1, 0, 0, 43.4, 500.4, &pin) == 0);
        assert(bh.active == 1);
        assert(unixnu_music_bridge_buffer_hold_step_for_testing(&bh, 1, 0, 0, 43.05, 500.6, &pin) == 0);
        assert(unixnu_music_bridge_buffer_hold_step_for_testing(&bh, 1, 0, 0, 55.0, 500.8, &pin) == 1);
        assert(fabs(pin - 42.5) < 1e-9);
        assert(unixnu_music_bridge_buffer_hold_step_for_testing(&bh, 1, 0, 0, 43.5, 501.3, &pin) == 0);
        assert(unixnu_music_bridge_buffer_hold_step_for_testing(&bh, 1, 0, 0, 43.5, 501.65, &pin) == 1);
        assert(fabs(pin - 42.5) < 1e-9);
        UniXNUBufferHoldStateC bhPlay = bh;
        assert(unixnu_music_bridge_buffer_hold_step_for_testing(&bhPlay, 1, 1, 0, 44.0, 503.0, &pin) == 0 && bhPlay.active == 0);
        UniXNUBufferHoldStateC bhPause = bh;
        assert(unixnu_music_bridge_buffer_hold_step_for_testing(&bhPause, 0, 0, 0, 44.0, 503.0, &pin) == 0 && bhPause.active == 0);
        UniXNUBufferHoldStateC bhEnd = bh;
        assert(unixnu_music_bridge_buffer_hold_step_for_testing(&bhEnd, 1, 0, 1, 44.0, 503.0, &pin) == 0 && bhEnd.active == 0);
        UniXNUBufferHoldStateC bhTimeout = bh;
        assert(unixnu_music_bridge_buffer_hold_step_for_testing(&bhTimeout, 1, 0, 0, 44.0, 520.0, &pin) == 0 && bhTimeout.active == 0);

        double lead = unixnu_music_bridge_initial_seek_lead_for_testing(), grace = 0.0;
        int pending = 0;
        assert(unixnu_music_bridge_clock_sync_step_for_testing(&lead, &pending, &grace, 42.0, 40.0, 0.1, 1, 1, 100.0,
                                                              &target) == 1);
        assert(fabs(target - (40.1 + lead)) < 1e-9);
        assert(pending == 3 && grace > 100.0);
        assert(unixnu_music_bridge_clock_sync_step_for_testing(&lead, &pending, &grace, 42.0, 40.0, 0.1, 1, 1, 100.5,
                                                              &target) == 0);
        double before = lead;
        assert(unixnu_music_bridge_clock_sync_step_for_testing(&lead, &pending, &grace, 49.85, 50.0, 0.1, 1, 1, 103.0,
                                                              &target) == 0);
        assert(pending == 0 && fabs(lead - (before + 0.25)) < 1e-9);

        double hl = unixnu_music_bridge_initial_seek_lead_for_testing(), hg = 0.0;
        int hp = 0;
        assert(unixnu_music_bridge_clock_sync_step_for_testing(&hl, &hp, &hg, 42.0, 40.0, 0.1, 1, 1, 200.0, &target) == 1);
        assert(unixnu_music_bridge_clock_sync_step_for_testing(&hl, &hp, &hg, 41.9, 42.5, 0.1, 1, 1, 202.5, &target) == 1);
        assert(fabs(hl - 1.2) < 1e-9 && fabs(target - (42.6 + 1.2)) < 1e-9);
        assert(unixnu_music_bridge_clock_sync_step_for_testing(&hl, &hp, &hg, 44.6, 45.0, 0.1, 1, 1, 205.0, &target) == 0);

        double g0 = 0.0;
        int p0 = 0;
        assert(unixnu_music_bridge_clock_sync_step_for_testing(&lead, &p0, &g0, 42.0, 40.0, 2.0, 1, 1, 200.0, &target) == 0);
        assert(unixnu_music_bridge_clock_sync_step_for_testing(&lead, &p0, &g0, 42.0, 40.0, -0.1, 1, 1, 200.0, &target) == 0);
        assert(unixnu_music_bridge_clock_sync_step_for_testing(&lead, &p0, &g0, 42.0, 40.0, 0.1, 0, 1, 200.0, &target) == 0);
        assert(unixnu_music_bridge_clock_sync_step_for_testing(&lead, &p0, &g0, 42.0, 40.0, 0.1, 1, 0, 200.0, &target) == 0);
        assert(unixnu_music_bridge_clock_sync_step_for_testing(&lead, &p0, &g0, 40.65, 41.0, 0.0, 1, 1, 200.0, &target) == 0);

        assert(unixnu_music_bridge_play_state_action_for_testing(1, 1, 0, 2, 3.5, 10.0) == 1);
        assert(unixnu_music_bridge_play_state_action_for_testing(1, 1, 0, 2, 2.0, 10.0) == 0);
        assert(unixnu_music_bridge_play_state_action_for_testing(1, 1, 0, 2, 3.5, 4.0) == 0);
        assert(unixnu_music_bridge_play_state_action_for_testing(0, 1, 0, 1, 3.5, 10.0) == 2);
        assert(unixnu_music_bridge_play_state_action_for_testing(1, 1, 0, 1, 9.0, 10.0) == 0);
        assert(unixnu_music_bridge_play_state_action_for_testing(1, 0, 0, 2, 9.0, 10.0) == 0);
        assert(unixnu_music_bridge_play_state_action_for_testing(1, 1, 1, 2, 9.0, 10.0) == 0);
        assert(unixnu_music_bridge_play_state_action_for_testing(0, 1, 0, 2, 9.0, 10.0) == 0);

        assert(unixnu_music_bridge_should_resend_load_for_testing(1, 0, 0, 1, 10.5) == 1);
        assert(unixnu_music_bridge_should_resend_load_for_testing(1, 0, 1, 1, 30.0) == 0);
        assert(unixnu_music_bridge_should_resend_load_for_testing(1, 1, 0, 1, 30.0) == 0);
        assert(unixnu_music_bridge_should_resend_load_for_testing(1, 0, 0, 0, 30.0) == 0);
        assert(unixnu_music_bridge_should_resend_load_for_testing(0, 0, 0, 1, 30.0) == 0);
        assert(unixnu_music_bridge_should_resend_load_for_testing(1, 0, 0, 1, 9.9) == 0);

        assert(unixnu_music_bridge_sample_age_for_testing(0.0, 1795790000.0) == 0.0);
        assert(fabs(unixnu_music_bridge_sample_age_for_testing(1795789999.5, 1795790000.0) - 0.5) < 1e-9);
    }
    return 0;
}
"""


def _compile_harness(source: Path, binary: Path) -> None:
    sdk = subprocess.check_output(["xcrun", "--sdk", "macosx", "--show-sdk-path"], text=True).strip()
    subprocess.run(
        [
            "xcrun",
            "--sdk",
            "macosx",
            "clang++",
            "-std=c++17",
            "-isysroot",
            sdk,
            "-I",
            str(ROOT / "scripts/music-bridge"),
            "-O1",
            "-g",
            "-fsanitize=address,undefined",
            "-fno-sanitize-recover=all",
            "-fobjc-arc",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-framework",
            "Foundation",
            "-framework",
            "CoreFoundation",
            "-framework",
            "AVFoundation",
            "-framework",
            "CoreMedia",
            str(ROOT / "scripts/music-bridge/MusicBridge.mm"),
            str(ROOT / "scripts/music-bridge/MusicEmeController.mm"),
            str(source),
            "-o",
            str(binary),
        ],
        check=True,
    )


class MusicBridgeTests(unittest.TestCase):
    def test_arm64e_packaging_4k_signature_and_disabled_legacy_sidecar_plist(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "staged"
            subprocess.run(
                [sys.executable, str(ROOT / "scripts/music-bridge/build.py"), str(out), "macos27"],
                check=True,
            )
            report = json.loads((out / "report.json").read_text(encoding="utf-8"))
            self.assertTrue(report["built"])
            self.assertRegex(report["cdhash"], r"^[0-9a-f]{40}$")
            self.assertTrue((out / "lib/libunixnu_music_bridge.dylib").is_file())
            self.assertFalse((out / "bin/unixnu-music-sidecar").exists())
            self.assertNotIn("bin/unixnu-music-sidecar", report["files"])

            plist_path = out / "agents/org.unixnu.music-sidecar.plist"
            self.assertTrue(plist_path.is_file())
            plist_data = plistlib.loads(plist_path.read_bytes())
            self.assertEqual(plist_data["Label"], "org.unixnu.music-sidecar")
            self.assertFalse(plist_data["RunAtLoad"])
            self.assertEqual(plist_data["ProgramArguments"], ["/usr/bin/true"])

    def test_objc_runtime_bridge_with_avqueueplayer_and_inprocess_eme(self):
        cdp = SIDECAR_TEST.MockCDPServer()
        td = tempfile.TemporaryDirectory()
        base = Path(td.name)
        state_dir = base / "eme-state"
        try:
            harness_src = base / "harness.mm"
            harness_bin = base / "harness"
            harness_src.write_text(HARNESS_MM, encoding="utf-8")
            _compile_harness(harness_src, harness_bin)

            env = dict(os.environ)
            env["UNIXNU_MUSIC_SIDECAR_DIR"] = str(state_dir)
            env["UNIXNU_MUSIC_EXTERNAL_CDP_HTTP"] = cdp.http_url
            subprocess.run([str(harness_bin)], env=env, check=True, timeout=20.0)

            with cdp.lock:
                cmds = list(cdp.commands)
                final_vol = cdp.volume
                self.assertTrue(cdp.fetch_enabled)
                self.assertIn("window.__unixnu", cdp.fulfilled_html)
            self.assertIn("load:1440857781@0.0:paused", cmds, f"expected initial paused load in {cmds}")
            self.assertNotIn("load:1440857781@0.0:playing", cmds, f"foreign artwork player poisoned paused restore: {cmds}")
            self.assertIn("play", cmds, f"expected play after [qp play] in {cmds}")
            self.assertFalse(any(c.startswith("load:999888777") for c in cmds), f"local item should not bridge: {cmds}")
            self.assertIn("vol:0.65", cmds)
            self.assertFalse(any(c.startswith("vol:0.0") for c in cmds), f"foreign artwork mute leaked: {cmds}")
            self.assertAlmostEqual(final_vol, 0.65, places=2, msg=f"unbridged setVolume:0 clobbered volume: {cmds}")
            self.assertIn("seek:1.4", cmds, f"active bridged playback lost before seek (foreign stop?): {cmds}")
            seek_idx = cmds.index("seek:1.4")
            self.assertNotIn("stop", cmds[:seek_idx], f"spurious stop before/during foreign artwork playback: {cmds}")
            load2_idx = next((i for i, c in enumerate(cmds) if c.startswith("load:1591180619@")), -1)
            load3_idx = next((i for i, c in enumerate(cmds) if c.startswith("load:1690729808@")), -1)
            self.assertGreater(load2_idx, seek_idx, f"expected second bridged track load in {cmds}")
            self.assertGreater(load3_idx, load2_idx, f"expected third bridged track load in {cmds}")
            self.assertEqual(
                [c for c in cmds[seek_idx + 1 : load2_idx] if c == "stop"],
                ["stop"],
                f"primary replace-with-unbridged should send exactly 1 stop: {cmds}",
            )
            self.assertIn("pause", cmds[load2_idx:load3_idx], f"expected pause on track 2 in {cmds}")
            self.assertEqual(
                [c for c in cmds[load2_idx:load3_idx] if c == "stop"],
                ["stop"],
                f"primary replace-with-nil should send exactly 1 stop: {cmds}",
            )
            # Track 3: Stop #3 on switching primary qp to local unbridged ITMPAVItem + Stop #4 from atexit()
            self.assertEqual(
                [c for c in cmds[load3_idx:] if c == "stop"],
                ["stop", "stop"],
                f"expected local-ITMP stop + atexit termination stop after load3: {cmds}",
            )
        finally:
            cdp.close()
            td.cleanup()

    def test_clock_sync_and_load_resend_rules(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            harness_src = base / "clock_harness.mm"
            harness_bin = base / "clock_harness"
            harness_src.write_text(CLOCK_HARNESS_MM, encoding="utf-8")
            _compile_harness(harness_src, harness_bin)
            out = subprocess.run([str(harness_bin)], check=True, timeout=30.0, capture_output=True, text=True)
            self.assertIn("seeks quantized=0 fractional=0", out.stdout, out.stdout)
            self.assertIn("v2 live=1(", out.stdout, out.stdout)
            self.assertIn("quant=0", out.stdout, out.stdout)

    def test_p11_launch_gate_scrubbed_env_and_synchronous_chrome_teardown_on_exit(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            harness_src = base / "lifecycle_harness.mm"
            harness_bin = base / "lifecycle_harness"
            harness_src.write_text(LIFECYCLE_HARNESS_MM, encoding="utf-8")
            _compile_harness(harness_src, harness_bin)

            # 1. Verify P11 gate (nothing spawned before didFinishLaunching) + scrubbed child env
            rec1 = base / "chrome_env.txt"
            fake_chrome1 = base / "FakeChrome1"
            fake_chrome1.write_text(
                f'#!/bin/sh\n{{ echo "ARGS $*"; /usr/bin/env; }} > "{rec1}.tmp" && /bin/mv "{rec1}.tmp" "{rec1}"\nexit 0\n',
                encoding="utf-8",
            )
            fake_chrome1.chmod(0o755)
            env1 = dict(os.environ)
            env1.update({
                "UNIXNU_MUSIC_SIDECAR_DIR": str(base / "state1"),
                "UNIXNU_MUSIC_CHROME_BIN": str(fake_chrome1),
                "UNIXNU_MUSIC_WARMUP_DELAY_MS": "80",
                "__CFBundleIdentifier": "com.apple.Music",
                "XPC_SERVICE_NAME": "application.com.apple.Music.1152921500311889689",
            })
            subprocess.run([str(harness_bin), "p11_gate_and_env", str(rec1)], env=env1, check=True, timeout=15.0)
            lines = rec1.read_text(encoding="utf-8").splitlines()
            args_line = lines[0]
            env_names = {ln.split("=", 1)[0] for ln in lines[1:] if "=" in ln}
            self.assertIn("--headless=new", args_line)
            self.assertIn("--app=about:blank", args_line)
            self.assertNotIn("__CFBundleIdentifier", env_names)
            self.assertNotIn("XPC_SERVICE_NAME", env_names)
            self.assertNotIn("DYLD_INSERT_LIBRARIES", env_names)
            self.assertIn("HOME", env_names)

            # 2. Verify NSApplicationWillTerminateNotification synchronously kills spawned Chrome (< 0.45 s)
            rec2 = base / "chrome_alive.txt"
            fake_chrome2 = base / "FakeChrome2"
            fake_chrome2.write_text(
                f'#!/bin/sh\necho "$$" > "{rec2}.tmp" && /bin/mv "{rec2}.tmp" "{rec2}"\nexec /bin/sleep 30\n',
                encoding="utf-8",
            )
            fake_chrome2.chmod(0o755)
            state2 = base / "state2"
            env2 = dict(os.environ)
            env2.update({
                "UNIXNU_MUSIC_SIDECAR_DIR": str(state2),
                "UNIXNU_MUSIC_CHROME_BIN": str(fake_chrome2),
                "UNIXNU_MUSIC_WARMUP_DELAY_MS": "40",
            })
            out2 = subprocess.run(
                [str(harness_bin), "exit_reaps_chrome", str(rec2)],
                env=env2,
                check=True,
                timeout=15.0,
                capture_output=True,
                text=True,
            )
            spawned_pid = int(out2.stdout.split("SPAWNED_PID=", 1)[1].splitlines()[0])
            with self.assertRaises(ProcessLookupError):
                os.kill(spawned_pid, 0)
            self.assertFalse((state2 / "chrome.pid").exists())


if __name__ == "__main__":
    unittest.main()
