// SPDX-License-Identifier: BSD-2-Clause-Patent
// Owner runtime compatibility dylib for Apple's signed /usr/libexec/rapportd on macOS
// boards without Apple SEP/BAA hardware.
//
// Problem:
//   When primary iCloud & iCloud Keychain are signed in on a board where Apple IDS rejects
//   device registration (com.apple.private.alloy.nearby unregistered / code -3000), same-Apple-ID
//   macOS 27 AirDrop deadlocks:
//     1. AirDropNW.Discovery.Bonjour drops legacy _airdrop._tcp because peers support PIN pairing.
//     2. Same-account RPNWDiscoverySession & BLE Type 16 NearbyInfo return 0 endpoints without IDS.
//     3. RPPairing pre-pairing PairVerify (CUPairingSession labels "RPPairingClient" and
//        "RPPairingDistributedActor-*") matches iCloud-synced SameAccountDevice (RPIdentity type 2)
//        keys, suppressing the 6-digit AirDrop Code (< PairingMode AirDropUsable >) fallback.
//
// Solution (strictly scoped to /usr/libexec/rapportd + unregistered IDS + RPPairing):
//   1. Client & server RPPairing* PairVerify verification skips ONLY SameAccountDevice (type 2)
//      identities (returning kNotFoundErr = -6727) while passing through all paired/ad-hoc/friend
//      identities (Temporary=10, SessionPaired=13, AdHocPairedDevice=15, FriendDevice=6,
//      PairedDevice=8), so unpaired same-Apple-ID peers surface for 6-digit AirDrop Code pairing
//      and paired peers verify normally afterwards.
//   2. RPPairing's RPClient identity queries (getIdentitiesWithFlags:completion: /
//      getIdentitiesWithCompletion:) and RPPairing* PairVerify (sessionType 3 & 4) sign handlers
//      consistently substitute ONLY iCloud-synced Self (RPIdentity type 1) Ed25519 keys/signatures
//      with a persistent local-only Ed25519 keypair (stored locally with mode 0600, never synced
//      to iCloud Keychain) while preserving TemporarySelf (RPIdentity type 14) untouched. That way:
//        - Pre-pairing M2 is unknown to same-Apple-ID peers -> -6727 -> surfaces Tablet in AirDrop;
//        - 6-digit AirDrop Code pairing returns the matching local-only public key as AdHocPaired;
//        - All subsequent sends in BOTH directions verify against that saved AdHocPaired key
//          with zero code prompts and zero "Waiting..." stalls.
//   3. CLinkCnx-* (CompanionLink, AirPlay, HomePod — which reads RPIdentityDaemon in-process and
//      uses CLinkCnx-* labels), PairSetup (sessionType 1/2), iCloud Keychain, non-rapportd
//      processes, and boards with registered com.apple.private.alloy.nearby are 100% untouched.

#import <CoreFoundation/CoreFoundation.h>
#import <Foundation/Foundation.h>
#import <Security/Security.h>
#import <dispatch/dispatch.h>
#import <mach-o/dyld.h>
#import <objc/message.h>
#import <objc/runtime.h>
#import <os/lock.h>
#import <os/log.h>

#include <dlfcn.h>
#include <errno.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

#include <atomic>

namespace {

constexpr uint32_t kCUPairingSessionTypePairVerifyClient = 3u;
constexpr uint32_t kCUPairingSessionTypePairVerifyServer = 4u;
constexpr int kRPIdentityTypeSelf = 1;
constexpr int kRPIdentityTypeSameAccountDevice = 2;
constexpr int kRPIdentityTypeTemporarySelf = 14;
constexpr NSInteger kNotFoundErrCode = -6727;
constexpr int64_t kIdsRefreshMinIntervalNs = 15LL * NSEC_PER_SEC;

constexpr size_t kEd25519KeyLen = 32;
constexpr size_t kEd25519SigLen = 64;
constexpr size_t kLocalKeyMagicLen = 8;
constexpr size_t kLocalKeyFileLen = kLocalKeyMagicLen + kEd25519KeyLen + kEd25519KeyLen;  // 72
constexpr uint8_t kLocalKeyMagic[kLocalKeyMagicLen] = {'U', 'X', 'A', 'D', 'E', 'D', '2', '5'};
constexpr size_t kMaxObservedTempSelfPKs = 8;

constexpr char kNearbyIdsServiceName[] = "com.apple.private.alloy.nearby";
// com.apple.rapport is explicitly permitted by /System/Library/Sandbox/Profiles/com.apple.rapportd.sb.
constexpr char kDefaultPrefDomain[] = "com.apple.rapport";
constexpr char kDisablePrefKey[] = "UnixnuAirdropCompatDisabled";
constexpr char kLocalKeyDirName[] = "org.unixnu.airdrop-compat";

using VoidNoArgFn = void (*)(id, SEL);
using IdNoArgFn = id (*)(id, SEL);
using UInt32NoArgFn = uint32_t (*)(id, SEL);
using IntNoArgFn = int (*)(id, SEL);
using BoolNoArgFn = BOOL (*)(id, SEL);
using SetIdFn = void (*)(id, SEL, id);
using SignDataObjFn = NSData *(*)(id, SEL, NSData *, NSError *__autoreleasing *);
using SignDataPtrFn = BOOL (*)(id, SEL, const void *, size_t, uint8_t[64], NSError *__autoreleasing *);
using VerifySigObjFn = BOOL (*)(id, SEL, NSData *, NSData *, NSError *__autoreleasing *);
using VerifySigPtrFn = BOOL (*)(id, SEL, const void *, size_t, const void *, size_t, NSError *__autoreleasing *);
typedef NS_RETURNS_RETAINED id (*InitWithTypeFn)(__attribute__((ns_consumed)) id, SEL, int);
typedef NS_RETURNS_RETAINED id (*IdsInit1Fn)(__attribute__((ns_consumed)) id, SEL, id);
typedef NS_RETURNS_RETAINED id (*IdsInit2IdFn)(__attribute__((ns_consumed)) id, SEL, id, id);
typedef NS_RETURNS_RETAINED id (*IdsInit2BoolFn)(__attribute__((ns_consumed)) id, SEL, id, BOOL);
typedef NS_RETURNS_RETAINED id (*IdsInit3Fn)(__attribute__((ns_consumed)) id, SEL, id, id, BOOL);

using SignDataBlock = NSData * (^)(uint32_t flags, NSData *data, NSError *__autoreleasing *outError);
using VerifySignatureBlock = BOOL (^)(uint32_t flags,
                                      NSData *data,
                                      NSData *signature,
                                      NSError *__autoreleasing *outError);
using GetIdentitiesCompletionBlock = void (^)(NSArray *identities, NSError *error);
using RpClientGetIdentitiesFlagsFn = void (*)(id, SEL, unsigned int, id);
using RpClientGetIdentitiesFn = void (*)(id, SEL, id);

VoidNoArgFn g_origCuActivate = nullptr;
VerifySigObjFn g_origRpVerifySignature = nullptr;
VerifySigPtrFn g_origRpVerifySignaturePtr = nullptr;
SignDataObjFn g_origRpSignData = nullptr;
SignDataPtrFn g_origRpSignDataPtr = nullptr;
IdNoArgFn g_origRpEdPKData = nullptr;
SetIdFn g_origRpSetEdPKData = nullptr;
IdNoArgFn g_origRpEdSKData = nullptr;
RpClientGetIdentitiesFlagsFn g_origRpClientGetIdentitiesFlags = nullptr;
RpClientGetIdentitiesFn g_origRpClientGetIdentities = nullptr;
IdsInit1Fn g_origIdsInit1 = nullptr;
IdsInit2IdFn g_origIdsInit2Id = nullptr;
IdsInit2BoolFn g_origIdsInit2Bool = nullptr;
IdsInit3Fn g_origIdsInit3 = nullptr;
IdsInit2IdFn g_origIdsInit2Domain = nullptr;

std::atomic<bool> g_hooksInstalled{false};
std::atomic<bool> g_disabledByEnv{false};
std::atomic<bool> g_forceActive{false};
// -1 = uninitialized (lazily derived post-main from !isSepUnavailable()),
//  0 = unregistered (compat active),
//  1 = registered (compat stands down).
std::atomic<int> g_nearbyIdsState{-1};
std::atomic<bool> g_nearbyIdsOverride{false};
std::atomic<bool> g_probeScheduled{false};
std::atomic<int64_t> g_lastIdsRefreshNs{0};

std::atomic<uint32_t> g_sameAccountSuppressedCount{0};
std::atomic<uint32_t> g_serverLocalSignCount{0};
std::atomic<uint32_t> g_serverTempSelfPassthroughCount{0};
std::atomic<uint32_t> g_scopedSessionsCount{0};
std::atomic<uint32_t> g_rpClientSelfSubstitutedCount{0};
std::atomic<uint32_t> g_rpClientLogCount{0};

os_unfair_lock g_keyLock = OS_UNFAIR_LOCK_INIT;
os_unfair_lock g_idsLock = OS_UNFAIR_LOCK_INIT;
os_unfair_lock g_tempPkLock = OS_UNFAIR_LOCK_INIT;

uint8_t g_tempSelfPKs[kMaxObservedTempSelfPKs][kEd25519KeyLen] = {};
size_t g_tempSelfPKCount = 0;
size_t g_tempSelfPKNext = 0;

char kWrappedSessionAssocKey = 0;

struct RuntimeObjects {
    __strong id localIdentity = nil;
    __weak id observedNearbyIdsService = nil;
    __strong id fallbackNearbyIdsService = nil;
};

RuntimeObjects &runtimeObjects(void) {
    static RuntimeObjects *objs = nullptr;
    static dispatch_once_t once;
    dispatch_once(&once, ^{
        objs = new RuntimeObjects();
    });
    return *objs;
}

enum class ServerSignOutcome : uint8_t {
    None = 0,
    LocalSubstituted = 1,
    TempSelfPassthrough = 2,
    OtherRpIdentity = 3,
};

thread_local uint32_t t_rpPairingVerifyDepth = 0;
thread_local uint32_t t_rpPairingServerSignDepth = 0;
thread_local uint32_t t_internalCryptoDepth = 0;
thread_local uint32_t t_idsInitDepth = 0;
thread_local uint32_t t_rpClientGetDepth = 0;
thread_local ServerSignOutcome t_serverSignOutcome = ServerSignOutcome::None;

struct ScopedVerifyDepth {
    ScopedVerifyDepth() { ++t_rpPairingVerifyDepth; }
    ~ScopedVerifyDepth() { --t_rpPairingVerifyDepth; }
    ScopedVerifyDepth(const ScopedVerifyDepth &) = delete;
    ScopedVerifyDepth &operator=(const ScopedVerifyDepth &) = delete;
};

struct ScopedInternalCrypto {
    ScopedInternalCrypto() { ++t_internalCryptoDepth; }
    ~ScopedInternalCrypto() { --t_internalCryptoDepth; }
    ScopedInternalCrypto(const ScopedInternalCrypto &) = delete;
    ScopedInternalCrypto &operator=(const ScopedInternalCrypto &) = delete;
};

struct ScopedIdsInitDepth {
    ScopedIdsInitDepth() { ++t_idsInitDepth; }
    ~ScopedIdsInitDepth() { --t_idsInitDepth; }
    ScopedIdsInitDepth(const ScopedIdsInitDepth &) = delete;
    ScopedIdsInitDepth &operator=(const ScopedIdsInitDepth &) = delete;
};

struct ScopedRpClientGetDepth {
    ScopedRpClientGetDepth() { ++t_rpClientGetDepth; }
    ~ScopedRpClientGetDepth() { --t_rpClientGetDepth; }
    ScopedRpClientGetDepth(const ScopedRpClientGetDepth &) = delete;
    ScopedRpClientGetDepth &operator=(const ScopedRpClientGetDepth &) = delete;
};

struct ScopedServerSignScope {
    ServerSignOutcome prevOutcome = ServerSignOutcome::None;
    ScopedServerSignScope() : prevOutcome(t_serverSignOutcome) {
        t_serverSignOutcome = ServerSignOutcome::None;
        ++t_rpPairingServerSignDepth;
    }
    ~ScopedServerSignScope() {
        --t_rpPairingServerSignDepth;
        t_serverSignOutcome = prevOutcome;
    }
    ScopedServerSignScope(const ScopedServerSignScope &) = delete;
    ScopedServerSignScope &operator=(const ScopedServerSignScope &) = delete;
};

os_log_t compatLog(void) {
    static os_log_t log = nullptr;
    static dispatch_once_t once;
    dispatch_once(&once, ^{
        log = os_log_create("org.unixnu.airdrop-compat", "pairing");
    });
    return log;
}

dispatch_queue_t idsProbeQueue(void) {
    static dispatch_queue_t q = nullptr;
    static dispatch_once_t once;
    dispatch_once(&once, ^{
        q = dispatch_queue_create("org.unixnu.airdrop-compat.ids-probe", DISPATCH_QUEUE_SERIAL);
    });
    return q;
}

void secureZero(void *ptr, size_t len) {
    volatile auto *p = static_cast<volatile uint8_t *>(ptr);
    for (size_t i = 0; i < len; ++i) {
        p[i] = 0;
    }
}

int64_t monotonicNowNs(void) {
    return static_cast<int64_t>(clock_gettime_nsec_np(CLOCK_UPTIME_RAW));
}

bool isSepUnavailable(void) {
    static bool sepUnavailable = false;
    static dispatch_once_t once;
    dispatch_once(&once, ^{
        NSDictionary *attrs = @{
            (__bridge id)kSecAttrKeyType : (__bridge id)kSecAttrKeyTypeECSECPrimeRandom,
            (__bridge id)kSecAttrKeySizeInBits : @256,
            (__bridge id)kSecAttrTokenID : (__bridge id)kSecAttrTokenIDSecureEnclave,
        };
        CFErrorRef cfErr = nullptr;
        SecKeyRef probe = SecKeyCreateRandomKey((__bridge CFDictionaryRef)attrs, &cfErr);
        if (probe) {
            CFRelease(probe);
            sepUnavailable = false;
        } else {
            if (cfErr) {
                CFRelease(cfErr);
            }
            sepUnavailable = true;
        }
    });
    return sepUnavailable;
}

bool isDisabledByPreference(void) {
    const char *domainCStr = getenv("UNIXNU_AIRDROP_COMPAT_PREF_DOMAIN");
    CFStringRef domain = nullptr;
    if (domainCStr && domainCStr[0] != '\0') {
        domain = CFStringCreateWithCString(kCFAllocatorDefault, domainCStr, kCFStringEncodingUTF8);
    } else {
        domain = CFStringCreateWithCString(kCFAllocatorDefault, kDefaultPrefDomain, kCFStringEncodingUTF8);
    }
    if (!domain) {
        return false;
    }
    CFStringRef key = CFStringCreateWithCString(kCFAllocatorDefault, kDisablePrefKey, kCFStringEncodingUTF8);
    if (!key) {
        CFRelease(domain);
        return false;
    }
    CFPropertyListRef val = CFPreferencesCopyAppValue(key, domain);
    CFRelease(key);
    CFRelease(domain);
    if (!val) {
        return false;
    }
    bool disabled = false;
    if (CFGetTypeID(val) == CFBooleanGetTypeID()) {
        disabled = CFBooleanGetValue(static_cast<CFBooleanRef>(val));
    } else if (CFGetTypeID(val) == CFNumberGetTypeID()) {
        int n = 0;
        if (CFNumberGetValue(static_cast<CFNumberRef>(val), kCFNumberIntType, &n)) {
            disabled = (n != 0);
        }
    }
    CFRelease(val);
    return disabled;
}

bool isIdsServiceRegistered(id svc) {
    if (!svc) {
        return false;
    }
    SEL canSendSel = @selector(canSend);
    if ([svc respondsToSelector:canSendSel]) {
        if (reinterpret_cast<BoolNoArgFn>(objc_msgSend)(svc, canSendSel)) {
            return true;
        }
    }
    SEL devicesSel = @selector(devices);
    if ([svc respondsToSelector:devicesSel]) {
        id devs = reinterpret_cast<IdNoArgFn>(objc_msgSend)(svc, devicesSel);
        if ([devs isKindOfClass:[NSArray class]] && static_cast<NSArray *>(devs).count > 0) {
            return true;
        }
    }
    SEL accountsSel = @selector(accounts);
    if ([svc respondsToSelector:accountsSel]) {
        id accs = reinterpret_cast<IdNoArgFn>(objc_msgSend)(svc, accountsSel);
        if ([accs isKindOfClass:[NSSet class]] || [accs isKindOfClass:[NSArray class]]) {
            SEL isActiveSel = @selector(isActive);
            SEL regStatusSel = @selector(registrationStatus);
            for (id acc in accs) {
                BOOL active = [acc respondsToSelector:isActiveSel]
                                  ? reinterpret_cast<BoolNoArgFn>(objc_msgSend)(acc, isActiveSel)
                                  : NO;
                if (!active) {
                    continue;
                }
                if ([acc respondsToSelector:canSendSel] &&
                    reinterpret_cast<BoolNoArgFn>(objc_msgSend)(acc, canSendSel)) {
                    return true;
                }
                if ([acc respondsToSelector:regStatusSel] &&
                    reinterpret_cast<IntNoArgFn>(objc_msgSend)(acc, regStatusSel) == 5) {
                    return true;
                }
            }
        }
    }
    return false;
}

void refreshNearbyIdsStateAsync(bool forceNow) {
    if (g_nearbyIdsOverride.load(std::memory_order_relaxed) || g_forceActive.load(std::memory_order_relaxed)) {
        return;
    }
    int64_t now = monotonicNowNs();
    int64_t prev = g_lastIdsRefreshNs.load(std::memory_order_relaxed);
    if (!forceNow && prev != 0 && (now - prev) < kIdsRefreshMinIntervalNs) {
        return;
    }
    if (!g_lastIdsRefreshNs.compare_exchange_strong(prev, now, std::memory_order_relaxed)) {
        return;
    }
    dispatch_async(idsProbeQueue(), ^{
        @autoreleasepool {
            if (g_nearbyIdsOverride.load(std::memory_order_relaxed)) {
                return;
            }
            RuntimeObjects &objs = runtimeObjects();
            id svc = nil;
            os_unfair_lock_lock(&g_idsLock);
            svc = objs.observedNearbyIdsService;
            if (!svc) {
                svc = objs.fallbackNearbyIdsService;
            }
            os_unfair_lock_unlock(&g_idsLock);

            if (!svc && !g_probeScheduled.exchange(true, std::memory_order_relaxed)) {
                Class idsCls = objc_getClass("IDSService");
                if (!idsCls) {
                    (void)dlopen("/System/Library/PrivateFrameworks/IDS.framework/IDS", RTLD_LAZY | RTLD_LOCAL);
                    idsCls = objc_getClass("IDSService");
                }
                if (idsCls && [idsCls instancesRespondToSelector:@selector(initWithService:)]) {
                    NSString *name = [NSString stringWithUTF8String:kNearbyIdsServiceName];
                    id created = nil;
                    {
                        // Suppress observer re-entry so fallbackNearbyIdsService retains the object cleanly.
                        ScopedIdsInitDepth depthGuard;
                        created = g_origIdsInit1
                                      ? g_origIdsInit1([idsCls alloc], @selector(initWithService:), name)
                                      : reinterpret_cast<IdsInit1Fn>(objc_msgSend)(
                                            [idsCls alloc], @selector(initWithService:), name);
                    }
                    if (created) {
                        os_unfair_lock_lock(&g_idsLock);
                        if (!objs.observedNearbyIdsService && !objs.fallbackNearbyIdsService) {
                            objs.fallbackNearbyIdsService = created;
                        }
                        svc = objs.observedNearbyIdsService ?: objs.fallbackNearbyIdsService;
                        os_unfair_lock_unlock(&g_idsLock);
                    }
                }
            }
            if (!svc) {
                return;
            }
            int reg = isIdsServiceRegistered(svc) ? 1 : 0;
            int old = g_nearbyIdsState.exchange(reg, std::memory_order_acq_rel);
            if (old != reg) {
                os_log_info(compatLog(), "IDS %{public}s registration state changed: registered=%{public}s",
                            kNearbyIdsServiceName, reg ? "YES" : "NO");
            }
        }
    });
}

void observeIdsService(id svc, id serviceArg) {
    if (!svc) {
        return;
    }
    NSString *svcName = nil;
    if ([serviceArg isKindOfClass:[NSString class]]) {
        svcName = static_cast<NSString *>(serviceArg);
    } else if ([svc respondsToSelector:@selector(serviceIdentifier)]) {
        id sid = reinterpret_cast<IdNoArgFn>(objc_msgSend)(svc, @selector(serviceIdentifier));
        if ([sid isKindOfClass:[NSString class]]) {
            svcName = static_cast<NSString *>(sid);
        }
    }
    if (!svcName || ![svcName isEqualToString:@(kNearbyIdsServiceName)]) {
        return;
    }
    RuntimeObjects &objs = runtimeObjects();
    id oldFallback = nil;
    os_unfair_lock_lock(&g_idsLock);
    objs.observedNearbyIdsService = svc;
    oldFallback = objs.fallbackNearbyIdsService;
    objs.fallbackNearbyIdsService = nil;
    os_unfair_lock_unlock(&g_idsLock);
    // Release any previous fallback IDSService outside g_idsLock.
    (void)oldFallback;
    oldFallback = nil;
    refreshNearbyIdsStateAsync(true);
}

id swizzled_idsInit1(__attribute__((ns_consumed)) id self, SEL _cmd, id service) NS_RETURNS_RETAINED {
    id res = nil;
    {
        ScopedIdsInitDepth depthGuard;
        res = g_origIdsInit1 ? g_origIdsInit1(self, _cmd, service) : nil;
    }
    if (t_idsInitDepth == 0) {
        observeIdsService(res, service);
    }
    return res;
}

id swizzled_idsInit2Id(__attribute__((ns_consumed)) id self, SEL _cmd, id service, id commands) NS_RETURNS_RETAINED {
    id res = nil;
    {
        ScopedIdsInitDepth depthGuard;
        res = g_origIdsInit2Id ? g_origIdsInit2Id(self, _cmd, service, commands) : nil;
    }
    if (t_idsInitDepth == 0) {
        observeIdsService(res, service);
    }
    return res;
}

id swizzled_idsInit2Bool(__attribute__((ns_consumed)) id self, SEL _cmd, id service, BOOL manual) NS_RETURNS_RETAINED {
    id res = nil;
    {
        ScopedIdsInitDepth depthGuard;
        res = g_origIdsInit2Bool ? g_origIdsInit2Bool(self, _cmd, service, manual) : nil;
    }
    if (t_idsInitDepth == 0) {
        observeIdsService(res, service);
    }
    return res;
}

id swizzled_idsInit3(__attribute__((ns_consumed)) id self,
                     SEL _cmd,
                     id service,
                     id commands,
                     BOOL manual) NS_RETURNS_RETAINED {
    id res = nil;
    {
        ScopedIdsInitDepth depthGuard;
        res = g_origIdsInit3 ? g_origIdsInit3(self, _cmd, service, commands, manual) : nil;
    }
    if (t_idsInitDepth == 0) {
        observeIdsService(res, service);
    }
    return res;
}

id swizzled_idsInit2Domain(__attribute__((ns_consumed)) id self,
                           SEL _cmd,
                           id service,
                           id serviceDomain) NS_RETURNS_RETAINED {
    id res = nil;
    {
        ScopedIdsInitDepth depthGuard;
        res = g_origIdsInit2Domain ? g_origIdsInit2Domain(self, _cmd, service, serviceDomain) : nil;
    }
    if (t_idsInitDepth == 0) {
        observeIdsService(res, service);
    }
    return res;
}

bool isAirdropCompatActive(void) {
    if (g_disabledByEnv.load(std::memory_order_relaxed)) {
        return false;
    }
    if (isDisabledByPreference()) {
        return false;
    }
    int state = g_nearbyIdsState.load(std::memory_order_acquire);
    if (state < 0) {
        // Lazy post-main initialization (never runs inside +load):
        //   - SEP-absent board (UniXNU): assume unregistered (0) until IDS proves otherwise.
        //   - SEP-present Mac: assume registered (1, stand down) until IDS proves otherwise.
        int initial = isSepUnavailable() ? 0 : 1;
        if (g_nearbyIdsState.compare_exchange_strong(state, initial, std::memory_order_acq_rel)) {
            state = initial;
        }
    }
    return state == 0;
}

NSError *makeNotFoundError(void) {
    return [NSError errorWithDomain:NSOSStatusErrorDomain code:kNotFoundErrCode userInfo:nil];
}

void recordObservedTempSelfPK(NSData *pk) {
    if (!pk || ![pk isKindOfClass:[NSData class]] || pk.length != kEd25519KeyLen || !pk.bytes) {
        return;
    }
    const auto *bytes = static_cast<const uint8_t *>(pk.bytes);
    os_unfair_lock_lock(&g_tempPkLock);
    for (size_t i = 0; i < g_tempSelfPKCount; ++i) {
        if (memcmp(g_tempSelfPKs[i], bytes, kEd25519KeyLen) == 0) {
            os_unfair_lock_unlock(&g_tempPkLock);
            return;
        }
    }
    memcpy(g_tempSelfPKs[g_tempSelfPKNext], bytes, kEd25519KeyLen);
    g_tempSelfPKNext = (g_tempSelfPKNext + 1) % kMaxObservedTempSelfPKs;
    if (g_tempSelfPKCount < kMaxObservedTempSelfPKs) {
        ++g_tempSelfPKCount;
    }
    os_unfair_lock_unlock(&g_tempPkLock);
}

bool signatureMatchesObservedTempSelf(NSData *sig, NSData *data) {
    if (!sig || !data || sig.length != kEd25519SigLen || data.length == 0) {
        return false;
    }
    uint8_t snapshot[kMaxObservedTempSelfPKs][kEd25519KeyLen];
    size_t count = 0;
    os_unfair_lock_lock(&g_tempPkLock);
    count = g_tempSelfPKCount;
    if (count > 0) {
        memcpy(snapshot, g_tempSelfPKs, count * kEd25519KeyLen);
    }
    os_unfair_lock_unlock(&g_tempPkLock);
    if (count == 0) {
        return false;
    }
    Class rpIdCls = objc_getClass("RPIdentity");
    if (!rpIdCls) {
        return false;
    }
    ScopedInternalCrypto internalGuard;
    for (size_t i = 0; i < count; ++i) {
        NSData *pk = [NSData dataWithBytes:snapshot[i] length:kEd25519KeyLen];
        id probeId = reinterpret_cast<InitWithTypeFn>(objc_msgSend)([rpIdCls alloc], @selector(initWithType:),
                                                                   kRPIdentityTypeTemporarySelf);
        if (!probeId) {
            continue;
        }
        reinterpret_cast<SetIdFn>(objc_msgSend)(probeId, @selector(setEdPKData:), pk);
        NSError *err = nil;
        BOOL ok = g_origRpVerifySignature
                      ? g_origRpVerifySignature(probeId, @selector(verifySignature:data:error:), sig, data, &err)
                      : reinterpret_cast<VerifySigObjFn>(objc_msgSend)(
                            probeId, @selector(verifySignature:data:error:), sig, data, &err);
        if (ok) {
            return true;
        }
    }
    return false;
}

NSString *resolveLocalKeyPath(void) {
    const char *envPath = getenv("UNIXNU_AIRDROP_COMPAT_KEY_PATH");
    if (envPath && envPath[0] != '\0') {
        return [NSString stringWithUTF8String:envPath];
    }
    NSArray<NSString *> *caches = NSSearchPathForDirectoriesInDomains(NSCachesDirectory, NSUserDomainMask, YES);
    NSString *base = caches.firstObject;
    if (!base || base.length == 0) {
        return nil;
    }
    return [[base stringByAppendingPathComponent:@(kLocalKeyDirName)]
        stringByAppendingPathComponent:@"ed25519-key.bin"];
}

bool writeAllFd(int fd, const uint8_t *buf, size_t len) {
    size_t off = 0;
    while (off < len) {
        ssize_t n = write(fd, buf + off, len - off);
        if (n < 0) {
            if (errno == EINTR) {
                continue;
            }
            return false;
        }
        if (n == 0) {
            return false;
        }
        off += static_cast<size_t>(n);
    }
    return true;
}

bool readExactFile(const char *path, uint8_t *outBuf, size_t expectedLen) {
    if (!path || path[0] == '\0') {
        return false;
    }
    int fd = open(path, O_RDONLY | O_NOFOLLOW);
    if (fd < 0) {
        return false;
    }
    struct stat st;
    if (fstat(fd, &st) != 0 || !S_ISREG(st.st_mode) || static_cast<size_t>(st.st_size) != expectedLen) {
        close(fd);
        return false;
    }
    size_t off = 0;
    while (off < expectedLen) {
        ssize_t n = read(fd, outBuf + off, expectedLen - off);
        if (n < 0) {
            if (errno == EINTR) {
                continue;
            }
            close(fd);
            return false;
        }
        if (n == 0) {
            close(fd);
            return false;
        }
        off += static_cast<size_t>(n);
    }
    close(fd);
    return true;
}

bool persistLocalKeyFile(NSString *path, const uint8_t *blob, size_t len) {
    if (!path || path.length == 0 || !blob || len != kLocalKeyFileLen) {
        return false;
    }
    NSString *parent = [path stringByDeletingLastPathComponent];
    if (parent.length > 0) {
        NSError *dirErr = nil;
        [[NSFileManager defaultManager]
                   createDirectoryAtPath:parent
             withIntermediateDirectories:YES
                              attributes:@{NSFilePosixPermissions : @(0700)}
                                   error:&dirErr];
        (void)chmod(parent.fileSystemRepresentation, 0700);
    }
    NSString *tmpPath = [NSString stringWithFormat:@"%@.tmp.%d", path, static_cast<int>(getpid())];
    const char *tmpFS = tmpPath.fileSystemRepresentation;
    const char *dstFS = path.fileSystemRepresentation;
    if (!tmpFS || !dstFS) {
        return false;
    }
    int fd = open(tmpFS, O_WRONLY | O_CREAT | O_TRUNC | O_NOFOLLOW, 0600);
    if (fd < 0) {
        return false;
    }
    (void)fchmod(fd, 0600);
    bool ok = writeAllFd(fd, blob, len) && (fsync(fd) == 0);
    if (close(fd) != 0) {
        ok = false;
    }
    if (!ok) {
        (void)unlink(tmpFS);
        return false;
    }
    if (rename(tmpFS, dstFS) != 0) {
        (void)unlink(tmpFS);
        return false;
    }
    return true;
}

id buildAndVerifyRpIdentity(NSData *pk, NSData *sk) {
    if (!pk || !sk || pk.length != kEd25519KeyLen || sk.length != kEd25519KeyLen) {
        return nil;
    }
    Class rpIdCls = objc_getClass("RPIdentity");
    if (!rpIdCls) {
        (void)dlopen("/System/Library/PrivateFrameworks/Rapport.framework/Rapport", RTLD_LAZY | RTLD_LOCAL);
        rpIdCls = objc_getClass("RPIdentity");
    }
    if (!rpIdCls) {
        return nil;
    }
    ScopedInternalCrypto internalGuard;
    id ident = reinterpret_cast<InitWithTypeFn>(objc_msgSend)([rpIdCls alloc], @selector(initWithType:),
                                                              kRPIdentityTypeTemporarySelf);
    if (!ident) {
        return nil;
    }
    reinterpret_cast<SetIdFn>(objc_msgSend)(ident, @selector(setEdPKData:), pk);
    reinterpret_cast<SetIdFn>(objc_msgSend)(ident, @selector(setEdSKData:), sk);

    // Self-check that this keypair signs and verifies cleanly before trusting a persisted key file.
    static const uint8_t kProbeMsg[16] = {
        'U', 'X', 'A', 'D', 'S', 'E', 'L', 'F', 'T', 'E', 'S', 'T', '0', '0', '0', '1',
    };
    NSData *probe = [NSData dataWithBytes:kProbeMsg length:sizeof(kProbeMsg)];
    NSError *err = nil;
    NSData *sig = g_origRpSignData
                      ? g_origRpSignData(ident, @selector(signData:error:), probe, &err)
                      : reinterpret_cast<SignDataObjFn>(objc_msgSend)(ident, @selector(signData:error:), probe, &err);
    if (!sig || sig.length != kEd25519SigLen) {
        return nil;
    }
    err = nil;
    BOOL ok = g_origRpVerifySignature
                  ? g_origRpVerifySignature(ident, @selector(verifySignature:data:error:), sig, probe, &err)
                  : reinterpret_cast<VerifySigObjFn>(objc_msgSend)(ident, @selector(verifySignature:data:error:), sig,
                                                                   probe, &err);
    return ok ? ident : nil;
}

id loadOrCreateLocalIdentityLocked(void) {
    RuntimeObjects &objs = runtimeObjects();
    if (objs.localIdentity) {
        return objs.localIdentity;
    }

    NSString *keyPath = resolveLocalKeyPath();
    if (keyPath && keyPath.length > 0) {
        uint8_t fileBuf[kLocalKeyFileLen];
        if (readExactFile(keyPath.fileSystemRepresentation, fileBuf, sizeof(fileBuf))) {
            if (memcmp(fileBuf, kLocalKeyMagic, kLocalKeyMagicLen) == 0) {
                NSData *pk = [NSData dataWithBytes:fileBuf + kLocalKeyMagicLen length:kEd25519KeyLen];
                NSData *sk = [NSData dataWithBytes:fileBuf + kLocalKeyMagicLen + kEd25519KeyLen length:kEd25519KeyLen];
                secureZero(fileBuf, sizeof(fileBuf));
                id loaded = buildAndVerifyRpIdentity(pk, sk);
                if (loaded) {
                    objs.localIdentity = loaded;
                    os_log(compatLog(), "loaded persistent local-only AirDrop Ed25519 identity");
                    return objs.localIdentity;
                }
            } else {
                secureZero(fileBuf, sizeof(fileBuf));
            }
        }
    }

    Class cuIdCls = objc_getClass("CUPairingIdentity");
    if (!cuIdCls) {
        (void)dlopen("/System/Library/PrivateFrameworks/CoreUtils.framework/CoreUtils", RTLD_LAZY | RTLD_LOCAL);
        cuIdCls = objc_getClass("CUPairingIdentity");
    }
    if (!cuIdCls) {
        os_log_error(compatLog(), "CUPairingIdentity unavailable for local Ed25519 keygen");
        return nil;
    }
    id cuId = [[cuIdCls alloc] init];
    if (!cuId || ![cuId respondsToSelector:@selector(setRandomKeyPair)]) {
        return nil;
    }
    reinterpret_cast<VoidNoArgFn>(objc_msgSend)(cuId, @selector(setRandomKeyPair));
    NSData *pk = reinterpret_cast<IdNoArgFn>(objc_msgSend)(cuId, @selector(publicKey));
    NSData *sk = reinterpret_cast<IdNoArgFn>(objc_msgSend)(cuId, @selector(secretKey));
    if (![pk isKindOfClass:[NSData class]] || ![sk isKindOfClass:[NSData class]] || pk.length != kEd25519KeyLen ||
        sk.length != kEd25519KeyLen) {
        os_log_error(compatLog(), "CUPairingIdentity setRandomKeyPair returned invalid Ed25519 key lengths");
        return nil;
    }

    id created = buildAndVerifyRpIdentity(pk, sk);
    if (!created) {
        os_log_error(compatLog(), "RPIdentity self-test failed for newly generated local Ed25519 keypair");
        return nil;
    }

    if (keyPath && keyPath.length > 0) {
        uint8_t fileBuf[kLocalKeyFileLen];
        memcpy(fileBuf, kLocalKeyMagic, kLocalKeyMagicLen);
        memcpy(fileBuf + kLocalKeyMagicLen, pk.bytes, kEd25519KeyLen);
        memcpy(fileBuf + kLocalKeyMagicLen + kEd25519KeyLen, sk.bytes, kEd25519KeyLen);
        bool saved = persistLocalKeyFile(keyPath, fileBuf, sizeof(fileBuf));
        secureZero(fileBuf, sizeof(fileBuf));
        if (saved) {
            os_log(compatLog(), "generated and persisted local-only AirDrop Ed25519 identity");
        } else {
            os_log(compatLog(), "generated in-memory local-only AirDrop Ed25519 identity (persist skipped)");
        }
    }

    objs.localIdentity = created;
    return objs.localIdentity;
}

id getLocalSigningIdentity(void) {
    os_unfair_lock_lock(&g_keyLock);
    id ident = loadOrCreateLocalIdentityLocked();
    os_unfair_lock_unlock(&g_keyLock);
    return ident;
}

NSData *signWithLocalIdentity(NSData *data, NSError *__autoreleasing *outError) {
    id ident = getLocalSigningIdentity();
    if (!ident) {
        if (outError) {
            *outError = [NSError errorWithDomain:@"org.unixnu.airdrop-compat" code:1 userInfo:nil];
        }
        return nil;
    }
    ScopedInternalCrypto internalGuard;
    return g_origRpSignData
               ? g_origRpSignData(ident, @selector(signData:error:), data, outError)
               : reinterpret_cast<SignDataObjFn>(objc_msgSend)(ident, @selector(signData:error:), data, outError);
}

BOOL signPtrWithLocalIdentity(const void *dataPtr,
                              size_t dataLen,
                              uint8_t sigOut[64],
                              NSError *__autoreleasing *outError) {
    id ident = getLocalSigningIdentity();
    if (!ident) {
        if (outError) {
            *outError = [NSError errorWithDomain:@"org.unixnu.airdrop-compat" code:1 userInfo:nil];
        }
        return NO;
    }
    ScopedInternalCrypto internalGuard;
    return g_origRpSignDataPtr
               ? g_origRpSignDataPtr(ident, @selector(signDataPtr:dataLen:signatureBytes:error:), dataPtr, dataLen,
                                     sigOut, outError)
               : reinterpret_cast<SignDataPtrFn>(objc_msgSend)(
                     ident, @selector(signDataPtr:dataLen:signatureBytes:error:), dataPtr, dataLen, sigOut, outError);
}

void noteServerLocalSign(void) {
    uint32_t count = g_serverLocalSignCount.fetch_add(1, std::memory_order_relaxed) + 1;
    if (count == 1) {
        os_log(compatLog(),
               "substituted RPPairing PairVerify Self (type 1) signature with persistent local Ed25519");
    }
}

int getRpIdentityType(id rpIdentity) {
    if (!rpIdentity) {
        return 0;
    }
    return reinterpret_cast<IntNoArgFn>(objc_msgSend)(rpIdentity, @selector(type));
}

void rewriteRpClientIdentities(NSArray *identities, unsigned int flags, bool hasFlags) {
    if (!isAirdropCompatActive() || !identities || ![identities isKindOfClass:[NSArray class]] ||
        identities.count == 0) {
        return;
    }
    id localIdent = nil;
    NSData *localPk = nil;
    NSData *localSk = nil;
    uint32_t selfRewritten = 0;
    uint32_t selfWithSk = 0;
    uint32_t tempSelfObserved = 0;

    ScopedInternalCrypto internalGuard;
    for (id ident in identities) {
        if (!ident || ![ident respondsToSelector:@selector(type)]) {
            continue;
        }
        int identType = getRpIdentityType(ident);
        if (identType == kRPIdentityTypeTemporarySelf) {
            if ([ident respondsToSelector:@selector(edPKData)]) {
                id pk = g_origRpEdPKData ? g_origRpEdPKData(ident, @selector(edPKData))
                                         : reinterpret_cast<IdNoArgFn>(objc_msgSend)(ident, @selector(edPKData));
                if ([pk isKindOfClass:[NSData class]]) {
                    recordObservedTempSelfPK(static_cast<NSData *>(pk));
                    ++tempSelfObserved;
                }
            }
            continue;
        }
        if (identType != kRPIdentityTypeSelf) {
            continue;
        }
        if (!localIdent) {
            localIdent = getLocalSigningIdentity();
            if (localIdent) {
                id pkObj = g_origRpEdPKData ? g_origRpEdPKData(localIdent, @selector(edPKData))
                                            : reinterpret_cast<IdNoArgFn>(objc_msgSend)(localIdent, @selector(edPKData));
                id skObj = g_origRpEdSKData ? g_origRpEdSKData(localIdent, @selector(edSKData))
                                            : reinterpret_cast<IdNoArgFn>(objc_msgSend)(localIdent, @selector(edSKData));
                if ([pkObj isKindOfClass:[NSData class]] && static_cast<NSData *>(pkObj).length == kEd25519KeyLen &&
                    [skObj isKindOfClass:[NSData class]] && static_cast<NSData *>(skObj).length == kEd25519KeyLen) {
                    localPk = static_cast<NSData *>(pkObj);
                    localSk = static_cast<NSData *>(skObj);
                }
            }
        }
        if (!localPk || !localSk) {
            continue;
        }

        // Only replace keys that were already populated on this fresh XPC-decoded RPIdentity copy;
        // never leak localSk into a public-only query where edSKData is nil.
        bool changed = false;
        if ([ident respondsToSelector:@selector(edPKData)] && [ident respondsToSelector:@selector(setEdPKData:)]) {
            id origPk = g_origRpEdPKData ? g_origRpEdPKData(ident, @selector(edPKData))
                                         : reinterpret_cast<IdNoArgFn>(objc_msgSend)(ident, @selector(edPKData));
            if ([origPk isKindOfClass:[NSData class]] && static_cast<NSData *>(origPk).length == kEd25519KeyLen) {
                if (g_origRpSetEdPKData) {
                    g_origRpSetEdPKData(ident, @selector(setEdPKData:), localPk);
                } else {
                    reinterpret_cast<SetIdFn>(objc_msgSend)(ident, @selector(setEdPKData:), localPk);
                }
                changed = true;
            }
        }
        if ([ident respondsToSelector:@selector(edSKData)] && [ident respondsToSelector:@selector(setEdSKData:)]) {
            id origSk = g_origRpEdSKData ? g_origRpEdSKData(ident, @selector(edSKData))
                                         : reinterpret_cast<IdNoArgFn>(objc_msgSend)(ident, @selector(edSKData));
            if ([origSk isKindOfClass:[NSData class]] && static_cast<NSData *>(origSk).length == kEd25519KeyLen) {
                reinterpret_cast<SetIdFn>(objc_msgSend)(ident, @selector(setEdSKData:), localSk);
                ++selfWithSk;
                changed = true;
            }
        }
        if (changed) {
            ++selfRewritten;
            g_rpClientSelfSubstitutedCount.fetch_add(1, std::memory_order_relaxed);
        }
    }

    if (selfRewritten > 0 || tempSelfObserved > 0) {
        uint32_t logIdx = g_rpClientLogCount.fetch_add(1, std::memory_order_relaxed) + 1;
        if (logIdx <= 4) {
            os_log(compatLog(),
                   "RPClient getIdentities rewrite: hasFlags=%{public}d flags=0x%{public}x total=%{public}lu "
                   "selfSub=%{public}u selfWithSk=%{public}u tempSelfObs=%{public}u",
                   hasFlags ? 1 : 0, flags, static_cast<unsigned long>(identities.count), selfRewritten, selfWithSk,
                   tempSelfObserved);
        }
    }
}

void swizzled_rpClientGetIdentitiesFlags(id self, SEL _cmd, unsigned int flags, id completionObj) {
    if (!g_origRpClientGetIdentitiesFlags) {
        return;
    }
    if (t_rpClientGetDepth > 0 || !completionObj || !isAirdropCompatActive()) {
        ScopedRpClientGetDepth depthGuard;
        g_origRpClientGetIdentitiesFlags(self, _cmd, flags, completionObj);
        return;
    }
    GetIdentitiesCompletionBlock origCompletion = [static_cast<GetIdentitiesCompletionBlock>(completionObj) copy];
    GetIdentitiesCompletionBlock wrappedCompletion = ^(NSArray *identities, NSError *error) {
        if (!error && identities) {
            rewriteRpClientIdentities(identities, flags, true);
        }
        origCompletion(identities, error);
    };
    ScopedRpClientGetDepth depthGuard;
    g_origRpClientGetIdentitiesFlags(self, _cmd, flags, wrappedCompletion);
}

void swizzled_rpClientGetIdentities(id self, SEL _cmd, id completionObj) {
    if (!g_origRpClientGetIdentities) {
        return;
    }
    if (t_rpClientGetDepth > 0 || !completionObj || !isAirdropCompatActive()) {
        ScopedRpClientGetDepth depthGuard;
        g_origRpClientGetIdentities(self, _cmd, completionObj);
        return;
    }
    GetIdentitiesCompletionBlock origCompletion = [static_cast<GetIdentitiesCompletionBlock>(completionObj) copy];
    GetIdentitiesCompletionBlock wrappedCompletion = ^(NSArray *identities, NSError *error) {
        if (!error && identities) {
            rewriteRpClientIdentities(identities, 0u, false);
        }
        origCompletion(identities, error);
    };
    ScopedRpClientGetDepth depthGuard;
    g_origRpClientGetIdentities(self, _cmd, wrappedCompletion);
}

bool shouldSuppressVerifyIdentity(id rpIdentity) {
    return getRpIdentityType(rpIdentity) == kRPIdentityTypeSameAccountDevice;
}

BOOL swizzled_rpVerifySignature(id self, SEL _cmd, NSData *signature, NSData *data, NSError *__autoreleasing *error) {
    if (t_internalCryptoDepth == 0 && t_rpPairingVerifyDepth > 0) {
        int identType = getRpIdentityType(self);
        if (identType == kRPIdentityTypeSameAccountDevice) {
            uint32_t count = g_sameAccountSuppressedCount.fetch_add(1, std::memory_order_relaxed) + 1;
            if (count == 1) {
                os_log(compatLog(),
                       "suppressed SameAccountDevice RPIdentity match during RPPairing PairVerify -> -6727");
            }
            if (error) {
                *error = makeNotFoundError();
            }
            return NO;
        }
        BOOL ok = g_origRpVerifySignature ? g_origRpVerifySignature(self, _cmd, signature, data, error) : NO;
        if (ok && (identType == 10 || identType == 13 || identType == 15)) {
            os_log(compatLog(), "passed through paired RPIdentity type=%{public}d during RPPairing PairVerify",
                   identType);
        }
        return ok;
    }
    return g_origRpVerifySignature ? g_origRpVerifySignature(self, _cmd, signature, data, error) : NO;
}

BOOL swizzled_rpVerifySignaturePtr(id self,
                                   SEL _cmd,
                                   const void *sigPtr,
                                   size_t sigLen,
                                   const void *dataPtr,
                                   size_t dataLen,
                                   NSError *__autoreleasing *error) {
    if (t_internalCryptoDepth == 0 && t_rpPairingVerifyDepth > 0) {
        int identType = getRpIdentityType(self);
        if (identType == kRPIdentityTypeSameAccountDevice) {
            uint32_t count = g_sameAccountSuppressedCount.fetch_add(1, std::memory_order_relaxed) + 1;
            if (count == 1) {
                os_log(compatLog(),
                       "suppressed SameAccountDevice RPIdentity ptr match during RPPairing PairVerify -> -6727");
            }
            if (error) {
                *error = makeNotFoundError();
            }
            return NO;
        }
        BOOL ok = g_origRpVerifySignaturePtr
                      ? g_origRpVerifySignaturePtr(self, _cmd, sigPtr, sigLen, dataPtr, dataLen, error)
                      : NO;
        if (ok && (identType == 10 || identType == 13 || identType == 15)) {
            os_log(compatLog(), "passed through paired RPIdentity ptr type=%{public}d during RPPairing PairVerify",
                   identType);
        }
        return ok;
    }
    return g_origRpVerifySignaturePtr
               ? g_origRpVerifySignaturePtr(self, _cmd, sigPtr, sigLen, dataPtr, dataLen, error)
               : NO;
}

NSData *swizzled_rpSignData(id self, SEL _cmd, NSData *data, NSError *__autoreleasing *error) {
    if (t_internalCryptoDepth == 0 && t_rpPairingServerSignDepth > 0) {
        int identType = getRpIdentityType(self);
        if (identType == kRPIdentityTypeSelf) {
            NSError *localErr = nil;
            NSData *sig = signWithLocalIdentity(data, &localErr);
            if (sig && sig.length == kEd25519SigLen) {
                t_serverSignOutcome = ServerSignOutcome::LocalSubstituted;
                return sig;
            }
            os_log_error(compatLog(), "local Ed25519 signData failed (code=%{public}ld); falling back to original",
                         static_cast<long>(localErr ? localErr.code : -1));
            if (t_serverSignOutcome == ServerSignOutcome::None) {
                t_serverSignOutcome = ServerSignOutcome::OtherRpIdentity;
            }
        } else if (identType == kRPIdentityTypeTemporarySelf) {
            t_serverSignOutcome = ServerSignOutcome::TempSelfPassthrough;
        } else if (t_serverSignOutcome == ServerSignOutcome::None) {
            t_serverSignOutcome = ServerSignOutcome::OtherRpIdentity;
        }
    }
    return g_origRpSignData ? g_origRpSignData(self, _cmd, data, error) : nil;
}

BOOL swizzled_rpSignDataPtr(id self,
                            SEL _cmd,
                            const void *dataPtr,
                            size_t dataLen,
                            uint8_t sigOut[64],
                            NSError *__autoreleasing *error) {
    if (t_internalCryptoDepth == 0 && t_rpPairingServerSignDepth > 0) {
        int identType = getRpIdentityType(self);
        if (identType == kRPIdentityTypeSelf) {
            NSError *localErr = nil;
            if (signPtrWithLocalIdentity(dataPtr, dataLen, sigOut, &localErr)) {
                t_serverSignOutcome = ServerSignOutcome::LocalSubstituted;
                return YES;
            }
            os_log_error(compatLog(), "local Ed25519 signDataPtr failed (code=%{public}ld); falling back to original",
                         static_cast<long>(localErr ? localErr.code : -1));
            if (t_serverSignOutcome == ServerSignOutcome::None) {
                t_serverSignOutcome = ServerSignOutcome::OtherRpIdentity;
            }
        } else if (identType == kRPIdentityTypeTemporarySelf) {
            t_serverSignOutcome = ServerSignOutcome::TempSelfPassthrough;
        } else if (t_serverSignOutcome == ServerSignOutcome::None) {
            t_serverSignOutcome = ServerSignOutcome::OtherRpIdentity;
        }
    }
    return g_origRpSignDataPtr ? g_origRpSignDataPtr(self, _cmd, dataPtr, dataLen, sigOut, error) : NO;
}

id swizzled_rpEdPKData(id self, SEL _cmd) {
    if (t_internalCryptoDepth == 0 && t_rpPairingVerifyDepth > 0 && shouldSuppressVerifyIdentity(self)) {
        g_sameAccountSuppressedCount.fetch_add(1, std::memory_order_relaxed);
        return nil;
    }
    if (t_internalCryptoDepth == 0 && t_rpPairingServerSignDepth > 0 && getRpIdentityType(self) == kRPIdentityTypeSelf) {
        // Keep edPKData consistent with substituted edSKData without prematurely setting t_serverSignOutcome.
        id localIdent = getLocalSigningIdentity();
        if (localIdent && g_origRpEdPKData) {
            ScopedInternalCrypto internalGuard;
            id localPk = g_origRpEdPKData(localIdent, @selector(edPKData));
            if ([localPk isKindOfClass:[NSData class]] && static_cast<NSData *>(localPk).length == kEd25519KeyLen) {
                return localPk;
            }
        }
    }
    id pk = g_origRpEdPKData ? g_origRpEdPKData(self, _cmd) : nil;
    if (t_internalCryptoDepth == 0 && pk && getRpIdentityType(self) == kRPIdentityTypeTemporarySelf) {
        recordObservedTempSelfPK(static_cast<NSData *>(pk));
    }
    return pk;
}

void swizzled_rpSetEdPKData(id self, SEL _cmd, id pk) {
    if (g_origRpSetEdPKData) {
        g_origRpSetEdPKData(self, _cmd, pk);
    }
    if (t_internalCryptoDepth == 0 && pk && getRpIdentityType(self) == kRPIdentityTypeTemporarySelf) {
        recordObservedTempSelfPK(static_cast<NSData *>(pk));
    }
}

id swizzled_rpEdSKData(id self, SEL _cmd) {
    if (t_internalCryptoDepth == 0 && t_rpPairingServerSignDepth > 0) {
        int identType = getRpIdentityType(self);
        if (identType == kRPIdentityTypeSelf) {
            id localIdent = getLocalSigningIdentity();
            if (localIdent && g_origRpEdSKData) {
                ScopedInternalCrypto internalGuard;
                id localSk = g_origRpEdSKData(localIdent, @selector(edSKData));
                if ([localSk isKindOfClass:[NSData class]] && static_cast<NSData *>(localSk).length == kEd25519KeyLen) {
                    t_serverSignOutcome = ServerSignOutcome::LocalSubstituted;
                    return localSk;
                }
            }
            if (t_serverSignOutcome == ServerSignOutcome::None) {
                t_serverSignOutcome = ServerSignOutcome::OtherRpIdentity;
            }
        } else if (identType == kRPIdentityTypeTemporarySelf) {
            t_serverSignOutcome = ServerSignOutcome::TempSelfPassthrough;
        } else if (t_serverSignOutcome == ServerSignOutcome::None) {
            t_serverSignOutcome = ServerSignOutcome::OtherRpIdentity;
        }
    }
    return g_origRpEdSKData ? g_origRpEdSKData(self, _cmd) : nil;
}

bool isScopedRPPairingSession(id session, uint32_t *outSessionType) {
    if (!session) {
        return false;
    }
    id labelObj = reinterpret_cast<IdNoArgFn>(objc_msgSend)(session, @selector(label));
    if (![labelObj isKindOfClass:[NSString class]]) {
        return false;
    }
    NSString *label = static_cast<NSString *>(labelObj);
    if (![label hasPrefix:@"RPPairing"]) {
        return false;
    }
    uint32_t sessionType = reinterpret_cast<UInt32NoArgFn>(objc_msgSend)(session, @selector(sessionType));
    if (sessionType != kCUPairingSessionTypePairVerifyClient &&
        sessionType != kCUPairingSessionTypePairVerifyServer) {
        return false;
    }
    if (outSessionType) {
        *outSessionType = sessionType;
    }
    return true;
}

void swizzled_cuActivate(id self, SEL _cmd) {
    refreshNearbyIdsStateAsync(false);
    uint32_t sessionType = 0;
    if (isAirdropCompatActive() && isScopedRPPairingSession(self, &sessionType) &&
        !objc_getAssociatedObject(self, &kWrappedSessionAssocKey)) {
        objc_setAssociatedObject(self, &kWrappedSessionAssocKey, @YES, OBJC_ASSOCIATION_RETAIN_NONATOMIC);
        g_scopedSessionsCount.fetch_add(1, std::memory_order_relaxed);

        // 1. Wrap verifySignatureHandler for BOTH RPPairingClient (3) and RPPairingDistributedActor-* (4).
        id verifyObj = reinterpret_cast<IdNoArgFn>(objc_msgSend)(self, @selector(verifySignatureHandler));
        if (verifyObj) {
            VerifySignatureBlock origVerify = [static_cast<VerifySignatureBlock>(verifyObj) copy];
            VerifySignatureBlock wrappedVerify = ^BOOL(uint32_t flags, NSData *data, NSData *signature,
                                                       NSError *__autoreleasing *outError) {
                if (!isAirdropCompatActive()) {
                    return origVerify(flags, data, signature, outError);
                }
                ScopedVerifyDepth guard;
                return origVerify(flags, data, signature, outError);
            };
            reinterpret_cast<SetIdFn>(objc_msgSend)(self, @selector(setVerifySignatureHandler:), wrappedVerify);
        }

        // 2. Wrap signDataHandler for BOTH RPPairing* PairVerifyServer (4, M2) and PairVerifyClient
        //    (3, M3) so iCloud-synced Self (type 1) signatures consistently use our persistent
        //    local-only Ed25519 key (matching the public key returned by RPClient getIdentities
        //    during 6-digit AirDrop Code pairing) while TemporarySelf (type 14) passes through
        //    untouched. CLinkCnx-* / AirPlay / PairSetup are never scoped here.
        if (sessionType == kCUPairingSessionTypePairVerifyServer ||
            sessionType == kCUPairingSessionTypePairVerifyClient) {
            id signObj = reinterpret_cast<IdNoArgFn>(objc_msgSend)(self, @selector(signDataHandler));
            if (signObj) {
                SignDataBlock origSign = [static_cast<SignDataBlock>(signObj) copy];
                SignDataBlock wrappedSign = ^NSData *(uint32_t flags, NSData *data, NSError *__autoreleasing *outError) {
                    if (!isAirdropCompatActive() || !data || ![data isKindOfClass:[NSData class]]) {
                        return origSign(flags, data, outError);
                    }
                    ServerSignOutcome outcome = ServerSignOutcome::None;
                    NSData *origResult = nil;
                    {
                        ScopedServerSignScope scope;
                        origResult = origSign(flags, data, outError);
                        outcome = t_serverSignOutcome;
                    }
                    if (outcome == ServerSignOutcome::LocalSubstituted) {
                        noteServerLocalSign();
                        return origResult;
                    }
                    if (outcome == ServerSignOutcome::TempSelfPassthrough) {
                        uint32_t n = g_serverTempSelfPassthroughCount.fetch_add(1, std::memory_order_relaxed) + 1;
                        if (n == 1) {
                            os_log(compatLog(),
                                   "preserved TemporarySelf (type 14) signature during RPPairing PairVerify");
                        }
                        return origResult;
                    }
                    if (outcome == ServerSignOutcome::OtherRpIdentity) {
                        return origResult;
                    }
                    // Never synthesize a signature if origSign failed or returned invalid data.
                    if (!origResult || ![origResult isKindOfClass:[NSData class]] ||
                        origResult.length != kEd25519SigLen) {
                        return origResult;
                    }
                    // origSign produced a valid 64-byte signature without invoking RPIdentity sign/edSKData
                    // (e.g. signed from cached raw key bytes). Preserve TemporarySelf; replace Self.
                    if (signatureMatchesObservedTempSelf(origResult, data)) {
                        uint32_t n = g_serverTempSelfPassthroughCount.fetch_add(1, std::memory_order_relaxed) + 1;
                        if (n == 1) {
                            os_log(compatLog(),
                                   "preserved cached TemporarySelf (type 14) signature during RPPairing PairVerify");
                        }
                        return origResult;
                    }
                    NSError *localErr = nil;
                    NSData *sig = signWithLocalIdentity(data, &localErr);
                    if (sig && sig.length == kEd25519SigLen) {
                        noteServerLocalSign();
                        return sig;
                    }
                    os_log_error(compatLog(),
                                 "local-only Ed25519 fallback sign failed (code=%{public}ld); keeping original",
                                 static_cast<long>(localErr ? localErr.code : -1));
                    return origResult;
                };
                reinterpret_cast<SetIdFn>(objc_msgSend)(self, @selector(setSignDataHandler:), wrappedSign);
            }
        }
    }
    if (g_origCuActivate) {
        g_origCuActivate(self, _cmd);
    }
}

template <typename Fn>
bool swizzleMethod(Class cls, SEL sel, Fn replacement, Fn *outOriginal) {
    Method m = class_getInstanceMethod(cls, sel);
    if (!m) {
        return false;
    }
    IMP prev = method_setImplementation(m, reinterpret_cast<IMP>(replacement));
    if (outOriginal) {
        *outOriginal = reinterpret_cast<Fn>(prev);
    }
    return prev != nullptr;
}

void installIdsObserverHooks(void) {
    Class idsCls = objc_getClass("IDSService");
    if (!idsCls) {
        (void)dlopen("/System/Library/PrivateFrameworks/IDS.framework/IDS", RTLD_LAZY | RTLD_LOCAL);
        idsCls = objc_getClass("IDSService");
    }
    if (!idsCls) {
        return;
    }
    (void)swizzleMethod(idsCls, @selector(initWithService:), swizzled_idsInit1, &g_origIdsInit1);
    (void)swizzleMethod(idsCls, @selector(initWithService:commands:), swizzled_idsInit2Id, &g_origIdsInit2Id);
    (void)swizzleMethod(idsCls, @selector(initWithService:manuallyAckMessages:), swizzled_idsInit2Bool,
                        &g_origIdsInit2Bool);
    (void)swizzleMethod(idsCls, @selector(initWithService:commands:manuallyAckMessages:), swizzled_idsInit3,
                        &g_origIdsInit3);
    (void)swizzleMethod(idsCls, @selector(initWithService:serviceDomain:), swizzled_idsInit2Domain,
                        &g_origIdsInit2Domain);
}

bool installAirdropCompatHooks(void) {
    static dispatch_once_t once;
    dispatch_once(&once, ^{
        Class cuSessCls = objc_getClass("CUPairingSession");
        if (!cuSessCls) {
            (void)dlopen("/System/Library/PrivateFrameworks/CoreUtils.framework/CoreUtils", RTLD_LAZY | RTLD_LOCAL);
            cuSessCls = objc_getClass("CUPairingSession");
        }
        Class rpIdCls = objc_getClass("RPIdentity");
        if (!rpIdCls) {
            (void)dlopen("/System/Library/PrivateFrameworks/Rapport.framework/Rapport", RTLD_LAZY | RTLD_LOCAL);
            rpIdCls = objc_getClass("RPIdentity");
        }
        if (!cuSessCls || !rpIdCls) {
            os_log_error(compatLog(), "CoreUtils/Rapport pairing classes unavailable");
            return;
        }

        // Zero XPC inside +load: IDS/SEP state initializes lazily post-main in isAirdropCompatActive()
        // and updates asynchronously via IDSService observation / swizzled_cuActivate.
        bool ok = true;
        ok = swizzleMethod(cuSessCls, @selector(activate), swizzled_cuActivate, &g_origCuActivate) && ok;
        ok = swizzleMethod(rpIdCls, @selector(verifySignature:data:error:), swizzled_rpVerifySignature,
                           &g_origRpVerifySignature) &&
             ok;
        ok = swizzleMethod(rpIdCls, @selector(verifySignaturePtr:signatureLen:dataPtr:dataLen:error:),
                           swizzled_rpVerifySignaturePtr, &g_origRpVerifySignaturePtr) &&
             ok;
        ok = swizzleMethod(rpIdCls, @selector(signData:error:), swizzled_rpSignData, &g_origRpSignData) && ok;
        ok = swizzleMethod(rpIdCls, @selector(signDataPtr:dataLen:signatureBytes:error:), swizzled_rpSignDataPtr,
                           &g_origRpSignDataPtr) &&
             ok;
        ok = swizzleMethod(rpIdCls, @selector(edPKData), swizzled_rpEdPKData, &g_origRpEdPKData) && ok;
        (void)swizzleMethod(rpIdCls, @selector(setEdPKData:), swizzled_rpSetEdPKData, &g_origRpSetEdPKData);
        ok = swizzleMethod(rpIdCls, @selector(edSKData), swizzled_rpEdSKData, &g_origRpEdSKData) && ok;

        Class rpClientCls = objc_getClass("RPClient");
        if (rpClientCls) {
            (void)swizzleMethod(rpClientCls, @selector(getIdentitiesWithFlags:completion:),
                                swizzled_rpClientGetIdentitiesFlags, &g_origRpClientGetIdentitiesFlags);
            (void)swizzleMethod(rpClientCls, @selector(getIdentitiesWithCompletion:), swizzled_rpClientGetIdentities,
                                &g_origRpClientGetIdentities);
        }

        if (ok) {
            installIdsObserverHooks();
            g_hooksInstalled.store(true, std::memory_order_release);
            os_log(compatLog(), "installed rapportd same-Apple-ID AirDrop compatibility hooks");
        } else {
            os_log_error(compatLog(), "failed to install one or more rapportd AirDrop compatibility hooks");
        }
    });
    return g_hooksInstalled.load(std::memory_order_acquire);
}

bool isRapportdProcess(void) {
    const char *force = getenv("UNIXNU_AIRDROP_COMPAT_FORCE");
    if (force && strcmp(force, "1") == 0) {
        return true;
    }
    CFBundleRef mainBundle = CFBundleGetMainBundle();
    CFStringRef bundleID = mainBundle ? CFBundleGetIdentifier(mainBundle) : nullptr;
    if (bundleID && CFEqual(bundleID, CFSTR("com.apple.rapportd"))) {
        return true;
    }
    char pathBuf[1024];
    uint32_t size = sizeof(pathBuf);
    if (_NSGetExecutablePath(pathBuf, &size) == 0) {
        static const char kSuffix[] = "/rapportd";
        size_t len = strlen(pathBuf);
        size_t slen = sizeof(kSuffix) - 1;
        if (len >= slen && strcmp(pathBuf + len - slen, kSuffix) == 0) {
            return true;
        }
    }
    return false;
}

void unixnu_airdrop_compat_entry(void) {
    const char *keepEnv = getenv("UNIXNU_AIRDROP_COMPAT_KEEP_ENV");
    if (!keepEnv || strcmp(keepEnv, "1") != 0) {
        unsetenv("DYLD_INSERT_LIBRARIES");
    }
    const char *disabled = getenv("UNIXNU_AIRDROP_COMPAT_DISABLE");
    if (disabled && strcmp(disabled, "1") == 0) {
        g_disabledByEnv.store(true, std::memory_order_relaxed);
        return;
    }
    const char *forceActive = getenv("UNIXNU_AIRDROP_COMPAT_FORCE_ACTIVE");
    if (forceActive && strcmp(forceActive, "1") == 0) {
        g_forceActive.store(true, std::memory_order_relaxed);
        g_nearbyIdsOverride.store(true, std::memory_order_relaxed);
        g_nearbyIdsState.store(0, std::memory_order_release);
    }
    if (!isRapportdProcess()) {
        return;
    }
    // Keep +load strictly free of synchronous or eager XPC calls.
    (void)installAirdropCompatHooks();
}

}  // namespace

extern "C" __attribute__((visibility("default"))) int unixnu_airdrop_compat_install_for_testing(int force_active) {
    const char *disabled = getenv("UNIXNU_AIRDROP_COMPAT_DISABLE");
    g_disabledByEnv.store(disabled && strcmp(disabled, "1") == 0, std::memory_order_relaxed);
    if (force_active) {
        g_forceActive.store(true, std::memory_order_relaxed);
        g_nearbyIdsOverride.store(true, std::memory_order_relaxed);
        g_nearbyIdsState.store(0, std::memory_order_release);
    }
    return installAirdropCompatHooks() ? 1 : 0;
}

extern "C" __attribute__((visibility("default"))) void unixnu_airdrop_compat_set_nearby_ids_registered_for_testing(
    int registered) {
    g_nearbyIdsOverride.store(true, std::memory_order_relaxed);
    g_nearbyIdsState.store(registered != 0 ? 1 : 0, std::memory_order_release);
}

extern "C" __attribute__((visibility("default"))) int unixnu_airdrop_compat_evaluate_ids_service_for_testing(
    id service) {
    return isIdsServiceRegistered(service) ? 1 : 0;
}

extern "C" __attribute__((visibility("default"))) NSData *unixnu_airdrop_compat_copy_local_public_key_for_testing(
    void) {
    id ident = getLocalSigningIdentity();
    if (!ident) {
        return nil;
    }
    ScopedInternalCrypto internalGuard;
    NSData *pk = g_origRpEdPKData ? g_origRpEdPKData(ident, @selector(edPKData))
                                  : reinterpret_cast<IdNoArgFn>(objc_msgSend)(ident, @selector(edPKData));
    return [pk copy];
}

extern "C" __attribute__((visibility("default"))) void unixnu_airdrop_compat_reset_local_identity_for_testing(void) {
    RuntimeObjects &objs = runtimeObjects();
    id oldLocal = nil;
    os_unfair_lock_lock(&g_keyLock);
    oldLocal = objs.localIdentity;
    objs.localIdentity = nil;
    os_unfair_lock_unlock(&g_keyLock);
    (void)oldLocal;
    oldLocal = nil;
}

extern "C" __attribute__((visibility("default"))) uint32_t unixnu_airdrop_compat_suppressed_count_for_testing(void) {
    return g_sameAccountSuppressedCount.load(std::memory_order_relaxed);
}

extern "C" __attribute__((visibility("default"))) uint32_t unixnu_airdrop_compat_server_sign_count_for_testing(void) {
    return g_serverLocalSignCount.load(std::memory_order_relaxed);
}

extern "C" __attribute__((visibility("default"))) uint32_t unixnu_airdrop_compat_temp_self_passthrough_count_for_testing(
    void) {
    return g_serverTempSelfPassthroughCount.load(std::memory_order_relaxed);
}

extern "C" __attribute__((visibility("default"))) uint32_t unixnu_airdrop_compat_scoped_sessions_count_for_testing(
    void) {
    return g_scopedSessionsCount.load(std::memory_order_relaxed);
}

extern "C" __attribute__((visibility("default"))) uint32_t
unixnu_airdrop_compat_rpclient_self_substituted_count_for_testing(void) {
    return g_rpClientSelfSubstitutedCount.load(std::memory_order_relaxed);
}

extern "C" __attribute__((visibility("default"))) void unixnu_airdrop_compat_rewrite_rpclient_identities_for_testing(
    NSArray *identities,
    unsigned int flags) {
    rewriteRpClientIdentities(identities, flags, true);
}

extern "C" __attribute__((visibility("default"))) int unixnu_airdrop_compat_is_active_for_testing(void) {
    return isAirdropCompatActive() ? 1 : 0;
}

extern "C" __attribute__((visibility("default"))) int unixnu_airdrop_compat_hooks_installed_for_testing(void) {
    return g_hooksInstalled.load(std::memory_order_acquire) ? 1 : 0;
}

@interface UniXNUAirdropCompatBootstrap : NSObject
@end

@implementation UniXNUAirdropCompatBootstrap
+ (void)load {
    unixnu_airdrop_compat_entry();
}
@end
