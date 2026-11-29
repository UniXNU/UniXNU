// SPDX-License-Identifier: BSD-2-Clause-Patent
// In-process Widevine L3 + W3C EME/MSE playback controller for MusicBridge.
// Runs inside Music.app on a dedicated C++17 worker thread, driving a consolidated
// headless Chrome CDM host via CDP WebSocket and injecting a static ~160-line
// EME+MSE micro-page at https://beta.music.apple.com/__unixnu via Fetch.fulfillRequest.

#pragma once

#include <sys/types.h>

#include <atomic>
#include <condition_variable>
#include <cstdint>
#include <deque>
#include <functional>
#include <memory>
#include <mutex>
#include <string>
#include <thread>
#include <vector>

namespace unixnu::music {

struct EmeConfig {
    std::string stateDir;
    std::string webappDir;
    std::string chromeBin = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
    std::string externalCdpHttp;
    std::string loginUrl = "https://beta.music.apple.com/";
    std::string playerUrl = "https://beta.music.apple.com/__unixnu";
    std::string testBootstrapJs;
    double attachTimeoutSec = 35.0;
    double pageReadyTimeoutSec = 10.0;
    double pollEvalTimeoutSec = 2.5;
    double cmdEvalTimeoutSec = 5.0;
    double loadPendingLimitSec = 22.0;
    double launchBackoffMinSec = 5.0;
    double launchBackoffMaxSec = 60.0;
    double idleReapSec = 900.0;
    int maxPollFailures = 3;
};

struct EmeStateSnapshot {
    bool ok = true;
    bool chromeReady = false;
    bool authorized = false;
    bool loginWindowOpen = false;
    std::string adamId;
    std::string nowPlayingId;
    std::string playbackState = "none";
    double currentTime = 0.0;
    double timeSampledAt = 0.0;
    double duration = 0.0;
    double volume = 1.0;
    double updatedAt = 0.0;
    std::string error;
    std::string lastError;
    double lastErrorAt = 0.0;
    int chromeLaunches = 0;
};

enum class EmeCommandOp {
    Warmup,
    LoadPlay,
    Play,
    Pause,
    Seek,
    Volume,
    Stop,
};

struct EmeCommand {
    EmeCommandOp op = EmeCommandOp::Warmup;
    std::string adamId;
    double startTime = 0.0;
    double seekTime = 0.0;
    double volume = 1.0;
    bool hasVolume = false;
    bool play = true;
};

bool seedProfileFromWebApp(const std::string &profileDir, const std::string &webappDir);
std::string readPidCmdline(pid_t pid);
std::vector<std::string> buildConsolidatedChromeArgs(const std::string &chromeBin, const std::string &profileDir,
                                                     int port, bool loginWindow, const std::string &loginUrl);
const char *embeddedEmePlayerHtml() noexcept;

class MusicEmeController {
public:
    explicit MusicEmeController(EmeConfig config);
    ~MusicEmeController();

    MusicEmeController(const MusicEmeController &) = delete;
    MusicEmeController &operator=(const MusicEmeController &) = delete;

    void setAppFinishedLaunching(bool launched);
    bool appFinishedLaunching() const noexcept { return appFinishedLaunching_.load(std::memory_order_acquire); }

    bool submitCommand(const EmeCommand &cmd);
    void loadPlay(const std::string &adamId, double startTimeSec, bool play, double volume);
    void play();
    void pause();
    void seek(double timeSec);
    void setVolume(double volume);
    void stop();
    void warmup();

    EmeStateSnapshot getState() const;
    double estimateDesiredPosForTesting() const;
    pid_t spawnedChromePidForTesting() const noexcept { return activeChromePid_.load(std::memory_order_acquire); }
    void setEnsureChromeHookForTesting(std::function<void(bool)> hook);

    // Pure C/POSIX fast teardown safe inside NSApplicationWillTerminateNotification and atexit().
    // Closes active CDP socket and terminates spawned Chrome process group synchronously (< 100 ms).
    void shutdownSyncForTermination() noexcept;

    // Cleanly stops worker thread and tears down Chrome (for tests and orderly shutdown).
    void shutdown();

private:
    class CdpSocket;

    void runLoop();
    void handleCommand(const EmeCommand &cmd);
    void pollOnce();
    bool ensureChrome(bool loginWindow);
    bool attachWs(double timeoutSec);
    bool preparePlayerPage(double timeoutSec);
    bool waitLoginPageReady(double timeoutSec);
    void dropWs(const std::string &reason);
    void teardownChrome(const std::string &reason, bool gracefulClose);
    bool sessionAlive();
    bool procExited();
    void reapStaleProfileChrome();
    void execLoadPlay(const std::string &adamId, double startTime, bool play, double volume);
    void pageTransport(const char *op, double arg = 0.0);
    bool reconcilePageLoad(int pageToken, const std::string &pageId, const std::string &pageStatus);
    void handleLoadStatus(int pageToken, const std::string &pageId, const std::string &pageStatus,
                          const std::string &pageError);
    bool loadPending() const;
    bool needsReplay() const;
    void replayDesired(const std::string &why);
    void noteSessionLost();
    void noteLaunchFailure();
    double estimateDesiredPosLocked(double nowMono) const;
    void setDesiredPosLocked(double pos, bool play, double nowMono);
    std::vector<std::string> newerSupersedingOps(EmeCommandOp op) const;
    void logLine(const std::string &msg);
    void setError(const std::string &msg);

    EmeConfig config_;
    std::string profileDir_;
    std::string pidFilePath_;

    mutable std::mutex stateMu_;
    EmeStateSnapshot snapshot_;

    mutable std::mutex cmdMu_;
    std::condition_variable cmdCv_;
    std::deque<EmeCommand> cmdQueue_;

    mutable std::mutex logMu_;

    std::atomic<bool> stopEvent_{false};
    std::atomic<bool> appFinishedLaunching_{false};
    std::atomic<pid_t> activeChromePid_{0};
    std::atomic<int> activeWsFd_{-1};

    // Worker-owned session fields:
    std::unique_ptr<CdpSocket> ws_;
    std::string cdpHttp_;
    bool sessionOpen_ = false;
    bool loginMode_ = false;
    bool deferredUntilLaunch_ = false;
    int pollFailures_ = 0;
    int loadToken_ = 0;
    std::string loadReported_;
    double launchBackoff_ = 0.0;
    double relaunchAfterMono_ = 0.0;
    double lastActivityMono_ = 0.0;

    // Desired playback intent (guarded by stateMu_ where read externally, mutated on worker):
    std::string desiredAdamId_;
    bool desiredPlay_ = false;
    double desiredVolume_ = 1.0;
    double pendingStartTime_ = 0.0;
    double desiredPos_ = 0.0;
    double desiredPosMono_ = 0.0;
    double desiredDuration_ = 0.0;
    std::string lastLoadAdamId_;
    double lastLoadStart_ = 0.0;
    double lastLoadMono_ = 0.0;

    std::function<void(bool)> ensureHook_;
    std::thread worker_;
};

} // namespace unixnu::music
