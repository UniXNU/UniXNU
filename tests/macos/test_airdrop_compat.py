#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Host ASan/UBSan and arm64e packaging tests for libunixnu_airdrop_compat.dylib."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
AIRDROP_COMPAT_DIR = ROOT / "scripts/airdrop-compat"
BUILD_BOOT_RUNTIME = ROOT / "scripts/build-boot-runtime.py"
PATCH = ROOT / "profiles/os/macos-27.3-26C5035r/patches/xnu-12377/owner-compat-inject.patch"

HARNESS_MM = r"""
#import <CoreFoundation/CoreFoundation.h>
#import <Foundation/Foundation.h>
#import <dispatch/dispatch.h>
#import <objc/message.h>
#import <objc/runtime.h>

#include <assert.h>
#include <dlfcn.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>

#include <string>

extern "C" int unixnu_airdrop_compat_install_for_testing(int force_active);
extern "C" void unixnu_airdrop_compat_set_nearby_ids_registered_for_testing(int registered);
extern "C" int unixnu_airdrop_compat_evaluate_ids_service_for_testing(id service);
extern "C" NSData *unixnu_airdrop_compat_copy_local_public_key_for_testing(void);
extern "C" void unixnu_airdrop_compat_reset_local_identity_for_testing(void);
extern "C" uint32_t unixnu_airdrop_compat_suppressed_count_for_testing(void);
extern "C" uint32_t unixnu_airdrop_compat_server_sign_count_for_testing(void);
extern "C" uint32_t unixnu_airdrop_compat_temp_self_passthrough_count_for_testing(void);
extern "C" uint32_t unixnu_airdrop_compat_scoped_sessions_count_for_testing(void);
extern "C" uint32_t unixnu_airdrop_compat_rpclient_self_substituted_count_for_testing(void);
extern "C" void unixnu_airdrop_compat_rewrite_rpclient_identities_for_testing(NSArray *identities, unsigned int flags);
extern "C" int unixnu_airdrop_compat_is_active_for_testing(void);
extern "C" int unixnu_airdrop_compat_hooks_installed_for_testing(void);

@interface MockIDSAccount : NSObject
@property (nonatomic, assign) BOOL isActive;
@property (nonatomic, assign) BOOL canSend;
@property (nonatomic, assign) int registrationStatus;
@end
@implementation MockIDSAccount
@end

@interface MockIDSService : NSObject
@property (nonatomic, assign) BOOL canSend;
@property (nonatomic, copy) NSArray *devices;
@property (nonatomic, copy) NSSet *accounts;
@end
@implementation MockIDSService
@end

static id makeRpIdentity(int type) {
    Class cuIdCls = objc_getClass("CUPairingIdentity");
    Class rpIdCls = objc_getClass("RPIdentity");
    assert(cuIdCls != Nil && rpIdCls != Nil);
    id cid = [[cuIdCls alloc] init];
    ((void (*)(id, SEL))objc_msgSend)(cid, sel_registerName("setRandomKeyPair"));
    NSData *pk = ((NSData *(*)(id, SEL))objc_msgSend)(cid, sel_registerName("publicKey"));
    NSData *sk = ((NSData *(*)(id, SEL))objc_msgSend)(cid, sel_registerName("secretKey"));
    assert(pk.length == 32 && sk.length == 32);
    id rpid = ((id (*)(id, SEL, int))objc_msgSend)([rpIdCls alloc], sel_registerName("initWithType:"), type);
    ((void (*)(id, SEL, id))objc_msgSend)(rpid, sel_registerName("setEdPKData:"), pk);
    ((void (*)(id, SEL, id))objc_msgSend)(rpid, sel_registerName("setEdSKData:"), sk);
    return rpid;
}

static id makeRpVerifyOnly(int type, NSData *pk) {
    Class rpIdCls = objc_getClass("RPIdentity");
    id rpid = ((id (*)(id, SEL, int))objc_msgSend)([rpIdCls alloc], sel_registerName("initWithType:"), type);
    ((void (*)(id, SEL, id))objc_msgSend)(rpid, sel_registerName("setEdPKData:"), pk);
    return rpid;
}

struct HandshakeResult {
    long clientErrCode = -99999;
    long serverErrCode = -99999;
    bool clientSawNilEdPKOnSameAcct = false;
    bool clientSawValidEdPKOnPaired = false;
};

static HandshakeResult runPairVerify(NSString *clientLabel,
                                     NSString *serverLabel,
                                     NSArray *clientVerifyCandidates,
                                     id clientSignId,
                                     id serverSignId,
                                     NSArray *serverVerifyCandidates,
                                     bool usePtrVerify,
                                     int serverSignMode /* 0=signData, 1=signDataPtr, 2=edSKData+sign, 3=rawCached */) {
    Class cuSessCls = objc_getClass("CUPairingSession");
    assert(cuSessCls != Nil);

    dispatch_queue_t q = dispatch_queue_create("org.unixnu.test.pv", DISPATCH_QUEUE_SERIAL);
    id client = [[cuSessCls alloc] init];
    id server = [[cuSessCls alloc] init];

    ((void (*)(id, SEL, id))objc_msgSend)(client, sel_registerName("setDispatchQueue:"), q);
    ((void (*)(id, SEL, id))objc_msgSend)(server, sel_registerName("setDispatchQueue:"), q);
    ((void (*)(id, SEL, unsigned int))objc_msgSend)(client, sel_registerName("setSessionType:"), 3u);
    ((void (*)(id, SEL, unsigned int))objc_msgSend)(server, sel_registerName("setSessionType:"), 4u);
    ((void (*)(id, SEL, unsigned int))objc_msgSend)(client, sel_registerName("setFlags:"), 4u);
    ((void (*)(id, SEL, unsigned int))objc_msgSend)(server, sel_registerName("setFlags:"), 4u);
    ((void (*)(id, SEL, id))objc_msgSend)(client, sel_registerName("setLabel:"), clientLabel);
    ((void (*)(id, SEL, id))objc_msgSend)(server, sel_registerName("setLabel:"), serverLabel);

    ((void (*)(id, SEL, id))objc_msgSend)(client, sel_registerName("setSendDataHandler:"),
        ^(unsigned int flags, NSData *data) {
            (void)flags;
            ((void (*)(id, SEL, id))objc_msgSend)(server, sel_registerName("receivedData:"), data);
        });
    ((void (*)(id, SEL, id))objc_msgSend)(server, sel_registerName("setSendDataHandler:"),
        ^(unsigned int flags, NSData *data) {
            (void)flags;
            ((void (*)(id, SEL, id))objc_msgSend)(client, sel_registerName("receivedData:"), data);
        });

    // For mode 3 (rawCached), pre-extract key bytes before signDataHandler runs (simulating cached raw key bytes).
    NSData *cachedPK = nil;
    NSData *cachedSK = nil;
    if (serverSignMode == 3 && serverSignId) {
        cachedPK = ((NSData *(*)(id, SEL))objc_msgSend)(serverSignId, sel_registerName("edPKData"));
        cachedSK = ((NSData *(*)(id, SEL))objc_msgSend)(serverSignId, sel_registerName("edSKData"));
    }

    ((void (*)(id, SEL, id))objc_msgSend)(server, sel_registerName("setSignDataHandler:"),
        ^NSData *(uint32_t flags, NSData *data, NSError **outErr) {
            (void)flags;
            if (serverSignMode == 0) {
                return ((NSData *(*)(id, SEL, id, NSError **))objc_msgSend)(
                    serverSignId, sel_registerName("signData:error:"), data, outErr);
            } else if (serverSignMode == 1) {
                uint8_t sigBuf[64];
                BOOL ok = ((BOOL (*)(id, SEL, const void *, size_t, uint8_t[64], NSError **))objc_msgSend)(
                    serverSignId, sel_registerName("signDataPtr:dataLen:signatureBytes:error:"),
                    data.bytes, data.length, sigBuf, outErr);
                return ok ? [NSData dataWithBytes:sigBuf length:64] : nil;
            } else if (serverSignMode == 2) {
                NSData *pk = ((NSData *(*)(id, SEL))objc_msgSend)(serverSignId, sel_registerName("edPKData"));
                NSData *sk = ((NSData *(*)(id, SEL))objc_msgSend)(serverSignId, sel_registerName("edSKData"));
                assert(pk != nil && pk.length == 32 && sk != nil && sk.length == 32);
                Class cuIdCls = objc_getClass("CUPairingIdentity");
                id tmp = [[cuIdCls alloc] init];
                ((void (*)(id, SEL, id))objc_msgSend)(tmp, sel_registerName("setPublicKey:"), pk);
                ((void (*)(id, SEL, id))objc_msgSend)(tmp, sel_registerName("setSecretKey:"), sk);
                return ((NSData *(*)(id, SEL, id, NSError **))objc_msgSend)(
                    tmp, sel_registerName("signData:error:"), data, outErr);
            } else {
                Class cuIdCls = objc_getClass("CUPairingIdentity");
                id tmp = [[cuIdCls alloc] init];
                ((void (*)(id, SEL, id))objc_msgSend)(tmp, sel_registerName("setPublicKey:"), cachedPK);
                ((void (*)(id, SEL, id))objc_msgSend)(tmp, sel_registerName("setSecretKey:"), cachedSK);
                return ((NSData *(*)(id, SEL, id, NSError **))objc_msgSend)(
                    tmp, sel_registerName("signData:error:"), data, outErr);
            }
        });

    ((void (*)(id, SEL, id))objc_msgSend)(client, sel_registerName("setSignDataHandler:"),
        ^NSData *(uint32_t flags, NSData *data, NSError **outErr) {
            (void)flags;
            return ((NSData *(*)(id, SEL, id, NSError **))objc_msgSend)(
                clientSignId, sel_registerName("signData:error:"), data, outErr);
        });

    __block HandshakeResult res;

    ((void (*)(id, SEL, id))objc_msgSend)(client, sel_registerName("setVerifySignatureHandler:"),
        ^BOOL(uint32_t flags, NSData *data, NSData *sig, NSError **outErr) {
            (void)flags;
            for (id cand in clientVerifyCandidates) {
                int t = ((int (*)(id, SEL))objc_msgSend)(cand, sel_registerName("type"));
                NSData *pkCheck = ((NSData *(*)(id, SEL))objc_msgSend)(cand, sel_registerName("edPKData"));
                if (t == 2 && pkCheck == nil) {
                    res.clientSawNilEdPKOnSameAcct = true;
                }
                if (t != 2 && pkCheck.length == 32) {
                    res.clientSawValidEdPKOnPaired = true;
                }
                NSError *e = nil;
                BOOL ok = NO;
                if (usePtrVerify) {
                    ok = ((BOOL (*)(id, SEL, const void *, size_t, const void *, size_t, NSError **))objc_msgSend)(
                        cand, sel_registerName("verifySignaturePtr:signatureLen:dataPtr:dataLen:error:"),
                        sig.bytes, sig.length, data.bytes, data.length, &e);
                } else {
                    ok = ((BOOL (*)(id, SEL, id, id, NSError **))objc_msgSend)(
                        cand, sel_registerName("verifySignature:data:error:"), sig, data, &e);
                }
                if (ok) {
                    return YES;
                }
            }
            if (outErr) {
                *outErr = [NSError errorWithDomain:@"RPErrorDomain" code:-6727 userInfo:nil];
            }
            return NO;
        });

    ((void (*)(id, SEL, id))objc_msgSend)(server, sel_registerName("setVerifySignatureHandler:"),
        ^BOOL(uint32_t flags, NSData *data, NSData *sig, NSError **outErr) {
            (void)flags;
            for (id cand in serverVerifyCandidates) {
                NSError *e = nil;
                BOOL ok = ((BOOL (*)(id, SEL, id, id, NSError **))objc_msgSend)(
                    cand, sel_registerName("verifySignature:data:error:"), sig, data, &e);
                if (ok) {
                    return YES;
                }
            }
            if (outErr) {
                *outErr = [NSError errorWithDomain:@"RPErrorDomain" code:-6727 userInfo:nil];
            }
            return NO;
        });

    dispatch_semaphore_t clientDone = dispatch_semaphore_create(0);
    dispatch_semaphore_t serverDone = dispatch_semaphore_create(0);
    ((void (*)(id, SEL, id))objc_msgSend)(client, sel_registerName("setCompletionHandler:"), ^(NSError *err) {
        res.clientErrCode = err ? (long)err.code : 0;
        dispatch_semaphore_signal(clientDone);
    });
    ((void (*)(id, SEL, id))objc_msgSend)(server, sel_registerName("setCompletionHandler:"), ^(NSError *err) {
        res.serverErrCode = err ? (long)err.code : 0;
        dispatch_semaphore_signal(serverDone);
    });

    ((void (*)(id, SEL))objc_msgSend)(server, sel_registerName("activate"));
    ((void (*)(id, SEL))objc_msgSend)(client, sel_registerName("activate"));

    assert(dispatch_semaphore_wait(clientDone, dispatch_time(DISPATCH_TIME_NOW, 2000 * NSEC_PER_MSEC)) == 0);
    if (res.clientErrCode == 0) {
        assert(dispatch_semaphore_wait(serverDone, dispatch_time(DISPATCH_TIME_NOW, 2000 * NSEC_PER_MSEC)) == 0);
    }

    ((void (*)(id, SEL))objc_msgSend)(client, sel_registerName("invalidate"));
    ((void (*)(id, SEL))objc_msgSend)(server, sel_registerName("invalidate"));
    dispatch_sync(q, ^{});
    return res;
}

int main(int argc, char **argv) {
    @autoreleasepool {
        assert(dlopen("/System/Library/PrivateFrameworks/CoreUtils.framework/CoreUtils", RTLD_NOW | RTLD_LOCAL) !=
               nullptr);
        assert(dlopen("/System/Library/PrivateFrameworks/Rapport.framework/Rapport", RTLD_NOW | RTLD_LOCAL) != nullptr);
        assert(dlopen("/System/Library/PrivateFrameworks/IDS.framework/IDS", RTLD_NOW | RTLD_LOCAL) != nullptr);

        const char *mode = (argc >= 2) ? argv[1] : "full";

        if (strcmp(mode, "non_rapportd") == 0) {
            // +load already ran as a non-rapportd executable: DYLD_INSERT_LIBRARIES must be cleared and 0 hooks.
            assert(getenv("DYLD_INSERT_LIBRARIES") == nullptr);
            assert(unixnu_airdrop_compat_hooks_installed_for_testing() == 0);
            printf("PASS: non_rapportd_isolated\n");
            return 0;
        }

        if (strcmp(mode, "env_disabled") == 0) {
            assert(unixnu_airdrop_compat_hooks_installed_for_testing() == 0);
            assert(unixnu_airdrop_compat_is_active_for_testing() == 0);
            printf("PASS: env_disabled\n");
            return 0;
        }

        assert(unixnu_airdrop_compat_install_for_testing(1) == 1);
        assert(unixnu_airdrop_compat_hooks_installed_for_testing() == 1);
        assert(unixnu_airdrop_compat_is_active_for_testing() == 1);

        // 1. IDSService evaluation unit checks
        {
            MockIDSService *svc = [[MockIDSService alloc] init];
            svc.canSend = NO;
            svc.devices = @[];
            svc.accounts = [NSSet set];
            assert(unixnu_airdrop_compat_evaluate_ids_service_for_testing(svc) == 0);

            svc.canSend = YES;
            assert(unixnu_airdrop_compat_evaluate_ids_service_for_testing(svc) == 1);

            svc.canSend = NO;
            svc.devices = @[@"device-1"];
            assert(unixnu_airdrop_compat_evaluate_ids_service_for_testing(svc) == 1);

            svc.devices = @[];
            MockIDSAccount *inactive = [[MockIDSAccount alloc] init];
            inactive.isActive = NO;
            inactive.canSend = YES;
            inactive.registrationStatus = 5;
            svc.accounts = [NSSet setWithObject:inactive];
            assert(unixnu_airdrop_compat_evaluate_ids_service_for_testing(svc) == 0);

            MockIDSAccount *regAcc = [[MockIDSAccount alloc] init];
            regAcc.isActive = YES;
            regAcc.canSend = NO;
            regAcc.registrationStatus = 5;
            svc.accounts = [NSSet setWithObject:regAcc];
            assert(unixnu_airdrop_compat_evaluate_ids_service_for_testing(svc) == 1);
        }

        id tabletSelf = makeRpIdentity(1);        // Self
        id peerSameAcct = makeRpIdentity(2);      // SameAccountDevice
        id peerFriend = makeRpIdentity(6);        // FriendDevice
        id peerPaired = makeRpIdentity(8);        // PairedDevice
        id peerTemp = makeRpIdentity(10);         // Temporary
        id peerSession = makeRpIdentity(13);      // SessionPaired
        id tabletTempSelf = makeRpIdentity(14);   // TemporarySelf
        id peerAdHoc = makeRpIdentity(15);        // AdHocPairedDevice

        // Outside RPPairing verify, SameAccountDevice edPKData must remain intact.
        NSData *sameAcctPK = ((NSData *(*)(id, SEL))objc_msgSend)(peerSameAcct, sel_registerName("edPKData"));
        assert(sameAcctPK != nil && sameAcctPK.length == 32);

        // 2. RPPairingClient suppresses SameAccountDevice (both verifySignature: and verifySignaturePtr:) -> -6727
        {
            uint32_t supBefore = unixnu_airdrop_compat_suppressed_count_for_testing();
            HandshakeResult r1 = runPairVerify(@"RPPairingClient", @"RemoteMac", @[peerSameAcct], tabletSelf,
                                               peerSameAcct, @[tabletSelf], false, 0);
            assert(r1.clientErrCode == -6727);
            assert(r1.clientSawNilEdPKOnSameAcct);
            assert(unixnu_airdrop_compat_suppressed_count_for_testing() > supBefore);

            HandshakeResult r2 = runPairVerify(@"RPPairingClient", @"RemoteMac", @[peerSameAcct], tabletSelf,
                                               peerSameAcct, @[tabletSelf], true, 0);
            assert(r2.clientErrCode == -6727);
            assert(r2.clientSawNilEdPKOnSameAcct);
        }

        // 3. RPPairingClient passes through ALL non-SameAccountDevice paired types even with SameAccountDevice present
        //    and signs M3 symmetrically with local Ed25519 for Self (type 1) while preserving TemporarySelf (14).
        {
            NSData *localPK = unixnu_airdrop_compat_copy_local_public_key_for_testing();
            assert(localPK != nil && localPK.length == 32);
            id peerHoldingLocalPK = makeRpVerifyOnly(15, localPK);

            NSArray *pairedTypes = @[peerTemp, peerAdHoc, peerSession, peerFriend, peerPaired];
            for (id paired in pairedTypes) {
                HandshakeResult r = runPairVerify(@"RPPairingClient", @"RemotePeer", @[peerSameAcct, paired],
                                                  tabletSelf, paired, @[peerHoldingLocalPK], false, 0);
                assert(r.clientErrCode == 0);
                assert(r.serverErrCode == 0);
                assert(r.clientSawNilEdPKOnSameAcct);
                assert(r.clientSawValidEdPKOnPaired);
            }

            // RPPairingClient M3 with TemporarySelf (14) must pass through untouched
            NSData *tempSelfPK = ((NSData *(*)(id, SEL))objc_msgSend)(tabletTempSelf, sel_registerName("edPKData"));
            id peerHoldingTempSelf = makeRpVerifyOnly(15, tempSelfPK);
            uint32_t tmpBefore = unixnu_airdrop_compat_temp_self_passthrough_count_for_testing();
            HandshakeResult rTmpClient = runPairVerify(@"RPPairingClient", @"RemotePeer", @[peerSameAcct, peerAdHoc],
                                                       tabletTempSelf, peerAdHoc, @[peerHoldingTempSelf], false, 0);
            assert(rTmpClient.clientErrCode == 0 && rTmpClient.serverErrCode == 0);
            assert(unixnu_airdrop_compat_temp_self_passthrough_count_for_testing() == tmpBefore + 1);
        }

        // 4. RPPairingDistributedActor-* server local Ed25519 signing for Self (type 1) across all 4 sign modes
        {
            NSData *localPK = unixnu_airdrop_compat_copy_local_public_key_for_testing();
            assert(localPK != nil && localPK.length == 32);
            id localVerifyId = makeRpVerifyOnly(10, localPK);

            for (int signMode = 0; signMode <= 3; ++signMode) {
                uint32_t srvBefore = unixnu_airdrop_compat_server_sign_count_for_testing();
                // Remote same-Apple-ID MacBook holding ONLY Tablet's iCloud Self PK fails M2 with -6727
                HandshakeResult rSame = runPairVerify(@"RemoteMacClient", @"RPPairingDistributedActor-81208C95",
                                                      @[tabletSelf], peerSameAcct, tabletSelf, @[peerTemp], false,
                                                      signMode);
                assert(rSame.clientErrCode == -6727);
                assert(unixnu_airdrop_compat_server_sign_count_for_testing() == srvBefore + 1);

                // Peer verifying against our local-only Ed25519 public key succeeds M1-M4
                HandshakeResult rLocal = runPairVerify(@"RemotePeerClient", @"RPPairingDistributedActor-81208C95",
                                                       @[localVerifyId], peerTemp, tabletSelf, @[peerTemp], false,
                                                       signMode);
                assert(rLocal.clientErrCode == 0);
                assert(rLocal.serverErrCode == 0);
                assert(unixnu_airdrop_compat_server_sign_count_for_testing() == srvBefore + 2);
            }
        }

        // 5. RPPairingDistributedActor-* preserves TemporarySelf (type 14) signatures untouched!
        {
            NSData *tempSelfPK = ((NSData *(*)(id, SEL))objc_msgSend)(tabletTempSelf, sel_registerName("edPKData"));
            assert(tempSelfPK != nil && tempSelfPK.length == 32);
            id peerHoldingTempSelf = makeRpVerifyOnly(10, tempSelfPK);

            for (int signMode = 0; signMode <= 3; ++signMode) {
                uint32_t srvBefore = unixnu_airdrop_compat_server_sign_count_for_testing();
                uint32_t tmpBefore = unixnu_airdrop_compat_temp_self_passthrough_count_for_testing();
                HandshakeResult r = runPairVerify(@"RemotePeerClient", @"RPPairingDistributedActor-TEMP14",
                                                  @[peerHoldingTempSelf], peerTemp, tabletTempSelf, @[peerTemp], false,
                                                  signMode);
                assert(r.clientErrCode == 0);
                assert(r.serverErrCode == 0);
                assert(unixnu_airdrop_compat_server_sign_count_for_testing() == srvBefore);
                assert(unixnu_airdrop_compat_temp_self_passthrough_count_for_testing() == tmpBefore + 1);
            }
        }

        // 5b. Defect #3 regression: origSign returning nil + error must NEVER forge a signature!
        {
            uint32_t srvBefore = unixnu_airdrop_compat_server_sign_count_for_testing();
            Class cuSessCls = objc_getClass("CUPairingSession");
            dispatch_queue_t q = dispatch_queue_create("org.unixnu.test.signerr", DISPATCH_QUEUE_SERIAL);
            id client = [[cuSessCls alloc] init];
            id server = [[cuSessCls alloc] init];
            ((void (*)(id, SEL, id))objc_msgSend)(client, sel_registerName("setDispatchQueue:"), q);
            ((void (*)(id, SEL, id))objc_msgSend)(server, sel_registerName("setDispatchQueue:"), q);
            ((void (*)(id, SEL, unsigned int))objc_msgSend)(client, sel_registerName("setSessionType:"), 3u);
            ((void (*)(id, SEL, unsigned int))objc_msgSend)(server, sel_registerName("setSessionType:"), 4u);
            ((void (*)(id, SEL, unsigned int))objc_msgSend)(client, sel_registerName("setFlags:"), 4u);
            ((void (*)(id, SEL, unsigned int))objc_msgSend)(server, sel_registerName("setFlags:"), 4u);
            ((void (*)(id, SEL, id))objc_msgSend)(client, sel_registerName("setLabel:"), @"RemoteMac");
            ((void (*)(id, SEL, id))objc_msgSend)(server, sel_registerName("setLabel:"),
                                                  @"RPPairingDistributedActor-SIGNFAIL");
            ((void (*)(id, SEL, id))objc_msgSend)(client, sel_registerName("setSendDataHandler:"),
                ^(unsigned int f, NSData *d) { (void)f; ((void (*)(id, SEL, id))objc_msgSend)(server, sel_registerName("receivedData:"), d); });
            ((void (*)(id, SEL, id))objc_msgSend)(server, sel_registerName("setSendDataHandler:"),
                ^(unsigned int f, NSData *d) { (void)f; ((void (*)(id, SEL, id))objc_msgSend)(client, sel_registerName("receivedData:"), d); });
            ((void (*)(id, SEL, id))objc_msgSend)(server, sel_registerName("setSignDataHandler:"),
                ^NSData *(uint32_t f, NSData *d, NSError **outErr) {
                    (void)f; (void)d;
                    if (outErr) {
                        *outErr = [NSError errorWithDomain:NSOSStatusErrorDomain code:-6742 userInfo:nil];
                    }
                    return nil;
                });
            __block long cliErr = 0;
            dispatch_semaphore_t cliDone = dispatch_semaphore_create(0);
            ((void (*)(id, SEL, id))objc_msgSend)(server, sel_registerName("setCompletionHandler:"), ^(NSError *e) { (void)e; });
            ((void (*)(id, SEL, id))objc_msgSend)(client, sel_registerName("setCompletionHandler:"), ^(NSError *e) {
                cliErr = e ? (long)e.code : 0;
                dispatch_semaphore_signal(cliDone);
            });
            ((void (*)(id, SEL))objc_msgSend)(server, sel_registerName("activate"));
            // Also directly verify wrapped signDataHandler preserves nil return & exact -6742 error
            id wrappedS = ((id (*)(id, SEL))objc_msgSend)(server, sel_registerName("signDataHandler"));
            NSError *directErr = nil;
            NSData *directSig = ((NSData * (^)(uint32_t, NSData *, NSError **))wrappedS)(
                4u, [@"fail-check" dataUsingEncoding:NSUTF8StringEncoding], &directErr);
            assert(directSig == nil);
            assert(directErr != nil && directErr.code == -6742);
            // Live handshake: server sends TLV error M2 -> client fails (must NOT succeed with a forged sig)
            ((void (*)(id, SEL))objc_msgSend)(client, sel_registerName("activate"));
            assert(dispatch_semaphore_wait(cliDone, dispatch_time(DISPATCH_TIME_NOW, 2000 * NSEC_PER_MSEC)) == 0);
            assert(cliErr != 0);
            assert(unixnu_airdrop_compat_server_sign_count_for_testing() == srvBefore);
            ((void (*)(id, SEL))objc_msgSend)(client, sel_registerName("invalidate"));
            ((void (*)(id, SEL))objc_msgSend)(server, sel_registerName("invalidate"));
            dispatch_sync(q, ^{});
        }

        // 5c. Defect #4 regressions:
        //   (a) Reading [tabletSelf edPKData] then signing from cached raw Self SK must STILL substitute local Ed25519!
        //   (b) Signing with TemporarySelf (14) then reading [tabletSelf edPKData] must STILL preserve TempSelfPassthrough!
        {
            NSData *rawSelfPK = ((NSData *(*)(id, SEL))objc_msgSend)(tabletSelf, sel_registerName("edPKData"));
            NSData *rawSelfSK = ((NSData *(*)(id, SEL))objc_msgSend)(tabletSelf, sel_registerName("edSKData"));
            NSData *localPK = unixnu_airdrop_compat_copy_local_public_key_for_testing();
            NSData *tempSelfPK = ((NSData *(*)(id, SEL))objc_msgSend)(tabletTempSelf, sel_registerName("edPKData"));
            id localVerifyId = makeRpVerifyOnly(10, localPK);
            id tempVerifyId = makeRpVerifyOnly(10, tempSelfPK);

            // Subcase (a)
            uint32_t srvBefore = unixnu_airdrop_compat_server_sign_count_for_testing();
            Class cuSessCls = objc_getClass("CUPairingSession");
            dispatch_queue_t q = dispatch_queue_create("org.unixnu.test.pkonly", DISPATCH_QUEUE_SERIAL);
            id client = [[cuSessCls alloc] init];
            id server = [[cuSessCls alloc] init];
            ((void (*)(id, SEL, id))objc_msgSend)(client, sel_registerName("setDispatchQueue:"), q);
            ((void (*)(id, SEL, id))objc_msgSend)(server, sel_registerName("setDispatchQueue:"), q);
            ((void (*)(id, SEL, unsigned int))objc_msgSend)(client, sel_registerName("setSessionType:"), 3u);
            ((void (*)(id, SEL, unsigned int))objc_msgSend)(server, sel_registerName("setSessionType:"), 4u);
            ((void (*)(id, SEL, unsigned int))objc_msgSend)(client, sel_registerName("setFlags:"), 4u);
            ((void (*)(id, SEL, unsigned int))objc_msgSend)(server, sel_registerName("setFlags:"), 4u);
            ((void (*)(id, SEL, id))objc_msgSend)(client, sel_registerName("setLabel:"), @"RemotePeer");
            ((void (*)(id, SEL, id))objc_msgSend)(server, sel_registerName("setLabel:"),
                                                  @"RPPairingDistributedActor-PKONLY");
            ((void (*)(id, SEL, id))objc_msgSend)(client, sel_registerName("setSendDataHandler:"),
                ^(unsigned int f, NSData *d) { (void)f; ((void (*)(id, SEL, id))objc_msgSend)(server, sel_registerName("receivedData:"), d); });
            ((void (*)(id, SEL, id))objc_msgSend)(server, sel_registerName("setSendDataHandler:"),
                ^(unsigned int f, NSData *d) { (void)f; ((void (*)(id, SEL, id))objc_msgSend)(client, sel_registerName("receivedData:"), d); });
            ((void (*)(id, SEL, id))objc_msgSend)(server, sel_registerName("setSignDataHandler:"),
                ^NSData *(uint32_t f, NSData *d, NSError **outErr) {
                    (void)f;
                    // Read edPKData on Self (1), then sign with cached raw Self keypair (never touching edSKData/signData)
                    (void)((NSData *(*)(id, SEL))objc_msgSend)(tabletSelf, sel_registerName("edPKData"));
                    Class cuIdCls = objc_getClass("CUPairingIdentity");
                    id tmp = [[cuIdCls alloc] init];
                    ((void (*)(id, SEL, id))objc_msgSend)(tmp, sel_registerName("setPublicKey:"), rawSelfPK);
                    ((void (*)(id, SEL, id))objc_msgSend)(tmp, sel_registerName("setSecretKey:"), rawSelfSK);
                    return ((NSData *(*)(id, SEL, id, NSError **))objc_msgSend)(
                        tmp, sel_registerName("signData:error:"), d, outErr);
                });
            ((void (*)(id, SEL, id))objc_msgSend)(client, sel_registerName("setVerifySignatureHandler:"),
                ^BOOL(uint32_t f, NSData *d, NSData *s, NSError **outErr) {
                    (void)f;
                    return ((BOOL (*)(id, SEL, id, id, NSError **))objc_msgSend)(
                        localVerifyId, sel_registerName("verifySignature:data:error:"), s, d, outErr);
                });
            ((void (*)(id, SEL, id))objc_msgSend)(client, sel_registerName("setSignDataHandler:"),
                ^NSData *(uint32_t f, NSData *d, NSError **outErr) {
                    (void)f;
                    return ((NSData *(*)(id, SEL, id, NSError **))objc_msgSend)(
                        peerTemp, sel_registerName("signData:error:"), d, outErr);
                });
            ((void (*)(id, SEL, id))objc_msgSend)(server, sel_registerName("setVerifySignatureHandler:"),
                ^BOOL(uint32_t f, NSData *d, NSData *s, NSError **outErr) {
                    (void)f;
                    return ((BOOL (*)(id, SEL, id, id, NSError **))objc_msgSend)(
                        peerTemp, sel_registerName("verifySignature:data:error:"), s, d, outErr);
                });
            __block long cErr = -1, sErr = -1;
            dispatch_semaphore_t done = dispatch_semaphore_create(0);
            __block int cnt = 0;
            ((void (*)(id, SEL, id))objc_msgSend)(client, sel_registerName("setCompletionHandler:"), ^(NSError *e) {
                cErr = e ? (long)e.code : 0;
                if (++cnt == 2) dispatch_semaphore_signal(done);
            });
            ((void (*)(id, SEL, id))objc_msgSend)(server, sel_registerName("setCompletionHandler:"), ^(NSError *e) {
                sErr = e ? (long)e.code : 0;
                if (++cnt == 2) dispatch_semaphore_signal(done);
            });
            ((void (*)(id, SEL))objc_msgSend)(server, sel_registerName("activate"));
            ((void (*)(id, SEL))objc_msgSend)(client, sel_registerName("activate"));
            assert(dispatch_semaphore_wait(done, dispatch_time(DISPATCH_TIME_NOW, 2000 * NSEC_PER_MSEC)) == 0);
            assert(cErr == 0 && sErr == 0);
            assert(unixnu_airdrop_compat_server_sign_count_for_testing() == srvBefore + 1);
            ((void (*)(id, SEL))objc_msgSend)(client, sel_registerName("invalidate"));
            ((void (*)(id, SEL))objc_msgSend)(server, sel_registerName("invalidate"));
            dispatch_sync(q, ^{});

            // Subcase (b): TemporarySelf sign followed by [tabletSelf edPKData] read preserves TempSelfPassthrough
            uint32_t srvBeforeB = unixnu_airdrop_compat_server_sign_count_for_testing();
            uint32_t tmpBeforeB = unixnu_airdrop_compat_temp_self_passthrough_count_for_testing();
            id clientB = [[cuSessCls alloc] init];
            id serverB = [[cuSessCls alloc] init];
            ((void (*)(id, SEL, id))objc_msgSend)(clientB, sel_registerName("setDispatchQueue:"), q);
            ((void (*)(id, SEL, id))objc_msgSend)(serverB, sel_registerName("setDispatchQueue:"), q);
            ((void (*)(id, SEL, unsigned int))objc_msgSend)(clientB, sel_registerName("setSessionType:"), 3u);
            ((void (*)(id, SEL, unsigned int))objc_msgSend)(serverB, sel_registerName("setSessionType:"), 4u);
            ((void (*)(id, SEL, unsigned int))objc_msgSend)(clientB, sel_registerName("setFlags:"), 4u);
            ((void (*)(id, SEL, unsigned int))objc_msgSend)(serverB, sel_registerName("setFlags:"), 4u);
            ((void (*)(id, SEL, id))objc_msgSend)(clientB, sel_registerName("setLabel:"), @"RemotePeerB");
            ((void (*)(id, SEL, id))objc_msgSend)(serverB, sel_registerName("setLabel:"),
                                                  @"RPPairingDistributedActor-TEMPPK");
            ((void (*)(id, SEL, id))objc_msgSend)(clientB, sel_registerName("setSendDataHandler:"),
                ^(unsigned int f, NSData *d) { (void)f; ((void (*)(id, SEL, id))objc_msgSend)(serverB, sel_registerName("receivedData:"), d); });
            ((void (*)(id, SEL, id))objc_msgSend)(serverB, sel_registerName("setSendDataHandler:"),
                ^(unsigned int f, NSData *d) { (void)f; ((void (*)(id, SEL, id))objc_msgSend)(clientB, sel_registerName("receivedData:"), d); });
            ((void (*)(id, SEL, id))objc_msgSend)(serverB, sel_registerName("setSignDataHandler:"),
                ^NSData *(uint32_t f, NSData *d, NSError **outErr) {
                    (void)f;
                    NSData *sig = ((NSData *(*)(id, SEL, id, NSError **))objc_msgSend)(
                        tabletTempSelf, sel_registerName("signData:error:"), d, outErr);
                    // Subsequent edPKData read on Self must NOT clobber TempSelfPassthrough!
                    (void)((NSData *(*)(id, SEL))objc_msgSend)(tabletSelf, sel_registerName("edPKData"));
                    return sig;
                });
            ((void (*)(id, SEL, id))objc_msgSend)(clientB, sel_registerName("setVerifySignatureHandler:"),
                ^BOOL(uint32_t f, NSData *d, NSData *s, NSError **outErr) {
                    (void)f;
                    return ((BOOL (*)(id, SEL, id, id, NSError **))objc_msgSend)(
                        tempVerifyId, sel_registerName("verifySignature:data:error:"), s, d, outErr);
                });
            ((void (*)(id, SEL, id))objc_msgSend)(clientB, sel_registerName("setSignDataHandler:"),
                ^NSData *(uint32_t f, NSData *d, NSError **outErr) {
                    (void)f;
                    return ((NSData *(*)(id, SEL, id, NSError **))objc_msgSend)(
                        peerTemp, sel_registerName("signData:error:"), d, outErr);
                });
            ((void (*)(id, SEL, id))objc_msgSend)(serverB, sel_registerName("setVerifySignatureHandler:"),
                ^BOOL(uint32_t f, NSData *d, NSData *s, NSError **outErr) {
                    (void)f;
                    return ((BOOL (*)(id, SEL, id, id, NSError **))objc_msgSend)(
                        peerTemp, sel_registerName("verifySignature:data:error:"), s, d, outErr);
                });
            __block long cErrB = -1, sErrB = -1;
            dispatch_semaphore_t doneB = dispatch_semaphore_create(0);
            __block int cntB = 0;
            ((void (*)(id, SEL, id))objc_msgSend)(clientB, sel_registerName("setCompletionHandler:"), ^(NSError *e) {
                cErrB = e ? (long)e.code : 0;
                if (++cntB == 2) dispatch_semaphore_signal(doneB);
            });
            ((void (*)(id, SEL, id))objc_msgSend)(serverB, sel_registerName("setCompletionHandler:"), ^(NSError *e) {
                sErrB = e ? (long)e.code : 0;
                if (++cntB == 2) dispatch_semaphore_signal(doneB);
            });
            ((void (*)(id, SEL))objc_msgSend)(serverB, sel_registerName("activate"));
            ((void (*)(id, SEL))objc_msgSend)(clientB, sel_registerName("activate"));
            assert(dispatch_semaphore_wait(doneB, dispatch_time(DISPATCH_TIME_NOW, 2000 * NSEC_PER_MSEC)) == 0);
            assert(cErrB == 0 && sErrB == 0);
            assert(unixnu_airdrop_compat_server_sign_count_for_testing() == srvBeforeB);
            assert(unixnu_airdrop_compat_temp_self_passthrough_count_for_testing() == tmpBeforeB + 1);
            ((void (*)(id, SEL))objc_msgSend)(clientB, sel_registerName("invalidate"));
            ((void (*)(id, SEL))objc_msgSend)(serverB, sel_registerName("invalidate"));
            dispatch_sync(q, ^{});
        }

        // 5d. Exception-safety regression: ObjC @throw inside verifySignatureHandler & signDataHandler must unwind RAII TLS!
        {
            Class cuSessCls = objc_getClass("CUPairingSession");
            id s1 = [[cuSessCls alloc] init];
            ((void (*)(id, SEL, unsigned int))objc_msgSend)(s1, sel_registerName("setSessionType:"), 4u);
            ((void (*)(id, SEL, id))objc_msgSend)(s1, sel_registerName("setLabel:"), @"RPPairingDistributedActor-THROW");
            ((void (*)(id, SEL, id))objc_msgSend)(s1, sel_registerName("setVerifySignatureHandler:"),
                ^BOOL(uint32_t f, NSData *d, NSData *s, NSError **e) {
                    (void)f; (void)d; (void)s; (void)e;
                    @throw [NSException exceptionWithName:@"TestVerifyThrow" reason:@"raii" userInfo:nil];
                });
            ((void (*)(id, SEL, id))objc_msgSend)(s1, sel_registerName("setSignDataHandler:"),
                ^NSData *(uint32_t f, NSData *d, NSError **e) {
                    (void)f; (void)d; (void)e;
                    @throw [NSException exceptionWithName:@"TestSignThrow" reason:@"raii" userInfo:nil];
                });
            // Activate wraps both blocks; then invoke the wrapped blocks directly inside @try/@catch.
            ((void (*)(id, SEL))objc_msgSend)(s1, sel_registerName("activate"));
            id wrappedV = ((id (*)(id, SEL))objc_msgSend)(s1, sel_registerName("verifySignatureHandler"));
            id wrappedS = ((id (*)(id, SEL))objc_msgSend)(s1, sel_registerName("signDataHandler"));
            BOOL caughtV = NO;
            @try {
                ((BOOL (^)(uint32_t, NSData *, NSData *, NSError **))wrappedV)(0, [NSData data], [NSData data], nullptr);
            } @catch (NSException *ex) {
                caughtV = [ex.name isEqualToString:@"TestVerifyThrow"];
            }
            assert(caughtV);
            BOOL caughtS = NO;
            @try {
                NSData *msg = [@"throw-test" dataUsingEncoding:NSUTF8StringEncoding];
                (void)((NSData * (^)(uint32_t, NSData *, NSError **))wrappedS)(0, msg, nullptr);
            } @catch (NSException *ex) {
                caughtS = [ex.name isEqualToString:@"TestSignThrow"];
            }
            assert(caughtS);
            ((void (*)(id, SEL))objc_msgSend)(s1, sel_registerName("invalidate"));

            // Verify zero leaked TLS depth: SameAccountDevice edPKData & Self signData behave natively!
            NSData *pkAfter = ((NSData *(*)(id, SEL))objc_msgSend)(peerSameAcct, sel_registerName("edPKData"));
            assert(pkAfter != nil && pkAfter.length == 32);
            NSData *probeData = [@"post-throw-check" dataUsingEncoding:NSUTF8StringEncoding];
            NSError *sigErr = nil;
            NSData *selfSig = ((NSData *(*)(id, SEL, id, NSError **))objc_msgSend)(
                tabletSelf, sel_registerName("signData:error:"), probeData, &sigErr);
            assert(selfSig != nil && selfSig.length == 64 && sigErr == nil);
            BOOL selfOk = ((BOOL (*)(id, SEL, id, id, NSError **))objc_msgSend)(
                tabletSelf, sel_registerName("verifySignature:data:error:"), selfSig, probeData, &sigErr);
            assert(selfOk == YES);
        }

        // 5e. End-to-end 2-round Same-Apple-ID lifecycle via RPClient getIdentities:
        //   - Round 1 (unpaired): MacBook holding only iCloud Self PK fails M2 with -6727 -> triggers 6-digit Code;
        //   - 6-digit Code: Tablet RPPairing returns RPClient-fetched Self PK -> MacBook saves it as AdHocPairedDevice;
        //   - Round 2 (post-pairing, 2nd+ send): BOTH MacBook -> Tablet (PairVerifyServer M2) AND Tablet -> MacBook
        //     (PairVerifyClient M3) succeed without re-entering 6-digit Code, while public-only Self never leaks SK,
        //     TemporarySelf (14) stays untouched, and in-process CLinkCnx-* Self stays iCloud-original.
        {
            NSData *localPK = unixnu_airdrop_compat_copy_local_public_key_for_testing();
            assert(localPK != nil && localPK.length == 32);

            id xpcSelfCopy = makeRpIdentity(1);       // fresh XPC-decoded copy with PK + SK
            NSData *origIcloudSelfPK = [((NSData *(*)(id, SEL))objc_msgSend)(xpcSelfCopy, sel_registerName("edPKData")) copy];
            NSData *origIcloudSelfSK = [((NSData *(*)(id, SEL))objc_msgSend)(xpcSelfCopy, sel_registerName("edSKData")) copy];
            id xpcSelfPubOnly = makeRpVerifyOnly(1, origIcloudSelfPK);  // edSKData == nil
            id xpcTempSelf = makeRpIdentity(14);
            NSData *origTempSelfPK = [((NSData *(*)(id, SEL))objc_msgSend)(xpcTempSelf, sel_registerName("edPKData")) copy];
            id xpcPeerSameAcct = makeRpVerifyOnly(2, sameAcctPK);

            uint32_t subBefore = unixnu_airdrop_compat_rpclient_self_substituted_count_for_testing();
            NSArray *returned = @[xpcSelfCopy, xpcSelfPubOnly, xpcTempSelf, xpcPeerSameAcct];
            unixnu_airdrop_compat_rewrite_rpclient_identities_for_testing(returned, 0x1u);
            assert(unixnu_airdrop_compat_rpclient_self_substituted_count_for_testing() == subBefore + 2);

            // Full Self copy has localPK + localSK; public-only Self has localPK and nil SK (no SK leak!).
            NSData *rewrittenPK = ((NSData *(*)(id, SEL))objc_msgSend)(xpcSelfCopy, sel_registerName("edPKData"));
            NSData *rewrittenSK = ((NSData *(*)(id, SEL))objc_msgSend)(xpcSelfCopy, sel_registerName("edSKData"));
            assert([rewrittenPK isEqualToData:localPK]);
            assert(rewrittenSK != nil && rewrittenSK.length == 32 && ![rewrittenSK isEqualToData:origIcloudSelfSK]);

            NSData *pubOnlyPK = ((NSData *(*)(id, SEL))objc_msgSend)(xpcSelfPubOnly, sel_registerName("edPKData"));
            NSData *pubOnlySK = ((NSData *(*)(id, SEL))objc_msgSend)(xpcSelfPubOnly, sel_registerName("edSKData"));
            assert([pubOnlyPK isEqualToData:localPK]);
            assert(pubOnlySK == nil);

            // TemporarySelf (14) and SameAccountDevice (2) must remain untouched; TempSelf PK recorded for fallback.
            NSData *tempPKAfter = ((NSData *(*)(id, SEL))objc_msgSend)(xpcTempSelf, sel_registerName("edPKData"));
            assert([tempPKAfter isEqualToData:origTempSelfPK]);
            NSData *samePKAfter = ((NSData *(*)(id, SEL))objc_msgSend)(xpcPeerSameAcct, sel_registerName("edPKData"));
            assert([samePKAfter isEqualToData:sameAcctPK]);

            // Round 1 (unpaired MacBook -> Tablet): MacBook holds only Tablet's iCloud Self -> -6727
            id macHoldingOldIcloudSelf = makeRpVerifyOnly(2, origIcloudSelfPK);
            HandshakeResult rPre = runPairVerify(@"RemoteMacClient", @"RPPairingDistributedActor-R1",
                                                 @[macHoldingOldIcloudSelf], peerSameAcct, xpcSelfCopy, @[peerAdHoc],
                                                 false, 0);
            assert(rPre.clientErrCode == -6727);

            // 6-digit Code succeeds: MacBook saves rewrittenPK (from xpcSelfCopy) as AdHocPairedDevice!
            id macSavedAdHocForTablet = makeRpVerifyOnly(15, rewrittenPK);

            // Round 2a (2nd+ send MacBook -> Tablet): PairVerifyServer M2 matches macSavedAdHocForTablet!
            HandshakeResult r2MacToTab = runPairVerify(@"RemoteMacClient", @"RPPairingDistributedActor-R2",
                                                       @[macHoldingOldIcloudSelf, macSavedAdHocForTablet], peerAdHoc,
                                                       xpcSelfCopy, @[peerSameAcct, peerAdHoc], false, 0);
            assert(r2MacToTab.clientErrCode == 0 && r2MacToTab.serverErrCode == 0);

            // Round 2b (2nd+ send Tablet -> MacBook): PairVerifyClient skips SameAccount, verifies peerAdHoc M2,
            // and signs M3 with localSK matching macSavedAdHocForTablet!
            HandshakeResult r2TabToMac = runPairVerify(@"RPPairingClient", @"RemoteMacServer",
                                                       @[peerSameAcct, peerAdHoc], xpcSelfCopy, peerAdHoc,
                                                       @[macHoldingOldIcloudSelf, macSavedAdHocForTablet], false, 0);
            assert(r2TabToMac.clientErrCode == 0 && r2TabToMac.serverErrCode == 0);

            // Round 2c: Also verify real in-process tabletSelf (never passed through RPClient) stays untouched for CLinkCnx-*
            HandshakeResult rClinkIntact = runPairVerify(@"CLinkCnx-777", @"CLinkCnx-778", @[peerSameAcct],
                                                         tabletSelf, peerSameAcct, @[tabletSelf], false, 0);
            assert(rClinkIntact.clientErrCode == 0 && rClinkIntact.serverErrCode == 0);

            // Stand-down check: when IDS is registered, RPClient rewrite must be a complete no-op.
            id xpcSelfWhenIdsOn = makeRpIdentity(1);
            NSData *idsOnOrigPK = [((NSData *(*)(id, SEL))objc_msgSend)(xpcSelfWhenIdsOn, sel_registerName("edPKData")) copy];
            unixnu_airdrop_compat_set_nearby_ids_registered_for_testing(1);
            unixnu_airdrop_compat_rewrite_rpclient_identities_for_testing(@[xpcSelfWhenIdsOn], 0x1u);
            unixnu_airdrop_compat_set_nearby_ids_registered_for_testing(0);
            NSData *idsOnPKAfter = ((NSData *(*)(id, SEL))objc_msgSend)(xpcSelfWhenIdsOn, sel_registerName("edPKData"));
            assert([idsOnPKAfter isEqualToData:idsOnOrigPK]);
        }

        // 6. Key file persistence, 0600 permissions, corruption recovery, and read-only path fallback
        {
            const char *keyPath = getenv("UNIXNU_AIRDROP_COMPAT_KEY_PATH");
            assert(keyPath != nullptr && keyPath[0] != '\0');
            NSData *pk1 = unixnu_airdrop_compat_copy_local_public_key_for_testing();
            assert(pk1 != nil && pk1.length == 32);

            struct stat st;
            assert(stat(keyPath, &st) == 0);
            assert((st.st_mode & 0777) == 0600);
            assert(st.st_size == 72);

            // Reset in-memory cache and reload from disk -> must return identical key
            unixnu_airdrop_compat_reset_local_identity_for_testing();
            NSData *pk2 = unixnu_airdrop_compat_copy_local_public_key_for_testing();
            assert([pk1 isEqualToData:pk2]);

            // Corrupt key file -> must regenerate valid new keypair cleanly
            FILE *fp = fopen(keyPath, "wb");
            assert(fp != nullptr);
            const char junk[16] = "BADKEYCORRUPTED";
            fwrite(junk, 1, sizeof(junk), fp);
            fclose(fp);
            unixnu_airdrop_compat_reset_local_identity_for_testing();
            NSData *pk3 = unixnu_airdrop_compat_copy_local_public_key_for_testing();
            assert(pk3 != nil && pk3.length == 32);
            assert(![pk3 isEqualToData:pk1]);
            assert(stat(keyPath, &st) == 0 && st.st_size == 72 && (st.st_mode & 0777) == 0600);

            // Unwritable path -> graceful in-memory fallback without crashing
            std::string savedPath(keyPath);
            setenv("UNIXNU_AIRDROP_COMPAT_KEY_PATH", "/dev/null/impossible/ed25519.key", 1);
            unixnu_airdrop_compat_reset_local_identity_for_testing();
            NSData *pkMem = unixnu_airdrop_compat_copy_local_public_key_for_testing();
            assert(pkMem != nil && pkMem.length == 32);
            setenv("UNIXNU_AIRDROP_COMPAT_KEY_PATH", savedPath.c_str(), 1);
            unixnu_airdrop_compat_reset_local_identity_for_testing();
        }

        // 7. CLinkCnx-* (AirPlay / CompanionLink) and PairSetup (sessionType=1) 100% untouched
        {
            uint32_t scopedBefore = unixnu_airdrop_compat_scoped_sessions_count_for_testing();
            uint32_t supBefore = unixnu_airdrop_compat_suppressed_count_for_testing();
            uint32_t srvBefore = unixnu_airdrop_compat_server_sign_count_for_testing();

            HandshakeResult rClink = runPairVerify(@"CLinkCnx-2830", @"CLinkCnx-2831", @[peerSameAcct], tabletSelf,
                                                   peerSameAcct, @[tabletSelf], false, 0);
            assert(rClink.clientErrCode == 0);
            assert(rClink.serverErrCode == 0);
            assert(!rClink.clientSawNilEdPKOnSameAcct);
            assert(unixnu_airdrop_compat_scoped_sessions_count_for_testing() == scopedBefore);
            assert(unixnu_airdrop_compat_suppressed_count_for_testing() == supBefore);
            assert(unixnu_airdrop_compat_server_sign_count_for_testing() == srvBefore);

            // PairSetupClient (sessionType=1) with label RPPairingClient must NOT be wrapped
            Class cuSessCls = objc_getClass("CUPairingSession");
            dispatch_queue_t q = dispatch_queue_create("org.unixnu.test.ps", DISPATCH_QUEUE_SERIAL);
            id ps = [[cuSessCls alloc] init];
            ((void (*)(id, SEL, id))objc_msgSend)(ps, sel_registerName("setDispatchQueue:"), q);
            ((void (*)(id, SEL, unsigned int))objc_msgSend)(ps, sel_registerName("setSessionType:"), 1u);
            ((void (*)(id, SEL, unsigned int))objc_msgSend)(ps, sel_registerName("setFlags:"), 4u);
            ((void (*)(id, SEL, id))objc_msgSend)(ps, sel_registerName("setLabel:"), @"RPPairingClient");
            ((void (*)(id, SEL, id))objc_msgSend)(ps, sel_registerName("setSendDataHandler:"),
                ^(unsigned int f, NSData *d) { (void)f; (void)d; });
            ((void (*)(id, SEL, id))objc_msgSend)(ps, sel_registerName("setCompletionHandler:"),
                ^(NSError *e) { (void)e; });
            ((void (*)(id, SEL))objc_msgSend)(ps, sel_registerName("activate"));
            ((void (*)(id, SEL))objc_msgSend)(ps, sel_registerName("invalidate"));
            dispatch_sync(q, ^{});
            assert(unixnu_airdrop_compat_scoped_sessions_count_for_testing() == scopedBefore);
        }

        // 8. Concurrent RPPairingClient + CLinkCnx-* stress test under ASan/UBSan
        {
            dispatch_group_t grp = dispatch_group_create();
            dispatch_queue_t qA = dispatch_queue_create("org.unixnu.test.concA", DISPATCH_QUEUE_CONCURRENT);
            dispatch_queue_t qB = dispatch_queue_create("org.unixnu.test.concB", DISPATCH_QUEUE_CONCURRENT);
            for (int i = 0; i < 16; ++i) {
                dispatch_group_async(grp, qA, ^{
                    @autoreleasepool {
                        HandshakeResult r = runPairVerify(@"RPPairingClient", @"RemoteMac", @[peerSameAcct],
                                                          tabletSelf, peerSameAcct, @[tabletSelf], false, 0);
                        assert(r.clientErrCode == -6727);
                    }
                });
                dispatch_group_async(grp, qB, ^{
                    @autoreleasepool {
                        HandshakeResult r = runPairVerify(@"CLinkCnx-9000", @"CLinkCnx-9001", @[peerSameAcct],
                                                          tabletSelf, peerSameAcct, @[tabletSelf], false, 0);
                        assert(r.clientErrCode == 0 && r.serverErrCode == 0);
                    }
                });
            }
            assert(dispatch_group_wait(grp, dispatch_time(DISPATCH_TIME_NOW, 10LL * NSEC_PER_SEC)) == 0);
        }

        // 9. Live IDS registered stand-down & live preference kill-switch
        {
            unixnu_airdrop_compat_set_nearby_ids_registered_for_testing(1);
            assert(unixnu_airdrop_compat_is_active_for_testing() == 0);
            HandshakeResult rIdsOn = runPairVerify(@"RPPairingClient", @"RPPairingDistributedActor-IDSON",
                                                   @[peerSameAcct], tabletSelf, peerSameAcct, @[tabletSelf], false, 0);
            assert(rIdsOn.clientErrCode == 0 && rIdsOn.serverErrCode == 0);

            unixnu_airdrop_compat_set_nearby_ids_registered_for_testing(0);
            assert(unixnu_airdrop_compat_is_active_for_testing() == 1);

            const char *prefDom = getenv("UNIXNU_AIRDROP_COMPAT_PREF_DOMAIN");
            assert(prefDom != nullptr && prefDom[0] != '\0');
            CFStringRef domRef = CFStringCreateWithCString(kCFAllocatorDefault, prefDom, kCFStringEncodingUTF8);
            CFPreferencesSetAppValue(CFSTR("UnixnuAirdropCompatDisabled"), kCFBooleanTrue, domRef);
            CFPreferencesAppSynchronize(domRef);
            assert(unixnu_airdrop_compat_is_active_for_testing() == 0);
            HandshakeResult rPrefOff = runPairVerify(@"RPPairingClient", @"RPPairingDistributedActor-PREFOFF",
                                                     @[peerSameAcct], tabletSelf, peerSameAcct, @[tabletSelf], false,
                                                     0);
            assert(rPrefOff.clientErrCode == 0 && rPrefOff.serverErrCode == 0);

            CFPreferencesSetAppValue(CFSTR("UnixnuAirdropCompatDisabled"), nullptr, domRef);
            CFPreferencesAppSynchronize(domRef);
            CFRelease(domRef);
            assert(unixnu_airdrop_compat_is_active_for_testing() == 1);
        }

        printf("PASS: airdrop-compat suppressed=%u server_local=%u temp_self_pass=%u scoped=%u rpclient_sub=%u\n",
               unixnu_airdrop_compat_suppressed_count_for_testing(),
               unixnu_airdrop_compat_server_sign_count_for_testing(),
               unixnu_airdrop_compat_temp_self_passthrough_count_for_testing(),
               unixnu_airdrop_compat_scoped_sessions_count_for_testing(),
               unixnu_airdrop_compat_rpclient_self_substituted_count_for_testing());
    }
    return 0;
}
"""


def _check_unified_diff_hunks(text: str) -> None:
    lines = text.splitlines()
    i = 0
    hunks = 0
    while i < len(lines):
        m = re.match(r"^@@ -\d+,(\d+) \+\d+,(\d+) @@", lines[i])
        if not m:
            i += 1
            continue
        hunks += 1
        old_expected, new_expected = int(m.group(1)), int(m.group(2))
        old_count = 0
        new_count = 0
        i += 1
        while i < len(lines) and not lines[i].startswith(("@@ ", "diff --git ", "--- ", "+++ ")):
            ln = lines[i]
            if ln.startswith("+"):
                new_count += 1
            elif ln.startswith("-"):
                old_count += 1
            elif ln.startswith(" "):
                old_count += 1
                new_count += 1
            else:
                break
            i += 1
        if (old_count, new_count) != (old_expected, new_expected):
            raise AssertionError(
                f"hunk #{hunks} line count mismatch: header=({old_expected},{new_expected}) "
                f"actual=({old_count},{new_count})"
            )
    if hunks < 3:
        raise AssertionError(f"expected at least 3 diff hunks, saw {hunks}")


class AirdropCompatTests(unittest.TestCase):
    def test_kernel_inject_patch_rules_hunks_and_data_const(self) -> None:
        text = PATCH.read_text(encoding="utf-8")
        _check_unified_diff_hunks(text)
        for marker in (
            '"music-bridge"',
            '"ids-compat"',
            '"airdrop-compat"',
            '"/usr/libexec/rapportd"',
            '"DYLD_INSERT_LIBRARIES=/usr/lib/libunixnu_airdrop_compat.dylib"',
            '"com.apple.rapportd"',
            "compat_enabled[3]",
            "amfi_enabled[3]",
            'kAirdropArg[] __attribute__((section("__DATA_CONST,__const")))',
            'kAirdropPath[] __attribute__((section("__DATA_CONST,__const")))',
            'kAirdropInsert[] __attribute__((section("__DATA_CONST,__const")))',
            'kAirdropId[] __attribute__((section("__DATA_CONST,__const")))',
            "csblob_get_platform_binary(blob)",
        ):
            self.assertIn(marker, text)

        bbr = BUILD_BOOT_RUNTIME.read_text(encoding="utf-8")
        for marker in (
            "airdrop_report = None",
            "script('airdrop-compat/build.py', airdrop, 'macos27', '--pagesize', str(pagesize))",
            "'airdrop-compat-addon.bin'",
            "airdrop-compat.json",
            "or airdrop_report is not None",
        ):
            self.assertIn(marker, bbr)

        # Sandbox & +load safety invariants in AirdropCompat.mm
        src = (AIRDROP_COMPAT_DIR / "AirdropCompat.mm").read_text(encoding="utf-8")
        for marker in (
            'kDefaultPrefDomain[] = "com.apple.rapport"',
            'kDisablePrefKey[] = "UnixnuAirdropCompatDisabled"',
            'kLocalKeyDirName[] = "org.unixnu.airdrop-compat"',
            "initWithService:serviceDomain:",
            "ScopedIdsInitDepth",
            "getIdentitiesWithFlags:completion:",
            "getIdentitiesWithCompletion:",
            "ScopedRpClientGetDepth",
        ):
            self.assertIn(marker, src)

    def test_arm64e_packaging_4k_signature_and_no_inits(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "staged"
            subprocess.run(
                [sys.executable, str(AIRDROP_COMPAT_DIR / "build.py"), str(out), "macos27"],
                check=True,
            )
            report = json.loads((out / "report.json").read_text(encoding="utf-8"))
            self.assertTrue(report["built"])
            self.assertRegex(report["cdhash"], r"^[0-9a-f]{40}$")
            dylib = out / "lib/libunixnu_airdrop_compat.dylib"
            self.assertTrue(dylib.is_file())
            self.assertIn("lib/libunixnu_airdrop_compat.dylib", report["files"])

            lipo = subprocess.check_output(["lipo", "-archs", str(dylib)], text=True).strip()
            self.assertEqual(lipo, "arm64e")
            otool = subprocess.check_output(["otool", "-l", str(dylib)], text=True)
            self.assertNotIn("__mod_init_func", otool)
            self.assertIn("/usr/lib/libunixnu_airdrop_compat.dylib", otool)
            cs = subprocess.run(
                ["codesign", "--display", "--verbose=4", str(dylib)],
                check=True,
                capture_output=True,
                text=True,
            ).stderr
            self.assertIn("Page size=4096", cs)
            self.assertIn("Identifier=org.unixnu.airdrop-compat", cs)
            out16 = Path(td) / "out16"
            subprocess.run(
                [sys.executable, str(AIRDROP_COMPAT_DIR / "build.py"), str(out16), "macos27", "--pagesize", "16384"],
                check=True,
            )
            report16 = json.loads((out16 / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(report16["page_size"], 16384)
            cs16 = subprocess.run(
                ["codesign", "--display", "--verbose=4", str(out16 / "lib/libunixnu_airdrop_compat.dylib")],
                check=True,
                capture_output=True,
                text=True,
            ).stderr
            self.assertIn("Page size=16384", cs16)

    def test_rapport_pairing_asan_ubsan(self) -> None:
        sdk = subprocess.check_output(["xcrun", "--sdk", "macosx", "--show-sdk-path"], text=True).strip()
        pref_domain = f"org.unixnu.airdrop-compat.test.{os.getpid()}"
        pref_plist = Path.home() / "Library/Preferences" / f"{pref_domain}.plist"
        try:
            with tempfile.TemporaryDirectory() as td:
                base = Path(td)
                src = base / "harness.mm"
                exe = base / "harness"
                src.write_text(HARNESS_MM, encoding="utf-8")
                subprocess.run(
                    [
                        "xcrun",
                        "--sdk",
                        "macosx",
                        "clang++",
                        "-std=c++17",
                        "-isysroot",
                        sdk,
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
                        "Security",
                        str(AIRDROP_COMPAT_DIR / "AirdropCompat.mm"),
                        str(src),
                        "-o",
                        str(exe),
                    ],
                    check=True,
                )

                # 1. Non-rapportd process isolation & DYLD_INSERT_LIBRARIES cleanup
                env_non_rapport = dict(os.environ)
                env_non_rapport.pop("UNIXNU_AIRDROP_COMPAT_DISABLE", None)
                env_non_rapport.pop("UNIXNU_AIRDROP_COMPAT_FORCE", None)
                env_non_rapport.pop("UNIXNU_AIRDROP_COMPAT_KEEP_ENV", None)
                env_non_rapport["DYLD_INSERT_LIBRARIES"] = "/usr/lib/libz.1.dylib"
                res_iso = subprocess.run([str(exe), "non_rapportd"], env=env_non_rapport, capture_output=True, text=True, timeout=30.0)
                self.assertEqual(
                    res_iso.returncode,
                    0,
                    f"non_rapportd rc={res_iso.returncode}\nstdout:\n{res_iso.stdout}\nstderr:\n{res_iso.stderr}",
                )
                self.assertIn("PASS: non_rapportd_isolated", res_iso.stdout)

                # 2. Kill-switch env var UNIXNU_AIRDROP_COMPAT_DISABLE=1
                env_dis = dict(os.environ)
                env_dis["UNIXNU_AIRDROP_COMPAT_DISABLE"] = "1"
                env_dis["UNIXNU_AIRDROP_COMPAT_FORCE"] = "1"
                res_dis = subprocess.run([str(exe), "env_disabled"], env=env_dis, capture_output=True, text=True, timeout=30.0)
                self.assertEqual(
                    res_dis.returncode,
                    0,
                    f"env_disabled rc={res_dis.returncode}\nstdout:\n{res_dis.stdout}\nstderr:\n{res_dis.stderr}",
                )
                self.assertIn("PASS: env_disabled", res_dis.stdout)

                # 3. Full functional + concurrency + persistence + kill-switch ASan/UBSan suite
                env_full = dict(os.environ)
                env_full.pop("UNIXNU_AIRDROP_COMPAT_DISABLE", None)
                env_full.pop("UNIXNU_AIRDROP_COMPAT_FORCE", None)
                env_full["UNIXNU_AIRDROP_COMPAT_KEY_PATH"] = str(base / "keys/ed25519-key.bin")
                env_full["UNIXNU_AIRDROP_COMPAT_PREF_DOMAIN"] = pref_domain
                res_full = subprocess.run([str(exe), "full"], env=env_full, capture_output=True, text=True, timeout=30.0)
                self.assertEqual(
                    res_full.returncode,
                    0,
                    f"full rc={res_full.returncode}\nstdout:\n{res_full.stdout}\nstderr:\n{res_full.stderr}",
                )
                self.assertIn("PASS: airdrop-compat", res_full.stdout)
        finally:
            if pref_plist.exists():
                pref_plist.unlink()


if __name__ == "__main__":
    unittest.main()
