// SPDX-License-Identifier: BSD-2-Clause-Patent
// In-process Widevine L3 + W3C EME/MSE playback controller for MusicBridge.

#include "MusicEmeController.hpp"

#import <Foundation/Foundation.h>

#include <arpa/inet.h>
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <math.h>
#include <netinet/in.h>
#include <poll.h>
#include <pwd.h>
#include <signal.h>
#include <spawn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/sysctl.h>
#include <sys/time.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

#include <algorithm>
#include <cmath>

extern char **environ;

namespace unixnu::music {

namespace {

constexpr size_t kLogMaxBytes = 256 * 1024;
constexpr size_t kMaxHttpResponseBytes = 2 * 1024 * 1024;
constexpr size_t kMaxWsFrameBytes = 8 * 1024 * 1024;

constexpr const char *kEmePlayerHtml = R"HTML(<!doctype html>
<html><head><meta charset="utf-8"><title>UniXNU EME</title></head>
<body><audio id="a" preload="auto"></audio><script>
(() => {
  let audio = document.getElementById("a");
  let gen = 0;
  let lastPollMs = Date.now();
  let abortCtl = null;
  let pumpCtl = null;
  let keySession = null;
  let mediaSource = null;
  let sourceBuf = null;
  let loadedId = "";
  let trackDur = 0;
  let initSeg = null;
  let segments = [];
  let mimeType = 'audio/mp4;codecs="mp4a.40.2"';
  const want = { token: 0, id: "", play: false, pos: 0, vol: 1, stop: false };
  let loadState = { token: 0, id: "", status: "idle", error: "" };

  const clampVol = (v) => Math.max(0, Math.min(1, Number.isFinite(+v) ? +v : 1));
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const toB64 = (u8) => {
    let s = "";
    for (let i = 0; i < u8.length; i++) s += String.fromCharCode(u8[i]);
    return btoa(s);
  };
  const fromB64 = (b64) => {
    const bin = atob(String(b64).replace(/-/g, "+").replace(/_/g, "/"));
    const out = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  };

  function resetAudio(vol) {
    if (audio) {
      try { audio.pause(); } catch {}
      try { audio.removeAttribute("src"); audio.load(); } catch {}
      try { audio.remove(); } catch {}
    }
    audio = document.createElement("audio");
    audio.preload = "auto";
    audio.volume = clampVol(vol);
    document.body.appendChild(audio);
  }

  function getUserToken() {
    const cfg = window.__UNIXNU_TEST_CFG;
    if (cfg && Object.prototype.hasOwnProperty.call(cfg, "userToken")) {
      return String(cfg.userToken || "");
    }
    const parts = String(document.cookie || "").split(";");
    for (const raw of parts) {
      const eq = raw.indexOf("=");
      if (eq < 0) continue;
      const k = raw.slice(0, eq).trim();
      if (k === "media-user-token") {
        let v = raw.slice(eq + 1).trim();
        if (v.includes("%")) { try { v = decodeURIComponent(v); } catch {} }
        if (v.length > 8) return v;
      }
    }
    try {
      const direct = localStorage.getItem("music.ampwebplay.media-user-token");
      if (direct && direct.length > 8) return direct;
      for (let i = 0; i < localStorage.length; i++) {
        const k = localStorage.key(i) || "";
        if (k.endsWith("media-user-token") || k.endsWith(".mediaUserToken")) {
          const v = localStorage.getItem(k) || "";
          if (v.length > 8) return v;
        }
      }
    } catch {}
    return "";
  }

  function jwtValid(tok) {
    if (!tok || typeof tok !== "string") return false;
    const segs = tok.split(".");
    if (segs.length !== 3) return false;
    try {
      const payload = JSON.parse(new TextDecoder().decode(fromB64(segs[1])));
      return typeof payload.exp === "number" && payload.exp > (Date.now() / 1000 + 3600);
    } catch {
      return false;
    }
  }

  async function getDevToken(signal) {
    const cfg = window.__UNIXNU_TEST_CFG;
    if (cfg && cfg.developerToken) return String(cfg.developerToken);
    try {
      const cached = localStorage.getItem("__unixnu_dev_jwt");
      if (jwtValid(cached)) return cached;
    } catch {}
    const homeResp = await fetch("/", { signal, credentials: "omit" });
    if (!homeResp.ok) throw new Error("DEV_TOKEN_HOME_" + homeResp.status);
    const html = await homeResp.text();
    const scripts = [];
    const reScript = /<script[^>]+src="([^"]+\.js)"/gi;
    let m;
    while ((m = reScript.exec(html)) !== null) {
      if (m[1].includes("index") || scripts.length < 4) scripts.push(m[1]);
    }
    const reJwt = /eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}/g;
    for (const src of scripts) {
      const url = new URL(src, location.origin).href;
      const jsResp = await fetch(url, { signal, credentials: "omit" });
      if (!jsResp.ok) continue;
      const jsText = await jsResp.text();
      let jm;
      while ((jm = reJwt.exec(jsText)) !== null) {
        if (jwtValid(jm[0])) {
          try { localStorage.setItem("__unixnu_dev_jwt", jm[0]); } catch {}
          return jm[0];
        }
      }
    }
    throw new Error("DEV_TOKEN_NOT_FOUND");
  }

  function buildPssh(rawKey) {
    if (rawKey.length === 16) {
      const pssh = new Uint8Array(52);
      pssh.set([
        0,0,0,52, 112,115,115,104, 0,0,0,0,
        237,239,139,169,121,214,74,206,163,200,39,220,213,29,33,237,
        0,0,0,20, 8,1,18,16
      ], 0);
      pssh.set(rawKey, 36);
      return { pssh, initDataType: "cenc", licenseUri: "data:;base64," + toB64(rawKey) };
    }
    return { pssh: rawKey, initDataType: "cenc", licenseUri: null };
  }

  function parseM3u8(text, baseUrl) {
    const resolve = (u) => new URL(u, baseUrl).href;
    let init = null;
    let key = null;
    const segs = [];
    let pendingDur = 0;
    let pendingRange = null;
    let lastRangeEnd = 0;
    let curStart = 0;
    const lines = String(text || "").split(/\r?\n/);
    for (const rawLine of lines) {
      const line = rawLine.trim();
      if (!line) continue;
      if (line.startsWith("#EXT-X-MAP:")) {
        const um = /URI="([^"]+)"/.exec(line);
        const bm = /BYTERANGE="(\d+)(?:@(\d+))?"/.exec(line);
        if (um) {
          let range = null;
          if (bm) {
            const len = +bm[1];
            const off = bm[2] !== undefined ? +bm[2] : 0;
            range = `bytes=${off}-${off + len - 1}`;
          }
          init = { url: resolve(um[1]), range };
        }
      } else if (line.startsWith("#EXT-X-KEY:")) {
        if (/METHOD=NONE/i.test(line)) continue;
        const isWv = /edef8ba9-79d6-4ace-a3c8-27dcd51d21ed/i.test(line);
        if (key && !isWv) continue;
        const um = /URI="([^"]+)"/.exec(line);
        if (um && um[1].includes(",")) {
          const raw = fromB64(um[1].split(",").pop());
          const built = buildPssh(raw);
          key = {
            pssh: built.pssh,
            initDataType: built.initDataType,
            licenseUri: built.licenseUri || um[1]
          };
        }
      } else if (line.startsWith("#EXTINF:")) {
        const dm = /#EXTINF:([0-9.]+)/.exec(line);
        pendingDur = dm ? parseFloat(dm[1]) : 4.0;
      } else if (line.startsWith("#EXT-X-BYTERANGE:")) {
        const bm = /#EXT-X-BYTERANGE:(\d+)(?:@(\d+))?/.exec(line);
        if (bm) {
          const len = +bm[1];
          const off = bm[2] !== undefined ? +bm[2] : lastRangeEnd;
          lastRangeEnd = off + len;
          pendingRange = `bytes=${off}-${off + len - 1}`;
        }
      } else if (!line.startsWith("#")) {
        const dur = pendingDur > 0 ? pendingDur : 4.0;
        segs.push({ url: resolve(line), range: pendingRange, dur, start: curStart });
        curStart += dur;
        pendingDur = 0;
        pendingRange = null;
      }
    }
    return { init, key, segments: segs, totalDur: curStart, mime: 'audio/mp4;codecs="mp4a.40.2"' };
  }

  function bufferedAhead(el) {
    try {
      const t = el.currentTime || 0;
      const b = el.buffered;
      for (let i = 0; i < b.length; i++) {
        if (t + 0.25 >= b.start(i) && t <= b.end(i) + 0.25) return b.end(i) - t;
      }
    } catch {}
    return 0;
  }

  function isTimeBuffered(el, t) {
    try {
      const b = el.buffered;
      for (let i = 0; i < b.length; i++) {
        if (t >= b.start(i) && t + 0.2 < b.end(i)) return true;
      }
    } catch {}
    return false;
  }

  function appendBuf(sb, bytes, signal) {
    return new Promise((resolve, reject) => {
      if (signal.aborted) return reject(new Error("ABORTED"));
      const onAbort = () => { cleanup(); reject(new Error("ABORTED")); };
      const onEnd = () => { cleanup(); resolve(); };
      const onErr = () => { cleanup(); reject(new Error("SOURCEBUFFER_ERROR")); };
      const cleanup = () => {
        signal.removeEventListener("abort", onAbort);
        sb.removeEventListener("updateend", onEnd);
        sb.removeEventListener("error", onErr);
      };
      const startAppend = () => {
        if (signal.aborted) return onAbort();
        if (sb.updating) {
          sb.addEventListener("updateend", function waitIdle() {
            sb.removeEventListener("updateend", waitIdle);
            startAppend();
          });
          return;
        }
        signal.addEventListener("abort", onAbort, { once: true });
        sb.addEventListener("updateend", onEnd, { once: true });
        sb.addEventListener("error", onErr, { once: true });
        try { sb.appendBuffer(bytes); } catch (e) { cleanup(); reject(e); }
      };
      startAppend();
    });
  }

  async function fetchRange(url, range, signal) {
    const headers = range ? { Range: range } : {};
    const r = await fetch(url, { signal, headers, credentials: "omit" });
    if (!r.ok && r.status !== 206) throw new Error("SEGMENT_HTTP_" + r.status);
    return new Uint8Array(await r.arrayBuffer());
  }

  async function attachWidevine(el, keyInfo, songId, certUrl, keyServerUrl, devToken, userToken, signal) {
    const caps = [{ contentType: mimeType }];
    const access = await navigator.requestMediaKeySystemAccess("com.widevine.alpha", [
      { initDataTypes: ["cenc", "keyids"], audioCapabilities: caps, distinctiveIdentifier: "optional", persistentState: "required" },
      { initDataTypes: ["cenc", "keyids"], audioCapabilities: caps, distinctiveIdentifier: "optional", persistentState: "optional" }
    ]);
    const mk = await access.createMediaKeys();
    const sep = certUrl.includes("?") ? "&" : "?";
    const certResp = await fetch(certUrl + sep + "t=" + Date.now(), { signal, credentials: "omit" });
    if (!certResp.ok) throw new Error("WIDEVINE_CERT_" + certResp.status);
    const certBytes = new Uint8Array(await certResp.arrayBuffer());
    if (certBytes.length > 5 && certBytes[0] === 0x3c && certBytes[1] === 0x3f) {
      throw new Error("WIDEVINE_CERT_XML");
    }
    if (certBytes.length > 0) {
      await mk.setServerCertificate(certBytes);
    }
    await el.setMediaKeys(mk);
    const session = mk.createSession("temporary");
    keySession = session;
    let stkn = null;
    const licenseReady = new Promise((resolve, reject) => {
      session.addEventListener("message", async (ev) => {
        if (ev.messageType !== "license-request" && ev.messageType !== "license-renewal") return;
        try {
          const body = {
            challenge: toB64(new Uint8Array(ev.message)),
            uri: keyInfo.licenseUri,
            "key-system": "com.widevine.alpha",
            adamId: String(songId),
            isLibrary: false,
            "user-initiated": true
          };
          if (stkn) body.stkn = stkn;
          const lr = await fetch(keyServerUrl, {
            method: "POST",
            signal,
            credentials: "omit",
            headers: {
              Authorization: "Bearer " + devToken,
              "X-Apple-Music-User-Token": userToken,
              "X-Apple-Renewal": "true",
              Accept: "application/json",
              "Content-Type": "application/json"
            },
            body: JSON.stringify(body)
          });
          if (!lr.ok) throw new Error("MEDIA_LICENSE_HTTP_" + lr.status);
          const lj = await lr.json();
          const item = (lj["streaming-response"] && lj["streaming-response"]["streaming-keys"] && lj["streaming-response"]["streaming-keys"][0])
            || (lj["license-responses"] && lj["license-responses"][0])
            || lj;
          if (!item || (item.status !== undefined && item.status !== 0) || !item.license) {
            throw new Error("MEDIA_LICENSE_STATUS_" + (item && item.status !== undefined ? item.status : "missing"));
          }
          if (item.stkn) stkn = item.stkn;
          await session.update(fromB64(item.license));
          resolve();
        } catch (err) {
          reject(err);
        }
      });
    });
    await session.generateRequest(keyInfo.initDataType, keyInfo.pssh);
    await licenseReady;
  }

  async function runPump(myGen, startPos, isInitial) {
    if (pumpCtl) pumpCtl.abort();
    const ctl = new AbortController();
    pumpCtl = ctl;
    if (!segments.length || !sourceBuf) return;
    let idx = 0;
    for (let i = 0; i < segments.length; i++) {
      if (segments[i].start + segments[i].dur > startPos) { idx = i; break; }
      idx = i;
    }
    for (let i = idx; i < segments.length; i++) {
      if (myGen !== gen || ctl.signal.aborted || want.stop) return;
      while (!isInitial && bufferedAhead(audio) > 25.0) {
        await sleep(250);
        if (myGen !== gen || ctl.signal.aborted || want.stop) return;
      }
      const bytes = await fetchRange(segments[i].url, segments[i].range, ctl.signal);
      if (myGen !== gen || ctl.signal.aborted || want.stop) return;
      await appendBuf(sourceBuf, bytes, ctl.signal);
      if (isInitial && myGen === gen && !ctl.signal.aborted) {
        isInitial = false;
        loadedId = want.id;
        audio.volume = want.vol;
        if (want.pos > 0) { try { audio.currentTime = want.pos; } catch {} }
        loadState = { token: want.token, id: want.id, status: "ok", error: "" };
        if (want.stop) { stop(); return; }
        if (want.play) {
          audio.play().catch((e) => {
            if (myGen === gen && !want.stop) {
              loadState = { token: want.token, id: want.id, status: "error", error: "PLAY:" + String((e && e.message) || e) };
            }
          });
        }
      }
    }
    if (myGen === gen && !ctl.signal.aborted && !want.stop && mediaSource && mediaSource.readyState === "open") {
      while (sourceBuf && sourceBuf.updating) await sleep(20);
      try { if (mediaSource.readyState === "open") mediaSource.endOfStream(); } catch {}
    }
  }

  function pickAsset(assets) {
    if (!Array.isArray(assets) || !assets.length) return null;
    const ctrp = [];
    for (const a of assets) {
      if (!a || !a.URL) continue;
      const m = /ctrp(\d+)/i.exec(String(a.flavor || ""));
      if (m) ctrp.push({ br: +m[1], asset: a });
    }
    if (ctrp.length) {
      ctrp.sort((x, y) => y.br - x.br);
      return ctrp[0].asset;
    }
    return assets.find((a) => a && a.URL) || null;
  }

  function stop() {
    lastPollMs = Date.now();
    gen += 1;
    want.stop = true;
    want.play = false;
    want.id = "";
    loadedId = "";
    if (abortCtl) { abortCtl.abort(); abortCtl = null; }
    if (pumpCtl) { pumpCtl.abort(); pumpCtl = null; }
    if (keySession) { try { keySession.close(); } catch {} keySession = null; }
    mediaSource = null;
    sourceBuf = null;
    resetAudio(want.vol);
    loadState = { token: want.token, id: "", status: "idle", error: "" };
    return true;
  }

  function load(adamId, startSec, wantPlay, vol, token) {
    lastPollMs = Date.now();
    const userToken = getUserToken();
    if (!userToken) return { authorized: false, started: false, token };
    gen += 1;
    const myGen = gen;
    if (abortCtl) abortCtl.abort();
    if (pumpCtl) pumpCtl.abort();
    if (keySession) { try { keySession.close(); } catch {} keySession = null; }
    want.token = token;
    want.id = String(adamId);
    want.play = !!wantPlay;
    want.pos = Math.max(0, +startSec || 0);
    want.vol = clampVol(vol);
    want.stop = false;
    loadedId = "";
    trackDur = 0;
    segments = [];
    initSeg = null;
    sourceBuf = null;
    mediaSource = null;
    resetAudio(want.vol);
    loadState = { token, id: want.id, status: "pending", error: "" };

    abortCtl = new AbortController();
    const sig = abortCtl.signal;
    const el = audio;
    (async () => {
      try {
        const cfg = window.__UNIXNU_TEST_CFG || {};
        const devToken = await getDevToken(sig);
        if (myGen !== gen || want.stop) return;
        const wpUrl = cfg.webPlaybackUrl || "https://play.music.apple.com/WebObjects/MZPlay.woa/wa/webPlayback";
        const postWp = async (payload) => {
          const r = await fetch(wpUrl, {
            method: "POST",
            signal: sig,
            credentials: "omit",
            headers: {
              Authorization: "Bearer " + devToken,
              "X-Apple-Music-User-Token": userToken,
              Accept: "application/json",
              "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
          });
          if (!r.ok) throw new Error("WEBPLAYBACK_HTTP_" + r.status);
          return r.json();
        };
        let wp = await postWp(/^\d+$/.test(want.id) ? { salableAdamId: want.id } : { universalLibraryId: want.id });
        if ((!wp || !wp.songList || !wp.songList.length) && /^\d+$/.test(want.id)) {
          wp = await postWp({ subscriptionAdamId: want.id });
        }
        const song = wp && wp.songList && wp.songList[0];
        if (!song) throw new Error("WEBPLAYBACK_EMPTY:" + ((wp && wp.failureType) || "no_song"));
        const chosen = pickAsset(song.assets);
        if (!chosen || !chosen.URL) throw new Error("WEBPLAYBACK_NO_ASSET");
        const songId = String(song.songId || want.id);
        const certUrl = song["widevine-cert-url"] || "https://play.itunes.apple.com/WebObjects/MZPlay.woa/wa/widevineCert";
        const keyServerUrl = song["hls-key-server-url"] || "https://play.itunes.apple.com/WebObjects/MZPlay.woa/wa/acquireWebPlaybackLicense";
        const metaDur = (chosen.metadata && chosen.metadata.duration ? chosen.metadata.duration / 1000 : 0) || (+song.duration || 0);

        const m3u8Resp = await fetch(chosen.URL, { signal: sig, credentials: "omit" });
        if (!m3u8Resp.ok) throw new Error("M3U8_HTTP_" + m3u8Resp.status);
        const parsed = parseM3u8(await m3u8Resp.text(), chosen.URL);
        if (!parsed.segments.length) throw new Error("M3U8_NO_SEGMENTS");
        if (myGen !== gen || want.stop) return;
        initSeg = parsed.init;
        segments = parsed.segments;
        trackDur = parsed.totalDur > 0 ? parsed.totalDur : metaDur;
        mimeType = parsed.mime;

        const ms = new MediaSource();
        mediaSource = ms;
        const sourceOpen = new Promise((res) => ms.addEventListener("sourceopen", res, { once: true }));
        const objUrl = URL.createObjectURL(ms);
        el.src = objUrl;
        el.load();

        if (parsed.key) {
          await Promise.all([
            sourceOpen,
            attachWidevine(el, parsed.key, songId, certUrl, keyServerUrl, devToken, userToken, sig)
          ]);
        } else {
          await sourceOpen;
        }
        URL.revokeObjectURL(objUrl);
        if (myGen !== gen || want.stop) return;

        sourceBuf = ms.addSourceBuffer(mimeType);
        if (initSeg) {
          const initBytes = await fetchRange(initSeg.url, initSeg.range, sig);
          if (myGen !== gen || want.stop) return;
          await appendBuf(sourceBuf, initBytes, sig);
        }
        await runPump(myGen, want.pos, true);
      } catch (err) {
        if (myGen !== gen || want.stop || sig.aborted) return;
        loadedId = "";
        loadState = { token, id: want.id, status: "error", error: String((err && err.message) || err) };
      }
    })();
    return { authorized: true, started: true, token };
  }

  function play() {
    lastPollMs = Date.now();
    want.stop = false;
    want.play = true;
    if (loadedId && loadState.status === "ok" && audio) {
      audio.play().catch(() => {});
      return "played";
    }
    return "deferred";
  }

  function pause() {
    lastPollMs = Date.now();
    want.play = false;
    if (audio) { try { audio.pause(); } catch {} }
    return loadedId ? "paused" : "deferred";
  }

  function seek(sec) {
    lastPollMs = Date.now();
    const t = Math.max(0, +sec || 0);
    want.pos = t;
    if (!loadedId || loadState.status !== "ok" || !audio) return "deferred";
    const inBuf = isTimeBuffered(audio, t);
    try { audio.currentTime = t; } catch {}
    if (!inBuf && segments.length > 0 && mediaSource && mediaSource.readyState === "open" && sourceBuf) {
      runPump(gen, t, false).catch(() => {});
    }
    return "seeked";
  }

  function setVolume(v) {
    lastPollMs = Date.now();
    want.vol = clampVol(v);
    if (audio) audio.volume = want.vol;
    return true;
  }

  function state() {
    lastPollMs = Date.now();
    let ps = "none";
    if (want.stop) ps = "stopped";
    else if (loadState.status === "pending") ps = "loading";
    else if (loadedId && audio) {
      if (audio.ended) ps = "ended";
      else if (!audio.paused) ps = "playing";
      else ps = "paused";
    }
    const ct = (audio && Number.isFinite(audio.currentTime)) ? audio.currentTime : 0;
    const dur = (audio && Number.isFinite(audio.duration) && audio.duration > 0 && audio.duration < 1e6)
      ? audio.duration
      : trackDur;
    return {
      ready: true,
      authorized: Boolean(getUserToken()),
      playback_state: ps,
      current_time: ct,
      duration: dur || 0,
      volume: audio ? audio.volume : want.vol,
      now_playing_id: loadedId,
      sampled_at: Date.now() / 1000,
      load: loadState
    };
  }

  setInterval(() => {
    const limit = Number(window.__UNIXNU_WATCHDOG_MS) || 8000;
    if (limit > 0 && audio && !audio.paused && (Date.now() - lastPollMs) > limit) {
      try { audio.pause(); } catch {}
    }
  }, 1000);

  window.__unixnu = {
    ready: true,
    version: 1,
    state,
    load,
    play,
    pause,
    seek,
    setVolume,
    stop,
    _buildPssh: buildPssh,
    _parseM3u8: parseM3u8,
    _pickAsset: pickAsset
  };
})();
</script></body></html>
)HTML";

double monotonicSec() {
    struct timespec ts {};
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return static_cast<double>(ts.tv_sec) + static_cast<double>(ts.tv_nsec) * 1e-9;
}

double wallSec() {
    struct timespec ts {};
    clock_gettime(CLOCK_REALTIME, &ts);
    return static_cast<double>(ts.tv_sec) + static_cast<double>(ts.tv_nsec) * 1e-9;
}

std::string defaultHomeDir() {
    const char *home = getenv("HOME");
    if (home && home[0] != '\0') {
        return std::string(home);
    }
    struct passwd *pw = getpwuid(getuid());
    if (pw && pw->pw_dir && pw->pw_dir[0] != '\0') {
        return std::string(pw->pw_dir);
    }
    return "";
}

uint32_t rotl32(uint32_t x, unsigned n) {
    return (x << n) | (x >> (32 - n));
}

// RFC 3174 SHA-1 used strictly for RFC 6455 WebSocket handshake verification.
void sha1Digest(const uint8_t *data, size_t len, uint8_t out[20]) {
    uint32_t h0 = 0x67452301u;
    uint32_t h1 = 0xEFCDAB89u;
    uint32_t h2 = 0x98BADCFEu;
    uint32_t h3 = 0x10325476u;
    uint32_t h4 = 0xC3D2E1F0u;

    uint64_t bitLen = static_cast<uint64_t>(len) * 8u;
    size_t paddedLen = ((len + 9 + 63) / 64) * 64;
    std::vector<uint8_t> msg(paddedLen, 0);
    if (len > 0) {
        memcpy(msg.data(), data, len);
    }
    msg[len] = 0x80u;
    for (int i = 0; i < 8; ++i) {
        msg[paddedLen - 1 - i] = static_cast<uint8_t>((bitLen >> (i * 8)) & 0xFFu);
    }

    for (size_t off = 0; off < paddedLen; off += 64) {
        uint32_t w[80];
        for (int i = 0; i < 16; ++i) {
            size_t p = off + static_cast<size_t>(i) * 4;
            w[i] = (static_cast<uint32_t>(msg[p]) << 24) |
                   (static_cast<uint32_t>(msg[p + 1]) << 16) |
                   (static_cast<uint32_t>(msg[p + 2]) << 8) |
                   static_cast<uint32_t>(msg[p + 3]);
        }
        for (int i = 16; i < 80; ++i) {
            w[i] = rotl32(w[i - 3] ^ w[i - 8] ^ w[i - 14] ^ w[i - 16], 1);
        }
        uint32_t a = h0, b = h1, c = h2, d = h3, e = h4;
        for (int i = 0; i < 80; ++i) {
            uint32_t f = 0, k = 0;
            if (i < 20) {
                f = (b & c) | ((~b) & d);
                k = 0x5A827999u;
            } else if (i < 40) {
                f = b ^ c ^ d;
                k = 0x6ED9EBA1u;
            } else if (i < 60) {
                f = (b & c) | (b & d) | (c & d);
                k = 0x8F1BBCDCu;
            } else {
                f = b ^ c ^ d;
                k = 0xCA62C1D6u;
            }
            uint32_t temp = rotl32(a, 5) + f + e + k + w[i];
            e = d;
            d = c;
            c = rotl32(b, 30);
            b = a;
            a = temp;
        }
        h0 += a;
        h1 += b;
        h2 += c;
        h3 += d;
        h4 += e;
    }
    uint32_t hs[5] = {h0, h1, h2, h3, h4};
    for (int i = 0; i < 5; ++i) {
        out[i * 4 + 0] = static_cast<uint8_t>((hs[i] >> 24) & 0xFFu);
        out[i * 4 + 1] = static_cast<uint8_t>((hs[i] >> 16) & 0xFFu);
        out[i * 4 + 2] = static_cast<uint8_t>((hs[i] >> 8) & 0xFFu);
        out[i * 4 + 3] = static_cast<uint8_t>(hs[i] & 0xFFu);
    }
}

std::string base64Encode(const uint8_t *data, size_t len) {
    static constexpr char kTable[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    std::string out;
    out.reserve(((len + 2) / 3) * 4);
    for (size_t i = 0; i < len; i += 3) {
        uint32_t v = static_cast<uint32_t>(data[i]) << 16;
        if (i + 1 < len) v |= static_cast<uint32_t>(data[i + 1]) << 8;
        if (i + 2 < len) v |= static_cast<uint32_t>(data[i + 2]);
        out.push_back(kTable[(v >> 18) & 0x3Fu]);
        out.push_back(kTable[(v >> 12) & 0x3Fu]);
        out.push_back((i + 1 < len) ? kTable[(v >> 6) & 0x3Fu] : '=');
        out.push_back((i + 2 < len) ? kTable[v & 0x3Fu] : '=');
    }
    return out;
}

bool mkdirsRecursive(const std::string &dir, mode_t mode) {
    if (dir.empty()) {
        return false;
    }
    struct stat st {};
    if (stat(dir.c_str(), &st) == 0) {
        return S_ISDIR(st.st_mode);
    }
    size_t pos = 1;
    while (true) {
        pos = dir.find('/', pos);
        std::string sub = (pos == std::string::npos) ? dir : dir.substr(0, pos);
        if (!sub.empty() && mkdir(sub.c_str(), mode) != 0 && errno != EEXIST) {
            return false;
        }
        if (pos == std::string::npos) {
            break;
        }
        ++pos;
    }
    chmod(dir.c_str(), mode);
    return true;
}

bool copyRegularFile(const std::string &src, const std::string &dst) {
    struct stat st {};
    if (lstat(src.c_str(), &st) != 0 || !S_ISREG(st.st_mode)) {
        return false;
    }
    size_t slash = dst.rfind('/');
    if (slash != std::string::npos && !mkdirsRecursive(dst.substr(0, slash), 0700)) {
        return false;
    }
    int inFd = open(src.c_str(), O_RDONLY | O_CLOEXEC);
    if (inFd < 0) {
        return false;
    }
    std::string tmp = dst + ".tmp." + std::to_string(getpid());
    int outFd = open(tmp.c_str(), O_WRONLY | O_CREAT | O_TRUNC | O_CLOEXEC, 0600);
    if (outFd < 0) {
        close(inFd);
        return false;
    }
    fchmod(outFd, 0600);
    uint8_t buf[65536];
    bool ok = true;
    while (true) {
        ssize_t r = read(inFd, buf, sizeof(buf));
        if (r < 0) {
            if (errno == EINTR) continue;
            ok = false;
            break;
        }
        if (r == 0) break;
        ssize_t off = 0;
        while (off < r) {
            ssize_t w = write(outFd, buf + off, static_cast<size_t>(r - off));
            if (w < 0) {
                if (errno == EINTR) continue;
                ok = false;
                break;
            }
            off += w;
        }
        if (!ok) break;
    }
    close(inFd);
    close(outFd);
    if (!ok || rename(tmp.c_str(), dst.c_str()) != 0) {
        unlink(tmp.c_str());
        return false;
    }
    return true;
}

bool shouldSkipProfileEntry(const char *name) {
    if (!name || strcmp(name, ".") == 0 || strcmp(name, "..") == 0) {
        return true;
    }
    if (strcmp(name, "LOCK") == 0 || strncmp(name, "Singleton", 9) == 0) {
        return true;
    }
    size_t len = strlen(name);
    if (len >= 5 && strcmp(name + len - 5, ".lock") == 0) {
        return true;
    }
    return false;
}

bool copyDirFiltered(const std::string &srcDir, const std::string &dstDir) {
    struct stat st {};
    if (lstat(srcDir.c_str(), &st) != 0 || !S_ISDIR(st.st_mode)) {
        return false;
    }
    DIR *d = opendir(srcDir.c_str());
    if (!d) {
        return false;
    }
    mkdirsRecursive(dstDir, 0700);
    bool copiedAny = false;
    while (struct dirent *ent = readdir(d)) {
        if (shouldSkipProfileEntry(ent->d_name)) {
            continue;
        }
        std::string sPath = srcDir + "/" + ent->d_name;
        std::string dPath = dstDir + "/" + ent->d_name;
        struct stat est {};
        if (lstat(sPath.c_str(), &est) != 0) {
            continue;
        }
        if (S_ISDIR(est.st_mode)) {
            if (copyDirFiltered(sPath, dPath)) {
                copiedAny = true;
            }
        } else if (S_ISREG(est.st_mode)) {
            if (copyRegularFile(sPath, dPath)) {
                copiedAny = true;
            }
        }
    }
    closedir(d);
    return copiedAny;
}

bool writeSecretFile(const std::string &path, const std::string &content) {
    size_t slash = path.rfind('/');
    if (slash != std::string::npos && !mkdirsRecursive(path.substr(0, slash), 0700)) {
        return false;
    }
    std::string tmp = path + ".tmp." + std::to_string(getpid());
    int fd = open(tmp.c_str(), O_WRONLY | O_CREAT | O_TRUNC | O_CLOEXEC, 0600);
    if (fd < 0) {
        return false;
    }
    fchmod(fd, 0600);
    size_t off = 0;
    while (off < content.size()) {
        ssize_t w = write(fd, content.data() + off, content.size() - off);
        if (w < 0) {
            if (errno == EINTR) continue;
            close(fd);
            unlink(tmp.c_str());
            return false;
        }
        off += static_cast<size_t>(w);
    }
    close(fd);
    if (rename(tmp.c_str(), path.c_str()) != 0) {
        unlink(tmp.c_str());
        return false;
    }
    return true;
}

bool readSmallFile(const std::string &path, std::string &out) {
    int fd = open(path.c_str(), O_RDONLY | O_CLOEXEC);
    if (fd < 0) {
        return false;
    }
    char buf[512];
    ssize_t n = read(fd, buf, sizeof(buf) - 1);
    close(fd);
    if (n <= 0) {
        return false;
    }
    out.assign(buf, static_cast<size_t>(n));
    while (!out.empty() && (out.back() == '\n' || out.back() == '\r' || out.back() == ' ' || out.back() == '\t')) {
        out.pop_back();
    }
    return !out.empty();
}

// Allow-listed environment for Chrome: strips __CFBundleIdentifier, XPC_SERVICE_NAME, XPC_FLAGS, and DYLD_*
// so Chrome never inherits Music.app's LaunchServices / talagentd identity or DYLD_INSERT_LIBRARIES.
struct ChildEnv {
    std::vector<std::string> vars;
    std::vector<char *> ptrs;

    ChildEnv() {
        static constexpr const char *kAllow[] = {
            "HOME", "USER", "LOGNAME", "SHELL", "PATH", "TMPDIR",
            "LANG", "LC_ALL", "LC_CTYPE", "LC_MESSAGES", "__CF_USER_TEXT_ENCODING",
            "APPLE_MUSIC_WEB_URL",
        };
        bool hasPath = false;
        for (char **e = environ; e && *e; ++e) {
            const char *entry = *e;
            const char *eq = strchr(entry, '=');
            if (!eq) continue;
            size_t klen = static_cast<size_t>(eq - entry);
            bool keep = false;
            for (const char *k : kAllow) {
                if (strlen(k) == klen && strncmp(entry, k, klen) == 0) {
                    keep = true;
                    break;
                }
            }
            if (!keep) continue;
            if (klen == 4 && strncmp(entry, "PATH", 4) == 0) {
                hasPath = true;
            }
            vars.emplace_back(entry);
        }
        if (!hasPath) {
            vars.emplace_back("PATH=/usr/bin:/bin:/usr/sbin:/sbin");
        }
        for (std::string &s : vars) {
            ptrs.push_back(s.data());
        }
        ptrs.push_back(nullptr);
    }
};

pid_t spawnDetachedGroup(const std::vector<std::string> &args) {
    if (args.empty()) {
        return -1;
    }
    std::vector<char *> argv;
    argv.reserve(args.size() + 1);
    for (const std::string &a : args) {
        argv.push_back(const_cast<char *>(a.c_str()));
    }
    argv.push_back(nullptr);
    ChildEnv env;

    posix_spawn_file_actions_t actions;
    posix_spawn_file_actions_init(&actions);
    posix_spawn_file_actions_addopen(&actions, STDIN_FILENO, "/dev/null", O_RDONLY, 0);
    posix_spawn_file_actions_addopen(&actions, STDOUT_FILENO, "/dev/null", O_WRONLY, 0);
    posix_spawn_file_actions_addopen(&actions, STDERR_FILENO, "/dev/null", O_WRONLY, 0);

    posix_spawnattr_t attr;
    posix_spawnattr_init(&attr);
    posix_spawnattr_setflags(&attr, POSIX_SPAWN_SETSIGDEF | POSIX_SPAWN_SETPGROUP);
    posix_spawnattr_setpgroup(&attr, 0);

    pid_t pid = 0;
    int rc = posix_spawn(&pid, args[0].c_str(), &actions, &attr, argv.data(), env.ptrs.data());
    posix_spawnattr_destroy(&attr);
    posix_spawn_file_actions_destroy(&actions);
    return (rc == 0 && pid > 0) ? pid : -1;
}

int pickFreeLoopbackPort() {
    int fd = socket(AF_INET, SOCK_STREAM, 0);
    if (fd < 0) {
        return -1;
    }
    int flags = fcntl(fd, F_GETFD, 0);
    if (flags >= 0) {
        fcntl(fd, F_SETFD, flags | FD_CLOEXEC);
    }
    struct sockaddr_in addr {};
    addr.sin_family = AF_INET;
    addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    addr.sin_port = 0;
    if (bind(fd, reinterpret_cast<struct sockaddr *>(&addr), sizeof(addr)) != 0) {
        close(fd);
        return -1;
    }
    socklen_t len = sizeof(addr);
    int port = -1;
    if (getsockname(fd, reinterpret_cast<struct sockaddr *>(&addr), &len) == 0) {
        port = ntohs(addr.sin_port);
    }
    close(fd);
    return port;
}

bool parseLoopbackUrl(const std::string &url, int &outPort, std::string &outPath) {
    size_t schemeEnd = url.find("://");
    if (schemeEnd == std::string::npos) {
        return false;
    }
    size_t hostStart = schemeEnd + 3;
    size_t pathStart = url.find('/', hostStart);
    std::string hostPort = (pathStart == std::string::npos) ? url.substr(hostStart) : url.substr(hostStart, pathStart - hostStart);
    outPath = (pathStart == std::string::npos) ? "/" : url.substr(pathStart);
    size_t colon = hostPort.rfind(':');
    if (colon == std::string::npos) {
        return false;
    }
    std::string host = hostPort.substr(0, colon);
    if (host != "127.0.0.1" && host != "localhost") {
        return false;
    }
    int port = atoi(hostPort.substr(colon + 1).c_str());
    if (port <= 0 || port >= 65536) {
        return false;
    }
    outPort = port;
    return true;
}

int connectLoopbackNonBlocking(int port, double deadlineMono, const std::atomic<bool> &stopFlag) {
    int fd = socket(AF_INET, SOCK_STREAM, 0);
    if (fd < 0) {
        return -1;
    }
    int flags = fcntl(fd, F_GETFD, 0);
    if (flags >= 0) fcntl(fd, F_SETFD, flags | FD_CLOEXEC);
    int nb = fcntl(fd, F_GETFL, 0);
    if (nb >= 0) fcntl(fd, F_SETFL, nb | O_NONBLOCK);
    int one = 1;
    setsockopt(fd, SOL_SOCKET, SO_NOSIGPIPE, &one, sizeof(one));

    struct sockaddr_in addr {};
    addr.sin_family = AF_INET;
    addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    addr.sin_port = htons(static_cast<uint16_t>(port));

    int rc = connect(fd, reinterpret_cast<struct sockaddr *>(&addr), sizeof(addr));
    if (rc == 0) {
        return fd;
    }
    if (errno != EINPROGRESS) {
        close(fd);
        return -1;
    }
    while (!stopFlag.load(std::memory_order_acquire)) {
        double rem = deadlineMono - monotonicSec();
        if (rem <= 0.0) {
            close(fd);
            return -1;
        }
        int waitMs = std::max(1, static_cast<int>(std::min(rem * 1000.0, 100.0)));
        struct pollfd pfd {fd, POLLOUT, 0};
        int pr = poll(&pfd, 1, waitMs);
        if (pr < 0) {
            if (errno == EINTR) continue;
            close(fd);
            return -1;
        }
        if (pr == 0) continue;
        int soErr = 0;
        socklen_t slen = sizeof(soErr);
        if (getsockopt(fd, SOL_SOCKET, SO_ERROR, &soErr, &slen) == 0 && soErr == 0) {
            return fd;
        }
        close(fd);
        return -1;
    }
    close(fd);
    return -1;
}

bool sendAllNonBlocking(int fd, const uint8_t *data, size_t len, double deadlineMono, const std::atomic<bool> &stopFlag) {
    size_t sent = 0;
    while (sent < len) {
        if (stopFlag.load(std::memory_order_acquire)) return false;
        ssize_t n = send(fd, data + sent, len - sent, 0);
        if (n > 0) {
            sent += static_cast<size_t>(n);
            continue;
        }
        if (n < 0 && errno == EINTR) continue;
        if (n < 0 && (errno == EAGAIN || errno == EWOULDBLOCK)) {
            double rem = deadlineMono - monotonicSec();
            if (rem <= 0.0) return false;
            int waitMs = std::max(1, static_cast<int>(std::min(rem * 1000.0, 100.0)));
            struct pollfd pfd {fd, POLLOUT, 0};
            int pr = poll(&pfd, 1, waitMs);
            if (pr < 0 && errno != EINTR) return false;
            continue;
        }
        return false;
    }
    return true;
}

bool httpLoopbackRequest(const char *method, const std::string &url, double timeoutSec,
                         const std::atomic<bool> &stopFlag, std::string &bodyOut) {
    int port = 0;
    std::string path;
    if (!parseLoopbackUrl(url, port, path)) {
        return false;
    }
    double deadline = monotonicSec() + timeoutSec;
    int fd = connectLoopbackNonBlocking(port, deadline, stopFlag);
    if (fd < 0) {
        return false;
    }
    std::string req = std::string(method) + " " + path + " HTTP/1.1\r\nHost: 127.0.0.1:" + std::to_string(port) +
                      "\r\nConnection: close\r\n\r\n";
    if (!sendAllNonBlocking(fd, reinterpret_cast<const uint8_t *>(req.data()), req.size(), deadline, stopFlag)) {
        close(fd);
        return false;
    }
    std::string raw;
    size_t headerEnd = std::string::npos;
    ssize_t expectedBodyLen = -1;
    uint8_t buf[4096];
    while (raw.size() < kMaxHttpResponseBytes && !stopFlag.load(std::memory_order_acquire)) {
        ssize_t n = recv(fd, buf, sizeof(buf), 0);
        if (n > 0) {
            raw.append(reinterpret_cast<const char *>(buf), static_cast<size_t>(n));
            if (headerEnd == std::string::npos) {
                headerEnd = raw.find("\r\n\r\n");
                if (headerEnd != std::string::npos) {
                    std::string hdrs = raw.substr(0, headerEnd);
                    for (char &ch : hdrs) {
                        if (ch >= 'A' && ch <= 'Z') ch = static_cast<char>(ch - 'A' + 'a');
                    }
                    size_t clPos = hdrs.find("\r\ncontent-length:");
                    if (clPos != std::string::npos) {
                        const char *valStart = hdrs.c_str() + clPos + strlen("\r\ncontent-length:");
                        while (*valStart == ' ' || *valStart == '\t') ++valStart;
                        expectedBodyLen = atoll(valStart);
                    }
                }
            }
            if (headerEnd != std::string::npos && expectedBodyLen >= 0 &&
                raw.size() >= headerEnd + 4 + static_cast<size_t>(expectedBodyLen)) {
                break;
            }
            continue;
        }
        if (n == 0) break;
        if (errno == EINTR) continue;
        if (errno == EAGAIN || errno == EWOULDBLOCK) {
            double rem = deadline - monotonicSec();
            if (rem <= 0.0) {
                break;
            }
            int waitMs = std::max(1, static_cast<int>(std::min(rem * 1000.0, 100.0)));
            struct pollfd pfd {fd, POLLIN, 0};
            int pr = poll(&pfd, 1, waitMs);
            if (pr < 0 && errno != EINTR) break;
            continue;
        }
        break;
    }
    close(fd);
    size_t sep = raw.find("\r\n\r\n");
    if (sep == std::string::npos) {
        return false;
    }
    std::string status = raw.substr(0, raw.find("\r\n"));
    bool is200 = (status.find(" 200 ") != std::string::npos) ||
                 (status.size() >= 4 && status.compare(status.size() - 4, 4, " 200") == 0);
    if (!is200) {
        return false;
    }
    bodyOut = (expectedBodyLen >= 0 && raw.size() >= sep + 4 + static_cast<size_t>(expectedBodyLen))
                  ? raw.substr(sep + 4, static_cast<size_t>(expectedBodyLen))
                  : raw.substr(sep + 4);
    return true;
}

bool isDigitsOnly(const std::string &s) {
    if (s.empty()) return false;
    for (unsigned char c : s) {
        if (c < '0' || c > '9') return false;
    }
    return true;
}

const char *opName(EmeCommandOp op) {
    switch (op) {
        case EmeCommandOp::Warmup: return "warmup";
        case EmeCommandOp::LoadPlay: return "load_play";
        case EmeCommandOp::Play: return "play";
        case EmeCommandOp::Pause: return "pause";
        case EmeCommandOp::Seek: return "seek";
        case EmeCommandOp::Volume: return "volume";
        case EmeCommandOp::Stop: return "stop";
    }
    return "unknown";
}

} // namespace

const char *embeddedEmePlayerHtml() noexcept {
    return kEmePlayerHtml;
}

bool seedProfileFromWebApp(const std::string &profileDir, const std::string &webappDir) {
    struct stat st {};
    if (stat((profileDir + "/Default/Cookies").c_str(), &st) == 0 ||
        stat((profileDir + "/Default/Network/Cookies").c_str(), &st) == 0 ||
        stat((profileDir + "/.seeded").c_str(), &st) == 0) {
        return false;
    }
    if (stat(webappDir.c_str(), &st) != 0 || !S_ISDIR(st.st_mode)) {
        return false;
    }
    bool copiedAny = false;
    static constexpr const char *kFiles[] = {
        "Local State",
        "Default/Cookies",
        "Default/Cookies-journal",
        "Default/Network/Cookies",
        "Default/Network/Cookies-journal",
        "Default/Preferences",
    };
    for (const char *rel : kFiles) {
        if (copyRegularFile(webappDir + "/" + rel, profileDir + "/" + rel)) {
            copiedAny = true;
        }
    }
    static constexpr const char *kDirs[] = {
        "Default/Local Storage",
        "Default/IndexedDB",
        "Default/Session Storage",
    };
    for (const char *rel : kDirs) {
        if (copyDirFiltered(webappDir + "/" + rel, profileDir + "/" + rel)) {
            copiedAny = true;
        }
    }
    if (copiedAny) {
        writeSecretFile(profileDir + "/.seeded", "1\n");
    }
    return copiedAny;
}

std::string readPidCmdline(pid_t pid) {
    if (pid <= 1) {
        return "";
    }
    int mib[3] = {CTL_KERN, KERN_PROCARGS2, static_cast<int>(pid)};
    size_t size = 0;
    if (sysctl(mib, 3, nullptr, &size, nullptr, 0) != 0 || size <= sizeof(int)) {
        return "";
    }
    size = std::min<size_t>(size + 256, 256 * 1024);
    std::vector<char> buf(size, 0);
    if (sysctl(mib, 3, buf.data(), &size, nullptr, 0) != 0 || size <= sizeof(int)) {
        return "";
    }
    int argc = 0;
    memcpy(&argc, buf.data(), sizeof(int));
    if (argc <= 0 || argc > 4096) {
        return "";
    }
    size_t pos = sizeof(int);
    // Skip exec_path and padding NULs before argv[0].
    while (pos < size && buf[pos] != '\0') ++pos;
    while (pos < size && buf[pos] == '\0') ++pos;
    std::string out;
    for (int i = 0; i < argc && pos < size; ++i) {
        size_t start = pos;
        while (pos < size && buf[pos] != '\0') ++pos;
        if (!out.empty()) out.push_back(' ');
        out.append(buf.data() + start, pos - start);
        if (pos < size) ++pos;
    }
    return out;
}

std::vector<std::string> buildConsolidatedChromeArgs(const std::string &chromeBin, const std::string &profileDir,
                                                     int port, bool loginWindow, const std::string &loginUrl) {
    std::vector<std::string> args = {
        chromeBin,
        "--user-data-dir=" + profileDir,
        "--remote-debugging-port=" + std::to_string(port),
        "--no-first-run",
        "--no-default-browser-check",
        "--autoplay-policy=no-user-gesture-required",
        "--disable-extensions",
        "--disable-component-extensions-with-background-pages",
        "--disable-sync",
        "--disable-background-networking",
    };
    if (loginWindow) {
        args.push_back("--disable-features=HardwareMediaKeyHandling,MediaSessionService");
        args.push_back("--ignore-gpu-blocklist");
        args.push_back("--use-angle=metal");
        args.push_back("--window-size=1120,760");
        args.push_back("--app=" + loginUrl);
    } else {
        // Consolidated headless CDM host: --app=about:blank skips Omnibox WebUI and Apple's SPA;
        // do NOT pass --disable-component-update or Chrome will skip registering bundled WidevineCdm!
        args.push_back("--headless=new");
        args.push_back("--app=about:blank");
        args.push_back("--window-size=320,160");
        args.push_back("--in-process-gpu");
        args.push_back("--disable-gpu-compositing");
        args.push_back("--renderer-process-limit=1");
        args.push_back("--disable-site-isolation-trials");
        args.push_back("--disable-background-timer-throttling");
        args.push_back("--disable-backgrounding-occluded-windows");
        args.push_back("--disable-renderer-backgrounding");
        args.push_back("--blink-settings=imagesEnabled=false");
        args.push_back("--disable-features=HardwareMediaKeyHandling,MediaSessionService,AudioServiceOutOfProcess,"
                       "StorageServiceOutOfProcess,MacWebContentsOcclusionChecker,WebContentsOcclusionCheckerMac,"
                       "NotifyCompositorOfWindowOcclusionOnMacOs,OptimizationHints,Translate,MediaRouter");
        args.push_back("--enable-features=NetworkServiceInProcess2");
        args.push_back("about:blank");
    }
    return args;
}

class MusicEmeController::CdpSocket {
public:
    CdpSocket(std::atomic<int> &activeFdSlot, const std::atomic<bool> &stopFlag, std::string playerUrl)
        : activeFdSlot_(activeFdSlot),
          stopFlag_(stopFlag),
          playerUrl_(std::move(playerUrl)),
          encodedPlayerHtml_(base64Encode(reinterpret_cast<const uint8_t *>(kEmePlayerHtml), strlen(kEmePlayerHtml))) {}

    ~CdpSocket() { closeSocket(); }

    bool connectWs(const std::string &wsUrl, double timeoutSec, std::string &errOut) {
        int port = 0;
        std::string path;
        if (!parseLoopbackUrl(wsUrl, port, path)) {
            errOut = "invalid websocket URL: " + wsUrl;
            return false;
        }
        double deadline = monotonicSec() + timeoutSec;
        int fd = connectLoopbackNonBlocking(port, deadline, stopFlag_);
        if (fd < 0) {
            errOut = "connect failed";
            return false;
        }
        fd_ = fd;
        activeFdSlot_.store(fd_, std::memory_order_release);

        uint8_t nonce[16];
        arc4random_buf(nonce, sizeof(nonce));
        std::string key = base64Encode(nonce, sizeof(nonce));
        std::string acceptInput = key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11";
        uint8_t sha[20];
        sha1Digest(reinterpret_cast<const uint8_t *>(acceptInput.data()), acceptInput.size(), sha);
        std::string expectedAccept = base64Encode(sha, sizeof(sha));

        std::string req = "GET " + path + " HTTP/1.1\r\n"
                          "Host: 127.0.0.1:" + std::to_string(port) + "\r\n"
                          "Upgrade: websocket\r\n"
                          "Connection: Upgrade\r\n"
                          "Sec-WebSocket-Key: " + key + "\r\n"
                          "Sec-WebSocket-Version: 13\r\n\r\n";
        if (!sendAllNonBlocking(fd_, reinterpret_cast<const uint8_t *>(req.data()), req.size(), deadline, stopFlag_)) {
            errOut = "handshake write failed";
            closeSocket();
            return false;
        }

        std::string hdrBuf;
        while (hdrBuf.find("\r\n\r\n") == std::string::npos) {
            if (hdrBuf.size() > 16384 || stopFlag_.load(std::memory_order_acquire)) {
                errOut = "handshake header overflow or aborted";
                closeSocket();
                return false;
            }
            uint8_t ch[512];
            ssize_t n = recvSome(ch, sizeof(ch), deadline);
            if (n <= 0) {
                errOut = "handshake EOF/timeout";
                closeSocket();
                return false;
            }
            hdrBuf.append(reinterpret_cast<const char *>(ch), static_cast<size_t>(n));
        }
        size_t hdrEnd = hdrBuf.find("\r\n\r\n");
        rxBuffer_.assign(hdrBuf.begin() + static_cast<std::ptrdiff_t>(hdrEnd + 4), hdrBuf.end());
        std::string headers = hdrBuf.substr(0, hdrEnd);
        std::string firstLine = headers.substr(0, headers.find("\r\n"));
        bool is101 = (firstLine.find(" 101 ") != std::string::npos) ||
                     (firstLine.size() >= 4 && firstLine.compare(firstLine.size() - 4, 4, " 101") == 0);
        if (!is101 || headers.find(expectedAccept) == std::string::npos) {
            errOut = "websocket upgrade rejected";
            closeSocket();
            return false;
        }
        return true;
    }

    void closeSocket() noexcept {
        activeFdSlot_.store(-1, std::memory_order_release);
        if (fd_ >= 0) {
            close(fd_);
            fd_ = -1;
        }
    }

    bool call(NSString *method, NSDictionary *params, double timeoutSec, NSDictionary * __strong *outResult,
              std::string &errOut, bool *outTimedOut = nullptr) {
        if (outTimedOut) *outTimedOut = false;
        if (fd_ < 0) {
            errOut = "socket closed";
            return false;
        }
        @autoreleasepool {
            int msgId = ++nextId_;
            NSDictionary *reqDict = @{
                @"id": @(msgId),
                @"method": method,
                @"params": params ?: @{},
            };
            NSData *jsonData = [NSJSONSerialization dataWithJSONObject:reqDict options:0 error:nil];
            if (!jsonData) {
                errOut = "JSON serialize failed";
                return false;
            }
            double deadline = monotonicSec() + timeoutSec;
            if (!sendFrame(0x1, static_cast<const uint8_t *>(jsonData.bytes), jsonData.length, deadline)) {
                errOut = "send frame failed";
                closeSocket();
                return false;
            }
            while (!stopFlag_.load(std::memory_order_acquire)) {
                uint8_t opcode = 0;
                std::vector<uint8_t> payload;
                bool timedOut = false;
                if (!recvMessage(opcode, payload, deadline, timedOut)) {
                    if (outTimedOut) *outTimedOut = timedOut;
                    errOut = timedOut ? "CDP timeout" : "CDP socket closed";
                    closeSocket();
                    return false;
                }
                if (opcode != 0x1) {
                    continue;
                }
                NSData *rxData = [NSData dataWithBytesNoCopy:payload.data() length:payload.size() freeWhenDone:NO];
                id obj = [NSJSONSerialization JSONObjectWithData:rxData options:0 error:nil];
                if (![obj isKindOfClass:[NSDictionary class]]) {
                    continue;
                }
                NSDictionary *msg = static_cast<NSDictionary *>(obj);
                NSString *evtMethod = [msg[@"method"] isKindOfClass:[NSString class]] ? msg[@"method"] : nil;
                if (evtMethod && [evtMethod isEqualToString:@"Fetch.requestPaused"]) {
                    handleFetchPaused(msg[@"params"], deadline);
                    continue;
                }
                NSNumber *idNum = [msg[@"id"] isKindOfClass:[NSNumber class]] ? msg[@"id"] : nil;
                if (!idNum || idNum.intValue != msgId) {
                    continue;
                }
                if ([msg[@"error"] isKindOfClass:[NSDictionary class]]) {
                    NSString *em = [msg[@"error"][@"message"] isKindOfClass:[NSString class]]
                                       ? msg[@"error"][@"message"]
                                       : @"CDP error";
                    errOut = em.UTF8String ? em.UTF8String : "CDP error";
                    return false;
                }
                if (outResult) {
                    *outResult = [msg[@"result"] isKindOfClass:[NSDictionary class]] ? msg[@"result"] : @{};
                }
                return true;
            }
            errOut = "aborted";
            closeSocket();
            return false;
        }
    }

    bool evaluate(const std::string &expression, bool awaitPromise, double timeoutSec, id __strong *outVal,
                  std::string &errOut, bool *outTimedOut = nullptr) {
        @autoreleasepool {
            NSString *exprStr = [NSString stringWithUTF8String:expression.c_str()];
            if (!exprStr) {
                errOut = "invalid UTF-8 expression";
                return false;
            }
            NSDictionary *result = nil;
            if (!call(@"Runtime.evaluate",
                      @{@"expression": exprStr, @"returnByValue": @YES, @"awaitPromise": @(awaitPromise ? YES : NO)},
                      timeoutSec, &result, errOut, outTimedOut)) {
                return false;
            }
            if (result[@"exceptionDetails"] != nil) {
                NSString *text = [result[@"exceptionDetails"][@"text"] isKindOfClass:[NSString class]]
                                     ? result[@"exceptionDetails"][@"text"]
                                     : @"JS exception";
                errOut = text.UTF8String ? text.UTF8String : "JS exception";
                return false;
            }
            NSDictionary *inner = [result[@"result"] isKindOfClass:[NSDictionary class]] ? result[@"result"] : nil;
            if (outVal) {
                id v = inner ? inner[@"value"] : nil;
                *outVal = (v == [NSNull null]) ? nil : v;
            }
            return true;
        }
    }

private:
    void handleFetchPaused(id rawParams, double deadline) {
        if (![rawParams isKindOfClass:[NSDictionary class]]) return;
        NSDictionary *params = static_cast<NSDictionary *>(rawParams);
        NSString *reqId = [params[@"requestId"] isKindOfClass:[NSString class]] ? params[@"requestId"] : nil;
        NSString *reqUrl = ([params[@"request"] isKindOfClass:[NSDictionary class]] &&
                            [params[@"request"][@"url"] isKindOfClass:[NSString class]])
                               ? params[@"request"][@"url"]
                               : @"";
        if (!reqId) return;
        const char *u = reqUrl.UTF8String ? reqUrl.UTF8String : "";
        NSDictionary *replyCmd = nil;
        if (strncmp(u, playerUrl_.c_str(), playerUrl_.size()) == 0) {
            NSString *b64Body = [NSString stringWithUTF8String:encodedPlayerHtml_.c_str()];
            replyCmd = @{
                @"id": @(++nextId_),
                @"method": @"Fetch.fulfillRequest",
                @"params": @{
                    @"requestId": reqId,
                    @"responseCode": @(200),
                    @"responseHeaders": @[
                        @{@"name": @"Content-Type", @"value": @"text/html; charset=utf-8"},
                        @{@"name": @"Cache-Control", @"value": @"no-store"},
                    ],
                    @"body": b64Body ?: @"",
                },
            };
        } else {
            replyCmd = @{
                @"id": @(++nextId_),
                @"method": @"Fetch.continueRequest",
                @"params": @{@"requestId": reqId},
            };
        }
        NSData *data = [NSJSONSerialization dataWithJSONObject:replyCmd options:0 error:nil];
        if (data) {
            (void)sendFrame(0x1, static_cast<const uint8_t *>(data.bytes), data.length, deadline);
        }
    }

    ssize_t recvSome(uint8_t *dst, size_t cap, double deadlineMono, bool *outTimedOut = nullptr) {
        while (!stopFlag_.load(std::memory_order_acquire)) {
            ssize_t n = recv(fd_, dst, cap, 0);
            if (n > 0) return n;
            if (n == 0) return 0;
            if (errno == EINTR) continue;
            if (errno == EAGAIN || errno == EWOULDBLOCK) {
                double rem = deadlineMono - monotonicSec();
                if (rem <= 0.0) {
                    if (outTimedOut) *outTimedOut = true;
                    return -1;
                }
                int waitMs = std::max(1, static_cast<int>(std::min(rem * 1000.0, 100.0)));
                struct pollfd pfd {fd_, POLLIN, 0};
                int pr = poll(&pfd, 1, waitMs);
                if (pr < 0 && errno != EINTR) return -1;
                continue;
            }
            return -1;
        }
        return -1;
    }

    bool recvExact(uint8_t *dst, size_t count, double deadlineMono, bool &timedOut) {
        size_t got = 0;
        if (!rxBuffer_.empty()) {
            size_t take = std::min(count, rxBuffer_.size());
            memcpy(dst, rxBuffer_.data(), take);
            rxBuffer_.erase(rxBuffer_.begin(), rxBuffer_.begin() + static_cast<std::ptrdiff_t>(take));
            got += take;
        }
        while (got < count) {
            ssize_t n = recvSome(dst + got, count - got, deadlineMono, &timedOut);
            if (n <= 0) return false;
            got += static_cast<size_t>(n);
        }
        return true;
    }

    bool sendFrame(uint8_t opcode, const uint8_t *payload, size_t len, double deadlineMono) {
        uint8_t mask[4];
        arc4random_buf(mask, sizeof(mask));
        std::vector<uint8_t> frame;
        frame.reserve(14 + len);
        frame.push_back(static_cast<uint8_t>(0x80u | (opcode & 0x0Fu)));
        if (len < 126) {
            frame.push_back(static_cast<uint8_t>(0x80u | len));
        } else if (len < 65536) {
            frame.push_back(static_cast<uint8_t>(0x80u | 126u));
            frame.push_back(static_cast<uint8_t>((len >> 8) & 0xFFu));
            frame.push_back(static_cast<uint8_t>(len & 0xFFu));
        } else {
            frame.push_back(static_cast<uint8_t>(0x80u | 127u));
            uint64_t l64 = len;
            for (int i = 7; i >= 0; --i) {
                frame.push_back(static_cast<uint8_t>((l64 >> (i * 8)) & 0xFFu));
            }
        }
        frame.insert(frame.end(), mask, mask + 4);
        size_t start = frame.size();
        frame.resize(start + len);
        for (size_t i = 0; i < len; ++i) {
            frame[start + i] = payload[i] ^ mask[i & 3u];
        }
        return sendAllNonBlocking(fd_, frame.data(), frame.size(), deadlineMono, stopFlag_);
    }

    bool recvMessage(uint8_t &outOpcode, std::vector<uint8_t> &outPayload, double deadlineMono, bool &timedOut) {
        outPayload.clear();
        uint8_t msgOp = 0;
        while (true) {
            uint8_t hdr[2];
            if (!recvExact(hdr, 2, deadlineMono, timedOut)) return false;
            bool fin = (hdr[0] & 0x80u) != 0;
            uint8_t op = hdr[0] & 0x0Fu;
            bool masked = (hdr[1] & 0x80u) != 0;
            uint64_t len = hdr[1] & 0x7Fu;
            if (len == 126) {
                uint8_t ext[2];
                if (!recvExact(ext, 2, deadlineMono, timedOut)) return false;
                len = (static_cast<uint64_t>(ext[0]) << 8) | ext[1];
            } else if (len == 127) {
                uint8_t ext[8];
                if (!recvExact(ext, 8, deadlineMono, timedOut)) return false;
                len = 0;
                for (int i = 0; i < 8; ++i) len = (len << 8) | ext[i];
            }
            if (len > kMaxWsFrameBytes || outPayload.size() + len > kMaxWsFrameBytes) {
                return false;
            }
            uint8_t mask[4] = {0, 0, 0, 0};
            if (masked && !recvExact(mask, 4, deadlineMono, timedOut)) return false;
            std::vector<uint8_t> chunk(static_cast<size_t>(len));
            if (len > 0 && !recvExact(chunk.data(), static_cast<size_t>(len), deadlineMono, timedOut)) {
                return false;
            }
            if (masked) {
                for (size_t i = 0; i < chunk.size(); ++i) chunk[i] ^= mask[i & 3u];
            }
            if (op == 0x9) {
                // Control frames may arrive mid-fragmentation; answer Ping immediately with Pong.
                if (!sendFrame(0xA, chunk.data(), chunk.size(), deadlineMono)) return false;
                continue;
            }
            if (op == 0xA) {
                continue;
            }
            if (op == 0x8) {
                return false;
            }
            if (op != 0x0) {
                msgOp = op;
            }
            outPayload.insert(outPayload.end(), chunk.begin(), chunk.end());
            if (fin) {
                outOpcode = msgOp;
                return true;
            }
        }
    }

    int fd_ = -1;
    int nextId_ = 0;
    std::atomic<int> &activeFdSlot_;
    const std::atomic<bool> &stopFlag_;
    std::string playerUrl_;
    std::string encodedPlayerHtml_;
    std::vector<uint8_t> rxBuffer_;
};

MusicEmeController::MusicEmeController(EmeConfig config) : config_(std::move(config)) {
    std::string home = defaultHomeDir();
    if (config_.stateDir.empty() && !home.empty()) {
        config_.stateDir = home + "/Library/Application Support/UniXNUMusicSidecar";
    }
    if (config_.webappDir.empty() && !home.empty()) {
        config_.webappDir = home + "/Library/Application Support/AppleMusicWebApp";
    }
    if (!config_.stateDir.empty()) {
        mkdirsRecursive(config_.stateDir, 0700);
        profileDir_ = config_.stateDir + "/chrome-profile";
        pidFilePath_ = config_.stateDir + "/chrome.pid";
    }
    if (!config_.externalCdpHttp.empty()) {
        cdpHttp_ = config_.externalCdpHttp;
    }
    double mono = monotonicSec();
    lastActivityMono_ = mono;
    desiredPosMono_ = mono;
    snapshot_.updatedAt = wallSec();
    worker_ = std::thread(&MusicEmeController::runLoop, this);
}

MusicEmeController::~MusicEmeController() {
    shutdown();
}

void MusicEmeController::setAppFinishedLaunching(bool launched) {
    bool prev = appFinishedLaunching_.exchange(launched, std::memory_order_acq_rel);
    if (launched && !prev) {
        cmdCv_.notify_all();
    }
}

void MusicEmeController::setEnsureChromeHookForTesting(std::function<void(bool)> hook) {
    std::lock_guard<std::mutex> lk(cmdMu_);
    ensureHook_ = std::move(hook);
}

bool MusicEmeController::submitCommand(const EmeCommand &cmd) {
    if (stopEvent_.load(std::memory_order_acquire)) {
        return false;
    }
    if (cmd.op == EmeCommandOp::LoadPlay && !isDigitsOnly(cmd.adamId)) {
        return false;
    }
    if (cmd.op == EmeCommandOp::Seek && (!std::isfinite(cmd.seekTime) || cmd.seekTime < 0.0 || cmd.seekTime > 86400.0)) {
        return false;
    }
    if (cmd.op == EmeCommandOp::Volume && (!std::isfinite(cmd.volume) || cmd.volume < 0.0 || cmd.volume > 1.0)) {
        return false;
    }
    {
        std::lock_guard<std::mutex> lk(cmdMu_);
        if (cmd.op == EmeCommandOp::Seek || cmd.op == EmeCommandOp::Volume) {
            cmdQueue_.erase(std::remove_if(cmdQueue_.begin(), cmdQueue_.end(),
                                           [&](const EmeCommand &c) { return c.op == cmd.op; }),
                            cmdQueue_.end());
        } else if (cmd.op == EmeCommandOp::Stop) {
            cmdQueue_.erase(std::remove_if(cmdQueue_.begin(), cmdQueue_.end(),
                                           [](const EmeCommand &c) {
                                               return c.op == EmeCommandOp::LoadPlay || c.op == EmeCommandOp::Seek ||
                                                      c.op == EmeCommandOp::Play || c.op == EmeCommandOp::Pause ||
                                                      c.op == EmeCommandOp::Stop;
                                           }),
                            cmdQueue_.end());
        } else if (cmd.op == EmeCommandOp::LoadPlay) {
            cmdQueue_.erase(std::remove_if(cmdQueue_.begin(), cmdQueue_.end(),
                                           [](const EmeCommand &c) {
                                               return c.op == EmeCommandOp::LoadPlay || c.op == EmeCommandOp::Seek ||
                                                      c.op == EmeCommandOp::Play || c.op == EmeCommandOp::Pause;
                                           }),
                            cmdQueue_.end());
        } else if (cmd.op == EmeCommandOp::Play || cmd.op == EmeCommandOp::Pause) {
            for (auto it = cmdQueue_.rbegin(); it != cmdQueue_.rend(); ++it) {
                if (it->op == EmeCommandOp::LoadPlay) {
                    it->play = (cmd.op == EmeCommandOp::Play);
                    cmdCv_.notify_one();
                    return true;
                }
            }
            cmdQueue_.erase(std::remove_if(cmdQueue_.begin(), cmdQueue_.end(),
                                           [](const EmeCommand &c) {
                                               return c.op == EmeCommandOp::Play || c.op == EmeCommandOp::Pause;
                                           }),
                            cmdQueue_.end());
        }
        cmdQueue_.push_back(cmd);
    }
    cmdCv_.notify_one();
    return true;
}

void MusicEmeController::loadPlay(const std::string &adamId, double startTimeSec, bool play, double volume) {
    EmeCommand c;
    c.op = EmeCommandOp::LoadPlay;
    c.adamId = adamId;
    c.startTime = std::max(0.0, startTimeSec);
    c.play = play;
    c.volume = std::max(0.0, std::min(1.0, volume));
    c.hasVolume = true;
    submitCommand(c);
}

void MusicEmeController::play() {
    EmeCommand c;
    c.op = EmeCommandOp::Play;
    submitCommand(c);
}

void MusicEmeController::pause() {
    EmeCommand c;
    c.op = EmeCommandOp::Pause;
    submitCommand(c);
}

void MusicEmeController::seek(double timeSec) {
    EmeCommand c;
    c.op = EmeCommandOp::Seek;
    c.seekTime = timeSec;
    submitCommand(c);
}

void MusicEmeController::setVolume(double volume) {
    EmeCommand c;
    c.op = EmeCommandOp::Volume;
    c.volume = volume;
    c.hasVolume = true;
    submitCommand(c);
}

void MusicEmeController::stop() {
    EmeCommand c;
    c.op = EmeCommandOp::Stop;
    submitCommand(c);
}

void MusicEmeController::warmup() {
    EmeCommand c;
    c.op = EmeCommandOp::Warmup;
    submitCommand(c);
}

EmeStateSnapshot MusicEmeController::getState() const {
    std::lock_guard<std::mutex> lk(stateMu_);
    return snapshot_;
}

double MusicEmeController::estimateDesiredPosForTesting() const {
    std::lock_guard<std::mutex> lk(stateMu_);
    return estimateDesiredPosLocked(monotonicSec());
}

double MusicEmeController::estimateDesiredPosLocked(double nowMono) const {
    if (desiredPlay_) {
        return desiredPos_ + std::max(0.0, nowMono - desiredPosMono_);
    }
    return desiredPos_;
}

void MusicEmeController::setDesiredPosLocked(double pos, bool play, double nowMono) {
    desiredPos_ = std::max(0.0, pos);
    desiredPosMono_ = nowMono;
    desiredPlay_ = play;
}

void MusicEmeController::shutdownSyncForTermination() noexcept {
    stopEvent_.store(true, std::memory_order_release);
    int fd = activeWsFd_.exchange(-1, std::memory_order_acq_rel);
    if (fd >= 0) {
        ::shutdown(fd, SHUT_RDWR);
    }
    pid_t pid = activeChromePid_.exchange(0, std::memory_order_acq_rel);
    if (pid > 1) {
        kill(-pid, SIGTERM);
        kill(pid, SIGTERM);
        int status = 0;
        bool reaped = false;
        for (int i = 0; i < 16; ++i) {
            pid_t w = waitpid(pid, &status, WNOHANG);
            if (w == pid || (w < 0 && errno == ECHILD)) {
                reaped = true;
                break;
            }
            usleep(5000);
        }
        if (!reaped) {
            kill(-pid, SIGKILL);
            kill(pid, SIGKILL);
            (void)waitpid(pid, &status, WNOHANG);
        }
        if (!pidFilePath_.empty()) {
            unlink(pidFilePath_.c_str());
        }
    }
}

void MusicEmeController::shutdown() {
    if (!stopEvent_.load(std::memory_order_acquire)) {
        // Best-effort fast stop (< 200 ms) if a live CDP session is currently open before closing socket.
        stop();
        double waitEnd = monotonicSec() + 0.18;
        while (monotonicSec() < waitEnd) {
            std::lock_guard<std::mutex> lk(cmdMu_);
            if (cmdQueue_.empty()) break;
            usleep(10000);
        }
        usleep(20000);
    }
    shutdownSyncForTermination();
    cmdCv_.notify_all();
    if (worker_.joinable() && worker_.get_id() != std::this_thread::get_id()) {
        worker_.join();
    }
}

void MusicEmeController::logLine(const std::string &msg) {
    if (config_.stateDir.empty()) {
        return;
    }
    time_t now = time(nullptr);
    struct tm tmBuf {};
    localtime_r(&now, &tmBuf);
    char ts[32];
    strftime(ts, sizeof(ts), "%Y-%m-%d %H:%M:%S", &tmBuf);
    std::string line = std::string(ts) + " " + msg + "\n";

    std::lock_guard<std::mutex> lk(logMu_);
    std::string path = config_.stateDir + "/eme.log";
    struct stat st {};
    if (stat(path.c_str(), &st) == 0 && static_cast<size_t>(st.st_size) > kLogMaxBytes) {
        std::string rot = config_.stateDir + "/eme.log.1";
        rename(path.c_str(), rot.c_str());
    }
    int fd = open(path.c_str(), O_WRONLY | O_CREAT | O_APPEND | O_CLOEXEC, 0600);
    if (fd >= 0) {
        (void)write(fd, line.data(), line.size());
        close(fd);
    }
}

void MusicEmeController::setError(const std::string &msg) {
    logLine("error: " + msg);
    double now = wallSec();
    std::lock_guard<std::mutex> lk(stateMu_);
    snapshot_.error = msg;
    snapshot_.lastError = msg;
    snapshot_.lastErrorAt = now;
    snapshot_.updatedAt = now;
}

bool MusicEmeController::loadPending() const {
    return loadToken_ > 0 && !lastLoadAdamId_.empty() && loadReported_.empty() &&
           (monotonicSec() - lastLoadMono_) < config_.loadPendingLimitSec;
}

bool MusicEmeController::needsReplay() const {
    std::lock_guard<std::mutex> lk(stateMu_);
    return !desiredAdamId_.empty() && lastLoadAdamId_ != desiredAdamId_;
}

void MusicEmeController::noteSessionLost() {
    relaunchAfterMono_ = monotonicSec() + launchBackoff_;
    launchBackoff_ = std::min(config_.launchBackoffMaxSec, std::max(config_.launchBackoffMinSec, launchBackoff_ * 2.0));
}

void MusicEmeController::noteLaunchFailure() {
    launchBackoff_ = std::min(config_.launchBackoffMaxSec, std::max(config_.launchBackoffMinSec, launchBackoff_ * 2.0));
    relaunchAfterMono_ = monotonicSec() + launchBackoff_;
    logLine("chrome launch failed; next attempt in " + std::to_string(static_cast<int>(llround(launchBackoff_))) + "s");
}

void MusicEmeController::dropWs(const std::string &reason) {
    if (ws_) {
        ws_->closeSocket();
        ws_.reset();
        logLine("devtools socket dropped: " + reason);
    }
    std::lock_guard<std::mutex> lk(stateMu_);
    snapshot_.chromeReady = false;
    snapshot_.updatedAt = wallSec();
}

bool MusicEmeController::procExited() {
    if (!config_.externalCdpHttp.empty()) {
        return false;
    }
    pid_t pid = activeChromePid_.load(std::memory_order_acquire);
    if (pid <= 1) {
        return true;
    }
    int status = 0;
    pid_t w = waitpid(pid, &status, WNOHANG);
    if (w == pid || (w < 0 && errno == ECHILD)) {
        activeChromePid_.compare_exchange_strong(pid, 0, std::memory_order_acq_rel);
        return true;
    }
    return false;
}

bool MusicEmeController::sessionAlive() {
    if (!sessionOpen_) {
        return false;
    }
    if (!config_.externalCdpHttp.empty()) {
        return true;
    }
    return !procExited();
}

void MusicEmeController::reapStaleProfileChrome() {
    if (profileDir_.empty()) {
        return;
    }
    std::vector<pid_t> candidates;
    std::string pidText;
    if (!pidFilePath_.empty() && readSmallFile(pidFilePath_, pidText) && isDigitsOnly(pidText)) {
        candidates.push_back(static_cast<pid_t>(atol(pidText.c_str())));
    }
    std::string lockLink = profileDir_ + "/SingletonLock";
    char linkBuf[512];
    ssize_t linkLen = readlink(lockLink.c_str(), linkBuf, sizeof(linkBuf) - 1);
    if (linkLen > 0) {
        linkBuf[linkLen] = '\0';
        const char *dash = strrchr(linkBuf, '-');
        if (dash && isDigitsOnly(dash + 1)) {
            candidates.push_back(static_cast<pid_t>(atol(dash + 1)));
        }
    }
    for (pid_t pid : candidates) {
        if (pid <= 1 || pid == getpid()) continue;
        std::string cmdline = readPidCmdline(pid);
        if (cmdline.find("Chrome") == std::string::npos || cmdline.find(profileDir_) == std::string::npos) {
            continue;
        }
        kill(-pid, SIGTERM);
        kill(pid, SIGTERM);
        double deadline = monotonicSec() + 1.5;
        while (monotonicSec() < deadline) {
            if (kill(pid, 0) != 0) break;
            usleep(40000);
        }
        if (kill(pid, 0) == 0) {
            kill(-pid, SIGKILL);
            kill(pid, SIGKILL);
        }
    }
}

void MusicEmeController::teardownChrome(const std::string &reason, bool gracefulClose) {
    pid_t curPid = activeChromePid_.load(std::memory_order_acquire);
    if (sessionOpen_ || ws_ || curPid > 1) {
        logLine("teardown chrome: " + (reason.empty() ? std::string("requested") : reason));
    }
    sessionOpen_ = false;
    pollFailures_ = 0;
    if (ws_) {
        if (gracefulClose && config_.externalCdpHttp.empty() && !stopEvent_.load(std::memory_order_acquire)) {
            std::string ignoredErr;
            NSDictionary *ignoredRes = nil;
            (void)ws_->call(@"Browser.close", @{}, 1.2, &ignoredRes, ignoredErr);
        }
        ws_->closeSocket();
        ws_.reset();
    }
    pid_t pid = activeChromePid_.exchange(0, std::memory_order_acq_rel);
    if (pid > 1) {
        if (gracefulClose) {
            // Give Browser.close up to 1.0 s to flush Cookies/LocalStorage cleanly before SIGTERM.
            int status = 0;
            double graceEnd = monotonicSec() + 1.0;
            while (monotonicSec() < graceEnd) {
                pid_t w = waitpid(pid, &status, WNOHANG);
                if (w == pid || (w < 0 && errno == ECHILD)) {
                    pid = 0;
                    break;
                }
                usleep(40000);
            }
        }
        if (pid > 1) {
            kill(-pid, SIGTERM);
            kill(pid, SIGTERM);
            int status = 0;
            double deadline = monotonicSec() + 2.5;
            bool reaped = false;
            while (monotonicSec() < deadline) {
                pid_t w = waitpid(pid, &status, WNOHANG);
                if (w == pid || (w < 0 && errno == ECHILD)) {
                    reaped = true;
                    break;
                }
                usleep(30000);
            }
            if (!reaped) {
                kill(-pid, SIGKILL);
                kill(pid, SIGKILL);
                (void)waitpid(pid, &status, WNOHANG);
            }
        }
    }
    if (!pidFilePath_.empty()) {
        unlink(pidFilePath_.c_str());
    }
    if (config_.externalCdpHttp.empty()) {
        cdpHttp_.clear();
    }
    loginMode_ = false;
    ++loadToken_;
    loadReported_.clear();
    lastLoadAdamId_.clear();
    lastLoadMono_ = 0.0;
    {
        std::lock_guard<std::mutex> lk(stateMu_);
        snapshot_.chromeReady = false;
        snapshot_.loginWindowOpen = false;
        snapshot_.nowPlayingId.clear();
        snapshot_.playbackState = "none";
        snapshot_.updatedAt = wallSec();
    }
}

bool MusicEmeController::attachWs(double timeoutSec) {
    if (cdpHttp_.empty()) {
        return false;
    }
    std::string wsUrl;
    double deadline = monotonicSec() + timeoutSec;
    bool triedCreatePage = false;
    while (monotonicSec() < deadline && !stopEvent_.load(std::memory_order_acquire)) {
        if (procExited()) {
            return false;
        }
        std::string jsonBody;
        if (httpLoopbackRequest("GET", cdpHttp_ + "/json", 1.0, stopEvent_, jsonBody)) {
            @autoreleasepool {
                NSData *data = [NSData dataWithBytes:jsonBody.data() length:jsonBody.size()];
                id arr = [NSJSONSerialization JSONObjectWithData:data options:0 error:nil];
                if ([arr isKindOfClass:[NSArray class]]) {
                    NSString *bestWs = nil;
                    for (id item in static_cast<NSArray *>(arr)) {
                        if (![item isKindOfClass:[NSDictionary class]]) continue;
                        NSDictionary *d = static_cast<NSDictionary *>(item);
                        NSString *type = [d[@"type"] isKindOfClass:[NSString class]] ? d[@"type"] : @"";
                        NSString *ws = [d[@"webSocketDebuggerUrl"] isKindOfClass:[NSString class]]
                                           ? d[@"webSocketDebuggerUrl"]
                                           : nil;
                        NSString *url = [d[@"url"] isKindOfClass:[NSString class]] ? d[@"url"] : @"";
                        if (![type isEqualToString:@"page"] || !ws || ws.length == 0) continue;
                        if (!bestWs) bestWs = ws;
                        if ([url containsString:@"music.apple.com"]) {
                            bestWs = ws;
                            break;
                        }
                    }
                    if (bestWs) {
                        wsUrl = bestWs.UTF8String ? bestWs.UTF8String : "";
                        break;
                    }
                    if (!triedCreatePage) {
                        triedCreatePage = true;
                        std::string ignored;
                        (void)httpLoopbackRequest("PUT", cdpHttp_ + "/json/new?about:blank", 1.5, stopEvent_, ignored);
                    }
                }
            }
        }
        usleep(120000);
    }
    if (wsUrl.empty()) {
        return false;
    }
    auto sock = std::make_unique<CdpSocket>(activeWsFd_, stopEvent_, config_.playerUrl);
    std::string err;
    if (!sock->connectWs(wsUrl, 5.0, err)) {
        logLine("devtools attach failed: " + err);
        return false;
    }
    ws_ = std::move(sock);
    return true;
}

bool MusicEmeController::preparePlayerPage(double timeoutSec) {
    if (!ws_) return false;
    @autoreleasepool {
        std::string err;
        NSDictionary *res = nil;
        NSString *pattern = [NSString stringWithFormat:@"%s*", config_.playerUrl.c_str()];
        if (!ws_->call(@"Fetch.enable",
                       @{@"patterns": @[@{@"urlPattern": pattern, @"requestStage": @"Request"}]},
                       4.0, &res, err)) {
            logLine("Fetch.enable failed: " + err);
            return false;
        }
        id alreadyReady = nil;
        if (ws_->evaluate("Boolean(window.__unixnu && window.__unixnu.ready)", false, 2.0, &alreadyReady, err) &&
            [alreadyReady respondsToSelector:@selector(boolValue)] && [alreadyReady boolValue]) {
            return true;
        }
        NSString *navUrl = [NSString stringWithUTF8String:config_.playerUrl.c_str()];
        if (!ws_->call(@"Page.navigate", @{@"url": navUrl ?: @""}, std::min(6.0, timeoutSec), &res, err)) {
            logLine("Page.navigate failed: " + err);
            return false;
        }
        double deadline = monotonicSec() + timeoutSec;
        while (monotonicSec() < deadline && !stopEvent_.load(std::memory_order_acquire)) {
            if (procExited()) return false;
            id readyVal = nil;
            if (ws_->evaluate("Boolean(window.__unixnu && window.__unixnu.ready)", false, 2.5, &readyVal, err) &&
                [readyVal respondsToSelector:@selector(boolValue)] && [readyVal boolValue]) {
                const char *bootEnv = getenv("UNIXNU_MUSIC_TEST_BOOTSTRAP_JS");
                std::string bootJs = !config_.testBootstrapJs.empty()
                                         ? config_.testBootstrapJs
                                         : ((bootEnv && bootEnv[0] != '\0') ? std::string(bootEnv) : std::string());
                if (!bootJs.empty()) {
                    id ignored = nil;
                    (void)ws_->evaluate(bootJs, true, 4.0, &ignored, err);
                }
                return true;
            }
            usleep(80000);
        }
        return false;
    }
}

bool MusicEmeController::waitLoginPageReady(double timeoutSec) {
    if (!ws_) return false;
    double deadline = monotonicSec() + timeoutSec;
    while (monotonicSec() < deadline && !stopEvent_.load(std::memory_order_acquire)) {
        if (procExited()) return false;
        @autoreleasepool {
            id hrefVal = nil;
            std::string err;
            if (ws_->evaluate("String(location.href || '')", false, 3.0, &hrefVal, err) &&
                [hrefVal isKindOfClass:[NSString class]] &&
                [static_cast<NSString *>(hrefVal) containsString:@"music.apple.com"]) {
                return true;
            }
        }
        usleep(200000);
    }
    return false;
}

bool MusicEmeController::ensureChrome(bool loginWindow) {
    {
        std::function<void(bool)> hookCopy;
        {
            std::lock_guard<std::mutex> lk(cmdMu_);
            hookCopy = ensureHook_;
        }
        if (hookCopy) {
            hookCopy(loginWindow);
        }
    }
    std::string reason;
    if (sessionAlive()) {
        if (loginMode_ == loginWindow || !config_.externalCdpHttp.empty()) {
            if (ws_) {
                return true;
            }
            if (attachWs(5.0)) {
                bool ready = loginMode_ ? waitLoginPageReady(5.0) : preparePlayerPage(5.0);
                if (ready) {
                    logLine("reattached devtools socket");
                    pollFailures_ = 0;
                    std::lock_guard<std::mutex> lk(stateMu_);
                    snapshot_.chromeReady = true;
                    snapshot_.error.clear();
                    snapshot_.updatedAt = wallSec();
                    return true;
                }
            }
            reason = "page unreachable after the devtools socket was lost";
            noteSessionLost();
        } else {
            reason = "switching window mode";
        }
    } else if (sessionOpen_) {
        reason = "chrome exited";
        noteSessionLost();
    }
    bool graceful = loginMode_ && !loginWindow;
    teardownChrome(reason, graceful);

    if (config_.externalCdpHttp.empty() && !appFinishedLaunching_.load(std::memory_order_acquire)) {
        // P11 invariant: never spawn a child process from Music.app before NSApplicationDidFinishLaunchingNotification,
        // otherwise Chrome can claim Music's pending ASN during talagentd login window restoration.
        deferredUntilLaunch_ = true;
        return false;
    }
    deferredUntilLaunch_ = false;

    double nowMono = monotonicSec();
    if (nowMono < relaunchAfterMono_) {
        std::string msg = "chrome launch backing off for " +
                          std::to_string(static_cast<int>(llround(relaunchAfterMono_ - nowMono))) + "s after a failure";
        logLine(msg);
        std::lock_guard<std::mutex> lk(stateMu_);
        snapshot_.error = msg;
        snapshot_.updatedAt = wallSec();
        return false;
    }

    if (config_.externalCdpHttp.empty()) {
        if (access(config_.chromeBin.c_str(), X_OK) != 0) {
            std::lock_guard<std::mutex> lk(stateMu_);
            snapshot_.error = "Chrome not installed at " + config_.chromeBin;
            snapshot_.updatedAt = wallSec();
            return false;
        }
        seedProfileFromWebApp(profileDir_, config_.webappDir);
        mkdirsRecursive(profileDir_, 0700);
        reapStaleProfileChrome();
        for (const char *lkName : {"SingletonLock", "SingletonCookie", "SingletonSocket"}) {
            unlink((profileDir_ + "/" + lkName).c_str());
        }
        int port = pickFreeLoopbackPort();
        if (port <= 0) {
            setError("Failed to allocate loopback CDP port");
            noteLaunchFailure();
            return false;
        }
        std::vector<std::string> args =
            buildConsolidatedChromeArgs(config_.chromeBin, profileDir_, port, loginWindow, config_.loginUrl);
        pid_t pid = spawnDetachedGroup(args);
        if (pid <= 0) {
            setError("Failed to spawn Chrome");
            noteLaunchFailure();
            return false;
        }
        activeChromePid_.store(pid, std::memory_order_release);
        if (!pidFilePath_.empty()) {
            writeSecretFile(pidFilePath_, std::to_string(pid) + "\n");
        }
        cdpHttp_ = "http://127.0.0.1:" + std::to_string(port);
        loginMode_ = loginWindow;
        {
            std::lock_guard<std::mutex> lk(stateMu_);
            snapshot_.chromeLaunches += 1;
            snapshot_.updatedAt = wallSec();
        }
        logLine("launched chrome pid " + std::to_string(pid) + (loginWindow ? " (login window)" : " (headless eme)"));
    }

    if (!attachWs(config_.attachTimeoutSec)) {
        setError("Failed to attach to Chrome CDP target");
        teardownChrome("no devtools target", false);
        noteLaunchFailure();
        return false;
    }
    sessionOpen_ = true;
    pollFailures_ = 0;

    bool pageOk = loginMode_ ? waitLoginPageReady(config_.pageReadyTimeoutSec)
                             : preparePlayerPage(config_.pageReadyTimeoutSec);
    if (!pageOk) {
        setError("Timed out preparing EME player page");
        teardownChrome("player page never became ready", false);
        noteLaunchFailure();
        return false;
    }
    pollOnce();
    {
        std::lock_guard<std::mutex> lk(stateMu_);
        snapshot_.chromeReady = true;
        snapshot_.loginWindowOpen = loginMode_;
        snapshot_.error.clear();
        snapshot_.updatedAt = wallSec();
    }
    return true;
}

std::vector<std::string> MusicEmeController::newerSupersedingOps(EmeCommandOp op) const {
    std::lock_guard<std::mutex> lk(cmdMu_);
    std::vector<std::string> out;
    if (cmdQueue_.empty()) {
        return out;
    }
    bool hit = false;
    for (const EmeCommand &c : cmdQueue_) {
        out.emplace_back(opName(c.op));
        if (op == EmeCommandOp::Volume) {
            if (c.op == EmeCommandOp::Stop || c.op == EmeCommandOp::Volume) hit = true;
        } else if (op == EmeCommandOp::Pause) {
            if (c.op == EmeCommandOp::Stop || c.op == EmeCommandOp::Play || c.op == EmeCommandOp::LoadPlay) hit = true;
        } else if (op == EmeCommandOp::Seek) {
            if (c.op == EmeCommandOp::Stop || c.op == EmeCommandOp::LoadPlay || c.op == EmeCommandOp::Seek) hit = true;
        } else {
            if (c.op == EmeCommandOp::Stop || c.op == EmeCommandOp::Pause || c.op == EmeCommandOp::LoadPlay ||
                c.op == EmeCommandOp::Seek) {
                hit = true;
            }
        }
    }
    if (!hit) {
        out.clear();
    }
    return out;
}

void MusicEmeController::execLoadPlay(const std::string &adamId, double startTime, bool play, double volume) {
    if (!ws_ || loginMode_) {
        return;
    }
    ++loadToken_;
    int token = loadToken_;
    char jsBuf[256];
    snprintf(jsBuf, sizeof(jsBuf), "window.__unixnu.load(\"%s\", %.4f, %s, %.4f, %d)",
             adamId.c_str(), std::max(0.0, startTime), play ? "true" : "false",
             std::max(0.0, std::min(1.0, volume)), token);

    @autoreleasepool {
        id val = nil;
        std::string err;
        if (!ws_->evaluate(jsBuf, false, config_.cmdEvalTimeoutSec, &val, err)) {
            dropWs("load_play failed: " + err);
            return;
        }
        if ([val isKindOfClass:[NSDictionary class]]) {
            NSDictionary *res = static_cast<NSDictionary *>(val);
            if ([res[@"authorized"] respondsToSelector:@selector(boolValue)] && ![res[@"authorized"] boolValue]) {
                {
                    std::lock_guard<std::mutex> lk(stateMu_);
                    desiredPos_ = std::max(0.0, startTime);
                    desiredPosMono_ = monotonicSec();
                    snapshot_.authorized = false;
                    snapshot_.playbackState = "none";
                    snapshot_.updatedAt = wallSec();
                }
                if (!loginMode_ && config_.externalCdpHttp.empty()) {
                    logLine("EME player is not authorized; opening login window");
                    (void)ensureChrome(true);
                }
                return;
            }
            if ([res[@"started"] respondsToSelector:@selector(boolValue)] && [res[@"started"] boolValue]) {
                lastLoadAdamId_ = adamId;
                lastLoadStart_ = startTime;
                lastLoadMono_ = monotonicSec();
                loadReported_.clear();
                char logBuf[160];
                snprintf(logBuf, sizeof(logBuf), "load started %s at %.1fs play=%s",
                         adamId.c_str(), startTime, play ? "true" : "false");
                logLine(logBuf);
            }
        }
    }
}

void MusicEmeController::pageTransport(const char *op, double arg) {
    if (!ws_ || loginMode_) {
        return;
    }
    char jsBuf[128];
    if (strcmp(op, "seek") == 0) {
        snprintf(jsBuf, sizeof(jsBuf), "window.__unixnu.seek(%.4f)", std::max(0.0, arg));
    } else if (strcmp(op, "volume") == 0) {
        snprintf(jsBuf, sizeof(jsBuf), "window.__unixnu.setVolume(%.4f)", std::max(0.0, std::min(1.0, arg)));
    } else if (strcmp(op, "play") == 0) {
        snprintf(jsBuf, sizeof(jsBuf), "window.__unixnu.play()");
    } else {
        snprintf(jsBuf, sizeof(jsBuf), "window.__unixnu.pause()");
    }
    @autoreleasepool {
        id ignored = nil;
        std::string err;
        if (!ws_->evaluate(jsBuf, false, config_.cmdEvalTimeoutSec, &ignored, err)) {
            dropWs(std::string(op) + " failed: " + err);
        }
    }
}

void MusicEmeController::replayDesired(const std::string &why) {
    std::string adamId;
    bool wantPlay = false;
    double vol = 1.0;
    double pos = 0.0;
    {
        std::lock_guard<std::mutex> lk(stateMu_);
        double nowMono = monotonicSec();
        pos = estimateDesiredPosLocked(nowMono);
        if (desiredDuration_ > 0.0 && pos >= desiredDuration_ - 0.5) {
            char buf[160];
            snprintf(buf, sizeof(buf), "wanted track %s already ended at %.1fs; not replaying (%s)",
                     desiredAdamId_.c_str(), pos, why.c_str());
            setDesiredPosLocked(desiredDuration_, false, nowMono);
            logLine(buf);
            return;
        }
        adamId = desiredAdamId_;
        wantPlay = desiredPlay_;
        vol = desiredVolume_;
        snapshot_.adamId = adamId;
        snapshot_.playbackState = "loading";
        snapshot_.currentTime = pos;
        snapshot_.error.clear();
        snapshot_.updatedAt = wallSec();
    }
    char buf[160];
    snprintf(buf, sizeof(buf), "replay %s at %.1fs play=%s (%s)",
             adamId.c_str(), pos, wantPlay ? "true" : "false", why.c_str());
    logLine(buf);
    execLoadPlay(adamId, pos, wantPlay, vol);
}

void MusicEmeController::handleCommand(const EmeCommand &cmd) {
    double nowMono = monotonicSec();
    lastActivityMono_ = nowMono;
    if (cmd.op == EmeCommandOp::Play || cmd.op == EmeCommandOp::Pause || cmd.op == EmeCommandOp::Stop) {
        logLine(std::string("cmd ") + opName(cmd.op));
    } else if (cmd.op == EmeCommandOp::Seek) {
        char b[64];
        snprintf(b, sizeof(b), "cmd seek %.1f", cmd.seekTime);
        logLine(b);
    }
    if (cmd.op == EmeCommandOp::Warmup) {
        if (loginMode_ && sessionAlive()) {
            return;
        }
        (void)ensureChrome(false);
        return;
    }
    if (cmd.op == EmeCommandOp::Stop) {
        {
            std::lock_guard<std::mutex> lk(stateMu_);
            setDesiredPosLocked(0.0, false, nowMono);
            desiredAdamId_.clear();
        }
        lastLoadAdamId_.clear();
        lastLoadMono_ = 0.0;
        if (ws_ && !loginMode_) {
            @autoreleasepool {
                id ignored = nil;
                std::string err;
                bool timedOut = false;
                if (!ws_->evaluate("window.__unixnu.stop()", false, 4.0, &ignored, err, &timedOut)) {
                    if (timedOut) {
                        teardownChrome("stop timed out: " + err, false);
                        noteSessionLost();
                        return;
                    }
                    dropWs("stop failed: " + err);
                }
            }
        }
        std::lock_guard<std::mutex> lk(stateMu_);
        snapshot_.adamId.clear();
        snapshot_.nowPlayingId.clear();
        snapshot_.playbackState = "stopped";
        snapshot_.currentTime = 0.0;
        snapshot_.updatedAt = wallSec();
        return;
    }

    // Persist Music.app's desired state BEFORE ensureChrome so cold-start gating or relaunch replays it accurately.
    {
        std::lock_guard<std::mutex> lk(stateMu_);
        if (cmd.op == EmeCommandOp::LoadPlay) {
            bool samePending = (cmd.adamId == lastLoadAdamId_) && loadPending();
            bool newTrack = (cmd.adamId != desiredAdamId_);
            desiredAdamId_ = cmd.adamId;
            if (cmd.hasVolume) {
                desiredVolume_ = std::max(0.0, std::min(1.0, cmd.volume));
            }
            if (samePending) {
                pendingStartTime_ = estimateDesiredPosLocked(nowMono);
                setDesiredPosLocked(pendingStartTime_, cmd.play, nowMono);
            } else {
                if (newTrack) {
                    desiredDuration_ = 0.0;
                }
                pendingStartTime_ = std::max(0.0, cmd.startTime);
                setDesiredPosLocked(pendingStartTime_, cmd.play, nowMono);
            }
        } else if (cmd.op == EmeCommandOp::Play) {
            setDesiredPosLocked(estimateDesiredPosLocked(nowMono), true, nowMono);
        } else if (cmd.op == EmeCommandOp::Pause) {
            setDesiredPosLocked(estimateDesiredPosLocked(nowMono), false, nowMono);
        } else if (cmd.op == EmeCommandOp::Seek) {
            setDesiredPosLocked(std::max(0.0, cmd.seekTime), desiredPlay_, nowMono);
        } else if (cmd.op == EmeCommandOp::Volume) {
            desiredVolume_ = std::max(0.0, std::min(1.0, cmd.volume));
        }
    }

    bool wasReadyBeforeEnsure = sessionAlive() && (ws_ != nullptr) && !loginMode_;
    if (!ensureChrome(loginMode_)) {
        return;
    }
    if (stopEvent_.load(std::memory_order_acquire)) {
        return;
    }
    if (!wasReadyBeforeEnsure) {
        std::vector<std::string> newer = newerSupersedingOps(cmd.op);
        if (!newer.empty()) {
            std::string joined;
            for (size_t i = 0; i < newer.size(); ++i) {
                if (i > 0) joined.push_back(',');
                joined += newer[i];
            }
            logLine(std::string("skipping stale pre-boot ") + opName(cmd.op) + "; newer command(s) queued: " + joined);
            return;
        }
    }
    if (loginMode_) {
        return;
    }

    std::string adamId;
    bool wantPlay = false;
    double startSec = 0.0;
    double seekPos = 0.0;
    double vol = 1.0;
    {
        std::lock_guard<std::mutex> lk(stateMu_);
        adamId = desiredAdamId_;
        wantPlay = desiredPlay_;
        startSec = pendingStartTime_;
        seekPos = desiredPos_;
        vol = desiredVolume_;
    }

    if (cmd.op == EmeCommandOp::LoadPlay) {
        if (adamId == lastLoadAdamId_ &&
            (loadPending() || ((monotonicSec() - lastLoadMono_) < 1.5 && std::fabs(startSec - lastLoadStart_) < 1.0))) {
            pageTransport(wantPlay ? "play" : "pause");
            return;
        }
        {
            std::lock_guard<std::mutex> lk(stateMu_);
            snapshot_.adamId = adamId;
            snapshot_.playbackState = "loading";
            snapshot_.currentTime = startSec;
            snapshot_.error.clear();
            snapshot_.updatedAt = wallSec();
        }
        execLoadPlay(adamId, startSec, wantPlay, vol);
    } else if (cmd.op == EmeCommandOp::Play || cmd.op == EmeCommandOp::Seek) {
        if (needsReplay()) {
            replayDesired(std::string(opName(cmd.op)) + " without the track loaded");
        } else if (cmd.op == EmeCommandOp::Play) {
            pageTransport("play");
        } else {
            pageTransport("seek", seekPos);
        }
    } else if (cmd.op == EmeCommandOp::Pause) {
        pageTransport("pause");
    } else if (cmd.op == EmeCommandOp::Volume) {
        pageTransport("volume", vol);
    }
}

bool MusicEmeController::reconcilePageLoad(int pageToken, const std::string &pageId, const std::string &pageStatus) {
    if (loadToken_ == 0) {
        return true;
    }
    if (pageToken == loadToken_) {
        std::string wantedId;
        double pendingStart = 0.0;
        {
            std::lock_guard<std::mutex> lk(stateMu_);
            wantedId = desiredAdamId_;
            pendingStart = pendingStartTime_;
        }
        if (!pageId.empty() && pageId == wantedId && lastLoadAdamId_ != pageId &&
            (pageStatus == "pending" || pageStatus == "ok")) {
            logLine("adopting the load of " + pageId + " that the page started");
            lastLoadAdamId_ = pageId;
            lastLoadStart_ = pendingStart;
            lastLoadMono_ = monotonicSec();
            loadReported_.clear();
            return true;
        }
        if (pageStatus == "pending" && !lastLoadAdamId_.empty() && loadReported_.empty() && lastLoadMono_ > 0.0 &&
            (monotonicSec() - lastLoadMono_) >= config_.loadPendingLimitSec) {
            std::string stuck = lastLoadAdamId_;
            setError("load " + stuck + " timed out after " +
                     std::to_string(static_cast<int>(llround(config_.loadPendingLimitSec))) + "s");
            teardownChrome("queue load " + stuck + " timed out", false);
            noteSessionLost();
            return false;
        }
        return true;
    }
    if (loadPending()) {
        logLine("page lost the pending load of " + lastLoadAdamId_);
        lastLoadAdamId_.clear();
        lastLoadMono_ = 0.0;
    }
    return true;
}

void MusicEmeController::handleLoadStatus(int pageToken, const std::string &pageId, const std::string &pageStatus,
                                          const std::string &pageError) {
    if (loadToken_ == 0 || pageToken != loadToken_) {
        return;
    }
    if (pageStatus == loadReported_ || (pageStatus != "ok" && pageStatus != "error")) {
        return;
    }
    loadReported_ = pageStatus;
    if (pageStatus == "ok") {
        char buf[128];
        snprintf(buf, sizeof(buf), "load ok %s after %.1fs", pageId.c_str(), monotonicSec() - lastLoadMono_);
        logLine(buf);
        launchBackoff_ = 0.0;
        relaunchAfterMono_ = 0.0;
        return;
    }
    if (lastLoadAdamId_ == pageId) {
        lastLoadAdamId_.clear();
        lastLoadMono_ = 0.0;
    }
    setError("load " + pageId + " failed: " + (pageError.empty() ? std::string("unknown error") : pageError));
}

void MusicEmeController::pollOnce() {
    if (!sessionOpen_) {
        return;
    }
    if (procExited()) {
        teardownChrome("chrome exited", false);
        noteSessionLost();
        return;
    }
    if (!ws_) {
        if (!attachWs(2.0)) {
            ++pollFailures_;
            setError("devtools target unreachable");
            if (pollFailures_ >= config_.maxPollFailures) {
                teardownChrome("poll failed " + std::to_string(pollFailures_) + " times in a row", false);
                noteSessionLost();
            }
            return;
        }
        if (!loginMode_) {
            (void)preparePlayerPage(3.0);
        }
        logLine("reattached devtools socket");
    }

    @autoreleasepool {
        if (loginMode_) {
            static constexpr const char *kLoginProbeJs =
                "(() => {"
                "  const c = String(document.cookie || '').split(';');"
                "  for (const r of c) {"
                "    const eq = r.indexOf('=');"
                "    if (eq > 0 && r.slice(0, eq).trim() === 'media-user-token' && r.slice(eq + 1).trim().length > 8) return true;"
                "  }"
                "  try {"
                "    const v = localStorage.getItem('music.ampwebplay.media-user-token') || '';"
                "    if (v.length > 8) return true;"
                "  } catch {}"
                "  return false;"
                "})()";
            id authVal = nil;
            std::string err;
            if (!ws_->evaluate(kLoginProbeJs, false, config_.pollEvalTimeoutSec, &authVal, err)) {
                dropWs("login poll: " + err);
                return;
            }
            bool authed = [authVal respondsToSelector:@selector(boolValue)] && [authVal boolValue];
            {
                std::lock_guard<std::mutex> lk(stateMu_);
                snapshot_.chromeReady = true;
                snapshot_.authorized = authed;
                snapshot_.loginWindowOpen = true;
                snapshot_.updatedAt = wallSec();
            }
            if (authed && config_.externalCdpHttp.empty()) {
                logLine("login window authorized; switching back to headless EME host");
                usleep(600000);
                if (ensureChrome(false) && !stopEvent_.load(std::memory_order_acquire) &&
                    newerSupersedingOps(EmeCommandOp::LoadPlay).empty() && needsReplay()) {
                    {
                        // Do not advance desiredPos_ by time spent signing in or switching out of login window.
                        std::lock_guard<std::mutex> lk(stateMu_);
                        desiredPosMono_ = monotonicSec();
                    }
                    replayDesired("login completed");
                }
            }
            return;
        }

        double tBefore = wallSec();
        id val = nil;
        std::string err;
        if (!ws_->evaluate("window.__unixnu && window.__unixnu.state ? window.__unixnu.state() : null",
                           false, config_.pollEvalTimeoutSec, &val, err)) {
            dropWs("poll: " + err);
            ++pollFailures_;
            setError("poll: " + err);
            if (pollFailures_ >= config_.maxPollFailures) {
                teardownChrome("poll failed " + std::to_string(pollFailures_) + " times in a row: " + err, false);
                noteSessionLost();
            }
            return;
        }
        double tAfter = wallSec();
        pollFailures_ = 0;
        if (![val isKindOfClass:[NSDictionary class]]) {
            return;
        }
        NSDictionary *st = static_cast<NSDictionary *>(val);
        if (!([st[@"ready"] respondsToSelector:@selector(boolValue)] && [st[@"ready"] boolValue])) {
            return;
        }

        double sampledAt = (tBefore + tAfter) * 0.5;
        if ([st[@"sampled_at"] respondsToSelector:@selector(doubleValue)]) {
            double pageAt = [st[@"sampled_at"] doubleValue];
            if (pageAt >= tBefore - 1.0 && pageAt <= tAfter + 1.0) {
                sampledAt = pageAt;
            }
        }
        bool authorized = [st[@"authorized"] respondsToSelector:@selector(boolValue)] && [st[@"authorized"] boolValue];
        NSString *psNs = [st[@"playback_state"] isKindOfClass:[NSString class]] ? st[@"playback_state"] : @"none";
        std::string playbackState(psNs.UTF8String ? psNs.UTF8String : "none");
        if (playbackState == "playing") {
            lastActivityMono_ = monotonicSec();
        }
        NSString *npNs = [st[@"now_playing_id"] isKindOfClass:[NSString class]] ? st[@"now_playing_id"] : @"";
        std::string nowPlayingId(npNs.UTF8String ? npNs.UTF8String : "");
        double currentTime = [st[@"current_time"] respondsToSelector:@selector(doubleValue)]
                                 ? [st[@"current_time"] doubleValue]
                                 : 0.0;
        double duration = [st[@"duration"] respondsToSelector:@selector(doubleValue)]
                              ? [st[@"duration"] doubleValue]
                              : 0.0;
        double volume = [st[@"volume"] respondsToSelector:@selector(doubleValue)]
                            ? [st[@"volume"] doubleValue]
                            : 1.0;

        int pageLoadToken = -1;
        std::string pageLoadId;
        std::string pageLoadStatus;
        std::string pageLoadError;
        if ([st[@"load"] isKindOfClass:[NSDictionary class]]) {
            NSDictionary *ld = static_cast<NSDictionary *>(st[@"load"]);
            if ([ld[@"token"] respondsToSelector:@selector(intValue)]) {
                pageLoadToken = [ld[@"token"] intValue];
            }
            if ([ld[@"id"] isKindOfClass:[NSString class]]) {
                pageLoadId = [ld[@"id"] UTF8String] ?: "";
            }
            if ([ld[@"status"] isKindOfClass:[NSString class]]) {
                pageLoadStatus = [ld[@"status"] UTF8String] ?: "";
            }
            if ([ld[@"error"] isKindOfClass:[NSString class]]) {
                pageLoadError = [ld[@"error"] UTF8String] ?: "";
            }
        }

        if (!reconcilePageLoad(pageLoadToken, pageLoadId, pageLoadStatus)) {
            return;
        }
        std::string reportedState = playbackState;
        if (loadPending() && pageLoadToken == loadToken_ && pageLoadStatus == "pending") {
            reportedState = "loading";
        } else if (playbackState == "playing" && !nowPlayingId.empty()) {
            std::lock_guard<std::mutex> lk(stateMu_);
            if (nowPlayingId == desiredAdamId_) {
                desiredPos_ = currentTime;
                desiredPosMono_ = monotonicSec() - std::max(0.0, wallSec() - sampledAt);
                if (duration > 0.0) {
                    desiredDuration_ = duration;
                }
            }
        }

        {
            std::lock_guard<std::mutex> lk(stateMu_);
            snapshot_.chromeReady = true;
            snapshot_.authorized = authorized;
            snapshot_.loginWindowOpen = false;
            snapshot_.nowPlayingId = nowPlayingId;
            snapshot_.playbackState = reportedState;
            snapshot_.currentTime = currentTime;
            snapshot_.timeSampledAt = sampledAt;
            snapshot_.duration = duration;
            snapshot_.volume = volume;
            snapshot_.error.clear();
            snapshot_.updatedAt = wallSec();
        }
        handleLoadStatus(pageLoadToken, pageLoadId, pageLoadStatus, pageLoadError);

        if (config_.externalCdpHttp.empty() && reportedState != "playing" && reportedState != "loading" &&
            (monotonicSec() - lastActivityMono_) > config_.idleReapSec) {
            teardownChrome("idle timeout", true);
        }
    }
}

void MusicEmeController::runLoop() {
    while (!stopEvent_.load(std::memory_order_acquire)) {
        EmeCommand cmd;
        bool hasCmd = false;
        {
            std::unique_lock<std::mutex> lk(cmdMu_);
            if (cmdQueue_.empty()) {
                double waitSec = sessionOpen_ ? 0.25 : 0.40;
                cmdCv_.wait_for(lk, std::chrono::duration<double>(waitSec), [&]() {
                    return stopEvent_.load(std::memory_order_acquire) || !cmdQueue_.empty();
                });
            }
            if (stopEvent_.load(std::memory_order_acquire)) {
                break;
            }
            if (!cmdQueue_.empty()) {
                cmd = std::move(cmdQueue_.front());
                cmdQueue_.pop_front();
                hasCmd = true;
            }
        }
        if (hasCmd) {
            handleCommand(cmd);
            continue;
        }
        pollOnce();
        if (!sessionOpen_ && !loginMode_ && !stopEvent_.load(std::memory_order_acquire)) {
            bool launchDeferred = deferredUntilLaunch_ && appFinishedLaunching_.load(std::memory_order_acquire);
            bool shouldRecover = false;
            std::string wantedId;
            {
                std::lock_guard<std::mutex> lk(stateMu_);
                wantedId = desiredAdamId_;
                bool canLaunch = !config_.externalCdpHttp.empty() ||
                                 appFinishedLaunching_.load(std::memory_order_acquire);
                if (canLaunch && monotonicSec() >= relaunchAfterMono_) {
                    if (launchDeferred || (!desiredAdamId_.empty() && desiredPlay_ && snapshot_.authorized)) {
                        shouldRecover = true;
                    }
                }
            }
            if (shouldRecover) {
                deferredUntilLaunch_ = false;
                if (!wantedId.empty()) {
                    logLine("recovering: starting chrome for " + wantedId);
                }
                if (ensureChrome(false) && !stopEvent_.load(std::memory_order_acquire) &&
                    !wantedId.empty() && newerSupersedingOps(EmeCommandOp::LoadPlay).empty() && needsReplay()) {
                    replayDesired(launchDeferred ? "app finished launching" : "recovering session");
                }
            }
        }
    }
}

} // namespace unixnu::music
