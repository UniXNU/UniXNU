// SPDX-License-Identifier: BSD-2-Clause-Patent
// Owner runtime bridge for stock macOS Music.app on boards without Apple SEP hardware.
// Replaces FairPlay-encrypted catalog HLS assets on ITMPAVItem with local DRM-free silent
// PCM assets of matching duration so native lyrics, queue, and Now Playing clocks run
// natively while actual audio playback runs through the in-process C++17 EME+MSE controller.

#import <AVFoundation/AVFoundation.h>
#import <CoreFoundation/CoreFoundation.h>
#import <CoreMedia/CoreMedia.h>
#import <Foundation/Foundation.h>
#import <dispatch/dispatch.h>
#import <objc/message.h>
#import <objc/runtime.h>

#include "MusicEmeController.hpp"
#include "MusicFairPlayController.hpp"

#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <math.h>
#include <os/lock.h>
#include <os/log.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/time.h>
#include <unistd.h>

#include <algorithm>
#include <atomic>
#include <string>
#include <vector>

@interface UniXNUBridgedTrackMeta : NSObject
@property (nonatomic, copy) NSString *hlsUrl;
@property (nonatomic, copy) NSString *certUrl;
@property (nonatomic, copy) NSString *ksmUrl;
@property (nonatomic, strong) id storeRequestContext;
@property (nonatomic, assign) int64_t keyServerProtocolType;
@property (nonatomic, assign) int64_t keyServerAdamID;
@property (nonatomic, assign) int64_t secondaryAdamID;
@end

@implementation UniXNUBridgedTrackMeta
- (instancetype)init {
    self = [super init];
    if (self) {
        _keyServerProtocolType = -1;
    }
    return self;
}
@end

namespace {

const void *kBridgedAdamIDKey = &kBridgedAdamIDKey;
const void *kBridgedDurationKey = &kBridgedDurationKey;
const void *kBridgedTrackMetaKey = &kBridgedTrackMetaKey;
const void *kITMPPlayerItemKey = &kITMPPlayerItemKey;

thread_local __unsafe_unretained NSURL *tl_silentAssetOverrideURL = nil;
thread_local __unsafe_unretained UniXNUBridgedTrackMeta *tl_capturedTrackMeta = nil;
thread_local bool tl_forceUnbridged = false;
thread_local int tl_internalSeekDepth = 0;

struct ScopedSilentOverride {
    NSURL *held;
    __unsafe_unretained NSURL *prev;
    UniXNUBridgedTrackMeta *heldMeta;
    __unsafe_unretained UniXNUBridgedTrackMeta *prevMeta;
    explicit ScopedSilentOverride(NSURL *url, UniXNUBridgedTrackMeta *meta)
        : held(url), prev(tl_silentAssetOverrideURL), heldMeta(meta), prevMeta(tl_capturedTrackMeta) {
        tl_silentAssetOverrideURL = held;
        tl_capturedTrackMeta = heldMeta;
        tl_forceUnbridged = false;
    }
    ~ScopedSilentOverride() {
        tl_silentAssetOverrideURL = prev;
        tl_capturedTrackMeta = prevMeta;
    }
};

struct ScopedInternalSeek {
    ScopedInternalSeek() { ++tl_internalSeekDepth; }
    ~ScopedInternalSeek() { --tl_internalSeekDepth; }
};

struct UnfairLockGuard {
    os_unfair_lock *lk;
    explicit UnfairLockGuard(os_unfair_lock &l) : lk(&l) { os_unfair_lock_lock(lk); }
    ~UnfairLockGuard() { os_unfair_lock_unlock(lk); }
};

os_unfair_lock g_lock = OS_UNFAIR_LOCK_INIT;
os_unfair_lock g_emeInitLock = OS_UNFAIR_LOCK_INIT;
int64_t g_activeAdamID = 0;
uint64_t g_loadSeq = 0;
int g_lastLoadBackendMode = 0;
float g_desiredVolume = 1.0f;
bool g_lastSentPlaying = false;
bool g_hasSentPlayState = false;
double g_targetStartSec = 0.0;
double g_seekGraceUntilMono = 0.0;
double g_lastLoadSentMono = 0.0;
// Guarded by g_lock: play-state reconciliation (see playStateAction).
double g_playMismatchSinceMono = 0.0;
double g_lastPlayStateResendMono = 0.0;
// Set once AppKit posts NSApplicationDidFinishLaunchingNotification, i.e. after Music checked in with
// LaunchServices and claimed the application serial number (ASN) talagentd reserved for it.
std::atomic<bool> g_appFinishedLaunching{false};
std::atomic<bool> g_terminating{false};
std::atomic<bool> g_terminationStopSent{false};
std::atomic<unixnu::music::MusicEmeController *> g_emePtr{nullptr};
std::atomic<unixnu::music::MusicFairPlayController *> g_fpPtr{nullptr};
std::atomic<int> g_backendMode{0};   // 0 = unset, 1 = FairPlay (Phase B), 2 = Widevine (EME)
std::atomic<int> g_backendPolicy{0}; // 0 = auto, 1 = strict fairplay, 2 = widevine only
__unsafe_unretained dispatch_queue_t g_pollQueue = nil;
__unsafe_unretained dispatch_source_t g_pollTimer = nil;

struct WeakState {
    __weak AVPlayerItem *activePlayerItem = nil;
    __weak AVPlayer *observedPlayer = nil;
};

WeakState &weakStateLocked() {
    static WeakState *s = new WeakState();
    return *s;
}

// Lyric clock alignment. The sidecar reports the media element clock and the wall-clock time it was sampled
// (time_sampled_at), so its playhead is extrapolated by the sample's age. Realigning means seeking Music's silent
// player, and on hardware that seek stalls the player for ~0.55 s (rate 0 until SeekDidComplete, then the rate is
// restored) and makes the lyrics view jump. With a tolerance near that stall every realignment caused the next
// one, about every 1.25 s, so the lyrics kept bouncing between lines.
//
// Two mechanisms prevent both startup lag (~0.85 s while Chrome starts mk.play()) and bounce loops:
//   1. One-shot post-play alignment (postPlaySyncPending): armed on play start, resume, seek, or Chrome
//      entering playing on the active track. After kClockPostPlaySettle (0.8 s) of continuous playback, one
//      alignment fires if |residual| > kClockPostPlayThreshold (0.18 s), then clears postPlaySyncPending.
//   2. Steady-state alignment: tightened to kClockResyncThreshold (0.45 s; errors in 0.45..1.0 s must persist
//      for kClockResyncPersistSeconds so +/-0.5 s whole-second rounding never triggers false seeks) with a
//      kClockResyncCooldown (6.0 s) cooldown between fresh realignments while keeping kClockResyncGrace (2.0 s)
//      for the single optional follow-up refinement after learning the device's seek lead.
constexpr double kClockResyncThreshold = 0.45;
constexpr double kClockResyncImmediateThreshold = 1.0;
constexpr double kClockResyncPersistSeconds = 0.65;
constexpr double kClockResyncGrace = 2.0;
constexpr double kClockResyncCooldown = 6.0;
constexpr double kClockPostPlayThreshold = 0.18;
constexpr double kClockPostPlaySettle = 0.8;
constexpr double kMaxSampleAge = 1.5;
constexpr double kSeekLeadInitial = 0.5;
constexpr double kSeekLeadMax = 1.2;
// After a realignment, one follow-up seek with the freshly learned lead is allowed when the first look still finds
// the clocks this far apart (e.g. a 1.2 s stall under load against the initial 0.5 s lead). Never more than one,
// so a wrong lead cannot restart the loop.
constexpr double kClockFollowUpThreshold = 0.3;
// Buffering / cold-start playhead pinning: keep the silent WAV near targetStart via seekToTime: (NEVER
// [AVPlayer setRate:0], which trips MPCPlaybackEngine's FSM back to PausedState) until Chrome starts playing
// this track, bounded by kBufferHoldMaxSeconds so UI never freezes forever on error.
constexpr double kBufferHoldThreshold = 0.6;
constexpr double kBufferHoldMinInterval = 0.8;
constexpr double kBufferHoldSettleDelay = 0.5;
constexpr double kBufferHoldMaxSeconds = 20.0;
// A load the sidecar lost (relaunched Chrome, failed setQueue) is requested again at most this often.
constexpr double kLoadResendInterval = 10.0;
// Music plays but the sidecar's page is paused on the same track (or the reverse) for this long: a play or pause
// was lost on the way (e.g. it arrived while a load settled). Resend it, at most every kPlayStateResendInterval.
constexpr double kPlayStateMismatchSeconds = 3.0;
constexpr double kPlayStateResendInterval = 5.0;

struct ClockSyncState {
    double lead = kSeekLeadInitial;
    bool leadCheckPending = false;
    bool followUpAllowed = false;
    bool postPlaySyncPending = false;
    double graceUntil = 0.0;
    double cooldownUntil = 0.0;
    double playingSince = -1.0;
    double driftSince = -1.0;
    int driftSign = 0;
};

struct BufferHoldState {
    bool active = false;
    double targetStart = 0.0;
    double sinceMono = 0.0;
    double lastPinMono = -1.0;
};

// One look at the clocks. Returns true with *target when the silent player should be sought there; updates the
// grace period, steady-state cooldown, one-shot post-play sync state, and learned seek lead.
bool clockSyncStep(ClockSyncState &st, double localTime, double chromeTime, double sampleAgeSec, bool chromePlaying,
                   bool idMatch, double nowMono, double *target) {
    if (!chromePlaying || !idMatch) {
        st.postPlaySyncPending = true;
        st.playingSince = -1.0;
        st.leadCheckPending = false;
        st.followUpAllowed = false;
        st.driftSince = -1.0;
        st.driftSign = 0;
        return false;
    }
    if (st.playingSince < 0.0) {
        st.playingSince = nowMono;
    }
    if (nowMono < st.graceUntil) {
        st.driftSince = -1.0;
        st.driftSign = 0;
        return false;
    }
    if (!isfinite(localTime) || !isfinite(chromeTime) || chromeTime < 0.0 || !isfinite(sampleAgeSec) ||
        sampleAgeSec < 0.0 || sampleAgeSec > kMaxSampleAge) {
        return false;
    }
    double expected = chromeTime + sampleAgeSec;
    double residual = localTime - expected;
    bool followUp = false;
    if (st.leadCheckPending) {
        double prevLead = st.lead;
        st.lead = std::min(kSeekLeadMax, std::max(0.0, st.lead - residual));
        st.leadCheckPending = false;
        // Only refine when the freshly learned lead actually moved; if lead is already saturated at
        // 0 or kSeekLeadMax, repeating a seek 2 s later with the same lead would only thrash.
        followUp = st.followUpAllowed && fabs(residual) > kClockFollowUpThreshold &&
                   fabs(st.lead - prevLead) > 0.05;
        st.followUpAllowed = false;
    }
    bool postPlaySync = false;
    if (!followUp && st.postPlaySyncPending) {
        if ((nowMono - st.playingSince) < kClockPostPlaySettle) {
            st.driftSince = -1.0;
            st.driftSign = 0;
            return false;
        }
        st.postPlaySyncPending = false;
        if (fabs(residual) > kClockPostPlayThreshold) {
            postPlaySync = true;
        }
    }
    bool steadySync = false;
    if (!followUp && !postPlaySync) {
        if (nowMono < st.cooldownUntil) {
            st.driftSince = -1.0;
            st.driftSign = 0;
            return false;
        }
        double absRes = fabs(residual);
        if (absRes <= kClockResyncThreshold) {
            st.driftSince = -1.0;
            st.driftSign = 0;
            return false;
        }
        int sign = (residual > 0.0) ? 1 : -1;
        if (absRes > kClockResyncImmediateThreshold) {
            steadySync = true;
        } else {
            if (st.driftSign != sign || st.driftSince < 0.0) {
                st.driftSign = sign;
                st.driftSince = nowMono;
                return false;
            }
            if ((nowMono - st.driftSince) < kClockResyncPersistSeconds) {
                return false;
            }
            steadySync = true;
        }
    }
    if (!followUp && !postPlaySync && !steadySync) {
        return false;
    }
    st.postPlaySyncPending = false;
    if (!followUp) {
        st.followUpAllowed = true;  // a fresh realignment may be refined once after grace
        st.cooldownUntil = nowMono + kClockResyncCooldown;
    } else {
        st.cooldownUntil = std::max(st.cooldownUntil, nowMono + kClockResyncCooldown);
    }
    st.driftSince = -1.0;
    st.driftSign = 0;
    *target = expected + st.lead;
    st.graceUntil = nowMono + kClockResyncGrace;
    st.leadCheckPending = true;
    return true;
}

// Decide whether to pin the silent player back to targetStart while waiting for the playback backend
// to start playing the active bridged track (cold start, DRM/FairPlay/MusicKit loading, or track switch).
bool bufferHoldStep(BufferHoldState &st, bool wantPlaying, bool chromePlayingThisTrack, bool trackEnded,
                    bool backendError, double localTime, double nowMono, double *pinTarget) {
    if (!st.active) {
        return false;
    }
    if (!wantPlaying || chromePlayingThisTrack || trackEnded || backendError) {
        st.active = false;
        return false;
    }
    if ((nowMono - st.sinceMono) >= kBufferHoldMaxSeconds) {
        st.active = false;
        return false;
    }
    if ((nowMono - st.sinceMono) < kBufferHoldSettleDelay) {
        return false;
    }
    if (st.lastPinMono >= 0.0 && (nowMono - st.lastPinMono) < kBufferHoldMinInterval) {
        return false;
    }
    if (!isfinite(localTime) || localTime <= st.targetStart + kBufferHoldThreshold) {
        return false;
    }
    st.lastPinMono = nowMono;
    *pinTarget = st.targetStart;
    return true;
}

enum class PlayStateAction { None = 0, Play = 1, Pause = 2 };
enum class SidecarPlayState { Other = 0, Playing = 1, Paused = 2 };

PlayStateAction playStateAction(bool wantPlaying, bool idMatch, bool sidecarLoading, SidecarPlayState state,
                                double mismatchSeconds, double secondsSinceLastResend) {
    if (!idMatch || sidecarLoading || mismatchSeconds < kPlayStateMismatchSeconds ||
        secondsSinceLastResend < kPlayStateResendInterval) {
        return PlayStateAction::None;
    }
    if (wantPlaying && state == SidecarPlayState::Paused) {
        return PlayStateAction::Play;
    }
    if (!wantPlaying && state == SidecarPlayState::Playing) {
        return PlayStateAction::Pause;
    }
    return PlayStateAction::None;
}

// Guarded by g_lock.
ClockSyncState &clockSyncLocked() {
    static ClockSyncState *s = new ClockSyncState();
    return *s;
}

// Guarded by g_lock.
BufferHoldState &bufferHoldLocked() {
    static BufferHoldState *s = new BufferHoldState();
    return *s;
}

void armPlaybackSyncLocked(ClockSyncState &cs, BufferHoldState &bh, double targetStart, double nowMono,
                           bool wantPlay, bool resetHoldTimer) {
    cs.leadCheckPending = false;
    cs.followUpAllowed = false;
    cs.playingSince = -1.0;
    cs.driftSince = -1.0;
    cs.driftSign = 0;
    if (wantPlay) {
        cs.postPlaySyncPending = true;
        cs.cooldownUntil = 0.0;
        if (resetHoldTimer) {
            bh.active = true;
            bh.targetStart = targetStart;
            bh.sinceMono = nowMono;
            bh.lastPinMono = -1.0;
        }
    } else {
        cs.postPlaySyncPending = false;
        bh.active = false;
        bh.sinceMono = 0.0;
        bh.lastPinMono = -1.0;
    }
}

void clearPlaybackSyncLocked(ClockSyncState &cs, BufferHoldState &bh) {
    cs.leadCheckPending = false;
    cs.followUpAllowed = false;
    cs.postPlaySyncPending = false;
    cs.playingSince = -1.0;
    cs.driftSince = -1.0;
    cs.driftSign = 0;
    bh.active = false;
    bh.sinceMono = 0.0;
    bh.lastPinMono = -1.0;
}

os_log_t bridgeLog() {
    static os_log_t log = os_log_create("org.unixnu.music-bridge", "sync");
    return log;
}

// Seconds since the sidecar sampled its clock; an older sidecar without time_sampled_at counts as fresh.
double sampleAgeSeconds(double sampledAt, double nowWall) {
    return sampledAt > 0.0 ? nowWall - sampledAt : 0.0;
}

bool shouldResendLoad(bool authorized, bool idMatch, bool sidecarLoading, bool wantPlaying, double secondsSinceLastLoad) {
    return authorized && !idMatch && !sidecarLoading && wantPlaying && secondsSinceLastLoad >= kLoadResendInterval;
}

double monotonicSeconds() {
    struct timespec ts {};
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return static_cast<double>(ts.tv_sec) + static_cast<double>(ts.tv_nsec) * 1e-9;
}

std::string resolveCoreFpSocketPath() {
    if (const char *v = getenv("UNIXNU_COREFP_SOCKET"); v && v[0] != '\0') {
        return std::string(v);
    }
    return "/private/var/run/unixnu-corefp-helper.sock";
}

enum class BackendPolicy : int {
    Auto = 0,
    FairPlayStrict = 1,
    WidevineOnly = 2,
};

BackendPolicy resolveBackendPolicy() {
    if (const char *env = getenv("UNIXNU_MUSIC_BACKEND"); env && env[0] != '\0') {
        if (strcasecmp(env, "widevine") == 0 || strcasecmp(env, "eme") == 0 || strcasecmp(env, "chrome") == 0) {
            return BackendPolicy::WidevineOnly;
        }
        if (strcasecmp(env, "fairplay") == 0 || strcasecmp(env, "native") == 0 || strcasecmp(env, "phaseb") == 0) {
            return BackendPolicy::FairPlayStrict;
        }
        if (strcasecmp(env, "auto") == 0) {
            return BackendPolicy::Auto;
        }
    }
    // Preserve backward compatibility with explicit Widevine CDP / FakeChrome harnesses when
    // UNIXNU_MUSIC_BACKEND is not explicitly set.
    if (const char *v = getenv("UNIXNU_MUSIC_EXTERNAL_CDP_HTTP"); v && v[0] != '\0') {
        return BackendPolicy::WidevineOnly;
    }
    if (const char *v = getenv("UNIXNU_MUSIC_CHROME_BIN"); v && v[0] != '\0') {
        return BackendPolicy::WidevineOnly;
    }
    return BackendPolicy::Auto;
}

bool canAutoFallbackFairPlayToWidevine() {
    return g_backendPolicy.load(std::memory_order_acquire) == static_cast<int>(BackendPolicy::Auto);
}

unixnu::music::MusicEmeController *createEmeController() {
    unixnu::music::EmeConfig cfg;
    if (const char *v = getenv("UNIXNU_MUSIC_SIDECAR_DIR"); v && v[0] != '\0') {
        cfg.stateDir = v;
    }
    if (const char *v = getenv("UNIXNU_MUSIC_WEBAPP_DIR"); v && v[0] != '\0') {
        cfg.webappDir = v;
    }
    if (const char *v = getenv("UNIXNU_MUSIC_CHROME_BIN"); v && v[0] != '\0') {
        cfg.chromeBin = v;
    }
    if (const char *v = getenv("UNIXNU_MUSIC_EXTERNAL_CDP_HTTP"); v && v[0] != '\0') {
        cfg.externalCdpHttp = v;
    }
    if (const char *v = getenv("UNIXNU_MUSIC_LOGIN_URL"); v && v[0] != '\0') {
        cfg.loginUrl = v;
    } else if (const char *v2 = getenv("APPLE_MUSIC_WEB_URL"); v2 && v2[0] != '\0') {
        cfg.loginUrl = v2;
    }
    if (const char *v = getenv("UNIXNU_MUSIC_PLAYER_URL"); v && v[0] != '\0') {
        cfg.playerUrl = v;
    }
    if (const char *v = getenv("UNIXNU_MUSIC_TEST_BOOTSTRAP_JS"); v && v[0] != '\0') {
        cfg.testBootstrapJs = v;
    }
    auto *created = new unixnu::music::MusicEmeController(std::move(cfg));
    created->setAppFinishedLaunching(g_appFinishedLaunching.load(std::memory_order_acquire));
    return created;
}

int ensureBackendInitialized() {
    int mode = g_backendMode.load(std::memory_order_acquire);
    if (mode != 0) {
        return mode;
    }
    UnfairLockGuard guard(g_emeInitLock);
    mode = g_backendMode.load(std::memory_order_relaxed);
    if (mode != 0) {
        return mode;
    }
    BackendPolicy policy = resolveBackendPolicy();
    g_backendPolicy.store(static_cast<int>(policy), std::memory_order_release);
    bool useFairPlay = false;
    if (policy == BackendPolicy::FairPlayStrict) {
        useFairPlay = true;
    } else if (policy == BackendPolicy::Auto) {
        // Default to native Phase B FairPlay when unixnu-corefp-helper reports kd_fps_decrypt ready;
        // gracefully fall back to Widevine EME when proprietary CoreFP blobs are not staged.
        useFairPlay = unixnu::music::probeCoreFpFairPlayAvailable(resolveCoreFpSocketPath(), 0.5);
    }
    if (useFairPlay) {
        unixnu::music::FairPlayConfig cfg;
        cfg.corefpSocketPath = resolveCoreFpSocketPath();
        if (const char *v = getenv("UNIXNU_MUSIC_FAIRPLAY_LOG"); v && v[0] != '\0') {
            cfg.logPath = v;
        }
        if (const char *v = getenv("UNIXNU_MUSIC_QUALITY"); v && v[0] != '\0') {
            cfg.qualityPreference = v;
        }
        if (const char *v = getenv("UNIXNU_MUSIC_TEST_CERT_URL"); v && v[0] != '\0') {
            cfg.testCertUrl = v;
        }
        if (const char *v = getenv("UNIXNU_MUSIC_TEST_KSM_URL"); v && v[0] != '\0') {
            cfg.testKsmHttpUrl = v;
        }
        if (const char *v = getenv("UNIXNU_MUSIC_FAIRPLAY_DISABLE_AUDIO"); v && strcmp(v, "1") == 0) {
            cfg.disableAudioOutputForTesting = true;
        }
        auto *created = new unixnu::music::MusicFairPlayController(std::move(cfg));
        created->setAppFinishedLaunching(g_appFinishedLaunching.load(std::memory_order_acquire));
        g_fpPtr.store(created, std::memory_order_release);
        created->setAppFinishedLaunching(g_appFinishedLaunching.load(std::memory_order_acquire));
        g_backendMode.store(1, std::memory_order_release);
        os_log(bridgeLog(), "MusicBridge selected native FairPlay Streaming backend (Phase B, policy=%{public}s)",
               policy == BackendPolicy::FairPlayStrict ? "fairplay" : "auto");
        return 1;
    }
    auto *created = createEmeController();
    g_emePtr.store(created, std::memory_order_release);
    created->setAppFinishedLaunching(g_appFinishedLaunching.load(std::memory_order_acquire));
    g_backendMode.store(2, std::memory_order_release);
    os_log(bridgeLog(), "MusicBridge selected Widevine EME+MSE fallback backend");
    return 2;
}

void backendWarmup() {
    if (ensureBackendInitialized() == 1) {
        g_fpPtr.load(std::memory_order_acquire)->warmup();
    } else {
        g_emePtr.load(std::memory_order_acquire)->warmup();
    }
}

int backendLoadPlay(const unixnu::music::FairPlayTrackRequest &req) {
    if (ensureBackendInitialized() == 1) {
        g_fpPtr.load(std::memory_order_acquire)->loadPlay(req);
        return 1;
    }
    g_emePtr.load(std::memory_order_acquire)->loadPlay(req.adamId, req.startTimeSec, req.play, req.volume);
    return 2;
}

void backendPlay() {
    if (ensureBackendInitialized() == 1) {
        g_fpPtr.load(std::memory_order_acquire)->play();
    } else {
        g_emePtr.load(std::memory_order_acquire)->play();
    }
}

void backendPause() {
    if (ensureBackendInitialized() == 1) {
        g_fpPtr.load(std::memory_order_acquire)->pause();
    } else {
        g_emePtr.load(std::memory_order_acquire)->pause();
    }
}

void backendSeek(double sec) {
    if (ensureBackendInitialized() == 1) {
        g_fpPtr.load(std::memory_order_acquire)->seek(sec);
    } else {
        g_emePtr.load(std::memory_order_acquire)->seek(sec);
    }
}

void backendSetVolume(double vol) {
    if (ensureBackendInitialized() == 1) {
        g_fpPtr.load(std::memory_order_acquire)->setVolume(vol);
    } else {
        g_emePtr.load(std::memory_order_acquire)->setVolume(vol);
    }
}

void backendStop() {
    if (ensureBackendInitialized() == 1) {
        g_fpPtr.load(std::memory_order_acquire)->stop();
    } else {
        g_emePtr.load(std::memory_order_acquire)->stop();
    }
}

unixnu::music::EmeStateSnapshot backendGetState(int *outMode = nullptr) {
    int mode = ensureBackendInitialized();
    if (outMode) {
        *outMode = mode;
    }
    if (mode == 1) {
        return g_fpPtr.load(std::memory_order_acquire)->getState();
    }
    return g_emePtr.load(std::memory_order_acquire)->getState();
}

const char *activeBackendLabel(int mode = -1) {
    int eff = (mode > 0) ? mode : g_backendMode.load(std::memory_order_acquire);
    return (eff == 1) ? "FairPlay" : "EME";
}

// Synchronous teardown on Music.app termination (NSApplicationWillTerminateNotification or atexit).
// Stops playback and reaps any active controller synchronously (< 100 ms) so
// zero Chrome or helper sessions survive Music.app exit.
void sendTerminationStopOnce() {
    g_terminating.store(true, std::memory_order_release);
    bool expected = false;
    if (!g_terminationStopSent.compare_exchange_strong(expected, true, std::memory_order_acq_rel)) {
        return;
    }
    {
        UnfairLockGuard guard(g_lock);
        g_activeAdamID = 0;
        g_lastLoadBackendMode = 0;
        g_hasSentPlayState = false;
        g_lastSentPlaying = false;
        g_playMismatchSinceMono = 0.0;
        clearPlaybackSyncLocked(clockSyncLocked(), bufferHoldLocked());
    }
    if (unixnu::music::MusicFairPlayController *fp = g_fpPtr.load(std::memory_order_acquire)) {
        fp->shutdown();
    }
    if (unixnu::music::MusicEmeController *ctrl = g_emePtr.load(std::memory_order_acquire)) {
        ctrl->shutdown();
    }
}

void pruneSilenceCacheDir(const std::string &dirPath) {
    DIR *d = opendir(dirPath.c_str());
    if (!d) {
        return;
    }
    struct Entry {
        std::string path;
        time_t mtime;
    };
    std::vector<Entry> entries;
    while (struct dirent *ent = readdir(d)) {
        if (strncmp(ent->d_name, "silence_", 8) != 0) {
            continue;
        }
        std::string full = dirPath + "/" + ent->d_name;
        struct stat st {};
        if (lstat(full.c_str(), &st) == 0 && S_ISREG(st.st_mode)) {
            entries.push_back({full, st.st_mtime});
        }
    }
    closedir(d);
    if (entries.size() <= 16) {
        return;
    }
    std::sort(entries.begin(), entries.end(), [](const Entry &a, const Entry &b) {
        return a.mtime < b.mtime;
    });
    for (size_t i = 0; i + 16 < entries.size(); ++i) {
        unlink(entries[i].path.c_str());
    }
}

NSURL *ensureSilentWavForDuration(double seconds) {
    if (!isfinite(seconds) || seconds <= 0.5) {
        seconds = 240.0;
    } else if (seconds > 14400.0) {
        seconds = 14400.0;
    }
    uint32_t tenths = static_cast<uint32_t>(llround(seconds * 10.0));
    if (tenths < 5) {
        tenths = 5;
    }
    constexpr uint32_t kSampleRate = 8000;
    uint32_t dataBytes = tenths * (kSampleRate / 10);
    uint32_t totalBytes = 44 + dataBytes;

    std::string dirPath = std::string("/tmp/unixnu-music-silence-") + std::to_string(getuid());
    mkdir(dirPath.c_str(), 0700);
    struct stat dirSt {};
    if (lstat(dirPath.c_str(), &dirSt) != 0 || !S_ISDIR(dirSt.st_mode) || dirSt.st_uid != getuid()) {
        return nil;
    }
    chmod(dirPath.c_str(), 0700);

    std::string wavPath = dirPath + "/silence_" + std::to_string(tenths) + ".wav";
    struct stat fileSt {};
    if (lstat(wavPath.c_str(), &fileSt) == 0 && S_ISREG(fileSt.st_mode) &&
        static_cast<uint64_t>(fileSt.st_size) == totalBytes) {
        return [NSURL fileURLWithPath:[NSString stringWithUTF8String:wavPath.c_str()]];
    }

    std::string tmpTpl = dirPath + "/.tmp_XXXXXX";
    std::vector<char> tplBuf(tmpTpl.begin(), tmpTpl.end());
    tplBuf.push_back('\0');
    int fd = mkstemp(tplBuf.data());
    if (fd < 0) {
        return nil;
    }
    fchmod(fd, 0600);

    uint8_t header[44];
    uint32_t riffChunkSize = 36 + dataBytes;
    uint32_t fmtSize = 16;
    uint16_t audioFmt = 1; // PCM
    uint16_t numChannels = 1;
    uint32_t byteRate = kSampleRate;
    uint16_t blockAlign = 1;
    uint16_t bitsPerSample = 8;
    memcpy(header + 0, "RIFF", 4);
    memcpy(header + 4, &riffChunkSize, 4);
    memcpy(header + 8, "WAVEfmt ", 8);
    memcpy(header + 16, &fmtSize, 4);
    memcpy(header + 20, &audioFmt, 2);
    memcpy(header + 22, &numChannels, 2);
    memcpy(header + 24, &kSampleRate, 4);
    memcpy(header + 28, &byteRate, 4);
    memcpy(header + 32, &blockAlign, 2);
    memcpy(header + 34, &bitsPerSample, 2);
    memcpy(header + 36, "data", 4);
    memcpy(header + 40, &dataBytes, 4);

    bool ok = (write(fd, header, sizeof(header)) == sizeof(header));
    std::vector<uint8_t> chunk(std::min<uint32_t>(dataBytes, 65536u), 0x80u);
    uint32_t remaining = dataBytes;
    while (ok && remaining > 0) {
        uint32_t piece = std::min<uint32_t>(remaining, static_cast<uint32_t>(chunk.size()));
        ssize_t w = write(fd, chunk.data(), piece);
        if (w != static_cast<ssize_t>(piece)) {
            ok = false;
            break;
        }
        remaining -= piece;
    }
    close(fd);
    if (!ok || rename(tplBuf.data(), wavPath.c_str()) != 0) {
        unlink(tplBuf.data());
        return nil;
    }
    pruneSilenceCacheDir(dirPath);
    return [NSURL fileURLWithPath:[NSString stringWithUTF8String:wavPath.c_str()]];
}

int64_t invokeInt64Selector(id obj, SEL sel) {
    if (!obj || ![obj respondsToSelector:sel]) {
        return 0;
    }
    using Fn = int64_t (*)(id, SEL);
    return reinterpret_cast<Fn>(objc_msgSend)(obj, sel);
}

double invokeDoubleSelector(id obj, SEL sel) {
    if (!obj || ![obj respondsToSelector:sel]) {
        return 0.0;
    }
    using Fn = double (*)(id, SEL);
    return reinterpret_cast<Fn>(objc_msgSend)(obj, sel);
}

BOOL invokeBoolSelector(id obj, SEL sel) {
    if (!obj || ![obj respondsToSelector:sel]) {
        return NO;
    }
    using Fn = BOOL (*)(id, SEL);
    return reinterpret_cast<Fn>(objc_msgSend)(obj, sel);
}

id invokeObjSelector(id obj, SEL sel) {
    if (!obj || ![obj respondsToSelector:sel]) {
        return nil;
    }
    using Fn = id (*)(id, SEL);
    return reinterpret_cast<Fn>(objc_msgSend)(obj, sel);
}

NSURL *coerceAssetURL(id raw) {
    if (!raw) {
        return nil;
    }
    if ([raw isKindOfClass:[NSURL class]]) {
        return static_cast<NSURL *>(raw);
    }
    if ([raw isKindOfClass:[NSString class]]) {
        NSString *str = static_cast<NSString *>(raw);
        if (str.length == 0) {
            return nil;
        }
        return [str hasPrefix:@"/"] ? [NSURL fileURLWithPath:str] : [NSURL URLWithString:str];
    }
    return nil;
}

bool isUnencryptedLocalURL(NSURL *url, BOOL isHLS) {
    if (!url || !url.isFileURL || isHLS) {
        return false;
    }
    NSString *ext = url.pathExtension.lowercaseString ?: @"";
    if ([ext isEqualToString:@"movpkg"] || [ext isEqualToString:@"m3u8"] || [ext isEqualToString:@"m4p"]) {
        return false;
    }
    return true;
}

int64_t resolveBridgedAdamID(id item) {
    if (!item) {
        return 0;
    }
    NSNumber *cached = objc_getAssociatedObject(item, kBridgedAdamIDKey);
    if (cached != nil) {
        return cached.longLongValue;
    }
    int64_t subID = invokeInt64Selector(item, sel_registerName("storeSubscriptionAdamID"));
    int64_t storeID = invokeInt64Selector(item, sel_registerName("storeItemInt64ID"));
    int64_t adamID = (subID > 0) ? subID : storeID;
    if (adamID <= 0) {
        objc_setAssociatedObject(item, kBridgedAdamIDKey, @(0), OBJC_ASSOCIATION_RETAIN_NONATOMIC);
        return 0;
    }
    BOOL isHLS = invokeBoolSelector(item, sel_registerName("isHLSAsset"));
    id itavAsset = invokeObjSelector(item, sel_registerName("itavAsset"));
    // Only memoize once itavAsset has been populated so a purchased DRM-free local file
    // whose itavAsset is still nil at createAVAsset entry is not permanently misclassified.
    if (itavAsset != nil) {
        NSURL *assetURL = coerceAssetURL(invokeObjSelector(itavAsset, sel_registerName("assetURL")));
        if (isUnencryptedLocalURL(assetURL, isHLS)) {
            objc_setAssociatedObject(item, kBridgedAdamIDKey, @(0), OBJC_ASSOCIATION_RETAIN_NONATOMIC);
            return 0;
        }
        objc_setAssociatedObject(item, kBridgedAdamIDKey, @(adamID), OBJC_ASSOCIATION_RETAIN_NONATOMIC);
    }
    return adamID;
}

// Original IMPs
using IMP_Void = void (*)(id, SEL);
using IMP_HLS = void (*)(id, SEL, id, id, BOOL);
using IMP_Seek = void (*)(id, SEL, CMTime, CMTime, CMTime, void (^)(BOOL));
using IMP_Float = void (*)(id, SEL, float);
using IMP_ReplaceItem = void (*)(id, SEL, AVPlayerItem *);

IMP_Void g_orig_ITMP_createAVAsset = nullptr;
IMP_Void g_orig_ITMP_createAVPlayerItem = nullptr;
IMP_HLS g_orig_ITMP_setupForHLS = nullptr;
IMP_Void g_orig_ITMP_prepareProtected = nullptr;
IMP_Void g_orig_ITMP_didBecomeActive = nullptr;
IMP_Void g_orig_ITMP_didResignActive = nullptr;
IMP_Void g_orig_ITAVAsset_loadAVAsset = nullptr;
IMP_Seek g_orig_AVPlayerItem_seek = nullptr;
IMP_Float g_orig_AVPlayer_setRate = nullptr;
IMP_Void g_orig_AVPlayer_play = nullptr;
IMP_Void g_orig_AVPlayer_pause = nullptr;
IMP_Float g_orig_AVPlayer_setVolume = nullptr;
IMP_ReplaceItem g_orig_AVPlayer_replaceCurrentItem = nullptr;
IMP_ReplaceItem g_orig_AVQueuePlayer_replaceCurrentItem = nullptr;
IMP_Void g_orig_AVQueuePlayer_advanceToNextItem = nullptr;
IMP_Void g_orig_AVQueuePlayer_removeAllItems = nullptr;
IMP_Float g_orig_ITMPC_setRelVol = nullptr;
IMP_Float g_orig_MPC_setRelVol = nullptr;

void swz_ITMP_setupForHLS(id self, SEL _cmd, id asset, id keyStore, BOOL offline) {
    if (!tl_forceUnbridged && resolveBridgedAdamID(self) > 0) {
        return;
    }
    g_orig_ITMP_setupForHLS(self, _cmd, asset, keyStore, offline);
}

void swz_ITMP_prepareProtected(id self, SEL _cmd) {
    if (!tl_forceUnbridged && resolveBridgedAdamID(self) > 0) {
        return;
    }
    g_orig_ITMP_prepareProtected(self, _cmd);
}

id safeReadObjIvar(id obj, const char *ivarName) {
    if (!obj || !ivarName) {
        return nil;
    }
    Ivar iv = class_getInstanceVariable(object_getClass(obj), ivarName);
    if (!iv) {
        return nil;
    }
    const char *enc = ivar_getTypeEncoding(iv);
    if (!enc || enc[0] != '@') {
        return nil;
    }
    return object_getIvar(obj, iv);
}

int64_t safeReadInt64OrNumberSelector(id obj, SEL sel) {
    if (!obj || !sel || ![obj respondsToSelector:sel]) {
        return 0;
    }
    Method m = class_getInstanceMethod(object_getClass(obj), sel);
    if (!m) {
        return 0;
    }
    char retType[16] = {};
    method_getReturnType(m, retType, sizeof(retType));
    if (retType[0] == '@') {
        id v = reinterpret_cast<id (*)(id, SEL)>(objc_msgSend)(obj, sel);
        if ([v isKindOfClass:[NSNumber class]]) {
            return static_cast<NSNumber *>(v).longLongValue;
        }
        if ([v isKindOfClass:[NSString class]]) {
            const char *s = static_cast<NSString *>(v).UTF8String;
            return s ? atoll(s) : 0;
        }
        return 0;
    }
    if (retType[0] == 'q' || retType[0] == 'Q' || retType[0] == 'l' || retType[0] == 'L' ||
        retType[0] == 'i' || retType[0] == 'I') {
        return reinterpret_cast<int64_t (*)(id, SEL)>(objc_msgSend)(obj, sel);
    }
    return 0;
}

void captureHlsDictIntoMeta(id dictObj, UniXNUBridgedTrackMeta *meta) {
    if (!meta || ![dictObj isKindOfClass:[NSDictionary class]]) {
        return;
    }
    NSDictionary *d = static_cast<NSDictionary *>(dictObj);
    auto pickStr = [&](NSArray<NSString *> *keys) -> NSString * {
        for (NSString *k in keys) {
            id v = d[k];
            if ([v isKindOfClass:[NSURL class]]) return static_cast<NSURL *>(v).absoluteString;
            if ([v isKindOfClass:[NSString class]] && static_cast<NSString *>(v).length > 0) return static_cast<NSString *>(v);
        }
        return nil;
    };
    if (meta.certUrl.length == 0) {
        meta.certUrl = pickStr(@[@"hls-key-cert-url", @"mp-hls-key-cert-url", @"keyCertificateURL"]);
    }
    if (meta.ksmUrl.length == 0) {
        meta.ksmUrl = pickStr(@[@"enhanced-audio.hls-key-server-url", @"hls-key-server-url",
                                @"mp-hls-key-server-url", @"keyServerURL"]);
    }
    if (meta.keyServerAdamID <= 0) {
        for (NSString *k in @[@"hls-key-server-adam-id", @"key-server-adam-id", @"keyServerAdamID",
                              @"asset-adam-id", @"songId"]) {
            id v = d[k];
            int64_t cand = 0;
            if ([v isKindOfClass:[NSNumber class]]) {
                cand = static_cast<NSNumber *>(v).longLongValue;
            } else if ([v isKindOfClass:[NSString class]]) {
                const char *s = static_cast<NSString *>(v).UTF8String;
                cand = s ? atoll(s) : 0;
            }
            if (cand > 0) {
                meta.keyServerAdamID = cand;
                break;
            }
        }
    }
}

void captureKeyServerAdamIdFromObjects(id item, id itavAsset, UniXNUBridgedTrackMeta *meta) {
    if (!meta) {
        return;
    }
    if (meta.keyServerAdamID <= 0) {
        int64_t ks = 0;
        if (itavAsset) {
            ks = safeReadInt64OrNumberSelector(itavAsset, sel_registerName("keyServerAdamID"));
        }
        if (ks <= 0 && item) {
            ks = safeReadInt64OrNumberSelector(item, sel_registerName("keyServerAdamID"));
        }
        if (ks > 0) {
            meta.keyServerAdamID = ks;
        }
    }
    if (meta.secondaryAdamID <= 0 && item) {
        int64_t itemID = invokeInt64Selector(item, sel_registerName("storeItemInt64ID"));
        int64_t subID = invokeInt64Selector(item, sel_registerName("storeSubscriptionAdamID"));
        if (itemID > 0 && subID > 0 && itemID != subID) {
            meta.secondaryAdamID = itemID;
        }
    }
}

void swz_ITAVAsset_loadAVAsset(id self, SEL _cmd) {
    if (tl_silentAssetOverrideURL != nil) {
        NSURL *origURL = coerceAssetURL(invokeObjSelector(self, sel_registerName("assetURL")));
        if (origURL != nil && origURL.isFileURL) {
            NSString *ext = origURL.pathExtension.lowercaseString ?: @"";
            if (![ext isEqualToString:@"movpkg"] && ![ext isEqualToString:@"m3u8"] && ![ext isEqualToString:@"m4p"]) {
                tl_forceUnbridged = true;
                g_orig_ITAVAsset_loadAVAsset(self, _cmd);
                return;
            }
        }
        if (tl_capturedTrackMeta != nil) {
            if (origURL != nil && origURL.absoluteString.length > 0) {
                tl_capturedTrackMeta.hlsUrl = origURL.absoluteString;
            }
            captureHlsDictIntoMeta(invokeObjSelector(self, sel_registerName("hlsMetadataDict")), tl_capturedTrackMeta);
            captureKeyServerAdamIdFromObjects(nil, self, tl_capturedTrackMeta);
        }
        AVURLAsset *silentAsset = [AVURLAsset URLAssetWithURL:tl_silentAssetOverrideURL options:nil];
        if (silentAsset != nil && [self respondsToSelector:sel_registerName("setAvAsset:")]) {
            using SetFn = void (*)(id, SEL, id);
            reinterpret_cast<SetFn>(objc_msgSend)(self, sel_registerName("setAvAsset:"), silentAsset);
            return;
        }
    }
    g_orig_ITAVAsset_loadAVAsset(self, _cmd);
}

AVPlayerItem *extractPlayerItem(id item) {
    AVPlayerItem *pi = invokeObjSelector(item, sel_registerName("playerItem"));
    if (!pi) {
        id itavPI = invokeObjSelector(item, sel_registerName("itavPlayerItem"));
        pi = invokeObjSelector(itavPI, sel_registerName("avPlayerItem"));
    }
    return pi;
}

void swz_ITMP_createAVAsset(id self, SEL _cmd) {
    int64_t adamID = resolveBridgedAdamID(self);
    if (adamID <= 0) {
        g_orig_ITMP_createAVAsset(self, _cmd);
        return;
    }
    double dur = invokeDoubleSelector(self, sel_registerName("durationFromExternalMetadata"));
    if (dur <= 0.5) {
        dur = 240.0;
    }
    objc_setAssociatedObject(self, kBridgedDurationKey, @(dur), OBJC_ASSOCIATION_RETAIN_NONATOMIC);
    // Add 1.0s pad because durationFromExternalMetadata truncates totalTime_ms / 1000.
    NSURL *silentURL = ensureSilentWavForDuration(dur + 1.0);
    if (!silentURL) {
        g_orig_ITMP_createAVAsset(self, _cmd);
        return;
    }
    UniXNUBridgedTrackMeta *meta = [[UniXNUBridgedTrackMeta alloc] init];
    ScopedSilentOverride scope(silentURL, meta);
    g_orig_ITMP_createAVAsset(self, _cmd);
    if (tl_forceUnbridged) {
        objc_setAssociatedObject(self, kBridgedAdamIDKey, @(0), OBJC_ASSOCIATION_RETAIN_NONATOMIC);
    } else {
        id itav = invokeObjSelector(self, sel_registerName("itavAsset"));
        if (meta.hlsUrl.length == 0) {
            NSURL *u = coerceAssetURL(invokeObjSelector(itav, sel_registerName("assetURL")));
            if (u && u.absoluteString.length > 0) {
                meta.hlsUrl = u.absoluteString;
            }
            captureHlsDictIntoMeta(invokeObjSelector(itav, sel_registerName("hlsMetadataDict")), meta);
        }
        captureKeyServerAdamIdFromObjects(self, itav, meta);
        id ctx = safeReadObjIvar(self, "_storeRequestContext");
        if (ctx) {
            meta.storeRequestContext = ctx;
        }
        objc_setAssociatedObject(self, kBridgedTrackMetaKey, meta, OBJC_ASSOCIATION_RETAIN_NONATOMIC);
        objc_setAssociatedObject(self, kBridgedAdamIDKey, @(adamID), OBJC_ASSOCIATION_RETAIN_NONATOMIC);
    }
}

void syncTrackMetaToPlayerItem(id item, AVPlayerItem *pi) {
    if (!item || !pi) {
        return;
    }
    UniXNUBridgedTrackMeta *meta = objc_getAssociatedObject(item, kBridgedTrackMetaKey);
    if (!meta) {
        meta = [[UniXNUBridgedTrackMeta alloc] init];
    }
    id itav = invokeObjSelector(item, sel_registerName("itavAsset"));
    if (meta.hlsUrl.length == 0) {
        NSURL *u = coerceAssetURL(invokeObjSelector(itav, sel_registerName("assetURL")));
        if (u && u.absoluteString.length > 0) {
            meta.hlsUrl = u.absoluteString;
        }
        captureHlsDictIntoMeta(invokeObjSelector(itav, sel_registerName("hlsMetadataDict")), meta);
    }
    captureKeyServerAdamIdFromObjects(item, itav, meta);
    if (!meta.storeRequestContext) {
        id ctx = safeReadObjIvar(item, "_storeRequestContext");
        if (ctx) {
            meta.storeRequestContext = ctx;
        }
    }
    objc_setAssociatedObject(item, kBridgedTrackMetaKey, meta, OBJC_ASSOCIATION_RETAIN_NONATOMIC);
    objc_setAssociatedObject(pi, kBridgedTrackMetaKey, meta, OBJC_ASSOCIATION_RETAIN_NONATOMIC);
}

void swz_ITMP_createAVPlayerItem(id self, SEL _cmd) {
    g_orig_ITMP_createAVPlayerItem(self, _cmd);
    AVPlayerItem *pi = extractPlayerItem(self);
    if (pi) {
        objc_setAssociatedObject(pi, kITMPPlayerItemKey, @YES, OBJC_ASSOCIATION_RETAIN_NONATOMIC);
    }
    int64_t adamID = resolveBridgedAdamID(self);
    if (adamID <= 0) {
        return;
    }
    if (pi) {
        objc_setAssociatedObject(pi, kBridgedAdamIDKey, @(adamID), OBJC_ASSOCIATION_RETAIN_NONATOMIC);
        NSNumber *dur = objc_getAssociatedObject(self, kBridgedDurationKey);
        if (dur) {
            objc_setAssociatedObject(pi, kBridgedDurationKey, dur, OBJC_ASSOCIATION_RETAIN_NONATOMIC);
        }
        syncTrackMetaToPlayerItem(self, pi);
    }
}

void activateBridgedPlayerItem(AVPlayerItem *pi, int64_t adamID, bool wantPlay,
                               bool isResend = false, bool isFallbackReplay = false) {
    if (!pi || adamID <= 0) {
        return;
    }
    double startSec = CMTimeGetSeconds(pi.currentTime);
    if (!isfinite(startSec) || startSec < 0.0) {
        startSec = 0.0;
    }
    float vol = 1.0f;
    uint64_t myLoadSeq = 0;
    {
        UnfairLockGuard guard(g_lock);
        double now = monotonicSeconds();
        bool sameItem = (g_activeAdamID == adamID && weakStateLocked().activePlayerItem == pi);
        if ((isResend || isFallbackReplay) && sameItem && bufferHoldLocked().active) {
            startSec = g_targetStartSec;
        }
        myLoadSeq = ++g_loadSeq;
        g_activeAdamID = adamID;
        weakStateLocked().activePlayerItem = pi;
        g_lastSentPlaying = wantPlay;
        g_hasSentPlayState = true;
        g_targetStartSec = startSec;
        g_seekGraceUntilMono = now + 0.9;
        g_lastLoadSentMono = now;
        g_playMismatchSinceMono = 0.0;
        bool resetHoldTimer = isFallbackReplay ? wantPlay : (!isResend || !sameItem);
        armPlaybackSyncLocked(clockSyncLocked(), bufferHoldLocked(), startSec, now, wantPlay,
                              resetHoldTimer);
        vol = g_desiredVolume;
    }
    if (!g_terminating.load(std::memory_order_acquire)) {
        unixnu::music::FairPlayTrackRequest req;
        req.adamId = std::to_string(adamID);
        req.startTimeSec = startSec;
        req.play = wantPlay;
        req.volume = vol;
        if (NSNumber *dur = objc_getAssociatedObject(pi, kBridgedDurationKey)) {
            req.durationSec = dur.doubleValue;
        }
        if (UniXNUBridgedTrackMeta *meta = objc_getAssociatedObject(pi, kBridgedTrackMetaKey)) {
            if (meta.hlsUrl.length > 0) req.hlsUrl = meta.hlsUrl.UTF8String;
            if (meta.certUrl.length > 0) req.certUrl = meta.certUrl.UTF8String;
            if (meta.ksmUrl.length > 0) req.ksmUrl = meta.ksmUrl.UTF8String;
            if (meta.keyServerAdamID > 0) req.keyServerAdamId = std::to_string(meta.keyServerAdamID);
            if (meta.secondaryAdamID > 0) req.secondaryAdamId = std::to_string(meta.secondaryAdamID);
            req.keyServerProtocolType = meta.keyServerProtocolType;
            req.storeRequestContext = meta.storeRequestContext;
        }
        int sentMode = backendLoadPlay(req);
        UnfairLockGuard guard(g_lock);
        if (g_loadSeq == myLoadSeq) {
            g_lastLoadBackendMode = sentMode;
        }
    }
}

// Atomically transition this Music.app session from Phase B FairPlay to Widevine EME+MSE when
// FairPlay encounters a non-transient KSM/CoreFP/DRM rejection in auto mode. Tears down the
// FairPlay pipeline cleanly outside locks and replays the active track on Widevine with volume
// and playhead sync preserved.
bool tryFallbackFairPlayToWidevine(int64_t failedAdam, const std::string &errorReason) {
    if (g_terminating.load(std::memory_order_acquire) || !canAutoFallbackFairPlayToWidevine()) {
        return false;
    }
    unixnu::music::MusicFairPlayController *fpToShutdown = nullptr;
    {
        UnfairLockGuard guard(g_emeInitLock);
        if (g_backendMode.load(std::memory_order_relaxed) != 1 ||
            g_terminating.load(std::memory_order_acquire) ||
            !canAutoFallbackFairPlayToWidevine()) {
            return false;
        }
        auto *eme = createEmeController();
        g_emePtr.store(eme, std::memory_order_release);
        eme->setAppFinishedLaunching(g_appFinishedLaunching.load(std::memory_order_acquire));
        g_backendMode.store(2, std::memory_order_release);
        fpToShutdown = g_fpPtr.load(std::memory_order_acquire);
    }
    {
        UnfairLockGuard guard(g_lock);
        // Prevent pollSidecarAndSyncClock's shouldResendLoad from firing a duplicate load before
        // the main-queue replay block below executes.
        g_lastLoadSentMono = monotonicSeconds();
    }
    os_log(bridgeLog(),
           "FairPlay backend failed for %lld (%{public}s); falling back to Widevine EME+MSE backend for this session",
           (long long)failedAdam, errorReason.c_str());
    if (fpToShutdown) {
        fpToShutdown->shutdown();
    }
    dispatch_async(dispatch_get_main_queue(), ^{
        if (g_terminating.load(std::memory_order_acquire)) {
            return;
        }
        AVPlayerItem *pi = nil;
        int64_t curAdam = 0;
        bool wantPlaying = false;
        float vol = 1.0f;
        int lastLoadMode = 0;
        {
            UnfairLockGuard guard(g_lock);
            curAdam = g_activeAdamID;
            pi = weakStateLocked().activePlayerItem;
            wantPlaying = g_lastSentPlaying;
            vol = g_desiredVolume;
            lastLoadMode = g_lastLoadBackendMode;
        }
        if (curAdam <= 0 || !pi) {
            backendSetVolume(vol);
            return;
        }
        if (lastLoadMode == 2) {
            // A newer track load already went directly to Widevine after g_backendMode switched.
            return;
        }
        os_log(bridgeLog(),
               "replaying active track %lld on Widevine EME fallback backend (play=%d vol=%.2f)",
               (long long)curAdam, wantPlaying ? 1 : 0, vol);
        activateBridgedPlayerItem(pi, curAdam, wantPlaying, /*isResend=*/false, /*isFallbackReplay=*/true);
    });
    return true;
}

void swz_ITMP_didBecomeActive(id self, SEL _cmd) {
    g_orig_ITMP_didBecomeActive(self, _cmd);
    AVPlayerItem *pi = extractPlayerItem(self);
    if (pi) {
        objc_setAssociatedObject(pi, kITMPPlayerItemKey, @YES, OBJC_ASSOCIATION_RETAIN_NONATOMIC);
    }
    int64_t adamID = resolveBridgedAdamID(self);
    if (adamID <= 0) {
        bool shouldStop = false;
        {
            UnfairLockGuard guard(g_lock);
            if (g_activeAdamID != 0) {
                g_activeAdamID = 0;
                g_lastLoadBackendMode = 0;
                weakStateLocked().activePlayerItem = nil;
                g_hasSentPlayState = false;
                g_lastSentPlaying = false;
                g_playMismatchSinceMono = 0.0;
                clearPlaybackSyncLocked(clockSyncLocked(), bufferHoldLocked());
                shouldStop = true;
            }
        }
        if (shouldStop && !g_terminating.load(std::memory_order_acquire)) {
            backendStop();
        }
        return;
    }
    if (pi) {
        objc_setAssociatedObject(pi, kBridgedAdamIDKey, @(adamID), OBJC_ASSOCIATION_RETAIN_NONATOMIC);
        syncTrackMetaToPlayerItem(self, pi);
        double curSec = CMTimeGetSeconds(pi.currentTime);
        bool alreadyActive = false;
        bool wantPlay = false;
        bool needToggle = false;
        {
            UnfairLockGuard guard(g_lock);
            AVPlayer *obs = weakStateLocked().observedPlayer;
            wantPlay = (obs != nil) && (obs.rate > 0.01f);
            if (g_activeAdamID == adamID && weakStateLocked().activePlayerItem == pi) {
                alreadyActive = true;
                if (!g_hasSentPlayState || g_lastSentPlaying != wantPlay) {
                    double now = monotonicSeconds();
                    g_hasSentPlayState = true;
                    g_lastSentPlaying = wantPlay;
                    g_seekGraceUntilMono = now + 0.5;
                    g_playMismatchSinceMono = 0.0;
                    if (wantPlay && isfinite(curSec) && curSec >= 0.0) {
                        g_targetStartSec = curSec;
                    }
                    armPlaybackSyncLocked(clockSyncLocked(), bufferHoldLocked(), g_targetStartSec, now, wantPlay,
                                          wantPlay);
                    needToggle = true;
                }
            }
        }
        if (!alreadyActive) {
            activateBridgedPlayerItem(pi, adamID, wantPlay);
        } else if (needToggle && !g_terminating.load(std::memory_order_acquire)) {
            if (wantPlay) {
                backendPlay();
            } else {
                backendPause();
            }
        }
    }
}

void swz_ITMP_didResignActive(id self, SEL _cmd) {
    g_orig_ITMP_didResignActive(self, _cmd);
    AVPlayerItem *pi = extractPlayerItem(self);
    UnfairLockGuard guard(g_lock);
    if (pi && pi == weakStateLocked().activePlayerItem) {
        weakStateLocked().activePlayerItem = nil;
    }
}

void notifyPlayerRate(AVPlayer *player, float newRate) {
    if (!player) {
        return;
    }
    bool playing = (newRate > 0.01f);
    AVPlayerItem *cur = player.currentItem;
    NSNumber *itemAdam = cur ? objc_getAssociatedObject(cur, kBridgedAdamIDKey) : nil;
    int64_t adamID = itemAdam ? itemAdam.longLongValue : 0;
    if (adamID <= 0) {
        // Music.app creates separate AVPlayer/AVQueuePlayer instances (via AVPlayerLooper) for
        // muted looping animated album/playlist artwork clips. Never let a foreign non-ITMP
        // AVPlayer overwrite observedPlayer or stop active bridged audio.
        bool isITMPItem = cur && (objc_getAssociatedObject(cur, kITMPPlayerItemKey) != nil);
        bool shouldStop = false;
        {
            UnfairLockGuard guard(g_lock);
            AVPlayer *obs = weakStateLocked().observedPlayer;
            if (obs == nil && isITMPItem) {
                obs = player;
                weakStateLocked().observedPlayer = player;
            }
            if (obs == nil || player != obs) {
                return;
            }
            if (g_activeAdamID != 0 && (cur != nil || !playing || weakStateLocked().activePlayerItem == nil)) {
                g_activeAdamID = 0;
                g_lastLoadBackendMode = 0;
                weakStateLocked().activePlayerItem = nil;
                g_hasSentPlayState = false;
                g_lastSentPlaying = false;
                g_playMismatchSinceMono = 0.0;
                clearPlaybackSyncLocked(clockSyncLocked(), bufferHoldLocked());
                shouldStop = true;
            }
        }
        if (shouldStop && !g_terminating.load(std::memory_order_acquire)) {
            backendStop();
        }
        return;
    }
    double curSec = CMTimeGetSeconds(cur.currentTime);
    bool needLoad = false;
    bool needToggle = false;
    {
        UnfairLockGuard guard(g_lock);
        weakStateLocked().observedPlayer = player;
        if (g_activeAdamID != adamID || weakStateLocked().activePlayerItem != cur) {
            needLoad = true;
        } else if (!g_hasSentPlayState || g_lastSentPlaying != playing) {
            double now = monotonicSeconds();
            g_hasSentPlayState = true;
            g_lastSentPlaying = playing;
            g_seekGraceUntilMono = now + 0.5;
            g_playMismatchSinceMono = 0.0;
            if (playing && isfinite(curSec) && curSec >= 0.0) {
                g_targetStartSec = curSec;
            }
            armPlaybackSyncLocked(clockSyncLocked(), bufferHoldLocked(), g_targetStartSec, now, playing, playing);
            needToggle = true;
        }
    }
    if (needLoad) {
        activateBridgedPlayerItem(cur, adamID, playing);
    } else if (needToggle && !g_terminating.load(std::memory_order_acquire)) {
        if (playing) {
            backendPlay();
        } else {
            backendPause();
        }
    }
}

void maybeStopOnObservedPlayerItemChange(AVPlayer *player, AVPlayerItem *prevItem) {
    if (!player) {
        return;
    }
    AVPlayerItem *cur = player.currentItem;
    NSNumber *itemAdam = cur ? objc_getAssociatedObject(cur, kBridgedAdamIDKey) : nil;
    int64_t adamID = itemAdam ? itemAdam.longLongValue : 0;
    if (adamID > 0) {
        return;
    }
    bool shouldStop = false;
    {
        UnfairLockGuard guard(g_lock);
        AVPlayer *obs = weakStateLocked().observedPlayer;
        if (obs == nil || player != obs) {
            return;
        }
        AVPlayerItem *activeItem = weakStateLocked().activePlayerItem;
        if (g_activeAdamID != 0 &&
            (cur != nil || prevItem == activeItem || activeItem == nil || player.rate <= 0.01f)) {
            g_activeAdamID = 0;
            g_lastLoadBackendMode = 0;
            weakStateLocked().activePlayerItem = nil;
            g_hasSentPlayState = false;
            g_lastSentPlaying = false;
            g_playMismatchSinceMono = 0.0;
            clearPlaybackSyncLocked(clockSyncLocked(), bufferHoldLocked());
            shouldStop = true;
        }
    }
    if (shouldStop && !g_terminating.load(std::memory_order_acquire)) {
        backendStop();
    }
}

void swz_AVPlayer_replaceCurrentItem(id self, SEL _cmd, AVPlayerItem *item) {
    AVPlayer *player = static_cast<AVPlayer *>(self);
    AVPlayerItem *prevItem = player ? player.currentItem : nil;
    g_orig_AVPlayer_replaceCurrentItem(self, _cmd, item);
    maybeStopOnObservedPlayerItemChange(player, prevItem);
}

void swz_AVQueuePlayer_replaceCurrentItem(id self, SEL _cmd, AVPlayerItem *item) {
    AVPlayer *player = static_cast<AVPlayer *>(self);
    AVPlayerItem *prevItem = player ? player.currentItem : nil;
    g_orig_AVQueuePlayer_replaceCurrentItem(self, _cmd, item);
    maybeStopOnObservedPlayerItemChange(player, prevItem);
}

void swz_AVQueuePlayer_advanceToNextItem(id self, SEL _cmd) {
    AVPlayer *player = static_cast<AVPlayer *>(self);
    AVPlayerItem *prevItem = player ? player.currentItem : nil;
    g_orig_AVQueuePlayer_advanceToNextItem(self, _cmd);
    maybeStopOnObservedPlayerItemChange(player, prevItem);
}

void swz_AVQueuePlayer_removeAllItems(id self, SEL _cmd) {
    AVPlayer *player = static_cast<AVPlayer *>(self);
    AVPlayerItem *prevItem = player ? player.currentItem : nil;
    g_orig_AVQueuePlayer_removeAllItems(self, _cmd);
    maybeStopOnObservedPlayerItemChange(player, prevItem);
}

void swz_AVPlayer_setRate(id self, SEL _cmd, float rate) {
    g_orig_AVPlayer_setRate(self, _cmd, rate);
    notifyPlayerRate(static_cast<AVPlayer *>(self), rate);
}

void swz_AVPlayer_play(id self, SEL _cmd) {
    g_orig_AVPlayer_play(self, _cmd);
    notifyPlayerRate(static_cast<AVPlayer *>(self), 1.0f);
}

void swz_AVPlayer_pause(id self, SEL _cmd) {
    g_orig_AVPlayer_pause(self, _cmd);
    notifyPlayerRate(static_cast<AVPlayer *>(self), 0.0f);
}

void forwardVolume(float vol) {
    if (!isfinite(vol)) {
        return;
    }
    float clamped = std::max(0.0f, std::min(1.0f, vol));
    {
        UnfairLockGuard guard(g_lock);
        if (fabsf(g_desiredVolume - clamped) < 0.002f) {
            return;
        }
        g_desiredVolume = clamped;
        if (g_activeAdamID <= 0) {
            return;
        }
    }
    if (!g_terminating.load(std::memory_order_acquire)) {
        backendSetVolume(clamped);
    }
}

void swz_AVPlayer_setVolume(id self, SEL _cmd, float vol) {
    g_orig_AVPlayer_setVolume(self, _cmd, vol);
    AVPlayer *player = static_cast<AVPlayer *>(self);
    AVPlayerItem *cur = player ? player.currentItem : nil;
    NSNumber *adamObj = cur ? objc_getAssociatedObject(cur, kBridgedAdamIDKey) : nil;
    if (!adamObj || adamObj.longLongValue <= 0) {
        return;
    }
    {
        UnfairLockGuard guard(g_lock);
        AVPlayer *obs = weakStateLocked().observedPlayer;
        if (obs != nil && player != obs) {
            return;
        }
    }
    forwardVolume(vol);
}

void swz_ITMPC_setRelVol(id self, SEL _cmd, float vol) {
    g_orig_ITMPC_setRelVol(self, _cmd, vol);
    forwardVolume(vol);
}

void swz_MPC_setRelVol(id self, SEL _cmd, float vol) {
    g_orig_MPC_setRelVol(self, _cmd, vol);
    forwardVolume(vol);
}

void swz_AVPlayerItem_seek(id self, SEL _cmd, CMTime time, CMTime before, CMTime after, void (^comp)(BOOL)) {
    g_orig_AVPlayerItem_seek(self, _cmd, time, before, after, comp);
    if (tl_internalSeekDepth > 0) {
        return;
    }
    AVPlayerItem *pi = static_cast<AVPlayerItem *>(self);
    NSNumber *adamObj = objc_getAssociatedObject(pi, kBridgedAdamIDKey);
    if (!adamObj || adamObj.longLongValue <= 0) {
        return;
    }
    double sec = CMTimeGetSeconds(time);
    if (!isfinite(sec) || sec < 0.0) {
        return;
    }
    bool isActive = false;
    {
        UnfairLockGuard guard(g_lock);
        if (pi == weakStateLocked().activePlayerItem && g_activeAdamID == adamObj.longLongValue) {
            isActive = true;
            double now = monotonicSeconds();
            g_targetStartSec = sec;
            g_seekGraceUntilMono = now + 0.85;
            armPlaybackSyncLocked(clockSyncLocked(), bufferHoldLocked(), sec, now, g_lastSentPlaying,
                                  g_lastSentPlaying);
        }
    }
    if (isActive && !g_terminating.load(std::memory_order_acquire)) {
        backendSeek(sec);
    }
}

void pollSidecarAndSyncClock() {
    if (g_terminating.load(std::memory_order_acquire)) {
        return;
    }
    int64_t activeAdam = 0;
    bool initialWantPlaying = false;
    bool initialHoldActive = false;
    {
        UnfairLockGuard guard(g_lock);
        activeAdam = g_activeAdamID;
        initialWantPlaying = g_lastSentPlaying;
        initialHoldActive = bufferHoldLocked().active;
    }
    if (activeAdam <= 0) {
        return;
    }

    int polledMode = 0;
    unixnu::music::EmeStateSnapshot st = backendGetState(&polledMode);
    bool stateOk = st.ok;
    BOOL chromeReady = stateOk && st.chromeReady;
    BOOL authorized = stateOk && st.authorized;
    std::string playStateStd = stateOk ? st.playbackState : "none";
    double chromeTime = stateOk ? st.currentTime : 0.0;
    double sampledAt = stateOk ? st.timeSampledAt : 0.0;
    std::string expectedID = std::to_string(activeAdam);
    bool idMatch = stateOk && (st.nowPlayingId == expectedID);
    bool sidecarLoading = stateOk && (playStateStd == "loading");
    bool backendError = stateOk && (playStateStd == "error") &&
                        (st.adamId.empty() || st.adamId == expectedID);
    bool chromePlaying = stateOk && (playStateStd == "playing");
    bool trackEnded = idMatch && (playStateStd == "ended" || playStateStd == "completed");
    const char *backendName = activeBackendLabel(polledMode);
    NSString *playState = [NSString stringWithUTF8String:playStateStd.c_str()] ?: @"none";

    // In default auto mode, automatically transition from Phase B FairPlay to Widevine EME+MSE
    // when FairPlay hits a non-transient KSM/CoreFP/DRM failure instead of playing silence forever.
    if (backendError && polledMode == 1 && canAutoFallbackFairPlayToWidevine() &&
        unixnu::music::isFairPlayFallbackWorthyError(st.error)) {
        if (tryFallbackFairPlayToWidevine(activeAdam, st.error)) {
            return;
        }
    }

    // Release bufferHold immediately when the active backend reports an error so the silent
    // playhead (and lyrics) never bounce for kBufferHoldMaxSeconds on a failed track load.
    if (backendError) {
        bool clearedHold = false;
        {
            UnfairLockGuard guard(g_lock);
            if (g_activeAdamID == activeAdam && bufferHoldLocked().active) {
                bufferHoldLocked().active = false;
                clearedHold = true;
            }
        }
        initialHoldActive = false;
        if (clearedHold) {
            os_log(bridgeLog(), "release playhead hold for %lld: %{public}s backend reported error (%{public}s)",
                   (long long)activeAdam, backendName, st.error.c_str());
        }
    }

    // The playback backend lost the track (relaunch or failed load) while Music is playing it:
    // ask again from the current local position.
    if (stateOk) {
        bool wantPlaying = false;
        double sinceLoad = 0.0;
        {
            UnfairLockGuard guard(g_lock);
            wantPlaying = g_lastSentPlaying;
            sinceLoad = monotonicSeconds() - g_lastLoadSentMono;
        }
        if (shouldResendLoad(authorized, idMatch, sidecarLoading, wantPlaying, sinceLoad)) {
            dispatch_async(dispatch_get_main_queue(), ^{
                if (g_terminating.load(std::memory_order_acquire)) {
                    return;
                }
                AVPlayerItem *pi = nil;
                {
                    UnfairLockGuard guard(g_lock);
                    if (g_activeAdamID != activeAdam || !g_lastSentPlaying ||
                        monotonicSeconds() - g_lastLoadSentMono < kLoadResendInterval) {
                        return;
                    }
                    pi = weakStateLocked().activePlayerItem;
                }
                if (pi) {
                    os_log(bridgeLog(), "resend load_play for %lld: %{public}s backend reports state=%{public}@ instead of active track",
                           (long long)activeAdam, backendName, playState);
                    activateBridgedPlayerItem(pi, activeAdam, true, /*isResend=*/true);
                }
            });
            return;
        }
    }

    // Music and the EME page disagree on play/pause for the same track: resend play or pause.
    if (stateOk && chromeReady && authorized) {
        SidecarPlayState sps = SidecarPlayState::Other;
        if (chromePlaying) {
            sps = SidecarPlayState::Playing;
        } else if (playStateStd == "paused" || playStateStd == "stopped") {
            sps = SidecarPlayState::Paused;
        }
        double now = monotonicSeconds();
        PlayStateAction act = PlayStateAction::None;
        {
            UnfairLockGuard guard(g_lock);
            bool wantPlaying = g_lastSentPlaying;
            bool mismatch = g_hasSentPlayState && idMatch && !sidecarLoading &&
                            ((wantPlaying && sps == SidecarPlayState::Paused) ||
                             (!wantPlaying && sps == SidecarPlayState::Playing));
            if (!mismatch) {
                g_playMismatchSinceMono = 0.0;
            } else if (g_playMismatchSinceMono == 0.0) {
                g_playMismatchSinceMono = now;
            }
            double mismatchFor = mismatch ? now - g_playMismatchSinceMono : 0.0;
            act = playStateAction(wantPlaying, idMatch, sidecarLoading, sps, mismatchFor, now - g_lastPlayStateResendMono);
            if (act != PlayStateAction::None) {
                g_lastPlayStateResendMono = now;
                g_playMismatchSinceMono = 0.0;
                if (act == PlayStateAction::Play) {
                    clockSyncLocked().postPlaySyncPending = true;
                }
            }
        }
        if (act == PlayStateAction::Play && !g_terminating.load(std::memory_order_acquire)) {
            os_log(bridgeLog(), "resend play for %lld: Music plays but the playback backend is paused", (long long)activeAdam);
            backendPlay();
        } else if (act == PlayStateAction::Pause && !g_terminating.load(std::memory_order_acquire)) {
            os_log(bridgeLog(), "resend pause for %lld: Music is paused but the playback backend plays", (long long)activeAdam);
            backendPause();
        }
    }

    // When Chrome is not ready yet, only dispatch to the main queue if we need to pin the silent playhead
    // during buffering or notice a mid-song Chrome drop for postPlaySyncPending.
    if (!stateOk || !chromeReady || !authorized) {
        bool needMainHold = initialWantPlaying && initialHoldActive;
        if (!needMainHold) {
            UnfairLockGuard guard(g_lock);
            ClockSyncState &cs = clockSyncLocked();
            if (g_activeAdamID == activeAdam && cs.playingSince >= 0.0) {
                cs.postPlaySyncPending = true;
                cs.playingSince = -1.0;
                cs.leadCheckPending = false;
                cs.followUpAllowed = false;
                cs.driftSince = -1.0;
                cs.driftSign = 0;
            }
            return;
        }
    }

    dispatch_async(dispatch_get_main_queue(), ^{
        if (g_terminating.load(std::memory_order_acquire)) {
            return;
        }
        AVPlayerItem *pi = nil;
        bool wantPlaying = false;
        bool holdActive = false;
        double holdTarget = 0.0;
        double holdSince = 0.0;
        {
            UnfairLockGuard guard(g_lock);
            if (g_activeAdamID != activeAdam) {
                return;
            }
            pi = weakStateLocked().activePlayerItem;
            wantPlaying = g_lastSentPlaying;
            const BufferHoldState &bh = bufferHoldLocked();
            holdActive = bh.active;
            holdTarget = bh.targetStart;
            holdSince = bh.sinceMono;
        }
        if (!pi || !wantPlaying) {
            return;
        }
        double now = monotonicSeconds();
        double localTime = CMTimeGetSeconds(pi.currentTime);
        if (!isfinite(localTime)) {
            return;
        }

        // Hold the silent playhead near targetStart via seekToTime: while Chrome is cold-starting,
        // loading DRM, or switching tracks (never setRate:0, which flips Music's FSM to PausedState).
        bool chromePlayingThisTrack =
            stateOk && chromeReady && authorized && idMatch && chromePlaying &&
            (!holdActive || fabs(chromeTime - holdTarget) < 5.0 || (now - holdSince) >= 2.0);
        double pinTarget = 0.0;
        bool shouldPin = false;
        {
            UnfairLockGuard guard(g_lock);
            if (g_activeAdamID != activeAdam) {
                return;
            }
            shouldPin = bufferHoldStep(bufferHoldLocked(), wantPlaying, chromePlayingThisTrack, trackEnded,
                                       backendError, localTime, now, &pinTarget);
            if (shouldPin) {
                // Prevent clockSyncStep from reading mid-stall localTime immediately after a pin seek,
                // without arming leadCheckPending (pin seeks do not use lead).
                g_seekGraceUntilMono = std::max(g_seekGraceUntilMono, now + 0.9);
            }
        }
        if (shouldPin) {
            os_log(bridgeLog(), "hold playhead %.3f -> %.3f while buffering (ready=%d state=%{public}@ idMatch=%d)",
                   localTime, pinTarget, chromeReady ? 1 : 0, playState, idMatch ? 1 : 0);
            ScopedInternalSeek guard;
            CMTime holdAt = CMTimeMakeWithSeconds(pinTarget, 1000);
            [pi seekToTime:holdAt toleranceBefore:kCMTimeZero toleranceAfter:kCMTimeZero completionHandler:^(BOOL) {}];
            return;
        }

        if (!stateOk || !chromeReady || !authorized) {
            UnfairLockGuard guard(g_lock);
            ClockSyncState &cs = clockSyncLocked();
            if (cs.playingSince >= 0.0) {
                cs.postPlaySyncPending = true;
                cs.playingSince = -1.0;
                cs.leadCheckPending = false;
                cs.followUpAllowed = false;
                cs.driftSince = -1.0;
                cs.driftSign = 0;
            }
            return;
        }

        double sampleAge = sampleAgeSeconds(sampledAt, [[NSDate date] timeIntervalSince1970]);
        double target = 0.0;
        double lead = 0.0;
        bool realign = false;
        {
            UnfairLockGuard guard(g_lock);
            if (g_activeAdamID != activeAdam) {
                return;
            }
            ClockSyncState &cs = clockSyncLocked();
            cs.graceUntil = std::max(cs.graceUntil, g_seekGraceUntilMono);
            realign = clockSyncStep(cs, localTime, chromeTime, sampleAge, chromePlayingThisTrack, idMatch,
                                    now, &target);
            g_seekGraceUntilMono = std::max(g_seekGraceUntilMono, cs.graceUntil);
            lead = cs.lead;
        }
        if (realign) {
            os_log(bridgeLog(), "realign lyric clock %.3f -> %.3f (sidecar %.3f, age %.3f, lead %.3f)", localTime, target,
                   chromeTime, sampleAge, lead);
            ScopedInternalSeek guard;
            CMTime at = CMTimeMakeWithSeconds(target, 1000);
            [pi seekToTime:at toleranceBefore:kCMTimeZero toleranceAfter:kCMTimeZero completionHandler:^(BOOL) {}];
            return;
        }
        if (trackEnded) {
            CMTime dur = pi.duration;
            double durSec = CMTimeGetSeconds(dur);
            if (isfinite(durSec) && durSec > 1.0 && localTime > 1.0 && (durSec - localTime) > 0.15) {
                ScopedInternalSeek guard;
                [pi seekToTime:dur toleranceBefore:kCMTimeZero toleranceAfter:kCMTimeZero completionHandler:^(BOOL) {}];
            }
        }
    });
}

template <typename FnPtr>
bool hookMethod(Class cls, SEL sel, FnPtr replacement, FnPtr *origOut) {
    if (!cls) {
        return false;
    }
    Method m = class_getInstanceMethod(cls, sel);
    if (!m) {
        return false;
    }
    *origOut = reinterpret_cast<FnPtr>(method_setImplementation(m, reinterpret_cast<IMP>(replacement)));
    return (*origOut != nullptr);
}

void installMusicBridgeHooks() {
    static dispatch_once_t onceToken;
    dispatch_once(&onceToken, ^{
        static dispatch_queue_t sPollQueue;
        static dispatch_source_t sTimer;
        sPollQueue = dispatch_queue_create("org.unixnu.music-bridge.poll", DISPATCH_QUEUE_SERIAL);
        g_pollQueue = sPollQueue;

        Class itmpCls = objc_getClass("ITMPAVItem");
        Class itavAssetCls = objc_getClass("ITAVAsset");
        hookMethod(itmpCls, sel_registerName("setupForHLSStreaming:contentKeyStore:isOfflineHLS:"),
                   swz_ITMP_setupForHLS, &g_orig_ITMP_setupForHLS);
        hookMethod(itmpCls, sel_registerName("prepareProtectedContent"),
                   swz_ITMP_prepareProtected, &g_orig_ITMP_prepareProtected);
        hookMethod(itmpCls, sel_registerName("createAVAsset"),
                   swz_ITMP_createAVAsset, &g_orig_ITMP_createAVAsset);
        hookMethod(itmpCls, sel_registerName("createAVPlayerItem"),
                   swz_ITMP_createAVPlayerItem, &g_orig_ITMP_createAVPlayerItem);
        hookMethod(itmpCls, sel_registerName("_didBecomeActivePlayerItem"),
                   swz_ITMP_didBecomeActive, &g_orig_ITMP_didBecomeActive);
        hookMethod(itmpCls, sel_registerName("_didResignActivePlayerItem"),
                   swz_ITMP_didResignActive, &g_orig_ITMP_didResignActive);
        hookMethod(itavAssetCls, sel_registerName("loadAVAsset"),
                   swz_ITAVAsset_loadAVAsset, &g_orig_ITAVAsset_loadAVAsset);

        hookMethod([AVPlayerItem class],
                   @selector(seekToTime:toleranceBefore:toleranceAfter:completionHandler:),
                   swz_AVPlayerItem_seek, &g_orig_AVPlayerItem_seek);
        hookMethod([AVPlayer class], @selector(setRate:), swz_AVPlayer_setRate, &g_orig_AVPlayer_setRate);
        hookMethod([AVPlayer class], @selector(play), swz_AVPlayer_play, &g_orig_AVPlayer_play);
        hookMethod([AVPlayer class], @selector(pause), swz_AVPlayer_pause, &g_orig_AVPlayer_pause);
        hookMethod([AVPlayer class], @selector(setVolume:), swz_AVPlayer_setVolume, &g_orig_AVPlayer_setVolume);
        SEL replaceSel = @selector(replaceCurrentItemWithPlayerItem:);
        Method avReplace = class_getInstanceMethod([AVPlayer class], replaceSel);
        Method qpReplace = class_getInstanceMethod([AVQueuePlayer class], replaceSel);
        hookMethod([AVPlayer class], replaceSel, swz_AVPlayer_replaceCurrentItem, &g_orig_AVPlayer_replaceCurrentItem);
        if (qpReplace && qpReplace != avReplace) {
            hookMethod([AVQueuePlayer class], replaceSel,
                       swz_AVQueuePlayer_replaceCurrentItem, &g_orig_AVQueuePlayer_replaceCurrentItem);
        }
        hookMethod([AVQueuePlayer class], @selector(advanceToNextItem),
                   swz_AVQueuePlayer_advanceToNextItem, &g_orig_AVQueuePlayer_advanceToNextItem);
        hookMethod([AVQueuePlayer class], @selector(removeAllItems),
                   swz_AVQueuePlayer_removeAllItems, &g_orig_AVQueuePlayer_removeAllItems);

        hookMethod(objc_getClass("ITMPCPlaybackEngine"), sel_registerName("setRelativeVolume:"),
                   swz_ITMPC_setRelVol, &g_orig_ITMPC_setRelVol);
        hookMethod(objc_getClass("MPCPlaybackEngine"), sel_registerName("setRelativeVolume:"),
                   swz_MPC_setRelVol, &g_orig_MPC_setRelVol);

        [[NSNotificationCenter defaultCenter]
            addObserverForName:AVPlayerRateDidChangeNotification
                        object:nil
                         queue:nil
                    usingBlock:^(NSNotification *note) {
                        if ([note.object isKindOfClass:[AVPlayer class]]) {
                            AVPlayer *p = static_cast<AVPlayer *>(note.object);
                            notifyPlayerRate(p, p.rate);
                        }
                    }];

        sTimer = dispatch_source_create(DISPATCH_SOURCE_TYPE_TIMER, 0, 0, g_pollQueue);
        g_pollTimer = sTimer;
        dispatch_source_set_timer(g_pollTimer,
                                  dispatch_time(DISPATCH_TIME_NOW, 250 * NSEC_PER_MSEC),
                                  250 * NSEC_PER_MSEC,
                                  40 * NSEC_PER_MSEC);
        dispatch_source_set_event_handler(g_pollTimer, ^{
            pollSidecarAndSyncClock();
        });
        dispatch_resume(g_pollTimer);

        // Pre-warm the consolidated headless Chrome EME host only after Music finished launching: during
        // login window restoration talagentd waits for Music to check in and take over its restored
        // window placeholder, and nothing Music starts may compete for that check-in.
        [[NSNotificationCenter defaultCenter]
            addObserverForName:@"NSApplicationDidFinishLaunchingNotification"
                        object:nil
                         queue:nil
                    usingBlock:^(NSNotification *note) {
                        (void)note;
                        bool expected = false;
                        if (!g_appFinishedLaunching.compare_exchange_strong(expected, true, std::memory_order_acq_rel)) {
                            return;
                        }
                        if (unixnu::music::MusicFairPlayController *fp = g_fpPtr.load(std::memory_order_acquire)) {
                            fp->setAppFinishedLaunching(true);
                        }
                        if (unixnu::music::MusicEmeController *ctrl = g_emePtr.load(std::memory_order_acquire)) {
                            ctrl->setAppFinishedLaunching(true);
                        }
                        int64_t delayMs = 1500;
                        if (const char *envDelay = getenv("UNIXNU_MUSIC_WARMUP_DELAY_MS");
                            envDelay && envDelay[0] != '\0') {
                            delayMs = std::max<int64_t>(0, atoll(envDelay));
                        }
                        dispatch_after(dispatch_time(DISPATCH_TIME_NOW, delayMs * NSEC_PER_MSEC),
                                       dispatch_get_main_queue(), ^{
                                           if (!g_terminating.load(std::memory_order_acquire)) {
                                               backendWarmup();
                                           }
                                       });
                    }];
        [[NSNotificationCenter defaultCenter]
            addObserverForName:@"NSApplicationWillTerminateNotification"
                        object:nil
                         queue:nil
                    usingBlock:^(NSNotification *note) {
                        (void)note;
                        sendTerminationStopOnce();
                    }];
        atexit(sendTerminationStopOnce);
    });
}

} // namespace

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

extern "C" __attribute__((visibility("default"))) void unixnu_music_bridge_install_for_testing(void) {
    installMusicBridgeHooks();
}

extern "C" __attribute__((visibility("default"))) void unixnu_music_bridge_clock_sync_init_for_testing(
    UniXNUClockSyncStateC *state) {
    if (!state) {
        return;
    }
    state->lead = kSeekLeadInitial;
    state->flags = 0;
    state->graceUntil = 0.0;
    state->cooldownUntil = 0.0;
    state->playingSince = -1.0;
    state->driftSince = -1.0;
    state->driftSign = 0;
}

extern "C" __attribute__((visibility("default"))) int unixnu_music_bridge_clock_sync_step_v2_for_testing(
    UniXNUClockSyncStateC *state, double localTime, double chromeTime, double sampleAgeSec, int chromePlaying,
    int idMatch, double nowMono, double *target) {
    if (!state) {
        return 0;
    }
    ClockSyncState st;
    st.lead = state->lead;
    st.leadCheckPending = (state->flags & 1) != 0;
    st.followUpAllowed = (state->flags & 2) != 0;
    st.postPlaySyncPending = (state->flags & 4) != 0;
    st.graceUntil = state->graceUntil;
    st.cooldownUntil = state->cooldownUntil;
    st.playingSince = state->playingSince;
    st.driftSince = state->driftSince;
    st.driftSign = state->driftSign;
    bool realign = clockSyncStep(st, localTime, chromeTime, sampleAgeSec, chromePlaying != 0, idMatch != 0, nowMono, target);
    state->lead = st.lead;
    state->flags = (st.leadCheckPending ? 1 : 0) | (st.followUpAllowed ? 2 : 0) | (st.postPlaySyncPending ? 4 : 0);
    state->graceUntil = st.graceUntil;
    state->cooldownUntil = st.cooldownUntil;
    state->playingSince = st.playingSince;
    state->driftSince = st.driftSince;
    state->driftSign = st.driftSign;
    return realign ? 1 : 0;
}

extern "C" __attribute__((visibility("default"))) int unixnu_music_bridge_clock_sync_step_for_testing(
    double *lead, int *leadCheckPending, double *graceUntil, double localTime, double chromeTime, double sampleAgeSec,
    int chromePlaying, int idMatch, double nowMono, double *target) {
    // *flags: bit 0 = a lead check is pending, bit 1 = one follow-up realignment is still allowed.
    ClockSyncState st;
    st.lead = *lead;
    st.leadCheckPending = (*leadCheckPending & 1) != 0;
    st.followUpAllowed = (*leadCheckPending & 2) != 0;
    st.graceUntil = *graceUntil;
    bool realign = clockSyncStep(st, localTime, chromeTime, sampleAgeSec, chromePlaying != 0, idMatch != 0, nowMono, target);
    *lead = st.lead;
    *leadCheckPending = (st.leadCheckPending ? 1 : 0) | (st.followUpAllowed ? 2 : 0);
    *graceUntil = st.graceUntil;
    return realign ? 1 : 0;
}

extern "C" __attribute__((visibility("default"))) int unixnu_music_bridge_buffer_hold_step_v2_for_testing(
    UniXNUBufferHoldStateC *state, int wantPlaying, int chromePlayingThisTrack, int trackEnded, int backendError,
    double localTime, double nowMono, double *pinTarget) {
    if (!state) {
        return 0;
    }
    BufferHoldState st;
    st.active = state->active != 0;
    st.targetStart = state->targetStart;
    st.sinceMono = state->sinceMono;
    st.lastPinMono = state->lastPinMono;
    bool shouldPin = bufferHoldStep(st, wantPlaying != 0, chromePlayingThisTrack != 0, trackEnded != 0,
                                    backendError != 0, localTime, nowMono, pinTarget);
    state->active = st.active ? 1 : 0;
    state->targetStart = st.targetStart;
    state->sinceMono = st.sinceMono;
    state->lastPinMono = st.lastPinMono;
    return shouldPin ? 1 : 0;
}

extern "C" __attribute__((visibility("default"))) int unixnu_music_bridge_buffer_hold_step_for_testing(
    UniXNUBufferHoldStateC *state, int wantPlaying, int chromePlayingThisTrack, int trackEnded, double localTime,
    double nowMono, double *pinTarget) {
    return unixnu_music_bridge_buffer_hold_step_v2_for_testing(state, wantPlaying, chromePlayingThisTrack, trackEnded,
                                                               0, localTime, nowMono, pinTarget);
}

extern "C" __attribute__((visibility("default"))) int unixnu_music_bridge_buffer_hold_active_for_testing(void) {
    UnfairLockGuard guard(g_lock);
    return bufferHoldLocked().active ? 1 : 0;
}

extern "C" __attribute__((visibility("default"))) double unixnu_music_bridge_initial_seek_lead_for_testing(void) {
    return kSeekLeadInitial;
}

extern "C" __attribute__((visibility("default"))) int unixnu_music_bridge_play_state_action_for_testing(
    int wantPlaying, int idMatch, int sidecarLoading, int chromeState, double mismatchSeconds,
    double secondsSinceLastResend) {
    return static_cast<int>(playStateAction(wantPlaying != 0, idMatch != 0, sidecarLoading != 0,
                                            static_cast<SidecarPlayState>(chromeState), mismatchSeconds,
                                            secondsSinceLastResend));
}

extern "C" __attribute__((visibility("default"))) int unixnu_music_bridge_should_resend_load_for_testing(
    int authorized, int idMatch, int sidecarLoading, int wantPlaying, double secondsSinceLastLoad) {
    return shouldResendLoad(authorized != 0, idMatch != 0, sidecarLoading != 0, wantPlaying != 0, secondsSinceLastLoad) ? 1
                                                                                                                       : 0;
}

extern "C" __attribute__((visibility("default"))) double unixnu_music_bridge_sample_age_for_testing(double sampledAt,
                                                                                                 double nowWall) {
    return sampleAgeSeconds(sampledAt, nowWall);
}

extern "C" __attribute__((visibility("default"))) void unixnu_music_bridge_warmup_for_testing(void) {
    if (!g_terminating.load(std::memory_order_acquire)) {
        backendWarmup();
    }
}

extern "C" __attribute__((visibility("default"))) const char *unixnu_music_bridge_backend_name_for_testing(void) {
    return (ensureBackendInitialized() == 1) ? "fairplay" : "widevine";
}

extern "C" __attribute__((visibility("default"))) int unixnu_music_bridge_is_fairplay_fallback_error_for_testing(
    const char *err) {
    return unixnu::music::isFairPlayFallbackWorthyError(err ? std::string(err) : std::string()) ? 1 : 0;
}

extern "C" __attribute__((visibility("default"))) uint64_t unixnu_music_bridge_fairplay_enqueued_samples_for_testing(void) {
    if (unixnu::music::MusicFairPlayController *fp = g_fpPtr.load(std::memory_order_acquire)) {
        return fp->enqueuedSamplesCountForTesting();
    }
    return 0;
}

extern "C" __attribute__((visibility("default"))) int unixnu_music_bridge_spawned_chrome_pid_for_testing(void) {
    if (unixnu::music::MusicEmeController *ctrl = g_emePtr.load(std::memory_order_acquire)) {
        return static_cast<int>(ctrl->spawnedChromePidForTesting());
    }
    return 0;
}

extern "C" __attribute__((visibility("default"))) void unixnu_music_bridge_shutdown_for_testing(void) {
    sendTerminationStopOnce();
}

static void unixnu_music_bridge_entry(void) {
    const char *keepEnv = getenv("UNIXNU_MUSIC_BRIDGE_KEEP_ENV");
    if (!keepEnv || strcmp(keepEnv, "1") != 0) {
        unsetenv("DYLD_INSERT_LIBRARIES");
    }
    const char *disabled = getenv("UNIXNU_MUSIC_BRIDGE_DISABLE");
    if (disabled && strcmp(disabled, "1") == 0) {
        return;
    }
    const char *force = getenv("UNIXNU_MUSIC_BRIDGE_FORCE");
    bool isMusic = (force && strcmp(force, "1") == 0);
    if (!isMusic) {
        CFBundleRef mainBundle = CFBundleGetMainBundle();
        CFStringRef bundleID = mainBundle ? CFBundleGetIdentifier(mainBundle) : nullptr;
        if (bundleID && CFEqual(bundleID, CFSTR("com.apple.Music"))) {
            isMusic = true;
        }
    }
    if (!isMusic) {
        return;
    }
    installMusicBridgeHooks();
}

@interface UniXNUMusicBridgeBootstrap : NSObject
@end

@implementation UniXNUMusicBridgeBootstrap
+ (void)load {
    unixnu_music_bridge_entry();
}
@end
