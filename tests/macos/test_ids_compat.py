#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Host ASan/UBSan and arm64e packaging tests for libunixnu_ids_compat.dylib."""
from __future__ import annotations

import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[2]
IDS_COMPAT_DIR = ROOT / "scripts/ids-compat"
COREFP_HELPER_BUILD = ROOT / "scripts/corefp-helper/build.py"
PATCH = ROOT / "profiles/os/macos-27.3-26C5035r/patches/xnu-12377/owner-compat-inject.patch"

HARNESS_MM = r"""
#import <Foundation/Foundation.h>
#import <Security/Security.h>
#import <objc/message.h>
#import <objc/runtime.h>

#include <assert.h>
#include <dlfcn.h>
#include <stdio.h>
#include <string.h>

extern "C" int unixnu_ids_compat_install_for_testing(int force_software);
extern "C" uint32_t unixnu_ids_compat_generated_count_for_testing(void);
extern "C" uint32_t unixnu_ids_compat_imported_count_for_testing(void);
extern "C" uint32_t unixnu_ids_compat_kyber_count_for_testing(void);
extern "C" uint32_t unixnu_ids_compat_baa_suppressed_count_for_testing(void);
extern "C" int unixnu_ids_compat_probe_corefp_helper_for_testing(const char *socket_path,
                                                                 char *out_json,
                                                                 size_t out_cap);
extern "C" NSDictionary *unixnu_ids_compat_strip_baa_headers_for_testing(NSDictionary *headers);

static id msg0(id target, const char *selName) {
    return ((id (*)(id, SEL))objc_msgSend)(target, sel_registerName(selName));
}
static BOOL msgBool0(id target, const char *selName) {
    return ((BOOL (*)(id, SEL))objc_msgSend)(target, sel_registerName(selName));
}
static id msg1(id target, const char *selName, id a1) {
    return ((id (*)(id, SEL, id))objc_msgSend)(target, sel_registerName(selName), a1);
}
static id msg1Err(id target, const char *selName, NSError **err) {
    return ((id (*)(id, SEL, NSError **))objc_msgSend)(target, sel_registerName(selName), err);
}
static id msg2Err(id target, const char *selName, id a1, NSError **err) {
    return ((id (*)(id, SEL, id, NSError **))objc_msgSend)(target, sel_registerName(selName), a1, err);
}
typedef NS_RETURNS_RETAINED id (*Init2ErrFn)(__attribute__((ns_consumed)) id, SEL, id, NSError **);
static id msgInit2Err(__attribute__((ns_consumed)) id target, const char *selName, id a1, NSError **err)
    NS_RETURNS_RETAINED {
    return reinterpret_cast<Init2ErrFn>(objc_msgSend)(target, sel_registerName(selName), a1, err);
}
static BOOL msgBool2(id target, const char *selName, id a1, id a2) {
    return ((BOOL (*)(id, SEL, id, id))objc_msgSend)(target, sel_registerName(selName), a1, a2);
}
static id msgSignForType(id target, const char *selName, id a1, int64_t typeVal, NSError **err) {
    return ((id (*)(id, SEL, id, int64_t, NSError **))objc_msgSend)(target, sel_registerName(selName), a1, typeVal,
                                                                     err);
}

int main(int argc, char **argv) {
    @autoreleasepool {
        void *mp = dlopen("/System/Library/PrivateFrameworks/MessageProtection.framework/MessageProtection",
                          RTLD_NOW | RTLD_LOCAL);
        assert(mp != nullptr);
        void *ids = dlopen("/System/Library/PrivateFrameworks/IDS.framework/IDS", RTLD_NOW | RTLD_LOCAL);
        void *idsf = dlopen("/System/Library/PrivateFrameworks/IDSFoundation.framework/IDSFoundation",
                            RTLD_NOW | RTLD_LOCAL);
        void *fts = dlopen("/System/Library/PrivateFrameworks/FTServices.framework/FTServices", RTLD_NOW | RTLD_LOCAL);
        assert(ids != nullptr && idsf != nullptr && fts != nullptr);

        assert(unixnu_ids_compat_install_for_testing(1) == 1);

        Class privCls = objc_getClass("SecKeyP256Private");
        Class pubCls = objc_getClass("SecKeyP256Public");
        Class ngmCls = objc_getClass("NGMFullDeviceIdentity");
        assert(privCls != Nil && pubCls != Nil && ngmCls != Nil);

        // 1. +generate, +generateWithAccessControl:, +compactPrivateKeyWithAccessControl: (returns NSData blob)
        id k1 = msg0(privCls, "generate");
        id k2 = msg1(privCls, "generateWithAccessControl:", @"cku");
        NSData *compactBlob = (NSData *)msg1(privCls, "compactPrivateKeyWithAccessControl:", @"cku");
        assert(k1 != nil && k2 != nil);
        assert([compactBlob isKindOfClass:[NSData class]] && compactBlob.length == 105);
        assert(memcmp(compactBlob.bytes, "UXSWP256", 8) == 0);
        assert(unixnu_ids_compat_generated_count_for_testing() >= 3);

        NSError *err = nil;
        id k3 = msgInit2Err([privCls alloc], "initWithData:error:", compactBlob, &err);
        assert(k3 != nil && err == nil);

        NSData *blob1 = (NSData *)msg0(k1, "keychainData");
        assert([blob1 isKindOfClass:[NSData class]]);
        assert(blob1.length == 105);
        assert(memcmp(blob1.bytes, "UXSWP256", 8) == 0);
        assert(((const uint8_t *)blob1.bytes)[8] == 0x04);

        id pub1 = msg0(k1, "publicKey");
        id pub2 = msg0(k2, "publicKey");
        assert(pub1 != nil && pub2 != nil);
        NSData *pub1Data = (NSData *)msg0(pub1, "dataRepresentation");
        assert([pub1Data isKindOfClass:[NSData class]] && pub1Data.length == 32);

        // 2. Sign & verify BOTH directly and after round-tripping SecKeyP256Public through 32-byte compact dataRepresentation
        NSData *payload = [@"unixnu-imessage-p256-payload" dataUsingEncoding:NSUTF8StringEncoding];
        NSData *tampered = [@"unixnu-imessage-p256-tampered" dataUsingEncoding:NSUTF8StringEncoding];
        for (int i = 0; i < 16; ++i) {
            @autoreleasepool {
                id ki = msg1(privCls, "generateWithAccessControl:", @"cku");
                assert(ki != nil);
                id pi = msg0(ki, "publicKey");
                NSData *drep = (NSData *)msg0(pi, "dataRepresentation");
                assert(drep != nil && drep.length == 32);
                NSError *e = nil;
                id piFromCompact = msgInit2Err([pubCls alloc], "initWithData:error:", drep, &e);
                assert(piFromCompact != nil && e == nil);
                NSData *si = (NSData *)msg2Err(ki, "signData:error:", payload, &e);
                assert(si != nil && si.length > 0 && e == nil);
                assert(msgBool2(pi, "verifySignature:data:", si, payload) == YES);
                assert(msgBool2(piFromCompact, "verifySignature:data:", si, payload) == YES);
                assert(msgBool2(piFromCompact, "verifySignature:data:", si, tampered) == NO);
            }
        }

        err = nil;
        NSData *sig1 = (NSData *)msg2Err(k1, "signData:error:", payload, &err);
        assert(sig1 != nil && sig1.length > 0 && err == nil);
        assert(msgBool2(pub1, "verifySignature:data:", sig1, payload) == YES);
        assert(msgBool2(pub1, "verifySignature:data:", sig1, tampered) == NO);

        // 3. Round-trip serialization via -initWithData:error:
        err = nil;
        id k1Restored = msgInit2Err([privCls alloc], "initWithData:error:", blob1, &err);
        assert(k1Restored != nil && err == nil);
        assert(unixnu_ids_compat_imported_count_for_testing() >= 1);
        id pub1Restored = msg0(k1Restored, "publicKey");
        NSData *pub1RestoredData = (NSData *)msg0(pub1Restored, "dataRepresentation");
        assert([pub1RestoredData isEqualToData:pub1Data]);

        err = nil;
        NSData *sig1Restored = (NSData *)msg2Err(k1Restored, "signData:error:", payload, &err);
        assert(sig1Restored != nil && err == nil);
        assert(msgBool2(pub1, "verifySignature:data:", sig1Restored, payload) == YES);

        // 4. ECDH key agreement symmetry between k1Restored and k2
        err = nil;
        NSData *shared12 = (NSData *)msg2Err(k1Restored, "keyAgreement:error:", pub2, &err);
        assert(shared12 != nil && shared12.length == 32 && err == nil);
        err = nil;
        NSData *shared21 = (NSData *)msg2Err(k2, "keyAgreement:error:", pub1, &err);
        assert(shared21 != nil && shared21.length == 32 && err == nil);
        assert([shared12 isEqualToData:shared21]);

        // 5. Reject malformed UXSWP256 blob cleanly without crashing
        NSMutableData *badBlob = [blob1 mutableCopy];
        memset((uint8_t *)badBlob.mutableBytes + 8, 0xff, 97);
        err = nil;
        id badKey = msgInit2Err([privCls alloc], "initWithData:error:", badBlob, &err);
        assert(badKey == nil);

        // 6. Full NGMFullDeviceIdentity creation, signing, serialization, and deserialization
        err = nil;
        id ngm = msg2Err(ngmCls, "identityWithAccess:error:", @"cku", &err);
        assert(ngm != nil && err == nil);

        err = nil;
        id ngmPub = msg1Err(ngm, "publicDeviceIdentityWithError:", &err);
        assert(ngmPub != nil && err == nil);

        err = nil;
        NSData *ngmSig = (NSData *)msgSignForType(ngm, "sign:forType:error:", payload, 0, &err);
        assert(ngmSig != nil && ngmSig.length > 0 && err == nil);

        err = nil;
        NSData *ngmData = (NSData *)msg1Err(ngm, "dataRepresentationWithError:", &err);
        assert(ngmData != nil && ngmData.length > 100 && err == nil);

        err = nil;
        id ngmRestored = msg2Err(ngmCls, "identityWithDataRepresentation:error:", ngmData, &err);
        assert(ngmRestored != nil && err == nil);

        err = nil;
        NSData *ngmSig2 = (NSData *)msgSignForType(ngmRestored, "sign:forType:error:", payload, 0, &err);
        assert(ngmSig2 != nil && ngmSig2.length > 0 && err == nil);

        // 6b. Key rolling ticket (exercises NGMFullPrekey + compactPrivateKeyWithAccessControl: + DHKey + software Kyber1024)
        err = nil;
        id ticket = msg1Err(ngmRestored, "keyRollingTicketWithError:", &err);
        assert(ticket != nil && err == nil);
        err = nil;
        BOOL rolled = ((BOOL (*)(id, SEL, id, NSError **))objc_msgSend)(
            ngmRestored, sel_registerName("updateWithRegisteredTicket:error:"), ticket, &err);
        assert(rolled == YES && err == nil);
        assert(unixnu_ids_compat_kyber_count_for_testing() >= 2);

        // 6c. Direct Kyber1024ObjC +KeyGen and Kyber1024ObjCPrivateKey -init + protobuf round-trip
        Class kyberCls = objc_getClass("MessageProtection.Kyber1024ObjC");
        Class kyberPrivCls = objc_getClass("MessageProtection.Kyber1024ObjCPrivateKey");
        assert(kyberCls != Nil && kyberPrivCls != Nil);
        id ky1 = msg0(kyberCls, "KeyGen");
        id ky2 = [[kyberPrivCls alloc] init];
        assert(ky1 != nil && ky2 != nil);
        NSData *ky1Pub = (NSData *)msg0(msg0(ky1, "publicKey"), "dataRepresentation");
        NSData *ky1Pb = (NSData *)msg0(ky1, "protobufData");
        assert(ky1Pub != nil && ky1Pub.length == 1568);
        assert(ky1Pb != nil && ky1Pb.length == 4743);
        err = nil;
        id ky1Restored = msgInit2Err([kyberPrivCls alloc], "initWithProtoBufData:error:", ky1Pb, &err);
        assert(ky1Restored != nil && err == nil);
        NSData *ky1RestoredPub = (NSData *)msg0(msg0(ky1Restored, "publicKey"), "dataRepresentation");
        assert([ky1RestoredPub isEqualToData:ky1Pub]);

        // 7. ARC retain/release stress test under ASan/UBSan
        for (int i = 0; i < 64; ++i) {
            @autoreleasepool {
                NSError *loopErr = nil;
                id tmp = msgInit2Err([privCls alloc], "initWithData:error:", blob1, &loopErr);
                assert(tmp != nil && loopErr == nil);
                NSData *s = (NSData *)msg2Err(tmp, "signData:error:", payload, &loopErr);
                assert(s != nil && loopErr == nil);
            }
        }

        // 8. SEP-absent BAA graceful degradation hooks (IDSBAASigner + FTIDSMessage + IDSBaseMessage)
        const char *baaEnv = getenv("UNIXNU_IDS_COMPAT_BAA_COMPAT");
        bool baaDisabled = (baaEnv != nullptr && strcmp(baaEnv, "0") == 0);
        Class baaSignerCls = objc_getClass("IDSBAASigner");
        Class ftIdsMsgCls = objc_getClass("FTIDSMessage");
        Class idsBaseMsgCls = objc_getClass("IDSBaseMessage");
        assert(baaSignerCls != Nil && ftIdsMsgCls != Nil && idsBaseMsgCls != Nil);

        dispatch_queue_t q = dispatch_queue_create("org.unixnu.test.baa", DISPATCH_QUEUE_SERIAL);
        id baaSigner = ((id (*)(id, SEL, dispatch_queue_t))objc_msgSend)(
            [baaSignerCls alloc], sel_registerName("initWithQueue:"), q);
        assert(baaSigner != nil);
        id ftMsg = [[ftIdsMsgCls alloc] init];
        id baseMsg = [[idsBaseMsgCls alloc] init];
        assert(ftMsg != nil && baseMsg != nil);

        BOOL devIdSup = msgBool0(baaSigner, "isDeviceIdentitySupported");
        NSString *hdrVal = (NSString *)msg0(baaSigner, "isBAASupportedHeaderValue");
        BOOL ftWantsBaa = msgBool0(ftMsg, "wantsBAASigning");
        BOOL baseWantsBaa = msgBool0(baseMsg, "wantsBAASigning");
        NSDictionary *sampleAkHeaders = @{
            @"X-Apple-I-MD" : @"otp-token",
            @"X-Apple-I-MD-M" : @"machine-id",
            @"X-Apple-I-SDID" : @"sdid",
            @"x-apple-baa-error" : @"-1",
            @"x-apple-baa-time" : @"12345",
            @"x-apple-baa-version" : @"1",
            @"X-Apple-Host-BAA-Error" : @"-1",
        };
        NSDictionary *filteredAk = unixnu_ids_compat_strip_baa_headers_for_testing(sampleAkHeaders);
        assert(objc_getClass("FTAuthKitManager") != Nil);
        if (!baaDisabled) {
            assert(devIdSup == NO);
            assert([hdrVal isEqualToString:@"0"]);
            assert(ftWantsBaa == NO);
            assert(baseWantsBaa == NO);
            assert(filteredAk.count == 3);
            assert([filteredAk[@"X-Apple-I-MD"] isEqualToString:@"otp-token"]);
            assert([filteredAk[@"X-Apple-I-MD-M"] isEqualToString:@"machine-id"]);
            assert([filteredAk[@"X-Apple-I-SDID"] isEqualToString:@"sdid"]);
            assert(filteredAk[@"x-apple-baa-error"] == nil);
            assert(filteredAk[@"x-apple-baa-time"] == nil);
            assert(filteredAk[@"x-apple-baa-version"] == nil);
            assert(filteredAk[@"X-Apple-Host-BAA-Error"] == nil);
            assert(unixnu_ids_compat_baa_suppressed_count_for_testing() >= 8);
        } else {
            assert(ftWantsBaa == YES);
            assert(filteredAk.count == sampleAkHeaders.count);
            assert(filteredAk[@"x-apple-baa-error"] != nil);
            assert(unixnu_ids_compat_baa_suppressed_count_for_testing() == 0);
        }

        // 9. Non-blocking unixnu-corefp-helper IPC probe (absent socket + optional live socket argv[1])
        char statusBuf[1024];
        memset(statusBuf, 0x55, sizeof(statusBuf));
        assert(unixnu_ids_compat_probe_corefp_helper_for_testing("/nonexistent/unixnu-corefp.sock", statusBuf,
                                                                 sizeof(statusBuf)) == -1);
        assert(statusBuf[0] == '\0');
        if (argc >= 2 && argv[1][0] != '\0') {
            int prc = unixnu_ids_compat_probe_corefp_helper_for_testing(argv[1], statusBuf, sizeof(statusBuf));
            assert(prc == 0);
            assert(strstr(statusBuf, "\"arch\":\"arm64\"") != nullptr);
            printf("COREFP_PROBE=%s\n", statusBuf);
        }

        printf("PASS: ids-compat P-256 + Kyber1024 + NGMFullDeviceIdentity + BAA generated=%u imported=%u kyber=%u baa_sup=%u ngm_bytes=%zu\n",
               unixnu_ids_compat_generated_count_for_testing(), unixnu_ids_compat_imported_count_for_testing(),
               unixnu_ids_compat_kyber_count_for_testing(), unixnu_ids_compat_baa_suppressed_count_for_testing(),
               static_cast<size_t>(ngmData.length));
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


class IdsCompatTests(unittest.TestCase):
    def test_kernel_inject_patch_rules_and_hunk_counts(self) -> None:
        text = PATCH.read_text(encoding="utf-8")
        _check_unified_diff_hunks(text)
        for marker in (
            '"music-bridge"',
            '"/System/Applications/Music.app/Contents/MacOS/Music"',
            '"DYLD_INSERT_LIBRARIES=/usr/lib/libunixnu_music_bridge.dylib"',
            '"com.apple.Music"',
            '"ids-compat"',
            '"/System/Library/PrivateFrameworks/IDS.framework/identityservicesd.app/Contents/MacOS/identityservicesd"',
            '"DYLD_INSERT_LIBRARIES=/usr/lib/libunixnu_ids_compat.dylib"',
            '"com.apple.identityservicesd"',
            "csblob_get_platform_binary(blob)",
        ):
            self.assertIn(marker, text)

    def test_arm64e_packaging_4k_signature_and_no_inits(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "staged"
            subprocess.run(
                [sys.executable, str(IDS_COMPAT_DIR / "build.py"), str(out), "macos27"],
                check=True,
            )
            report = json.loads((out / "report.json").read_text(encoding="utf-8"))
            self.assertTrue(report["built"])
            self.assertRegex(report["cdhash"], r"^[0-9a-f]{40}$")
            dylib = out / "lib/libunixnu_ids_compat.dylib"
            self.assertTrue(dylib.is_file())
            self.assertIn("lib/libunixnu_ids_compat.dylib", report["files"])

            lipo = subprocess.check_output(["lipo", "-archs", str(dylib)], text=True).strip()
            self.assertEqual(lipo, "arm64e")
            otool = subprocess.check_output(["otool", "-l", str(dylib)], text=True)
            self.assertNotIn("__mod_init_func", otool)
            self.assertIn("/usr/lib/libunixnu_ids_compat.dylib", otool)

    @unittest.skipUnless(platform.machine() == "arm64", "requires an arm64 macOS host")
    def test_sec_key_p256_and_ngm_full_device_identity_asan(self) -> None:
        sdk = subprocess.check_output(["xcrun", "--sdk", "macosx", "--show-sdk-path"], text=True).strip()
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
                    str(IDS_COMPAT_DIR / "IdsCompat.mm"),
                    str(src),
                    "-o",
                    str(exe),
                ],
                check=True,
            )
            env = dict(os.environ)
            env["UNIXNU_IDS_COMPAT_DISABLE"] = "1"
            res = subprocess.run([str(exe)], env=env, capture_output=True, text=True, timeout=30.0)
            self.assertEqual(res.returncode, 0, f"rc={res.returncode}\nstdout:\n{res.stdout}\nstderr:\n{res.stderr}")
            self.assertIn("PASS: ids-compat P-256 + Kyber1024 + NGMFullDeviceIdentity + BAA", res.stdout, res.stdout)

            # Verify UNIXNU_IDS_COMPAT_BAA_COMPAT=0 kill switch preserves native BAA behavior
            env_kill = dict(env)
            env_kill["UNIXNU_IDS_COMPAT_BAA_COMPAT"] = "0"
            res_kill = subprocess.run([str(exe)], env=env_kill, capture_output=True, text=True, timeout=30.0)
            self.assertEqual(
                res_kill.returncode,
                0,
                f"kill-switch rc={res_kill.returncode}\nstdout:\n{res_kill.stdout}\nstderr:\n{res_kill.stderr}",
            )
            self.assertIn("baa_sup=0", res_kill.stdout, res_kill.stdout)

            # Cross-process arm64e ids-compat <-> pure-arm64 unixnu-corefp-helper IPC round-trip
            helper_staged = base / "helper-asan"
            subprocess.run(
                [sys.executable, str(COREFP_HELPER_BUILD), str(helper_staged), "host", "--asan"],
                check=True,
            )
            helper_bin = helper_staged / "bin/unixnu-corefp-helper"
            sock_path = base / "corefp.sock"
            adi_root = base / "adi"
            proc = subprocess.Popen(
                [
                    str(helper_bin),
                    "--socket",
                    str(sock_path),
                    "--lib",
                    str(base / "absent.so"),
                    "--adi-root",
                    str(adi_root),
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            try:
                deadline = time.monotonic() + 5.0
                while not sock_path.exists():
                    if proc.poll() is not None:
                        raise RuntimeError(f"helper exited early: {proc.stderr.read()}")
                    if time.monotonic() > deadline:
                        raise TimeoutError("timed out waiting for corefp helper socket")
                    time.sleep(0.02)
                res_ipc = subprocess.run(
                    [str(exe), str(sock_path)],
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=30.0,
                )
                self.assertEqual(
                    res_ipc.returncode,
                    0,
                    f"ipc rc={res_ipc.returncode}\nstdout:\n{res_ipc.stdout}\nstderr:\n{res_ipc.stderr}",
                )
                self.assertIn("COREFP_PROBE=", res_ipc.stdout, res_ipc.stdout)
                self.assertIn('"socket_mode":"0666"', res_ipc.stdout, res_ipc.stdout)
            finally:
                proc.terminate()
                h_out, h_err = proc.communicate(timeout=10.0)
            self.assertEqual(proc.returncode, 0, f"helper rc={proc.returncode}\nstdout:\n{h_out}\nstderr:\n{h_err}")


if __name__ == "__main__":
    unittest.main()
