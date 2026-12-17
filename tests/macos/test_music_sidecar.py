#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Unit, protocol, and real-Chrome E2E tests for MusicEmeController and its embedded EME+MSE micro-page."""
from __future__ import annotations

import base64
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import shutil
import socket
import struct
import subprocess
import tempfile
import threading
import time
import unittest
import urllib.parse

ROOT = Path(__file__).resolve().parents[2]
CHROME_BIN_DEFAULT = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def extract_embedded_player_html() -> str:
    src = (ROOT / "scripts/music-bridge/MusicEmeController.mm").read_text(encoding="utf-8")
    m = re.search(r'kEmePlayerHtml\s*=\s*R"HTML\((.*?)\)HTML";', src, re.S)
    assert m, "kEmePlayerHtml raw string literal not found in MusicEmeController.mm"
    return m.group(1)


class MockCDPServer:
    """Loopback HTTP + RFC 6455 WebSocket mock emulating Chrome DevTools + Fetch.fulfillRequest + window.__unixnu."""

    def __init__(self):
        self.lock = threading.Lock()
        self.authorized = True
        self.login_cookie_present = False
        self.playback_state = "none"
        self.current_time = 0.0
        self.duration = 212.5
        self.volume = 1.0
        self.now_playing_id = ""
        self.commands: list[str] = []
        self.pings_answered = 0
        self.fetch_enabled = False
        self.fetch_patterns: list[dict] = []
        self.fulfilled_html = ""
        self.location_url = "about:blank"
        self.page_ready = False
        self.hang_evals = 0
        self.hang_seconds = 0.0
        self.hang_match = ""
        self.ws_connections = 0
        self.browser_closed = 0
        self.load: dict | None = None
        self.load_status = "ok"
        self.load_error = ""
        self._stop = threading.Event()

        self._ws_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._ws_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._ws_sock.bind(("127.0.0.1", 0))
        self._ws_sock.listen(8)
        self.ws_port = self._ws_sock.getsockname()[1]

        parent = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, fmt, *args):
                return

            def do_GET(self):  # noqa: N802
                if self.path == "/json":
                    with parent.lock:
                        cur_url = parent.location_url
                    body = json.dumps([
                        {
                            "type": "page",
                            "url": cur_url,
                            "webSocketDebuggerUrl": f"ws://127.0.0.1:{parent.ws_port}/devtools/page/1",
                        }
                    ]).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                else:
                    self.send_response(404)
                    self.end_headers()

        self._http = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.http_port = self._http.server_address[1]
        self._http_thread = threading.Thread(target=self._http.serve_forever, daemon=True)
        self._ws_thread = threading.Thread(target=self._accept_ws, daemon=True)
        self._http_thread.start()
        self._ws_thread.start()

    @property
    def http_url(self) -> str:
        return f"http://127.0.0.1:{self.http_port}"

    def close(self) -> None:
        self._stop.set()
        self._http.shutdown()
        self._http.server_close()
        try:
            self._ws_sock.close()
        except OSError:
            pass

    def _accept_ws(self) -> None:
        self._ws_sock.settimeout(0.3)
        while not self._stop.is_set():
            try:
                conn, _ = self._ws_sock.accept()
            except (TimeoutError, socket.timeout):
                continue
            except OSError:
                break
            threading.Thread(target=self._serve_ws, args=(conn,), daemon=True).start()

    def _send_ws_frame(self, conn: socket.socket, opcode: int, payload: bytes) -> None:
        header = bytearray([0x80 | opcode])
        n = len(payload)
        if n < 126:
            header.append(n)
        elif n < 65536:
            header.append(126)
            header.extend(struct.pack("!H", n))
        else:
            header.append(127)
            header.extend(struct.pack("!Q", n))
        conn.sendall(bytes(header) + payload)

    def _recv_ws_frame(self, conn: socket.socket) -> tuple[int, bytes]:
        def rx(k: int) -> bytes:
            out = b""
            while len(out) < k:
                chunk = conn.recv(k - len(out))
                if not chunk:
                    raise EOFError
                out += chunk
            return out

        b0, b1 = rx(2)
        opcode = b0 & 0x0F
        masked = bool(b1 & 0x80)
        ln = b1 & 0x7F
        if ln == 126:
            ln = struct.unpack("!H", rx(2))[0]
        elif ln == 127:
            ln = struct.unpack("!Q", rx(8))[0]
        mask = rx(4) if masked else b""
        data = rx(ln)
        if masked:
            data = bytes(b ^ mask[i & 3] for i, b in enumerate(data))
        return opcode, data

    def _serve_ws(self, conn: socket.socket) -> None:
        try:
            conn.settimeout(5.0)
            req = b""
            while b"\r\n\r\n" not in req:
                chunk = conn.recv(4096)
                if not chunk:
                    return
                req += chunk
            key = ""
            for line in req.decode("latin1").splitlines():
                if line.lower().startswith("sec-websocket-key:"):
                    key = line.split(":", 1)[1].strip()
            accept = base64.b64encode(
                hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode("ascii")).digest()
            ).decode("ascii")
            conn.sendall(
                (
                    "HTTP/1.1 101 Switching Protocols\r\n"
                    "Upgrade: websocket\r\n"
                    "Connection: Upgrade\r\n"
                    f"Sec-WebSocket-Accept: {accept}\r\n\r\n"
                ).encode("ascii")
            )
            with self.lock:
                self.ws_connections += 1
            # Verify RFC 6455 Ping -> Pong handling immediately on connect.
            self._send_ws_frame(conn, 0x9, b"ping-check")

            while not self._stop.is_set():
                opcode, data = self._recv_ws_frame(conn)
                if opcode == 0xA and data == b"ping-check":
                    with self.lock:
                        self.pings_answered += 1
                    continue
                if opcode == 0x8:
                    return
                msg = json.loads(data.decode("utf-8"))
                msg_id = msg.get("id")
                method = msg.get("method", "")
                params = msg.get("params", {})

                if method == "Fetch.enable":
                    with self.lock:
                        self.fetch_enabled = True
                        self.fetch_patterns = list(params.get("patterns", []))
                    self._send_ws_frame(conn, 0x1, json.dumps({"id": msg_id, "result": {}}).encode("utf-8"))
                    continue

                if method == "Fetch.fulfillRequest":
                    b64 = params.get("body", "")
                    decoded = base64.b64decode(b64).decode("utf-8", errors="replace")
                    with self.lock:
                        self.fulfilled_html = decoded
                        self.page_ready = "window.__unixnu" in decoded
                    self._send_ws_frame(conn, 0x1, json.dumps({"id": msg_id, "result": {}}).encode("utf-8"))
                    continue

                if method == "Fetch.continueRequest":
                    self._send_ws_frame(conn, 0x1, json.dumps({"id": msg_id, "result": {}}).encode("utf-8"))
                    continue

                if method == "Browser.close":
                    with self.lock:
                        self.browser_closed += 1
                    self._send_ws_frame(conn, 0x1, json.dumps({"id": msg_id, "result": {}}).encode("utf-8"))
                    return

                if method == "Page.navigate":
                    url = params.get("url", "")
                    with self.lock:
                        intercept = self.fetch_enabled and "__unixnu" in url
                        self.location_url = url
                        self.commands.append(f"navigate:{url}")
                    if intercept:
                        # Pause the navigation request so MusicEmeController fulfills it inline before Page.navigate returns!
                        evt = {
                            "method": "Fetch.requestPaused",
                            "params": {"requestId": "mock-req-1", "request": {"url": url}},
                        }
                        self._send_ws_frame(conn, 0x1, json.dumps(evt).encode("utf-8"))
                        # Receive Fetch.fulfillRequest synchronously here before completing Page.navigate.
                        while True:
                            op2, d2 = self._recv_ws_frame(conn)
                            if op2 == 0xA and d2 == b"ping-check":
                                with self.lock:
                                    self.pings_answered += 1
                                continue
                            m2 = json.loads(d2.decode("utf-8"))
                            if m2.get("method") == "Fetch.fulfillRequest":
                                html = base64.b64decode(m2["params"]["body"]).decode("utf-8")
                                with self.lock:
                                    self.fulfilled_html = html
                                    self.page_ready = "window.__unixnu" in html
                                self._send_ws_frame(
                                    conn, 0x1, json.dumps({"id": m2["id"], "result": {}}).encode("utf-8")
                                )
                                break
                    self._send_ws_frame(
                        conn, 0x1, json.dumps({"id": msg_id, "result": {"frameId": "1"}}).encode("utf-8")
                    )
                    continue

                expr = params.get("expression", "")
                delay = 0.0
                with self.lock:
                    if self.hang_evals > 0 and (not self.hang_match or self.hang_match in expr):
                        self.hang_evals -= 1
                        delay = self.hang_seconds
                if delay:
                    time.sleep(delay)
                val = self._eval_js(expr)
                reply = {"id": msg_id, "result": {"result": {"type": "object", "value": val}}}
                self._send_ws_frame(conn, 0x1, json.dumps(reply).encode("utf-8"))
        except Exception:
            pass
        finally:
            try:
                conn.close()
            except OSError:
                pass

    def _eval_js(self, expr: str):
        with self.lock:
            if expr.startswith("Boolean(window.__unixnu && window.__unixnu.ready)"):
                return bool(self.page_ready)
            if "location.href" in expr:
                return self.location_url
            if "media-user-token" in expr and "document.cookie" in expr:
                return bool(self.login_cookie_present or self.authorized)
            if "window.__unixnu.state()" in expr:
                if not self.page_ready:
                    return None
                return {
                    "ready": True,
                    "authorized": self.authorized,
                    "playback_state": self.playback_state,
                    "current_time": self.current_time,
                    "duration": self.duration,
                    "volume": self.volume,
                    "now_playing_id": self.now_playing_id,
                    "sampled_at": time.time(),
                    "load": dict(self.load) if self.load else {"token": 0, "id": "", "status": "idle", "error": ""},
                }
            m_load = re.match(
                r'window\.__unixnu\.load\("(\d+)",\s*([0-9.]+),\s*(true|false),\s*([0-9.]+),\s*(\d+)\)',
                expr,
            )
            if m_load:
                if not self.authorized:
                    return {"authorized": False, "started": False, "token": int(m_load.group(5))}
                adam_id = m_load.group(1)
                start_at = float(m_load.group(2))
                want_play = m_load.group(3) == "true"
                vol = float(m_load.group(4))
                token = int(m_load.group(5))
                self.volume = vol
                self.current_time = start_at
                mode = "playing" if want_play else "paused"
                self.commands.append(f"load:{adam_id}@{start_at:.1f}:{mode}")
                self.commands.append(f"vol:{vol:.2f}")
                self.load = {"token": token, "id": adam_id, "status": self.load_status, "error": self.load_error}
                if self.load_status == "ok":
                    self.now_playing_id = adam_id
                    self.playback_state = mode
                elif self.load_status == "pending":
                    self.playback_state = "loading"
                else:
                    self.now_playing_id = ""
                    self.playback_state = "none"
                return {"authorized": True, "started": True, "token": token}
            if expr == "window.__unixnu.play()":
                if self.load and self.load.get("status") == "pending":
                    self.commands.append("deferred:play")
                    return "deferred"
                self.playback_state = "playing"
                self.commands.append("play")
                return "played"
            if expr == "window.__unixnu.pause()":
                if self.load and self.load.get("status") == "pending":
                    self.commands.append("deferred:pause")
                    return "deferred"
                self.playback_state = "paused"
                self.commands.append("pause")
                return "paused"
            m_seek = re.match(r"window\.__unixnu\.seek\(([0-9.]+)\)", expr)
            if m_seek:
                pos = float(m_seek.group(1))
                if self.load and self.load.get("status") == "pending":
                    self.commands.append(f"deferred:seek:{pos:.1f}")
                    return "deferred"
                self.current_time = pos
                self.commands.append(f"seek:{pos:.1f}")
                return "seeked"
            m_vol = re.match(r"window\.__unixnu\.setVolume\(([0-9.]+)\)", expr)
            if m_vol:
                self.volume = float(m_vol.group(1))
                self.commands.append(f"vol:{self.volume:.2f}")
                return True
            if expr == "window.__unixnu.stop()":
                self.playback_state = "stopped"
                self.now_playing_id = ""
                self.load = {"token": 0, "id": "", "status": "idle", "error": ""}
                self.commands.append("stop")
                return True
            return None


CPP_DRIVER_MM = r"""
#import <AVFoundation/AVFoundation.h>
#import <CoreMedia/CoreMedia.h>
#import <Foundation/Foundation.h>
#import <UniformTypeIdentifiers/UniformTypeIdentifiers.h>

#include "MusicEmeController.hpp"

#include <assert.h>
#include <math.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

using namespace unixnu::music;

static bool waitUntil(std::function<bool()> pred, double timeoutSec) {
    double steps = timeoutSec / 0.03;
    for (int i = 0; i < (int)steps; ++i) {
        if (pred()) return true;
        usleep(30000);
    }
    return pred();
}

static std::string readFileText(const std::string &path) {
    FILE *f = fopen(path.c_str(), "rb");
    if (!f) return "";
    std::string out;
    char buf[4096];
    size_t n = 0;
    while ((n = fread(buf, 1, sizeof(buf), f)) > 0) {
        out.append(buf, n);
    }
    fclose(f);
    return out;
}

@interface HlsFmp4Collector : NSObject <AVAssetWriterDelegate>
@property (nonatomic, strong) NSMutableData *headerData;
@property (nonatomic, strong) NSMutableArray<NSData *> *mediaSegments;
@end

@implementation HlsFmp4Collector
- (instancetype)init {
    if ((self = [super init])) {
        _headerData = [NSMutableData data];
        _mediaSegments = [NSMutableArray array];
    }
    return self;
}
- (void)assetWriter:(AVAssetWriter *)writer
    didOutputSegmentData:(NSData *)segmentData
             segmentType:(AVAssetSegmentType)segmentType {
    (void)writer;
    if (segmentType == AVAssetSegmentTypeInitialization) {
        [self.headerData setData:segmentData];
    } else if (segmentType == AVAssetSegmentTypeSeparable) {
        [self.mediaSegments addObject:[segmentData copy]];
    }
}
@end

static int generateHlsFmp4Fixture(const char *outDirCStr) {
    @autoreleasepool {
        NSString *outDir = [NSString stringWithUTF8String:outDirCStr];
        HlsFmp4Collector *collector = [[HlsFmp4Collector alloc] init];
        NSError *err = nil;
        AVAssetWriter *writer = [[AVAssetWriter alloc] initWithContentType:UTTypeMPEG4Movie];
        writer.outputFileTypeProfile = AVFileTypeProfileMPEG4AppleHLS;
        writer.preferredOutputSegmentInterval = CMTimeMake(1, 1);
        writer.initialSegmentStartTime = kCMTimeZero;
        writer.delegate = collector;

        NSDictionary *aacSettings = @{
            AVFormatIDKey: @(kAudioFormatMPEG4AAC),
            AVSampleRateKey: @(48000),
            AVNumberOfChannelsKey: @(1),
            AVEncoderBitRateKey: @(128000),
        };
        AVAssetWriterInput *input = [AVAssetWriterInput assetWriterInputWithMediaType:AVMediaTypeAudio
                                                                       outputSettings:aacSettings];
        input.expectsMediaDataInRealTime = NO;
        assert([writer canAddInput:input]);
        [writer addInput:input];
        assert([writer startWriting]);
        [writer startSessionAtSourceTime:kCMTimeZero];

        const int sampleRate = 48000;
        const int framesPerChunk = 1024;
        const int totalFrames = sampleRate * 3; // 3.0 seconds
        AudioStreamBasicDescription asbd {};
        asbd.mSampleRate = sampleRate;
        asbd.mFormatID = kAudioFormatLinearPCM;
        asbd.mFormatFlags = kAudioFormatFlagIsSignedInteger | kAudioFormatFlagIsPacked;
        asbd.mBytesPerPacket = 2;
        asbd.mFramesPerPacket = 1;
        asbd.mBytesPerFrame = 2;
        asbd.mChannelsPerFrame = 1;
        asbd.mBitsPerChannel = 16;

        CMAudioFormatDescriptionRef fmt = nullptr;
        assert(CMAudioFormatDescriptionCreate(kCFAllocatorDefault, &asbd, 0, nullptr, 0, nullptr, nullptr, &fmt) == noErr);

        int written = 0;
        while (written < totalFrames) {
            while (!input.readyForMoreMediaData) {
                usleep(2000);
            }
            int count = std::min(framesPerChunk, totalFrames - written);
            CMBlockBufferRef block = nullptr;
            size_t byteLen = (size_t)count * sizeof(int16_t);
            assert(CMBlockBufferCreateWithMemoryBlock(kCFAllocatorDefault, nullptr, byteLen, kCFAllocatorDefault,
                                                      nullptr, 0, byteLen, kCMBlockBufferAssureMemoryNowFlag, &block) == noErr);
            char *rawPtr = nullptr;
            assert(CMBlockBufferGetDataPointer(block, 0, nullptr, nullptr, &rawPtr) == noErr);
            int16_t *pcm = reinterpret_cast<int16_t *>(rawPtr);
            for (int i = 0; i < count; ++i) {
                double phase = 2.0 * M_PI * 440.0 * (double)(written + i) / (double)sampleRate;
                pcm[i] = (int16_t)(sin(phase) * 8000.0);
            }
            CMSampleBufferRef sbuf = nullptr;
            CMTime pts = CMTimeMake(written, sampleRate);
            assert(CMAudioSampleBufferCreateReadyWithPacketDescriptions(
                       kCFAllocatorDefault, block, fmt, count, pts, nullptr, &sbuf) == noErr);
            assert([input appendSampleBuffer:sbuf]);
            CFRelease(sbuf);
            CFRelease(block);
            written += count;
        }
        CFRelease(fmt);
        [input markAsFinished];

        dispatch_semaphore_t sem = dispatch_semaphore_create(0);
        [writer finishWritingWithCompletionHandler:^{
            dispatch_semaphore_signal(sem);
        }];
        dispatch_semaphore_wait(sem, dispatch_time(DISPATCH_TIME_NOW, 10 * NSEC_PER_SEC));
        assert(writer.status == AVAssetWriterStatusCompleted);
        assert(collector.headerData.length > 64);
        assert(collector.mediaSegments.count >= 2);

        NSMutableData *combined = [NSMutableData dataWithData:collector.headerData];
        NSMutableArray *ranges = [NSMutableArray array];
        [ranges addObject:@{@"off": @(0), @"len": @(collector.headerData.length)}];
        for (NSData *seg in collector.mediaSegments) {
            NSUInteger off = combined.length;
            [combined appendData:seg];
            [ranges addObject:@{@"off": @(off), @"len": @(seg.length)}];
        }
        NSString *mp4Path = [outDir stringByAppendingPathComponent:@"track.mp4"];
        assert([combined writeToFile:mp4Path atomically:YES]);
        NSData *metaJson = [NSJSONSerialization dataWithJSONObject:ranges options:0 error:&err];
        assert(metaJson != nil);
        NSString *metaPath = [outDir stringByAppendingPathComponent:@"ranges.json"];
        assert([metaJson writeToFile:metaPath atomically:YES]);
        return 0;
    }
}

int main(int argc, char **argv) {
    assert(argc >= 2);
    const char *mode = argv[1];

    if (strcmp(mode, "gen_fmp4") == 0) {
        assert(argc == 3);
        return generateHlsFmp4Fixture(argv[2]);
    }

    if (strcmp(mode, "unit_and_mock") == 0) {
        assert(argc == 4);
        std::string baseDir = argv[2];
        std::string mockUrl = argv[3];

        // 1. Profile seeding + lock filtering + idempotency + 0600 permissions
        std::string webapp = baseDir + "/AppleMusicWebApp";
        std::string prof = baseDir + "/SeedOut/chrome-profile";
        assert(seedProfileFromWebApp(prof, webapp));
        struct stat st {};
        assert(stat((prof + "/Default/Cookies").c_str(), &st) == 0);
        assert((st.st_mode & 0777) == 0600);
        assert(readFileText(prof + "/Default/Cookies") == "sqlite3-cookies");
        assert(readFileText(prof + "/Default/Local Storage/leveldb/0001.ldb") == "musickit-token");
        assert(stat((prof + "/Default/Local Storage/leveldb/LOCK").c_str(), &st) != 0);
        assert(stat((prof + "/Default/Local Storage/leveldb/stale.lock").c_str(), &st) != 0);
        assert(stat((prof + "/SingletonLock").c_str(), &st) != 0);
        assert(!seedProfileFromWebApp(prof, webapp)); // idempotent

        // 2. KERN_PROCARGS2 command-line inspection
        std::string selfCmd = readPidCmdline(getpid());
        assert(selfCmd.find("unit_and_mock") != std::string::npos);

        // 3. Consolidated Chrome flags vs Login Window flags
        auto hlArgs = buildConsolidatedChromeArgs("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                                                  "/tmp/prof", 9222, false, "https://beta.music.apple.com/");
        bool hasHeadless = false, hasAppBlank = false, hasWin320 = false, hasInProcGpu = false, hasNetInProc = false;
        bool hasOccDisable = false, hasDisableCompUpdate = false, hasWin64 = false;
        for (const auto &a : hlArgs) {
            if (a == "--headless=new") hasHeadless = true;
            if (a == "--app=about:blank") hasAppBlank = true;
            if (a == "--window-size=320,160") hasWin320 = true;
            if (a == "--window-size=64,64") hasWin64 = true;
            if (a == "--in-process-gpu") hasInProcGpu = true;
            if (a.find("NetworkServiceInProcess2") != std::string::npos) hasNetInProc = true;
            if (a.find("MacWebContentsOcclusionChecker") != std::string::npos) hasOccDisable = true;
            if (a == "--disable-component-update") hasDisableCompUpdate = true;
        }
        assert(hasHeadless && hasAppBlank && hasWin320 && hasInProcGpu && hasNetInProc && hasOccDisable);
        assert(!hasDisableCompUpdate && !hasWin64);

        auto loginArgs = buildConsolidatedChromeArgs("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                                                     "/tmp/prof", 9222, true, "https://beta.music.apple.com/");
        bool loginHasHeadless = false, loginHas1120 = false, loginHasAppUrl = false, loginNoImages = false;
        for (const auto &a : loginArgs) {
            if (a == "--headless=new") loginHasHeadless = true;
            if (a == "--window-size=1120,760") loginHas1120 = true;
            if (a == "--app=https://beta.music.apple.com/") loginHasAppUrl = true;
            if (a.find("imagesEnabled=false") != std::string::npos) loginNoImages = true;
        }
        assert(!loginHasHeadless && loginHas1120 && loginHasAppUrl && !loginNoImages);

        // 4. End-to-end transport + input validation against MockCDPServer
        EmeConfig cfg;
        cfg.stateDir = baseDir + "/state-e2e";
        cfg.externalCdpHttp = mockUrl;
        MusicEmeController ctrl(cfg);

        // Reject invalid inputs synchronously
        EmeCommand badAdam;
        badAdam.op = EmeCommandOp::LoadPlay;
        badAdam.adamId = "123;alert(1)";
        assert(!ctrl.submitCommand(badAdam));

        EmeCommand badSeek;
        badSeek.op = EmeCommandOp::Seek;
        badSeek.seekTime = -5.0;
        assert(!ctrl.submitCommand(badSeek));

        EmeCommand badVol;
        badVol.op = EmeCommandOp::Volume;
        badVol.volume = 1.5;
        assert(!ctrl.submitCommand(badVol));

        ctrl.loadPlay("1440857781", 12.5, true, 0.75);
        assert(waitUntil([&]() {
            auto s = ctrl.getState();
            return s.nowPlayingId == "1440857781" && s.playbackState == "playing";
        }, 4.0));
        auto s1 = ctrl.getState();
        assert(s1.chromeReady && s1.authorized);
        assert(fabs(s1.currentTime - 12.5) < 0.2);
        assert(fabs(s1.volume - 0.75) < 0.02);
        assert(s1.timeSampledAt > 0.0);

        ctrl.seek(88.2);
        ctrl.pause();
        ctrl.setVolume(0.40);
        assert(waitUntil([&]() {
            auto s = ctrl.getState();
            return s.playbackState == "paused" && fabs(s.volume - 0.40) < 0.02;
        }, 3.0));
        double pausedEst = ctrl.estimateDesiredPosForTesting();
        assert(fabs(pausedEst - 88.2) < 0.2);
        usleep(250000);
        assert(fabs(ctrl.estimateDesiredPosForTesting() - pausedEst) < 0.05);

        ctrl.play();
        assert(waitUntil([&]() { return ctrl.getState().playbackState == "playing"; }, 3.0));
        ctrl.stop();
        assert(waitUntil([&]() {
            auto s = ctrl.getState();
            return s.playbackState == "stopped" && s.nowPlayingId.empty();
        }, 3.0));
        ctrl.shutdown();

        // 5. Unavailable Chrome preserves desired state and backs off
        EmeConfig cfgDown;
        cfgDown.stateDir = baseDir + "/state-down";
        cfgDown.externalCdpHttp = "http://127.0.0.1:9";
        cfgDown.attachTimeoutSec = 0.25;
        MusicEmeController ctrlDown(cfgDown);
        ctrlDown.loadPlay("1536128950", 20.0, true, 1.0);
        ctrlDown.pause();
        assert(waitUntil([&]() {
            return readFileText(cfgDown.stateDir + "/eme.log").find("chrome launch failed") != std::string::npos;
        }, 3.0));
        assert(ctrlDown.estimateDesiredPosForTesting() >= 20.0);
        ctrlDown.warmup();
        assert(waitUntil([&]() {
            return readFileText(cfgDown.stateDir + "/eme.log").find("backing off") != std::string::npos;
        }, 2.0));
        ctrlDown.shutdown();
        return 0;
    }

    if (strcmp(mode, "stale_preboot") == 0) {
        assert(argc == 5);
        std::string stateDir = argv[2];
        std::string mockUrl = argv[3];
        std::string newerOp = argv[4];

        EmeConfig cfg;
        cfg.stateDir = stateDir;
        cfg.externalCdpHttp = mockUrl;
        MusicEmeController ctrl(cfg);

        std::atomic<bool> entered{false};
        std::atomic<bool> release{false};
        std::atomic<bool> first{true};
        ctrl.setEnsureChromeHookForTesting([&](bool) {
            bool exp = true;
            if (first.compare_exchange_strong(exp, false)) {
                entered.store(true);
                while (!release.load()) usleep(10000);
            }
        });

        ctrl.loadPlay("1111111111", 0.0, true, 1.0);
        assert(waitUntil([&]() { return entered.load(); }, 3.0));
        if (newerOp == "stop") {
            ctrl.stop();
        } else if (newerOp == "pause") {
            ctrl.pause();
        } else {
            ctrl.loadPlay("2222222222", 0.0, false, 1.0);
        }
        release.store(true);
        assert(waitUntil([&]() {
            return readFileText(stateDir + "/eme.log").find("skipping stale pre-boot load_play") != std::string::npos;
        }, 4.0));
        usleep(200000);
        ctrl.shutdown();
        return 0;
    }

    if (strcmp(mode, "resilience") == 0) {
        assert(argc == 5);
        std::string sub = argv[2];
        std::string stateDir = argv[3];
        std::string mockUrl = argv[4];

        EmeConfig cfg;
        cfg.stateDir = stateDir;
        cfg.externalCdpHttp = mockUrl;
        cfg.pollEvalTimeoutSec = 0.25;
        cfg.maxPollFailures = 2;
        cfg.loadPendingLimitSec = 0.35;
        MusicEmeController ctrl(cfg);

        if (sub == "reattach_and_recover") {
            ctrl.loadPlay("1536128950", 10.0, true, 1.0);
            assert(waitUntil([&]() { return ctrl.getState().nowPlayingId == "1536128950"; }, 3.0));
            printf("READY\n");
            fflush(stdout);
            char line[64];
            if (fgets(line, sizeof(line), stdin)) {
                // Phase 1: wait for reattach without teardown
                assert(waitUntil([&]() {
                    return readFileText(stateDir + "/eme.log").find("reattached devtools socket") != std::string::npos;
                }, 4.0));
                assert(readFileText(stateDir + "/eme.log").find("teardown chrome") == std::string::npos);
                printf("REATTACHED\n");
                fflush(stdout);
            }
            if (fgets(line, sizeof(line), stdin)) {
                // Phase 2: repeated poll timeouts trigger teardown + auto-recovery replay
                assert(waitUntil([&]() {
                    return readFileText(stateDir + "/eme.log").find("replay 1536128950") != std::string::npos &&
                           ctrl.getState().nowPlayingId == "1536128950";
                }, 6.0));
                printf("RECOVERED\n");
                fflush(stdout);
            }
            ctrl.shutdown();
            return 0;
        }

        if (sub == "wedged_load") {
            ctrl.loadPlay("1536128950", 7.0, true, 1.0);
            assert(waitUntil([&]() { return ctrl.getState().playbackState == "loading"; }, 2.0));
            // Duplicate load_play while pending is coalesced to transport without re-running load()
            ctrl.loadPlay("1536128950", 7.2, true, 1.0);
            printf("PENDING\n");
            fflush(stdout);
            assert(waitUntil([&]() {
                return readFileText(stateDir + "/eme.log").find("queue load 1536128950 timed out") != std::string::npos;
            }, 4.0));
            assert(waitUntil([&]() { return ctrl.getState().nowPlayingId == "1536128950"; }, 4.0));
            ctrl.shutdown();
            return 0;
        }

        if (sub == "wedged_stop") {
            ctrl.warmup();
            assert(waitUntil([&]() { return ctrl.getState().chromeReady; }, 3.0));
            printf("READY\n");
            fflush(stdout);
            char line[32];
            (void)fgets(line, sizeof(line), stdin);
            ctrl.stop();
            assert(waitUntil([&]() {
                return readFileText(stateDir + "/eme.log").find("teardown chrome: stop timed out") != std::string::npos;
            }, 6.0));
            assert(!ctrl.getState().chromeReady);
            ctrl.shutdown();
            return 0;
        }

        if (sub == "deferred_ops_and_error") {
            ctrl.loadPlay("1536128950", 0.0, true, 1.0);
            assert(waitUntil([&]() { return ctrl.getState().playbackState == "loading"; }, 2.0));
            ctrl.pause();
            usleep(60000);
            ctrl.seek(42.0);
            usleep(60000);
            ctrl.play();
            usleep(80000);
            printf("DEFERRED_SENT\n");
            fflush(stdout);
            char line[32];
            (void)fgets(line, sizeof(line), stdin);
            assert(waitUntil([&]() {
                return ctrl.getState().lastError.find("MEDIA_LICENSE") != std::string::npos;
            }, 3.0));
            assert(ctrl.getState().lastErrorAt > 0.0);
            ctrl.shutdown();
            return 0;
        }
    }

    if (strcmp(mode, "login_flow") == 0) {
        assert(argc == 5);
        std::string stateDir = argv[2];
        std::string fakeChrome = argv[3];
        std::string loginUrl = argv[4];

        EmeConfig cfg;
        cfg.stateDir = stateDir;
        cfg.chromeBin = fakeChrome;
        cfg.loginUrl = loginUrl;
        cfg.attachTimeoutSec = 5.0;
        MusicEmeController ctrl(cfg);
        ctrl.setAppFinishedLaunching(true);
        ctrl.loadPlay("1788255157", 5.0, true, 0.8);

        // Wait until unauthorized loadPlay triggers login window launch, then login completes and switches back!
        assert(waitUntil([&]() {
            auto s = ctrl.getState();
            return !s.loginWindowOpen && s.authorized && s.nowPlayingId == "1788255157" && s.playbackState == "playing";
        }, 8.0));
        std::string log = readFileText(stateDir + "/eme.log");
        assert(log.find("opening login window") != std::string::npos);
        assert(log.find("switching back to headless EME host") != std::string::npos);
        ctrl.shutdown();
        return 0;
    }

    if (strcmp(mode, "real_chrome_e2e") == 0) {
        assert(argc == 6);
        std::string stateDir = argv[2];
        std::string chromeBin = argv[3];
        std::string playerUrl = argv[4];
        std::string bootstrapJs = argv[5];

        // Phase A: Verify default https://beta.music.apple.com/__unixnu Fetch.fulfillRequest origin + Widevine access!
        {
            EmeConfig cfgOrigin;
            cfgOrigin.stateDir = stateDir + "-origin";
            cfgOrigin.chromeBin = chromeBin;
            cfgOrigin.testBootstrapJs =
                "(async () => {"
                "  if (location.origin !== 'https://beta.music.apple.com' || !window.isSecureContext || document.visibilityState !== 'visible') {"
                "    throw new Error('bad origin/visibility: ' + location.origin + '/' + document.visibilityState);"
                "  }"
                "  await navigator.requestMediaKeySystemAccess('com.widevine.alpha', [{"
                "    initDataTypes: ['cenc'],"
                "    audioCapabilities: [{ contentType: 'audio/mp4;codecs=\"mp4a.40.2\"' }]"
                "  }]);"
                "  document.cookie = 'media-user-token=origin_probe_valid_token; path=/';"
                "  return true;"
                "})()";
            MusicEmeController ctrlOrigin(cfgOrigin);
            ctrlOrigin.setAppFinishedLaunching(true);
            ctrlOrigin.warmup();
            assert(waitUntil([&]() {
                auto s = ctrlOrigin.getState();
                return s.chromeReady && s.authorized;
            }, 15.0));
            pid_t originPid = ctrlOrigin.spawnedChromePidForTesting();
            assert(originPid > 1);
            ctrlOrigin.shutdownSyncForTermination();
            assert(kill(originPid, 0) != 0 && errno == ESRCH);
            ctrlOrigin.shutdown();
        }

        // Phase B: Full MSE fMP4 byte-range AAC playback + Widevine CdmServiceBroker challenge against local MockAppleCDN
        EmeConfig cfg;
        cfg.stateDir = stateDir;
        cfg.chromeBin = chromeBin;
        cfg.playerUrl = playerUrl;
        cfg.testBootstrapJs = bootstrapJs;
        MusicEmeController ctrl(cfg);
        ctrl.setAppFinishedLaunching(true);

        // 1. Real MSE fMP4 AAC-LC byte-range playback (muted volume=0.0 so host speakers stay silent)
        ctrl.loadPlay("1440857781", 0.0, true, 0.0);
        assert(waitUntil([&]() {
            auto s = ctrl.getState();
            return s.nowPlayingId == "1440857781" && s.playbackState == "playing" && s.currentTime > 0.25;
        }, 20.0));

        pid_t chromePid = ctrl.spawnedChromePidForTesting();
        assert(chromePid > 1);
        printf("CHROME_PID=%d\n", (int)chromePid);
        fflush(stdout);

        // 2. Buffered/unbuffered seek + pause + resume
        ctrl.seek(1.4);
        ctrl.pause();
        assert(waitUntil([&]() {
            auto s = ctrl.getState();
            return s.playbackState == "paused" && s.currentTime >= 1.2;
        }, 5.0));
        ctrl.play();
        assert(waitUntil([&]() {
            auto s = ctrl.getState();
            return s.playbackState == "playing" && s.currentTime > 1.5;
        }, 5.0));

        // 3. Real Widevine CDM (com.widevine.alpha) PSSH -> CdmServiceBroker challenge POST
        ctrl.loadPlay("9900112233", 0.0, true, 0.0);
        assert(waitUntil([&]() {
            return ctrl.getState().lastError.find("MEDIA_LICENSE_STATUS_42") != std::string::npos;
        }, 12.0));

        // 4. Instant cancellation via stop() + rapid recovery to valid track (zero _deferredPlay deadlock!)
        ctrl.stop();
        assert(waitUntil([&]() { return ctrl.getState().playbackState == "stopped"; }, 3.0));
        ctrl.loadPlay("1440857781", 0.5, true, 0.0);
        assert(waitUntil([&]() {
            auto s = ctrl.getState();
            return s.nowPlayingId == "1440857781" && s.playbackState == "playing" && s.currentTime > 0.65;
        }, 8.0));

        // 5. Synchronous fast teardown (< 0.25 s) reaps Chrome immediately
        struct timespec t0 {}, t1 {};
        clock_gettime(CLOCK_MONOTONIC, &t0);
        ctrl.shutdownSyncForTermination();
        clock_gettime(CLOCK_MONOTONIC, &t1);
        double elapsed = (double)(t1.tv_sec - t0.tv_sec) + (double)(t1.tv_nsec - t0.tv_nsec) * 1e-9;
        printf("TEARDOWN_SEC=%.4f\n", elapsed);
        fflush(stdout);
        assert(elapsed < 0.35);
        assert(kill(chromePid, 0) != 0 && errno == ESRCH);
        ctrl.shutdown();
        return 0;
    }

    return 2;
}
"""


def _compile_eme_driver(binary: Path) -> None:
    sdk = subprocess.check_output(["xcrun", "--sdk", "macosx", "--show-sdk-path"], text=True).strip()
    src = binary.parent / "eme_driver.mm"
    src.write_text(CPP_DRIVER_MM, encoding="utf-8")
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
            "AVFoundation",
            "-framework",
            "CoreMedia",
            "-framework",
            "UniformTypeIdentifiers",
            str(ROOT / "scripts/music-bridge/MusicEmeController.mm"),
            str(src),
            "-o",
            str(binary),
        ],
        check=True,
    )


class MusicSidecarTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._bin_td = tempfile.TemporaryDirectory()
        cls.driver_bin = Path(cls._bin_td.name) / "eme_driver"
        _compile_eme_driver(cls.driver_bin)

    @classmethod
    def tearDownClass(cls):
        cls._bin_td.cleanup()

    def test_profile_seeding_flags_and_mock_cdp_end_to_end(self):
        cdp = MockCDPServer()
        self.addCleanup(cdp.close)
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            webapp = base / "AppleMusicWebApp"
            (webapp / "Default/Local Storage/leveldb").mkdir(parents=True)
            (webapp / "Local State").write_text('{"os_crypt":{}}', encoding="utf-8")
            (webapp / "Default/Cookies").write_bytes(b"sqlite3-cookies")
            (webapp / "Default/Local Storage/leveldb/0001.ldb").write_bytes(b"musickit-token")
            (webapp / "Default/Local Storage/leveldb/LOCK").write_bytes(b"locked")
            (webapp / "Default/Local Storage/leveldb/stale.lock").write_bytes(b"locked2")
            (webapp / "SingletonLock").write_bytes(b"singleton")

            subprocess.run(
                [str(self.driver_bin), "unit_and_mock", str(base), cdp.http_url],
                check=True,
                timeout=25.0,
            )

            with cdp.lock:
                self.assertTrue(cdp.fetch_enabled)
                self.assertEqual(
                    cdp.fetch_patterns,
                    [{"urlPattern": "https://beta.music.apple.com/__unixnu*", "requestStage": "Request"}],
                )
                self.assertIn("window.__unixnu", cdp.fulfilled_html)
                self.assertGreaterEqual(cdp.pings_answered, 1)
                self.assertIn("navigate:https://beta.music.apple.com/__unixnu", cdp.commands)
                self.assertIn("load:1440857781@12.5:playing", cdp.commands)
                self.assertIn("seek:88.2", cdp.commands)
                self.assertIn("pause", cdp.commands)
                self.assertIn("vol:0.40", cdp.commands)
                self.assertIn("play", cdp.commands)
                self.assertIn("stop", cdp.commands)

    def test_stale_preboot_command_skipped_when_newer_command_arrives_during_ensure_chrome(self):
        for newer_op, expected_present in (
            ("stop", None),
            ("pause", "pause"),
            ("load2", "load:2222222222@0.0:paused"),
        ):
            cdp = MockCDPServer()
            self.addCleanup(cdp.close)
            with tempfile.TemporaryDirectory() as td:
                subprocess.run(
                    [str(self.driver_bin), "stale_preboot", str(Path(td) / "state"), cdp.http_url, newer_op],
                    check=True,
                    timeout=15.0,
                )
                with cdp.lock:
                    cmds = list(cdp.commands)
                self.assertNotIn("load:1111111111@0.0:playing", cmds, f"stale pre-boot leaked for {newer_op}: {cmds}")
                if expected_present:
                    self.assertIn(expected_present, cmds, f"missing {expected_present} in {cmds}")

    def test_reattach_wedged_load_wedged_stop_and_deferred_commands(self):
        # 1. Single slow poll reattaches WS without teardown; repeated timeouts tear down and auto-recover
        cdp1 = MockCDPServer()
        self.addCleanup(cdp1.close)
        with tempfile.TemporaryDirectory() as td1:
            with subprocess.Popen(
                [str(self.driver_bin), "resilience", "reattach_and_recover", str(Path(td1) / "s1"), cdp1.http_url],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                text=True,
            ) as proc:
                assert proc.stdout and proc.stdin
                self.assertEqual(proc.stdout.readline().strip(), "READY")
                with cdp1.lock:
                    cdp1.hang_match = "window.__unixnu.state()"
                    cdp1.hang_seconds = 0.65
                    cdp1.hang_evals = 1
                proc.stdin.write("go1\n")
                proc.stdin.flush()
                self.assertEqual(proc.stdout.readline().strip(), "REATTACHED")
                with cdp1.lock:
                    self.assertGreaterEqual(cdp1.ws_connections, 2)
                    cdp1.hang_evals = 2
                proc.stdin.write("go2\n")
                proc.stdin.flush()
                self.assertEqual(proc.stdout.readline().strip(), "RECOVERED")
                self.assertEqual(proc.wait(timeout=10.0), 0)
            with cdp1.lock:
                loads = [c for c in cdp1.commands if c.startswith("load:1536128950@")]
            self.assertGreaterEqual(len(loads), 2, cdp1.commands)

        # 2. Wedged pending load exceeding loadPendingLimitSec tears down and replays automatically
        cdp2 = MockCDPServer()
        cdp2.load_status = "pending"
        self.addCleanup(cdp2.close)
        with tempfile.TemporaryDirectory() as td2:
            with subprocess.Popen(
                [str(self.driver_bin), "resilience", "wedged_load", str(Path(td2) / "s2"), cdp2.http_url],
                stdout=subprocess.PIPE,
                text=True,
            ) as proc2:
                assert proc2.stdout
                self.assertEqual(proc2.stdout.readline().strip(), "PENDING")
                with cdp2.lock:
                    # Duplicate load_play while pending did not start a second load before timeout
                    self.assertEqual(sum(c.startswith("load:1536128950") for c in cdp2.commands), 1, cdp2.commands)
                    cdp2.load_status = "ok"
                self.assertEqual(proc2.wait(timeout=10.0), 0)
            with cdp2.lock:
                self.assertGreaterEqual(sum(c.startswith("load:1536128950") for c in cdp2.commands), 2, cdp2.commands)

        # 3. Wedged stop() timeout tears down Chrome session cleanly
        cdp3 = MockCDPServer()
        self.addCleanup(cdp3.close)
        with tempfile.TemporaryDirectory() as td3:
            with subprocess.Popen(
                [str(self.driver_bin), "resilience", "wedged_stop", str(Path(td3) / "s3"), cdp3.http_url],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                text=True,
            ) as proc3:
                assert proc3.stdout and proc3.stdin
                self.assertEqual(proc3.stdout.readline().strip(), "READY")
                with cdp3.lock:
                    cdp3.hang_match = "window.__unixnu.stop()"
                    cdp3.hang_seconds = 4.6
                    cdp3.hang_evals = 1
                proc3.stdin.write("stop\n")
                proc3.stdin.flush()
                self.assertEqual(proc3.wait(timeout=10.0), 0)

        # 4. Deferred transport ops during pending load + error reporting
        cdp4 = MockCDPServer()
        cdp4.load_status = "pending"
        self.addCleanup(cdp4.close)
        with tempfile.TemporaryDirectory() as td4:
            with subprocess.Popen(
                [str(self.driver_bin), "resilience", "deferred_ops_and_error", str(Path(td4) / "s4"), cdp4.http_url],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                text=True,
            ) as proc4:
                assert proc4.stdout and proc4.stdin
                self.assertEqual(proc4.stdout.readline().strip(), "DEFERRED_SENT")
                with cdp4.lock:
                    self.assertEqual(cdp4.commands[-3:], ["deferred:pause", "deferred:seek:42.0", "deferred:play"])
                    cdp4.load["status"] = "error"
                    cdp4.load["error"] = "MEDIA_LICENSE_DENIED"
                proc4.stdin.write("err\n")
                proc4.stdin.flush()
                self.assertEqual(proc4.wait(timeout=10.0), 0)

    def test_login_window_fallback_switches_back_to_headless_after_auth(self):
        cdp = MockCDPServer()
        cdp.authorized = False
        cdp.login_cookie_present = False
        self.addCleanup(cdp.close)

        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            fake_chrome = base / "Google Chrome"
            # Fake Chrome proxy: reads --remote-debugging-port=<port>, proxies /json to MockCDPServer,
            # and flips authorized=True once launched in visible login mode (--window-size=1120,760).
            helper_py = base / "fake_chrome.py"
            helper_py.write_text(
                f"""#!/usr/bin/env python3
import json, re, signal, sys, time, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

args = " ".join(sys.argv[1:])
m = re.search(r"--remote-debugging-port=(\\d+)", args)
port = int(m.group(1))
is_login = "--window-size=1120,760" in args
ws_port = {cdp.ws_port}

if is_login:
    urllib.request.urlopen("{cdp.http_url}/mark_login").read() if False else None

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        url = "https://beta.music.apple.com/" if is_login else "about:blank"
        body = json.dumps([{{"type": "page", "url": url, "webSocketDebuggerUrl": f"ws://127.0.0.1:{{ws_port}}/devtools/page/1"}}]).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

srv = HTTPServer(("127.0.0.1", port), H)
srv.timeout = 0.2
if is_login:
    with open(r"{base / 'login_opened.flag'}", "w") as f:
        f.write("1\\n")
running = True
def _stop(*_):
    global running
    running = False
signal.signal(signal.SIGTERM, _stop)
while running:
    srv.handle_request()
""",
                encoding="utf-8",
            )
            fake_chrome.write_text(f'#!/bin/sh\nexec "{shutil.which("python3")}" "{helper_py}" "$@"\n', encoding="utf-8")
            fake_chrome.chmod(0o755)

            def simulate_user_signin():
                flag = base / "login_opened.flag"
                deadline = time.monotonic() + 5.0
                while time.monotonic() < deadline and not flag.exists():
                    time.sleep(0.05)
                time.sleep(0.15)
                with cdp.lock:
                    cdp.location_url = "https://beta.music.apple.com/"
                    cdp.login_cookie_present = True
                    cdp.authorized = True

            t = threading.Thread(target=simulate_user_signin, daemon=True)
            t.start()
            subprocess.run(
                [str(self.driver_bin), "login_flow", str(base / "state"), str(fake_chrome), "https://beta.music.apple.com/"],
                check=True,
                timeout=15.0,
            )
            t.join(timeout=2.0)
            self.assertTrue((base / "login_opened.flag").is_file())
            with cdp.lock:
                self.assertGreaterEqual(cdp.browser_closed, 1)
                self.assertIn("load:1788255157@5.0:playing", cdp.commands)

    def test_embedded_eme_micropage_protocol_and_cancellation_in_node(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node is not installed")
        html = extract_embedded_player_html()
        m_js = re.search(r"<script>(.*)</script>", html, re.S)
        assert m_js
        player_js = m_js.group(1)

        runner = r"""
const fs = require("fs");
const playerJs = fs.readFileSync(process.argv[process.argv.length - 1], "utf8");
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const events = [];
class FakeAudio {
  constructor() {
    this.preload = "auto";
    this.volume = 1;
    this.currentTime = 0;
    this.duration = 180;
    this.paused = true;
    this.ended = false;
    this.src = "";
    this.buffered = { length: 1, start: () => 0, end: () => 12 };
  }
  load() {}
  async play() { await sleep(35); this.paused = false; events.push("audio.play@" + this.currentTime); }
  pause() { this.paused = true; events.push("audio.pause"); }
  removeAttribute() {}
  remove() {}
  async setMediaKeys() { events.push("setMediaKeys"); }
}

class FakeSourceBuffer {
  constructor() { this.updating = false; this._ls = {}; }
  addEventListener(k, fn) { (this._ls[k] = this._ls[k] || []).push(fn); }
  removeEventListener(k, fn) { this._ls[k] = (this._ls[k] || []).filter((x) => x !== fn); }
  appendBuffer(bytes) {
    this.updating = true;
    events.push("append:" + bytes.length);
    setTimeout(() => {
      this.updating = false;
      for (const fn of (this._ls["updateend"] || []).slice()) fn();
    }, 15);
  }
}

class FakeMediaSource {
  constructor() { this.readyState = "closed"; this._ls = {}; }
  addEventListener(k, fn) { (this._ls[k] = this._ls[k] || []).push(fn); }
  addSourceBuffer(mime) { events.push("addSB:" + mime); return new FakeSourceBuffer(); }
  endOfStream() { this.readyState = "ended"; events.push("endOfStream"); }
}

const storage = new Map();
globalThis.localStorage = {
  get length() { return storage.size; },
  key(i) { return Array.from(storage.keys())[i] || null; },
  getItem(k) { return storage.has(k) ? storage.get(k) : null; },
  setItem(k, v) { storage.set(k, String(v)); }
};
globalThis.document = {
  cookie: "media-user-token=mock_valid_user_token_123456",
  body: { appendChild() {} },
  getElementById() { return new FakeAudio(); },
  createElement() { return new FakeAudio(); }
};
globalThis.location = { origin: "https://beta.music.apple.com", href: "https://beta.music.apple.com/__unixnu" };
globalThis.MediaSource = FakeMediaSource;
globalThis.URL.createObjectURL = (ms) => {
  setTimeout(() => { ms.readyState = "open"; for (const fn of (ms._ls["sourceopen"] || [])) fn(); }, 5);
  return "blob:mock";
};
globalThis.URL.revokeObjectURL = () => {};
Object.defineProperty(globalThis, "navigator", {
  configurable: true,
  value: {
    async requestMediaKeySystemAccess(ks, cfgs) {
      events.push("eme:" + ks);
      return {
        async createMediaKeys() {
          return {
            async setServerCertificate(c) { events.push("cert:" + c.length); },
            createSession() {
              const listeners = [];
              return {
                addEventListener(k, fn) { if (k === "message") listeners.push(fn); },
                async generateRequest(t, pssh) {
                  events.push("genReq:" + t + ":" + pssh.length);
                  setTimeout(() => {
                    for (const fn of listeners) fn({ messageType: "license-request", message: new Uint8Array([1,2,3,4]).buffer });
                  }, 5);
                },
                async update(lic) { events.push("licUpdate:" + lic.length); },
                close() { events.push("session.close"); }
              };
            }
          };
        }
      };
    }
  }
});

// Build a valid unexpired JWT payload
const jwtHdr = Buffer.from(JSON.stringify({ alg: "ES256" })).toString("base64url");
const jwtPay = Buffer.from(JSON.stringify({ iss: "AMPWebPlay", exp: Math.floor(Date.now() / 1000) + 86400 })).toString("base64url");
const jwtSig = "aaaaaaaaaaaaaaaaaaaaaaaaaaaa";
const validJwt = `${jwtHdr}.${jwtPay}.${jwtSig}`;

globalThis.fetch = async (url, opts = {}) => {
  if (opts.signal && opts.signal.aborted) throw new Error("ABORTED");
  const u = String(url);
  if (u === "/") {
    return { ok: true, status: 200, async text() { return '<script src="/assets/index~abc.js"></script>'; } };
  }
  if (u.endsWith("index~abc.js")) {
    return { ok: true, status: 200, async text() { return `const token = "${validJwt}";`; } };
  }
  if (u.includes("webPlayback")) {
    await sleep(30);
    if (opts.signal && opts.signal.aborted) throw new Error("ABORTED");
    const req = JSON.parse(opts.body);
    return {
      ok: true,
      status: 200,
      async json() {
        return {
          songList: [{
            songId: req.salableAdamId,
            "widevine-cert-url": "https://mock.apple/cert",
            "hls-key-server-url": "https://mock.apple/license",
            assets: [
              { flavor: "32:ctrp64", URL: "https://mock.apple/low.m3u8" },
              { flavor: "28:ctrp256", URL: "https://mock.apple/high.m3u8", metadata: { duration: 8000 } }
            ]
          }]
        };
      }
    };
  }
  if (u.endsWith("high.m3u8")) {
    const kid16 = Buffer.alloc(16, 0x42).toString("base64");
    return {
      ok: true,
      status: 200,
      async text() {
        return [
          "#EXTM3U",
          '#EXT-X-KEY:METHOD=SAMPLE-AES,URI="skd://fairplay",KEYFORMAT="com.apple.streamingkeydelivery"',
          `#EXT-X-KEY:METHOD=SAMPLE-AES-CTR,URI="data:text/plain;base64,${kid16}",KEYFORMAT="urn:uuid:edef8ba9-79d6-4ace-a3c8-27dcd51d21ed"`,
          '#EXT-X-MAP:URI="audio.mp4",BYTERANGE="600@0"',
          "#EXTINF:4.0,",
          "#EXT-X-BYTERANGE:1000@600",
          "audio.mp4",
          "#EXTINF:4.0,",
          "#EXT-X-BYTERANGE:1200",
          "audio.mp4"
        ].join("\n");
      }
    };
  }
  if (u.includes("/cert")) {
    return { ok: true, status: 200, async arrayBuffer() { return new Uint8Array(64).fill(7).buffer; } };
  }
  if (u.includes("/license")) {
    const licB64 = Buffer.from([9, 8, 7, 6, 5]).toString("base64");
    return {
      ok: true,
      status: 200,
      async json() { return { "streaming-response": { "streaming-keys": [{ status: 0, license: licB64 }] } }; }
    };
  }
  if (u.endsWith("audio.mp4")) {
    const r = (opts.headers && opts.headers.Range) || "";
    events.push("range:" + r);
    return { ok: true, status: 206, async arrayBuffer() { return new Uint8Array(32).buffer; } };
  }
  throw new Error("unexpected url " + u);
};

globalThis.window = globalThis;
window.__UNIXNU_WATCHDOG_MS = 60000;
eval(playerJs);

(async () => {
  const u = window.__unixnu;
  // 1. Direct PSSH check: 16-byte KID -> 52-byte Widevine CENC PSSH box
  const kid = new Uint8Array(16).map((_, i) => i + 1);
  const built = u._buildPssh(kid);
  if (built.pssh.length !== 52 || built.pssh[3] !== 52 || built.pssh[36] !== 1 || built.pssh[51] !== 16) {
    throw new Error("bad PSSH box");
  }

  // 2. Rapid track switch + stop during load: track 1 aborted before playing, track 2 completes with deferred seek
  u.load("1111111111", 0, true, 1.0, 1);
  await sleep(10);
  u.load("2222222222", 0, true, 0.8, 2);
  u.seek(5.2); // jumps directly to segment #2 (4.0..8.0s)!
  await sleep(220);
  const st = u.state();
  const stopOk = u.stop();
  const stAfterStop = u.state();
  console.log(JSON.stringify({ st, stopOk, stAfterStop, jwtCached: storage.get("__unixnu_dev_jwt") === validJwt, events }));
  process.exit(0);
})().catch((e) => { console.error(e); process.exit(1); });
"""
        with tempfile.TemporaryDirectory() as td:
            js_file = Path(td) / "player.js"
            js_file.write_text(player_js, encoding="utf-8")
            out = subprocess.run([node, "-e", runner, str(js_file)], capture_output=True, text=True, timeout=15.0)
            self.assertEqual(out.returncode, 0, out.stderr)
            res = json.loads(out.stdout.strip().splitlines()[-1])
            self.assertTrue(res["jwtCached"], res)
            self.assertEqual(res["st"]["now_playing_id"], "2222222222", res)
            self.assertEqual(res["st"]["playback_state"], "playing", res)
            self.assertEqual(res["st"]["load"]["status"], "ok", res)
            self.assertTrue(res["stopOk"])
            self.assertEqual(res["stAfterStop"]["playback_state"], "stopped")
            self.assertIn("genReq:cenc:52", res["events"])
            self.assertIn("licUpdate:5", res["events"])
            # Seek(5.2) during load skipped segment 0 (bytes=600-1599) and jumped straight to segment 1 (bytes=1600-2799)!
            self.assertIn("range:bytes=0-599", res["events"])
            self.assertIn("range:bytes=1600-2799", res["events"])
            self.assertNotIn("range:bytes=600-1599", res["events"])

    def test_real_headless_chrome_fetch_injection_widevine_cdm_and_mse_fmp4_playback(self):
        chrome = Path(CHROME_BIN_DEFAULT)
        if not chrome.is_file():
            self.skipTest(f"Chrome not installed at {chrome}")

        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            subprocess.run([str(self.driver_bin), "gen_fmp4", str(base)], check=True, timeout=20.0)
            mp4_bytes = (base / "track.mp4").read_bytes()
            ranges = json.loads((base / "ranges.json").read_text(encoding="utf-8"))
            init_r = ranges[0]
            media_rs = ranges[1:]

            widevine_challenges: list[dict] = []
            srv_lock = threading.Lock()
            port_holder = [0]

            class MockAppleCDN(BaseHTTPRequestHandler):
                protocol_version = "HTTP/1.1"

                def log_message(self, *args):
                    return

                def _cors(self):
                    self.send_header("Access-Control-Allow-Origin", "*")
                    self.send_header("Access-Control-Allow-Headers", "*")
                    self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")

                def do_OPTIONS(self):  # noqa: N802
                    self.send_response(204)
                    self._cors()
                    self.send_header("Content-Length", "0")
                    self.end_headers()

                def do_POST(self):  # noqa: N802
                    ln = int(self.headers.get("Content-Length", "0"))
                    body = json.loads(self.rfile.read(ln).decode("utf-8"))
                    base_http = f"http://127.0.0.1:{port_holder[0]}"
                    if self.path == "/webPlayback":
                        song_id = body.get("salableAdamId", "0")
                        m3u8_name = "enc.m3u8" if song_id == "9900112233" else "clear.m3u8"
                        resp = {
                            "songList": [{
                                "songId": song_id,
                                "widevine-cert-url": f"{base_http}/widevineCert",
                                "hls-key-server-url": f"{base_http}/license",
                                "assets": [{
                                    "flavor": "28:ctrp256",
                                    "URL": f"{base_http}/{m3u8_name}",
                                    "metadata": {"duration": len(media_rs) * 1000},
                                }],
                            }]
                        }
                        raw = json.dumps(resp).encode("utf-8")
                        self.send_response(200)
                        self._cors()
                        self.send_header("Content-Type", "application/json")
                        self.send_header("Content-Length", str(len(raw)))
                        self.end_headers()
                        self.wfile.write(raw)
                        return
                    if self.path == "/license":
                        with srv_lock:
                            widevine_challenges.append(body)
                        raw = json.dumps({"status": 42}).encode("utf-8")
                        self.send_response(200)
                        self._cors()
                        self.send_header("Content-Type", "application/json")
                        self.send_header("Content-Length", str(len(raw)))
                        self.end_headers()
                        self.wfile.write(raw)
                        return
                    self.send_response(404)
                    self.end_headers()

                def do_GET(self):  # noqa: N802
                    parsed = urllib.parse.urlsplit(self.path)
                    if parsed.path in ("/clear.m3u8", "/enc.m3u8"):
                        lines = ["#EXTM3U", "#EXT-X-VERSION:7"]
                        if parsed.path == "/enc.m3u8":
                            kid_b64 = base64.b64encode(bytes(range(1, 17))).decode("ascii")
                            lines.append(
                                f'#EXT-X-KEY:METHOD=SAMPLE-AES-CTR,URI="data:text/plain;base64,{kid_b64}",'
                                'KEYFORMAT="urn:uuid:edef8ba9-79d6-4ace-a3c8-27dcd51d21ed"'
                            )
                        lines.append(f'#EXT-X-MAP:URI="track.mp4",BYTERANGE="{init_r["len"]}@{init_r["off"]}"')
                        for seg in media_rs:
                            lines.append("#EXTINF:1.00000,")
                            lines.append(f'#EXT-X-BYTERANGE:{seg["len"]}@{seg["off"]}')
                            lines.append("track.mp4")
                        lines.append("#EXT-X-ENDLIST")
                        raw = ("\n".join(lines) + "\n").encode("utf-8")
                        self.send_response(200)
                        self._cors()
                        self.send_header("Content-Type", "application/vnd.apple.mpegurl")
                        self.send_header("Content-Length", str(len(raw)))
                        self.end_headers()
                        self.wfile.write(raw)
                        return
                    if parsed.path == "/widevineCert":
                        # Empty 200 skips setServerCertificate so real Widevine CDM generates its signed challenge offline
                        self.send_response(200)
                        self._cors()
                        self.send_header("Content-Type", "application/octet-stream")
                        self.send_header("Content-Length", "0")
                        self.end_headers()
                        return
                    if parsed.path == "/track.mp4":
                        rng = self.headers.get("Range", "")
                        m = re.match(r"bytes=(\d+)-(\d+)", rng)
                        if m:
                            start, end = int(m.group(1)), min(len(mp4_bytes) - 1, int(m.group(2)))
                            chunk = mp4_bytes[start : end + 1]
                            self.send_response(206)
                            self._cors()
                            self.send_header("Content-Type", "audio/mp4")
                            self.send_header("Content-Range", f"bytes {start}-{end}/{len(mp4_bytes)}")
                            self.send_header("Content-Length", str(len(chunk)))
                            self.end_headers()
                            self.wfile.write(chunk)
                            return
                    self.send_response(404)
                    self.end_headers()

            httpd = ThreadingHTTPServer(("127.0.0.1", 0), MockAppleCDN)
            port_holder[0] = httpd.server_address[1]
            self.addCleanup(httpd.server_close)
            self.addCleanup(httpd.shutdown)
            threading.Thread(target=httpd.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True).start()

            bootstrap_js = json.dumps({
                "developerToken": "test_dev_jwt",
                "userToken": "test_user_media_token_12345",
                "webPlaybackUrl": f"http://127.0.0.1:{port_holder[0]}/webPlayback",
            })
            boot_expr = f"window.__UNIXNU_TEST_CFG = {bootstrap_js}; true;"

            local_player_url = f"http://127.0.0.1:{port_holder[0]}/__unixnu"
            out = subprocess.run(
                [str(self.driver_bin), "real_chrome_e2e", str(base / "state"), str(chrome), local_player_url, boot_expr],
                timeout=75.0,
                capture_output=True,
                text=True,
            )
            eme_log = (base / "state/eme.log").read_text(encoding="utf-8") if (base / "state/eme.log").is_file() else ""
            self.assertEqual(
                out.returncode, 0,
                f"stdout:\n{out.stdout}\nstderr:\n{out.stderr}\neme.log:\n{eme_log}",
            )
            self.assertIn("CHROME_PID=", out.stdout, out.stdout)
            self.assertIn("TEARDOWN_SEC=", out.stdout, out.stdout)

            with srv_lock:
                challenges = list(widevine_challenges)
            self.assertGreaterEqual(len(challenges), 1, "Expected real Chrome Widevine CdmServiceBroker challenge POST")
            ch = challenges[0]
            self.assertEqual(ch["key-system"], "com.widevine.alpha")
            self.assertEqual(ch["adamId"], "9900112233")
            self.assertEqual(ch["uri"], "data:;base64," + base64.b64encode(bytes(range(1, 17))).decode("ascii"))
            self.assertGreater(len(base64.b64decode(ch["challenge"])), 0)


if __name__ == "__main__":
    unittest.main()
