// SPDX-License-Identifier: BSD-2-Clause-Patent
// In-process native FairPlay Streaming (Phase B) playback controller for MusicBridge.
// Connects to unixnu-corefp-helper (Android libCoreLSKD.so KD* IPC) for SPC/CKC/sample decryption,
// exchanges SPC -> CKC natively via Music.app's iTunesCloud ICSecureKeyDeliveryRequest,
// and outputs decoded clear AAC/ALAC frames via AVSampleBufferAudioRenderer + AVSampleBufferRenderSynchronizer.

#include "MusicFairPlayController.hpp"

#import <AVFoundation/AVFoundation.h>
#import <CoreAudioTypes/CoreAudioTypes.h>
#import <CoreFoundation/CoreFoundation.h>
#import <CoreMedia/CoreMedia.h>
#import <Foundation/Foundation.h>
#import <objc/message.h>
#import <objc/runtime.h>

#include <errno.h>
#include <fcntl.h>
#include <math.h>
#include <os/log.h>
#include <poll.h>
#include <pwd.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/time.h>
#include <sys/un.h>
#include <time.h>
#include <unistd.h>

#include <algorithm>
#include <cmath>
#include <memory>
#include <unordered_map>

namespace unixnu::music {

namespace {

constexpr uint32_t kCoreFpMagic = 0x43465031u; // "CFP1"
constexpr uint16_t kCoreFpVersion = 1u;
constexpr uint16_t kOpStatus = 2u;
constexpr uint16_t kOpKdGenMovieId = 30u;
constexpr uint16_t kOpKdGenSpc = 31u;
constexpr uint16_t kOpKdProcessCkc = 32u;
constexpr uint16_t kOpKdDecryptBatch = 34u;
constexpr uint16_t kOpKdDestroyMovieId = 35u;
constexpr uint16_t kOpKdDestroyExchange = 36u;
constexpr uint16_t kOpKdDestroyDecrypt = 37u;

constexpr uint32_t kStatusOk = 0u;
constexpr uint32_t kStatusNoSession = 7u;

constexpr uint32_t kKdFlagsAudioSampleAes = 1u;
constexpr size_t kKdMaxBatchBytes = 2u * 1024u * 1024u;
constexpr size_t kKdMaxBatchSamples = 512u;
constexpr size_t kMaxHttpBytes = 32u * 1024u * 1024u;
constexpr size_t kLogMaxBytes = 256u * 1024u;

constexpr const char *kDefaultAppleFpsCertUrl = "https://s.mzstatic.com/skdtool_2021_certbundle.bin";
constexpr const char *kDefaultAppleFpsKsmUrl =
    "https://play.itunes.apple.com/WebObjects/MZPlay.woa/music/fps";

constexpr uint32_t fourcc(char a, char b, char c, char d) noexcept {
    return (static_cast<uint32_t>(static_cast<uint8_t>(a)) << 24) |
           (static_cast<uint32_t>(static_cast<uint8_t>(b)) << 16) |
           (static_cast<uint32_t>(static_cast<uint8_t>(c)) << 8) |
           static_cast<uint32_t>(static_cast<uint8_t>(d));
}

constexpr uint32_t kBoxMoov = fourcc('m', 'o', 'o', 'v');
constexpr uint32_t kBoxTrak = fourcc('t', 'r', 'a', 'k');
constexpr uint32_t kBoxTkhd = fourcc('t', 'k', 'h', 'd');
constexpr uint32_t kBoxMdia = fourcc('m', 'd', 'i', 'a');
constexpr uint32_t kBoxMdhd = fourcc('m', 'd', 'h', 'd');
constexpr uint32_t kBoxHdlr = fourcc('h', 'd', 'l', 'r');
constexpr uint32_t kHandlerSoun = fourcc('s', 'o', 'u', 'n');
constexpr uint32_t kBoxMinf = fourcc('m', 'i', 'n', 'f');
constexpr uint32_t kBoxStbl = fourcc('s', 't', 'b', 'l');
constexpr uint32_t kBoxStsd = fourcc('s', 't', 's', 'd');
constexpr uint32_t kBoxMvex = fourcc('m', 'v', 'e', 'x');
constexpr uint32_t kBoxTrex = fourcc('t', 'r', 'e', 'x');
constexpr uint32_t kBoxSinf = fourcc('s', 'i', 'n', 'f');
constexpr uint32_t kBoxFrma = fourcc('f', 'r', 'm', 'a');
constexpr uint32_t kBoxSchm = fourcc('s', 'c', 'h', 'm');
constexpr uint32_t kBoxSchi = fourcc('s', 'c', 'h', 'i');
constexpr uint32_t kBoxTenc = fourcc('t', 'e', 'n', 'c');
constexpr uint32_t kBoxEsds = fourcc('e', 's', 'd', 's');
constexpr uint32_t kBoxEnca = fourcc('e', 'n', 'c', 'a');
constexpr uint32_t kBoxMp4a = fourcc('m', 'p', '4', 'a');
constexpr uint32_t kBoxAlac = fourcc('a', 'l', 'a', 'c');
constexpr uint32_t kBoxEc3 = fourcc('e', 'c', '-', '3');
constexpr uint32_t kBoxAc3 = fourcc('a', 'c', '-', '3');
constexpr uint32_t kBoxMoof = fourcc('m', 'o', 'o', 'f');
constexpr uint32_t kBoxTraf = fourcc('t', 'r', 'a', 'f');
constexpr uint32_t kBoxTfhd = fourcc('t', 'f', 'h', 'd');
constexpr uint32_t kBoxTfdt = fourcc('t', 'f', 'd', 't');
constexpr uint32_t kBoxTrun = fourcc('t', 'r', 'u', 'n');
constexpr uint32_t kBoxMdat = fourcc('m', 'd', 'a', 't');

inline uint16_t readBE16(const uint8_t *p) noexcept {
    return static_cast<uint16_t>((static_cast<uint16_t>(p[0]) << 8) | p[1]);
}

inline uint32_t readBE32(const uint8_t *p) noexcept {
    return (static_cast<uint32_t>(p[0]) << 24) |
           (static_cast<uint32_t>(p[1]) << 16) |
           (static_cast<uint32_t>(p[2]) << 8) |
           static_cast<uint32_t>(p[3]);
}

inline uint64_t readBE64(const uint8_t *p) noexcept {
    return (static_cast<uint64_t>(readBE32(p)) << 32) | static_cast<uint64_t>(readBE32(p + 4));
}

inline void appendLE32(std::vector<uint8_t> &buf, uint32_t v) {
    buf.push_back(static_cast<uint8_t>(v & 0xFFu));
    buf.push_back(static_cast<uint8_t>((v >> 8) & 0xFFu));
    buf.push_back(static_cast<uint8_t>((v >> 16) & 0xFFu));
    buf.push_back(static_cast<uint8_t>((v >> 24) & 0xFFu));
}

inline uint32_t readLE32(const uint8_t *p) noexcept {
    return static_cast<uint32_t>(p[0]) |
           (static_cast<uint32_t>(p[1]) << 8) |
           (static_cast<uint32_t>(p[2]) << 16) |
           (static_cast<uint32_t>(p[3]) << 24);
}

inline int32_t readLE32S(const uint8_t *p) noexcept {
    return static_cast<int32_t>(readLE32(p));
}

double monotonicNow() noexcept {
    struct timespec ts {};
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return static_cast<double>(ts.tv_sec) + static_cast<double>(ts.tv_nsec) * 1e-9;
}

double wallNow() noexcept {
    struct timespec ts {};
    clock_gettime(CLOCK_REALTIME, &ts);
    return static_cast<double>(ts.tv_sec) + static_cast<double>(ts.tv_nsec) * 1e-9;
}

os_log_t fpLog() {
    static os_log_t log = os_log_create("org.unixnu.music-bridge", "fairplay");
    return log;
}

std::string fourccToString(uint32_t f) {
    if (f == 0) {
        return "";
    }
    char buf[5] = {
        static_cast<char>((f >> 24) & 0xFFu),
        static_cast<char>((f >> 16) & 0xFFu),
        static_cast<char>((f >> 8) & 0xFFu),
        static_cast<char>(f & 0xFFu),
        '\0',
    };
    return std::string(buf);
}

std::string toLowerAscii(std::string s) {
    for (char &c : s) {
        if (c >= 'A' && c <= 'Z') {
            c = static_cast<char>(c - 'A' + 'a');
        }
    }
    return s;
}

std::string trimAscii(const std::string &s) {
    size_t a = 0;
    while (a < s.size() && (s[a] == ' ' || s[a] == '\t' || s[a] == '\r' || s[a] == '\n')) {
        ++a;
    }
    size_t b = s.size();
    while (b > a && (s[b - 1] == ' ' || s[b - 1] == '\t' || s[b - 1] == '\r' || s[b - 1] == '\n')) {
        --b;
    }
    return s.substr(a, b - a);
}

bool isEnhancedAudioFpsUrl(const std::string &url) {
    std::string lower = toLowerAscii(url);
    return lower.find("/music/fps") != std::string::npos;
}

std::string resolveRelativeUrl(const std::string &rel, const std::string &baseUrl) {
    if (rel.empty()) {
        return "";
    }
    @autoreleasepool {
        NSString *relStr = [NSString stringWithUTF8String:rel.c_str()];
        NSString *baseStr = baseUrl.empty() ? nil : [NSString stringWithUTF8String:baseUrl.c_str()];
        if (!relStr) {
            return rel;
        }
        NSURL *base = baseStr ? [NSURL URLWithString:baseStr] : nil;
        NSURL *resolved = base ? [NSURL URLWithString:relStr relativeToURL:base] : [NSURL URLWithString:relStr];
        NSURL *absUrl = resolved.absoluteURL;
        if (absUrl && absUrl.absoluteString) {
            return std::string(absUrl.absoluteString.UTF8String);
        }
    }
    return rel;
}

std::unordered_map<std::string, std::string> parseM3u8AttrList(const std::string &raw) {
    std::unordered_map<std::string, std::string> out;
    size_t i = 0;
    const size_t n = raw.size();
    while (i < n) {
        while (i < n && (raw[i] == ' ' || raw[i] == ',' || raw[i] == '\t')) {
            ++i;
        }
        size_t kStart = i;
        while (i < n && raw[i] != '=' && raw[i] != ',') {
            ++i;
        }
        if (i >= n || raw[i] != '=') {
            break;
        }
        std::string key = trimAscii(raw.substr(kStart, i - kStart));
        ++i; // skip '='
        std::string val;
        if (i < n && raw[i] == '"') {
            ++i;
            size_t vStart = i;
            while (i < n && raw[i] != '"') {
                ++i;
            }
            val = raw.substr(vStart, i - vStart);
            if (i < n && raw[i] == '"') {
                ++i;
            }
        } else {
            size_t vStart = i;
            while (i < n && raw[i] != ',') {
                ++i;
            }
            val = trimAscii(raw.substr(vStart, i - vStart));
        }
        if (!key.empty()) {
            out[key] = val;
        }
    }
    return out;
}

bool parseHexBytes(const std::string &hexIn, std::vector<uint8_t> *out) {
    std::string h = hexIn;
    if (h.size() >= 2 && h[0] == '0' && (h[1] == 'x' || h[1] == 'X')) {
        h = h.substr(2);
    }
    if (h.empty() || (h.size() % 2) != 0) {
        return false;
    }
    out->clear();
    out->reserve(h.size() / 2);
    auto nib = [](char c) -> int {
        if (c >= '0' && c <= '9') return c - '0';
        if (c >= 'a' && c <= 'f') return c - 'a' + 10;
        if (c >= 'A' && c <= 'F') return c - 'A' + 10;
        return -1;
    };
    for (size_t i = 0; i < h.size(); i += 2) {
        int hi = nib(h[i]);
        int lo = nib(h[i + 1]);
        if (hi < 0 || lo < 0) {
            out->clear();
            return false;
        }
        out->push_back(static_cast<uint8_t>((hi << 4) | lo));
    }
    return true;
}

M3u8ByteRange parseByteRangeSpec(const std::string &spec, uint64_t prevEnd) {
    M3u8ByteRange r;
    size_t at = spec.find('@');
    try {
        if (at != std::string::npos) {
            r.length = std::stoull(spec.substr(0, at));
            r.offset = std::stoull(spec.substr(at + 1));
        } else {
            r.length = std::stoull(spec);
            r.offset = prevEnd;
        }
        r.valid = (r.length > 0);
    } catch (...) {
        r.valid = false;
    }
    return r;
}

// ---------------------------------------------------------------------------
// unixnu-corefp-helper framed Unix-domain socket IPC client
// ---------------------------------------------------------------------------

#pragma pack(push, 1)
struct CoreFpHeader {
    uint32_t magic;
    uint16_t version;
    uint16_t opcode;
    uint32_t status;
    uint32_t session_id;
    uint32_t payload_len;
    uint32_t reserved;
};
#pragma pack(pop)

static_assert(sizeof(CoreFpHeader) == 24, "CoreFpHeader must be 24 bytes");

bool writeAllFd(int fd, const uint8_t *buf, size_t len) {
    size_t sent = 0;
    while (sent < len) {
        ssize_t n = send(fd, buf + sent, len - sent, 0);
        if (n < 0) {
            if (errno == EINTR) continue;
            return false;
        }
        if (n == 0) return false;
        sent += static_cast<size_t>(n);
    }
    return true;
}

bool readAllFd(int fd, uint8_t *buf, size_t len) {
    size_t got = 0;
    while (got < len) {
        ssize_t n = recv(fd, buf + got, len - got, 0);
        if (n < 0) {
            if (errno == EINTR) continue;
            return false;
        }
        if (n == 0) return false;
        got += static_cast<size_t>(n);
    }
    return true;
}

struct CoreFpResp {
    bool transportOk = false;
    uint32_t status = 0;
    uint32_t sessionId = 0;
    std::vector<uint8_t> body;
};

CoreFpResp coreFpCall(const std::string &socketPath, uint16_t opcode, uint32_t sessionId,
                      const uint8_t *payload, uint32_t payloadLen, double timeoutSec = 10.0) {
    CoreFpResp res;
    if (socketPath.empty() || socketPath.size() >= sizeof(sockaddr_un::sun_path)) {
        return res;
    }
    int fd = socket(AF_UNIX, SOCK_STREAM, 0);
    if (fd < 0) {
        return res;
    }
    int one = 1;
    setsockopt(fd, SOL_SOCKET, SO_NOSIGPIPE, &one, sizeof(one));
    struct timeval tv {};
    tv.tv_sec = static_cast<time_t>(timeoutSec);
    tv.tv_usec = static_cast<suseconds_t>((timeoutSec - static_cast<double>(tv.tv_sec)) * 1e6);
    if (tv.tv_sec == 0 && tv.tv_usec < 50000) {
        tv.tv_usec = 50000;
    }
    setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
    setsockopt(fd, SOL_SOCKET, SO_SNDTIMEO, &tv, sizeof(tv));

    struct sockaddr_un addr {};
    addr.sun_family = AF_UNIX;
    memcpy(addr.sun_path, socketPath.c_str(), socketPath.size() + 1);
    int rc = -1;
    do {
        rc = connect(fd, reinterpret_cast<struct sockaddr *>(&addr), sizeof(addr));
    } while (rc < 0 && errno == EINTR);
    if (rc < 0) {
        close(fd);
        return res;
    }

    CoreFpHeader reqHdr {};
    reqHdr.magic = kCoreFpMagic;
    reqHdr.version = kCoreFpVersion;
    reqHdr.opcode = opcode;
    reqHdr.status = 0;
    reqHdr.session_id = sessionId;
    reqHdr.payload_len = payloadLen;
    reqHdr.reserved = 0;

    bool ok = writeAllFd(fd, reinterpret_cast<const uint8_t *>(&reqHdr), sizeof(reqHdr));
    if (ok && payloadLen > 0 && payload != nullptr) {
        ok = writeAllFd(fd, payload, payloadLen);
    }
    CoreFpHeader respHdr {};
    if (ok) {
        ok = readAllFd(fd, reinterpret_cast<uint8_t *>(&respHdr), sizeof(respHdr));
    }
    if (ok && respHdr.magic == kCoreFpMagic && respHdr.version == kCoreFpVersion &&
        respHdr.payload_len <= 4u * 1024u * 1024u) {
        res.body.resize(respHdr.payload_len);
        if (respHdr.payload_len > 0) {
            ok = readAllFd(fd, res.body.data(), respHdr.payload_len);
        }
        if (ok) {
            res.transportOk = true;
            res.status = respHdr.status;
            res.sessionId = respHdr.session_id;
        }
    }
    close(fd);
    return res;
}

// ---------------------------------------------------------------------------
// ISO-BMFF helpers & Audio Format Description builder
// ---------------------------------------------------------------------------

bool isContainerBox(uint32_t btype) noexcept {
    switch (btype) {
        case kBoxMoov:
        case kBoxTrak:
        case kBoxMdia:
        case kBoxMinf:
        case kBoxStbl:
        case kBoxMvex:
        case kBoxSinf:
        case kBoxSchi:
        case kBoxMoof:
        case kBoxTraf:
            return true;
        default:
            return false;
    }
}

size_t audioSampleEntryHeaderLen(const uint8_t *data, size_t ds, size_t pe) noexcept {
    if (ds + 10 > pe) {
        return 28;
    }
    uint16_t ver = readBE16(data + ds + 8);
    if (ver == 1) return 44;
    if (ver == 2) return 64;
    return 28;
}

template <typename Fn>
void forEachBox(const uint8_t *data, size_t start, size_t end, Fn &&fn) {
    size_t pos = start;
    while (pos + 8 <= end) {
        uint64_t size = readBE32(data + pos);
        uint32_t btype = readBE32(data + pos + 4);
        size_t hdr = 8;
        if (size == 1) {
            if (pos + 16 > end) break;
            size = readBE64(data + pos + 8);
            hdr = 16;
        } else if (size == 0) {
            size = end - pos;
        }
        if (size < hdr || pos + size > end) {
            break;
        }
        fn(btype, pos, pos + hdr, static_cast<size_t>(pos + size));
        pos += static_cast<size_t>(size);
    }
}

// Parse MPEG-4 AudioSpecificConfig (tag 0x05 inside ES_Descriptor) for AAC sample rate / channels / object type.
bool parseAacAudioSpecificConfig(const std::vector<uint8_t> &esdsCookie, uint32_t *outAot,
                                 uint32_t *outSampleRate, uint32_t *outChannels) {
    auto readDescrLen = [&](size_t &pos, size_t end, size_t *outLen) -> bool {
        uint32_t len = 0;
        for (int i = 0; i < 4; ++i) {
            if (pos >= end) return false;
            uint8_t b = esdsCookie[pos++];
            len = (len << 7) | (b & 0x7Fu);
            if ((b & 0x80u) == 0) {
                *outLen = len;
                return true;
            }
        }
        return false;
    };

    size_t pos = 0;
    const size_t end = esdsCookie.size();
    // Walk 0x03 (ES_Descriptor) -> 0x04 (DecoderConfigDescriptor) -> 0x05 (DecoderSpecificInfo)
    if (pos >= end || esdsCookie[pos] != 0x03u) {
        return false;
    }
    ++pos;
    size_t esLen = 0;
    if (!readDescrLen(pos, end, &esLen)) return false;
    size_t esEnd = std::min(end, pos + esLen);
    if (pos + 3 > esEnd) return false;
    uint8_t esFlags = esdsCookie[pos + 2];
    pos += 3;
    if (esFlags & 0x80u) pos += 2; // streamDependenceFlag
    if (esFlags & 0x40u) {         // URL_Flag
        if (pos >= esEnd) return false;
        pos += 1u + esdsCookie[pos];
    }
    if (esFlags & 0x20u) pos += 2; // OCRstreamFlag

    while (pos < esEnd) {
        uint8_t tag = esdsCookie[pos++];
        size_t dlen = 0;
        if (!readDescrLen(pos, esEnd, &dlen)) return false;
        size_t dEnd = std::min(esEnd, pos + dlen);
        if (tag == 0x04u) {
            if (pos + 13 > dEnd) return false;
            pos += 13; // objectTypeIndication(1) + streamType(1) + bufferSizeDB(3) + maxBitrate(4) + avgBitrate(4)
            while (pos < dEnd) {
                uint8_t subTag = esdsCookie[pos++];
                size_t subLen = 0;
                if (!readDescrLen(pos, dEnd, &subLen)) return false;
                size_t subEnd = std::min(dEnd, pos + subLen);
                if (subTag == 0x05u && subEnd - pos >= 2) {
                    const uint8_t b0 = esdsCookie[pos];
                    const uint8_t b1 = esdsCookie[pos + 1];
                    uint32_t aot = (b0 >> 3) & 0x1Fu;
                    uint32_t srIdx = static_cast<uint32_t>(((b0 & 0x07u) << 1) | ((b1 >> 7) & 0x01u));
                    uint32_t ch = (b1 >> 3) & 0x0Fu;
                    static constexpr uint32_t kSrTable[13] = {
                        96000, 88200, 64000, 48000, 44100, 32000, 24000, 22050, 16000, 12000, 11025, 8000, 7350};
                    uint32_t sr = (srIdx < 13) ? kSrTable[srIdx] : 44100;
                    if (ch == 7) ch = 8;
                    if (outAot) *outAot = aot;
                    if (outSampleRate) *outSampleRate = sr;
                    if (outChannels) *outChannels = (ch > 0) ? ch : 2;
                    return true;
                }
                pos = subEnd;
            }
            return false;
        }
        pos = dEnd;
    }
    return false;
}

CMAudioFormatDescriptionRef createAudioFormatDescription(const Fmp4InitInfo &initInfo, AudioStreamBasicDescription *outAsbd) {
    AudioStreamBasicDescription asbd {};
    const uint8_t *cookiePtr = nullptr;
    size_t cookieLen = 0;

    if (initInfo.origFormat == kBoxMp4a) {
        uint32_t aot = 2;
        uint32_t sr = initInfo.audioSampleRate ? initInfo.audioSampleRate : initInfo.mdhdTimescale;
        uint32_t ch = initInfo.audioChannels ? initInfo.audioChannels : 2;
        if (!initInfo.esdsCookie.empty()) {
            parseAacAudioSpecificConfig(initInfo.esdsCookie, &aot, &sr, &ch);
            cookiePtr = initInfo.esdsCookie.data();
            cookieLen = initInfo.esdsCookie.size();
        }
        asbd.mSampleRate = static_cast<Float64>(sr ? sr : 44100);
        if (aot == 5) {
            asbd.mFormatID = kAudioFormatMPEG4AAC_HE;
            asbd.mFramesPerPacket = 2048;
        } else if (aot == 29) {
            asbd.mFormatID = kAudioFormatMPEG4AAC_HE_V2;
            asbd.mFramesPerPacket = 2048;
        } else {
            asbd.mFormatID = kAudioFormatMPEG4AAC;
            asbd.mFramesPerPacket = 1024;
        }
        asbd.mChannelsPerFrame = ch ? ch : 2;
    } else if (initInfo.origFormat == kBoxAlac) {
        if (initInfo.alacCookie.size() < 24) {
            return nullptr;
        }
        uint32_t frameLen = readBE32(initInfo.alacCookie.data() + 0);
        uint8_t bitDepth = initInfo.alacCookie[5];
        uint8_t numCh = initInfo.alacCookie[9];
        uint32_t sr = readBE32(initInfo.alacCookie.data() + 20);
        asbd.mSampleRate = static_cast<Float64>(sr ? sr : 44100);
        asbd.mFormatID = kAudioFormatAppleLossless;
        if (bitDepth == 16) asbd.mFormatFlags = kAppleLosslessFormatFlag_16BitSourceData;
        else if (bitDepth == 20) asbd.mFormatFlags = kAppleLosslessFormatFlag_20BitSourceData;
        else if (bitDepth == 24) asbd.mFormatFlags = kAppleLosslessFormatFlag_24BitSourceData;
        else if (bitDepth == 32) asbd.mFormatFlags = kAppleLosslessFormatFlag_32BitSourceData;
        else asbd.mFormatFlags = kAppleLosslessFormatFlag_16BitSourceData;
        asbd.mFramesPerPacket = frameLen ? frameLen : 4096;
        asbd.mChannelsPerFrame = numCh ? numCh : 2;
        cookiePtr = initInfo.alacCookie.data();
        cookieLen = 24;
    } else {
        return nullptr;
    }

    if (outAsbd) {
        *outAsbd = asbd;
    }
    CMAudioFormatDescriptionRef fmt = nullptr;
    OSStatus st = CMAudioFormatDescriptionCreate(
        kCFAllocatorDefault,
        &asbd,
        0,
        nullptr,
        cookieLen,
        cookiePtr,
        nullptr,
        &fmt);
    if (st != noErr || !fmt) {
        return nullptr;
    }
    return fmt;
}

std::string describeUrlHostPresence(NSURL *url) {
    if (!url) {
        return "nil";
    }
    NSString *host = url.host;
    if (host && host.length > 0 && host.UTF8String) {
        return std::string("present(") + host.UTF8String + ")";
    }
    return "present(no-host)";
}

NSURL *nsUrlFromStdString(const std::string &s) {
    if (s.empty()) {
        return nil;
    }
    NSString *ns = [NSString stringWithUTF8String:s.c_str()];
    if (!ns || ns.length == 0) {
        return nil;
    }
    return [NSURL URLWithString:ns];
}

std::string formatNsErrorDetail(NSError *err, int depth = 0) {
    if (!err || depth > 2) {
        return "";
    }
    std::string out = "domain=";
    out += (err.domain && err.domain.UTF8String) ? err.domain.UTF8String : "unknown";
    out += " code=" + std::to_string(static_cast<long long>(err.code));
    NSString *desc = err.localizedDescription;
    if (desc && desc.length > 0 && desc.UTF8String) {
        out += " desc=\"" + std::string(desc.UTF8String) + "\"";
    }
    NSDictionary *ui = err.userInfo;
    if ([ui isKindOfClass:[NSDictionary class]]) {
        id dbg = ui[@"NSDebugDescription"];
        NSString *dbgStr = nil;
        if ([dbg isKindOfClass:[NSString class]]) {
            dbgStr = static_cast<NSString *>(dbg);
        } else if (dbg) {
            dbgStr = [dbg description];
        }
        if (dbgStr && dbgStr.length > 0 && dbgStr.UTF8String) {
            out += " debugDesc=\"" + std::string(dbgStr.UTF8String) + "\"";
        }
        id underlying = ui[NSUnderlyingErrorKey];
        if ([underlying isKindOfClass:[NSError class]]) {
            std::string sub = formatNsErrorDetail(static_cast<NSError *>(underlying), depth + 1);
            if (!sub.empty()) {
                out += " underlying=(" + sub + ")";
            }
        }
    }
    return out;
}

std::string defaultLogPath() {
    const char *home = getenv("HOME");
    if (!home || home[0] == '\0') {
        if (struct passwd *pw = getpwuid(getuid())) {
            home = pw->pw_dir;
        }
    }
    if (!home || home[0] == '\0') {
        return "/tmp/unixnu-music-fairplay.log";
    }
    std::string dir = std::string(home) + "/Library/Logs/UniXNU";
    mkdir((std::string(home) + "/Library").c_str(), 0700);
    mkdir((std::string(home) + "/Library/Logs").c_str(), 0700);
    mkdir(dir.c_str(), 0700);
    return dir + "/music-fairplay.log";
}

} // namespace

// ---------------------------------------------------------------------------
// Exported pure parsers & probe helper
// ---------------------------------------------------------------------------

M3u8Playlist parseM3u8Playlist(const std::string &text, const std::string &baseUrl) {
    M3u8Playlist pl;
    std::vector<std::string> lines;
    size_t start = 0;
    while (start <= text.size()) {
        size_t nl = text.find('\n', start);
        std::string line = (nl == std::string::npos) ? text.substr(start) : text.substr(start, nl - start);
        line = trimAscii(line);
        if (!line.empty()) {
            lines.push_back(std::move(line));
        }
        if (nl == std::string::npos) break;
        start = nl + 1;
    }

    M3u8KeyInfo currentKey;
    M3u8InitMap currentInit;
    M3u8ByteRange pendingRange;
    uint64_t lastRangeEnd = 0;
    double pendingDur = 0.0;
    double curStart = 0.0;

    for (size_t i = 0; i < lines.size(); ++i) {
        const std::string &line = lines[i];
        if (line.rfind("#EXT-X-MEDIA:", 0) == 0) {
            auto attrs = parseM3u8AttrList(line.substr(13));
            if (attrs["TYPE"] == "AUDIO" && !attrs["URI"].empty()) {
                M3u8Variant v;
                v.url = resolveRelativeUrl(attrs["URI"], baseUrl);
                v.codecs = attrs["CODECS"];
                v.channels = attrs["CHANNELS"];
                v.name = attrs["NAME"];
                v.groupId = attrs["GROUP-ID"];
                v.isDefault = (attrs["DEFAULT"] == "YES");
                v.isAudioMedia = true;
                // Apple Music encodes codec/bitrate hints in GROUP-ID (e.g. audio-stereo-256, audio-alac-stereo-44100-16)
                if (v.codecs.empty()) {
                    std::string gid = toLowerAscii(v.groupId);
                    if (gid.find("alac") != std::string::npos) v.codecs = "alac";
                    else if (gid.find("ec-3") != std::string::npos || gid.find("atmos") != std::string::npos) v.codecs = "ec-3";
                    else if (gid.find("ac-3") != std::string::npos) v.codecs = "ac-3";
                    else if (gid.find("aac") != std::string::npos || gid.find("stereo") != std::string::npos) v.codecs = "mp4a.40.2";
                }
                pl.variants.push_back(std::move(v));
            }
        } else if (line.rfind("#EXT-X-STREAM-INF:", 0) == 0) {
            auto attrs = parseM3u8AttrList(line.substr(18));
            if (i + 1 < lines.size() && lines[i + 1][0] != '#') {
                M3u8Variant v;
                v.url = resolveRelativeUrl(lines[i + 1], baseUrl);
                v.codecs = attrs["CODECS"];
                v.channels = attrs["CHANNELS"];
                v.groupId = attrs["AUDIO"];
                if (!attrs["BANDWIDTH"].empty()) {
                    try { v.bandwidth = std::stoull(attrs["BANDWIDTH"]); } catch (...) {}
                } else if (!attrs["AVERAGE-BANDWIDTH"].empty()) {
                    try { v.bandwidth = std::stoull(attrs["AVERAGE-BANDWIDTH"]); } catch (...) {}
                }
                pl.variants.push_back(std::move(v));
                ++i;
            }
        } else if (line.rfind("#EXT-X-KEY:", 0) == 0) {
            auto attrs = parseM3u8AttrList(line.substr(11));
            std::string method = attrs["METHOD"];
            if (method == "NONE") {
                currentKey = M3u8KeyInfo{};
            } else {
                std::string kf = toLowerAscii(attrs["KEYFORMAT"]);
                std::string uri = attrs["URI"];
                bool isFairPlay = (kf.find("streamingkeydelivery") != std::string::npos) ||
                                  (uri.rfind("skd://", 0) == 0);
                // Prefer FairPlay key when multiple EXT-X-KEY lines (e.g. Widevine + FairPlay) coexist.
                if (isFairPlay || currentKey.uri.empty()) {
                    M3u8KeyInfo k;
                    k.method = method;
                    k.uri = uri;
                    k.keyFormat = attrs["KEYFORMAT"];
                    k.keyFormatVersions = attrs["KEYFORMATVERSIONS"];
                    if (!attrs["IV"].empty()) {
                        parseHexBytes(attrs["IV"], &k.iv);
                    }
                    currentKey = std::move(k);
                }
            }
        } else if (line.rfind("#EXT-X-MAP:", 0) == 0) {
            auto attrs = parseM3u8AttrList(line.substr(11));
            if (!attrs["URI"].empty()) {
                currentInit.valid = true;
                currentInit.url = resolveRelativeUrl(attrs["URI"], baseUrl);
                if (!attrs["BYTERANGE"].empty()) {
                    currentInit.range = parseByteRangeSpec(attrs["BYTERANGE"], 0);
                } else {
                    currentInit.range = M3u8ByteRange{};
                }
            }
        } else if (line.rfind("#EXT-X-BYTERANGE:", 0) == 0) {
            pendingRange = parseByteRangeSpec(line.substr(17), lastRangeEnd);
            if (pendingRange.valid) {
                lastRangeEnd = pendingRange.offset + pendingRange.length;
            }
        } else if (line.rfind("#EXTINF:", 0) == 0) {
            std::string rest = line.substr(8);
            size_t comma = rest.find(',');
            if (comma != std::string::npos) rest = rest.substr(0, comma);
            try { pendingDur = std::stod(rest); } catch (...) { pendingDur = 0.0; }
        } else if (line[0] != '#') {
            M3u8Segment seg;
            seg.url = resolveRelativeUrl(line, baseUrl);
            seg.range = pendingRange;
            seg.durationSec = (pendingDur > 0.0) ? pendingDur : 4.0;
            seg.startSec = curStart;
            seg.initMap = currentInit;
            seg.key = currentKey;
            curStart += seg.durationSec;
            pl.segments.push_back(std::move(seg));
            pendingRange = M3u8ByteRange{};
            pendingDur = 0.0;
        }
    }

    pl.isMaster = !pl.variants.empty() && pl.segments.empty();
    pl.totalDurationSec = curStart;
    return pl;
}

int selectBestM3u8Variant(const std::vector<M3u8Variant> &variants, const std::string &qualityPref) {
    if (variants.empty()) {
        return -1;
    }
    const std::string pref = toLowerAscii(qualityPref);
    const bool wantLossless = (pref == "lossless" || pref == "alac");

    int bestIdx = -1;
    int64_t bestScore = INT64_MIN;
    for (size_t i = 0; i < variants.size(); ++i) {
        const auto &v = variants[i];
        std::string c = toLowerAscii(v.codecs + " " + v.groupId);
        // Reject unsupported multichannel Atmos / AC-3 variants when stereo AAC/ALAC exists.
        bool isAtmos = (c.find("ec-3") != std::string::npos || c.find("ac-3") != std::string::npos ||
                        c.find("atmos") != std::string::npos || v.channels.find("JOC") != std::string::npos ||
                        v.channels == "6" || v.channels == "16");
        bool isAlac = (c.find("alac") != std::string::npos);
        bool isAac = (c.find("mp4a") != std::string::npos || (!isAlac && !isAtmos));

        int64_t score = 0;
        if (isAtmos) {
            score -= 100000000LL;
        } else if (wantLossless) {
            if (isAlac) score += 50000000LL;
            else if (isAac) score += 10000000LL;
        } else {
            // Default ("auto" / "aac"): prefer proven stereo AAC-LC, fall back to ALAC if only ALAC exists.
            if (isAac) score += 50000000LL;
            else if (isAlac) score += 10000000LL;
        }
        // Within same codec tier, prefer higher bandwidth (capped to keep score monotonic)
        score += static_cast<int64_t>(std::min<uint64_t>(v.bandwidth, 9000000ULL));
        if (v.isDefault) score += 1000;
        if (score > bestScore) {
            bestScore = score;
            bestIdx = static_cast<int>(i);
        }
    }
    return bestIdx;
}

bool parseFmp4InitSegment(const uint8_t *data, size_t len, Fmp4InitInfo *out) {
    if (!data || len < 8 || !out) {
        return false;
    }
    *out = Fmp4InitInfo{};

    struct TrexEntry {
        uint32_t trackId = 0;
        uint32_t defaultDuration = 0;
        uint32_t defaultSize = 0;
    };
    std::vector<TrexEntry> trexes;

    std::function<void(size_t, size_t, Fmp4InitInfo *, uint32_t *, uint32_t *)> walk;
    std::function<void(size_t, size_t, Fmp4InitInfo *, uint32_t *)> walkStsd;

    walkStsd = [&](size_t s, size_t e, Fmp4InitInfo *target, uint32_t *curTrakId) {
        forEachBox(data, s, e, [&](uint32_t btype, size_t /*p*/, size_t ds, size_t pe) {
            if (btype == kBoxEnca || btype == kBoxMp4a || btype == kBoxAlac || btype == kBoxEc3 || btype == kBoxAc3) {
                if (btype != kBoxEnca && target->origFormat == 0) {
                    target->origFormat = btype;
                }
                if (ds + 28 <= pe) {
                    uint16_t ch = readBE16(data + ds + 16);
                    uint32_t sr1616 = readBE32(data + ds + 24);
                    if (ch > 0) target->audioChannels = ch;
                    if ((sr1616 >> 16) > 0) target->audioSampleRate = sr1616 >> 16;
                }
                size_t hlen = audioSampleEntryHeaderLen(data, ds, pe);
                if (ds + hlen <= pe) {
                    // Inner child boxes inside AudioSampleEntry (esds, alac, sinf, ...)
                    forEachBox(data, ds + hlen, pe, [&](uint32_t cbtype, size_t /*cp*/, size_t cds, size_t cpe) {
                        if (cbtype == kBoxEsds && cds + 4 < cpe) {
                            target->esdsCookie.assign(data + cds + 4, data + cpe);
                        } else if (cbtype == kBoxAlac && cds + 28 <= cpe) {
                            // FullBox (4B version+flags) + 24B ALACSpecificConfig
                            target->alacCookie.assign(data + cds + 4, data + cds + 28);
                        } else if (isContainerBox(cbtype)) {
                            walk(cds, cpe, target, curTrakId, nullptr);
                        }
                    });
                }
            }
        });
    };

    walk = [&](size_t s, size_t e, Fmp4InitInfo *target, uint32_t *curTrakId, uint32_t *curHandler) {
        forEachBox(data, s, e, [&](uint32_t btype, size_t /*p*/, size_t ds, size_t pe) {
            if (btype == kBoxTrak) {
                Fmp4InitInfo trakInfo{};
                trakInfo.mdhdTimescale = 0;
                uint32_t trakId = 0;
                uint32_t handlerType = 0;
                walk(ds, pe, &trakInfo, &trakId, &handlerType);
                const bool isAudioOrUnspecified = (handlerType == 0 || handlerType == kHandlerSoun);
                if (out->origFormat == 0 && trakInfo.origFormat != 0 && isAudioOrUnspecified) {
                    if (trakInfo.mdhdTimescale == 0) {
                        trakInfo.mdhdTimescale = 44100;
                    }
                    trakInfo.audioTrackId = trakId;
                    *out = std::move(trakInfo);
                }
            } else if (isContainerBox(btype)) {
                walk(ds, pe, target, curTrakId, curHandler);
            } else if (btype == kBoxHdlr) {
                if (curHandler && ds + 12 <= pe) {
                    *curHandler = readBE32(data + ds + 8);
                }
            } else if (btype == kBoxTkhd) {
                if (curTrakId && ds + 16 <= pe) {
                    uint8_t ver = data[ds];
                    if (ver == 0 && ds + 16 <= pe) {
                        *curTrakId = readBE32(data + ds + 12);
                    } else if (ver == 1 && ds + 24 <= pe) {
                        *curTrakId = readBE32(data + ds + 20);
                    }
                }
            } else if (btype == kBoxMdhd) {
                if (ds + 16 <= pe) {
                    uint8_t ver = data[ds];
                    if (ver == 0 && ds + 16 <= pe) {
                        uint32_t ts = readBE32(data + ds + 12);
                        if (ts > 0) target->mdhdTimescale = ts;
                    } else if (ver == 1 && ds + 24 <= pe) {
                        uint32_t ts = readBE32(data + ds + 20);
                        if (ts > 0) target->mdhdTimescale = ts;
                    }
                }
            } else if (btype == kBoxTrex) {
                if (ds + 24 <= pe) {
                    TrexEntry entry;
                    entry.trackId = readBE32(data + ds + 4);
                    entry.defaultDuration = readBE32(data + ds + 12);
                    entry.defaultSize = readBE32(data + ds + 16);
                    trexes.push_back(entry);
                }
            } else if (btype == kBoxStsd) {
                if (ds + 8 <= pe) {
                    walkStsd(ds + 8, pe, target, curTrakId);
                }
            } else if (btype == kBoxFrma) {
                if (ds + 4 <= pe) {
                    target->origFormat = readBE32(data + ds);
                }
            } else if (btype == kBoxSchm) {
                if (ds + 8 <= pe) {
                    target->schemeType = readBE32(data + ds + 4);
                }
            } else if (btype == kBoxTenc) {
                if (ds + 24 <= pe) {
                    uint8_t ver = data[ds];
                    uint8_t cryptSkip = data[ds + 5];
                    if (ver >= 1) {
                        target->defaultCryptBlocks = (cryptSkip >> 4) & 0x0Fu;
                        target->defaultSkipBlocks = cryptSkip & 0x0Fu;
                    }
                    uint8_t ivSz = data[ds + 7];
                    target->defaultIvSize = ivSz;
                    if (ivSz == 0 && ds + 25 <= pe) {
                        uint8_t civLen = data[ds + 24];
                        if (ds + 25u + civLen <= pe) {
                            target->defaultConstantIv.assign(data + ds + 25, data + ds + 25 + civLen);
                        }
                    }
                }
            }
        });
    };

    walk(0, len, out, nullptr, nullptr);

    if (out->origFormat != 0 && !trexes.empty()) {
        if (out->audioTrackId != 0) {
            for (const auto &t : trexes) {
                if (t.trackId == out->audioTrackId) {
                    out->trexDefaultDuration = t.defaultDuration;
                    out->trexDefaultSize = t.defaultSize;
                    break;
                }
            }
        } else {
            out->trexDefaultDuration = trexes[0].defaultDuration;
            out->trexDefaultSize = trexes[0].defaultSize;
            if (trexes.size() == 1) {
                out->audioTrackId = trexes[0].trackId;
            }
        }
    }
    return out->origFormat != 0;
}

bool parseFmp4MediaSegment(const uint8_t *data, size_t len, const Fmp4InitInfo &initInfo, Fmp4SegmentInfo *out) {
    if (!data || len < 8 || !out) {
        return false;
    }
    *out = Fmp4SegmentInfo{};

    struct TrunParsed {
        bool hasDataOffset = false;
        int32_t dataOffset = 0;
        std::vector<uint32_t> sizes;
        std::vector<uint32_t> durations;
        std::vector<int64_t> ctsOffsets;
    };

    auto satAddI64 = [](int64_t a, int64_t b) -> int64_t {
        if (b > 0 && a > INT64_MAX - b) return INT64_MAX;
        if (b < 0 && a < INT64_MIN - b) return INT64_MIN;
        return a + b;
    };

    struct TrafParsed {
        uint32_t trackId = 0;
        bool hasBaseDataOffset = false;
        uint64_t baseDataOffset = 0;
        bool defaultBaseIsMoof = false;
        uint32_t defaultDuration = 0;
        uint32_t defaultSize = 0;
        bool hasTfdt = false;
        uint64_t tfdt = 0;
        std::vector<TrunParsed> truns;
    };

    struct MoofParsed {
        size_t moofStart = 0;
        std::vector<TrafParsed> trafs;
    };

    auto tryAddInMdat = [](uint64_t base, int32_t delta, size_t ds, size_t pe, size_t *outOff) -> bool {
        uint64_t resolved = 0;
        if (delta >= 0) {
            uint64_t d = static_cast<uint64_t>(delta);
            if (base > UINT64_MAX - d) return false;
            resolved = base + d;
        } else {
            uint64_t neg = static_cast<uint64_t>(-static_cast<int64_t>(delta));
            if (neg > base) return false;
            resolved = base - neg;
        }
        if (resolved < static_cast<uint64_t>(ds) || resolved > static_cast<uint64_t>(pe)) {
            return false;
        }
        *outOff = static_cast<size_t>(resolved);
        return true;
    };

    bool havePendingMoof = false;
    MoofParsed curMoof;
    int64_t runningPts = 0;

    forEachBox(data, 0, len, [&](uint32_t btype, size_t p, size_t ds, size_t pe) {
        if (btype == kBoxMoof) {
            curMoof = MoofParsed{};
            curMoof.moofStart = p;

            forEachBox(data, ds, pe, [&](uint32_t mb, size_t /*mp*/, size_t mds, size_t mpe) {
                if (mb != kBoxTraf) {
                    return;
                }
                TrafParsed traf;
                traf.defaultDuration = initInfo.trexDefaultDuration;
                traf.defaultSize = initInfo.trexDefaultSize;

                forEachBox(data, mds, mpe, [&](uint32_t tb, size_t /*tp*/, size_t tds, size_t tpe) {
                    if (tb == kBoxTfhd && tds + 8 <= tpe) {
                        uint32_t flags = readBE32(data + tds) & 0xFFFFFFu;
                        traf.trackId = readBE32(data + tds + 4);
                        traf.defaultBaseIsMoof = (flags & 0x020000u) != 0;
                        size_t off = tds + 8;
                        if (flags & 0x000001u) {
                            if (off + 8 > tpe) return;
                            traf.baseDataOffset = readBE64(data + off);
                            traf.hasBaseDataOffset = true;
                            off += 8;
                        }
                        if (flags & 0x000002u) {
                            if (off + 4 > tpe) return;
                            off += 4; // sample_description_index
                        }
                        if (flags & 0x000008u) {
                            if (off + 4 > tpe) return;
                            traf.defaultDuration = readBE32(data + off);
                            off += 4;
                        }
                        if (flags & 0x000010u) {
                            if (off + 4 > tpe) return;
                            traf.defaultSize = readBE32(data + off);
                            off += 4;
                        }
                    } else if (tb == kBoxTfdt && tds + 8 <= tpe) {
                        uint8_t ver = data[tds];
                        if (ver == 0 && tds + 8 <= tpe) {
                            traf.tfdt = readBE32(data + tds + 4);
                            traf.hasTfdt = true;
                        } else if (ver == 1 && tds + 12 <= tpe) {
                            traf.tfdt = readBE64(data + tds + 4);
                            traf.hasTfdt = true;
                        }
                    } else if (tb == kBoxTrun && tds + 8 <= tpe) {
                        uint8_t trunVer = data[tds];
                        uint32_t flags = readBE32(data + tds) & 0xFFFFFFu;
                        uint32_t count = readBE32(data + tds + 4);
                        size_t off = tds + 8;
                        TrunParsed trun;
                        if (flags & 0x000001u) {
                            if (off + 4 > tpe) return;
                            trun.dataOffset = static_cast<int32_t>(readBE32(data + off));
                            trun.hasDataOffset = true;
                            off += 4;
                        }
                        if (flags & 0x000004u) {
                            if (off + 4 > tpe) return;
                            off += 4; // first_sample_flags
                        }
                        size_t entryStride =
                            ((flags & 0x000100u) ? 4u : 0u) +
                            ((flags & 0x000200u) ? 4u : 0u) +
                            ((flags & 0x000400u) ? 4u : 0u) +
                            ((flags & 0x000800u) ? 4u : 0u);
                        size_t maxEntries = (entryStride > 0)
                            ? ((tpe - off) / entryStride)
                            : ((traf.defaultSize > 0) ? (len / traf.defaultSize) : 0u);
                        uint32_t safeCount = static_cast<uint32_t>(std::min<size_t>(count, maxEntries));
                        trun.sizes.reserve(safeCount);
                        trun.durations.reserve(safeCount);
                        trun.ctsOffsets.reserve(safeCount);
                        for (uint32_t i = 0; i < safeCount; ++i) {
                            uint32_t dur = traf.defaultDuration;
                            uint32_t sz = traf.defaultSize;
                            int64_t cts = 0;
                            if (flags & 0x000100u) {
                                dur = readBE32(data + off);
                                off += 4;
                            }
                            if (flags & 0x000200u) {
                                sz = readBE32(data + off);
                                off += 4;
                            }
                            if (flags & 0x000400u) {
                                off += 4; // sample_flags
                            }
                            if (flags & 0x000800u) {
                                uint32_t rawCts = readBE32(data + off);
                                cts = (trunVer == 0)
                                    ? static_cast<int64_t>(rawCts)
                                    : static_cast<int64_t>(static_cast<int32_t>(rawCts));
                                off += 4;
                            }
                            trun.sizes.push_back(sz);
                            trun.durations.push_back(dur ? dur : (initInfo.origFormat == kBoxAlac ? 4096u : 1024u));
                            trun.ctsOffsets.push_back(cts);
                        }
                        if (!trun.sizes.empty()) {
                            traf.truns.push_back(std::move(trun));
                        }
                    }
                });

                if (!traf.truns.empty()) {
                    curMoof.trafs.push_back(std::move(traf));
                }
            });

            havePendingMoof = !curMoof.trafs.empty();
        } else if (btype == kBoxMdat && havePendingMoof) {
            for (const auto &traf : curMoof.trafs) {
                if (initInfo.audioTrackId != 0 && traf.trackId != 0 && traf.trackId != initInfo.audioTrackId) {
                    continue;
                }
                if (traf.hasTfdt) {
                    if (!out->hasTfdt) {
                        out->hasTfdt = true;
                        out->firstTfdtTicks = traf.tfdt;
                    }
                    runningPts = static_cast<int64_t>(traf.tfdt);
                }
                size_t curOff = ds;
                bool haveCurOff = false;
                for (size_t ti = 0; ti < traf.truns.size(); ++ti) {
                    const auto &trun = traf.truns[ti];
                    if (trun.hasDataOffset) {
                        size_t resolved = 0;
                        bool ok = false;
                        if (traf.hasBaseDataOffset) {
                            ok = tryAddInMdat(traf.baseDataOffset, trun.dataOffset, ds, pe, &resolved);
                            if (!ok && traf.baseDataOffset > static_cast<uint64_t>(pe)) {
                                // HLS byte-range subsegment with file-absolute base_data_offset:
                                // fall back to moof-relative offset.
                                ok = tryAddInMdat(static_cast<uint64_t>(curMoof.moofStart), trun.dataOffset, ds, pe, &resolved);
                            }
                        } else {
                            ok = tryAddInMdat(static_cast<uint64_t>(curMoof.moofStart), trun.dataOffset, ds, pe, &resolved);
                        }
                        if (!ok) {
                            haveCurOff = false;
                            for (uint32_t dur : trun.durations) {
                                runningPts = satAddI64(runningPts, static_cast<int64_t>(dur));
                            }
                            continue;
                        }
                        curOff = resolved;
                        haveCurOff = true;
                    } else if (!haveCurOff) {
                        if (ti != 0) {
                            // Preceding trun had an invalid/OOB data_offset; do not guess continuation bytes.
                            for (uint32_t dur : trun.durations) {
                                runningPts = satAddI64(runningPts, static_cast<int64_t>(dur));
                            }
                            continue;
                        }
                        if (traf.hasBaseDataOffset && traf.baseDataOffset >= static_cast<uint64_t>(ds) &&
                            traf.baseDataOffset <= static_cast<uint64_t>(pe)) {
                            curOff = static_cast<size_t>(traf.baseDataOffset);
                        } else {
                            curOff = ds;
                        }
                        haveCurOff = true;
                    }

                    for (size_t i = 0; i < trun.sizes.size(); ++i) {
                        uint32_t sz = trun.sizes[i];
                        uint32_t dur = trun.durations[i];
                        if (sz == 0 || static_cast<size_t>(sz) > pe - curOff) {
                            haveCurOff = false;
                            break;
                        }
                        Fmp4Sample samp;
                        samp.offset = curOff;
                        samp.size = sz;
                        samp.durationTicks = dur;
                        samp.ptsTicks = satAddI64(runningPts, trun.ctsOffsets[i]);
                        out->samples.push_back(samp);
                        curOff += static_cast<size_t>(sz);
                        runningPts = satAddI64(runningPts, static_cast<int64_t>(dur));
                    }
                }
            }
            havePendingMoof = false;
        }
    });

    return !out->samples.empty();
}

bool recordAutoFlushAndCheckLoop(std::deque<AutoFlushEvent> &history, double nowMono, double mediaSec) {
    constexpr double kAutoFlushWindowSec = 10.0;
    constexpr size_t kAutoFlushMaxWithLowProgress = 6;
    constexpr double kAutoFlushMinProgressSec = 2.0;
    constexpr size_t kAutoFlushHardMaxInWindow = 12;

    while (!history.empty() && (nowMono - history.front().monoSec) > kAutoFlushWindowSec) {
        history.pop_front();
    }
    history.push_back(AutoFlushEvent{nowMono, mediaSec});
    if (history.size() > kAutoFlushHardMaxInWindow) {
        return true;
    }
    if (history.size() > kAutoFlushMaxWithLowProgress) {
        double netProgress = mediaSec - history.front().mediaSec;
        if (netProgress < kAutoFlushMinProgressSec) {
            return true;
        }
    }
    return false;
}

bool probeCoreFpFairPlayAvailable(const std::string &socketPath, double timeoutSec) {
    CoreFpResp r = coreFpCall(socketPath, kOpStatus, 0, nullptr, 0, timeoutSec);
    if (!r.transportOk || r.status != kStatusOk || r.body.empty()) {
        return false;
    }
    std::string json(reinterpret_cast<const char *>(r.body.data()), r.body.size());
    return (json.find("\"kd_fps_decrypt\":true") != std::string::npos ||
            json.find("\"kd_fps_decrypt\": true") != std::string::npos);
}

std::vector<FpsKsmAttempt> planFpsKsmAttempts(const std::string &reqKsmUrl,
                                              const std::string &bagEnhancedKsmUrl,
                                              const std::string &bagFpsRequestUrl,
                                              int64_t reqProtocolType,
                                              int64_t reqLeaseActionType) {
    struct UrlCandidate {
        std::string url;
        bool isEnhancedAudio = false;
    };
    std::vector<UrlCandidate> urls;
    auto addUrl = [&](const std::string &u, bool enhancedHint) {
        std::string trimmed = trimAscii(u);
        if (trimmed.empty()) {
            return;
        }
        for (auto &existing : urls) {
            if (existing.url == trimmed) {
                existing.isEnhancedAudio = existing.isEnhancedAudio || enhancedHint;
                return;
            }
        }
        urls.push_back({std::move(trimmed), enhancedHint || isEnhancedAudioFpsUrl(u)});
    };

    // Precedence:
    // 1. Explicit track metadata KSM URL (if provided by ITAVAsset.hlsMetadataDict)
    // 2. ICURLBag enhanced-audio.hls-key-server-url (Apple Music MZPlay.woa/music/fps)
    // 3. ICURLBag fps-request (secondary fallback when enhanced-audio is absent or fails)
    // 4. Default kDefaultAppleFpsKsmUrl (MZPlay.woa/music/fps) if neither 1 nor 2 was present
    addUrl(reqKsmUrl, false);
    addUrl(bagEnhancedKsmUrl, true);
    addUrl(bagFpsRequestUrl, false);
    if (trimAscii(reqKsmUrl).empty() && trimAscii(bagEnhancedKsmUrl).empty()) {
        addUrl(kDefaultAppleFpsKsmUrl, true);
    }

    const int64_t lease = (reqLeaseActionType >= 0) ? reqLeaseActionType : 2;
    std::vector<FpsKsmAttempt> attempts;
    attempts.reserve(urls.size() * 2);
    for (size_t i = 0; i < urls.size(); ++i) {
        const auto &cand = urls[i];
        int64_t primaryProto = cand.isEnhancedAudio ? 1 : 0;
        if (i == 0 && reqProtocolType >= 0) {
            primaryProto = reqProtocolType;
        }
        int64_t secondaryProto = (primaryProto == 1) ? 0 : 1;
        attempts.push_back({cand.url, primaryProto, lease});
        attempts.push_back({cand.url, secondaryProto, lease});
    }
    return attempts;
}

std::string extractSkdAssetAdamId(const std::string &skdUri) {
    // Match "/p<digits>" or "/P<digits>" path segment in skd:// URIs
    // (e.g. "skd://itunes.apple.com/p1501184737/c6" -> "1501184737").
    // Ignore all-zero shared prefetch IDs such as "P000000000".
    for (size_t i = 0; i + 2 < skdUri.size(); ++i) {
        if (skdUri[i] == '/' && (skdUri[i + 1] == 'p' || skdUri[i + 1] == 'P')) {
            size_t start = i + 2;
            size_t end = start;
            while (end < skdUri.size() && skdUri[end] >= '0' && skdUri[end] <= '9') {
                ++end;
            }
            if (end > start &&
                (end == skdUri.size() || skdUri[end] == '/' || skdUri[end] == '?' || skdUri[end] == '_')) {
                std::string digits = skdUri.substr(start, end - start);
                bool anyNonZero = false;
                for (char c : digits) {
                    if (c != '0') {
                        anyNonZero = true;
                        break;
                    }
                }
                if (anyNonZero) {
                    return digits;
                }
            }
        }
    }
    return "";
}

bool isFairPlayFallbackWorthyError(const std::string &err) {
    if (err.empty() || err == "cancelled" || err == "ksm_timeout" || err == "audio_renderer_failed") {
        return false;
    }
    if (err.rfind("http_err:", 0) == 0 || err.rfind("ksm_http_err:", 0) == 0) {
        return false;
    }
    // Purely transient NSURL transport/offline failures (e.g. Wi-Fi down) should not permanently
    // abandon FairPlay for the session unless accompanied by an explicit KSM/server rejection.
    const bool hasNsUrlErr = (err.find("domain=NSURLErrorDomain") != std::string::npos);
    const bool hasKeyServerReject =
        (err.find("domain=ICKeyServerError") != std::string::npos) ||
        (err.find("code=-7101") != std::string::npos) ||
        (err.find("code=-7102") != std::string::npos) ||
        (err.find("status code 400") != std::string::npos) ||
        (err.find("status code 401") != std::string::npos) ||
        (err.find("status code 403") != std::string::npos);
    if (hasNsUrlErr && !hasKeyServerReject) {
        return false;
    }
    if (err.rfind("ksm_fail_", 0) == 0 ||
        err.rfind("ksm_http_status_", 0) == 0 ||
        err.rfind("ksm_objc_exception:", 0) == 0 ||
        err == "ksm_no_ckc" ||
        err == "ksm_missing_ckc" ||
        err == "ksm_bad_json" ||
        err == "ksm_invalid_ckc_b64" ||
        err == "ksm_req_alloc_failed" ||
        err == "itunescloud_unavailable" ||
        err == "missing_store_request_context" ||
        err == "itunescloud_missing_required_selectors" ||
        err == "invalid_fps_cert" ||
        err.rfind("kd_gen_movie_id_failed:", 0) == 0 ||
        err.rfind("kd_gen_spc_failed:", 0) == 0 ||
        err.rfind("kd_process_ckc_failed:", 0) == 0 ||
        err.rfind("kd_decrypt_batch_failed:", 0) == 0 ||
        err == "missing_hls_url" ||
        err == "m3u8_no_playable_variant" ||
        err == "m3u8_no_segments" ||
        err == "fmp4_init_parse_failed" ||
        err.rfind("audio_format_desc_failed:", 0) == 0) {
        return true;
    }
    return false;
}

// ---------------------------------------------------------------------------
// MusicFairPlayController::Impl
// ---------------------------------------------------------------------------

enum class FpCmdOp {
    Warmup,
    LoadPlay,
    Play,
    Pause,
    Seek,
    Volume,
    Stop,
};

struct FpCmd {
    FpCmdOp op = FpCmdOp::Warmup;
    uint64_t gen = 0;
    FairPlayTrackRequest trackReq;
    double seekTime = 0.0;
    double volume = 1.0;
};

struct MusicFairPlayController::Impl {
    MusicFairPlayController *owner = nullptr;
    FairPlayConfig config;
    std::string logFilePath;

    mutable std::mutex stateMu;
    EmeStateSnapshot snapshot;
    std::string lastCodec;

    mutable std::mutex cmdMu;
    std::condition_variable cmdCv;
    std::deque<FpCmd> cmdQueue;

    mutable std::mutex logMu;
    std::mutex shutdownMu;

    std::atomic<bool> stopEvent{false};
    std::atomic<uint64_t> generation{0};

    // Active NSURLSession for cancellable HTTP transfers
    NSURLSession *httpSession = nil;
    std::mutex activeTaskMu;
    NSURLSessionDataTask *activeTask = nil;

    // Native CoreAudio sample-buffer output (owned on worker / audioQueue)
    dispatch_queue_t audioQueue = nil;
    AVSampleBufferAudioRenderer *renderer = nil;
    AVSampleBufferRenderSynchronizer *synchronizer = nil;
    id flushObserver = nil;
    // Protected by cmdMu (written by flushObserver / testing hook, consumed by runLoop)
    bool needsRequeueAfterFlush = false;
    double pendingFlushTimeSec = -1.0;
    // Worker-thread owned rolling history of automatic flush events for loop protection
    std::deque<AutoFlushEvent> autoFlushHistory;

    // Cached FairPlay cert & MovieId session in unixnu-corefp-helper
    std::string cachedBagCertUrl;
    std::string cachedBagEnhancedKsmUrl;
    std::string cachedBagFpsRequestUrl;
    double lastBagAttemptMono = -1000.0;
    std::string cachedCertUrl;
    std::vector<uint8_t> cachedCertBytes;
    uint32_t cachedMovieSid = 0;

    // Active track streaming state (worker-thread owned)
    bool trackLoaded = false;
    std::string activeAdamId;
    FairPlayTrackRequest activeTrackReq;
    M3u8Playlist mediaPlaylist;
    std::string activeInitUrl;
    M3u8ByteRange activeInitRange;
    Fmp4InitInfo initInfo;
    AudioStreamBasicDescription activeAsbd {};
    CMAudioFormatDescriptionRef activeFormatDesc = nullptr;
    static constexpr size_t kMaxTrackKeyCache = 4;
    struct TrackKeySession {
        std::string keyUri;
        uint32_t exchangeSid = 0;
        uint32_t decryptSid = 0;
    };
    std::deque<TrackKeySession> trackKeyCache; // Per-track LRU key cache (front=LRU, back=MRU)
    std::string activeKeyUri;
    uint32_t activeExchangeSid = 0;
    uint32_t activeDecryptSid = 0;
    size_t nextSegmentIdx = 0;
    bool hasOriginTicks = false;
    int64_t originTicks = 0;
    double lastEnqueuedEndSec = 0.0;
    double seekFloorSec = 0.0;
    bool allSegmentsEnqueued = false;
    bool desiredPlay = false;
    double desiredVolume = 1.0;
    double virtualClockPos = 0.0;
    double virtualClockMono = 0.0;
    bool virtualClockRunning = false;

    // Pending decrypted frames from the current segment waiting for AVSampleBufferAudioRenderer
    // to report readyForMoreMediaData (avoids blocking worker thread when renderer is paused/full).
    std::vector<std::vector<uint8_t>> pendingClearSamples;
    std::vector<int64_t> pendingSamplePts;
    std::vector<uint32_t> pendingSampleDurs;
    uint32_t pendingTimescale = 44100;
    size_t pendingNextIdx = 0;

    // Virtual renderer backpressure counters (used only when testRendererPausedFrameCap > 0).
    size_t testEnqueuedSinceFlush = 0;
    double testFlushClockBase = 0.0;

    std::thread worker;

    Impl(MusicFairPlayController *o, FairPlayConfig cfg)
        : owner(o), config(std::move(cfg)) {
        logFilePath = config.logPath.empty() ? defaultLogPath() : config.logPath;
        snapshot.ok = true;
        snapshot.chromeReady = false;
        snapshot.authorized = false;
        snapshot.playbackState = "none";
        snapshot.volume = 1.0;

        NSURLSessionConfiguration *sc = [NSURLSessionConfiguration ephemeralSessionConfiguration];
        sc.timeoutIntervalForRequest = config.httpTimeoutSec;
        sc.timeoutIntervalForResource = std::max(30.0, config.httpTimeoutSec * 2.0);
        sc.URLCache = nil;
        sc.requestCachePolicy = NSURLRequestReloadIgnoringLocalCacheData;
        httpSession = [NSURLSession sessionWithConfiguration:sc];

        audioQueue = dispatch_queue_create("org.unixnu.music-bridge.fairplay-audio", DISPATCH_QUEUE_SERIAL);
        if (!config.disableAudioOutputForTesting) {
            setupAudioPipeline();
        }
        worker = std::thread(&Impl::runLoop, this);
    }

    ~Impl() {
        shutdown();
    }

    void logLine(const std::string &msg) {
        os_log(fpLog(), "%{public}s", msg.c_str());
        std::lock_guard<std::mutex> lk(logMu);
        if (logFilePath.empty()) return;
        struct stat st {};
        if (stat(logFilePath.c_str(), &st) == 0 && static_cast<size_t>(st.st_size) > kLogMaxBytes) {
            unlink((logFilePath + ".old").c_str());
            rename(logFilePath.c_str(), (logFilePath + ".old").c_str());
        }
        FILE *f = fopen(logFilePath.c_str(), "a");
        if (!f) return;
        struct timespec ts {};
        clock_gettime(CLOCK_REALTIME, &ts);
        struct tm tm {};
        localtime_r(&ts.tv_sec, &tm);
        fprintf(f, "[%02d:%02d:%02d.%03d] %s\n",
                tm.tm_hour, tm.tm_min, tm.tm_sec, static_cast<int>(ts.tv_nsec / 1000000L), msg.c_str());
        fclose(f);
    }

    void setupAudioPipeline() {
        dispatch_sync(audioQueue, ^{
            @autoreleasepool {
                if (flushObserver) {
                    [[NSNotificationCenter defaultCenter] removeObserver:flushObserver];
                    flushObserver = nil;
                }
                if (renderer && synchronizer) {
                    [synchronizer setRate:0.0f];
                    [renderer flush];
                    [synchronizer removeRenderer:renderer atTime:kCMTimeInvalid completionHandler:nil];
                }
                renderer = [[AVSampleBufferAudioRenderer alloc] init];
                synchronizer = [[AVSampleBufferRenderSynchronizer alloc] init];
                renderer.volume = static_cast<float>(desiredVolume);
                [synchronizer addRenderer:renderer];
                Impl *selfPtr = this;
                flushObserver = [[NSNotificationCenter defaultCenter]
                    addObserverForName:AVSampleBufferAudioRendererWasFlushedAutomaticallyNotification
                                object:renderer
                                 queue:nil
                            usingBlock:^(NSNotification *note) {
                                double flushSec = -1.0;
                                id rawVal = note.userInfo[AVSampleBufferAudioRendererFlushTimeKey];
                                if ([rawVal isKindOfClass:[NSValue class]]) {
                                    CMTime ft = [static_cast<NSValue *>(rawVal) CMTimeValue];
                                    if (CMTIME_IS_NUMERIC(ft)) {
                                        double s = CMTimeGetSeconds(ft);
                                        if (isfinite(s) && s >= 0.0) {
                                            flushSec = s;
                                        }
                                    }
                                }
                                selfPtr->notifyAutoFlush(flushSec);
                            }];
            }
        });
    }

    void teardownAudioPipeline() {
        if (!audioQueue) return;
        dispatch_sync(audioQueue, ^{
            @autoreleasepool {
                if (flushObserver) {
                    [[NSNotificationCenter defaultCenter] removeObserver:flushObserver];
                    flushObserver = nil;
                }
                if (synchronizer) {
                    [synchronizer setRate:0.0f];
                    if (renderer) {
                        [renderer flush];
                        [synchronizer removeRenderer:renderer atTime:kCMTimeInvalid completionHandler:nil];
                    }
                }
                renderer = nil;
                synchronizer = nil;
            }
        });
    }

    void cancelActiveHttpTask() {
        std::lock_guard<std::mutex> lk(activeTaskMu);
        if (activeTask) {
            [activeTask cancel];
            activeTask = nil;
        }
    }

    void notifyAutoFlush(double flushTimeSec) {
        if (stopEvent.load(std::memory_order_acquire)) {
            return;
        }
        {
            std::lock_guard<std::mutex> lk(cmdMu);
            pendingFlushTimeSec = flushTimeSec;
            needsRequeueAfterFlush = true;
        }
        cmdCv.notify_all();
    }

    void clearPendingAutoFlush() {
        std::lock_guard<std::mutex> lk(cmdMu);
        needsRequeueAfterFlush = false;
        pendingFlushTimeSec = -1.0;
    }

    void destroyKeySession(uint32_t exchangeSid, uint32_t decryptSid) {
        if (decryptSid != 0) {
            coreFpCall(config.corefpSocketPath, kOpKdDestroyDecrypt, decryptSid, nullptr, 0, 0.25);
        }
        if (exchangeSid != 0) {
            coreFpCall(config.corefpSocketPath, kOpKdDestroyExchange, exchangeSid, nullptr, 0, 0.25);
        }
    }

    void destroyTrackCryptoSessions() {
        while (!trackKeyCache.empty()) {
            TrackKeySession entry = std::move(trackKeyCache.front());
            trackKeyCache.pop_front();
            destroyKeySession(entry.exchangeSid, entry.decryptSid);
        }
        activeDecryptSid = 0;
        activeExchangeSid = 0;
        activeKeyUri.clear();
        owner->cachedKeyCount_.store(0, std::memory_order_release);
    }

    void destroyAllCryptoSessions() {
        destroyTrackCryptoSessions();
        if (cachedMovieSid != 0) {
            coreFpCall(config.corefpSocketPath, kOpKdDestroyMovieId, cachedMovieSid, nullptr, 0, 0.25);
            cachedMovieSid = 0;
        }
    }

    void releaseActiveFormatDesc() {
        if (activeFormatDesc) {
            CFRelease(activeFormatDesc);
            activeFormatDesc = nullptr;
        }
    }

    void submit(FpCmd cmd, bool bumpGen) {
        if (stopEvent.load(std::memory_order_acquire)) {
            return;
        }
        {
            std::lock_guard<std::mutex> lk(cmdMu);
            if (bumpGen) {
                cmd.gen = generation.fetch_add(1, std::memory_order_acq_rel) + 1;
            } else {
                cmd.gen = generation.load(std::memory_order_acquire);
            }
            cmdQueue.push_back(std::move(cmd));
        }
        if (bumpGen) {
            cancelActiveHttpTask();
        }
        cmdCv.notify_all();
    }

    bool isCancelled(uint64_t myGen) const noexcept {
        return stopEvent.load(std::memory_order_acquire) ||
               generation.load(std::memory_order_acquire) != myGen;
    }

    double currentPlaybackTime() {
        if (config.disableAudioOutputForTesting) {
            double pos = virtualClockPos;
            if (virtualClockRunning) {
                pos += std::max(0.0, monotonicNow() - virtualClockMono);
            }
            if (mediaPlaylist.totalDurationSec > 0.0) {
                pos = std::min(pos, mediaPlaylist.totalDurationSec);
            }
            return std::max(0.0, pos);
        }
        __block double sec = 0.0;
        dispatch_sync(audioQueue, ^{
            if (synchronizer) {
                CMTime t = [synchronizer currentTime];
                if (CMTIME_IS_NUMERIC(t)) {
                    double s = CMTimeGetSeconds(t);
                    if (isfinite(s) && s >= 0.0) {
                        sec = s;
                    }
                }
            }
        });
        return sec;
    }

    void setPlaybackRateAndTime(bool playing, bool setTime, double timeSec) {
        if (config.disableAudioOutputForTesting) {
            double now = monotonicNow();
            if (setTime) {
                virtualClockPos = std::max(0.0, timeSec);
                testFlushClockBase = virtualClockPos;
            } else if (virtualClockRunning) {
                virtualClockPos += std::max(0.0, now - virtualClockMono);
            }
            virtualClockMono = now;
            virtualClockRunning = playing;
            return;
        }
        dispatch_sync(audioQueue, ^{
            if (!synchronizer) return;
            if (setTime) {
                CMTime t = CMTimeMakeWithSeconds(std::max(0.0, timeSec), 1000);
                [synchronizer setRate:(playing ? 1.0f : 0.0f) time:t];
            } else {
                [synchronizer setRate:(playing ? 1.0f : 0.0f)];
            }
        });
    }

    void flushAudioOutput() {
        if (config.disableAudioOutputForTesting) {
            testEnqueuedSinceFlush = 0;
            testFlushClockBase = virtualClockPos;
            return;
        }
        dispatch_sync(audioQueue, ^{
            if (renderer) {
                [renderer flush];
            }
        });
    }

    void applyAudioVolume(double vol) {
        desiredVolume = std::max(0.0, std::min(1.0, vol));
        if (config.disableAudioOutputForTesting) {
            return;
        }
        float fv = static_cast<float>(desiredVolume);
        dispatch_sync(audioQueue, ^{
            if (renderer) {
                renderer.volume = fv;
            }
        });
    }

    bool rendererReadyForMore() {
        if (config.disableAudioOutputForTesting) {
            if (config.testRendererPausedFrameCap == 0) {
                return true;
            }
            if (!virtualClockRunning) {
                return testEnqueuedSinceFlush < config.testRendererPausedFrameCap;
            }
            double playedSec = std::max(0.0, currentPlaybackTime() - testFlushClockBase);
            size_t drained = static_cast<size_t>(playedSec * 44.0);
            size_t queued = (testEnqueuedSinceFlush > drained) ? (testEnqueuedSinceFlush - drained) : 0;
            return queued < config.testRendererPausedFrameCap;
        }
        __block bool ready = true;
        dispatch_sync(audioQueue, ^{
            if (renderer) {
                ready = renderer.isReadyForMoreMediaData;
            }
        });
        return ready;
    }

    void clearPendingSamples() {
        pendingClearSamples.clear();
        pendingSamplePts.clear();
        pendingSampleDurs.clear();
        pendingNextIdx = 0;
    }

    bool hasPendingSamples() const noexcept {
        return pendingNextIdx < pendingClearSamples.size();
    }

    void updateSnapshot(const std::string &playState, const std::string &err = "") {
        double now = wallNow();
        double cur = trackLoaded ? currentPlaybackTime() : 0.0;
        std::lock_guard<std::mutex> lk(stateMu);
        snapshot.ok = true;
        snapshot.chromeReady = true;
        snapshot.authorized = true;
        snapshot.loginWindowOpen = false;
        snapshot.adamId = activeAdamId;
        snapshot.nowPlayingId = trackLoaded ? activeAdamId : "";
        snapshot.playbackState = playState;
        snapshot.currentTime = cur;
        snapshot.timeSampledAt = now;
        snapshot.duration = mediaPlaylist.totalDurationSec > 0.0 ? mediaPlaylist.totalDurationSec : activeTrackReq.durationSec;
        snapshot.volume = desiredVolume;
        snapshot.updatedAt = now;
        snapshot.error = err;
        if (!err.empty()) {
            snapshot.lastError = err;
            snapshot.lastErrorAt = now;
        }
    }

    bool httpGet(const std::string &url, const M3u8ByteRange &range, uint64_t myGen,
                 std::vector<uint8_t> *outBytes, std::string *outErr) {
        if (isCancelled(myGen)) {
            if (outErr) *outErr = "cancelled";
            return false;
        }
        @autoreleasepool {
            NSString *urlStr = [NSString stringWithUTF8String:url.c_str()];
            NSURL *nsUrl = urlStr ? [NSURL URLWithString:urlStr] : nil;
            if (!nsUrl) {
                if (outErr) *outErr = "invalid_url";
                return false;
            }
            NSMutableURLRequest *req = [NSMutableURLRequest requestWithURL:nsUrl];
            req.HTTPMethod = @"GET";
            if (range.valid) {
                NSString *rng = [NSString stringWithFormat:@"bytes=%llu-%llu",
                                                           static_cast<unsigned long long>(range.offset),
                                                           static_cast<unsigned long long>(range.offset + range.length - 1)];
                [req setValue:rng forHTTPHeaderField:@"Range"];
            }

            dispatch_semaphore_t sem = dispatch_semaphore_create(0);
            __block NSData *respData = nil;
            __block NSInteger statusCode = 0;
            __block NSError *respErr = nil;

            NSURLSessionDataTask *task = [httpSession dataTaskWithRequest:req
                                                        completionHandler:^(NSData *d, NSURLResponse *r, NSError *e) {
                                                            respData = d;
                                                            respErr = e;
                                                            if ([r isKindOfClass:[NSHTTPURLResponse class]]) {
                                                                statusCode = static_cast<NSHTTPURLResponse *>(r).statusCode;
                                                            }
                                                            dispatch_semaphore_signal(sem);
                                                        }];
            {
                std::lock_guard<std::mutex> lk(activeTaskMu);
                if (isCancelled(myGen)) {
                    if (outErr) *outErr = "cancelled";
                    return false;
                }
                activeTask = task;
            }
            [task resume];

            while (dispatch_semaphore_wait(sem, dispatch_time(DISPATCH_TIME_NOW, 50 * NSEC_PER_MSEC)) != 0) {
                if (isCancelled(myGen)) {
                    [task cancel];
                    dispatch_semaphore_wait(sem, dispatch_time(DISPATCH_TIME_NOW, 2 * NSEC_PER_SEC));
                    std::lock_guard<std::mutex> lk(activeTaskMu);
                    if (activeTask == task) activeTask = nil;
                    if (outErr) *outErr = "cancelled";
                    return false;
                }
            }
            {
                std::lock_guard<std::mutex> lk(activeTaskMu);
                if (activeTask == task) activeTask = nil;
            }

            if (respErr) {
                if (outErr) *outErr = std::string("http_err:") + (respErr.localizedDescription.UTF8String ?: "unknown");
                return false;
            }
            if (statusCode < 200 || statusCode >= 300) {
                if (outErr) *outErr = "http_status_" + std::to_string(statusCode);
                return false;
            }
            if (!respData || respData.length > kMaxHttpBytes) {
                if (outErr) *outErr = "http_body_invalid";
                return false;
            }
            outBytes->resize(respData.length);
            if (respData.length > 0) {
                memcpy(outBytes->data(), respData.bytes, respData.length);
            }
            return true;
        }
    }

    bool httpPostJson(const std::string &url, const std::string &jsonBody, uint64_t myGen,
                      std::vector<uint8_t> *outBytes, std::string *outErr) {
        if (isCancelled(myGen)) {
            if (outErr) *outErr = "cancelled";
            return false;
        }
        @autoreleasepool {
            NSString *urlStr = [NSString stringWithUTF8String:url.c_str()];
            NSURL *nsUrl = urlStr ? [NSURL URLWithString:urlStr] : nil;
            if (!nsUrl) {
                if (outErr) *outErr = "invalid_ksm_url";
                return false;
            }
            NSMutableURLRequest *req = [NSMutableURLRequest requestWithURL:nsUrl];
            req.HTTPMethod = @"POST";
            [req setValue:@"application/json" forHTTPHeaderField:@"Content-Type"];
            [req setValue:@"application/json" forHTTPHeaderField:@"Accept"];
            req.HTTPBody = [NSData dataWithBytes:jsonBody.data() length:jsonBody.size()];

            dispatch_semaphore_t sem = dispatch_semaphore_create(0);
            __block NSData *respData = nil;
            __block NSInteger statusCode = 0;
            __block NSError *respErr = nil;

            NSURLSessionDataTask *task = [httpSession dataTaskWithRequest:req
                                                        completionHandler:^(NSData *d, NSURLResponse *r, NSError *e) {
                                                            respData = d;
                                                            respErr = e;
                                                            if ([r isKindOfClass:[NSHTTPURLResponse class]]) {
                                                                statusCode = static_cast<NSHTTPURLResponse *>(r).statusCode;
                                                            }
                                                            dispatch_semaphore_signal(sem);
                                                        }];
            {
                std::lock_guard<std::mutex> lk(activeTaskMu);
                if (isCancelled(myGen)) {
                    if (outErr) *outErr = "cancelled";
                    return false;
                }
                activeTask = task;
            }
            [task resume];

            while (dispatch_semaphore_wait(sem, dispatch_time(DISPATCH_TIME_NOW, 50 * NSEC_PER_MSEC)) != 0) {
                if (isCancelled(myGen)) {
                    [task cancel];
                    dispatch_semaphore_wait(sem, dispatch_time(DISPATCH_TIME_NOW, 2 * NSEC_PER_SEC));
                    std::lock_guard<std::mutex> lk(activeTaskMu);
                    if (activeTask == task) activeTask = nil;
                    if (outErr) *outErr = "cancelled";
                    return false;
                }
            }
            {
                std::lock_guard<std::mutex> lk(activeTaskMu);
                if (activeTask == task) activeTask = nil;
            }
            if (respErr) {
                if (outErr) *outErr = std::string("ksm_http_err:") + (respErr.localizedDescription.UTF8String ?: "unknown");
                return false;
            }
            if (statusCode < 200 || statusCode >= 300 || !respData) {
                if (outErr) *outErr = "ksm_http_status_" + std::to_string(statusCode);
                return false;
            }
            outBytes->resize(respData.length);
            if (respData.length > 0) {
                memcpy(outBytes->data(), respData.bytes, respData.length);
            }
            return true;
        }
    }

    id resolveStoreRequestContext(const FairPlayTrackRequest &req) {
        if (req.storeRequestContext) {
            return req.storeRequestContext;
        }
        @try {
            Class ctxCls = NSClassFromString(@"ICStoreRequestContext");
            Class idCls = NSClassFromString(@"ICUserIdentity");
            SEL activeSel = sel_registerName("activeAccount");
            SEL initCtxSel = sel_registerName("initWithIdentity:");
            if (ctxCls && idCls && [idCls respondsToSelector:activeSel] &&
                [ctxCls instancesRespondToSelector:initCtxSel]) {
                using ActiveFn = id (*)(Class, SEL);
                id acct = reinterpret_cast<ActiveFn>(objc_msgSend)(idCls, activeSel);
                if (acct) {
                    using InitCtxFn = id (*)(id, SEL, id);
                    return reinterpret_cast<InitCtxFn>(objc_msgSend)([ctxCls alloc], initCtxSel, acct);
                }
            }
        } @catch (NSException *ex) {
            logLine(std::string("resolveStoreRequestContext exception: ") +
                    (ex.name && ex.name.UTF8String ? ex.name.UTF8String : "NSException") + ":" +
                    (ex.reason && ex.reason.UTF8String ? ex.reason.UTF8String : "unknown"));
        }
        return nil;
    }

    void populateFpsBagUrlsIfNeeded(const FairPlayTrackRequest &req, uint64_t myGen) {
        const bool needCertFromBag = config.testCertUrl.empty() && req.certUrl.empty() && cachedBagCertUrl.empty();
        const bool needKsmFromBag = config.testKsmHttpUrl.empty() && req.ksmUrl.empty() &&
                                    cachedBagEnhancedKsmUrl.empty() && cachedBagFpsRequestUrl.empty();
        if (!needCertFromBag && !needKsmFromBag) {
            return;
        }
        double nowMono = monotonicNow();
        if ((nowMono - lastBagAttemptMono) < 5.0) {
            return;
        }
        // Resolve "fps-cert", "enhanced-audio.hls-key-server-url" (via enhancedAudioConfiguration,
        // nested "enhanced-audio" dictionary, or flat dotted bag key), and secondary "fps-request"
        // from iTunesCloud's ICURLBagProvider whenever either cert or KSM URL is missing.
        @autoreleasepool {
            @try {
                Class bagProvCls = NSClassFromString(@"ICURLBagProvider");
                if (!bagProvCls || ![bagProvCls respondsToSelector:sel_registerName("sharedBagProvider")]) {
                    return;
                }
                id ctx = resolveStoreRequestContext(req);
                if (!ctx) {
                    return;
                }
                using SharedFn = id (*)(Class, SEL);
                id prov = reinterpret_cast<SharedFn>(objc_msgSend)(bagProvCls, sel_registerName("sharedBagProvider"));
                SEL getBagSel = sel_registerName("getBagForRequestContext:withCompletionHandler:");
                if (!prov || ![prov respondsToSelector:getBagSel]) {
                    return;
                }
                lastBagAttemptMono = nowMono;
                dispatch_semaphore_t sem = dispatch_semaphore_create(0);
                __block NSString *bagCertUrl = nil;
                __block NSString *bagEnhancedKsmUrl = nil;
                __block NSString *bagFpsRequestUrl = nil;
                __block NSError *bagErr = nil;
                __block NSString *bagExReason = nil;
                void (^handler)(id, NSError *) = ^(id bag, NSError *err) {
                    @try {
                        bagErr = err;
                        if (bag) {
                            auto coerceUrlStr = [](id v) -> NSString * {
                                if ([v isKindOfClass:[NSURL class]]) {
                                    NSString *abs = static_cast<NSURL *>(v).absoluteString;
                                    return abs.length > 0 ? abs : nil;
                                }
                                if ([v isKindOfClass:[NSString class]]) {
                                    NSString *s = static_cast<NSString *>(v);
                                    return s.length > 0 ? s : nil;
                                }
                                return nil;
                            };
                            SEL urlSel = sel_registerName("urlForBagKey:");
                            SEL strSel = sel_registerName("stringForBagKey:");
                            SEL dictSel = sel_registerName("dictionaryForBagKey:");
                            SEL valSel = sel_registerName("valueForBagKey:");
                            SEL eaCfgSel = sel_registerName("enhancedAudioConfiguration");
                            using GetObjFn = id (*)(id, SEL);
                            using BagKeyFn = id (*)(id, SEL, id);
                            auto grab = [&](NSString *key) -> NSString * {
                                if ([bag respondsToSelector:urlSel]) {
                                    if (NSString *s = coerceUrlStr(reinterpret_cast<BagKeyFn>(objc_msgSend)(bag, urlSel, key))) {
                                        return s;
                                    }
                                }
                                if ([bag respondsToSelector:strSel]) {
                                    if (NSString *s = coerceUrlStr(reinterpret_cast<BagKeyFn>(objc_msgSend)(bag, strSel, key))) {
                                        return s;
                                    }
                                }
                                return nil;
                            };

                            // 1. Native macOS iTunesCloud ICURLBagEnhancedAudioConfiguration (nested "enhanced-audio" dict).
                            NSString *eaCertUrl = nil;
                            if ([bag respondsToSelector:eaCfgSel]) {
                                id eaCfg = reinterpret_cast<GetObjFn>(objc_msgSend)(bag, eaCfgSel);
                                if (eaCfg) {
                                    SEL eaKsmSel = sel_registerName("keyServerURL");
                                    SEL eaCertSel = sel_registerName("certificateURL");
                                    if ([eaCfg respondsToSelector:eaKsmSel]) {
                                        bagEnhancedKsmUrl = coerceUrlStr(reinterpret_cast<GetObjFn>(objc_msgSend)(eaCfg, eaKsmSel));
                                    }
                                    if ([eaCfg respondsToSelector:eaCertSel]) {
                                        eaCertUrl = coerceUrlStr(reinterpret_cast<GetObjFn>(objc_msgSend)(eaCfg, eaCertSel));
                                    }
                                }
                            }

                            // 2. Direct nested dictionary lookup: bag["enhanced-audio"]["hls-key-server-url"].
                            if (!bagEnhancedKsmUrl) {
                                id eaDictObj = nil;
                                if ([bag respondsToSelector:dictSel]) {
                                    eaDictObj = reinterpret_cast<BagKeyFn>(objc_msgSend)(bag, dictSel, @"enhanced-audio");
                                }
                                if (!eaDictObj && [bag respondsToSelector:valSel]) {
                                    eaDictObj = reinterpret_cast<BagKeyFn>(objc_msgSend)(bag, valSel, @"enhanced-audio");
                                }
                                if ([eaDictObj isKindOfClass:[NSDictionary class]]) {
                                    NSDictionary *eaDict = static_cast<NSDictionary *>(eaDictObj);
                                    bagEnhancedKsmUrl = coerceUrlStr(eaDict[@"hls-key-server-url"]);
                                    if (!eaCertUrl) {
                                        eaCertUrl = coerceUrlStr(eaDict[@"hls-key-cert-url"] ?: eaDict[@"certificate-url"]);
                                    }
                                }
                            }

                            // 3. Flat dotted bag key lookup ("enhanced-audio.hls-key-server-url").
                            if (!bagEnhancedKsmUrl) {
                                bagEnhancedKsmUrl = grab(@"enhanced-audio.hls-key-server-url");
                            }

                            // 4. Certificate URL & legacy secondary KSM URL ("fps-request").
                            bagCertUrl = eaCertUrl ?: grab(@"fps-cert");
                            bagFpsRequestUrl = grab(@"fps-request");
                        }
                    } @catch (NSException *ex) {
                        bagExReason = ex.reason ?: @"unknown";
                    }
                    dispatch_semaphore_signal(sem);
                };
                using GetBagFn = void (*)(id, SEL, id, id);
                reinterpret_cast<GetBagFn>(objc_msgSend)(prov, getBagSel, ctx, handler);
                double deadline = monotonicNow() + 3.0;
                bool signaled = false;
                while (true) {
                    if (dispatch_semaphore_wait(sem, dispatch_time(DISPATCH_TIME_NOW, 50 * NSEC_PER_MSEC)) == 0) {
                        signaled = true;
                        break;
                    }
                    if (isCancelled(myGen) || monotonicNow() >= deadline) {
                        break;
                    }
                }
                if (!signaled) {
                    if (!isCancelled(myGen)) {
                        logLine("ICURLBagProvider timeout waiting for fps-cert/enhanced-audio/fps-request");
                    }
                    return;
                }
                if (bagExReason) {
                    logLine(std::string("ICURLBagProvider handler exception: ") +
                            (bagExReason.UTF8String ?: "unknown"));
                }
                if (bagErr) {
                    logLine("ICURLBagProvider error: " + formatNsErrorDetail(bagErr));
                }
                if (bagCertUrl.length > 0 && bagCertUrl.UTF8String) {
                    cachedBagCertUrl = bagCertUrl.UTF8String;
                }
                if (bagEnhancedKsmUrl.length > 0 && bagEnhancedKsmUrl.UTF8String) {
                    cachedBagEnhancedKsmUrl = bagEnhancedKsmUrl.UTF8String;
                }
                if (bagFpsRequestUrl.length > 0 && bagFpsRequestUrl.UTF8String) {
                    cachedBagFpsRequestUrl = bagFpsRequestUrl.UTF8String;
                }
                if (!cachedBagCertUrl.empty() || !cachedBagEnhancedKsmUrl.empty() || !cachedBagFpsRequestUrl.empty()) {
                    logLine("ICURLBagProvider resolved fps-cert=" +
                            describeUrlHostPresence(nsUrlFromStdString(cachedBagCertUrl)) +
                            " enhanced-audio.hls-key-server-url=" +
                            describeUrlHostPresence(nsUrlFromStdString(cachedBagEnhancedKsmUrl)) +
                            " fps-request=" +
                            describeUrlHostPresence(nsUrlFromStdString(cachedBagFpsRequestUrl)));
                }
            } @catch (NSException *ex) {
                logLine(std::string("ICURLBagProvider exception: ") +
                        (ex.reason && ex.reason.UTF8String ? ex.reason.UTF8String : "unknown"));
            }
        }
    }

    std::string resolveFpsCertUrl(const FairPlayTrackRequest &req, uint64_t myGen) {
        populateFpsBagUrlsIfNeeded(req, myGen);
        if (!config.testCertUrl.empty()) {
            return config.testCertUrl;
        }
        if (!req.certUrl.empty()) {
            return req.certUrl;
        }
        if (!cachedBagCertUrl.empty()) {
            return cachedBagCertUrl;
        }
        return kDefaultAppleFpsCertUrl;
    }

    std::vector<FpsKsmAttempt> resolveFpsKsmAttempts(const FairPlayTrackRequest &req, uint64_t myGen) {
        populateFpsBagUrlsIfNeeded(req, myGen);
        return planFpsKsmAttempts(req.ksmUrl, cachedBagEnhancedKsmUrl, cachedBagFpsRequestUrl,
                                  req.keyServerProtocolType, req.leaseActionType);
    }

    bool ensureMovieIdSession(const FairPlayTrackRequest &req, uint64_t myGen, std::string *outErr) {
        std::string certUrl = resolveFpsCertUrl(req, myGen);
        if (cachedMovieSid != 0 && cachedCertUrl == certUrl && !cachedCertBytes.empty()) {
            return true;
        }
        if (cachedCertUrl != certUrl || cachedCertBytes.empty()) {
            std::vector<uint8_t> certData;
            M3u8ByteRange none;
            if (!httpGet(certUrl, none, myGen, &certData, outErr)) {
                return false;
            }
            if (certData.empty() || (certData.size() >= 5 && memcmp(certData.data(), "<?xml", 5) == 0)) {
                if (outErr) *outErr = "invalid_fps_cert";
                return false;
            }
            cachedCertUrl = certUrl;
            cachedCertBytes = std::move(certData);
        }
        if (cachedMovieSid != 0) {
            coreFpCall(config.corefpSocketPath, kOpKdDestroyMovieId, cachedMovieSid, nullptr, 0, 2.0);
            cachedMovieSid = 0;
        }
        std::vector<uint8_t> payload;
        payload.reserve(4 + cachedCertBytes.size() + 8);
        appendLE32(payload, static_cast<uint32_t>(cachedCertBytes.size()));
        payload.insert(payload.end(), cachedCertBytes.begin(), cachedCertBytes.end());
        appendLE32(payload, 1u); // version count = 1
        appendLE32(payload, 1u); // version = 1
        CoreFpResp r = coreFpCall(config.corefpSocketPath, kOpKdGenMovieId, 0,
                                  payload.data(), static_cast<uint32_t>(payload.size()));
        if (!r.transportOk || r.status != kStatusOk || r.sessionId == 0) {
            int32_t rc = (r.body.size() == 4) ? readLE32S(r.body.data()) : static_cast<int32_t>(r.status);
            if (outErr) *outErr = "kd_gen_movie_id_failed:" + std::to_string(rc);
            return false;
        }
        cachedMovieSid = r.sessionId;
        return true;
    }

    bool exchangeSpcForCkc(const FairPlayTrackRequest &req, const std::string &skdUri,
                           const std::vector<uint8_t> &spc, uint64_t myGen,
                           std::vector<uint8_t> *outCkc, std::string *outErr) {
        // Path 1: Explicit HTTP KSM override (used by hermetic host tests and manual debug overrides).
        if (!config.testKsmHttpUrl.empty()) {
            @autoreleasepool {
                NSData *spcData = [NSData dataWithBytes:spc.data() length:spc.size()];
                NSString *spcB64 = [spcData base64EncodedStringWithOptions:0];
                NSString *uriStr = [NSString stringWithUTF8String:skdUri.c_str()] ?: @"";
                NSDictionary *bodyObj = @{
                    @"fairplay-streaming-request": @{
                        @"version": @1,
                        @"streaming-keys": @[@{
                            @"id": @0,
                            @"spc": spcB64 ?: @"",
                            @"uri": uriStr,
                        }],
                    },
                };
                NSData *jsonData = [NSJSONSerialization dataWithJSONObject:bodyObj options:0 error:nil];
                if (!jsonData) {
                    if (outErr) *outErr = "ksm_json_encode_failed";
                    return false;
                }
                std::string jsonStr(reinterpret_cast<const char *>(jsonData.bytes), jsonData.length);
                std::vector<uint8_t> respBytes;
                if (!httpPostJson(config.testKsmHttpUrl, jsonStr, myGen, &respBytes, outErr)) {
                    return false;
                }
                NSData *rd = [NSData dataWithBytes:respBytes.data() length:respBytes.size()];
                id parsed = [NSJSONSerialization JSONObjectWithData:rd options:0 error:nil];
                if (![parsed isKindOfClass:[NSDictionary class]]) {
                    if (outErr) *outErr = "ksm_bad_json";
                    return false;
                }
                NSDictionary *root = static_cast<NSDictionary *>(parsed);
                NSDictionary *item = root;
                NSDictionary *fpsResp = root[@"fairplay-streaming-response"] ?: root[@"streaming-response"];
                if ([fpsResp isKindOfClass:[NSDictionary class]]) {
                    NSArray *keys = fpsResp[@"streaming-keys"];
                    if ([keys isKindOfClass:[NSArray class]] && keys.count > 0 && [keys[0] isKindOfClass:[NSDictionary class]]) {
                        item = keys[0];
                    }
                }
                NSString *ckcB64 = item[@"ckc"] ?: item[@"license"];
                if (![ckcB64 isKindOfClass:[NSString class]] || ckcB64.length == 0) {
                    if (outErr) *outErr = "ksm_missing_ckc";
                    return false;
                }
                NSData *ckcData = [[NSData alloc] initWithBase64EncodedString:ckcB64 options:0];
                if (!ckcData || ckcData.length == 0) {
                    if (outErr) *outErr = "ksm_invalid_ckc_b64";
                    return false;
                }
                outCkc->resize(ckcData.length);
                memcpy(outCkc->data(), ckcData.bytes, ckcData.length);
                return true;
            }
        }

        // Path 2: Native Music.app iTunesCloud ICSecureKeyDeliveryRequest (uses Music.app's active Apple Account).
        @autoreleasepool {
            NSURL *certNsUrl = nil;
            NSURL *ksmNsUrl = nil;
            @try {
                Class reqCls = NSClassFromString(@"ICSecureKeyDeliveryRequest");
                if (!reqCls) {
                    if (outErr) *outErr = "itunescloud_unavailable";
                    return false;
                }
                id ctx = resolveStoreRequestContext(req);
                if (!ctx) {
                    if (outErr) *outErr = "missing_store_request_context";
                    return false;
                }

                SEL initReqSel = sel_registerName("initWithRequestContext:serverPlaybackContextData:");
                SEL performSel = sel_registerName("performWithResponseHandler:");
                if (![reqCls instancesRespondToSelector:initReqSel] ||
                    ![reqCls instancesRespondToSelector:performSel]) {
                    if (outErr) *outErr = "itunescloud_missing_required_selectors";
                    return false;
                }

                NSData *spcData = [NSData dataWithBytes:spc.data() length:spc.size()];
                NSString *uriStr = [NSString stringWithUTF8String:skdUri.c_str()] ?: @"";
                std::string primaryAdamStr = !req.keyServerAdamId.empty() ? req.keyServerAdamId : req.adamId;
                std::vector<std::string> altAdamIds;
                auto addAltAdam = [&](const std::string &cand) {
                    if (cand.empty() || cand == primaryAdamStr) return;
                    for (const auto &e : altAdamIds) {
                        if (e == cand) return;
                    }
                    altAdamIds.push_back(cand);
                };
                addAltAdam(req.adamId);
                addAltAdam(extractSkdAssetAdamId(skdUri));
                addAltAdam(req.secondaryAdamId);

                std::string effCertUrl = !cachedCertUrl.empty() ? cachedCertUrl : resolveFpsCertUrl(req, myGen);
                certNsUrl = nsUrlFromStdString(effCertUrl);
                if (!certNsUrl && !cachedBagCertUrl.empty()) {
                    certNsUrl = nsUrlFromStdString(cachedBagCertUrl);
                }
                if (!certNsUrl) {
                    certNsUrl = nsUrlFromStdString(kDefaultAppleFpsCertUrl);
                }

                std::vector<FpsKsmAttempt> attempts = resolveFpsKsmAttempts(req, myGen);
                if (attempts.empty()) {
                    attempts.push_back({kDefaultAppleFpsKsmUrl, 1, 2});
                    attempts.push_back({kDefaultAppleFpsKsmUrl, 0, 2});
                }

                auto performOneSkd = [&](const FpsKsmAttempt &att, const std::string &adamStr,
                                         bool *outTimedOut, bool *outIs1003, std::string *outAttemptErr) -> bool {
                    *outTimedOut = false;
                    *outIs1003 = false;
                    ksmNsUrl = nsUrlFromStdString(att.url);
                    if (!ksmNsUrl) {
                        ksmNsUrl = nsUrlFromStdString(kDefaultAppleFpsKsmUrl);
                    }
                    using InitReqFn = id (*)(id, SEL, id, id);
                    id kdReq = reinterpret_cast<InitReqFn>(objc_msgSend)([reqCls alloc], initReqSel, ctx, spcData);
                    if (!kdReq) {
                        *outAttemptErr = "ksm_req_alloc_failed";
                        return false;
                    }
                    using SetObjFn = void (*)(id, SEL, id);
                    using SetBoolFn = void (*)(id, SEL, BOOL);
                    using SetIntFn = void (*)(id, SEL, int64_t);
                    SEL setAdamSel = sel_registerName("setAdamID:");
                    SEL setUriSel = sel_registerName("setContentURI:");
                    SEL setCertSel = sel_registerName("setCertificateURL:");
                    SEL setKsmSel = sel_registerName("setKeyServerURL:");
                    SEL setGuidSel = sel_registerName("setShouldIncludeDeviceGUID:");
                    SEL setStoreSel = sel_registerName("setITunesStoreRequest:");
                    SEL setProtoSel = sel_registerName("setRequestProtocolType:");
                    SEL setLeaseSel = sel_registerName("setLeaseActionType:");
                    NSNumber *adamNum = @(atoll(adamStr.c_str()));
                    if ([kdReq respondsToSelector:setAdamSel]) {
                        reinterpret_cast<SetObjFn>(objc_msgSend)(kdReq, setAdamSel, adamNum);
                    }
                    if ([kdReq respondsToSelector:setUriSel]) {
                        reinterpret_cast<SetObjFn>(objc_msgSend)(kdReq, setUriSel, uriStr);
                    }
                    if (certNsUrl && [kdReq respondsToSelector:setCertSel]) {
                        reinterpret_cast<SetObjFn>(objc_msgSend)(kdReq, setCertSel, certNsUrl);
                    }
                    if (ksmNsUrl && [kdReq respondsToSelector:setKsmSel]) {
                        reinterpret_cast<SetObjFn>(objc_msgSend)(kdReq, setKsmSel, ksmNsUrl);
                    }
                    // Match native ICMusicContentKeySession / ICContentKeySession: always include
                    // device GUID ("guid") so MZPlay.woa/music/fps validates per-track streaming leases.
                    if ([kdReq respondsToSelector:setGuidSel]) {
                        reinterpret_cast<SetBoolFn>(objc_msgSend)(kdReq, setGuidSel, YES);
                    }
                    if ([kdReq respondsToSelector:setStoreSel]) {
                        reinterpret_cast<SetBoolFn>(objc_msgSend)(kdReq, setStoreSel, req.isStoreKeyServer ? YES : NO);
                    }
                    if ([kdReq respondsToSelector:setProtoSel]) {
                        reinterpret_cast<SetIntFn>(objc_msgSend)(kdReq, setProtoSel, att.protocolType);
                    }
                    if ([kdReq respondsToSelector:setLeaseSel]) {
                        reinterpret_cast<SetIntFn>(objc_msgSend)(kdReq, setLeaseSel, att.leaseActionType);
                    }

                    dispatch_semaphore_t sem = dispatch_semaphore_create(0);
                    __block NSData *ckcData = nil;
                    __block NSError *respErr = nil;
                    __block int64_t respStatus = 0;
                    __block int64_t respFailure = 0;
                    __block NSString *handlerExReason = nil;
                    void (^handler)(id, NSError *) = ^(id resp, NSError *err) {
                        @try {
                            respErr = err;
                            if (resp) {
                                using GetObjFn = id (*)(id, SEL);
                                using GetIntFn = int64_t (*)(id, SEL);
                                SEL ckcSel = sel_registerName("contentKeyContextData");
                                if ([resp respondsToSelector:ckcSel]) {
                                    id ckcObj = reinterpret_cast<GetObjFn>(objc_msgSend)(resp, ckcSel);
                                    if ([ckcObj isKindOfClass:[NSData class]]) {
                                        ckcData = static_cast<NSData *>(ckcObj);
                                    }
                                }
                                if ([resp respondsToSelector:sel_registerName("status")]) {
                                    respStatus = reinterpret_cast<GetIntFn>(objc_msgSend)(resp, sel_registerName("status"));
                                }
                                if ([resp respondsToSelector:sel_registerName("failureType")]) {
                                    respFailure = reinterpret_cast<GetIntFn>(objc_msgSend)(resp, sel_registerName("failureType"));
                                }
                                if (!respErr && [resp respondsToSelector:sel_registerName("serverError")]) {
                                    id se = reinterpret_cast<GetObjFn>(objc_msgSend)(resp, sel_registerName("serverError"));
                                    if ([se isKindOfClass:[NSError class]]) {
                                        respErr = static_cast<NSError *>(se);
                                    }
                                }
                            }
                        } @catch (NSException *ex) {
                            handlerExReason = ex.reason ?: @"unknown";
                        }
                        dispatch_semaphore_signal(sem);
                    };
                    using PerformFn = void (*)(id, SEL, id);
                    reinterpret_cast<PerformFn>(objc_msgSend)(kdReq, performSel, handler);

                    double deadline = monotonicNow() + config.httpTimeoutSec;
                    bool timedOut = false;
                    while (dispatch_semaphore_wait(sem, dispatch_time(DISPATCH_TIME_NOW, 50 * NSEC_PER_MSEC)) != 0) {
                        if (isCancelled(myGen)) {
                            *outAttemptErr = "cancelled";
                            return false;
                        }
                        if (monotonicNow() >= deadline) {
                            timedOut = true;
                            break;
                        }
                    }
                    if (timedOut) {
                        *outTimedOut = true;
                        *outAttemptErr = "ksm_timeout";
                        logLine(*outAttemptErr + " proto=" + std::to_string(att.protocolType) +
                                " lease=" + std::to_string(att.leaseActionType) +
                                " adamId=" + adamStr +
                                " certUrl=" + describeUrlHostPresence(certNsUrl) +
                                " ksmUrl=" + describeUrlHostPresence(ksmNsUrl));
                        return false;
                    }
                    if (handlerExReason) {
                        logLine(std::string("KSM response handler exception: ") +
                                (handlerExReason.UTF8String ?: "unknown"));
                    }
                    if (ckcData && ckcData.length > 0) {
                        outCkc->resize(ckcData.length);
                        memcpy(outCkc->data(), ckcData.bytes, ckcData.length);
                        logLine("KSM CKC OK (proto=" + std::to_string(att.protocolType) +
                                ", lease=" + std::to_string(att.leaseActionType) +
                                ", adamId=" + adamStr +
                                ", ksmUrl=" + describeUrlHostPresence(ksmNsUrl) +
                                ", len=" + std::to_string(ckcData.length) + ")");
                        return true;
                    }
                    *outIs1003 = (respStatus == -1003) ||
                                 (respErr && respErr.code == -1003 &&
                                  respErr.domain && [respErr.domain isEqualToString:@"ICKeyServerError"]);
                    std::string errDetail = formatNsErrorDetail(respErr);
                    *outAttemptErr = "ksm_fail_proto" + std::to_string(att.protocolType) +
                                     "_lease" + std::to_string(att.leaseActionType) +
                                     "_st" + std::to_string(respStatus) +
                                     "_ft" + std::to_string(respFailure);
                    if (!errDetail.empty()) {
                        *outAttemptErr += ":" + errDetail;
                    }
                    logLine(*outAttemptErr + " adamId=" + adamStr +
                            " certUrl=" + describeUrlHostPresence(certNsUrl) +
                            " ksmUrl=" + describeUrlHostPresence(ksmNsUrl));
                    return false;
                };

                std::string lastAttemptErr = "ksm_no_ckc";
                std::string firstRejectErr;
                std::string timedOutUrl;
                bool triedAltAdams = false;
                for (const auto &att : attempts) {
                    if (isCancelled(myGen)) {
                        if (outErr) *outErr = "cancelled";
                        return false;
                    }
                    if (!timedOutUrl.empty() && att.url == timedOutUrl) {
                        continue;
                    }
                    bool timedOut = false;
                    bool is1003 = false;
                    std::string attemptErr;
                    if (performOneSkd(att, primaryAdamStr, &timedOut, &is1003, &attemptErr)) {
                        return true;
                    }
                    if (attemptErr == "cancelled") {
                        if (outErr) *outErr = "cancelled";
                        return false;
                    }
                    lastAttemptErr = attemptErr;
                    if (attemptErr == "ksm_req_alloc_failed") {
                        break;
                    }
                    if (timedOut) {
                        timedOutUrl = att.url;
                        continue;
                    }
                    if (firstRejectErr.empty() && isFairPlayFallbackWorthyError(lastAttemptErr)) {
                        firstRejectErr = lastAttemptErr;
                    }
                    // If MZPlay.woa/music/fps (proto=1) returned -1003 on a per-track URI (e.g.
                    // skd://itunes.apple.com/p<digits>/c6) whose asset ID differs from primaryAdamStr,
                    // retry once per alternate adamId with device GUID enabled before falling back.
                    if (!triedAltAdams && is1003 && att.protocolType == 1 && isEnhancedAudioFpsUrl(att.url) &&
                        !altAdamIds.empty()) {
                        triedAltAdams = true;
                        for (const auto &altAdam : altAdamIds) {
                            if (isCancelled(myGen)) {
                                if (outErr) *outErr = "cancelled";
                                return false;
                            }
                            logLine("KSM -1003 retry with alt adamId=" + altAdam +
                                    " ksmUrl=" + describeUrlHostPresence(ksmNsUrl));
                            bool retryTimedOut = false;
                            bool retry1003 = false;
                            std::string retryErr;
                            if (performOneSkd(att, altAdam, &retryTimedOut, &retry1003, &retryErr)) {
                                return true;
                            }
                            if (retryErr == "cancelled") {
                                if (outErr) *outErr = "cancelled";
                                return false;
                            }
                            lastAttemptErr = retryErr;
                            if (retryTimedOut) {
                                timedOutUrl = att.url;
                                break;
                            }
                            if (firstRejectErr.empty() && isFairPlayFallbackWorthyError(lastAttemptErr)) {
                                firstRejectErr = lastAttemptErr;
                            }
                        }
                    }
                }
                if (outErr) {
                    *outErr = !firstRejectErr.empty() ? firstRejectErr : lastAttemptErr;
                }
                return false;
            } @catch (NSException *ex) {
                std::string msg = std::string("ksm_objc_exception:") +
                                  (ex.name && ex.name.UTF8String ? ex.name.UTF8String : "NSException") + ":" +
                                  (ex.reason && ex.reason.UTF8String ? ex.reason.UTF8String : "unknown");
                logLine(msg + " certUrl=" + describeUrlHostPresence(certNsUrl) +
                        " ksmUrl=" + describeUrlHostPresence(ksmNsUrl));
                if (outErr) *outErr = msg;
                return false;
            }
        }
    }

    bool ensureKeyReadyForSegment(const M3u8KeyInfo &key, uint64_t myGen, std::string *outErr) {
        if (initInfo.schemeType == 0 || key.uri.empty()) {
            // Unencrypted segment
            activeKeyUri.clear();
            activeExchangeSid = 0;
            activeDecryptSid = 0;
            return true;
        }
        for (auto it = trackKeyCache.begin(); it != trackKeyCache.end(); ++it) {
            if (it->keyUri == key.uri && it->decryptSid != 0) {
                TrackKeySession hit = std::move(*it);
                trackKeyCache.erase(it);
                trackKeyCache.push_back(hit);
                activeKeyUri = hit.keyUri;
                activeExchangeSid = hit.exchangeSid;
                activeDecryptSid = hit.decryptSid;
                return true;
            }
        }

        if (!ensureMovieIdSession(activeTrackReq, myGen, outErr)) {
            return false;
        }
        // Evict LRU entry before allocating a new exchange/decrypt session so active CoreFP slots
        // remain strictly bounded per track (well below COREFP_MAX_SESSIONS=64).
        while (trackKeyCache.size() >= kMaxTrackKeyCache) {
            TrackKeySession evicted = std::move(trackKeyCache.front());
            trackKeyCache.pop_front();
            destroyKeySession(evicted.exchangeSid, evicted.decryptSid);
            if (activeKeyUri == evicted.keyUri) {
                activeKeyUri.clear();
                activeExchangeSid = 0;
                activeDecryptSid = 0;
            }
            owner->cachedKeyCount_.store(trackKeyCache.size(), std::memory_order_release);
        }

        // Build KD_GEN_SPC payload: u32 extra_len(0) | u32 asset_id_len | u8 asset_id[]
        std::vector<uint8_t> spcReq;
        spcReq.reserve(8 + key.uri.size());
        appendLE32(spcReq, 0u);
        appendLE32(spcReq, static_cast<uint32_t>(key.uri.size()));
        spcReq.insert(spcReq.end(), key.uri.begin(), key.uri.end());

        CoreFpResp spcResp = coreFpCall(config.corefpSocketPath, kOpKdGenSpc, cachedMovieSid,
                                        spcReq.data(), static_cast<uint32_t>(spcReq.size()));
        if (spcResp.transportOk && spcResp.status == kStatusNoSession) {
            // Helper daemon restarted; discard stale cached sessions and recreate MovieId once.
            destroyTrackCryptoSessions();
            cachedMovieSid = 0;
            if (!ensureMovieIdSession(activeTrackReq, myGen, outErr)) {
                return false;
            }
            spcResp = coreFpCall(config.corefpSocketPath, kOpKdGenSpc, cachedMovieSid,
                                 spcReq.data(), static_cast<uint32_t>(spcReq.size()));
        }
        if (!spcResp.transportOk || spcResp.status != kStatusOk || spcResp.sessionId == 0 || spcResp.body.empty()) {
            int32_t rc = (spcResp.body.size() == 4) ? readLE32S(spcResp.body.data()) : static_cast<int32_t>(spcResp.status);
            if (outErr) *outErr = "kd_gen_spc_failed:" + std::to_string(rc);
            return false;
        }
        uint32_t newExchangeSid = spcResp.sessionId;

        std::vector<uint8_t> ckc;
        if (!exchangeSpcForCkc(activeTrackReq, key.uri, spcResp.body, myGen, &ckc, outErr)) {
            destroyKeySession(newExchangeSid, 0);
            return false;
        }

        CoreFpResp ckcResp = coreFpCall(config.corefpSocketPath, kOpKdProcessCkc, newExchangeSid,
                                        ckc.data(), static_cast<uint32_t>(ckc.size()));
        if (!ckcResp.transportOk || ckcResp.status != kStatusOk || ckcResp.sessionId == 0) {
            int32_t rc = (ckcResp.body.size() == 4) ? readLE32S(ckcResp.body.data()) : static_cast<int32_t>(ckcResp.status);
            destroyKeySession(newExchangeSid, 0);
            if (outErr) *outErr = "kd_process_ckc_failed:" + std::to_string(rc);
            return false;
        }
        uint32_t newDecryptSid = ckcResp.sessionId;
        TrackKeySession entry;
        entry.keyUri = key.uri;
        entry.exchangeSid = newExchangeSid;
        entry.decryptSid = newDecryptSid;
        trackKeyCache.push_back(entry);
        owner->cachedKeyCount_.store(trackKeyCache.size(), std::memory_order_release);
        activeExchangeSid = newExchangeSid;
        activeDecryptSid = newDecryptSid;
        activeKeyUri = key.uri;
        return true;
    }

    bool decryptSegmentSamples(const std::vector<uint8_t> &segBytes, const Fmp4SegmentInfo &segInfo,
                               std::vector<std::vector<uint8_t>> *outClear, std::string *outErr) {
        outClear->resize(segInfo.samples.size());
        const bool encrypted = (initInfo.schemeType != 0 && activeDecryptSid != 0);
        if (!encrypted) {
            for (size_t i = 0; i < segInfo.samples.size(); ++i) {
                const auto &s = segInfo.samples[i];
                (*outClear)[i].assign(segBytes.data() + s.offset, segBytes.data() + s.offset + s.size);
            }
            return true;
        }

        // Batch samples >= 16 bytes through KD_DECRYPT_BATCH (flags=1 + 16-byte clear-leader prepend,
        // verified in Gate 0 to decrypt from byte 0 using the CKC's built-in Key & IV).
        // Samples < 16 bytes cannot contain an AES block and are copied verbatim without IPC.
        std::vector<size_t> batchIndices;
        batchIndices.reserve(kKdMaxBatchSamples);
        size_t batchBytes = 8;

        auto flushBatch = [&]() -> bool {
            if (batchIndices.empty()) return true;
            std::vector<uint8_t> req;
            req.reserve(batchBytes);
            appendLE32(req, kKdFlagsAudioSampleAes);
            appendLE32(req, static_cast<uint32_t>(batchIndices.size()));
            for (size_t idx : batchIndices) {
                const auto &s = segInfo.samples[idx];
                appendLE32(req, s.size + 16u);
                req.insert(req.end(), 16u, 0u);
                req.insert(req.end(), segBytes.data() + s.offset, segBytes.data() + s.offset + s.size);
            }
            CoreFpResp r = coreFpCall(config.corefpSocketPath, kOpKdDecryptBatch, activeDecryptSid,
                                      req.data(), static_cast<uint32_t>(req.size()));
            if (!r.transportOk || r.status != kStatusOk) {
                if (r.transportOk && r.status == kStatusNoSession) {
                    destroyTrackCryptoSessions();
                    cachedMovieSid = 0;
                }
                int32_t rc = (r.body.size() >= 4) ? readLE32S(r.body.data()) : static_cast<int32_t>(r.status);
                if (outErr) *outErr = "kd_decrypt_batch_failed:" + std::to_string(rc);
                return false;
            }
            size_t off = 0;
            for (size_t idx : batchIndices) {
                if (off + 4 > r.body.size()) {
                    if (outErr) *outErr = "kd_decrypt_batch_truncated";
                    return false;
                }
                uint32_t outLen = readLE32(r.body.data() + off);
                off += 4;
                const auto &s = segInfo.samples[idx];
                if (outLen != s.size + 16u || off + outLen > r.body.size()) {
                    if (outErr) *outErr = "kd_decrypt_batch_size_mismatch";
                    return false;
                }
                (*outClear)[idx].assign(r.body.data() + off + 16, r.body.data() + off + outLen);
                off += outLen;
            }
            owner->decryptedSamplesCount_.fetch_add(batchIndices.size(), std::memory_order_relaxed);
            batchIndices.clear();
            batchBytes = 8;
            return true;
        };

        for (size_t i = 0; i < segInfo.samples.size(); ++i) {
            const auto &s = segInfo.samples[i];
            if (s.size < 16u) {
                (*outClear)[i].assign(segBytes.data() + s.offset, segBytes.data() + s.offset + s.size);
                continue;
            }
            size_t itemBytes = 4u + 16u + s.size;
            if (!batchIndices.empty() &&
                (batchIndices.size() >= kKdMaxBatchSamples || batchBytes + itemBytes > kKdMaxBatchBytes)) {
                if (!flushBatch()) return false;
            }
            batchIndices.push_back(i);
            batchBytes += itemBytes;
        }
        return flushBatch();
    }

    bool enqueueClearSamples(const M3u8Segment &seg, const Fmp4SegmentInfo &segInfo,
                             std::vector<std::vector<uint8_t>> &&clearSamples, uint64_t myGen,
                             std::string *outErr) {
        if (!activeFormatDesc || clearSamples.empty()) {
            return true;
        }
        const uint32_t timescale = initInfo.mdhdTimescale ? initInfo.mdhdTimescale : 44100u;
        // Anchor segment timeline cleanly to 0-based track seconds.
        int64_t basePtsTicks = 0;
        if (segInfo.hasTfdt) {
            if (!hasOriginTicks && nextSegmentIdx == 0) {
                originTicks = static_cast<int64_t>(segInfo.firstTfdtTicks);
                hasOriginTicks = true;
            }
            int64_t relTicks = static_cast<int64_t>(segInfo.firstTfdtTicks) - (hasOriginTicks ? originTicks : 0);
            double relSec = static_cast<double>(relTicks) / static_cast<double>(timescale);
            if (fabs(relSec - seg.startSec) <= 2.5) {
                basePtsTicks = relTicks;
            } else {
                basePtsTicks = llround(seg.startSec * static_cast<double>(timescale));
            }
        } else {
            basePtsTicks = llround(seg.startSec * static_cast<double>(timescale));
        }

        // Compute normalized per-sample PTS ticks and skip pre-seek frames (keeping 1 pre-roll frame before seekFloorSec).
        size_t firstIdx = 0;
        int64_t curPts = basePtsTicks;
        std::vector<int64_t> samplePts(segInfo.samples.size());
        for (size_t i = 0; i < segInfo.samples.size(); ++i) {
            samplePts[i] = curPts;
            curPts += static_cast<int64_t>(segInfo.samples[i].durationTicks);
        }
        if (seekFloorSec > 0.05) {
            for (size_t i = 0; i < segInfo.samples.size(); ++i) {
                double endSec = static_cast<double>(samplePts[i] + segInfo.samples[i].durationTicks) / static_cast<double>(timescale);
                if (endSec < seekFloorSec) {
                    firstIdx = (i > 0) ? (i - 1) : 0; // keep 1 pre-roll frame for clean AAC MDCT overlap-add
                } else {
                    break;
                }
            }
            seekFloorSec = 0.0;
        }

        // Queue remaining frames into worker-owned pending buffers and drain only while
        // rendererReadyForMore() is YES. Never block execLoadPlay/execSeek or command handling
        // on a paused/full AVSampleBufferAudioRenderer!
        clearPendingSamples();
        const size_t remain = clearSamples.size() - firstIdx;
        pendingClearSamples.reserve(remain);
        pendingSamplePts.reserve(remain);
        pendingSampleDurs.reserve(remain);
        pendingTimescale = timescale;
        for (size_t i = firstIdx; i < clearSamples.size(); ++i) {
            pendingClearSamples.push_back(std::move(clearSamples[i]));
            pendingSamplePts.push_back(samplePts[i]);
            pendingSampleDurs.push_back(segInfo.samples[i].durationTicks);
        }
        pendingNextIdx = 0;
        return drainPendingSamples(myGen, outErr);
    }

    bool drainPendingSamples(uint64_t myGen, std::string *outErr) {
        if (!activeFormatDesc) {
            clearPendingSamples();
            return true;
        }
        constexpr size_t kChunkFrames = 32;
        while (pendingNextIdx < pendingClearSamples.size()) {
            if (isCancelled(myGen)) {
                return false;
            }
            if (!rendererReadyForMore()) {
                return true;
            }
            const size_t cnt = std::min(kChunkFrames, pendingClearSamples.size() - pendingNextIdx);
            size_t totalBytes = 0;
            for (size_t k = 0; k < cnt; ++k) {
                totalBytes += pendingClearSamples[pendingNextIdx + k].size();
            }
            if (totalBytes == 0) {
                pendingNextIdx += cnt;
                continue;
            }

            CMBlockBufferRef blockBuf = nullptr;
            OSStatus st = CMBlockBufferCreateWithMemoryBlock(
                kCFAllocatorDefault, nullptr, totalBytes, kCFAllocatorDefault,
                nullptr, 0, totalBytes, kCMBlockBufferAssureMemoryNowFlag, &blockBuf);
            if (st != kCMBlockBufferNoErr || !blockBuf) {
                clearPendingSamples();
                if (outErr) *outErr = "cmblockbuffer_create_failed";
                return false;
            }

            std::vector<AudioStreamPacketDescription> descs(cnt);
            size_t writeOff = 0;
            for (size_t k = 0; k < cnt; ++k) {
                const auto &frame = pendingClearSamples[pendingNextIdx + k];
                st = CMBlockBufferReplaceDataBytes(frame.data(), blockBuf, writeOff, frame.size());
                if (st != kCMBlockBufferNoErr) {
                    CFRelease(blockBuf);
                    clearPendingSamples();
                    if (outErr) *outErr = "cmblockbuffer_write_failed";
                    return false;
                }
                descs[k].mStartOffset = static_cast<SInt64>(writeOff);
                uint32_t dTicks = pendingSampleDurs[pendingNextIdx + k];
                descs[k].mVariableFramesInPacket =
                    (activeAsbd.mFormatID == kAudioFormatAppleLossless && dTicks != activeAsbd.mFramesPerPacket) ? dTicks : 0;
                descs[k].mDataByteSize = static_cast<UInt32>(frame.size());
                writeOff += frame.size();
            }

            CMTime pts = CMTimeMake(pendingSamplePts[pendingNextIdx], static_cast<int32_t>(pendingTimescale));
            CMSampleBufferRef sbuf = nullptr;
            st = CMAudioSampleBufferCreateReadyWithPacketDescriptions(
                kCFAllocatorDefault,
                blockBuf,
                activeFormatDesc,
                static_cast<CMItemCount>(cnt),
                pts,
                descs.data(),
                &sbuf);
            CFRelease(blockBuf);
            if (st != noErr || !sbuf) {
                clearPendingSamples();
                if (outErr) *outErr = "cmsamplebuffer_create_failed:" + std::to_string(static_cast<int>(st));
                return false;
            }

            __block bool enqueueOk = true;
            if (!config.disableAudioOutputForTesting) {
                dispatch_sync(audioQueue, ^{
                    if (renderer) {
                        if (renderer.status == AVQueuedSampleBufferRenderingStatusFailed) {
                            enqueueOk = false;
                        } else {
                            [renderer enqueueSampleBuffer:sbuf];
                            if (renderer.status == AVQueuedSampleBufferRenderingStatusFailed) {
                                enqueueOk = false;
                            }
                        }
                    }
                });
            }
            CFRelease(sbuf);

            if (!enqueueOk) {
                logLine("AVSampleBufferAudioRenderer failed; recreating renderer");
                clearPendingSamples();
                setupAudioPipeline();
                if (outErr) *outErr = "audio_renderer_failed";
                return false;
            }
            if (config.disableAudioOutputForTesting) {
                testEnqueuedSinceFlush += cnt;
            }
            owner->enqueuedSamplesCount_.fetch_add(cnt, std::memory_order_relaxed);
            size_t lastK = pendingNextIdx + cnt - 1;
            lastEnqueuedEndSec = static_cast<double>(pendingSamplePts[lastK] + pendingSampleDurs[lastK]) /
                                 static_cast<double>(pendingTimescale);
            pendingNextIdx += cnt;
        }
        clearPendingSamples();
        return true;
    }

    bool ensureInitLoaded(const M3u8InitMap &initMap, uint64_t myGen, std::string *outErr) {
        if (!initMap.valid) {
            return activeFormatDesc != nullptr;
        }
        if (activeFormatDesc != nullptr && activeInitUrl == initMap.url &&
            activeInitRange.valid == initMap.range.valid &&
            activeInitRange.offset == initMap.range.offset &&
            activeInitRange.length == initMap.range.length) {
            return true;
        }
        std::vector<uint8_t> initBytes;
        if (!httpGet(initMap.url, initMap.range, myGen, &initBytes, outErr)) {
            return false;
        }
        Fmp4InitInfo parsed {};
        if (!parseFmp4InitSegment(initBytes.data(), initBytes.size(), &parsed)) {
            if (outErr) *outErr = "fmp4_init_parse_failed";
            return false;
        }
        AudioStreamBasicDescription asbd {};
        CMAudioFormatDescriptionRef fmt = createAudioFormatDescription(parsed, &asbd);
        if (!fmt) {
            if (outErr) *outErr = "audio_format_desc_failed:" + fourccToString(parsed.origFormat);
            return false;
        }
        releaseActiveFormatDesc();
        initInfo = std::move(parsed);
        activeAsbd = asbd;
        activeFormatDesc = fmt;
        activeInitUrl = initMap.url;
        activeInitRange = initMap.range;
        {
            std::lock_guard<std::mutex> lk(stateMu);
            lastCodec = fourccToString(initInfo.origFormat);
        }
        logLine("init loaded codec=" + fourccToString(initInfo.origFormat) +
                " scheme=" + fourccToString(initInfo.schemeType) +
                " sr=" + std::to_string(static_cast<int>(activeAsbd.mSampleRate)) +
                " ch=" + std::to_string(activeAsbd.mChannelsPerFrame));
        return true;
    }

    bool pumpOneSegment(uint64_t myGen, std::string *outErr) {
        if (nextSegmentIdx >= mediaPlaylist.segments.size()) {
            allSegmentsEnqueued = true;
            return true;
        }
        const M3u8Segment &seg = mediaPlaylist.segments[nextSegmentIdx];
        if (!ensureInitLoaded(seg.initMap, myGen, outErr)) {
            return false;
        }
        if (!ensureKeyReadyForSegment(seg.key, myGen, outErr)) {
            return false;
        }
        std::vector<uint8_t> segBytes;
        if (!httpGet(seg.url, seg.range, myGen, &segBytes, outErr)) {
            return false;
        }
        Fmp4SegmentInfo segInfo;
        if (!parseFmp4MediaSegment(segBytes.data(), segBytes.size(), initInfo, &segInfo)) {
            if (outErr) *outErr = "fmp4_media_parse_failed";
            return false;
        }
        std::vector<std::vector<uint8_t>> clearSamples;
        if (!decryptSegmentSamples(segBytes, segInfo, &clearSamples, outErr)) {
            return false;
        }
        if (!enqueueClearSamples(seg, segInfo, std::move(clearSamples), myGen, outErr)) {
            return false;
        }
        ++nextSegmentIdx;
        if (nextSegmentIdx >= mediaPlaylist.segments.size()) {
            allSegmentsEnqueued = true;
        }
        return true;
    }

    size_t findSegmentForTime(double sec) const {
        if (mediaPlaylist.segments.empty()) return 0;
        for (size_t i = 0; i < mediaPlaylist.segments.size(); ++i) {
            const auto &s = mediaPlaylist.segments[i];
            if (s.startSec + s.durationSec > sec) {
                return i;
            }
        }
        return mediaPlaylist.segments.size() - 1;
    }

    void resetTrackState() {
        trackLoaded = false;
        activeAdamId.clear();
        mediaPlaylist = M3u8Playlist{};
        activeInitUrl.clear();
        activeInitRange = M3u8ByteRange{};
        initInfo = Fmp4InitInfo{};
        releaseActiveFormatDesc();
        destroyTrackCryptoSessions();
        nextSegmentIdx = 0;
        hasOriginTicks = false;
        originTicks = 0;
        lastEnqueuedEndSec = 0.0;
        seekFloorSec = 0.0;
        allSegmentsEnqueued = false;
        clearPendingAutoFlush();
        autoFlushHistory.clear();
        clearPendingSamples();
        setPlaybackRateAndTime(false, true, 0.0);
        flushAudioOutput();
    }

    void execLoadPlay(const FairPlayTrackRequest &req, uint64_t myGen) {
        resetTrackState();
        activeAdamId = req.adamId;
        activeTrackReq = req;
        desiredPlay = req.play;
        applyAudioVolume(req.volume);
        updateSnapshot("loading");

        if (req.hlsUrl.empty()) {
            logLine("loadPlay missing hlsUrl for adamId=" + req.adamId);
            updateSnapshot("error", "missing_hls_url");
            return;
        }
        logLine("loadPlay adamId=" + req.adamId + " start=" + std::to_string(req.startTimeSec) +
                " play=" + std::string(req.play ? "1" : "0"));

        std::string err;
        std::vector<uint8_t> m3u8Bytes;
        M3u8ByteRange none;
        if (!httpGet(req.hlsUrl, none, myGen, &m3u8Bytes, &err)) {
            if (!isCancelled(myGen)) {
                logLine("m3u8 fetch failed: " + err);
                updateSnapshot("error", err);
            }
            return;
        }
        std::string m3u8Text(reinterpret_cast<const char *>(m3u8Bytes.data()), m3u8Bytes.size());
        M3u8Playlist pl = parseM3u8Playlist(m3u8Text, req.hlsUrl);
        if (pl.isMaster) {
            int varIdx = selectBestM3u8Variant(pl.variants, config.qualityPreference);
            if (varIdx < 0) {
                updateSnapshot("error", "m3u8_no_playable_variant");
                return;
            }
            const auto &v = pl.variants[static_cast<size_t>(varIdx)];
            logLine("master variant codecs=" + v.codecs + " bw=" + std::to_string(v.bandwidth));
            std::vector<uint8_t> mediaBytes;
            if (!httpGet(v.url, none, myGen, &mediaBytes, &err)) {
                if (!isCancelled(myGen)) {
                    logLine("media m3u8 fetch failed: " + err);
                    updateSnapshot("error", err);
                }
                return;
            }
            std::string mediaText(reinterpret_cast<const char *>(mediaBytes.data()), mediaBytes.size());
            pl = parseM3u8Playlist(mediaText, v.url);
        }
        if (pl.segments.empty()) {
            updateSnapshot("error", "m3u8_no_segments");
            return;
        }

        mediaPlaylist = std::move(pl);
        double clampedStart = std::max(0.0, req.startTimeSec);
        if (mediaPlaylist.totalDurationSec > 0.5 && clampedStart > mediaPlaylist.totalDurationSec - 0.5) {
            clampedStart = std::max(0.0, mediaPlaylist.totalDurationSec - 0.5);
        }
        nextSegmentIdx = findSegmentForTime(clampedStart);
        seekFloorSec = clampedStart;
        lastEnqueuedEndSec = clampedStart;

        // Fetch, decrypt, and enqueue the initial segment before starting the synchronizer clock.
        if (!pumpOneSegment(myGen, &err)) {
            if (!isCancelled(myGen)) {
                logLine("initial segment pump failed: " + err);
                updateSnapshot("error", err);
            }
            return;
        }
        if (isCancelled(myGen)) {
            return;
        }
        trackLoaded = true;
        setPlaybackRateAndTime(desiredPlay, true, clampedStart);
        updateSnapshot(desiredPlay ? "playing" : "paused");
    }

    void execSeek(double sec, uint64_t myGen) {
        if (!trackLoaded || mediaPlaylist.segments.empty()) {
            activeTrackReq.startTimeSec = std::max(0.0, sec);
            return;
        }
        double target = std::max(0.0, sec);
        if (mediaPlaylist.totalDurationSec > 0.0) {
            target = std::min(target, std::max(0.0, mediaPlaylist.totalDurationSec - 0.1));
        }
        clearPendingSamples();
        setPlaybackRateAndTime(false, true, target);
        flushAudioOutput();
        nextSegmentIdx = findSegmentForTime(target);
        seekFloorSec = target;
        lastEnqueuedEndSec = target;
        allSegmentsEnqueued = false;
        clearPendingAutoFlush();

        std::string err;
        if (!pumpOneSegment(myGen, &err)) {
            if (!isCancelled(myGen)) {
                logLine("seek segment pump failed: " + err);
                updateSnapshot("error", err);
            }
            return;
        }
        if (isCancelled(myGen)) return;
        setPlaybackRateAndTime(desiredPlay, true, target);
        updateSnapshot(desiredPlay ? "playing" : "paused");
    }

    void handleCommand(const FpCmd &cmd) {
        uint64_t curGen = generation.load(std::memory_order_acquire);
        switch (cmd.op) {
            case FpCmdOp::Warmup: {
                bool avail = probeCoreFpFairPlayAvailable(config.corefpSocketPath, 1.0);
                logLine(std::string("warmup corefp kd_fps_decrypt=") + (avail ? "ready" : "unavailable"));
                std::lock_guard<std::mutex> lk(stateMu);
                snapshot.chromeReady = avail;
                snapshot.authorized = avail;
                snapshot.updatedAt = wallNow();
                break;
            }
            case FpCmdOp::LoadPlay:
                if (cmd.gen != curGen) break; // Superseded by a newer LoadPlay/Stop/Seek
                execLoadPlay(cmd.trackReq, cmd.gen);
                break;
            case FpCmdOp::Play:
                if (cmd.gen != curGen) break;
                desiredPlay = true;
                if (trackLoaded) {
                    setPlaybackRateAndTime(true, false, 0.0);
                    updateSnapshot("playing");
                }
                break;
            case FpCmdOp::Pause:
                if (cmd.gen != curGen) break;
                desiredPlay = false;
                if (trackLoaded) {
                    setPlaybackRateAndTime(false, false, 0.0);
                    updateSnapshot("paused");
                }
                break;
            case FpCmdOp::Seek:
                if (cmd.gen != curGen) break;
                autoFlushHistory.clear();
                execSeek(cmd.seekTime, cmd.gen);
                break;
            case FpCmdOp::Volume:
                applyAudioVolume(cmd.volume);
                if (trackLoaded) {
                    updateSnapshot(desiredPlay ? "playing" : "paused");
                }
                break;
            case FpCmdOp::Stop:
                desiredPlay = false;
                resetTrackState();
                updateSnapshot("stopped");
                break;
        }
    }

    void runLoop() {
        while (!stopEvent.load(std::memory_order_acquire)) {
            FpCmd cmd;
            bool hasCmd = false;
            bool doRequeueFlush = false;
            double flushTimeSec = -1.0;
            {
                std::unique_lock<std::mutex> lk(cmdMu);
                if (cmdQueue.empty() && !needsRequeueAfterFlush) {
                    auto waitMs = (trackLoaded && hasPendingSamples() && desiredPlay)
                                      ? std::chrono::milliseconds(40)
                                      : std::chrono::milliseconds(120);
                    cmdCv.wait_for(lk, waitMs, [&] {
                        return stopEvent.load(std::memory_order_acquire) || !cmdQueue.empty() ||
                               needsRequeueAfterFlush;
                    });
                }
                if (!cmdQueue.empty()) {
                    cmd = std::move(cmdQueue.front());
                    cmdQueue.pop_front();
                    hasCmd = true;
                } else if (needsRequeueAfterFlush) {
                    doRequeueFlush = true;
                    flushTimeSec = pendingFlushTimeSec;
                    needsRequeueAfterFlush = false;
                    pendingFlushTimeSec = -1.0;
                }
            }
            if (stopEvent.load(std::memory_order_acquire)) {
                break;
            }
            if (hasCmd) {
                handleCommand(cmd);
                continue;
            }
            if (!trackLoaded) {
                continue;
            }
            uint64_t myGen = generation.load(std::memory_order_acquire);
            if (doRequeueFlush) {
                const bool usedFlushTime = (isfinite(flushTimeSec) && flushTimeSec >= 0.0);
                double cur = usedFlushTime ? flushTimeSec : currentPlaybackTime();
                if (recordAutoFlushAndCheckLoop(autoFlushHistory, monotonicNow(), cur)) {
                    logLine("audio renderer automatic flush loop detected (flushes=" +
                            std::to_string(autoFlushHistory.size()) +
                            ", mediaTime=" + std::to_string(cur) + "); aborting track");
                    trackLoaded = false;
                    desiredPlay = false;
                    clearPendingSamples();
                    setPlaybackRateAndTime(false, false, 0.0);
                    flushAudioOutput();
                    updateSnapshot("error", "audio_renderer_flush_loop");
                    continue;
                }
                logLine("audio renderer flushed automatically; requeueing from " + std::to_string(cur) +
                        (usedFlushTime ? " (flushTime)" : " (clock)"));
                execSeek(cur, myGen);
                continue;
            }
            if (hasPendingSamples()) {
                std::string err;
                if (!drainPendingSamples(myGen, &err) && !isCancelled(myGen)) {
                    logLine("background sample drain failed: " + err);
                    trackLoaded = false;
                    clearPendingSamples();
                    updateSnapshot("error", err);
                    continue;
                }
            }
            double cur = currentPlaybackTime();
            if (!hasPendingSamples() && !allSegmentsEnqueued && (lastEnqueuedEndSec - cur) < config.bufferAheadSec) {
                std::string err;
                if (!pumpOneSegment(myGen, &err) && !isCancelled(myGen)) {
                    logLine("background segment pump failed: " + err);
                    // Halt background pumping after error so we never spam duplicate SKD calls
                    // while MusicBridge handles the failure or switches to Widevine fallback.
                    trackLoaded = false;
                    clearPendingSamples();
                    updateSnapshot("error", err);
                    continue;
                }
            }
            if (allSegmentsEnqueued && !hasPendingSamples() && desiredPlay && mediaPlaylist.totalDurationSec > 0.0 &&
                cur >= mediaPlaylist.totalDurationSec - 0.15) {
                desiredPlay = false;
                setPlaybackRateAndTime(false, false, 0.0);
                updateSnapshot("ended");
            } else {
                updateSnapshot(desiredPlay ? "playing" : "paused");
            }
        }
        resetTrackState();
        destroyAllCryptoSessions();
    }

    void shutdown() {
        std::lock_guard<std::mutex> shutdownLk(shutdownMu);
        bool expected = false;
        if (!stopEvent.compare_exchange_strong(expected, true, std::memory_order_acq_rel)) {
            return;
        }
        generation.fetch_add(1, std::memory_order_acq_rel);
        cancelActiveHttpTask();
        cmdCv.notify_all();
        if (worker.joinable()) {
            worker.join();
        }
        if (httpSession) {
            [httpSession invalidateAndCancel];
            httpSession = nil;
        }
        if (!config.disableAudioOutputForTesting) {
            teardownAudioPipeline();
        }
    }
};

// ---------------------------------------------------------------------------
// MusicFairPlayController public wrapper
// ---------------------------------------------------------------------------

MusicFairPlayController::MusicFairPlayController(FairPlayConfig config)
    : impl_(std::make_unique<Impl>(this, config)), config_(std::move(config)) {}

MusicFairPlayController::~MusicFairPlayController() {
    shutdown();
}

void MusicFairPlayController::setAppFinishedLaunching(bool launched) {
    appFinishedLaunching_.store(launched, std::memory_order_release);
}

void MusicFairPlayController::warmup() {
    FpCmd cmd;
    cmd.op = FpCmdOp::Warmup;
    impl_->submit(std::move(cmd), false);
}

void MusicFairPlayController::loadPlay(const FairPlayTrackRequest &req) {
    FpCmd cmd;
    cmd.op = FpCmdOp::LoadPlay;
    cmd.trackReq = req;
    impl_->submit(std::move(cmd), /*bumpGen=*/true);
}

void MusicFairPlayController::play() {
    FpCmd cmd;
    cmd.op = FpCmdOp::Play;
    impl_->submit(std::move(cmd), false);
}

void MusicFairPlayController::pause() {
    FpCmd cmd;
    cmd.op = FpCmdOp::Pause;
    impl_->submit(std::move(cmd), false);
}

void MusicFairPlayController::seek(double timeSec) {
    FpCmd cmd;
    cmd.op = FpCmdOp::Seek;
    cmd.seekTime = timeSec;
    impl_->submit(std::move(cmd), /*bumpGen=*/true);
}

void MusicFairPlayController::setVolume(double volume) {
    FpCmd cmd;
    cmd.op = FpCmdOp::Volume;
    cmd.volume = volume;
    impl_->submit(std::move(cmd), false);
}

void MusicFairPlayController::stop() {
    FpCmd cmd;
    cmd.op = FpCmdOp::Stop;
    impl_->submit(std::move(cmd), /*bumpGen=*/true);
}

EmeStateSnapshot MusicFairPlayController::getState() const {
    std::lock_guard<std::mutex> lk(impl_->stateMu);
    return impl_->snapshot;
}

void MusicFairPlayController::shutdownSyncForTermination() noexcept {
    impl_->stopEvent.store(true, std::memory_order_release);
    impl_->generation.fetch_add(1, std::memory_order_acq_rel);
    impl_->cancelActiveHttpTask();
    impl_->cmdCv.notify_all();
}

void MusicFairPlayController::shutdown() {
    if (impl_) {
        impl_->shutdown();
    }
}

std::string MusicFairPlayController::lastCodecForTesting() const {
    std::lock_guard<std::mutex> lk(impl_->stateMu);
    return impl_->lastCodec;
}

void MusicFairPlayController::simulateAutoFlushForTesting(double flushTimeSec) {
    if (impl_) {
        impl_->notifyAutoFlush(flushTimeSec);
    }
}

} // namespace unixnu::music
