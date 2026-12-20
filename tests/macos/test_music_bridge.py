#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Host and arm64e build + end-to-end behavioral tests for MusicBridge.mm + in-process MusicEmeController."""
from __future__ import annotations

import base64
import http.server
import importlib.util
import json
import math
import os
from pathlib import Path
import plistlib
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import wave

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
extern "C" int unixnu_music_bridge_buffer_hold_step_v2_for_testing(
    UniXNUBufferHoldStateC *state, int wantPlaying, int chromePlayingThisTrack, int trackEnded,
    int backendError, double localTime, double nowMono, double *pinTarget);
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
        UniXNUBufferHoldStateC bhErr = bh;
        assert(unixnu_music_bridge_buffer_hold_step_v2_for_testing(&bhErr, 1, 0, 0, 1, 55.0, 502.5, &pin) == 0 && bhErr.active == 0);
        assert(unixnu_music_bridge_buffer_hold_step_v2_for_testing(&bhErr, 1, 0, 0, 0, 56.0, 504.0, &pin) == 0 && bhErr.active == 0);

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


FAIRPLAY_HARNESS_MM = r"""
#import <AVFoundation/AVFoundation.h>
#import <CoreMedia/CoreMedia.h>
#import <Foundation/Foundation.h>
#include "MusicFairPlayController.hpp"
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <fstream>
#include <string>
#include <vector>

extern "C" void unixnu_music_bridge_install_for_testing(void);
extern "C" const char *unixnu_music_bridge_backend_name_for_testing(void);
extern "C" int unixnu_music_bridge_is_fairplay_fallback_error_for_testing(const char *err);
extern "C" int unixnu_music_bridge_spawned_chrome_pid_for_testing(void);
extern "C" uint64_t unixnu_music_bridge_fairplay_enqueued_samples_for_testing(void);
extern "C" int unixnu_music_bridge_buffer_hold_active_for_testing(void);
extern "C" void unixnu_music_bridge_shutdown_for_testing(void);

@interface ITAVAsset : NSObject
@property (nonatomic, copy) NSString *assetURL;
@property (nonatomic, strong) NSDictionary *hlsMetadataDict;
@property (nonatomic, strong) AVURLAsset *avAsset;
@property (nonatomic, assign) int loadOriginalCount;
- (void)loadAVAsset;
@end

@implementation ITAVAsset
- (AVURLAsset *)avAsset {
    if (!_avAsset) [self loadAVAsset];
    return _avAsset;
}
- (void)loadAVAsset {
    self.loadOriginalCount += 1;
    if (self.assetURL.length > 0) {
        NSURL *u = [NSURL URLWithString:self.assetURL];
        if (u) self.avAsset = [AVURLAsset URLAssetWithURL:u options:nil];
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
- (void)prepareProtectedContent {}
- (void)createAVAsset {
    self.itavAsset = [[ITAVAsset alloc] init];
    self.itavAsset.assetURL = self.sourceURLString;
    AVURLAsset *a = [self.itavAsset avAsset];
    if (self.isHLSAsset) [self setupForHLSStreaming:a contentKeyStore:nil isOfflineHLS:NO];
    self.asset = a;
}
- (void)createAVPlayerItem {
    self.playerItem = [AVPlayerItem playerItemWithAsset:self.asset];
}
- (void)_didBecomeActivePlayerItem {}
- (void)_didResignActivePlayerItem {}
@end

static std::vector<uint8_t> readFileBytes(const char *path) {
    std::ifstream f(path, std::ios::binary);
    assert(f.good());
    return std::vector<uint8_t>((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
}

static void spinRunLoop(double sec) {
    [[NSRunLoop currentRunLoop] runUntilDate:[NSDate dateWithTimeIntervalSinceNow:sec]];
}

int main(int argc, char **argv) {
    @autoreleasepool {
        assert(argc >= 2);
        const char *mode = argv[1];

        if (strcmp(mode, "parsers") == 0) {
            assert(argc >= 6);
            // 1. Master playlist variant selection (auto -> stereo AAC 256k, lossless -> stereo ALAC; skips Atmos)
            std::string master =
                "#EXTM3U\n"
                "#EXT-X-MEDIA:TYPE=AUDIO,GROUP-ID=\"audio-atmos\",NAME=\"Atmos\",CHANNELS=\"16/JOC\",URI=\"atmos.m3u8\"\n"
                "#EXT-X-MEDIA:TYPE=AUDIO,GROUP-ID=\"audio-alac-stereo-44100-16\",NAME=\"ALAC\",CHANNELS=\"2\",URI=\"alac.m3u8\"\n"
                "#EXT-X-STREAM-INF:BANDWIDTH=68000,CODECS=\"mp4a.40.2\",CHANNELS=\"2\"\n"
                "aac64.m3u8\n"
                "#EXT-X-STREAM-INF:BANDWIDTH=268000,CODECS=\"mp4a.40.2\",CHANNELS=\"2\"\n"
                "aac256.m3u8\n";
            auto mpl = unixnu::music::parseM3u8Playlist(master, "https://example.com/hls/master.m3u8");
            assert(mpl.isMaster);
            assert(mpl.variants.size() == 4);
            int idxAuto = unixnu::music::selectBestM3u8Variant(mpl.variants, "auto");
            int idxLossless = unixnu::music::selectBestM3u8Variant(mpl.variants, "lossless");
            assert(idxAuto >= 0 && mpl.variants[idxAuto].url == "https://example.com/hls/aac256.m3u8");
            assert(idxLossless >= 0 && mpl.variants[idxLossless].url == "https://example.com/hls/alac.m3u8");

            // 2. Media playlist with dual Widevine + FairPlay keys and chained byteranges
            std::string media =
                "#EXTM3U\n"
                "#EXT-X-VERSION:7\n"
                "#EXT-X-KEY:METHOD=SAMPLE-AES-CTR,URI=\"data:;base64,AAAAAAAAAAAAAAAAAAAAAA==\",KEYFORMAT=\"urn:uuid:edef8ba9-79d6-4ace-a3c8-27dcd51d21ed\"\n"
                "#EXT-X-KEY:METHOD=SAMPLE-AES,URI=\"skd://itunes.apple.com/test1\",KEYFORMAT=\"com.apple.streamingkeydelivery\",KEYFORMATVERSIONS=\"1\"\n"
                "#EXT-X-MAP:URI=\"init.mp4\",BYTERANGE=\"600@0\"\n"
                "#EXTINF:2.5,\n"
                "#EXT-X-BYTERANGE:1000@600\n"
                "seg.m4s\n"
                "#EXTINF:2.5,\n"
                "#EXT-X-BYTERANGE:1200\n"
                "seg.m4s\n";
            auto pl = unixnu::music::parseM3u8Playlist(media, "https://example.com/hls/prog.m3u8");
            assert(!pl.isMaster);
            assert(pl.segments.size() == 2);
            assert(pl.segments[0].key.uri == "skd://itunes.apple.com/test1");
            assert(pl.segments[0].initMap.valid && pl.segments[0].initMap.range.length == 600);
            assert(pl.segments[0].range.offset == 600 && pl.segments[0].range.length == 1000);
            assert(pl.segments[1].range.offset == 1600 && pl.segments[1].range.length == 1200);

            // 3. Parse AAC and ALAC synthetic encrypted fMP4 init + media segments
            auto aacInitBytes = readFileBytes(argv[2]);
            auto aacSegBytes = readFileBytes(argv[3]);
            unixnu::music::Fmp4InitInfo aacInit;
            assert(unixnu::music::parseFmp4InitSegment(aacInitBytes.data(), aacInitBytes.size(), &aacInit));
            assert(aacInit.origFormat == 0x6d703461u); // 'mp4a'
            assert(aacInit.schemeType == 0x63626332u); // 'cbc2'
            assert(!aacInit.esdsCookie.empty());
            unixnu::music::Fmp4SegmentInfo aacSeg;
            assert(unixnu::music::parseFmp4MediaSegment(aacSegBytes.data(), aacSegBytes.size(), aacInit, &aacSeg));
            assert(aacSeg.samples.size() >= 10);

            auto alacInitBytes = readFileBytes(argv[4]);
            auto alacSegBytes = readFileBytes(argv[5]);
            unixnu::music::Fmp4InitInfo alacInit;
            assert(unixnu::music::parseFmp4InitSegment(alacInitBytes.data(), alacInitBytes.size(), &alacInit));
            assert(alacInit.origFormat == 0x616c6163u); // 'alac'
            assert(alacInit.schemeType == 0x63626373u); // 'cbcs'
            assert(alacInit.alacCookie.size() == 24);
            unixnu::music::Fmp4SegmentInfo alacSeg;
            assert(unixnu::music::parseFmp4MediaSegment(alacSegBytes.data(), alacSegBytes.size(), alacInit, &alacSeg));
            assert(alacSeg.samples.size() >= 2);
            printf("PARSERS_OK aac=%zu alac=%zu\n", aacSeg.samples.size(), alacSeg.samples.size());
            return 0;
        }

        if (strcmp(mode, "ksm_policy") == 0) {
            const std::string enhanced = "https://play.itunes.apple.com/WebObjects/MZPlay.woa/music/fps";
            const std::string legacy = "https://play-edge.itunes.apple.com/WebObjects/MZPlayLocal.woa/wa/fpsRequest";

            // 1. Both enhanced-audio.hls-key-server-url and fps-request present: enhanced first with proto=1, lease=2.
            auto aBoth = unixnu::music::planFpsKsmAttempts("", enhanced, legacy, -1, 2);
            assert(aBoth.size() == 4);
            assert(aBoth[0].url == enhanced && aBoth[0].protocolType == 1 && aBoth[0].leaseActionType == 2);
            assert(aBoth[1].url == enhanced && aBoth[1].protocolType == 0 && aBoth[1].leaseActionType == 2);
            assert(aBoth[2].url == legacy && aBoth[2].protocolType == 0 && aBoth[2].leaseActionType == 2);
            assert(aBoth[3].url == legacy && aBoth[3].protocolType == 1 && aBoth[3].leaseActionType == 2);

            // 2. Empty bag falls back to kDefaultAppleFpsKsmUrl (MZPlay.woa/music/fps, proto=1, lease=2).
            auto aEmpty = unixnu::music::planFpsKsmAttempts("", "", "", -1, 2);
            assert(aEmpty.size() == 2);
            assert(aEmpty[0].url == enhanced && aEmpty[0].protocolType == 1 && aEmpty[0].leaseActionType == 2);
            assert(aEmpty[1].url == enhanced && aEmpty[1].protocolType == 0 && aEmpty[1].leaseActionType == 2);

            // 3. enhanced-audio absent, only fps-request present: fps-request first (proto=0), default MZPlay second.
            auto aLegacyOnly = unixnu::music::planFpsKsmAttempts("", "", legacy, -1, 2);
            assert(aLegacyOnly.size() == 4);
            assert(aLegacyOnly[0].url == legacy && aLegacyOnly[0].protocolType == 0 && aLegacyOnly[0].leaseActionType == 2);
            assert(aLegacyOnly[1].url == legacy && aLegacyOnly[1].protocolType == 1 && aLegacyOnly[1].leaseActionType == 2);
            assert(aLegacyOnly[2].url == enhanced && aLegacyOnly[2].protocolType == 1 && aLegacyOnly[2].leaseActionType == 2);
            assert(aLegacyOnly[3].url == enhanced && aLegacyOnly[3].protocolType == 0 && aLegacyOnly[3].leaseActionType == 2);

            // 4. Explicit req.ksmUrl takes precedence, deduplicates, and honors explicit proto/lease overrides.
            auto aExplicit = unixnu::music::planFpsKsmAttempts(enhanced, enhanced, legacy, 0, 0);
            assert(aExplicit.size() == 4);
            assert(aExplicit[0].url == enhanced && aExplicit[0].protocolType == 0 && aExplicit[0].leaseActionType == 0);
            assert(aExplicit[1].url == enhanced && aExplicit[1].protocolType == 1 && aExplicit[1].leaseActionType == 0);
            assert(aExplicit[2].url == legacy && aExplicit[2].protocolType == 0 && aExplicit[2].leaseActionType == 0);

            // 5. Fallback error classifier: non-transient KSM/CoreFP errors return 1, transient/offline return 0.
            assert(unixnu_music_bridge_is_fairplay_fallback_error_for_testing(
                       "ksm_fail_proto0_lease2_st0_ft0:domain=ICKeyServerError code=-1002 desc=\"Key server returned non-zero status\"") == 1);
            assert(unixnu_music_bridge_is_fairplay_fallback_error_for_testing(
                       "ksm_fail_proto1_lease2_st0_ft0:domain=ICError code=-7101 desc=\"Received HTTP error status code 400\"") == 1);
            assert(unixnu_music_bridge_is_fairplay_fallback_error_for_testing(
                       "ksm_fail_proto1_lease2_st0_ft0:domain=ICError code=-7102") == 1);
            assert(unixnu_music_bridge_is_fairplay_fallback_error_for_testing("ksm_http_status_400") == 1);
            assert(unixnu_music_bridge_is_fairplay_fallback_error_for_testing("ksm_http_status_500") == 1);
            assert(unixnu_music_bridge_is_fairplay_fallback_error_for_testing("kd_process_ckc_failed:-42650") == 1);
            assert(unixnu_music_bridge_is_fairplay_fallback_error_for_testing("missing_hls_url") == 1);
            assert(unixnu_music_bridge_is_fairplay_fallback_error_for_testing("ksm_objc_exception:NSInvalidArgumentException:bad") == 1);

            assert(unixnu_music_bridge_is_fairplay_fallback_error_for_testing("") == 0);
            assert(unixnu_music_bridge_is_fairplay_fallback_error_for_testing("cancelled") == 0);
            assert(unixnu_music_bridge_is_fairplay_fallback_error_for_testing("ksm_timeout") == 0);
            assert(unixnu_music_bridge_is_fairplay_fallback_error_for_testing("audio_renderer_failed") == 0);
            assert(unixnu_music_bridge_is_fairplay_fallback_error_for_testing("http_err:The Internet connection appears to be offline.") == 0);
            assert(unixnu_music_bridge_is_fairplay_fallback_error_for_testing("ksm_http_err:timed out") == 0);
            assert(unixnu_music_bridge_is_fairplay_fallback_error_for_testing(
                       "ksm_fail_proto1_lease2_st0_ft0:domain=ICError code=-7009 underlying=(domain=NSURLErrorDomain code=-1009)") == 0);

            // 6. extractSkdAssetAdamId: extract per-track p<digits> asset ID, ignore shared P000000000.
            assert(unixnu::music::extractSkdAssetAdamId("skd://itunes.apple.com/p1501184737/c6") == "1501184737");
            assert(unixnu::music::extractSkdAssetAdamId("skd://itunes.apple.com/P1390632966/s1/e1") == "1390632966");
            assert(unixnu::music::extractSkdAssetAdamId("skd://itunes.apple.com/P000000000/s1/e1").empty());
            assert(unixnu::music::extractSkdAssetAdamId("skd://test.apple.com/aac1").empty());
            assert(unixnu::music::extractSkdAssetAdamId("").empty());

            printf("KSM_POLICY_OK\n");
            return 0;
        }

        if (strcmp(mode, "backend_mode") == 0) {
            unixnu_music_bridge_install_for_testing();
            printf("BACKEND=%s\n", unixnu_music_bridge_backend_name_for_testing());
            unixnu_music_bridge_shutdown_for_testing();
            return 0;
        }

        if (strcmp(mode, "bridge_fairplay_e2e") == 0) {
            assert(argc >= 3);
            const char *m3u8Url = argv[2];
            unixnu_music_bridge_install_for_testing();
            assert(strcmp(unixnu_music_bridge_backend_name_for_testing(), "fairplay") == 0);
            assert(unixnu_music_bridge_spawned_chrome_pid_for_testing() == 0);

            ITMPAVItem *item = [[ITMPAVItem alloc] init];
            item.storeSubscriptionAdamID = 1440857786;
            item.durationFromExternalMetadata = 2.0;
            item.isHLSAsset = YES;
            item.sourceURLString = [NSString stringWithUTF8String:m3u8Url];
            [item createAVAsset];
            [item createAVPlayerItem];
            assert(item.hlsSetupCalls == 0);
            assert(item.itavAsset.loadOriginalCount == 0);

            AVQueuePlayer *qp = [AVQueuePlayer queuePlayerWithItems:@[item.playerItem]];
            [item _didBecomeActivePlayerItem];
            [qp play];

            uint64_t enq = 0;
            for (int i = 0; i < 80; ++i) {
                spinRunLoop(0.05);
                enq = unixnu_music_bridge_fairplay_enqueued_samples_for_testing();
                if (enq >= 10) break;
            }
            assert(enq >= 10);
            [qp setVolume:0.75f];
            [qp pause];
            spinRunLoop(0.15);
            [qp play];
            [qp seekToTime:CMTimeMakeWithSeconds(0.5, 1000) completionHandler:^(BOOL) {}];
            spinRunLoop(0.35);
            assert(unixnu_music_bridge_spawned_chrome_pid_for_testing() == 0);
            [[NSNotificationCenter defaultCenter] postNotificationName:@"NSApplicationWillTerminateNotification" object:nil];
            printf("BRIDGE_FP_E2E_OK enqueued=%llu\n", static_cast<unsigned long long>(enq));
            return 0;
        }

        if (strcmp(mode, "bridge_fairplay_error_releases_hold") == 0) {
            assert(argc >= 3);
            const char *m3u8Url = argv[2];
            unixnu_music_bridge_install_for_testing();
            assert(strcmp(unixnu_music_bridge_backend_name_for_testing(), "fairplay") == 0);

            ITMPAVItem *item = [[ITMPAVItem alloc] init];
            item.storeSubscriptionAdamID = 1440857789;
            item.durationFromExternalMetadata = 30.0;
            item.isHLSAsset = YES;
            item.sourceURLString = [NSString stringWithUTF8String:m3u8Url];
            [item createAVAsset];
            [item createAVPlayerItem];

            AVQueuePlayer *qp = [AVQueuePlayer queuePlayerWithItems:@[item.playerItem]];
            [item _didBecomeActivePlayerItem];
            [qp play];
            assert(unixnu_music_bridge_buffer_hold_active_for_testing() == 1);

            bool released = false;
            for (int i = 0; i < 80; ++i) {
                spinRunLoop(0.05);
                if (unixnu_music_bridge_buffer_hold_active_for_testing() == 0) {
                    released = true;
                    break;
                }
            }
            assert(released);
            // Under strict UNIXNU_MUSIC_BACKEND=fairplay, backend must NOT fall back to Widevine.
            assert(strcmp(unixnu_music_bridge_backend_name_for_testing(), "fairplay") == 0);
            [[NSNotificationCenter defaultCenter] postNotificationName:@"NSApplicationWillTerminateNotification" object:nil];
            printf("BRIDGE_FP_ERR_HOLD_RELEASED_OK\n");
            return 0;
        }

        if (strcmp(mode, "bridge_fairplay_auto_fallback_to_widevine") == 0) {
            assert(argc >= 3);
            const char *m3u8Url = argv[2];
            unixnu_music_bridge_install_for_testing();
            assert(strcmp(unixnu_music_bridge_backend_name_for_testing(), "fairplay") == 0);

            ITMPAVItem *item = [[ITMPAVItem alloc] init];
            item.storeSubscriptionAdamID = 6774736445;
            item.durationFromExternalMetadata = 180.0;
            item.isHLSAsset = YES;
            item.sourceURLString = [NSString stringWithUTF8String:m3u8Url];
            [item createAVAsset];
            [item createAVPlayerItem];

            AVQueuePlayer *qp = [AVQueuePlayer queuePlayerWithItems:@[item.playerItem]];
            [item _didBecomeActivePlayerItem];
            [qp setVolume:0.42f];
            [qp play];

            bool switched = false;
            for (int i = 0; i < 100; ++i) {
                spinRunLoop(0.05);
                if (strcmp(unixnu_music_bridge_backend_name_for_testing(), "widevine") == 0) {
                    switched = true;
                    break;
                }
            }
            assert(switched);
            // Allow fallback replay + CDP commands to settle, then verify mute, volume, seek, pause, play.
            spinRunLoop(0.6);
            [qp setVolume:0.0f];
            spinRunLoop(0.15);
            [qp setVolume:0.70f];
            spinRunLoop(0.15);
            [qp seekToTime:CMTimeMakeWithSeconds(1.5, 1000) completionHandler:^(BOOL) {}];
            spinRunLoop(0.2);
            [qp pause];
            spinRunLoop(0.2);
            [qp play];
            spinRunLoop(0.25);

            [[NSNotificationCenter defaultCenter] postNotificationName:@"NSApplicationWillTerminateNotification" object:nil];
            printf("BRIDGE_FP_AUTO_FALLBACK_OK\n");
            return 0;
        }

        if (strcmp(mode, "controller_alac") == 0) {
            assert(argc >= 6);
            unixnu::music::FairPlayConfig cfg;
            cfg.corefpSocketPath = argv[2];
            cfg.testCertUrl = argv[3];
            cfg.testKsmHttpUrl = argv[4];
            cfg.qualityPreference = "lossless";
            cfg.disableAudioOutputForTesting = true;
            unixnu::music::MusicFairPlayController ctrl(cfg);
            unixnu::music::FairPlayTrackRequest req;
            req.adamId = "1440857786";
            req.hlsUrl = argv[5];
            req.durationSec = 2.0;
            req.startTimeSec = 0.0;
            req.play = true;
            req.volume = 0.9;
            ctrl.loadPlay(req);
            for (int i = 0; i < 80; ++i) {
                usleep(50000);
                auto st = ctrl.getState();
                if (st.playbackState == "playing" && ctrl.enqueuedSamplesCountForTesting() >= 2) {
                    break;
                }
            }
            auto st = ctrl.getState();
            assert(st.playbackState == "playing" || st.playbackState == "ended");
            assert(ctrl.lastCodecForTesting() == "alac");
            assert(ctrl.decryptedSamplesCountForTesting() >= 2);
            assert(ctrl.enqueuedSamplesCountForTesting() >= 2);
            ctrl.shutdown();
            printf("ALAC_OK codec=%s dec=%llu enq=%llu\n",
                   ctrl.lastCodecForTesting().c_str(),
                   static_cast<unsigned long long>(ctrl.decryptedSamplesCountForTesting()),
                   static_cast<unsigned long long>(ctrl.enqueuedSamplesCountForTesting()));
            return 0;
        }

        if (strcmp(mode, "paused_renderer_no_deadlock") == 0) {
            // Regression for cd88bh Bug #1: execLoadPlay(start=0.0, play=0) against a renderer whose
            // paused buffer fills at 32 frames (< 1 full 43-frame AAC segment) must NOT deadlock!
            // Must transition cleanly to "paused", then drain remaining frames & pump segment 2 on play().
            assert(argc >= 6);
            unixnu::music::FairPlayConfig cfg;
            cfg.corefpSocketPath = argv[2];
            cfg.testCertUrl = argv[3];
            cfg.testKsmHttpUrl = argv[4];
            cfg.qualityPreference = "auto";
            cfg.disableAudioOutputForTesting = true;
            cfg.testRendererPausedFrameCap = 32;
            unixnu::music::MusicFairPlayController ctrl(cfg);
            unixnu::music::FairPlayTrackRequest req;
            req.adamId = "1667133819";
            req.hlsUrl = argv[5];
            req.durationSec = 2.0;
            req.startTimeSec = 0.0;
            req.play = false;
            req.volume = 0.8;
            ctrl.loadPlay(req);

            bool pausedReady = false;
            for (int i = 0; i < 40; ++i) {
                usleep(50000);
                auto st = ctrl.getState();
                if (st.playbackState == "paused" && st.nowPlayingId == "1667133819") {
                    pausedReady = true;
                    break;
                }
            }
            assert(pausedReady);
            uint64_t pausedEnq = ctrl.enqueuedSamplesCountForTesting();
            assert(pausedEnq == 32);

            // Now press play(): worker must immediately process Play, drain the remaining pending frames,
            // and pump segment 2 without wedging.
            ctrl.play();
            bool drainedMore = false;
            for (int i = 0; i < 80; ++i) {
                usleep(50000);
                auto st = ctrl.getState();
                if ((st.playbackState == "playing" || st.playbackState == "ended") &&
                    ctrl.enqueuedSamplesCountForTesting() >= 64) {
                    drainedMore = true;
                    break;
                }
            }
            assert(drainedMore);

            // Pause + seek(0.0) while paused must also complete promptly without deadlock.
            ctrl.pause();
            usleep(100000);
            ctrl.seek(0.0);
            bool seekPausedOk = false;
            for (int i = 0; i < 40; ++i) {
                usleep(50000);
                auto st = ctrl.getState();
                if (st.playbackState == "paused" && st.nowPlayingId == "1667133819") {
                    seekPausedOk = true;
                    break;
                }
            }
            assert(seekPausedOk);
            uint64_t finalEnq = ctrl.enqueuedSamplesCountForTesting();
            ctrl.shutdown();
            printf("PAUSED_NO_DEADLOCK_OK paused_enq=%llu final_enq=%llu\n",
                   static_cast<unsigned long long>(pausedEnq),
                   static_cast<unsigned long long>(finalEnq));
            return 0;
        }

        if (strcmp(mode, "multi_trun_and_traf_tests") == 0) {
            assert(argc >= 12);
            auto initBytes = readFileBytes(argv[2]);
            auto explicitSegBytes = readFileBytes(argv[3]);
            auto contigSegBytes = readFileBytes(argv[4]);
            auto multiTrafBytes = readFileBytes(argv[5]);
            auto badNegBytes = readFileBytes(argv[6]);
            auto badMinBytes = readFileBytes(argv[7]);
            auto badPastBytes = readFileBytes(argv[8]);
            auto badSizeBytes = readFileBytes(argv[9]);
            auto partialOobBytes = readFileBytes(argv[10]);
            auto absBaseBytes = readFileBytes(argv[11]);

            auto verifyFrameMarkers = [](const std::vector<uint8_t> &segBytes,
                                         const unixnu::music::Fmp4SegmentInfo &seg,
                                         size_t expectedCount,
                                         int64_t expectedBasePts,
                                         uint32_t expectedDur) {
                assert(seg.samples.size() == expectedCount);
                for (size_t i = 0; i < expectedCount; ++i) {
                    const auto &s = seg.samples[i];
                    assert(s.offset + s.size <= segBytes.size());
                    assert(s.size >= 8);
                    assert(s.durationTicks == expectedDur);
                    assert(s.ptsTicks == expectedBasePts + static_cast<int64_t>(i) * static_cast<int64_t>(expectedDur));
                    const uint8_t *p = segBytes.data() + s.offset;
                    assert(p[0] == 0xA5u);
                    assert(p[1] == static_cast<uint8_t>(i & 0xFFu));
                    uint16_t hdrLen = static_cast<uint16_t>((static_cast<uint16_t>(p[2]) << 8) | p[3]);
                    assert(hdrLen == s.size);
                    assert(p[s.size - 1] == static_cast<uint8_t>((i & 0xFFu) ^ 0xFFu));
                }
            };

            // 1. Multi-trak init: non-audio track 2 (mdhd=1000, trex=500/32) + audio track 7 (tkhd v1, mdhd=44100, trex=1024/0)
            unixnu::music::Fmp4InitInfo initInfo;
            assert(unixnu::music::parseFmp4InitSegment(initBytes.data(), initBytes.size(), &initInfo));
            assert(initInfo.origFormat == 0x6d703461u); // 'mp4a'
            assert(initInfo.schemeType == 0x63626373u); // 'cbcs'
            assert(initInfo.audioTrackId == 7u);
            assert(initInfo.mdhdTimescale == 44100u);
            assert(initInfo.trexDefaultDuration == 1024u);
            assert(initInfo.trexDefaultSize == 0u);

            // 2. Multi-trun explicit data_offset (with styp prefix and padding gaps between runs)
            unixnu::music::Fmp4SegmentInfo expSeg;
            assert(unixnu::music::parseFmp4MediaSegment(explicitSegBytes.data(), explicitSegBytes.size(), initInfo, &expSeg));
            assert(expSeg.hasTfdt && expSeg.firstTfdtTicks == 44100u);
            verifyFrameMarkers(explicitSegBytes, expSeg, 23u, 44100, 1024u);

            // 3. Multi-trun contiguous continuation (trun#0 explicit, trun#1 omitted data_offset, trun#2 explicit after gap)
            unixnu::music::Fmp4SegmentInfo contigSeg;
            assert(unixnu::music::parseFmp4MediaSegment(contigSegBytes.data(), contigSegBytes.size(), initInfo, &contigSeg));
            assert(contigSeg.hasTfdt && contigSeg.firstTfdtTicks == 10240u);
            verifyFrameMarkers(contigSegBytes, contigSeg, 18u, 10240, 1024u);

            // 4. Multi-traf filtering in both orders (track 2 metadata + track 7 audio across two moof+mdat pairs)
            unixnu::music::Fmp4SegmentInfo mtSeg;
            assert(unixnu::music::parseFmp4MediaSegment(multiTrafBytes.data(), multiTrafBytes.size(), initInfo, &mtSeg));
            assert(mtSeg.hasTfdt && mtSeg.firstTfdtTicks == 88200u);
            verifyFrameMarkers(multiTrafBytes, mtSeg, 10u, 88200, 1024u);

            // 5. Negative / INT32_MIN / OOB / overflow trun bounds safety
            unixnu::music::Fmp4SegmentInfo badSeg;
            assert(!unixnu::music::parseFmp4MediaSegment(badNegBytes.data(), badNegBytes.size(), initInfo, &badSeg));
            assert(badSeg.samples.empty());
            assert(!unixnu::music::parseFmp4MediaSegment(badMinBytes.data(), badMinBytes.size(), initInfo, &badSeg));
            assert(badSeg.samples.empty());
            assert(!unixnu::music::parseFmp4MediaSegment(badPastBytes.data(), badPastBytes.size(), initInfo, &badSeg));
            assert(badSeg.samples.empty());
            assert(!unixnu::music::parseFmp4MediaSegment(badSizeBytes.data(), badSizeBytes.size(), initInfo, &badSeg));
            assert(badSeg.samples.empty());

            // 6. Partial OOB trun: trun#0 valid (3 frames), trun#1 OOB, trun#2 omitted data_offset -> ONLY 3 frames
            unixnu::music::Fmp4SegmentInfo partSeg;
            assert(unixnu::music::parseFmp4MediaSegment(partialOobBytes.data(), partialOobBytes.size(), initInfo, &partSeg));
            verifyFrameMarkers(partialOobBytes, partSeg, 3u, 0, 1024u);

            // 7. File-absolute base_data_offset (> segment len) in HLS byte-range subsegment -> moof-relative fallback
            unixnu::music::Fmp4SegmentInfo absSeg;
            assert(unixnu::music::parseFmp4MediaSegment(absBaseBytes.data(), absBaseBytes.size(), initInfo, &absSeg));
            verifyFrameMarkers(absBaseBytes, absSeg, 6u, 20480, 1024u);

            printf("MULTI_TRUN_TRAF_OK exp=%zu contig=%zu mt=%zu part=%zu abs=%zu\n",
                   expSeg.samples.size(), contigSeg.samples.size(), mtSeg.samples.size(),
                   partSeg.samples.size(), absSeg.samples.size());
            return 0;
        }

        if (strcmp(mode, "key_cache_and_flush_guard_tests") == 0) {
            assert(argc >= 8);
            const char *sockPath = argv[2];
            const char *certUrl = argv[3];
            const char *ksmUrl = argv[4];
            const char *m3u8TwoKey = argv[5];
            const char *m3u8FiveKey = argv[6];
            const char *flushLogPath = argv[7];

            // 1. Pure recordAutoFlushAndCheckLoop checks
            {
                std::deque<unixnu::music::AutoFlushEvent> hist;
                for (int i = 0; i < 6; ++i) {
                    assert(!unixnu::music::recordAutoFlushAndCheckLoop(hist, 10.0 + i * 0.5, 5.0 + i * 0.1));
                }
                // 7th flush within 10s with only 1.0s net progress (< 2.0s) trips breaker
                assert(unixnu::music::recordAutoFlushAndCheckLoop(hist, 13.0, 6.0));
            }
            {
                std::deque<unixnu::music::AutoFlushEvent> hist;
                // 7 flushes within 10s with >= 2.0s net media progress does NOT trip at 7
                for (int i = 0; i < 7; ++i) {
                    assert(!unixnu::music::recordAutoFlushAndCheckLoop(hist, 10.0 + i * 0.6, 1.0 + i * 0.5));
                }
                // Pushing past 12 flushes within 10s trips hard storm cap even with progress
                for (int i = 7; i < 12; ++i) {
                    assert(!unixnu::music::recordAutoFlushAndCheckLoop(hist, 10.0 + i * 0.6, 1.0 + i * 0.5));
                }
                assert(unixnu::music::recordAutoFlushAndCheckLoop(hist, 17.5, 8.0));
            }
            {
                std::deque<unixnu::music::AutoFlushEvent> hist;
                // Sparse route switches (1 every 3s -> <= 4 in any 10s window) never trip
                for (int i = 0; i < 15; ++i) {
                    assert(!unixnu::music::recordAutoFlushAndCheckLoop(hist, i * 3.0, 2.0));
                }
            }
            assert(!unixnu::music::isFairPlayFallbackWorthyError("audio_renderer_flush_loop"));

            // 2. Per-track 2-key cache across seek + automatic flushes (zero redundant KSM exchanges)
            {
                unixnu::music::FairPlayConfig cfg;
                cfg.corefpSocketPath = sockPath;
                cfg.testCertUrl = certUrl;
                cfg.testKsmHttpUrl = ksmUrl;
                cfg.qualityPreference = "auto";
                cfg.disableAudioOutputForTesting = true;
                unixnu::music::MusicFairPlayController ctrl(cfg);
                unixnu::music::FairPlayTrackRequest req;
                req.adamId = "1064019695";
                req.hlsUrl = m3u8TwoKey;
                req.durationSec = 2.0;
                req.startTimeSec = 0.0;
                req.play = true;
                req.volume = 0.8;
                ctrl.loadPlay(req);

                bool pumpedBoth = false;
                for (int i = 0; i < 100; ++i) {
                    usleep(40000);
                    if (ctrl.cachedKeyCountForTesting() == 2 && ctrl.enqueuedSamplesCountForTesting() >= 80) {
                        pumpedBoth = true;
                        break;
                    }
                }
                assert(pumpedBoth);

                uint64_t beforeSeek = ctrl.enqueuedSamplesCountForTesting();
                ctrl.seek(0.0);
                bool rePumped = false;
                for (int i = 0; i < 100; ++i) {
                    usleep(40000);
                    if (ctrl.enqueuedSamplesCountForTesting() >= beforeSeek + 80) {
                        rePumped = true;
                        break;
                    }
                }
                assert(rePumped);
                assert(ctrl.cachedKeyCountForTesting() == 2);

                uint64_t beforeFlush = ctrl.enqueuedSamplesCountForTesting();
                ctrl.simulateAutoFlushForTesting(0.25);
                bool flushedOnce = false;
                for (int i = 0; i < 100; ++i) {
                    usleep(40000);
                    if (ctrl.enqueuedSamplesCountForTesting() >= beforeFlush + 30) {
                        flushedOnce = true;
                        break;
                    }
                }
                assert(flushedOnce);
                assert(ctrl.getState().playbackState == "playing" || ctrl.getState().playbackState == "ended");
                ctrl.shutdown();
            }

            // 3. 5-key LRU eviction bound (cachedKeyCount capped at 4)
            {
                unixnu::music::FairPlayConfig cfg;
                cfg.corefpSocketPath = sockPath;
                cfg.testCertUrl = certUrl;
                cfg.testKsmHttpUrl = ksmUrl;
                cfg.qualityPreference = "auto";
                cfg.disableAudioOutputForTesting = true;
                unixnu::music::MusicFairPlayController ctrl(cfg);
                unixnu::music::FairPlayTrackRequest req;
                req.adamId = "1064019696";
                req.hlsUrl = m3u8FiveKey;
                req.durationSec = 5.0;
                req.startTimeSec = 0.0;
                req.play = true;
                req.volume = 0.8;
                ctrl.loadPlay(req);

                bool pumpedFive = false;
                for (int i = 0; i < 120; ++i) {
                    usleep(40000);
                    if (ctrl.enqueuedSamplesCountForTesting() >= 200) {
                        pumpedFive = true;
                        break;
                    }
                }
                assert(pumpedFive);
                assert(ctrl.cachedKeyCountForTesting() == 4);
                ctrl.shutdown();
            }

            // 4. End-to-end flush-loop circuit breaker using simulateAutoFlushForTesting
            {
                unixnu::music::FairPlayConfig cfg;
                cfg.corefpSocketPath = sockPath;
                cfg.testCertUrl = certUrl;
                cfg.testKsmHttpUrl = ksmUrl;
                cfg.logPath = flushLogPath;
                cfg.qualityPreference = "auto";
                cfg.disableAudioOutputForTesting = true;
                unixnu::music::MusicFairPlayController ctrl(cfg);
                unixnu::music::FairPlayTrackRequest req;
                req.adamId = "1064019697";
                req.hlsUrl = m3u8TwoKey;
                req.durationSec = 20.0;
                req.startTimeSec = 0.0;
                req.play = true;
                req.volume = 0.8;
                ctrl.loadPlay(req);

                bool playing = false;
                for (int i = 0; i < 100; ++i) {
                    usleep(40000);
                    auto st = ctrl.getState();
                    if (st.playbackState == "playing" && ctrl.cachedKeyCountForTesting() == 2 &&
                        ctrl.enqueuedSamplesCountForTesting() >= 80) {
                        playing = true;
                        break;
                    }
                }
                assert(playing);

                // First flush at 0.25s recovers cleanly and logs (flushTime)
                uint64_t enqBefore = ctrl.enqueuedSamplesCountForTesting();
                ctrl.simulateAutoFlushForTesting(0.25);
                bool recovered = false;
                for (int i = 0; i < 80; ++i) {
                    usleep(30000);
                    if (ctrl.enqueuedSamplesCountForTesting() > enqBefore) {
                        recovered = true;
                        break;
                    }
                }
                assert(recovered);
                assert(ctrl.getState().playbackState == "playing");

                // 6 more rapid flushes stuck at 0.30s -> 7th flush within 10s with 0.05s progress trips breaker!
                bool tripped = false;
                for (int f = 0; f < 10 && !tripped; ++f) {
                    uint64_t prevEnq = ctrl.enqueuedSamplesCountForTesting();
                    ctrl.simulateAutoFlushForTesting(0.30);
                    for (int w = 0; w < 60; ++w) {
                        usleep(25000);
                        auto st = ctrl.getState();
                        if (st.playbackState == "error" && st.error == "audio_renderer_flush_loop") {
                            tripped = true;
                            break;
                        }
                        if (ctrl.enqueuedSamplesCountForTesting() > prevEnq) {
                            break;
                        }
                    }
                }
                assert(tripped);
                uint64_t enqAtTrip = ctrl.enqueuedSamplesCountForTesting();
                ctrl.simulateAutoFlushForTesting(0.30);
                usleep(200000);
                auto finalSt = ctrl.getState();
                assert(finalSt.playbackState == "error");
                assert(finalSt.error == "audio_renderer_flush_loop");
                assert(ctrl.enqueuedSamplesCountForTesting() == enqAtTrip);
                ctrl.shutdown();
            }

            printf("KEY_CACHE_AND_FLUSH_GUARD_OK\n");
            return 0;
        }
    }
    return 2;
}
"""


ITUNESCLOUD_KSM_HARNESS_MM = r"""
#import <AVFoundation/AVFoundation.h>
#import <CoreMedia/CoreMedia.h>
#import <Foundation/Foundation.h>
#include "MusicFairPlayController.hpp"
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <atomic>
#include <mutex>
#include <string>

extern "C" void unixnu_music_bridge_install_for_testing(void);
extern "C" const char *unixnu_music_bridge_backend_name_for_testing(void);

@interface ITAVAsset : NSObject
@property (nonatomic, copy) NSString *assetURL;
@property (nonatomic, strong) NSDictionary *hlsMetadataDict;
@property (nonatomic, strong) AVURLAsset *avAsset;
- (void)loadAVAsset;
@end
@implementation ITAVAsset
- (AVURLAsset *)avAsset {
    if (!_avAsset) [self loadAVAsset];
    return _avAsset;
}
- (void)loadAVAsset {
    if (self.assetURL.length > 0) {
        NSURL *u = [NSURL URLWithString:self.assetURL];
        if (u) self.avAsset = [AVURLAsset URLAssetWithURL:u options:nil];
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
}
- (void)prepareProtectedContent {}
- (void)createAVAsset {
    self.itavAsset = [[ITAVAsset alloc] init];
    self.itavAsset.assetURL = self.sourceURLString;
    AVURLAsset *a = [self.itavAsset avAsset];
    if (self.isHLSAsset) [self setupForHLSStreaming:a contentKeyStore:nil isOfflineHLS:NO];
    self.asset = a;
}
- (void)createAVPlayerItem {
    self.playerItem = [AVPlayerItem playerItemWithAsset:self.asset];
}
- (void)_didBecomeActivePlayerItem {}
- (void)_didResignActivePlayerItem {}
@end

static std::atomic<int> gSetITunesStoreCalls{0};
static std::atomic<int> gSetITunesStoreLastVal{-1};
static std::atomic<int> gSetGuidCalls{0};
static std::atomic<int> gSetGuidLastVal{-1};
static std::atomic<int> gPerformCalls{0};
static std::atomic<int> gMissingUrl7101Count{0};
static std::atomic<int> gBagQueryCount{0};
static std::atomic<int> gBagContextNonNilCount{0};
static std::atomic<bool> gThrowInPerform{false};
static std::atomic<bool> gReturnSyntheticError{false};
static std::atomic<bool> gBagReturnEmpty{false};
static std::atomic<bool> gBagProvideNestedEnhanced{false};
static std::atomic<bool> gBagProvideFlatEnhanced{false};
static std::atomic<bool> gRejectEnhancedAndAcceptLegacyProto0{false};
static std::atomic<bool> gRejectAllWith1002And7101{false};
static std::atomic<bool> gPerTrack1003RequireGuidAndAssetAdamId{false};
static std::atomic<bool> gRejectPerTrackAlways1003{false};
static std::mutex gCaptureMu;
static std::string gBagCertUrl;
static std::string gBagEnhancedKsmUrl;
static std::string gBagKsmUrl;
static std::string gLastCertUrl;
static std::string gLastKsmUrl;
static int64_t gLastProto = -1;
static int64_t gLastLease = -1;
struct AttemptRecord {
    std::string ksmUrl;
    std::string uri;
    int64_t adamId;
    int64_t proto;
    int64_t lease;
    bool includeGuid;
};
static std::vector<AttemptRecord> gAttempts;

@interface ICUserIdentity : NSObject
+ (instancetype)activeAccount;
@end
@implementation ICUserIdentity
+ (instancetype)activeAccount { return [[self alloc] init]; }
@end

@interface ICStoreRequestContext : NSObject
@property (nonatomic, strong) id identity;
- (instancetype)initWithIdentity:(id)ident;
@end
@implementation ICStoreRequestContext
- (instancetype)initWithIdentity:(id)ident {
    self = [super init];
    if (self) _identity = ident;
    return self;
}
@end

@interface ICURLBagEnhancedAudioConfiguration : NSObject
@property (nonatomic, copy) NSURL *keyServerURL;
@property (nonatomic, copy) NSURL *certificateURL;
@end
@implementation ICURLBagEnhancedAudioConfiguration
@end

@interface ICURLBag : NSObject
@property (nonatomic, copy) NSDictionary<NSString *, id> *urls;
@property (nonatomic, copy) NSDictionary<NSString *, NSDictionary *> *dicts;
@property (nonatomic, strong) ICURLBagEnhancedAudioConfiguration *enhancedAudioConfiguration;
- (id)urlForBagKey:(NSString *)key;
- (id)dictionaryForBagKey:(NSString *)key;
@end
@implementation ICURLBag
- (id)urlForBagKey:(NSString *)key {
    return self.urls[key];
}
- (id)dictionaryForBagKey:(NSString *)key {
    return self.dicts[key];
}
@end

@interface ICURLBagProvider : NSObject
+ (instancetype)sharedBagProvider;
- (void)getBagForRequestContext:(id)ctx withCompletionHandler:(void (^)(id bag, NSError *err))handler;
@end
@implementation ICURLBagProvider
+ (instancetype)sharedBagProvider {
    static ICURLBagProvider *shared = nil;
    static dispatch_once_t once;
    dispatch_once(&once, ^{ shared = [[ICURLBagProvider alloc] init]; });
    return shared;
}
- (void)getBagForRequestContext:(id)ctx withCompletionHandler:(void (^)(id bag, NSError *err))handler {
    gBagQueryCount.fetch_add(1);
    if (ctx != nil) {
        gBagContextNonNilCount.fetch_add(1);
    }
    ICURLBag *bag = [[ICURLBag alloc] init];
    if (!gBagReturnEmpty.load()) {
        std::string certS, enhS, ksmS;
        {
            std::lock_guard<std::mutex> lk(gCaptureMu);
            certS = gBagCertUrl;
            enhS = gBagEnhancedKsmUrl;
            ksmS = gBagKsmUrl;
        }
        NSMutableDictionary<NSString *, id> *d = [NSMutableDictionary dictionary];
        NSMutableDictionary<NSString *, NSDictionary *> *dicts = [NSMutableDictionary dictionary];
        if (!certS.empty()) {
            NSURL *u = [NSURL URLWithString:[NSString stringWithUTF8String:certS.c_str()]];
            if (u) d[@"fps-cert"] = u;
        }
        if (!ksmS.empty()) {
            NSURL *u = [NSURL URLWithString:[NSString stringWithUTF8String:ksmS.c_str()]];
            if (u) d[@"fps-request"] = u;
        }
        if (!enhS.empty()) {
            NSURL *eu = [NSURL URLWithString:[NSString stringWithUTF8String:enhS.c_str()]];
            if (gBagProvideNestedEnhanced.load() && eu) {
                ICURLBagEnhancedAudioConfiguration *ea = [[ICURLBagEnhancedAudioConfiguration alloc] init];
                ea.keyServerURL = eu;
                bag.enhancedAudioConfiguration = ea;
                dicts[@"enhanced-audio"] = @{@"hls-key-server-url": eu.absoluteString};
            }
            if (gBagProvideFlatEnhanced.load() && eu) {
                d[@"enhanced-audio.hls-key-server-url"] = eu;
            }
        }
        bag.urls = d;
        bag.dicts = dicts;
    } else {
        bag.urls = @{};
        bag.dicts = @{};
    }
    if (handler) handler(bag, nil);
}
@end

@interface ICSecureKeyDeliveryResponse : NSObject
@property (nonatomic, copy) NSData *contentKeyContextData;
@property (nonatomic, assign) int64_t status;
@property (nonatomic, assign) int64_t failureType;
@property (nonatomic, strong) NSError *serverError;
@end
@implementation ICSecureKeyDeliveryResponse
@end

// Mirrors macOS 27.3 iTunesCloud.framework property signature:
//   prop ITunesStoreRequest : TB,N,GisITunesStoreRequest,V_ITunesStoreRequest
// Selector for setter is setITunesStoreRequest:, NOT setIsITunesStoreRequest:.
@interface ICSecureKeyDeliveryRequest : NSObject
@property (nonatomic, copy) NSNumber *adamID;
@property (nonatomic, copy) NSString *contentURI;
@property (nonatomic, copy) NSURL *certificateURL;
@property (nonatomic, copy) NSURL *keyServerURL;
@property (nonatomic, assign) BOOL shouldIncludeDeviceGUID;
@property (nonatomic, assign, getter=isITunesStoreRequest) BOOL ITunesStoreRequest;
@property (nonatomic, assign) int64_t requestProtocolType;
@property (nonatomic, assign) int64_t leaseActionType;
@property (nonatomic, strong) id requestContext;
@property (nonatomic, copy) NSData *serverPlaybackContextData;
- (instancetype)initWithRequestContext:(id)ctx serverPlaybackContextData:(NSData *)spc;
- (void)performWithResponseHandler:(void (^)(ICSecureKeyDeliveryResponse *resp, NSError *err))handler;
@end

@implementation ICSecureKeyDeliveryRequest
- (instancetype)initWithRequestContext:(id)ctx serverPlaybackContextData:(NSData *)spc {
    self = [super init];
    if (self) {
        _requestContext = ctx;
        _serverPlaybackContextData = [spc copy];
    }
    return self;
}
- (void)setITunesStoreRequest:(BOOL)val {
    _ITunesStoreRequest = val;
    gSetITunesStoreCalls.fetch_add(1);
    gSetITunesStoreLastVal.store(val ? 1 : 0);
}
- (void)setShouldIncludeDeviceGUID:(BOOL)val {
    _shouldIncludeDeviceGUID = val;
    gSetGuidCalls.fetch_add(1);
    gSetGuidLastVal.store(val ? 1 : 0);
}
- (void)performWithResponseHandler:(void (^)(ICSecureKeyDeliveryResponse *resp, NSError *err))handler {
    gPerformCalls.fetch_add(1);
    std::string curKsm;
    std::string curUri;
    int64_t curAdam = self.adamID ? self.adamID.longLongValue : 0;
    {
        std::lock_guard<std::mutex> lk(gCaptureMu);
        gLastCertUrl = (self.certificateURL && self.certificateURL.absoluteString.UTF8String)
                           ? self.certificateURL.absoluteString.UTF8String
                           : "";
        gLastKsmUrl = (self.keyServerURL && self.keyServerURL.absoluteString.UTF8String)
                          ? self.keyServerURL.absoluteString.UTF8String
                          : "";
        curKsm = gLastKsmUrl;
        curUri = (self.contentURI && self.contentURI.UTF8String) ? self.contentURI.UTF8String : "";
        gLastProto = self.requestProtocolType;
        gLastLease = self.leaseActionType;
        gAttempts.push_back({gLastKsmUrl, curUri, curAdam, self.requestProtocolType, self.leaseActionType,
                             self.shouldIncludeDeviceGUID ? true : false});
    }
    if (gThrowInPerform.load()) {
        @throw [NSException exceptionWithName:NSInvalidArgumentException
                                       reason:@"synthetic_ksm_exception"
                                     userInfo:nil];
    }
    // Mirror real macOS 27.3 iTunesCloud behavior: reject missing certificateURL or keyServerURL with ICError -7101.
    if (!self.certificateURL || !self.keyServerURL) {
        gMissingUrl7101Count.fetch_add(1);
        NSError *missingErr = [NSError errorWithDomain:@"ICError"
                                                  code:-7101
                                              userInfo:@{
                                                  NSLocalizedDescriptionKey: @"Missing certificate URL or key server URL",
                                                  @"NSDebugDescription": @"Missing certificate URL or key server URL",
                                              }];
        if (handler) handler(nil, missingErr);
        return;
    }
    if (gPerTrack1003RequireGuidAndAssetAdamId.load()) {
        // Mirror MZPlay.woa/music/fps: shared P000000000/s1/e1 succeeds; per-track p1501184737/c6
        // requires shouldIncludeDeviceGUID=YES, proto=1, and adamID==1501184737 (returns -1003 otherwise).
        if (curUri.find("p1501184737/c6") != std::string::npos) {
            if (!self.shouldIncludeDeviceGUID || self.requestProtocolType != 1 || curAdam != 1501184737) {
                NSError *err1003 = [NSError errorWithDomain:@"ICKeyServerError"
                                                       code:-1003
                                                   userInfo:@{NSLocalizedDescriptionKey: @"Key server returned non-zero status in response"}];
                if (handler) handler(nil, err1003);
                return;
            }
        }
    }
    if (gRejectPerTrackAlways1003.load()) {
        if (curUri.find("p1501184737/c6") != std::string::npos) {
            NSError *err1003 = [NSError errorWithDomain:@"ICKeyServerError"
                                                   code:-1003
                                               userInfo:@{NSLocalizedDescriptionKey: @"Key server returned non-zero status in response"}];
            if (handler) handler(nil, err1003);
            return;
        }
    }
    if (gRejectAllWith1002And7101.load()) {
        NSError *err = nil;
        if (self.requestProtocolType == 0) {
            err = [NSError errorWithDomain:@"ICKeyServerError"
                                      code:-1002
                                  userInfo:@{NSLocalizedDescriptionKey: @"Key server returned non-zero status in response"}];
        } else {
            err = [NSError errorWithDomain:@"ICError"
                                      code:-7101
                                  userInfo:@{NSLocalizedDescriptionKey: @"Received HTTP error status code 400"}];
        }
        if (handler) handler(nil, err);
        return;
    }
    if (gRejectEnhancedAndAcceptLegacyProto0.load()) {
        if (curKsm.find("/music/fps") != std::string::npos) {
            NSError *rej = [NSError errorWithDomain:@"ICKeyServerError"
                                               code:-1002
                                           userInfo:@{NSLocalizedDescriptionKey: @"Key server returned non-zero status in response"}];
            if (handler) handler(nil, rej);
            return;
        }
        if (self.requestProtocolType != 0) {
            NSError *badProto = [NSError errorWithDomain:@"ICError"
                                                    code:-7101
                                                userInfo:@{NSLocalizedDescriptionKey: @"Received HTTP error status code 400"}];
            if (handler) handler(nil, badProto);
            return;
        }
    }
    if (gReturnSyntheticError.load()) {
        NSError *under = [NSError errorWithDomain:@"NSURLErrorDomain"
                                             code:-1009
                                         userInfo:@{NSLocalizedDescriptionKey: @"offline_underlying"}];
        NSError *synth = [NSError errorWithDomain:@"ICError"
                                             code:-7009
                                         userInfo:@{
                                             NSLocalizedDescriptionKey: @"Synthetic KSM failure",
                                             @"NSDebugDescription": @"synthetic_ksm_debug_detail",
                                             NSUnderlyingErrorKey: under,
                                         }];
        if (handler) handler(nil, synth);
        return;
    }
    ICSecureKeyDeliveryResponse *resp = [[ICSecureKeyDeliveryResponse alloc] init];
    resp.status = 0;
    resp.failureType = 0;
    resp.contentKeyContextData = [@"MOCK_IC_CKC_PAYLOAD" dataUsingEncoding:NSUTF8StringEncoding];
    if (handler) handler(resp, nil);
}
@end

int main(int argc, char **argv) {
    @autoreleasepool {
        assert(argc >= 6);
        const char *mode = argv[1];
        unixnu::music::FairPlayConfig cfg;
        cfg.corefpSocketPath = argv[2];
        // Leave testKsmHttpUrl EMPTY to exercise Path 2 (native ICSecureKeyDeliveryRequest)!
        cfg.qualityPreference = "auto";
        cfg.disableAudioOutputForTesting = true;
        cfg.logPath = argv[5];

        {
            std::lock_guard<std::mutex> lk(gCaptureMu);
            gBagCertUrl = argv[3];
            gBagEnhancedKsmUrl = "https://play.itunes.apple.com/WebObjects/MZPlay.woa/music/fps";
            gBagKsmUrl = "https://bag-ksm.example.apple.com/wa/fpsRequest";
            gAttempts.clear();
        }
        gBagProvideNestedEnhanced.store(false);
        gBagProvideFlatEnhanced.store(false);
        gRejectEnhancedAndAcceptLegacyProto0.store(false);
        gRejectAllWith1002And7101.store(false);
        gPerTrack1003RequireGuidAndAssetAdamId.store(false);
        gRejectPerTrackAlways1003.store(false);

        if (strcmp(mode, "per_track_1003_retry_with_guid") == 0) {
            // Regression for cd88bh Bug #2: segment 0 uses P000000000/s1/e1, segment 1 rotates to
            // skd://itunes.apple.com/p1501184737/c6 on adamId=1537336695. Must set shouldIncludeDeviceGUID=YES
            // and retry -1003 with adamID=1501184737, decrypting both segments cleanly!
            gThrowInPerform.store(false);
            gReturnSyntheticError.store(false);
            gBagReturnEmpty.store(false);
            gBagProvideNestedEnhanced.store(true);
            gPerTrack1003RequireGuidAndAssetAdamId.store(true);
            unixnu::music::MusicFairPlayController ctrl(cfg);
            unixnu::music::FairPlayTrackRequest req;
            req.adamId = "1537336695";
            req.hlsUrl = argv[4];
            req.certUrl = argv[3];
            req.isStoreKeyServer = true;
            req.durationSec = 2.0;
            req.play = true;
            ctrl.loadPlay(req);
            for (int i = 0; i < 80; ++i) {
                usleep(50000);
                auto st = ctrl.getState();
                if ((st.playbackState == "playing" || st.playbackState == "ended") &&
                    ctrl.enqueuedSamplesCountForTesting() >= 80) {
                    break;
                }
            }
            auto st = ctrl.getState();
            assert(st.playbackState == "playing" || st.playbackState == "ended");
            assert(ctrl.enqueuedSamplesCountForTesting() >= 80);
            assert(gSetGuidCalls.load() >= 3);
            assert(gSetGuidLastVal.load() == 1);
            {
                std::lock_guard<std::mutex> lk(gCaptureMu);
                assert(gAttempts.size() == 3);
                assert(gAttempts[0].uri == "skd://itunes.apple.com/P000000000/s1/e1" &&
                       gAttempts[0].adamId == 1537336695 && gAttempts[0].proto == 1 && gAttempts[0].includeGuid);
                assert(gAttempts[1].uri == "skd://itunes.apple.com/p1501184737/c6" &&
                       gAttempts[1].adamId == 1537336695 && gAttempts[1].proto == 1 && gAttempts[1].includeGuid);
                assert(gAttempts[2].uri == "skd://itunes.apple.com/p1501184737/c6" &&
                       gAttempts[2].adamId == 1501184737 && gAttempts[2].proto == 1 && gAttempts[2].includeGuid);
            }
            ctrl.shutdown();
            printf("IC_PER_TRACK_1003_RETRY_OK attempts=%zu enq=%llu guid_calls=%d\n",
                   gAttempts.size(), static_cast<unsigned long long>(ctrl.enqueuedSamplesCountForTesting()),
                   gSetGuidCalls.load());
            return 0;
        }

        if (strcmp(mode, "bg_pump_error_no_spam") == 0) {
            // Regression for cd88bh Bug #2b: after background segment 1 fails SKD, runLoop() must halt
            // background pumping so zero duplicate SKD calls fire while MusicBridge handles the error.
            gThrowInPerform.store(false);
            gReturnSyntheticError.store(false);
            gBagReturnEmpty.store(false);
            gBagProvideNestedEnhanced.store(true);
            gRejectPerTrackAlways1003.store(true);
            unixnu::music::MusicFairPlayController ctrl(cfg);
            unixnu::music::FairPlayTrackRequest req;
            req.adamId = "1537336695";
            req.hlsUrl = argv[4];
            req.certUrl = argv[3];
            req.isStoreKeyServer = true;
            req.durationSec = 2.0;
            req.play = true;
            ctrl.loadPlay(req);
            for (int i = 0; i < 80; ++i) {
                usleep(50000);
                auto st = ctrl.getState();
                if (st.playbackState == "error" && !st.error.empty()) {
                    break;
                }
            }
            auto st = ctrl.getState();
            assert(st.playbackState == "error");
            assert(st.error.find("code=-1003") != std::string::npos);
            int callsAtErr = gPerformCalls.load();
            assert(callsAtErr == 6); // seg0(1) + seg1(MZPlay proto1 primary + alt + proto0 + fpsRequest proto0 + proto1 = 5)
            // Wait across multiple 120ms runLoop ticks: zero additional SKD calls may occur!
            usleep(500000);
            assert(gPerformCalls.load() == callsAtErr);
            ctrl.shutdown();
            printf("IC_BG_ERR_NO_SPAM_OK calls=%d\n", callsAtErr);
            return 0;
        }

        if (strcmp(mode, "bridge_ic_1002_auto_fallback") == 0) {
            // Live #91 failure reproduction through full MusicBridge + ICSecureKeyDeliveryRequest:
            // All 4 KSM attempts (enhanced proto 1/0 + fps-request proto 0/1) reject with -1002 / -7101 ->
            // MusicBridge automatically falls back to Widevine EME in auto mode with volume preserved.
            gThrowInPerform.store(false);
            gReturnSyntheticError.store(false);
            gBagReturnEmpty.store(false);
            gBagProvideNestedEnhanced.store(true);
            gRejectAllWith1002And7101.store(true);

            unixnu_music_bridge_install_for_testing();
            assert(strcmp(unixnu_music_bridge_backend_name_for_testing(), "fairplay") == 0);

            ITMPAVItem *item = [[ITMPAVItem alloc] init];
            item.storeSubscriptionAdamID = 905221558;
            item.durationFromExternalMetadata = 200.0;
            item.isHLSAsset = YES;
            item.sourceURLString = [NSString stringWithUTF8String:argv[4]];
            [item createAVAsset];
            [item createAVPlayerItem];

            AVQueuePlayer *qp = [AVQueuePlayer queuePlayerWithItems:@[item.playerItem]];
            [item _didBecomeActivePlayerItem];
            [qp setVolume:0.55f];
            [qp play];

            bool switched = false;
            for (int i = 0; i < 120; ++i) {
                [[NSRunLoop currentRunLoop] runUntilDate:[NSDate dateWithTimeIntervalSinceNow:0.05]];
                if (strcmp(unixnu_music_bridge_backend_name_for_testing(), "widevine") == 0) {
                    switched = true;
                    break;
                }
            }
            assert(switched);
            [[NSRunLoop currentRunLoop] runUntilDate:[NSDate dateWithTimeIntervalSinceNow:0.6]];
            {
                std::lock_guard<std::mutex> lk(gCaptureMu);
                assert(gAttempts.size() == 4);
                assert(gAttempts[0].ksmUrl == "https://play.itunes.apple.com/WebObjects/MZPlay.woa/music/fps" &&
                       gAttempts[0].proto == 1 && gAttempts[0].lease == 2);
                assert(gAttempts[1].ksmUrl == "https://play.itunes.apple.com/WebObjects/MZPlay.woa/music/fps" &&
                       gAttempts[1].proto == 0 && gAttempts[1].lease == 2);
                assert(gAttempts[2].ksmUrl == "https://bag-ksm.example.apple.com/wa/fpsRequest" &&
                       gAttempts[2].proto == 0 && gAttempts[2].lease == 2);
                assert(gAttempts[3].ksmUrl == "https://bag-ksm.example.apple.com/wa/fpsRequest" &&
                       gAttempts[3].proto == 1 && gAttempts[3].lease == 2);
            }
            [[NSNotificationCenter defaultCenter] postNotificationName:@"NSApplicationWillTerminateNotification" object:nil];
            printf("IC_BRIDGE_1002_AUTO_FALLBACK_OK attempts=%zu\n", gAttempts.size());
            return 0;
        }

        if (strcmp(mode, "enhanced_nested_precedence") == 0) {
            // Real macOS 27.3 ICURLBag layout: nested enhanced-audio.hls-key-server-url AND fps-request.
            // Must prefer enhanced-audio (MZPlay.woa/music/fps) with requestProtocolType=1 and leaseActionType=2!
            gThrowInPerform.store(false);
            gReturnSyntheticError.store(false);
            gBagReturnEmpty.store(false);
            gBagProvideNestedEnhanced.store(true);
            unixnu::music::MusicFairPlayController ctrl(cfg);
            unixnu::music::FairPlayTrackRequest req;
            req.adamId = "6774736445";
            req.hlsUrl = argv[4];
            req.certUrl = argv[3];
            req.isStoreKeyServer = true;
            req.durationSec = 2.0;
            req.play = true;
            ctrl.loadPlay(req);
            for (int i = 0; i < 80; ++i) {
                usleep(50000);
                auto st = ctrl.getState();
                if ((st.playbackState == "playing" || st.playbackState == "ended") &&
                    ctrl.enqueuedSamplesCountForTesting() >= 10) {
                    break;
                }
            }
            auto st = ctrl.getState();
            assert(st.playbackState == "playing" || st.playbackState == "ended");
            assert(gMissingUrl7101Count.load() == 0);
            assert(gPerformCalls.load() == 1);
            {
                std::lock_guard<std::mutex> lk(gCaptureMu);
                assert(gLastKsmUrl == "https://play.itunes.apple.com/WebObjects/MZPlay.woa/music/fps");
                assert(gLastProto == 1);
                assert(gLastLease == 2);
                assert(!gAttempts.empty() && gAttempts[0].includeGuid);
            }
            ctrl.shutdown();
            printf("IC_KSM_ENHANCED_NESTED_OK ksm=%s proto=%lld lease=%lld guid=%d\n",
                   gLastKsmUrl.c_str(), static_cast<long long>(gLastProto), static_cast<long long>(gLastLease),
                   gSetGuidLastVal.load());
            return 0;
        }

        if (strcmp(mode, "enhanced_flat_precedence") == 0) {
            // Flat dotted bag key "enhanced-audio.hls-key-server-url" ahead of "fps-request".
            gThrowInPerform.store(false);
            gReturnSyntheticError.store(false);
            gBagReturnEmpty.store(false);
            gBagProvideFlatEnhanced.store(true);
            unixnu::music::MusicFairPlayController ctrl(cfg);
            unixnu::music::FairPlayTrackRequest req;
            req.adamId = "6774736445";
            req.hlsUrl = argv[4];
            req.certUrl = argv[3];
            req.isStoreKeyServer = true;
            req.durationSec = 2.0;
            req.play = true;
            ctrl.loadPlay(req);
            for (int i = 0; i < 80; ++i) {
                usleep(50000);
                auto st = ctrl.getState();
                if ((st.playbackState == "playing" || st.playbackState == "ended") &&
                    ctrl.enqueuedSamplesCountForTesting() >= 10) {
                    break;
                }
            }
            auto st = ctrl.getState();
            assert(st.playbackState == "playing" || st.playbackState == "ended");
            assert(gPerformCalls.load() == 1);
            {
                std::lock_guard<std::mutex> lk(gCaptureMu);
                assert(gLastKsmUrl == "https://play.itunes.apple.com/WebObjects/MZPlay.woa/music/fps");
                assert(gLastProto == 1);
                assert(gLastLease == 2);
            }
            ctrl.shutdown();
            printf("IC_KSM_ENHANCED_FLAT_OK ksm=%s proto=%lld lease=%lld\n",
                   gLastKsmUrl.c_str(), static_cast<long long>(gLastProto), static_cast<long long>(gLastLease));
            return 0;
        }

        if (strcmp(mode, "enhanced_fail_falls_back_to_fps_request") == 0) {
            // Primary enhanced-audio endpoint fails both proto=1 and proto=0 -> falls back to fps-request (proto=0, lease=2).
            gThrowInPerform.store(false);
            gReturnSyntheticError.store(false);
            gBagReturnEmpty.store(false);
            gBagProvideNestedEnhanced.store(true);
            gRejectEnhancedAndAcceptLegacyProto0.store(true);
            unixnu::music::MusicFairPlayController ctrl(cfg);
            unixnu::music::FairPlayTrackRequest req;
            req.adamId = "6774736445";
            req.hlsUrl = argv[4];
            req.certUrl = argv[3];
            req.isStoreKeyServer = true;
            req.durationSec = 2.0;
            req.play = true;
            ctrl.loadPlay(req);
            for (int i = 0; i < 80; ++i) {
                usleep(50000);
                auto st = ctrl.getState();
                if ((st.playbackState == "playing" || st.playbackState == "ended") &&
                    ctrl.enqueuedSamplesCountForTesting() >= 10) {
                    break;
                }
            }
            auto st = ctrl.getState();
            assert(st.playbackState == "playing" || st.playbackState == "ended");
            {
                std::lock_guard<std::mutex> lk(gCaptureMu);
                assert(gAttempts.size() == 3);
                assert(gAttempts[0].ksmUrl == "https://play.itunes.apple.com/WebObjects/MZPlay.woa/music/fps" &&
                       gAttempts[0].proto == 1 && gAttempts[0].lease == 2);
                assert(gAttempts[1].ksmUrl == "https://play.itunes.apple.com/WebObjects/MZPlay.woa/music/fps" &&
                       gAttempts[1].proto == 0 && gAttempts[1].lease == 2);
                assert(gAttempts[2].ksmUrl == "https://bag-ksm.example.apple.com/wa/fpsRequest" &&
                       gAttempts[2].proto == 0 && gAttempts[2].lease == 2);
            }
            ctrl.shutdown();
            printf("IC_KSM_SECONDARY_FALLBACK_OK attempts=%zu final=%s\n",
                   gAttempts.size(), gLastKsmUrl.c_str());
            return 0;
        }

        if (strcmp(mode, "ok") == 0) {
            cfg.testCertUrl = argv[3];
            gThrowInPerform.store(false);
            gReturnSyntheticError.store(false);
            gBagReturnEmpty.store(false);
            unixnu::music::MusicFairPlayController ctrl(cfg);
            unixnu::music::FairPlayTrackRequest req;
            req.adamId = "1440857786";
            req.hlsUrl = argv[4];
            req.isStoreKeyServer = true;
            req.durationSec = 2.0;
            req.play = true;
            ctrl.loadPlay(req);
            for (int i = 0; i < 80; ++i) {
                usleep(50000);
                auto st = ctrl.getState();
                if ((st.playbackState == "playing" || st.playbackState == "ended") &&
                    ctrl.enqueuedSamplesCountForTesting() >= 10) {
                    break;
                }
            }
            auto st = ctrl.getState();
            assert(st.playbackState == "playing" || st.playbackState == "ended");
            assert(gMissingUrl7101Count.load() == 0);
            assert(gBagQueryCount.load() >= 1);
            assert(gBagContextNonNilCount.load() >= 1);
            assert(gSetITunesStoreCalls.load() >= 1);
            assert(gSetITunesStoreLastVal.load() == 1);
            assert(gPerformCalls.load() >= 1);
            assert(ctrl.decryptedSamplesCountForTesting() >= 10);
            {
                std::lock_guard<std::mutex> lk(gCaptureMu);
                assert(gLastCertUrl == argv[3]);
                assert(gLastKsmUrl == "https://bag-ksm.example.apple.com/wa/fpsRequest");
            }
            ctrl.shutdown();
            printf("IC_KSM_OK calls=%d store=%d dec=%llu\n",
                   gSetITunesStoreCalls.load(), gSetITunesStoreLastVal.load(),
                   static_cast<unsigned long long>(ctrl.decryptedSamplesCountForTesting()));
            return 0;
        }

        if (strcmp(mode, "cert_set_bag_ksm") == 0) {
            // Real-hardware regression: req.certUrl populated, req.ksmUrl empty, req.storeRequestContext == nil.
            // Must STILL query ICURLBagProvider via ICUserIdentity.activeAccount fallback to resolve fps-request!
            gThrowInPerform.store(false);
            gReturnSyntheticError.store(false);
            gBagReturnEmpty.store(false);
            unixnu::music::MusicFairPlayController ctrl(cfg);
            unixnu::music::FairPlayTrackRequest req;
            req.adamId = "1440857786";
            req.hlsUrl = argv[4];
            req.certUrl = argv[3];
            req.ksmUrl.clear();
            req.storeRequestContext = nil;
            req.isStoreKeyServer = true;
            req.durationSec = 2.0;
            req.play = true;
            ctrl.loadPlay(req);
            for (int i = 0; i < 80; ++i) {
                usleep(50000);
                auto st = ctrl.getState();
                if ((st.playbackState == "playing" || st.playbackState == "ended") &&
                    ctrl.enqueuedSamplesCountForTesting() >= 10) {
                    break;
                }
            }
            auto st = ctrl.getState();
            assert(st.playbackState == "playing" || st.playbackState == "ended");
            assert(gMissingUrl7101Count.load() == 0);
            assert(gBagQueryCount.load() >= 1);
            assert(gBagContextNonNilCount.load() >= 1);
            assert(ctrl.decryptedSamplesCountForTesting() >= 10);
            {
                std::lock_guard<std::mutex> lk(gCaptureMu);
                assert(gLastCertUrl == argv[3]);
                assert(gLastKsmUrl == "https://bag-ksm.example.apple.com/wa/fpsRequest");
            }
            ctrl.shutdown();
            printf("IC_KSM_BAG_OK bag_queries=%d ctx_ok=%d ksm=%s\n",
                   gBagQueryCount.load(), gBagContextNonNilCount.load(), gLastKsmUrl.c_str());
            return 0;
        }

        if (strcmp(mode, "cert_set_default_ksm_fallback") == 0) {
            // Regression when req.certUrl is populated, req.ksmUrl is empty, req.storeRequestContext == nil,
            // AND ICURLBagProvider returns empty: must fall back to kDefaultAppleFpsKsmUrl and never hit -7101!
            gThrowInPerform.store(false);
            gReturnSyntheticError.store(false);
            gBagReturnEmpty.store(true);
            unixnu::music::MusicFairPlayController ctrl(cfg);
            unixnu::music::FairPlayTrackRequest req;
            req.adamId = "1440857786";
            req.hlsUrl = argv[4];
            req.certUrl = argv[3];
            req.ksmUrl.clear();
            req.storeRequestContext = nil;
            req.isStoreKeyServer = true;
            req.durationSec = 2.0;
            req.play = true;
            ctrl.loadPlay(req);
            for (int i = 0; i < 80; ++i) {
                usleep(50000);
                auto st = ctrl.getState();
                if ((st.playbackState == "playing" || st.playbackState == "ended") &&
                    ctrl.enqueuedSamplesCountForTesting() >= 10) {
                    break;
                }
            }
            auto st = ctrl.getState();
            assert(st.playbackState == "playing" || st.playbackState == "ended");
            assert(gMissingUrl7101Count.load() == 0);
            assert(gBagQueryCount.load() >= 1);
            assert(gBagContextNonNilCount.load() >= 1);
            assert(ctrl.decryptedSamplesCountForTesting() >= 10);
            {
                std::lock_guard<std::mutex> lk(gCaptureMu);
                assert(gLastCertUrl == argv[3]);
                assert(gLastKsmUrl == "https://play.itunes.apple.com/WebObjects/MZPlay.woa/music/fps");
                assert(gLastProto == 1);
                assert(gLastLease == 2);
            }
            ctrl.shutdown();
            printf("IC_KSM_DEFAULT_FALLBACK_OK ksm=%s proto=%lld lease=%lld\n",
                   gLastKsmUrl.c_str(), static_cast<long long>(gLastProto), static_cast<long long>(gLastLease));
            return 0;
        }

        if (strcmp(mode, "ksm_error_logging") == 0) {
            gThrowInPerform.store(false);
            gReturnSyntheticError.store(true);
            gBagReturnEmpty.store(true);
            unixnu::music::MusicFairPlayController ctrl(cfg);
            unixnu::music::FairPlayTrackRequest req;
            req.adamId = "1440857786";
            req.hlsUrl = argv[4];
            req.certUrl = argv[3];
            req.ksmUrl.clear();
            req.storeRequestContext = nil;
            req.isStoreKeyServer = true;
            req.durationSec = 2.0;
            req.play = true;
            ctrl.loadPlay(req);
            for (int i = 0; i < 80; ++i) {
                usleep(50000);
                auto st = ctrl.getState();
                if (st.playbackState == "error" && !st.lastError.empty()) {
                    break;
                }
            }
            auto st = ctrl.getState();
            assert(st.playbackState == "error");
            assert(gMissingUrl7101Count.load() == 0);
            assert(st.lastError.find("domain=ICError") != std::string::npos);
            assert(st.lastError.find("code=-7009") != std::string::npos);
            assert(st.lastError.find("synthetic_ksm_debug_detail") != std::string::npos);
            assert(st.lastError.find("domain=NSURLErrorDomain") != std::string::npos);
            assert(st.lastError.find("code=-1009") != std::string::npos);
            ctrl.shutdown();
            printf("IC_KSM_ERR_LOG_OK\n");
            return 0;
        }

        if (strcmp(mode, "exception") == 0) {
            cfg.testCertUrl = argv[3];
            gThrowInPerform.store(true);
            gReturnSyntheticError.store(false);
            gBagReturnEmpty.store(false);
            unixnu::music::MusicFairPlayController ctrl(cfg);
            unixnu::music::FairPlayTrackRequest req;
            req.adamId = "1440857786";
            req.hlsUrl = argv[4];
            req.isStoreKeyServer = true;
            req.durationSec = 2.0;
            req.play = true;
            ctrl.loadPlay(req);
            for (int i = 0; i < 60; ++i) {
                usleep(50000);
                auto st = ctrl.getState();
                if (!st.lastError.empty()) break;
            }
            auto st = ctrl.getState();
            assert(gMissingUrl7101Count.load() == 0);
            assert(gSetITunesStoreCalls.load() >= 1);
            assert(gPerformCalls.load() >= 1);
            assert(st.lastError.find("ksm_objc_exception:") != std::string::npos);
            {
                std::lock_guard<std::mutex> lk(gCaptureMu);
                assert(gLastCertUrl == argv[3]);
                assert(gLastKsmUrl == "https://bag-ksm.example.apple.com/wa/fpsRequest");
            }
            ctrl.shutdown();
            printf("IC_KSM_EXCEPTION_CAUGHT err=%s\n", st.lastError.c_str());
            return 0;
        }
    }
    return 2;
}
"""


def _pack_box(btype: bytes, payload: bytes) -> bytes:
    return struct.pack(">I4s", 8 + len(payload), btype) + payload


def _build_synthetic_encrypted_fmp4(codec: str, xor_key: int, multi_trun: bool = False) -> tuple[bytes, bytes]:
    """Generate real AAC or ALAC frames via afconvert and wrap them as encrypted cbc2/cbcs fMP4 init+media."""
    with tempfile.TemporaryDirectory() as td:
        wav_p = Path(td) / "tone.wav"
        m4a_p = Path(td) / f"tone_{codec}.m4a"
        with wave.open(str(wav_p), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(44100)
            pcm = [int(12000 * math.sin(2.0 * math.pi * 440.0 * i / 44100.0)) for i in range(44100) for _ in range(2)]
            wf.writeframes(struct.pack(f"<{len(pcm)}h", *pcm))
        if codec == "aac":
            subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", "-b", "256000", str(wav_p), str(m4a_p)], check=True)
        else:
            subprocess.run(["afconvert", "-f", "m4af", "-d", "alac", str(wav_p), str(m4a_p)], check=True)
        raw = m4a_p.read_bytes()

    # Extract sample sizes from stsz and raw frame bytes from mdat
    stsz_idx = raw.find(b"stsz")
    assert stsz_idx >= 4
    sample_cnt = struct.unpack_from(">I", raw, stsz_idx + 12)[0]
    sizes = [struct.unpack_from(">I", raw, stsz_idx + 16 + 4 * i)[0] for i in range(sample_cnt)]
    mdat_idx = raw.find(b"mdat")
    assert mdat_idx >= 4
    off = mdat_idx + 4
    frames: list[bytes] = []
    for sz in sizes:
        frames.append(raw[off : off + sz])
        off += sz

    if codec == "aac":
        esds_idx = raw.find(b"esds")
        esds_sz = struct.unpack_from(">I", raw, esds_idx - 4)[0]
        codec_box = raw[esds_idx - 4 : esds_idx - 4 + esds_sz]
        orig_fmt = b"mp4a"
        scheme = b"cbc2"
        schi_body = b""
        def_dur = 1024
    else:
        alac_idx1 = raw.find(b"alac")
        alac_idx2 = raw.find(b"alac", alac_idx1 + 4)
        alac_sz = struct.unpack_from(">I", raw, alac_idx2 - 4)[0]
        codec_box = raw[alac_idx2 - 4 : alac_idx2 - 4 + alac_sz]
        orig_fmt = b"alac"
        scheme = b"cbcs"
        tenc = bytes([1, 0, 0, 0, 0, 0, 1, 0]) + (b"\xAA" * 16) + bytes([16]) + (b"\x11" * 16)
        schi_body = _pack_box(b"tenc", tenc)
        def_dur = 4096

    sinf = _pack_box(
        b"sinf",
        _pack_box(b"frma", orig_fmt)
        + _pack_box(b"schm", b"\x00\x00\x00\x00" + scheme + b"\x00\x01\x00\x00")
        + _pack_box(b"schi", schi_body),
    )
    # AudioSampleEntry v0 (28B): 6 res + 2 data_ref_idx + 8 res + 2 ch(2) + 2 sampleSize(16) + 4 res + 4 sr(44100<<16)
    audio_hdr = b"\x00" * 6 + struct.pack(">H", 1) + b"\x00" * 8 + struct.pack(">HHII", 2, 16, 0, 44100 << 16)
    enca = _pack_box(b"enca", audio_hdr + codec_box + sinf)
    stsd = _pack_box(b"stsd", struct.pack(">II", 0, 1) + enca)
    mdhd = _pack_box(b"mdhd", struct.pack(">IIIIII", 0, 0, 0, 44100, 0, 0))
    trex = _pack_box(b"trex", struct.pack(">IIIIII", 0, 1, 1, def_dur, 0, 0))
    init_bytes = _pack_box(b"ftyp", b"M4A \x00\x00\x00\x00M4A ") + _pack_box(
        b"moov",
        _pack_box(b"trak", _pack_box(b"mdia", mdhd + _pack_box(b"minf", _pack_box(b"stbl", stsd))))
        + _pack_box(b"mvex", trex),
    )

    # XOR-encrypt samples >= 16 bytes (matching mock helper decryption)
    enc_frames = [bytes(b ^ xor_key for b in fr) if len(fr) >= 16 else fr for fr in frames]
    tfhd = _pack_box(b"tfhd", struct.pack(">III", 0x020008, 1, def_dur))
    tfdt = _pack_box(b"tfdt", struct.pack(">II", 0, 0))
    if multi_trun and len(enc_frames) >= 30:
        chunks = [enc_frames[:15], enc_frames[15:30], enc_frames[30:]]
        draft_truns = b"".join(
            _pack_box(b"trun", struct.pack(">IIi", 0x000201, len(c), 0) + b"".join(struct.pack(">I", len(f)) for f in c))
            for c in chunks
        )
        draft_moof = _pack_box(b"moof", _pack_box(b"traf", tfhd + tfdt + draft_truns))
        run_off = len(draft_moof) + 8
        real_truns = []
        for c in chunks:
            real_truns.append(
                _pack_box(
                    b"trun",
                    struct.pack(">IIi", 0x000201, len(c), run_off) + b"".join(struct.pack(">I", len(f)) for f in c),
                )
            )
            run_off += sum(len(f) for f in c)
        moof = _pack_box(b"moof", _pack_box(b"traf", tfhd + tfdt + b"".join(real_truns)))
    else:
        trun_body = struct.pack(">IIi", 0x000201, len(enc_frames), 0) + b"".join(struct.pack(">I", len(f)) for f in enc_frames)
        draft_moof = _pack_box(b"moof", _pack_box(b"traf", tfhd + tfdt + _pack_box(b"trun", trun_body)))
        real_trun = struct.pack(">IIi", 0x000201, len(enc_frames), len(draft_moof) + 8) + b"".join(
            struct.pack(">I", len(f)) for f in enc_frames
        )
        moof = _pack_box(b"moof", _pack_box(b"traf", tfhd + tfdt + _pack_box(b"trun", real_trun)))
    media_bytes = moof + _pack_box(b"mdat", b"".join(enc_frames))
    return init_bytes, media_bytes


class MockCoreFpKdServer:
    """Minimal unixnu-corefp-helper Unix-socket mock implementing KD/FPS opcodes 2, 30..37."""

    def __init__(self, sock_path: Path, xor_key: int = 0x5A) -> None:
        self.sock_path = sock_path
        self.xor_key = xor_key
        self.lock = threading.Lock()
        self.next_sid = 1
        self.active_movie: set[int] = set()
        self.active_exchange: set[int] = set()
        self.active_decrypt: set[int] = set()
        self.peak_decrypt = 0
        self.batch_calls = 0
        self.decrypted_samples = 0
        self._stop = threading.Event()
        self._srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self._srv.bind(str(sock_path))
        self._srv.listen(16)
        self._srv.settimeout(0.1)
        self._thread = threading.Thread(target=self._serve, daemon=True)
        self._thread.start()

    def close(self) -> None:
        self._stop.set()
        self._thread.join(timeout=3.0)
        self._srv.close()

    @staticmethod
    def _recv_exact(conn: socket.socket, n: int) -> bytes:
        buf = bytearray()
        while len(buf) < n:
            chunk = conn.recv(n - len(buf))
            if not chunk:
                raise EOFError
            buf.extend(chunk)
        return bytes(buf)

    def _serve(self) -> None:
        while not self._stop.is_set():
            try:
                conn, _ = self._srv.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            with conn:
                try:
                    raw_hdr = self._recv_exact(conn, 24)
                    magic, ver, op, _st, sid, plen, _res = struct.unpack("<IHHIIII", raw_hdr)
                    payload = self._recv_exact(conn, plen) if plen else b""
                    st, out_sid, body = self._handle(op, sid, payload)
                    resp_hdr = struct.pack("<IHHIIII", magic, ver, op, st, out_sid, len(body), 0)
                    conn.sendall(resp_hdr + body)
                except Exception:
                    pass

    def _handle(self, op: int, sid: int, payload: bytes) -> tuple[int, int, bytes]:
        with self.lock:
            if op == 2:  # STATUS
                body = json.dumps({"lib_loaded": True, "apple_modules": {"kd_fps": True, "kd_fps_decrypt": True}}).encode("utf-8")
                return 0, 0, body
            if op == 30:  # KD_GEN_MOVIE_ID
                msid = self.next_sid
                self.next_sid += 1
                self.active_movie.add(msid)
                return 0, msid, struct.pack("<Q", 0x1122334455667788)
            if op == 31:  # KD_GEN_SPC
                if sid not in self.active_movie:
                    return 7, 0, b""
                esid = self.next_sid
                self.next_sid += 1
                self.active_exchange.add(esid)
                return 0, esid, b"MOCK_FPS_V2_SPC_" + payload
            if op == 32:  # KD_PROCESS_CKC
                if sid not in self.active_exchange:
                    return 7, 0, b""
                dsid = self.next_sid
                self.next_sid += 1
                self.active_decrypt.add(dsid)
                if len(self.active_decrypt) > self.peak_decrypt:
                    self.peak_decrypt = len(self.active_decrypt)
                return 0, dsid, b""
            if op == 34:  # KD_DECRYPT_BATCH
                if sid not in self.active_decrypt:
                    return 7, 0, b""
                flags, cnt = struct.unpack_from("<II", payload, 0)
                if flags != 1:
                    return 5, 0, struct.pack("<iI", -42650, 0)
                off = 8
                out_chunks: list[bytes] = []
                for _ in range(cnt):
                    slen = struct.unpack_from("<I", payload, off)[0]
                    off += 4
                    raw = payload[off : off + slen]
                    off += slen
                    # Simulate real KDDecryptOneSampleiTunes(flags=1): keep bytes 0..15 clear, decrypt 16..
                    dec = raw[:16] + bytes(b ^ self.xor_key for b in raw[16:])
                    out_chunks.append(struct.pack("<I", len(dec)) + dec)
                self.batch_calls += 1
                self.decrypted_samples += cnt
                return 0, 0, b"".join(out_chunks)
            if op == 35:
                self.active_movie.discard(sid)
                return 0, 0, b""
            if op == 36:
                self.active_exchange.discard(sid)
                return 0, 0, b""
            if op == 37:
                self.active_decrypt.discard(sid)
                return 0, 0, b""
            return 3, 0, b""


class MockFairPlayHttpServer:
    """Local HTTP server serving master/media HLS playlists, encrypted fMP4 segments, cert, and KSM."""

    def __init__(self, files: dict[str, bytes]) -> None:
        self.files = dict(files)
        self.ksm_requests: list[dict] = []
        self.lock = threading.Lock()
        parent = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, fmt: str, *args) -> None:
                pass

            def do_GET(self) -> None:
                path = self.path.split("?", 1)[0]
                data = parent.files.get(path)
                if data is None:
                    self.send_response(404)
                    self.end_headers()
                    return
                rng = self.headers.get("Range")
                if rng and rng.startswith("bytes="):
                    a_s, b_s = rng[6:].split("-", 1)
                    a, b = int(a_s), int(b_s)
                    chunk = data[a : b + 1]
                    self.send_response(206)
                    self.send_header("Content-Length", str(len(chunk)))
                    self.end_headers()
                    self.wfile.write(chunk)
                    return
                self.send_response(200)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def do_POST(self) -> None:
                path = self.path.split("?", 1)[0]
                clen = int(self.headers.get("Content-Length", "0"))
                body = self.rfile.read(clen) if clen else b"{}"
                if path == "/ksm_fail":
                    raw = b'{"error":"synthetic_ksm_500"}'
                    self.send_response(500)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(raw)))
                    self.end_headers()
                    self.wfile.write(raw)
                    return
                if path == "/ksm_fail_400":
                    raw = b'{"error":"synthetic_ksm_400"}'
                    self.send_response(400)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(raw)))
                    self.end_headers()
                    self.wfile.write(raw)
                    return
                obj = json.loads(body.decode("utf-8"))
                with parent.lock:
                    parent.ksm_requests.append(obj)
                resp = {
                    "fairplay-streaming-response": {
                        "version": 1,
                        "streaming-keys": [
                            {"id": 0, "status": 0, "ckc": base64.b64encode(b"MOCK_CKC_PAYLOAD").decode("ascii")}
                        ],
                    }
                }
                raw = json.dumps(resp).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

        self._httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self._httpd.server_address[1]
        self.base_url = f"http://127.0.0.1:{self.port}"
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
        self._thread.start()

    def close(self) -> None:
        self._httpd.shutdown()
        self._httpd.server_close()
        self._thread.join(timeout=3.0)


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
            str(ROOT / "scripts/music-bridge/MusicFairPlayController.mm"),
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

    def test_fairplay_parsers_m3u8_and_fmp4_aac_and_alac_asan(self):
        aac_init, aac_seg = _build_synthetic_encrypted_fmp4("aac", xor_key=0x5A)
        alac_init, alac_seg = _build_synthetic_encrypted_fmp4("alac", xor_key=0x3C)
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            src = base / "fp_harness.mm"
            binp = base / "fp_harness"
            src.write_text(FAIRPLAY_HARNESS_MM, encoding="utf-8")
            _compile_harness(src, binp)
            p_ai, p_as = base / "aac_init.mp4", base / "aac_seg.m4s"
            p_li, p_ls = base / "alac_init.mp4", base / "alac_seg.m4s"
            p_ai.write_bytes(aac_init)
            p_as.write_bytes(aac_seg)
            p_li.write_bytes(alac_init)
            p_ls.write_bytes(alac_seg)
            out = subprocess.run(
                [str(binp), "parsers", str(p_ai), str(p_as), str(p_li), str(p_ls)],
                check=True,
                capture_output=True,
                text=True,
                timeout=20.0,
            )
            self.assertIn("PARSERS_OK", out.stdout)
            out_pol = subprocess.run(
                [str(binp), "ksm_policy"],
                check=True,
                capture_output=True,
                text=True,
                timeout=15.0,
            )
            self.assertIn("KSM_POLICY_OK", out_pol.stdout)

    def test_fairplay_dual_backend_switch_and_e2e_aac_and_alac_pipeline_asan(self):
        aac_init, aac_seg = _build_synthetic_encrypted_fmp4("aac", xor_key=0x5A)
        alac_init, alac_seg = _build_synthetic_encrypted_fmp4("alac", xor_key=0x5A)
        master_m3u8 = (
            "#EXTM3U\n"
            '#EXT-X-MEDIA:TYPE=AUDIO,GROUP-ID="audio-alac-stereo-44100-16",NAME="ALAC",CHANNELS="2",URI="/alac.m3u8"\n'
            '#EXT-X-STREAM-INF:BANDWIDTH=268000,CODECS="mp4a.40.2",CHANNELS="2"\n'
            "/aac.m3u8\n"
        ).encode("utf-8")
        aac_m3u8 = (
            "#EXTM3U\n#EXT-X-VERSION:7\n"
            '#EXT-X-KEY:METHOD=SAMPLE-AES,URI="skd://test.apple.com/aac1",KEYFORMAT="com.apple.streamingkeydelivery"\n'
            '#EXT-X-MAP:URI="/aac_init.mp4"\n'
            "#EXTINF:1.0,\n/aac_seg.m4s\n"
            "#EXTINF:1.0,\n/aac_seg.m4s\n"
        ).encode("utf-8")
        alac_m3u8 = (
            "#EXTM3U\n#EXT-X-VERSION:7\n"
            '#EXT-X-KEY:METHOD=SAMPLE-AES,URI="skd://test.apple.com/alac1",KEYFORMAT="com.apple.streamingkeydelivery"\n'
            '#EXT-X-MAP:URI="/alac_init.mp4"\n'
            "#EXTINF:1.0,\n/alac_seg.m4s\n"
        ).encode("utf-8")

        http_srv = MockFairPlayHttpServer(
            {
                "/master.m3u8": master_m3u8,
                "/aac.m3u8": aac_m3u8,
                "/alac.m3u8": alac_m3u8,
                "/aac_init.mp4": aac_init,
                "/aac_seg.m4s": aac_seg,
                "/alac_init.mp4": alac_init,
                "/alac_seg.m4s": alac_seg,
                "/cert.der": b"MOCK_APPLE_FPS_CERT_DER_BYTES_0123456789",
            }
        )
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            sock_path = base / "corefp.sock"
            kd_srv = MockCoreFpKdServer(sock_path, xor_key=0x5A)
            try:
                src = base / "fp_harness.mm"
                binp = base / "fp_harness"
                src.write_text(FAIRPLAY_HARNESS_MM, encoding="utf-8")
                _compile_harness(src, binp)

                # 1. Auto-select fairplay when corefp-helper socket has kd_fps_decrypt=true
                env_auto = {k: v for k, v in os.environ.items() if not k.startswith("UNIXNU_MUSIC_")}
                env_auto["UNIXNU_COREFP_SOCKET"] = str(sock_path)
                env_auto["UNIXNU_MUSIC_FAIRPLAY_DISABLE_AUDIO"] = "1"
                out_auto = subprocess.run([str(binp), "backend_mode"], env=env_auto, check=True, capture_output=True, text=True, timeout=15.0)
                self.assertIn("BACKEND=fairplay", out_auto.stdout)

                # 2. Explicit UNIXNU_MUSIC_BACKEND=widevine switches back to widevine
                env_wv = dict(env_auto)
                env_wv["UNIXNU_MUSIC_BACKEND"] = "widevine"
                env_wv["UNIXNU_MUSIC_SIDECAR_DIR"] = str(base / "wv_state")
                out_wv = subprocess.run([str(binp), "backend_mode"], env=env_wv, check=True, capture_output=True, text=True, timeout=15.0)
                self.assertIn("BACKEND=widevine", out_wv.stdout)

                # 3. Missing corefp socket gracefully falls back to widevine
                env_fb = dict(env_auto)
                env_fb["UNIXNU_COREFP_SOCKET"] = str(base / "nonexistent.sock")
                env_fb["UNIXNU_MUSIC_SIDECAR_DIR"] = str(base / "fb_state")
                out_fb = subprocess.run([str(binp), "backend_mode"], env=env_fb, check=True, capture_output=True, text=True, timeout=15.0)
                self.assertIn("BACKEND=widevine", out_fb.stdout)

                # 4. Full MusicBridge + ITMPAVItem + AVQueuePlayer -> FairPlay AAC E2E (zero Chrome, zero leaked KD sessions)
                env_e2e = dict(env_auto)
                env_e2e["UNIXNU_MUSIC_TEST_CERT_URL"] = f"{http_srv.base_url}/cert.der"
                env_e2e["UNIXNU_MUSIC_TEST_KSM_URL"] = f"{http_srv.base_url}/ksm"
                env_e2e["UNIXNU_MUSIC_FAIRPLAY_LOG"] = str(base / "fp_e2e.log")
                out_e2e = subprocess.run(
                    [str(binp), "bridge_fairplay_e2e", f"{http_srv.base_url}/master.m3u8"],
                    env=env_e2e,
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=20.0,
                )
                self.assertIn("BRIDGE_FP_E2E_OK", out_e2e.stdout)
                with kd_srv.lock:
                    self.assertGreater(kd_srv.batch_calls, 0)
                    self.assertGreater(kd_srv.decrypted_samples, 10)
                    self.assertEqual(len(kd_srv.active_decrypt), 0, "decrypt session leaked")
                    self.assertEqual(len(kd_srv.active_exchange), 0, "exchange session leaked")
                    self.assertEqual(len(kd_srv.active_movie), 0, "movie_id session leaked")
                with http_srv.lock:
                    self.assertGreaterEqual(len(http_srv.ksm_requests), 1)
                    sk = http_srv.ksm_requests[0]["fairplay-streaming-request"]["streaming-keys"][0]
                    self.assertEqual(sk["uri"], "skd://test.apple.com/aac1")

                # 5. Lossless ALAC end-to-end through MusicFairPlayController (real ALACSpecificConfig + CMSampleBuffer)
                out_alac = subprocess.run(
                    [
                        str(binp),
                        "controller_alac",
                        str(sock_path),
                        f"{http_srv.base_url}/cert.der",
                        f"{http_srv.base_url}/ksm",
                        f"{http_srv.base_url}/master.m3u8",
                    ],
                    env=env_auto,
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=20.0,
                )
                self.assertIn("ALAC_OK codec=alac", out_alac.stdout)
                with kd_srv.lock:
                    self.assertEqual(len(kd_srv.active_decrypt), 0)
                    self.assertEqual(len(kd_srv.active_exchange), 0)
                    self.assertEqual(len(kd_srv.active_movie), 0)

                # 5b. Regression (cd88bh Bug #1): loadPlay(start=0.0, play=0) with full paused renderer buffer -> zero deadlock!
                out_paused = subprocess.run(
                    [
                        str(binp),
                        "paused_renderer_no_deadlock",
                        str(sock_path),
                        f"{http_srv.base_url}/cert.der",
                        f"{http_srv.base_url}/ksm",
                        f"{http_srv.base_url}/aac.m3u8",
                    ],
                    env=env_auto,
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=15.0,
                )
                self.assertIn("PAUSED_NO_DEADLOCK_OK paused_enq=32", out_paused.stdout)
                with kd_srv.lock:
                    self.assertEqual(len(kd_srv.active_decrypt), 0)
                    self.assertEqual(len(kd_srv.active_exchange), 0)
                    self.assertEqual(len(kd_srv.active_movie), 0)

                # 6. Strict UNIXNU_MUSIC_BACKEND=fairplay: FairPlay error releases bufferHold immediately and does NOT fall back
                env_err = dict(env_auto)
                env_err["UNIXNU_MUSIC_BACKEND"] = "fairplay"
                env_err["UNIXNU_MUSIC_TEST_CERT_URL"] = f"{http_srv.base_url}/cert.der"
                env_err["UNIXNU_MUSIC_TEST_KSM_URL"] = f"{http_srv.base_url}/ksm_fail"
                env_err["UNIXNU_MUSIC_FAIRPLAY_LOG"] = str(base / "fp_err_hold.log")
                out_err = subprocess.run(
                    [str(binp), "bridge_fairplay_error_releases_hold", f"{http_srv.base_url}/master.m3u8"],
                    env=env_err,
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=10.0,
                )
                self.assertIn("BRIDGE_FP_ERR_HOLD_RELEASED_OK", out_err.stdout)
                with kd_srv.lock:
                    self.assertEqual(len(kd_srv.active_decrypt), 0)
                    self.assertEqual(len(kd_srv.active_exchange), 0)
                    self.assertEqual(len(kd_srv.active_movie), 0)

                # 7. Auto mode: persistent FairPlay KSM HTTP 400 failure automatically falls back to Widevine EME
                # with volume/mute/seek/playhead sync preserved and zero leaked KD sessions.
                cdp_fb = SIDECAR_TEST.MockCDPServer()
                try:
                    env_auto_fb = dict(env_auto)
                    env_auto_fb["UNIXNU_MUSIC_BACKEND"] = "auto"
                    env_auto_fb["UNIXNU_MUSIC_TEST_CERT_URL"] = f"{http_srv.base_url}/cert.der"
                    env_auto_fb["UNIXNU_MUSIC_TEST_KSM_URL"] = f"{http_srv.base_url}/ksm_fail_400"
                    env_auto_fb["UNIXNU_MUSIC_FAIRPLAY_LOG"] = str(base / "fp_auto_fb.log")
                    env_auto_fb["UNIXNU_MUSIC_SIDECAR_DIR"] = str(base / "auto_fb_state")
                    env_auto_fb["UNIXNU_MUSIC_EXTERNAL_CDP_HTTP"] = cdp_fb.http_url
                    out_auto_fb = subprocess.run(
                        [str(binp), "bridge_fairplay_auto_fallback_to_widevine", f"{http_srv.base_url}/master.m3u8"],
                        env=env_auto_fb,
                        check=True,
                        capture_output=True,
                        text=True,
                        timeout=20.0,
                    )
                    self.assertIn("BRIDGE_FP_AUTO_FALLBACK_OK", out_auto_fb.stdout)
                    with kd_srv.lock:
                        self.assertEqual(len(kd_srv.active_decrypt), 0, "decrypt session leaked across fallback")
                        self.assertEqual(len(kd_srv.active_exchange), 0, "exchange session leaked across fallback")
                        self.assertEqual(len(kd_srv.active_movie), 0, "movie_id session leaked across fallback")
                    with cdp_fb.lock:
                        fb_cmds = list(cdp_fb.commands)
                        fb_vol = cdp_fb.volume
                    self.assertTrue(
                        any(c.startswith("load:6774736445@") and c.endswith(":playing") for c in fb_cmds),
                        f"expected Widevine fallback load for 6774736445 in {fb_cmds}",
                    )
                    self.assertIn("vol:0.42", fb_cmds, f"expected pre-fallback volume 0.42 preserved in {fb_cmds}")
                    self.assertIn("vol:0.00", fb_cmds, f"expected mute forwarded after fallback in {fb_cmds}")
                    self.assertIn("vol:0.70", fb_cmds, f"expected unmute volume forwarded after fallback in {fb_cmds}")
                    self.assertAlmostEqual(fb_vol, 0.70, places=2)
                    self.assertIn("seek:1.5", fb_cmds, f"expected seek forwarded after fallback in {fb_cmds}")
                    self.assertIn("pause", fb_cmds, f"expected pause forwarded after fallback in {fb_cmds}")
                    self.assertIn("play", fb_cmds, f"expected play forwarded after fallback in {fb_cmds}")
                    self.assertIn("stop", fb_cmds, f"expected clean stop on termination in {fb_cmds}")
                finally:
                    cdp_fb.close()
            finally:
                kd_srv.close()
                http_srv.close()

    def test_fairplay_itunescloud_selector_and_exception_safety_asan(self):
        src_text = (ROOT / "scripts/music-bridge/MusicFairPlayController.mm").read_text(encoding="utf-8")
        self.assertIn('sel_registerName("setITunesStoreRequest:")', src_text)
        self.assertNotIn("setIsITunesStoreRequest:", src_text)
        self.assertIn("kDefaultAppleFpsKsmUrl", src_text)
        self.assertIn("https://play.itunes.apple.com/WebObjects/MZPlay.woa/music/fps", src_text)
        self.assertIn("enhanced-audio.hls-key-server-url", src_text)
        self.assertIn('sel_registerName("setShouldIncludeDeviceGUID:")', src_text)
        bridge_text = (ROOT / "scripts/music-bridge/MusicBridge.mm").read_text(encoding="utf-8")
        self.assertNotIn("EME engine reports another track", bridge_text)

        aac_init, aac_seg = _build_synthetic_encrypted_fmp4("aac", xor_key=0x5A)
        aac_m3u8 = (
            "#EXTM3U\n#EXT-X-VERSION:7\n"
            '#EXT-X-KEY:METHOD=SAMPLE-AES,URI="skd://test.apple.com/aac_ic",KEYFORMAT="com.apple.streamingkeydelivery"\n'
            '#EXT-X-MAP:URI="/aac_init.mp4"\n'
            "#EXTINF:1.0,\n/aac_seg.m4s\n"
        ).encode("utf-8")
        aac_rotate_m3u8 = (
            "#EXTM3U\n#EXT-X-VERSION:7\n"
            '#EXT-X-KEY:METHOD=SAMPLE-AES,URI="skd://itunes.apple.com/P000000000/s1/e1",KEYFORMAT="com.apple.streamingkeydelivery"\n'
            '#EXT-X-MAP:URI="/aac_init.mp4"\n'
            "#EXTINF:1.0,\n/aac_seg.m4s\n"
            '#EXT-X-KEY:METHOD=SAMPLE-AES,URI="skd://itunes.apple.com/p1501184737/c6",KEYFORMAT="com.apple.streamingkeydelivery"\n'
            "#EXTINF:1.0,\n/aac_seg.m4s\n"
        ).encode("utf-8")
        http_srv = MockFairPlayHttpServer(
            {
                "/aac.m3u8": aac_m3u8,
                "/aac_rotate.m3u8": aac_rotate_m3u8,
                "/aac_init.mp4": aac_init,
                "/aac_seg.m4s": aac_seg,
                "/cert.der": b"MOCK_APPLE_FPS_CERT_DER_BYTES_0123456789",
            }
        )
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            sock_path = base / "corefp.sock"
            kd_srv = MockCoreFpKdServer(sock_path, xor_key=0x5A)
            try:
                src = base / "ic_ksm_harness.mm"
                binp = base / "ic_ksm_harness"
                src.write_text(ITUNESCLOUD_KSM_HARNESS_MM, encoding="utf-8")
                _compile_harness(src, binp)

                # URLBag precedence: nested enhanced-audio.hls-key-server-url (MZPlay.woa/music/fps) ahead of fps-request,
                # matching native Music.app requestProtocolType=1 and leaseActionType=2.
                out_enh_nested = subprocess.run(
                    [
                        str(binp),
                        "enhanced_nested_precedence",
                        str(sock_path),
                        f"{http_srv.base_url}/cert.der",
                        f"{http_srv.base_url}/aac.m3u8",
                        str(base / "ic_enh_nested.log"),
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=20.0,
                )
                self.assertIn(
                    "IC_KSM_ENHANCED_NESTED_OK ksm=https://play.itunes.apple.com/WebObjects/MZPlay.woa/music/fps proto=1 lease=2 guid=1",
                    out_enh_nested.stdout,
                )

                # Regression (cd88bh Bug #2): setShouldIncludeDeviceGUID=YES + -1003 retry on per-track p<digits>/c6 key rotation!
                out_1003_retry = subprocess.run(
                    [
                        str(binp),
                        "per_track_1003_retry_with_guid",
                        str(sock_path),
                        f"{http_srv.base_url}/cert.der",
                        f"{http_srv.base_url}/aac_rotate.m3u8",
                        str(base / "ic_1003_retry.log"),
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=20.0,
                )
                self.assertIn("IC_PER_TRACK_1003_RETRY_OK attempts=3", out_1003_retry.stdout)
                with kd_srv.lock:
                    self.assertEqual(len(kd_srv.active_decrypt), 0)
                    self.assertEqual(len(kd_srv.active_exchange), 0)
                    self.assertEqual(len(kd_srv.active_movie), 0)

                # Regression (cd88bh Bug #2b): background pump error halts runLoop() so zero duplicate SKD calls spam!
                out_no_spam = subprocess.run(
                    [
                        str(binp),
                        "bg_pump_error_no_spam",
                        str(sock_path),
                        f"{http_srv.base_url}/cert.der",
                        f"{http_srv.base_url}/aac_rotate.m3u8",
                        str(base / "ic_bg_no_spam.log"),
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=20.0,
                )
                self.assertIn("IC_BG_ERR_NO_SPAM_OK calls=6", out_no_spam.stdout)
                with kd_srv.lock:
                    self.assertEqual(len(kd_srv.active_decrypt), 0)
                    self.assertEqual(len(kd_srv.active_exchange), 0)
                    self.assertEqual(len(kd_srv.active_movie), 0)

                # URLBag precedence: flat dotted enhanced-audio.hls-key-server-url ahead of fps-request.
                out_enh_flat = subprocess.run(
                    [
                        str(binp),
                        "enhanced_flat_precedence",
                        str(sock_path),
                        f"{http_srv.base_url}/cert.der",
                        f"{http_srv.base_url}/aac.m3u8",
                        str(base / "ic_enh_flat.log"),
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=20.0,
                )
                self.assertIn(
                    "IC_KSM_ENHANCED_FLAT_OK ksm=https://play.itunes.apple.com/WebObjects/MZPlay.woa/music/fps proto=1 lease=2",
                    out_enh_flat.stdout,
                )

                # Secondary fallback: when enhanced-audio endpoint fails both proto=1 and proto=0, fall back to fps-request (proto=0, lease=2).
                out_sec_fb = subprocess.run(
                    [
                        str(binp),
                        "enhanced_fail_falls_back_to_fps_request",
                        str(sock_path),
                        f"{http_srv.base_url}/cert.der",
                        f"{http_srv.base_url}/aac.m3u8",
                        str(base / "ic_sec_fb.log"),
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=20.0,
                )
                self.assertIn(
                    "IC_KSM_SECONDARY_FALLBACK_OK attempts=3 final=https://bag-ksm.example.apple.com/wa/fpsRequest",
                    out_sec_fb.stdout,
                )

                out_ok = subprocess.run(
                    [
                        str(binp),
                        "ok",
                        str(sock_path),
                        f"{http_srv.base_url}/cert.der",
                        f"{http_srv.base_url}/aac.m3u8",
                        str(base / "ic_ok.log"),
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=20.0,
                )
                self.assertIn("IC_KSM_OK calls=1 store=1", out_ok.stdout)
                with kd_srv.lock:
                    self.assertEqual(len(kd_srv.active_decrypt), 0)
                    self.assertEqual(len(kd_srv.active_exchange), 0)
                    self.assertEqual(len(kd_srv.active_movie), 0)

                # Regression: req.certUrl populated + req.ksmUrl empty + storeRequestContext == nil -> resolves ksm from bag!
                out_bag = subprocess.run(
                    [
                        str(binp),
                        "cert_set_bag_ksm",
                        str(sock_path),
                        f"{http_srv.base_url}/cert.der",
                        f"{http_srv.base_url}/aac.m3u8",
                        str(base / "ic_bag.log"),
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=20.0,
                )
                self.assertIn("IC_KSM_BAG_OK", out_bag.stdout)
                self.assertIn("ksm=https://bag-ksm.example.apple.com/wa/fpsRequest", out_bag.stdout)

                # Regression: req.certUrl populated + req.ksmUrl empty + empty bag -> falls back to kDefaultAppleFpsKsmUrl!
                out_def = subprocess.run(
                    [
                        str(binp),
                        "cert_set_default_ksm_fallback",
                        str(sock_path),
                        f"{http_srv.base_url}/cert.der",
                        f"{http_srv.base_url}/aac.m3u8",
                        str(base / "ic_def.log"),
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=20.0,
                )
                self.assertIn(
                    "IC_KSM_DEFAULT_FALLBACK_OK ksm=https://play.itunes.apple.com/WebObjects/MZPlay.woa/music/fps proto=1 lease=2",
                    out_def.stdout,
                )

                # Regression: KSM NSError failure logs domain, code, NSDebugDescription, NSUnderlyingError, and certUrl/ksmUrl host/presence.
                err_log = base / "ic_err.log"
                out_err = subprocess.run(
                    [
                        str(binp),
                        "ksm_error_logging",
                        str(sock_path),
                        f"{http_srv.base_url}/cert.der",
                        f"{http_srv.base_url}/aac.m3u8",
                        str(err_log),
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=20.0,
                )
                self.assertIn("IC_KSM_ERR_LOG_OK", out_err.stdout)
                log_text = err_log.read_text(encoding="utf-8")
                self.assertIn("domain=ICError", log_text)
                self.assertIn("code=-7009", log_text)
                self.assertIn("synthetic_ksm_debug_detail", log_text)
                self.assertIn("domain=NSURLErrorDomain", log_text)
                self.assertIn("code=-1009", log_text)
                self.assertIn("certUrl=present(127.0.0.1)", log_text)
                self.assertIn("ksmUrl=present(play.itunes.apple.com)", log_text)

                out_ex = subprocess.run(
                    [
                        str(binp),
                        "exception",
                        str(sock_path),
                        f"{http_srv.base_url}/cert.der",
                        f"{http_srv.base_url}/aac.m3u8",
                        str(base / "ic_ex.log"),
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=20.0,
                )
                self.assertIn("IC_KSM_EXCEPTION_CAUGHT err=ksm_objc_exception:", out_ex.stdout)
                with kd_srv.lock:
                    self.assertEqual(len(kd_srv.active_decrypt), 0)
                    self.assertEqual(len(kd_srv.active_exchange), 0)
                    self.assertEqual(len(kd_srv.active_movie), 0)

                # Live #91 reproduction: ICKeyServerError -1002 + ICError -7101 across all 4 KSM attempts
                # triggers automatic Phase B -> Widevine EME fallback in MusicBridge auto mode.
                cdp_1002 = SIDECAR_TEST.MockCDPServer()
                try:
                    env_1002 = {k: v for k, v in os.environ.items() if not k.startswith("UNIXNU_MUSIC_")}
                    env_1002["UNIXNU_COREFP_SOCKET"] = str(sock_path)
                    env_1002["UNIXNU_MUSIC_BACKEND"] = "auto"
                    env_1002["UNIXNU_MUSIC_FAIRPLAY_DISABLE_AUDIO"] = "1"
                    env_1002["UNIXNU_MUSIC_TEST_CERT_URL"] = f"{http_srv.base_url}/cert.der"
                    env_1002["UNIXNU_MUSIC_FAIRPLAY_LOG"] = str(base / "ic_1002_fb.log")
                    env_1002["UNIXNU_MUSIC_SIDECAR_DIR"] = str(base / "ic_1002_state")
                    env_1002["UNIXNU_MUSIC_EXTERNAL_CDP_HTTP"] = cdp_1002.http_url
                    out_1002 = subprocess.run(
                        [
                            str(binp),
                            "bridge_ic_1002_auto_fallback",
                            str(sock_path),
                            f"{http_srv.base_url}/cert.der",
                            f"{http_srv.base_url}/aac.m3u8",
                            str(base / "ic_1002_fb.log"),
                        ],
                        env=env_1002,
                        check=True,
                        capture_output=True,
                        text=True,
                        timeout=20.0,
                    )
                    self.assertIn("IC_BRIDGE_1002_AUTO_FALLBACK_OK attempts=4", out_1002.stdout)
                    with kd_srv.lock:
                        self.assertEqual(len(kd_srv.active_decrypt), 0)
                        self.assertEqual(len(kd_srv.active_exchange), 0)
                        self.assertEqual(len(kd_srv.active_movie), 0)
                    with cdp_1002.lock:
                        cmds_1002 = list(cdp_1002.commands)
                        vol_1002 = cdp_1002.volume
                    self.assertTrue(
                        any(c.startswith("load:905221558@") and c.endswith(":playing") for c in cmds_1002),
                        f"expected Widevine fallback load for 905221558 in {cmds_1002}",
                    )
                    self.assertIn("vol:0.55", cmds_1002, f"expected volume 0.55 synced across fallback in {cmds_1002}")
                    self.assertAlmostEqual(vol_1002, 0.55, places=2)
                finally:
                    cdp_1002.close()
            finally:
                kd_srv.close()
                http_srv.close()

    def test_fairplay_fmp4_multi_trun_multi_traf_and_bounds_asan(self):
        def make_marker_frame(idx: int, length: int) -> bytes:
            assert length >= 8
            body = bytes(((idx * 31 + j) & 0xFF) for j in range(length - 5))
            return bytes([0xA5, idx & 0xFF, (length >> 8) & 0xFF, length & 0xFF]) + body + bytes([(idx & 0xFF) ^ 0xFF])

        def build_trun(flags: int, sizes: list[int], data_offset: int | None = None) -> bytes:
            parts = [struct.pack(">II", flags, len(sizes))]
            if flags & 0x000001:
                assert data_offset is not None
                parts.append(struct.pack(">i", data_offset))
            if flags & 0x000200:
                parts.extend(struct.pack(">I", sz) for sz in sizes)
            return _pack_box(b"trun", b"".join(parts))

        # Build multi-trak init: non-audio track 2 (tkhd v0, mdhd=1000, tx3g) + audio track 7 (tkhd v1, mdhd=44100, enca/mp4a/cbcs)
        aac_init_ref, _ = _build_synthetic_encrypted_fmp4("aac", xor_key=0x5A)
        esds_idx = aac_init_ref.find(b"esds")
        assert esds_idx >= 4
        esds_sz = struct.unpack_from(">I", aac_init_ref, esds_idx - 4)[0]
        esds_box = aac_init_ref[esds_idx - 4 : esds_idx - 4 + esds_sz]
        sinf = _pack_box(
            b"sinf",
            _pack_box(b"frma", b"mp4a")
            + _pack_box(b"schm", b"\x00\x00\x00\x00cbcs\x00\x01\x00\x00")
            + _pack_box(b"schi", b""),
        )
        audio_hdr = b"\x00" * 6 + struct.pack(">H", 1) + b"\x00" * 8 + struct.pack(">HHII", 2, 16, 0, 44100 << 16)
        enca = _pack_box(b"enca", audio_hdr + esds_box + sinf)
        stsd_audio = _pack_box(b"stsd", struct.pack(">II", 0, 1) + enca)
        tkhd_v0_meta = _pack_box(b"tkhd", struct.pack(">IIII", 0, 0, 0, 2) + b"\x00" * 68)
        mdhd_meta = _pack_box(b"mdhd", struct.pack(">IIIIII", 0, 0, 0, 1000, 0, 0))
        stsd_meta = _pack_box(b"stsd", struct.pack(">II", 0, 1) + _pack_box(b"tx3g", b"\x00" * 24))
        trak_meta = _pack_box(b"trak", tkhd_v0_meta + _pack_box(b"mdia", mdhd_meta + _pack_box(b"minf", _pack_box(b"stbl", stsd_meta))))

        # tkhd v1: 4B ver/flags + 8B creation + 8B modification + 4B track_ID(7) + trailing bytes
        tkhd_v1_audio = _pack_box(b"tkhd", struct.pack(">IQQI", 0x01000003, 0, 0, 7) + b"\x00" * 68)
        mdhd_audio = _pack_box(b"mdhd", struct.pack(">IIIIII", 0, 0, 0, 44100, 0, 0))
        trak_audio = _pack_box(b"trak", tkhd_v1_audio + _pack_box(b"mdia", mdhd_audio + _pack_box(b"minf", _pack_box(b"stbl", stsd_audio))))
        trex_meta = _pack_box(b"trex", struct.pack(">IIIIII", 0, 2, 1, 500, 32, 0))
        trex_audio = _pack_box(b"trex", struct.pack(">IIIIII", 0, 7, 1, 1024, 0, 0))
        multi_init = _pack_box(b"ftyp", b"M4A \x00\x00\x00\x00M4A ") + _pack_box(
            b"moov",
            trak_meta + trak_audio + _pack_box(b"mvex", trex_meta + trex_audio),
        )

        # 1. Multi-trun explicit data_offset (3 runs: 11 small + 7 medium + 5 large frames with gaps & styp prefix)
        run0 = [make_marker_frame(i, 24 + i * 2) for i in range(11)]
        run1 = [make_marker_frame(11 + i, 96 + i * 5) for i in range(7)]
        run2 = [make_marker_frame(18 + i, 240 + i * 11) for i in range(5)]
        gap01 = b"\xEE" * 19
        gap12 = b"\xDD" * 7
        mdat_payload_exp = b"".join(run0) + gap01 + b"".join(run1) + gap12 + b"".join(run2)
        tfhd_7 = _pack_box(b"tfhd", struct.pack(">III", 0x020008, 7, 1024))
        tfdt_exp = _pack_box(b"tfdt", struct.pack(">II", 0, 44100))
        draft_truns = (
            build_trun(0x000201, [len(f) for f in run0], 0)
            + build_trun(0x000201, [len(f) for f in run1], 0)
            + build_trun(0x000201, [len(f) for f in run2], 0)
        )
        draft_moof = _pack_box(b"moof", _pack_box(b"traf", tfhd_7 + tfdt_exp + draft_truns))
        off0 = len(draft_moof) + 8
        off1 = off0 + sum(len(f) for f in run0) + len(gap01)
        off2 = off1 + sum(len(f) for f in run1) + len(gap12)
        real_moof_exp = _pack_box(
            b"moof",
            _pack_box(
                b"traf",
                tfhd_7
                + tfdt_exp
                + build_trun(0x000201, [len(f) for f in run0], off0)
                + build_trun(0x000201, [len(f) for f in run1], off1)
                + build_trun(0x000201, [len(f) for f in run2], off2),
            ),
        )
        explicit_seg = _pack_box(b"styp", b"msdh\x00\x00\x00\x00msdh") + real_moof_exp + _pack_box(b"mdat", mdat_payload_exp)

        # 2. Multi-trun contiguous continuation (trun#0 explicit, trun#1 omitted data_offset, trun#2 explicit after 13B gap)
        c0 = [make_marker_frame(i, 40 + i) for i in range(6)]
        c1 = [make_marker_frame(6 + i, 52 + i * 3) for i in range(8)]
        c2 = [make_marker_frame(14 + i, 70 + i * 2) for i in range(4)]
        c_gap = b"\xCC" * 13
        mdat_payload_contig = b"".join(c0) + b"".join(c1) + c_gap + b"".join(c2)
        tfdt_contig = _pack_box(b"tfdt", struct.pack(">II", 0, 10240))
        draft_contig_truns = (
            build_trun(0x000201, [len(f) for f in c0], 0)
            + build_trun(0x000200, [len(f) for f in c1])
            + build_trun(0x000201, [len(f) for f in c2], 0)
        )
        draft_contig_moof = _pack_box(b"moof", _pack_box(b"traf", tfhd_7 + tfdt_contig + draft_contig_truns))
        c_off0 = len(draft_contig_moof) + 8
        c_off2 = c_off0 + sum(len(f) for f in c0) + sum(len(f) for f in c1) + len(c_gap)
        contig_seg = (
            _pack_box(
                b"moof",
                _pack_box(
                    b"traf",
                    tfhd_7
                    + tfdt_contig
                    + build_trun(0x000201, [len(f) for f in c0], c_off0)
                    + build_trun(0x000200, [len(f) for f in c1])
                    + build_trun(0x000201, [len(f) for f in c2], c_off2),
                ),
            )
            + _pack_box(b"mdat", mdat_payload_contig)
        )

        # 3. Multi-traf filtering (moof #1: track 2 meta BEFORE track 7 audio; moof #2: track 7 audio BEFORE track 2 meta)
        tfhd_2 = _pack_box(b"tfhd", struct.pack(">III", 0x020008, 2, 500))
        meta_blob1 = b"\x11" * 32 + b"\x22" * 32
        aud_a = [make_marker_frame(i, 48 + i * 4) for i in range(3)]
        aud_b = [make_marker_frame(3 + i, 64 + i * 2) for i in range(2)]
        draft_mt1 = _pack_box(
            b"moof",
            _pack_box(b"traf", tfhd_2 + _pack_box(b"tfdt", struct.pack(">II", 0, 999999)) + build_trun(0x000201, [32, 32], 0))
            + _pack_box(
                b"traf",
                tfhd_7
                + _pack_box(b"tfdt", struct.pack(">II", 0, 88200))
                + build_trun(0x000201, [len(f) for f in aud_a], 0)
                + build_trun(0x000201, [len(f) for f in aud_b], 0),
            ),
        )
        m1_base = len(draft_mt1) + 8
        m1_aud_a = m1_base + len(meta_blob1)
        m1_aud_b = m1_aud_a + sum(len(f) for f in aud_a)
        mt1 = (
            _pack_box(
                b"moof",
                _pack_box(b"traf", tfhd_2 + _pack_box(b"tfdt", struct.pack(">II", 0, 999999)) + build_trun(0x000201, [32, 32], m1_base))
                + _pack_box(
                    b"traf",
                    tfhd_7
                    + _pack_box(b"tfdt", struct.pack(">II", 0, 88200))
                    + build_trun(0x000201, [len(f) for f in aud_a], m1_aud_a)
                    + build_trun(0x000201, [len(f) for f in aud_b], m1_aud_b),
                ),
            )
            + _pack_box(b"mdat", meta_blob1 + b"".join(aud_a) + b"".join(aud_b))
        )

        aud_c = [make_marker_frame(5 + i, 80 + i * 3) for i in range(5)]
        meta_blob2 = b"\x33" * 40
        draft_mt2 = _pack_box(
            b"moof",
            _pack_box(b"traf", tfhd_7 + build_trun(0x000201, [len(f) for f in aud_c], 0))
            + _pack_box(b"traf", tfhd_2 + _pack_box(b"tfdt", struct.pack(">II", 0, 123456)) + build_trun(0x000201, [40], 0)),
        )
        m2_base = len(draft_mt2) + 8
        m2_meta = m2_base + sum(len(f) for f in aud_c)
        mt2 = (
            _pack_box(
                b"moof",
                _pack_box(b"traf", tfhd_7 + build_trun(0x000201, [len(f) for f in aud_c], m2_base))
                + _pack_box(b"traf", tfhd_2 + _pack_box(b"tfdt", struct.pack(">II", 0, 123456)) + build_trun(0x000201, [40], m2_meta)),
            )
            + _pack_box(b"mdat", b"".join(aud_c) + meta_blob2)
        )
        multi_traf_seg = mt1 + mt2

        # 4. Negative, INT32_MIN, past-end, and overflow sample_size segments
        sample_payload = b"".join(make_marker_frame(i, 32) for i in range(3))
        bad_neg = _pack_box(b"moof", _pack_box(b"traf", tfhd_7 + build_trun(0x000201, [32], -64))) + _pack_box(b"mdat", sample_payload)
        bad_min = _pack_box(b"moof", _pack_box(b"traf", tfhd_7 + build_trun(0x000201, [32], -2147483648))) + _pack_box(b"mdat", sample_payload)
        bad_past = _pack_box(b"moof", _pack_box(b"traf", tfhd_7 + build_trun(0x000201, [32], 65536))) + _pack_box(b"mdat", sample_payload)
        draft_sz = _pack_box(b"moof", _pack_box(b"traf", tfhd_7 + build_trun(0x000201, [0xFFFFFFFF], 0)))
        bad_size = _pack_box(b"moof", _pack_box(b"traf", tfhd_7 + build_trun(0x000201, [0xFFFFFFFF], len(draft_sz) + 8))) + _pack_box(
            b"mdat", sample_payload
        )

        # 5. Partial OOB trun: trun#0 valid (3 frames), trun#1 OOB, trun#2 omitted data_offset
        p0 = [make_marker_frame(i, 36) for i in range(3)]
        draft_part = _pack_box(
            b"moof",
            _pack_box(
                b"traf",
                tfhd_7
                + build_trun(0x000201, [36, 36, 36], 0)
                + build_trun(0x000201, [36], 99999)
                + build_trun(0x000200, [36]),
            ),
        )
        partial_oob = (
            _pack_box(
                b"moof",
                _pack_box(
                    b"traf",
                    tfhd_7
                    + build_trun(0x000201, [36, 36, 36], len(draft_part) + 8)
                    + build_trun(0x000201, [36], 99999)
                    + build_trun(0x000200, [36]),
                ),
            )
            + _pack_box(b"mdat", b"".join(p0) + b"\x99" * 64)
        )

        # 6. File-absolute base_data_offset (> segment len) in HLS byte-range subsegment -> moof-relative fallback
        ab = [make_marker_frame(i, 44 + i * 2) for i in range(6)]
        tfhd_abs = _pack_box(b"tfhd", struct.pack(">IIQI", 0x000009, 7, 5000000, 1024))
        tfdt_abs = _pack_box(b"tfdt", struct.pack(">II", 0, 20480))
        draft_abs = _pack_box(b"moof", _pack_box(b"traf", tfhd_abs + tfdt_abs + build_trun(0x000201, [len(f) for f in ab], 0)))
        abs_base_seg = (
            _pack_box(
                b"moof",
                _pack_box(b"traf", tfhd_abs + tfdt_abs + build_trun(0x000201, [len(f) for f in ab], len(draft_abs) + 8)),
            )
            + _pack_box(b"mdat", b"".join(ab))
        )

        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            src = base / "fp_harness.mm"
            binp = base / "fp_harness"
            src.write_text(FAIRPLAY_HARNESS_MM, encoding="utf-8")
            _compile_harness(src, binp)
            blobs = [
                ("init.mp4", multi_init),
                ("explicit.m4s", explicit_seg),
                ("contig.m4s", contig_seg),
                ("multitraf.m4s", multi_traf_seg),
                ("bad_neg.m4s", bad_neg),
                ("bad_min.m4s", bad_min),
                ("bad_past.m4s", bad_past),
                ("bad_size.m4s", bad_size),
                ("partial_oob.m4s", partial_oob),
                ("abs_base.m4s", abs_base_seg),
            ]
            paths: list[str] = []
            for name, payload in blobs:
                p = base / name
                p.write_bytes(payload)
                paths.append(str(p))
            out = subprocess.run(
                [str(binp), "multi_trun_and_traf_tests", *paths],
                check=True,
                capture_output=True,
                text=True,
                timeout=20.0,
            )
            self.assertIn("MULTI_TRUN_TRAF_OK exp=23 contig=18 mt=10 part=3 abs=6", out.stdout)

    def test_fairplay_key_cache_and_auto_flush_loop_breaker_asan(self):
        aac_init, aac_seg = _build_synthetic_encrypted_fmp4("aac", xor_key=0x5A, multi_trun=True)
        m3u8_2key = (
            "#EXTM3U\n#EXT-X-VERSION:7\n"
            '#EXT-X-KEY:METHOD=SAMPLE-AES,URI="skd://itunes.apple.com/P000000000/s1/e1",KEYFORMAT="com.apple.streamingkeydelivery"\n'
            '#EXT-X-MAP:URI="/aac_init.mp4"\n'
            "#EXTINF:1.0,\n/aac_seg.m4s\n"
            '#EXT-X-KEY:METHOD=SAMPLE-AES,URI="skd://itunes.apple.com/p1064019695/c6",KEYFORMAT="com.apple.streamingkeydelivery"\n'
            "#EXTINF:1.0,\n/aac_seg.m4s\n"
        ).encode("utf-8")
        m3u8_5key = (
            "#EXTM3U\n#EXT-X-VERSION:7\n"
            '#EXT-X-MAP:URI="/aac_init.mp4"\n'
            '#EXT-X-KEY:METHOD=SAMPLE-AES,URI="skd://itunes.apple.com/P000000000/s1/e1",KEYFORMAT="com.apple.streamingkeydelivery"\n'
            "#EXTINF:1.0,\n/aac_seg.m4s\n"
            '#EXT-X-KEY:METHOD=SAMPLE-AES,URI="skd://itunes.apple.com/p1064019696/c6",KEYFORMAT="com.apple.streamingkeydelivery"\n'
            "#EXTINF:1.0,\n/aac_seg.m4s\n"
            '#EXT-X-KEY:METHOD=SAMPLE-AES,URI="skd://itunes.apple.com/p1064019696/c7",KEYFORMAT="com.apple.streamingkeydelivery"\n'
            "#EXTINF:1.0,\n/aac_seg.m4s\n"
            '#EXT-X-KEY:METHOD=SAMPLE-AES,URI="skd://itunes.apple.com/p1064019696/c8",KEYFORMAT="com.apple.streamingkeydelivery"\n'
            "#EXTINF:1.0,\n/aac_seg.m4s\n"
            '#EXT-X-KEY:METHOD=SAMPLE-AES,URI="skd://itunes.apple.com/p1064019696/c9",KEYFORMAT="com.apple.streamingkeydelivery"\n'
            "#EXTINF:1.0,\n/aac_seg.m4s\n"
        ).encode("utf-8")
        http_srv = MockFairPlayHttpServer(
            {
                "/two_key.m3u8": m3u8_2key,
                "/five_key.m3u8": m3u8_5key,
                "/aac_init.mp4": aac_init,
                "/aac_seg.m4s": aac_seg,
                "/cert.der": b"MOCK_APPLE_FPS_CERT_DER_BYTES_0123456789",
            }
        )
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            sock_path = base / "corefp.sock"
            flush_log = base / "flush_guard.log"
            kd_srv = MockCoreFpKdServer(sock_path, xor_key=0x5A)
            try:
                src = base / "fp_harness.mm"
                binp = base / "fp_harness"
                src.write_text(FAIRPLAY_HARNESS_MM, encoding="utf-8")
                _compile_harness(src, binp)
                out = subprocess.run(
                    [
                        str(binp),
                        "key_cache_and_flush_guard_tests",
                        str(sock_path),
                        f"{http_srv.base_url}/cert.der",
                        f"{http_srv.base_url}/ksm",
                        f"{http_srv.base_url}/two_key.m3u8",
                        f"{http_srv.base_url}/five_key.m3u8",
                        str(flush_log),
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=30.0,
                )
                self.assertIn("KEY_CACHE_AND_FLUSH_GUARD_OK", out.stdout)
                # Total KSM calls across all 3 controller runs:
                # run 1 (2-key + seek + flush): exactly 2 KSM calls (zero ping-pong!)
                # run 2 (5-key LRU): exactly 5 KSM calls
                # run 3 (2-key + 7 flushes): exactly 2 KSM calls (zero ping-pong during flush recovery!)
                # Total MUST be exactly 9!
                with http_srv.lock:
                    self.assertEqual(
                        len(http_srv.ksm_requests),
                        9,
                        f"expected exactly 9 KSM requests (2 + 5 + 2, zero ping-pong), got {len(http_srv.ksm_requests)}",
                    )
                with kd_srv.lock:
                    self.assertLessEqual(kd_srv.peak_decrypt, 4, f"decrypt cache exceeded LRU cap 4: peak={kd_srv.peak_decrypt}")
                    self.assertEqual(len(kd_srv.active_decrypt), 0, "decrypt session leaked")
                    self.assertEqual(len(kd_srv.active_exchange), 0, "exchange session leaked")
                    self.assertEqual(len(kd_srv.active_movie), 0, "movie_id session leaked")
                log_text = flush_log.read_text(encoding="utf-8")
                self.assertIn("requeueing from 0.250000 (flushTime)", log_text)
                self.assertIn("audio renderer automatic flush loop detected", log_text)
            finally:
                kd_srv.close()
                http_srv.close()


if __name__ == "__main__":
    unittest.main()
