# Xiaomi 13 Pro \(pubglite55\)

[pubglite55/UniXNU-nuwa](https://github.com/pubglite55/UniXNU-nuwa)

<div v-pre>

Xiaomi 13 Pro \(nuwa, SM8550\) Format 2 port maintained on a-track-ios18 for iOS 18.6.2 \(22G100, iPhone14,3 D64AP\), with iOS 27.0.1 \(24A446, iPhone17,2 D94AP\) retained through OS overrides and its historical source tag. Historical per-area hardware evidence remains scoped to its recorded OS and revision; it does not verify the current 22G100 zero-stub candidate.

Source record: [porting.toml](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/porting.toml), `549841a38dc8b3b651073f5f18b70a96cebdc24a`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `device-verified` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `device-verified` |
| [GPU](#gpu) | `implemented` |
| [Network](#network) | `implemented` |
| [Audio](#audio) | `device-verified` |
| [Power](#power) | `device-verified` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`implemented`

### Hardware and dependencies {#configuration-inputs}

- SM8550; default iOS 18.6.2 \(22G100, iPhone14,3 D64AP\), retained iOS 27.0.1 \(24A446, iPhone17,2 D94AP\), and pinned UniXNU-sm8550-common feed.

### Configuration {#configuration-configuration}

- board.soc\_source = sm8550; board.os\_profile = ios-18.6.2-22G100; schema\_version = 2; explicit ios-27.0.1-24A446 overrides retain the xnu-12377 baseline.

### Procedure {#configuration-procedure}

- From the CI-version UniXNU checkout with unixnu-patches applied, run ./unixnu defconfig nuwa\_ios27\_defconfig -D ../UniXNU-nuwa --os ios-27.0.1-24A446, then ./unixnu status --json -D ../UniXNU-nuwa --os ios-27.0.1-24A446.
- Run ./unixnu defconfig nuwa\_ios18\_defconfig -D ../UniXNU-nuwa --os ios-18.6.2-22G100, then ./unixnu status --json -D ../UniXNU-nuwa --os ios-18.6.2-22G100.
- Run python3 scripts/porting-record.py check --device ../UniXNU-nuwa; on Windows invoke the available Python interpreter explicitly.

### Development findings {#configuration-findings}

- 2026-12-19 Placeholder bundle quarantine and AppPlaceholders mask \(host-verified; ARM CI 50520616927 success and offline verification passed; device verification pending, 3705933 in RESTORE\_MODE\): syslog on 971d4e4 shows the Data seed copied 38 OS placeholder bundle containers and /System/Library/AppPlaceholders added 40 more, so lsd/installd registered incomplete placeholder records, appstored retried MobileAsset SystemApp bootstrap against a 403 catalog URL, and SpringBoard showed Waiting or Unable to Install. Added patches/xnu-11417/nuwa-staged-placeholder-cleanup.patch \(last in series, inside XNU\_OWNER\_DATA\_MOUNT with a DEVELOPMENT\|\|DEBUG \#error guard\): after the owner Data mount and before launchd, native\_staged\_placeholder\_cleanup on owner-staged-apps=1 moves the 38 UUID containers once to Application.placeholders.bak with a /private/var/db/.unixnu-placeholder-bundle-quarantine marker \(ENOENT ignored, failures retry, no panic\), creates /private/var/ngpu/empty and binds it read-only over /System/Library/AppPlaceholders every boot, and exports native\_staged\_placeholder\_status/moved/error to BootLog. Updated unixnu-patches/0002-make-data-seed-first-boot-migration.patch to clear and recreate containers/Bundle/Application with its original mode when building a new seed; no existing CI seed cache was removed. Offline verification: prelink 0 unresolved/0 stubs, args 972 B, APFS 0x32189c4 1-byte 0x54000483-&gt;0x5400048b \(local signature matcher now allows the two branch displacements shifted by +0x118 while retaining the unique 128-byte context\), FIPS HMAC 4b8e17b4e5a7e4fbf2bf7c1734d2297e48c48a2f8ccc287e10071e074b545ddb resealed=false, boot.img sha256 f8eab44a34ea20a1274f44e31e2da47864914b54b073ac2e6c6f83cc59bed7b6, cust.img sha256 fc326ddefb91a7a238341e6629b23945e46f369f176b04c3594720f07b156f62.
- 2026-12-19 Extended-range shader blend patch \(device-verified\): added unixnu-patches/0011-nuwa-ios18-extended-range-blend.patch on top of 0010 to compute blended BGR10\_XR/BGRA10\_XR/RGB10A8\_2P\_XR10 outputs in the metal2vulkan fragment shader over a synthesized framebuffer fetch \(link disables hardware blend/ColorAttachmentBlend usage\); cargo check passed for metal2vulkan and metal2vulkan-runtime; ARM CI 50479598764 success, offline verification passed \(APFS 0x32189c4 1B, FIPS HMAC, root pieces 32/32\), flashed boot\_b+cust on 3705933 \(recovery\_a/b restored official, unixnu untouched\), usbmux enumerated iPhone14,3 18.6.2 22G100 and user confirmed screen works \("这次可以了"\).
- 2026-12-19 Blank persistent Data store auto-init \(host-verified; CI and device verification pending\): added patches/ramblock/0001-auto-init-blank-persistent-store.patch and applied it to UniXNU/drivers/RamBlock in package.yml. A freshly flashed unixnu partition has a blank SHNGDATA window \(header 1\); with data-persist=2 and no data-reset=1 boot arg, PersistOverlay::open returned Kept \(state 7\) and NativeRamBlock refuses every write on &gt;2 GiB Data seeds with kIOReturnNotReady, flooding disk2 errors until backboardd aborts on Metal pipeline creation. The patch initialises only a clean header-1 window on the first write-mode boot \(Fresh state 3, then Resumed state 2\); damaged \(2\) and other-seed \(3\) headers remain Kept.
- 2026-12-19 Dual-system cust+unixnu layout \(host-verified only; CI and device pending\): board.toml moves \[userdata\] to first\_lba=31946752 last\_lba=61850618 \(114.074 GiB unixnu root partition\), sets \[payload.runtime\].data\_gib and the iOS 27 override to 100, and package.yml switches the Data seed cache prefix to v2 \(first build needs init\_data=true\), builds cust.img and the unixnu SHNGROOT v2 root image with sparse pieces split across two artifacts, and stops publishing payload.img. Added patches/shengufs/nuwa-unixnu-root-partition.patch and scripts/build-cust-image.py and scripts/build-unixnu-root-image.py.
- 2026-12-19 Display zero-swap root cause and launchd env revert \(host-verified only; CI/device pending\): 22G100 QuartzCore initializes byte 0x1ed7c1739 as MGGetSInt32Answer\(ChipID\)==0xfe00; device ChipID=0x8110 \(lockdown-info.json 33040\) keeps it 0, so the 0x18476ea7c tbnz is never taken and 0009 is a no-op. The 2b6a816 com.apple.backboardd launchd env forced CA\_DISPLAY\_EDR\_HEADROOM=1 before QuartzCore init\_debug \(float option 20 at 0x1ed7c5910; bool 146 CA\_ALLOW\_EDR\_MIRRORING at 0x1ed7c5aaa\), bypassing the headroom&gt;1 &amp;&amp; peak&gt;8 early RGhA return at 0x18476e9e0 and steering 22G100 to an unsupported extended-range surface \(Pb3a8Xm\_TedrA2Xhfn / edr\_scale\_lph\), so NativeLegacyDisplay::validateSwap rejected all swaps. Removed the backboardd launchd env block, keeping the 0010 translator crash-loop fix and the Metal plugin runtime setenv timing used by earlier working builds.
- 2026-12-16 74098d9 crash-loop fixes \(host-verified only; CI and device verification pending\): 3705933 syslog/crash reports showed backboardd/QuartzCore aborting on Pb3a8Xm\_TedrA2Xhfn \(edr\_scale\_lph fetching RGB10A8\_2P\_XR10\) and cameracaptured hitting 128 MB per-process jetsam every \~3-4s. Added unixnu-patches/0010-nuwa-ios18-extended-range-fetch.patch, patches/adrenometal/0009-framebuffer-branch-22g100.patch \(accept 22G100 tbnz 0x37000848\), board.toml com.apple.backboardd launchd env \(CAEnableDeepFramebuffer=0 and EDR/compression overrides\), and a 512 MB cameracaptured floor in patches/xnu-11417/nuwa-jetsam-min-memlimit.patch.
- 2026-12-16 ARM CI 49742096643 build fix: replaced ip\_type\(port\) with ip\_kotype\(port\) in the zzzz-sheng-ipados27-bringup.patch self-VM kobject grant hunk for xnu-11417 \(ARM package failed compiling ipc\_kobject.c line 606: undeclared ip\_type\); hunk re-verified git apply --check against clean xnu-11417.140.69 ipc\_kobject.c. CI rerun pending.
- 2026-12-16 Workspace archive batch 3: added historical ports/UniXNU-nuwa skeleton sources under workspace/archive/ports/; binary build artifacts excluded; no device repo code changed.
- 2026-12-16 Workspace archive batch 1-2 \(docs/status/guides/skills/scripts/refs/notes\): copied reviewed workspace-level project files into workspace/ inside the device repo; excludes downloads/, .tmp/, .tools/, work clones, device logs, credentials, binary artifacts, and keeps the 3 untracked Bluetooth baseline scripts untouched.
- 2026-12-16 Camera crash fixes \(uncommitted, host-verified patch application only; CI and device verification pending\): added patches/adrenometal/0005-coreimage-nbfunction-metadata.patch \(NBFunctionConstant -isRequired and NBFunction -returnType returning NBFunctionUnknownReturnType with dataType 0xffff for cameracaptured CoreImage PortraitFilters prewarm\), 0006-binary-archive-empty-fallback.patch \(reject ImageIO.framework HDR Metal archive and return an empty NMBAR archive for Mach-O/AIR Apple precompiled .metallib such as CameraUI ShutterLiquid.metallib so CameraUI no longer aborts on a nil archive\), 0007-imageio-hdr-library-reject.patch, 0008-shared-buffer-bytes-copy.patch \(direct memcpy for Shared newBufferWithBytes avoiding sandbox-refused mach\_vm\_read\_overwrite\), added \[payload.runtime.launchd\_job\_environment."com.apple.cameracaptured"\] CI\_ENABLE\_METAL\_GPU=0 / CI\_SKIP\_PREWARMING\_SDOF\_RENDERING=1 to board.toml, and added self-task mach\_vm\_\* kobject-filter grants to patches/xnu-11417/zzzz-sheng-ipados27-bringup.patch. Device crash reports proved CameraUI SIGABRT at arrayWithObjects:count: with a nil binary archive and cameracaptured SIGSEGV in CoreImage +\[CIKernel kernelWithString:fromMetalLibraryData:\]. Full AdrenoMetal patch series 0001..0008+zz verified git apply clean; modified zzzz hunk verified git apply --check against clean xnu-11417.140.69 ipc\_kobject.c. No CI run or flash performed.
- 2026-12-16 iOS 18.6.2 22G100 batch \(uncommitted, host-verified only; CI and device verification pending\): board.toml raises dram\_size/owned\_memory\_size to 0x200000000 \(8 GiB\), payload.size\_mib to 185, vsync to 120, moves firmware\_tools=\[scripts/stage-video-firmware.py\] into the ios-18.6.2-22G100 runtime override, and adds camera\_tool/camera\_target; patches/xnu-11417/series adds nuwa-8gib-bootstrap-tables.patch and nuwa-camera-d64-mount.patch; unixnu-patches/0009-nuwa-camera-runtime-addon.patch adds camera runtime directory staging and trust bundle naming; BootWatchdogPolicy.c enables cameracaptured and built-in nuwa-panel-hz=122 nuwa-te-sync=1 vm\_compressor=2 jetsam-min-mb=128. No CI run or flash was performed.
- 2026-12-15 1241e0c live USB diagnostics on 3705933 proved PM8550B HAP525\_HV kernel driver initialized cleanly \(apid=\(631,632,556\), rev=4.0/ptn=4/hbst=0x2, hv=1, fault=0x0\) and audiomxd activated Actuator, while missing IODeviceTree:/product/haptics caused UIKit \_UIKBFeedbackGenerator to report Haptics: unsupported; added \[adt.product.haptics.u32\] \(closed-loop=1, supports-3rd-party-haptics=1, power-control-features=2\) to board.toml. Hardware-verified on 3705933 \(local-fix-haptics-2800mv\): /product/haptics ADT + 2800 mV PM8550B VMAX confirmed working with crisp strong haptics; balanced dual-speaker stereo confirmed normal.
- 2026-12-15 CI 49473024910 build fix: added patches/ath12kwifi/0007-fetch-archive-mirrors.patch with verified SHA-256 fallback mirrors \(sources.buildroot.net, downloads.yoctoproject.org\) for wpa\_supplicant-2.12.tar.gz when w1.fi TLS handshakes time out, wired tests/source\_fetch\_test.py into package.yml after applying Ath12kWifi patches, and removed stale lastPressNs reference in package/ButtonProbe.cpp. Hardware verification pending.
- 2026-12-15 Batch 1 \(UniXNU-fuxi 6229f23 + crdroid nuwa DT alignment, Wi-Fi 5/6 frozen\): updated board.toml \(unpinned gpu-dcvs-min=8, added edge-prime-cpu=7 and cpufreq-boost=1, switched audio=1-&gt;audio=5 for WCD9385 AMIC1 mic, added \[adt.product.bytes\] display-corner-radius=42pt 2a00000001000000; all 22G100 cmdline entries stay &lt;1000 B\), expanded patches/xnu-11417/nuwa-appleid-compat-inject.patch with jetpackassetd / System/Applications/AppStore + root-agnostic suffixes \(\#if DEVELOPMENT \|\| DEBUG preserved\), and added thermal\_policy\_host/thermallevel\_host/thermal\_host/nuwa\_haptics\_host/check-battery-host.py CI gates to package.yml. Hardware verification pending.
- 2026-12-14 Real-device test on 980f258 \(3705933\) reported Bluetooth could not turn on, downloaded apps failed to open, and Apple Account sign-in failed with unknown verification error. Wired full 22G100 userspace adapters in board.toml \(bluetooth=1 with bluetooth\_tool=scripts/build-bluetooth-userspace.py, appsync=true with appsync\_tool=scripts/build-appsync.py, appleid\_tool=scripts/build-appleid-userspace.py\), added unixnu-patches/0007-nuwa-ios18-appsync-appleid-runtime.patch, added \#if DEVELOPMENT \|\| DEBUG guarded patches/xnu-11417/nuwa-appleid-compat-inject.patch, expanded nuwa-vmm-present-proc-filter.patch with bluetoothd/BlueTool/mobileactivationd, and updated BootWatchdogPolicy.c to keep amsengagementd/adid/identityservicesd active by default \(nuwa-ids=0 escape hatch\). Hardware verification pending.
- 2026-12-14 Added the 22G100-only xnu-ids test entry \(nuwa-ids=1\). The stock identityservicesd launchd job is omitted from the lite disable list only on this opt-in boot. Ordinary boot retains the previous isolation for the observed synchronous XPC wait. Location and telephony restrictions remain. Check policy bytes with scripts/check-boot-watchdog-policy.py. Apple Account login and iCloud sync remain unverified.
- 2026-12-14 Bluetooth controller wiring \(22G100 only\): added QcaBluetooth to os\_overrides."ios-18.6.2-22G100".components, bound it via embedded\_components to build-nuwa-legacy-display-27.py, added firmware\_tools=\["scripts/stage-bluetooth-firmware.py"\], and enabled bluetooth=2 in board.toml \(normal/usb-debug kernel\_args 953/979 B, &lt;1000 B\). Mode 2 starts the UART.SK controller with stock 22G100 services without mounting the 24A446 userspace adapter; ios-27.0.1-24A446 overrides unchanged.
- 2026-12-14 93803d1 SHLOG follow-up \(audio silence, 5 GHz wipe, 60 s ARP stall, Wi-Fi 6 / WPA3-SAE\): added patches/ath12kwifi/0005-ath12k-reg-5ghz-range.patch \(fix Linux v7.0.14 ath12k/reg.c:301-330 band\[\] indexing and single\_pdev\_only 5 GHz freq\_range preservation when 6 GHz reg rules are absent in CN\) and patches/ath12kwifi/0006-bss-ie-buffer-and-tlv-clip.patch \(enlarge nw\_bss\_info.ie 384-&gt;1536 bytes with strict 802.11 IE TLV boundary clipping\); wired wifi\_scan\_host and check-ath12k-reg-5ghz.py into package.yml. Hardware verification pending.
- 2026-12-13 a5bf52e SHLOG follow-up \(audio silence, Wi-Fi 5 GHz/11ax/Open, third-party app launch\): added three \#if DEVELOPMENT \|\| DEBUG guarded xnu-11417 patches \(nuwa-virtual-timebase-24m.patch for 5/4 24 MHz kernel+userspace timebase with verified 22G100 \_mach\_absolute\_time and \_mach\_continuous\_time in-place fixups plus RT quantum clamp; nuwa-vmm-present-proc-filter.patch hiding kern.hv\_vmm\_present from media/audio/AppStore/AuthKit daemons; nuwa-adhoc-appbundles.patch rescuing /var/containers/Bundle/Application signatures with XML csops entitlements fallback and adding ShengAudioUserClient to native\_adreno\_connect\_granted\), added patches/ath12kwifi/0004-open-wifi-control-port.patch gating PAE control\_port on WPA/RSN/SAE and omitting 0-byte password TLV on Open joins, and updated BootWatchdogPolicy.c to enable appsync=1 via PE\_builtin\_boot\_args \(0 extra cmdline bytes\) and disable crash-looping com.apple.lskdd/com.apple.airplayd. FairPlay-encrypted App Store binaries \(cryptid=1\) remain limited by absent SEP/FairPlay hardware; all fixes await on-device verification.
- 2026-12-13 package.yml runs check-audio-mix.py as part of the audio tests. This adds synthetic PCM and routing coverage on the selected runner without changing any board, boot, cache or seed parameters.
- 2026-12-12 enables log-wifi=1 for the audio/Wi-Fi candidate; normal/debug arguments remain 941/967 bytes. No OS switch, seed reset or cache-policy change; manual runner macos-15 ARM64 requested by user.
- 2026-12-09 hardware follow-up: 61f86bc reached the iOS desktop and Windows 05AC:12A8 enumeration, but host communication and audio still failed. SHLOG 0x1358d559 has USB on=1/irq&gt;0 alongside cable PM ret=8; props=c means configuration-string/cable resource only, and evcount=0 is a pending count. Retained USB resets cluster at 120-151 s and 943 s, not continuously. Slot relative time starts at the log writer; align its absolute timebase before correlating msgbuf. No USB implementation change follows from these observations. See docs/geni-i2c-error-completion.md.
- 2026-12-08 follow-up: rejected 239bc84 gated-cable ABI guesses; restored all 22G100 XDCI names/signatures to db3f08d and retained original compiler diversity checks. New 0005 changes only configuration-string standardMuxOnly to standardBringup \(16 bytes including NUL\); PM calls/retries and all 0001-0004 patches stay unchanged for a single-variable USB comparison. Early host gate now checks all 105 private XDCI slot diversities using the builder discriminator. No 0005 device result or keyboard fix exists. See docs/usb-audio-0005-minimal.md.
- 2026-12-08 USB+audio follow-up: 0003 fixed to use functional-bitfield masked readback \(SCTLR.M, CBAR.TYPE, TCR2.PASize, TCR fields, S2CR TYPE/CBNDX\) instead of whole-word equality that falsely fails on Qualcomm firmware IMPLDEF/VMID/EAE bits; added configureDwc3Smmu failStep telemetry into native\_usb\_stats\[7\] \(0xeXYY...\) so failures survive msgbuf wrap. AudioProbe.setupSmmu now uses smmu\_plan\_bypass\_scan \(share existing valid bypass bank, else allocate highest unused SCTLR.M=0 bank\) with per-stream diag in native\_audio\_smmu\[16\] and new \[audio-smmu\] BootLog row. board.toml adds log-audio=1 alongside log-sys=1, drops aks-sls=3 \(995 B; default lock state becomes 0, not 3\). Host tests: QcomDwc3 smmu\_host \(masked readback cases\) and TouchBoardTests \(bypass scan cases\) both PASS with -Werror; CI runs both.
- 2026-12-08 USB preparation \(host only\): 0001+0002 adopt the exclusive USB SID 0x40 firmware bank; 0003 checks all persistent context registers, rejects invalid table PA and TLB sync timeout, and routes the selected stream to FAULT while reprogramming. The host suite covers fresh/adopted paths and injected write failures; package CI now runs SMMU and UCSI tests with -Werror. No nuwa/iOS 18 USB enumeration is yet verified; upstream iPadOS 27 README claims do not establish it. board.toml keeps log-sys=1 and usb=2 at 993 bytes. Run 47846428949 did not start compilation: GitHub reported unavailable hosted macOS ARM64 capacity.
- Separated Route A Format 2 work onto a-track-format2 while keeping working B-track iOS 16.7.16 intact on main.
- 2026-12-05 host check: the legacy no-OS defconfig command selected nuwa\_ios27\_defconfig under the default 22G100 profile, and porting-record check rejected the stale device.os\_profile. Align the record with board.toml and validate each profile explicitly; no board configuration or feed pin was changed.
- 2026-12-05 initial host inventory: local and GitHub refs showed eight remote branches, nine local branches and two tags. ios27-24A446-stable resolves to 7fc961c426ecf94d935e12bd2ebaa290f9fe9f4a; 5dee1c99a5f31e1469edce615141c9e341faed7b changed the default to iOS 18 while preserving iOS 27 overrides. The inventory-only ed7a6ad checkpoint did not yet create the requested maintenance branch.
- 2026-12-05 maintenance split: a-track-ios18 starts from ed7a6adc2172f10a172ea3fa51b7c0fb94305616, preserving the complete zero-stub history. Package and ABI-extraction push triggers now select this branch. All previous branch tips and tags, including a-track-format2 and main/B-track, are retained; shared scripts, both OS overrides, fixtures, patch series, feed pins and firmware selection are unchanged.
- Package concurrency now includes OS as well as branch and runner. Missing installation seeds fail closed on push; the first iOS 18 branch build restores the original pinned CI seed artifact with a checked SHA-256 instead of initializing a new identity.
- The initial branch documentation run 47533884494 compared all Format 2 history against unrelated B-track main because a branch-creation push has no before commit, reporting a historical backup path without ownership. The branch-local checker now uses the pinned package core, validates the full record structure, and compares changed-area ownership/findings against the actual push/PR base or ed7a6adc2172f10a172ea3fa51b7c0fb94305616 for branch creation. Missing or non-ancestor bases fail rather than skipping checks.
- Host checks of the split passed Actionlint 1.7.12, all workflow shell syntax, 15 seed-validation cases and six init-data argument combinations, plus explicit iOS 18/27 configuration checks resolving 106/102 ordered patches and the 13-area record check. These checks do not compile XNU or validate hardware.
- Retained iOS 27 USB fixtures usb-xdci-24A446.json and usb-xhci-24A446.json declare kernelcache 38e6d9fa5f789b8228f4617ef4c6d2a3fd8ab564abdc9b62920f1db53fc1780a, unlike the D94AP profile fa07057bf34f33af1ec26681ad0c87c13e5aaa548a300740eddb0e92876e5f95. This pre-existing donor mismatch needs separate review; configuration resolution alone does not qualify a current iOS 27 build.
- 2026-12-05 hardware observation: Fastboot/ADB were initially empty; later read-only Fastboot checks reported product nuwa, current slot a and 0xC000000 bytes for each boot partition. No 5ac4cc8 image has been flashed in this session. Flashing is paused for repository organization; the 44s display/IOReport regression remains unverified.
- Added unixnu-patches/ for ios-27.0.1-24A446 \(iPhone17,2 D94AP\) and fileset-24A446-d94ap-symbols.json.
- SoC feed pins UniXNU/UniXNU-sm8550-common at 2dc650ca76ae38715cd0712e60a44b14fe251745.
- Added \!scripts/policies/\*\*/\*.bin to .gitignore so root policy binary headers and trusted keys stay tracked in git.
- Updated sheng-startup-failure-log.patch context and hunk count \(5,7\) for iOS 27 so git apply accepts all 100 patches cleanly.
- Routed ShengUfs via \[kernel.embedded\_components\] to build-sheng-source-storage.py --policy-dir scripts/policies/ios-27.0.1-24A446 to avoid ambiguous \*24A446 lookup against UniXNU upstream policies.
- Added patches/xnu-12377/aston-iouserserver-compact-dispatch.patch \(-160 KiB \_\_DATA\_CONST\) and prelink-inputs failure upload in package.yml for iPhone17,2 24A446 layout fit.
- Applied patches/shengufs/\*.patch to device/drivers/ShengUfs in .github/workflows/package.yml while keeping upstream ShengUfs submodule pin intact \(feeds.py skips clean update on locally patched submodules\).
- Phase 1: added touch=4, touch-hid=1, cpufreq=4, thermal=1, thermal-ms=100, lite=1, log-display/sys/input/power=1, and \[payload.install\] menu entry to board.toml.
- Phase 2: enabled CONFIG\_XNU\_NATIVE\_ADRENO=y, Adreno740/AdrenoMetal components, gpu\_addon=true, and GPU kernel args \(gpu-power=9, gpu-metal=1, fb-gpu=1, fb-bgra=1, gpu-dcvs=1, gpu-addon=1, log-gpu=1\); added Rust 1.98.0 \(including /opt/homebrew/opt/rustup/bin PATH export\), shader/bison toolchain dependencies, and patches/adrenometal/ios-barrier-scope-render-targets.patch in package.yml.
- Phase 2 Run 2 fix: switched offline-legacy-unit-scale=3 \(matching ios-27.0.1-24A446 3x profile\), added gpu-owned-coherent=1, vsync=120, vsync-fixed=1, and no-lc=1 to kernel\_args, set wallpapers = \[\] in \[payload.runtime\], and added AdrenoMetal QuartzCore UUID + GPU scanout scaling patches plus GopFramebuffer scaled full-frame swap patch in package.yml.

### Completion criteria {#configuration-completion}

- defconfig, status, and porting-record checks pass locally and CI package workflow succeeds.

### Current limits {#configuration-limits}

- Host configuration checks are not hardware validation. This record retains historical iOS 27 evidence; the current 22G100 candidate requires separate device evidence. macOS and iPadOS overrides are omitted.

### Next action {#configuration-next_action}

- Continue iOS 18 development on a-track-ios18; keep a-track-format2, main, B-track, historical probes and tags unchanged. Validate the new branch CI and its preserved installation seed. Resume the 5ac4cc8 boot-only test only after fixing the build-versus-payload kernel SHA validation and completing independent delta/HMAC verification. Do not access userdata.

### Evidence {#configuration-evidence}

- `source`: [Format 2 board defaults to ios-18.6.2-22G100 and retains explicit ios-27.0.1-24A446 overrides](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/board.toml)
- `source`: [Pinned SM8550 SoC feed](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/feeds.toml)
- `source`: [iOS 27.0.1 \(24A446, iPhone17,2 D94AP\) OS profile definition](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/unixnu-patches/0001-ios-27.0.1-24A446-iphone17-2.patch)
- `host`: [2026-12-05: all commands passed with Python 3.14.8 on Windows against isolated UniXNU 137740473de6ce9026484f69eb3c5d1703cf77ee plus all five unixnu-patches, after correcting this record header. Explicit profiles resolve to arm64e, nuwa\_ios27/102 ordered patches and nuwa\_ios18/106 ordered patches; 13 structured areas checked. Host-only configuration validation, not a kernel build or device test; logs retained in workspace work/UniXNU-validate-5ac4cc8/validation-logs.](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/board.toml)
  Command: <code>python -B unixnu defconfig nuwa_ios27_defconfig -D ../UniXNU-nuwa --os ios-27.0.1-24A446; python -B unixnu status --json -D ../UniXNU-nuwa --os ios-27.0.1-24A446; python -B unixnu defconfig nuwa_ios18_defconfig -D ../UniXNU-nuwa --os ios-18.6.2-22G100; python -B unixnu status --json -D ../UniXNU-nuwa --os ios-18.6.2-22G100; python -B scripts/porting-record.py check --device ../UniXNU-nuwa</code>. Revision: `5ac4cc89a8346bc958163b8292cbc8df729f4c76`.

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- pubglite55/uefi-nuwa NuwaPkg DSC/FDF and stock ABL DTB sm8550-xiaomi-nuwa.dtb \(131353 bytes\).

### Configuration {#firmware-configuration}

- firmware.config = nuwa; firmware.dsc = Platforms/Xiaomi/nuwaPkg/nuwa.dsc.
- bootimg.image.header\_version = 3 with splash\_region dtb\_node injection.

### Procedure {#firmware-procedure}

- Run scripts/prepare-nuwa-firmware-dtb.py during firmware preflight to stage build/nuwa/nuwa.dtb.

### Development findings {#firmware-findings}

- Verified sm8550-xiaomi-nuwa.dtb starts with FDT magic 0xd00dfeed and omits splash\_region, so bootimg.dtb\_node adds /reserved-memory/splash\_region.
- nuwa ABL rejects v0/v1 boot images; header\_version = 3 is required.
- Moved board.toml path ownership solely to configuration area while routing ShengUfs via \[kernel.embedded\_components\] to build-sheng-source-storage.py --policy-dir scripts/policies/ios-27.0.1-24A446.

### Completion criteria {#firmware-completion}

- SILICIUM\_UEFI.fd and v3 boot.img build cleanly in CI and reach DarwinBoot on nuwa.

### Current limits {#firmware-limits}

- A-track Stage 1 firmware/boot.img not yet built on macOS CI.

### Next action {#firmware-next_action}

- Build firmware and boot.img via package.yml on macos-26.

### Evidence {#firmware-evidence}

- `source`: [Stages and validates uefi-nuwa stock ABL DTB for bootimg](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/scripts/prepare-nuwa-firmware-dtb.py)

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmDTPlatform`, `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- SM8550 GICv3, architectural timers, and cpu0..cpu7 topology \(3 E-cores + 5 P-cores in mainline DT\).

### Configuration {#cpu-configuration}

- dts/nuwa.dts includes sm8550.dtsi and sets smp=1, armcpu-spi-ipi=1, armcpu-self-ipi=1.

### Procedure {#cpu-procedure}

- Include ArmDTPlatform and ArmCpu from components.toml and verify SMP bring-up in Stage 1 logs.

### Development findings {#cpu-findings}

- 2026-12-16 dts/nuwa.dts moves the memory window to the 8 GiB high DRAM bank \(reg = &lt;0x8 0xc0004000 0x2 0x00000000&gt;\); CPU/GIC nodes unchanged. Host DTB compile check skipped locally \(no dtc\); CI dtc and device verification pending.
- Inherited SM8550 CPU/GICv3 configuration from UniXNU-sm8550-common.
- Moved board.toml path ownership solely to configuration area; ShengUfs is now bound via \[kernel.embedded\_components\] in board.toml.
- 2026-11-28 hardware boot of cea9aa7 ran 8-core SMP cleanly for 284s \(ios27-log-2\) to iOS 27.0.1 Lock Screen with zero panics or stalls.

### Completion criteria {#cpu-completion}

- All CPU cores initialize cleanly without early PANIC or IPI stalls on nuwa hardware.

### Current limits {#cpu-limits}

- CPUFreq/Thermal enabled next in Phase 1.

### Next action {#cpu-next_action}

- Verify cpufreq=4 and thermal=1 telemetry in Phase 1 hardware boot.

### Evidence {#cpu-evidence}

- `device`: [284s uptime \(rounds=143, 8 cores idle/scheduling active, write\_errors=0\) reaching iOS 27.0.1 Lock Screen](https://github.com/pubglite55/UniXNU-nuwa/actions/runs/46107285654)
  Command: <code>fastboot flash boot_a boot.img &amp;&amp; fastboot flash boot_b payload.img &amp;&amp; fastboot reboot (serial 3705933)</code>. Revision: `cea9aa76d2b45778899328924c2f83a5857910c8`.

## Memory and DMA {#memory}

`device-verified`

Components: `RamBlock`.

### Hardware and dependencies {#memory-inputs}

- 12 GiB physical DRAM, MMU-safe framebuffer region 0xb8000000+0x2b00000, and packed Data RAM disk.

### Configuration {#memory-configuration}

- memory@80000000 size 0x80000000; owned\_memory\_size = 0x130000000; data\_gib = 180.

### Procedure {#memory-procedure}

- Build RamBlock and boot with panic\_screen=true and packed Data RAM disk.

### Development findings {#memory-findings}

- 2026-12-16 8 GiB window implemented in source \(uncommitted, host-verified only\): dts/nuwa.dts memory@80000000 = &lt;0x8 0xc0004000 0x2 0x00000000&gt;, board.toml dram\_size/owned\_memory\_size=0x200000000, payload.size\_mib=185, and nuwa-8gib-bootstrap-tables.patch grows BOOTSTRAP\_TABLE\_SIZE to ARM\_PGBYTES\*34; stock DTB parse confirmed adspslpi-region@9ea00000 size 0x4880000 and gpio-reserved-ranges &lt;32 8&gt;. High-DRAM Device-GRE copy/zero paths were updated in AdspProbe.cpp and VideoProbe.cpp. CI and device verification pending.
- nuwa UEFI window leaves physical addresses above 0xBEE00000 unmapped during early boot; UEFI GOP splash sits at 0xb8000000.
- Moved board.toml path ownership solely to configuration area; ShengUfs is bound via \[kernel.embedded\_components\] to build-sheng-source-storage.py --policy-dir scripts/policies/ios-27.0.1-24A446.
- 2026-11-28 hardware run with data-reset=1 initialized 180 GiB SHNGDATA persistent overlay \(D st=3 hdr=1 pres=275268 wr=508251 cm=71315 er=0\).
- Phase 2: retained owned\_memory\_size=0x130000000, RamBlock, and data\_gib=180 configuration in configs/nuwa\_ios27\_defconfig across Adreno 740 integration.

### Completion criteria {#memory-completion}

- arm\_vm\_init completes and RamBlock exposes packed Data disk cleanly.

### Current limits {#memory-limits}

- First-boot data-reset=1 migration validated; subsequent normal boots rely on matching data.dbr cache.

### Next action {#memory-next_action}

- Confirm PersistentOverlay Resumed \(st=2\) on Phase 1 normal boot.

### Evidence {#memory-evidence}

- `device`: [RamBlock SHNGDATA write-back initialized cleanly \(st=3 er=0, 275268 persistent pages\)](https://github.com/pubglite55/UniXNU-nuwa/actions/runs/46107285654)
  Command: <code>Boot cea9aa7 on 3705933 with data-reset=1 and inspect SHLOG001 slot 142 via TWRP</code>. Revision: `cea9aa76d2b45778899328924c2f83a5857910c8`.

## Storage and root {#storage}

`device-verified`

Components: `ShengUfs`, `VerifiedRoot`, `VirtioMmioBlock`.

### Hardware and dependencies {#storage-inputs}

- SM8550 UFS LUN 0 userdata partition: first\_lba=3110976, last\_lba=61850618, lba\_bytes=4096 \(\~224 GiB\).

### Configuration {#storage-configuration}

- CONFIG\_XNU\_SOURCE\_STORAGE=y, CONFIG\_XNU\_SOURCE\_STORAGE\_TABLES="userdata", CONFIG\_XNU\_OWNER\_ROOT\_AUDIT=y, CONFIG\_XNU\_OWNER\_ROOT\_TRUST=y.

### Procedure {#storage-procedure}

- Compile ShengUfs + SourceStorage with ios-27.0.1-24A446 policy bundle and mount verified OS/SystemOS windows.

### Development findings {#storage-findings}

- 2026-12-19 Added patches/shengufs/nuwa-unixnu-root-partition.patch changing ShengUfs RootLayout.h default root partition name from userdata to unixnu \(including RootLayout/RootPath test fixtures\); board.toml \[userdata\] now describes the 114.074 GiB unixnu tail partition \(31,946,752..61,850,618, 4096 B LBAs\) and data\_gib=100. CI/device verification pending.
- userdata size \(240,597,577,728 bytes\) bounds data\_gib=180 safely below partition capacity.
- Committed iPhone17,2 OS/SystemOS manifest.header.bin and trusted-key.bin under scripts/policies/ios-27.0.1-24A446.
- Removed leftover ipados/macos policy directories under scripts/policies/ so build-sheng-source-storage.py uniquely resolves \*24A446 to ios-27.0.1-24A446.
- Bound ShengUfs via \[kernel.embedded\_components\] to build-sheng-source-storage.py --policy-dir scripts/policies/ios-27.0.1-24A446 so UniXNU upstream ipados-27.0.1-24A446 policy fixtures cannot cause ambiguous \*24A446 lookup.
- 2026-11-28 hardware test of 2f264fb on nuwa \(boot\_a + boot\_b FAT32\) booted full iOS 27.0.1 arm64e kernel through VM/IOKit \(pages=0x1256ff free=0x1242b5\) and panicked at NativeUfs.cpp:413: conflicting UFS stream mapping slot=2 smr=80000060 s2cr=2 \(XBL hands over stream 0x60 mapped exclusively to TYPE=TRANS CBNDX=2\).
- Added patches/shengufs/nuwa-smmu-adopt-firmware-bank.patch so SmmuTakeover.h adopts firmware-assigned exclusive TYPE=TRANS context bank 2 and reprograms it to VA64 pass-through.
- 2026-11-28 hardware test of cea9aa7 passed SMMU takeover, mounted SHNGROOT v2 + .vroot roots \(direct=752877 poison=0/0/0\), and booted iOS 27.0.1 userspace.
- Phase 2: retained unchanged SourceStorage UFS/SHNGROOT/SHNGDATA config in configs/nuwa\_ios27\_defconfig while enabling CONFIG\_XNU\_NATIVE\_ADRENO=y.

### Completion criteria {#storage-completion}

- SourceStorage mounts OS, SystemOS, and persistent Data volumes cleanly on nuwa.

### Current limits {#storage-limits}

- userdata must be initialized once with data-reset=1 via \[payload.install\] on a fresh disk.

### Next action {#storage-next_action}

- Retain SHNGDATA across Phase 1+ updates using matching GitHub Actions data.dbr cache.

### Evidence {#storage-evidence}

- `device`: [SMMU takeover + OS/SystemOS .vroot verification + UFS I/O \(direct=752877 poison=0/0/0, write\_errors=0\) succeeded](https://github.com/pubglite55/UniXNU-nuwa/actions/runs/46107285654)
  Command: <code>Flash cea9aa7 + SHNGROOT v2 userdata and dump 32 MiB SHLOG001 from UFS tail</code>. Revision: `cea9aa76d2b45778899328924c2f83a5857910c8`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- UEFI GOP 1440x3200x32 continuous splash framebuffer at 0xb8000000 \(size 0x2b00000\).

### Configuration {#display-configuration}

- CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY=y with scripts/build-nuwa-legacy-display-27.py \(D94AP ABI fixture\) and offline-legacy-\* args \(scale=3\); Phase 2 adds fb-gpu=1, fb-bgra=1, vsync=120, vsync-fixed=1, and scaled scanout patches.

### Procedure {#display-procedure}

- Build libNativeLegacyDisplay.late.a against iPhone17,2 IOMobileFramebufferLegacy ABI without unported GPU/sensor firmware blobs and test GOP scanout.

### Development findings {#display-findings}

- 2026-12-16 120 Hz LTPO source update \(uncommitted, host checks only\): NuwaPanelCore.h adds kManual60 \(from dsi-panel-m2-38-0c-0a-dsc-cmd.dtsi timing@wqhd\_60hz\_index\_00\) and kPeakRefreshDbvThreshold=328 \(80 nit\); NuwaPanelProbe.cpp adds nuwa-panel-hz=122 brightness-gated Auto120/Manual60 switching in nuwa\_panel\_level\(\), restores/halves TE SYNC\_CONFIG\_VSYNC on transitions, and records stats\[24..27\]; BootLog.c logs \[nuwa refresh\]. BootWatchdogPolicy enables nuwa-panel-hz=122 and nuwa-te-sync=1; board.toml sets vsync=120. Device verification pending.
- 2026-12-15 Ported fuxi f7d95cc backlight/Auto-Lock improvements into package/AppleARMBacklight.cpp: cached gDisplayOnTs with copyDisplayTimestamp\(\)/copyProperty\(\) \(const char\* and OSSymbol overloads\) so Auto-Lock polling does not reset displayOnContinuousTimestamp, tracked gLastLit, and added nuwa-dim-factor/fuxi-dim-factor pre-lock dim support without mutating Control Center slider level. Host pre-push checks pass; hardware verification pending.
- 2026-12-15 Batch 1 display/backlight alignment: raised NuwaPanelCore.h / AppleARMBacklight.cpp Samsung E6 12-bit DBV ceiling to 0xbff \(3071/4095\) with perceptual cubic \(t^3\) brightness curve, duplicate-write suppression, and 1500 ms delayed screen-off CPU/GPU downclock \(nuwa\_cpufreq\_display\_power/nuwa\_gpu\_display\_power, leaving Wi-Fi untouched\); linked ThermalLevel.late.o and NuwaHapticsProbe.o in build-nuwa-legacy-display-27.py. Hardware verification pending.
- 2026-12-14 Bluetooth build integration: build-nuwa-legacy-display-27.py links QcaBluetooth and BluetoothProbe.o for 22G100 and defines NUWA\_QCA\_BLUETOOTH=1 when compiling NuwaStage1Stubs.cpp; no display programming or ABI tables changed.
- 2026-12-13 build integration: track package/WifiProtocol.h in build-nuwa-legacy-display-27.py source\_sha256 manifest; no display programming or ABI tables changed.
- 2026-12-08 0004 build integration: add AudioI2cDiag.h and QcomDwc3Pm.h to build-report source hashes; no display programming or ABI tables changed.
- UEFI SimpleFb/DisplayDxe on nuwa runs at 1440x3200 BGRA with splash\_region injected via bootimg.dtb\_node.
- Aligned NativeHidInput.cpp include order in build-nuwa-legacy-display-27.py \(-I hid-headers/include -idirafter SDK Kernel headers before XNU flags\) with build-sheng-source-drivers.py.
- Emitted build/native-legacy-display/build-report.json \(archive\_sha256 and Stage 1 source\_sha256\) in build-nuwa-legacy-display-27.py to satisfy build-xnu-4k-baseline.sh link verification.
- Added all 41 arm64e weak\_import link fallbacks in NuwaStage1Stubs.cpp \(including D94AP native\_legacy\_request\_layout, ml\_static\_mfree\_prepare returning false, BootLog.c multi-line counters, and deferred probe/GPU/touch hooks\).
- Removed duplicate boot\_kthread\_report\_nth stub from NuwaStage1Stubs.cpp \(already provided by BootUiTraceProbe.o in libShengSourceStorage.a\).
- Dropped \_\_attribute\_\_\(\(weak\)\) from NuwaStage1Stubs.cpp so Apple ld -fixup\_chains does not emit DYLD\_CHAINED\_IMPORT entries rejected by XnuPrelink/kc\_image.py.
- Added aston-iouserserver-compact-dispatch.patch \(-160 KiB \_\_DATA\_CONST\) and 1-element strong native\_wifi\_\* overrides in NuwaStage1Stubs.cpp \(-72 KiB \_\_DATA\) to fit iPhone17,2 24A446 retained segment bounds.
- 2026-11-28 hardware test of cea9aa7 with data-reset=1 completed 7621 GOP CPU swaps \(0 failures, 11 ms copy\) and rendered iOS 27.0.1 Apple boot progress bar + Lock Screen.
- Phase 2: removed GPU stubs, added 4 non-conflicting guarded 1-element BootLog weak-ring overrides \(-13.8 KiB \_\_DATA; removed duplicate vfs\_lookup/sleh overrides\), and added iokit\_physical\_descriptor\_close\_notify fallback in NuwaStage1Stubs.cpp so Adreno740 + GpuPowerProbe link cleanly within iPhone17,2 headroom; enabled fb-gpu=1 and fb-bgra=1.
- Phase 2 Run 2 \(boot\_id=319158897, uptime=328s\): Metal/Turnip rendered 35661 GPU jobs, but NativeLegacyDisplay::validateSwap rejected 34249 frames with r=3 \(rect0=0,0,1125,2436 vs rect1=0,0,1440,3200\) and QuartzCore writes hit iPad17,3 offsets \(6e2b\); added patches/gopframebuffer/0001-scaled-fullframe-swap.patch, patches/adrenometal/0002-gpu-scanout-scale.patch, patches/adrenometal/0001-quartzcore-sites-per-dyld-shared-cache.patch, offline-legacy-unit-scale=3, and vsync=120/vsync-fixed=1.

### Completion criteria {#display-completion}

- SpringBoard Lock Screen renders via CPU GOP swap path on nuwa.

### Current limits {#display-limits}

- Panel brightness and DSI CMD-mode TE/VSync await Phase 3.

### Next action {#display-next_action}

- Verify scaled fb-gpu=1 / fb-bgra=1 Metal-accelerated GOP presentation on 3705933 after CI build completes.

### Evidence {#display-evidence}

- `device`: [Rendered iOS 27.0.1 Lock Screen at 1440x3200 via CPU GOP path \(7621 validated/retired swaps, 0 failures\)](https://github.com/pubglite55/UniXNU-nuwa/actions/runs/46107285654)
  Command: <code>Boot cea9aa7 with data-reset=1 and inspect SHLOG001 slot 142 on 3705933</code>. Revision: `cea9aa76d2b45778899328924c2f83a5857910c8`.
- `device`: [Confirmed black screen caused by validateSwap r=3 \(REJ2 rect0=0,0,1125,2436 rect1=0,0,1440,3200, rej=34249\) and iPad17,3 QuartzCore offsets \(6e2b\)](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/board.toml)
  Command: <code>Boot 953aaf6 + payload-coherent.img on 3705933 and decode SHLOG001 slot 164</code>. Revision: `953aaf685d63509feea2b0283c71a7763ae7c2bd`.

## Input {#input}

`device-verified`

### Hardware and dependencies {#input-inputs}

- PMK8550 PON \(PPID 0x013: Power bit 7, Vol- bit 6\), PM8550 GPIO6 \(PPID 0x18d: active-low Vol+ bit 0\), ST FTM5 SPI touch on TLMM 24/25/44-47.

### Configuration {#input-configuration}

- Compiles ButtonProbe.cpp for SPMI physical buttons, NuwaFtm5Touch.cpp for ST FTM5 SPI4 multitouch \(touch=4, touch-hid=1\), and D94AP NativeHidInput bindings.

### Procedure {#input-procedure}

- Enable buttons=1, touch=4, touch-hid=1, and offline-hid-input=1, and verify lock screen swipe/tap on nuwa.

### Development findings {#input-findings}

- 2026-12-16 NuwaStage1Stubs.cpp video symbol guards \(NUWA\_VIDEO\) preserve input/touch stubs unchanged; no input driver change in this batch.
- 2026-12-15 Fixed 3 -Wsign-conversion compiler warnings in package/ButtonProbe.cpp \(uint32\_t bit index in \_\_builtin\_ctz loops and press/debounce counters\); live 1241e0c boot confirmed \[nuwa-buttons\] armed \(pon\_apid=560 gpio\_apid=583 pdc=0x30000\).
- 2026-12-15 Fixed compile error in package/ButtonProbe.cpp by removing stale lastPressNs assignment left after dropping the unused array; verified production buttonsThread in C++17 and gnu++2b with -Werror. Hardware verification pending.
- 2026-12-15 Batch 1 button edge-latch alignment: ported gEdges IRQ latch, missed-click synthesis with 40 ms release contact-bounce guard, and power-key CPU/GPU display-wake hooks into package/ButtonProbe.cpp while preserving sheng\_buttons\_sleep\_check, gSwallowPower, and armPeripheral retry logic \(Wi-Fi untouched\). Hardware verification pending.
- 2026-12-14 Bluetooth build integration: guarded sheng\_bluetooth\_probe stub in NuwaStage1Stubs.cpp under \#ifndef NUWA\_QCA\_BLUETOOTH; button and ST FTM5 touch drivers unchanged.
- Prior B-track bring-up on nuwa verified SPMI Arbiter v7 PON+GPIO6 button mapping and ST FTM5 SPI4 initialization \(ldob12/ldom6 + 0xc0 0x21 0x01 THP-off sequence\).
- Moved board.toml path ownership solely to configuration area; ShengUfs is now bound via \[kernel.embedded\_components\] to build-sheng-source-storage.py --policy-dir scripts/policies/ios-27.0.1-24A446.
- Removed duplicate boot\_kthread\_report\_nth stub from NuwaStage1Stubs.cpp \(already provided by BootUiTraceProbe.o\).
- Made all stubs in NuwaStage1Stubs.cpp strong non-weak definitions so ld -fixup\_chains emits zero chained fixup imports.
- Added 1-element strong native\_wifi\_\* overrides in NuwaStage1Stubs.cpp \(-72 KiB \_\_DATA\) alongside aston-iouserserver-compact-dispatch.patch \(-160 KiB \_\_DATA\_CONST\) to fit iPhone17,2 prelink layout.
- 2026-11-28 hardware run of cea9aa7 verified ButtonProbe end-to-end: B st=3 irq=11 rep=11 mask=2 apid=560/583 pdc=30000 err=0 spur=0.
- Phase 1: replaced touch stubs with NuwaFtm5Core.h and NuwaFtm5Touch.cpp using narrow TLMM GPIO 24..25 / 44..47 windows and RPMh ldob12/ldom6 voting, normalized to NativeHidInput 30480x20320 space.
- 2026-11-28 hardware run of ff754ba \(CI run 46116260120\) verified ST FTM5 multitouch Lock Screen unlock and desktop navigation on 3705933.
- Phase 2: removed deferred GPU stubs and duplicate vfs\_lookup/sleh symbol overrides while keeping iokit\_physical\_descriptor\_close\_notify fallback and ST FTM5 touch and physical button drivers in NuwaStage1Stubs.cpp.

### Completion criteria {#input-completion}

- Physical buttons and ST FTM5 multitouch respond in iOS 27.

### Current limits {#input-limits}

- Keyboard cover not present on smartphone form factor.

### Next action {#input-next_action}

- Maintain ST FTM5 touch and physical buttons across Phase 2+ GPU builds.

### Evidence {#input-evidence}

- `device`: [ButtonProbe verified: st=3 irq=11 rep=11 apid=560/583 err=0 spur=0](https://github.com/pubglite55/UniXNU-nuwa/actions/runs/46107285654)
  Command: <code>Press hardware keys during cea9aa7 Lock Screen boot and inspect SHLOG001 [ext] B row</code>. Revision: `cea9aa76d2b45778899328924c2f83a5857910c8`.
- `source`: [Implemented ST FTM5 SPI4 touch driver for Format 2 NativeHidInput](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/package/NuwaFtm5Touch.cpp)
- `device`: [ST FTM5 touch unlocked iOS 27.0.1 Lock Screen and interacted with desktop icons](https://github.com/pubglite55/UniXNU-nuwa/actions/runs/46116260120)
  Command: <code>Boot ff754ba on 3705933 and swipe up from iOS 27.0.1 Lock Screen to Home Screen</code>. Revision: `ff754baa5e7c63b9a7d8e472438248c29230e5b5`.

## GPU {#gpu}

`implemented`

Components: `Adreno740`, `AdrenoMetal`, `AdrenoFirmware`, `AdrenoPM4`, `ArmSmmu4K`, `Sm8550Platform`.

### Hardware and dependencies {#gpu-inputs}

- SM8550 Adreno 740 \(0x43050a01\), GMU \(gmu\_gen70200.bin\), SQE \(a740\_sqe.fw\), ZAP \(a740\_zap.mbn @ 0x9b09a000\), aop-cmd-db@81c60000, and D94AP IOAcceleratorES ABI.

### Configuration {#gpu-configuration}

- CONFIG\_XNU\_NATIVE\_ADRENO=y; Adreno740 + AdrenoMetal selected; gpu\_addon=true; kernel args gpu-power=9 gpu-metal=1 fb-gpu=1 fb-bgra=1 gpu-dcvs=1 gpu-addon=1 log-gpu=1 gpu-owned-coherent=1 vsync=120 vsync-fixed=1 no-lc=1.

### Procedure {#gpu-procedure}

- Build Adreno740 + GpuPowerProbe against D94AP ioaccelerator-base-abi-24A446.json, build NativeAdrenoMetal.bundle + Turnip via build-boot-runtime.py, and verify Metal acceleration on nuwa.

### Development findings {#gpu-findings}

- 2026-12-19 Blended extended-range Metal pipelines \(device-verified\): second-round SHLOG/backboardd .ips on 3705933 showed Metal failed to build render pipeline Pw30rBsovXm\_TaltA2Xhf\_Isrc \(BGR10\_XR + Bsov blend\) with Unsupported\(Format\) at lower/stage\_io/extended\_color.rs; unixnu-patches/0011-nuwa-ios18-extended-range-blend.patch adds ExtendedRangeBlend/ExtendedRangeColor::blend, computes supported Metal blend factors/ops in the fragment shader over a synthesized framebuffer fetch \(raw tile value -&gt; extended\_range::tile\_value -&gt; blend -&gt; extended\_color::encode\), disables hardware blend and ColorAttachmentBlend usage in link for shader-blended extended-range attachments, and updates cache codec. Host checks: cargo check passed for metal2vulkan \(+serde\) and metal2vulkan-runtime, pre-push-check passed \(129 patches/221 scripts/host tests\). ARM CI 50479598764 success; offline verification passed \(0x32189c4 1B APFS patch, FIPS HMAC d63bb5bd..., 7z test, 32 root pieces rehashed\); boot\_b sha 2fbe7e61804c06bd0d4855c9f7ffc961b718d26b6c7e32ccabcb369c3f6d3a9a and cust sha dfac63a1700bf575109c892eed3c82df0bfdfde9ba805babb587c8aab375dfc4 flashed OKAY on 3705933 \(unixnu/boot\_a/userdata/super untouched\), recovery\_a/b restored official 4bc16c42..., set\_active b; usbmux enumerated iPhone14,3/18.6.2/22G100 \(UDID e648dcd9...\) at \~47s and user confirmed screen/SpringBoard works \("这次可以了"\). Receipts backups/pre-dual-20261219/recovery-restore-receipt.json and flash-93e8950-receipt.json.
- 2026-12-16 Extended-range framebuffer fetch and 22G100 framebuffer branch fixes \(host-verified only; CI and device verification pending\): unixnu-patches/0010-nuwa-ios18-extended-range-fetch.patch enables non-bfloat extended-range framebuffer fetch under identity domains via raw uint pushed texture reads and replace-blend handling in metal2vulkan \(cargo check + 45 compile/color\_writes + 49 extended\_range unit tests passed on 87a869f\); patches/adrenometal/0009-framebuffer-branch-22g100.patch accepts 22G100 0x37000848 in patchFramebufferBranch \(git apply --check passed\).
- 2026-12-16 Camera Metal fixes \(uncommitted; CI and device verification pending\): AdrenoMetal patches 0005/0006/0007/0008 add CoreImage NBFunction returnType metadata, CameraUI Mach-O metallib empty-archive fallback, ImageIO HDR Metal rejection, and direct Shared newBufferWithBytes memcpy for sandboxed Metal clients; XNU zzzz-sheng-ipados27-bringup.patch adds self-task mach\_vm\_\* kobject-filter grants. Verified full AdrenoMetal series applies cleanly on bfb49d4e.
- 2026-12-16 QcomIris VPU30 wiring implemented in source \(uncommitted; host video\_platform test passed\): build-nuwa-legacy-display-27.py builds QcomIris + Sm8550VideoCc/Sm8550AppsSmmu + VideoProbe/VideoToolboxProbe/IrisMedia/VtHost/VtParavirt for 22G100, guards NuwaStage1Stubs.cpp video symbols with NUWA\_VIDEO, and stages vpu30\_4v.mbn through stage-video-firmware.py \(SHA-256 verified, 2,306,664 bytes, prefix firmware/qcom/sm8550/sheng\). AdspProbe.cpp/VideoProbe.cpp now use volatile aligned copies for Device-GRE firmware windows under the 8 GiB high-DRAM layout. CI build and device VideoToolbox verification pending.
- 2026-12-15 Ported fuxi f7d95cc GPU boot-latency and QcomIris \_\_DATA improvements: removed hardcoded 2 s zapEnd\(\) and 10 s probe sleeps in package/GpuPowerProbe.cpp \(replaced with optional gpu-delay-ms=0\), exported native\_gpu\_metal\_stage/native\_gpu\_probe\_done, and wired optional gpu-dcvs-display-top; compacted QcomIris IrisMedia.cpp \(lazy IOMallocZero gTable/gRing, RingSize=64\) and VtHost.cpp \(vt\_host\_trace\[8\]\[112\]\), plus VtParavirt.cpp hostless telemetry and NativeSandboxGrantProcess/native\_vt\_connect\_granted prep. Host pre-push checks pass; QcomIris remains unwired pending nuwa vpu30\_4v.mbn and 22G100 VideoToolbox verification.
- 2026-12-15 Batch 2 Metal 4B buffer alignment \(B2-2\): added unixnu-patches/0008-nuwa-ios18-metal-buffer-4b-alignment.patch isolating the iOS 18 translator checkout \(.cache/gpu-reference/metal2vulkan-nuwa-ios18\) and capping non-threadgroup Root::Param base\_twos\(\) alignment to 4 bytes \(min\(2\)\) in metal2vulkan 87a869f. Host-verified: full unixnu-patches 0001..0008 apply cleanly on pinned UniXNU 13774047 with py\_compile PASS, and cargo test -p metal2vulkan --lib memory::plan::tests passed 49/49 \(including ios18\_buffer\_bases\_cap\_air\_alignment\_without\_strengthening\_it and threadgroup/global preservation\). CI rebuild and hardware verification pending; NativeAdrenoMetal is code-signed/trustcache-bound in kernel.macho.gpuaddon and not locally hot-patched.
- 2026-12-15 Batch 1 GPU DCVS/thermal alignment: updated package/GpuPowerProbe.cpp to use ThermalPolicy.h sheng\_gpu\_thermal\_cap\_level and sheng\_gpu\_dcvs\_decide \(floor=1 220 MHz, activeMin=2 295 MHz, span=3, 250 ms boost\) with nuwa\_gpu\_display\_power\(bool\) and preserved nuwa\_gpu\_dcvs\_wake\(\); removed gpu-dcvs-min=8 pin from board.toml. Hardware verification pending.
- 2026-12-14 Bluetooth build integration: guarded sheng\_bluetooth\_probe stub in NuwaStage1Stubs.cpp under \#ifndef NUWA\_QCA\_BLUETOOTH; Adreno 740 and Metal code unchanged.
- Derived exact D94AP \(iPhone17,2 / 24A446, kernelcache\_sha256 fa07057bf34f33af1ec26681ad0c87c13e5aaa548a300740eddb0e92876e5f95, slide 0x0\) IOAcceleratorES ABI from IOGPUFamily: gMetaClass=0xfffffff00b952818, vtable=0xfffffff008298490 \(+0x10\), C2=0xfffffff00a04e610/0xfffffff00a04e648, D2=0xfffffff00a04e680, getMetaClass=0xfffffff00a04e6f0.
- Placed embedded Adreno GMU/SQE/ZAP firmware images into \_\_TEXT,\_\_const \(.p2align 4\) in build-adreno740-kits.py because D94AP \_\_DATA\_CONST has 141 KiB headroom while \_\_TEXT has 383 KiB headroom.
- Linked GpuPowerProbe.cpp in build-nuwa-legacy-display-27.py and removed conflicting GPU stubs \(sheng\_gpu\_power\_probe, native\_adreno\_\*, native\_gpu\_\*\) from NuwaStage1Stubs.cpp.
- Added patches/adrenometal/ios-barrier-scope-render-targets.patch to guard MTLBarrierScopeRenderTargets under TARGET\_OS\_OSX for Xcode 26.6 iPhoneOS26.5 SDK compatibility.
- Added strong non-weak iokit\_physical\_descriptor\_close\_notify stub \(returning KERN\_FAILURE=5\) and dropped duplicate vfs\_lookup/sleh symbol overrides in NuwaStage1Stubs.cpp for clean arm64e Adreno740 + XNU kernel link.
- Phase 2 Run 1 \(953aaf68\) failed Turnip Vulkan device selection \(W1 PUB no device\) without gpu-owned-coherent=1.
- Phase 2 Run 2 \(953aaf68 + payload-coherent.img, boot\_id=319158897, uptime=328s\) proved Adreno 740 GMU/SMMU/SQE + IO-coherence + Turnip + metal2vulkan + NativeAdrenoMetal.bundle work end-to-end \(W0 R P4 e0, X7 K21 6711..6720, 35661 timed GPU jobs at 475 MHz, 36% busy\); remaining black screen came from NativeLegacyDisplay validateSwap r=3 \(1125x2436 vs 1440x3200\) and iPad17,3 QuartzCore write offsets \(6e2b\).
- Added patches/adrenometal/0001-quartzcore-sites-per-dyld-shared-cache.patch \(iPhone17,2 UUID 1892D244 QuartzCore offsets +0x4000\) and patches/adrenometal/0002-gpu-scanout-scale.patch \(scanout\_convert\_scale + scanout\_opaque\_scale AIR kernels\) alongside board.toml coherent/vsync/scale=3 args.

### Completion criteria {#gpu-completion}

- Adreno 740 GMU/SMMU/Metal addon initialize and accelerate UI rendering.

### Current limits {#gpu-limits}

- Phase 2 initially embeds sheng a740\_zap.mbn; if TZ PAS 13 rejects it on nuwa, nuwa stock a740\_zap.mbn will be extracted.

### Next action {#gpu-next_action}

- Build Phase 2 Run 3 in CI with QuartzCore iPhone17,2 sites + GPU/CPU scanout scaling patches and verify lit Metal UI on 3705933.

### Evidence {#gpu-evidence}

- `device`: [CI 50479598764 success; verified\_offline=true; boot\_b 2fbe7e61... and cust dfac63a1... flashed OKAY; usbmux enumerated iPhone14,3/18.6.2/22G100 at \~47s and user confirmed screen works \(这次可以了\)](https://github.com/pubglite55/UniXNU-nuwa/actions/runs/50479598764)
  Command: <code>fastboot -s 3705933 flash boot_b + cust -S 256M (recovery_a/b restored official; unixnu untouched), set_active b, reboot</code>. Revision: `93e8950af044d87a9dc3f04546a79631e471a79d`.
- `source`: [Shader-side blend for BGR10\_XR/BGRA10\_XR/RGB10A8\_2P\_XR10 attachments \(synthesized fetch read, factor/op evaluation, raw encode; link disables ColorAttachmentBlend usage\); cargo check passed for metal2vulkan \(+serde\) and metal2vulkan-runtime.](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/unixnu-patches/0011-nuwa-ios18-extended-range-blend.patch)
- `source`: [Verified 168-slot D94AP IOAcceleratorES base class ABI \(instance\_bytes=136, metadata overrides \[0, 1, 7\] only\)](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/scripts/data/ioaccelerator-base-abi-24A446.json)
- `device`: [Adreno 740 + Turnip + metal2vulkan executed 35661 GPU jobs at 475 MHz \(36% busy, IO-coherence on, W0 R P4 e0\)](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/board.toml)
  Command: <code>Boot 953aaf6 + payload-coherent.img with gpu-owned-coherent=1 vsync=120 vsync-fixed=1 no-lc=1 on 3705933 and inspect SHLOG001 slot 164</code>. Revision: `953aaf685d63509feea2b0283c71a7763ae7c2bd`.

## Network {#network}

`implemented`

Components: `Ath12kWifi`, `QcaBluetooth`.

### Hardware and dependencies {#network-inputs}

- Qualcomm WCN7850. Ath12kWifi pinned at 61c3fac; QcaBluetooth pinned at a474093 \(UART14 0x898000, GIC 493, TLMM 240, SID 0x423, GPIO 76-79/81/82, 3.2 Mbaud\). Apple80211 association requests of 592, 656 \(24A446\) and 900 \(22G100\) bytes.

### Configuration {#network-configuration}

- iOS18 uses wifi=5, preserved wpa\_supplicant and firmware, log-wifi=1, and bluetooth=1 \(QcaBluetooth UART.SK controller + 22G100 userspace adapter: BlueTool, patched 22G100 bluetoothd, QcaBTType0.dylib, com.apple.BlueTool root override, and pinned firmware/qca\).

### Procedure {#network-procedure}

- Run check-wifi-association.py and check-wifi-request-dispatch.py under C++17 and gnu++2b, plus wifi\_scan\_host.c, check-ath12k-reg-5ghz.py, test-native-ios18-bt.py, bluetooth\_platform.c, bluetooth\_hci\_trace.c, and WCN shared-power checks. macOS CI enables ASan/UBSan. Keep station authentication and NW\_STA\_UP checks intact.

### Development findings {#network-findings}

- 2026-12-16 porting.toml now lists the three untouched Bluetooth 22G100 baseline scripts \(scripts/check-bluetooth-22G100-sites.py, scripts/data/bluetooth-22G100-sites.json, scripts/test-bluetooth-22G100-sites.py\); Wi-Fi 5/6 remains frozen and no network code was changed in this batch.
- 2026-12-15 2617d89 live USB syslog on 3705933 proved two Bluetooth failures: \(1\) kernel \[bluetooth dma\] result=-5 stage=0 poisoned=1 because BluetoothProbe.cpp still used translating sm8550\_qup\_dma\_attach\(\) rejected by nuwa QHEE/TZ, causing \[bluetooth\] power=1 result=-5 / BlueTool script boot result 5 every 200 ms; switched BluetoothProbe.cpp \(and bluetooth\_controller.cpp\) to SmmuBypass.h smmu\_plan\_bypass\_scan\(\) + smmu\_configure\_bypass\(\) + 64-bit physical DMA PA matching nuwa AudioProbe/TouchProbe. \(2\) Disassembly of 22G100 bluetoothd confirmed 6 missing QcaBluetooth native\_ios27 parity patches; added UNKNOWN\_PRODUCT\_CHECK \(0x1003ab840\), VIRTUAL\_MACHINE\_CHECK \(0x10041ba5c\), HOST\_BUFFER\_STATUS \(0x1001d9630\), HOST\_FLOW\_UNSUPPORTED \(0x1001d9668\), ERRONEOUS\_STATUS \(0x1001d9724\), and volatile\_root\_keys\(\) \(readRootKeys 0x100711700..0x100711da4\) to scripts/native\_ios18\_bt.py, scripts/build-bluetooth-userspace.py, and scripts/test-native-ios18-bt.py. Hardware verification pending.
- 2026-12-14 Implemented version-locked 22G100 Bluetooth userspace adapter \(scripts/native\_ios18\_bt.py + scripts/build-bluetooth-userspace.py ios18 mode + scripts/test-native-ios18-bt.py\): builds arm64e-apple-ios18.0 BlueTool and QcaBTType0.dylib with 22G100 layout \(UUID 66A04CDE-599C-318C-AE20-804E2538F386, 11 USERLAND24 PAC capability getters, single kind=0 LE feature callback, ADV\_MODE=0x88, ADV\_CAPACITY=5\), switches board.toml to bluetooth=1 with com.apple.BlueTool UserName=root override, and hides kern.hv\_vmm\_present from bluetoothd/BlueTool. Synthetic patch and Type0.c host ABI checks pass; on-device Bluetooth enable/scan/pair verification pending.
- 2026-12-14 Build 49266916291 \(9816ccb\) passed the Bluetooth controller, GENI, H4/IBS, shared power and firmware tests. Offline checks confirmed seven QCA/GENI objects, the UART.SK control, 3.2 Mbaud ADT, both pinned firmware files and zero unresolved or stubbed functions. Renamed the inner boot text cursor to resolve the archive warning about shadowing the RX cursor.
- 2026-12-14 Extended check-nuwa-bluetooth.py to verify the packaged 22G100 bluetoothd, bluetoothuserd and BlueTool definitions, launch users, Bluetooth audio bundle and absence of a 24A446 Bluetooth overlay. The same cache check covers eight app and account jobs. These checks do not exercise pairing or account login.
- 2026-12-14 Bluetooth 22G100 controller wiring: verified nuwa stock DTB bindings \(QUP2 SE6 UART14 0x898000, GIC 493, TLMM 240, SID 0x423, GPIO 76-79/81/82, 3.2 Mbaud\), wired pinned QcaBluetooth \(a474093\) into 22G100 via build-qca-bluetooth.py --external-gcc \(reusing USB Sm8550Gcc.c\) and build-nuwa-legacy-display-27.py with archive symbol checks, updated stage-bluetooth-firmware.py to satisfy firmware\_tools \(explicit --fetch during CI preparation, offline staging using the report.json directory field, verified hmtbtfw20.tlv/hmtnv20.bin SHA-256\), and updated bluetooth\_platform.c to C11 \_Alignas\(4096\) for MinGW portability. Host GCC checks \(QCA GENI/runtime, platform DMA/UART14, HCI trace ring, WCN shared power C++17/gnu++2b, unixnu status ios18/ios27\) passed; 22G100 userspace bluetoothd adapter and on-device Bluetooth remain unverified.
- 2026-12-14 93803d1 SHLOG Boot \#1/\#2 root causes: \(1\) 5 GHz scanned cleanly before t=97667 ms \(5180/5220/5260/5745 MHz\) then vanished immediately after CN 11d regd update because upstream ath12k/reg.c:301-330 indexes cap.band\[\] by WMI\_HOST\_WLAN\_\* instead of NL80211\_BAND\_\* and gates 5 GHz on \!ar-&gt;supports\_6ghz, collapsing single\_pdev\_only WCN7850 freq\_range to 2.4 GHz when CN has no 6 GHz rules \(causing WMI\_SCAN\_EVENT\_START\_FAILED status=9 on 5 GHz batches\); fixed via patches/ath12kwifi/0005-ath12k-reg-5ghz-range.patch. \(2\) 2.4 GHz ARP replies arrived in 8 ms on wire yet configd arp\_session stalled 60.2 s \(RouterARPTimedOut\) because WifiNet.cpp attached BPF without calling bpf\_tap\_in\(\)/bpf\_tap\_out\(\); added both taps in on\_rx\_packet/if\_output. \(3\) 22G100 IO80211 \_\_performAssociation \(0x21038851c, 0x210388c88\) rejected WPA3-SAE when kCardCaps bit 75 \(byte 9 bit 3\) was unset; added SHENG\_WIFI\_CAP\_SAE=75u in WifiScan.h. \(4\) Enlarged nw\_bss\_info.ie 384-&gt;1536 bytes with strict TLV-boundary clipping in both nw\_mainline.c \(0006\) and WifiProtocol.h/WifiNet.cpp \(keeping nw\_bss\_info off the 16 KB XNU stack\) to avoid mid-IE truncation on Wi-Fi 6/7 beacons. \(5\) Added 24-byte bssid\_changed\_event \(reason at +0x14\) matching 22G100 CoreWiFi CWFXPCRequestProxy.m:2257. Hardware verification pending.
- 2026-12-13 a5bf52e SHLOG follow-up: 2.4 GHz WPA2/WPA3 works \(192.168.1.15, 151k RX / 93k TX, 0 refused\), but WCN7850 emitted 'received scan start failure event' on back-to-back scans \(dropping 5 GHz results\), kPhyMode hardcoded 0x8 \(11g\) despite live 11ax HE link, and Ath12kWifi unconditionally enabled PAE control\_port on Open joins. Added WifiProtocol.h and updated WifiNet.cpp with 80 ms post-hw-scan cooldown, 20 ms kEvScanDone scheduling for kScanTypeCached \(type 3\), no gAir poisoning on failed scans, HE/VHT/HT IE PHY detection reporting 11ax \(0x40\) + ifnet\_set\_baudrate sync, non-zero RSSI on link-down/kCurrentNetwork fallback synthesis, kCountryCode SET persistence, and SIOCDIFADDR; added patches/ath12kwifi/0004-open-wifi-control-port.patch. Hardware verification of 5 GHz scan, Wi-Fi 6 reporting, and Open join remains pending.
- 2026-12-13 900-byte joins validate printable ASCII, NUL and well-formed UTF-8 over the declared SSID byte length. Forward the original bytes including Chinese names and ignore unused padding. Host tests cover the 32-byte limit and malformed sequences.
- 2026-12-13 fa830d1 SHLOG boot 13745eb8 captured both attempts to join 902. At 277788 and 281389 ms, type 20 SET with length 900 returned EINVAL in the layout check before any station request. No locale GET appeared in the retained boot.
- 22G100 IO80211 e21ab28d9d7c315d94b1c1ee68119e76 builds a 900-byte request at 0x210387ad8. SSID length/data at 0x10/0x14, BSSID at 0x34 and key length/cipher/data at 0x40/0x44/0x4c match the 656-byte prefix. Decode only the verified prefix. Log a masked header on the first valid 900-byte decode and on invalid fields.
- 22G100 event 9 handling at 0x21037448c and 0x210394780 reads the first AP address at payload +0x10. For a non-scalar event 0x210394afc requests the result via type 21. Keep the 540-byte modern envelope, including the 24A446 result fields. Confirm this combination on hardware.
- 2026-12-13 revalidation: c4cb514 SHLOG retains slots 273..781 only, not the entire boot. No join line is retained; this does not prove no join occurred. SSID 902 uses 2437 MHz and 902-5G uses 5220 MHz, both already present in the original 20-channel table. Locale GET and the 26-channel table remain unqualified candidates, not an established root cause. Added full production Apple80211 dispatcher/reply host tests with station and OS substitutes, including negative missing-locale/reversed-reply regressions. Existing simulated association output no longer calls itself real joins.
- 2026-12-12 95e9c9d scans networks but user reports joining SSID 902 fails; generic congestion UI is not a root-cause code. Candidate fixes duplicate power-ON resetting lower join state, retains requested authentication metadata, completes interrupted joins once, suppresses nonpending failure duplicates and preserves real authorized automatic reconnect metadata. Raw NW\_STA\_UP remains required for success. Channel tables and credentials are unchanged; hardware verification pending.
- Exporting minimal wlan/bluetooth ADT placeholders avoids early launchd evaluation failures.
- Moved board.toml path ownership solely to configuration area; ShengUfs is bound via \[kernel.embedded\_components\] to build-sheng-source-storage.py --policy-dir scripts/policies/ios-27.0.1-24A446.

### Completion criteria {#network-completion}

- 2.4 GHz WCN7850 Wi-Fi is usable on the current 22G100 device; 5 GHz and Wi-Fi 6/6 GHz remain unavailable; QcaBluetooth controller and firmware passed CI for 22G100 \(bluetooth=2\) at 9816ccb. Device verification remains pending.

### Current limits {#network-limits}

- 2026-12-14 hardware result on 4ec6f68: 2.4 GHz is usable, while 5 GHz and Wi-Fi 6/6 GHz cannot be discovered or used. Wi-Fi repair is deferred. The 900-byte name guard still excludes non-UTF-8 binary SSIDs and control characters other than NUL; full association completion, DHCP, traffic and reconnect remain unqualified. The 22G100 build uses stock Bluetooth services. Controller startup, the system service connection, pairing and audio still need device evidence.

### Next action {#network-next_action}

- Check the Bluetooth power result and UART.SK connect/channel counters, discovery, pairing, A2DP and HID on nuwa when a device test is scheduled.
- Deferred by user: do not continue Wi-Fi repair in this work cycle. Preserve the 5/6 GHz failure as the current baseline; resume only when explicitly scheduled, then capture a fresh 22G100 SHLOG before changing Ath12kWifi.

### Evidence {#network-evidence}

- `source`: [Duplicate power-ON guard, auth metadata retention, interrupted-join completion, and nonpending failure suppression; hardware verification pending](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/package/WifiNet.cpp)
- `source`: [Fixed-offset fixtures exercise 592/656/900, WPA2 key formats, optional BSSID, invalid fields and masked logging.](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/scripts/check-wifi-association.py)
- `source`: [52 dispatcher cases passed in C++17 and gnu++2b on Windows with GCC 16.2 without sanitizers. Covers both buffer paths, 32-bit auth, event 9 and type 21 success and bad-key results with a substituted station.](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/scripts/check-wifi-request-dispatch.py)
- `host`: [Controller and packed QCA firmware checks passed on macOS. No device session.](https://github.com/pubglite55/UniXNU-nuwa/actions/runs/49266916291)
  Command: <code>python3 scripts/check-nuwa-bluetooth.py --work-dir $RUNNER_TEMP/nuwa-bt --unixnu ../UniXNU/out/nuwa/ios-18.6.2-22G100/nuwa_ios18/tree --runtime ../UniXNU/out/nuwa/ios-18.6.2-22G100/nuwa_ios18/runtime</code>. Revision: `9816ccb34878a028b4f113d79919aff866222689`.
- `source`: [The 22G100 probe stops the UART before attaching a dedicated 32 KiB DMA window. C++17 and gnu++2b host tests exercise controller startup, power release, mapping conflicts, timeouts and retries. CI also checks the final addon against the firmware manifest. The stock 22G100 services remain unmodified.](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/scripts/check-nuwa-bluetooth.py)
- `source`: [SM8550 UART14 clock rates, DFS handoff, bounded clock/TLB timeout, isolated QUP DMA tables, and ASID allocation passed with GCC 16.2 C11 -Werror alongside HCI trace ring and WCN shared-power C++17/gnu++2b host checks; hardware verification pending.](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/package/tests/bluetooth_platform.c)
- `source`: [Verified pinned hmtbtfw20.tlv and hmtnv20.bin SHA-256 and firmware\_tools report.json contract; hardware verification pending.](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/scripts/stage-bluetooth-firmware.py)

## Audio {#audio}

`device-verified`

### Hardware and dependencies {#audio-inputs}

- nuwa SM8550 ADSP/AudioReach, QUP2 SE0 at 0x00880000, CS35L41 at 0x40/0x42, reset GPIO183/182.

### Configuration {#audio-configuration}

- Current iOS 18 uses NUWA\_AUDIO\_CS35L41=1, audio=5 \(speaker + WCD9385 AMIC1 mic\), haptics=1 \(PM8550B 130 Hz / 2200 mV HV-LRA\), and log-audio=1; earlier Stage 1 stub observations below are historical.

### Procedure {#audio-procedure}

- Compile AudioI2cDiagTests.c with GeniI2c.c and -std=c11 -Wall -Wextra -Werror; retain TouchBoardTests. Build through package.yml with init\_data=false; qualify playback separately on hardware.

### Development findings {#audio-findings}

- 2026-12-16 ADSP/Qcom host coverage extended: AdspProbe.cpp uses aligned volatile stores/zeroing for the Device-GRE PIL window below the 8 GiB high-DRAM base; QcomQmp.c fallthrough comment fixed for -Wimplicit-fallthrough; pre-push and CI now run sheng\_sleep\_host \(472 checks\), qrtr\_host + QcomQrtr.c \(41 checks\), qcom\_adsp\_host + Qcom\*.c \(4184 checks\). Host tests passed with gcc -Werror; device verification pending.
- 2026-12-15 Hardware-verified on 3705933 \(local-fix-haptics-2800mv\): balanced dual-speaker stereo \(Left RMS 0.107 / Right RMS 0.117 / Both 0.155\) and PM8550B haptics \(/product/haptics ADT + 3600 mV tap\) confirmed working with user satisfaction; after user feedback, tuned continuous stream/direct VMAX to 2200 mV \(44 \* 50 mV, 1.33x nuwa 1650 mV RMS rating\) while keeping 3600 mV tap ceiling, updated NuwaHapticsProbe.cpp ready log and package/tests/nuwa\_haptics\_host.c \(69 checks\).
- 2026-12-15 1241e0c live USB logs and stereo video test on 3705933 confirmed bottom mic \(StartIO DigitalMic r=0\) and PM8550B HAP525\_HV ready \(apid=\(631,632,556\), rev=4.0/ptn=4/hbst=0x2, hv=1, fault=0x0\) while revealing two defects: \(1\) AudioProbe.cpp mapped amp 0 \(0x40 bottom, cirrus,right-channel-amp\) to I2S slot 0 and amp 1 \(0x42 top\) to slot 1, swapping L/R channels and D64AP AID8004 top/bottom speaker EQ; fixed to slot = amp == 0 ? 1u : 0u with NuwaCs35l41.c comment update and CS41\_SP\_FRAME\_RX\_SLOT + board.toml haptics assertions in scripts/check-nuwa-audio-clock.py; \(2\) missing /product/haptics ADT caused UIKit Haptics: unsupported; added first-8 Actuator haptic os\_log\_error telemetry in hal/ShengAudioPlugIn.c \(stubbed in scripts/check-audio-mix.py\). Hardware verification pending.
- 2026-12-15 Batch 1 microphone &amp; PM8550B haptics: switched AudioProbe.cpp \(\#ifdef NUWA\_AUDIO\_CS35L41\) mic rail/route to bobb1 3.3 V + ldob15 1.8 V + WCD9385 AMIC1/MICBIAS1 \(2.75 V\)/ADC1/Master DP2 CH1 Lane2/TX dec0 while leaving dual CS35L41 speaker/4ch telemetry/startAudioPd\(\) untouched; added NuwaHapticsCore.h + NuwaHapticsProbe.cpp tuned to crdroid nuwa-sm8550.dtsi \(7692 us \~130 Hz LRA, 1650 mV nominal, 2400 mV short-tap cap\) and wired ShengAudioSetHaptic + AHSFirmwareReadyNotifier across ShengAudioAbi.h, ShengAudioService.cpp, and hal/ShengAudioPlugIn.c. Host tests \(nuwa\_haptics\_host, check-audio-mix, check-audio-init-flow, check-nuwa-audio-pd, check-nuwa-audio-clock\) pass; hardware verification pending.
- 2026-12-14 Bluetooth build integration: guarded sheng\_bluetooth\_probe stub in NuwaStage1Stubs.cpp under \#ifndef NUWA\_QCA\_BLUETOOTH; 4-channel speaker telemetry and audio HAL unchanged.
- 2026-12-14 93803d1 SHLOG audio silence root cause proven via 22G100 VirtualAudio + libAudioDSP.dylib disassembly and D64AP AID8004/VAD/speaker\_&\#123;general,measurement,raw&\#125;.dspg: all three D64AP speaker graphs hardwire inTelemetry to 48000 4i \(4ch interleaved Float32, 16 B/f\), whereas ShengAudioPlugIn.c exposed kSpeakerTelemetryStream as 2ch \(8 B/f\). DSPGraphChain\_SpeakerProtection::Configure \(0x4dc08\) failed AudioUnitSetProperty on fixed 4i and \_AudioUnitProcessMultiple returned -50 \(kAudio\_ParamError\) without writing outOutputBufferList, feeding exact 0x00000000 across all 3865 HAL writes. Updated ShengAudioPlugIn.c: kSpeakerTelemetryStream=4ch, kSpeakerTapStream startingChannel=5, kSpeakerDevice input devCh=6, and DoIOOperation ReadInput zeroes frames\*streamChannels\(stream\)\*sizeof\(Float32\); extended check-audio-mix.py with 4ch telemetry + 2ch tap canary checks. Audible hardware playback awaits on-device verification.
- 2026-12-13 fa830d1 SHLOG 13745eb8 reached serving, refused 0 of 16 requests and reported 6257 writes, 6408192 frames \(133.5 s\), mix=0 and peak=0/0. The write cursor is an absolute frame position. The integer mix peak cannot distinguish exact silence from samples smaller than one S16 step. All eight VirtualAudio source locations matched the original 22G100 plugin \(SHA-256 abcf3dd64ddb47cfd24f36665a9913c911b7b516d7bb1a482d2ffd7c59aa8999\).
- Each kernel connection now releases only its own directions. An idle or overlapping client close used to stop both paths globally. Host tests cover overlapping ownership, duplicate stops, failed starts, exact zero, subnormal and nonfinite samples, gain, wrap and haptic isolation. The source of silent media playback remains open.
- 2026-12-13 c4cb514 SHLOG shows audio stage -49 and audiopd stage -11/result 0x80000484 with all 5 service requests refused. A non-null sheng\_adsp\_channel is only local registration; remote UP is separate. Keep the nonfatal PD candidate but preserve the original stage/result instead of overwriting all failures with -12. Execute the production audioThread and waitUp in 25 host cases per C++ standard: PD error recovery, remote-not-ready timeout, DSP/graph failures and InitGuard. Old diagnostic overwrite and missing readiness checks are rejected by negative tests; audible speaker output remains unverified.
- 2026-12-12 95e9c9d user test: volume slider and buttons work but speakers remain silent. Added nuwa-only FastRPC static audiopd creation after amplifier setup; retain the existing 64KiB audio buffer and use its checked unused 0x6000 page, not an extra hardcoded PA. Validate all stream mappings, response context and real result, bound channel/reply waits; publish \[audio-pd\] failure stages. Publish shared service early, queue Start/Stop only after shared ABI initialization, reject after init failure, interrupt idle DSP waits with a request sequence. Correct CS35L41 error/PLL masks without changing GPIO/I2C or amplifier power programs. Wire, extracted production transport/service/receive-wait tests pass C++17 and gnu++2b; real DSP/PCM/speaker success is not yet verified.
- 2026-12-10 CI 48478203129 acquired runner; initial QcomDwc3, SMMU bypass, audio-I2C diagnostic host steps passed. archive-07-build-sheng-source-storage then reported 64 warnings and 5 errors generated in BootLog.c but archived no error-line details. The actual source had conflicting declarations: native\_audio\_clock was simultaneously uint32\_t\[16\] I2C telemetry and the existing AudioService uint64\_t\[4\] ABI. Renamed only the new I2C array to native\_audio\_i2c\_clock and log tag to \[audio-i2c-clock\], preserving the existing AudioService native\_audio\_clock\[4\] and \[audio-clock\] row. Added positive coexistence and negative duplicate-ABI compiler checks. No warning suppression; rerun production CI before claiming complete compile.
- 2026-12-09 nuwa clock candidate: read-only TWRP evidence confirms bus 880000.i2c uses 400 kHz but its CS35L41 nodes are unbound, not a successful hardware reference. AudioProbe previously accepted any nonzero enabled clock without validating CLK\_SEL/DFS. NuwaAudioI2cClock now validates 19.2 MHz from existing DFS/current RCG settings, rejects active/wrong-protocol/FIFO-disabled engines before writing, applies Linux v6.12 400 kHz counts 5/12/24 and divider2, checks readback before prepare, and publishes \[audio-i2c-clock\] diagnostics. Legacy sheng path and GPIO/reset/rails/USB/args unchanged. Actual setupBus regression covers both board paths and C++17/gnu++2b; old production code fails, new code passes. Not yet device-qualified and not proof that the first NACK is resolved.
- 2026-12-09 SHLOG 0x1358d559: amp0 status=0x40000409 has NACK+CMD\_DONE, amp1 status=0x40000400 has NACK+TX\_WATERMARK but NO CMD\_DONE; both original phases are GeniWriteDone. Fix shared GENI software returning Idle on nonterminal errors: wait for terminal event or existing timeout ladder, preserve the first failure, do not feed FIFO or issue the read half. Baseline-negative/patched-positive host regression and diagnostic poison tests pass. This does not fix the cause of the first amplifier NACK, prove address ACK, or validate sound. Clock/reset/mux/rail/USB changes are not bundled; ASan/UBSan CI runner added but not yet executed.
- 2026-12-08 correction: db3f08d boot\_id 0x1366ba31 has st=-40 amps=0 i2cfail=2, status 0x40000409. Linux v6.12 maps bit10 to generic NACK, NOT data-only NACK; absence of bit9 does not prove address ACK. GPIO0/1 function2 and reset182/183 16mA are observed and unchanged. Added first-failure GP\_LENGTH/IOS/original phase before poll IRQ clear and timeout cancellation; native\_audio\_i2c\_amp\[6\]\[24\] retains each amp separately while the legacy 16-word last-failure view remains. Raw GP\_LENGTH needs firmware-specific interpretation. Local DTS amplifier nodes have no supply phandle or rail-enable GPIO, so no undocumented power vote is added; supply voltage is unmeasured. Sound/volume remain unverified.
- Stage 1 omits audio HAL and ADSP boot arguments cleanly.
- Expanded NuwaStage1Stubs.cpp with weak fallbacks for all 41 remaining optional/deferred arm64e symbols reported by kernel link.
- Removed duplicate boot\_kthread\_report\_nth stub from NuwaStage1Stubs.cpp \(already provided by BootUiTraceProbe.o\).
- Made all stubs in NuwaStage1Stubs.cpp strong non-weak definitions so ld -fixup\_chains emits zero chained fixup imports.
- Added 1-element strong native\_wifi\_\* overrides in NuwaStage1Stubs.cpp \(-72 KiB \_\_DATA\) alongside aston-iouserserver-compact-dispatch.patch \(-160 KiB \_\_DATA\_CONST\) to fit iPhone17,2 prelink layout.
- Phase 2: removed GPU stubs now owned by Adreno740/GpuPowerProbe, retained 4 non-conflicting guarded 1-element BootLog weak-ring overrides \(-13.8 KiB \_\_DATA\) without duplicate vfs\_lookup/sleh symbols, and stubbed iokit\_physical\_descriptor\_close\_notify in NuwaStage1Stubs.cpp.

### Completion criteria {#audio-completion}

- Dual CS35L41 stereo speakers \(L/R slot order fixed\), WCD9385 AMIC1 bottom mic, and PM8550B HAP525\_HV haptics \(2200 mV continuous / 3600 mV tap\) work on 3705933.

### Current limits {#audio-limits}

- Current user test reports normal audio. Keep the prior fa830d1 silence evidence as historical regression context; per-app routing and long-duration playback are not separately qualified.

### Next action {#audio-next_action}

- No audio repair scheduled. Keep the 4-channel telemetry fix in the baseline and recheck audio only after unrelated kernel or packaging changes.

### Evidence {#audio-evidence}

- `device`: [2026-12-15 user confirmed balanced stereo speakers normal and 2800 mV haptics strength good on 3705933](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/package/NuwaHapticsCore.h)
  Command: <code>Dual-slot flash local hot-patch local-fix-haptics-2800mv (1241e0c + APFS 1B + CS35L41 slot swap + /product/haptics ADT + PM8550B 2800mV VMAX matching 586c204) on 3705933 and verify stereo speakers + haptics</code>. Revision: `586c2046010d8b2dc6148c128c38be0175813332`.
- `device`: [2026-12-14 user hardware test confirmed audio output is normal on 3705933](https://github.com/pubglite55/UniXNU-nuwa/actions/runs/49220661189)
  Command: <code>Dual-slot flash 4ec6f68 packaged from CI 49220661189 to 3705933 and verify speaker audio playback</code>. Revision: `4ec6f684b7b9b1d0ee25bbefb0e7d8c003ea7873`.
- `source`: [Runs HAL output and routing helpers with synthetic PCM and substitutes for OS callbacks. Exercises both new SHLOG row formats.](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/scripts/check-audio-mix.py)
- `source`: [Exercises production playback and input ownership under overlapping opens, stops and closes in both C++ standards.](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/scripts/check-nuwa-audio-pd.py)
- `source`: [nuwa 16 mA reset candidate and failure-only GENI/TLMM snapshots; no device verification](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/package/AudioProbe.cpp)
- `source`: [Read-only snapshot regression cases using the real GENI failure state machine](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/package/AudioI2cDiagTests.c)

## Power {#power}

`device-verified`

### Hardware and dependencies {#power-inputs}

- SM8550 EPSS CPUFreq domains, TSENS thermal controllers, RPMh, SPMI SDAM reboot cell, and fuel gauge.

### Configuration {#power-configuration}

- vmm-present = 1 and sleep-disabled = 1 in ADT; Phase 1 compiles CpuFreqProbe.cpp \(cpufreq=4\) and ThermalProbe.cpp \(thermal=1, thermal-ms=100\).

### Procedure {#power-procedure}

- Enable cpufreq=4 and thermal=1 thermal-ms=100 in Phase 1; add DSI DCS backlight and ADSP battery probes in later phases.

### Development findings {#power-findings}

- 2026-12-16 Flashlight and sleep source/host update \(uncommitted; host-only\): NuwaFlashCore.h/NuwaFlashProbe.cpp implement PM8550 dual-LED torch over SPMI SID1 PPID 0x1ee with sysctl kern.nuwa\_flash \(0..500 mA, nuwa-flash=1/2 boot arg\), linked in build-nuwa-legacy-display-27.py, logged by BootLog.c \[flash\]; nuwa\_flash\_host passes 45 checks. sheng\_sleep\_host.c updated to Nuwa stock DTB gpio-reserved-ranges &lt;32 8&gt; and passes 472 checks; sleep-disabled=1 remains in board.toml pending hardware validation of platform-sleep path.
- 2026-12-15 Batch 1 handheld thermal/power &amp; single-cell battery: ported ThermalPolicy.h, ThermalLevel.&\#123;h,cpp&\#125; \(automatic iOS state=2 multi-source pressure fusion\), CpuFreqProbe.cpp 60 Hz idle relaxation + EPSS L3/RPMh MC0/SH0/ACV BCM tiers + Gold core-parking + display-power hooks, and single-cell ShengBattmgr.c/ShengBattery.cpp \(skip dual-cell board properties, add BmRealType/BmPdVerified adapter watts gating and AppleRawExternalConnected, preserve nuwa BmCapacity primary percentage\). Host suites \(thermal\_policy\_host, thermallevel\_host, thermal\_host, battmgr\_host\) pass with -Werror; hardware verification pending.
- 2026-12-14 Bluetooth build integration: guarded sheng\_bluetooth\_probe stub in NuwaStage1Stubs.cpp under \#ifndef NUWA\_QCA\_BLUETOOTH; CPUFreq, thermal, and power probes unchanged.
- B-track verified nuwa AOP cmd-db + APPS RPMh v3 regulator control for display/touch rails.
- Added weak cpufreq, thermal, sleep, and probe fallbacks in NuwaStage1Stubs.cpp for clean Stage 1 arm64e static linking.
- Removed duplicate boot\_kthread\_report\_nth stub from NuwaStage1Stubs.cpp \(already provided by BootUiTraceProbe.o\).
- Made all stubs in NuwaStage1Stubs.cpp strong non-weak definitions so ld -fixup\_chains emits zero chained fixup imports.
- Added 1-element strong native\_wifi\_\* overrides in NuwaStage1Stubs.cpp \(-72 KiB \_\_DATA\) alongside aston-iouserserver-compact-dispatch.patch \(-160 KiB \_\_DATA\_CONST\) to fit iPhone17,2 prelink layout.
- 2026-11-28 hardware test verified BootReset SPMI SDAM48 cell update \(ok=1\) and inherited UEFI watchdog feeding \(armed=1 inherited=1\).
- Phase 1: linked CpuFreqProbe.cpp and ThermalProbe.cpp into libNativeLegacyDisplay.late.a and verified cpufreq=4, thermal=1, thermal-ms=100 on 3705933 \(CI run 46116260120\).
- Phase 2: updated NuwaStage1Stubs.cpp to hand GPU power/DCVS over to GpuPowerProbe, stub iokit\_physical\_descriptor\_close\_notify, and drop duplicate vfs\_lookup/sleh symbols while retaining cpufreq/thermal and 4 compact BootLog weak-ring overrides.

### Completion criteria {#power-completion}

- CPUFreq/thermal telemetry, battery status, display backlight, and clean fastboot reset work under A-track.

### Current limits {#power-limits}

- Backlight \(MIPI-DSI DCS\) and ADSP fuel-gauge deferred to Phase 3/4.

### Next action {#power-next_action}

- Verify CPUFreq/Thermal rows in Phase 1 logs, then implement MIPI-DSI DCS backlight.

### Evidence {#power-evidence}

- `device`: [SPMI SDAM48 reboot cell ok=1 and watchdog armed=1 inherited=1 verified](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/package/BootResetCore.h)
  Command: <code>Inspect SHLOG001 [reset] row on 3705933 after cea9aa7 boot</code>. Revision: `cea9aa76d2b45778899328924c2f83a5857910c8`.
- `device`: [Phase 1 CPUFreq + TSENS thermal + ST FTM5 touch booted cleanly to iOS 27.0.1 desktop](https://github.com/pubglite55/UniXNU-nuwa/actions/runs/46116260120)
  Command: <code>Flash and boot ff754ba with cpufreq=4 thermal=1 thermal-ms=100 on 3705933</code>. Revision: `ff754baa5e7c63b9a7d8e472438248c29230e5b5`.

## Image assembly {#packaging}

`implemented`

Components: `XnuPrelink`, `AppleKeyStoreState`.

### Hardware and dependencies {#packaging-inputs}

- Pinned UniXNU 137740473de6ce9026484f69eb3c5d1703cf77ee release pipeline, XnuPrelink, AppleKeyStoreState, OS-specific D64AP/D94AP fixtures, and matching installation seed.

### Configuration {#packaging-configuration}

- a-track-ios18 push builds out/nuwa/ios-18.6.2-22G100/nuwa\_ios18 on macos-15; manual dispatch retains ios-27.0.1-24A446/nuwa\_ios27. Both use pubglite55/uefi-nuwa and all unixnu-patches.
- Concurrency separates branch, OS and runner; installation seed cache keys and artifacts remain OS-specific.
- boot\_partition\_bytes = 201326592 matches 192 MiB boot\_a and boot\_b.

### Procedure {#packaging-procedure}

- With the original installation seed present, run scripts/package.sh --os ios-18.6.2-22G100 --uefi ../uefi-nuwa. Use --os ios-27.0.1-24A446 only with its matching installation assets. --init-data is only for an explicitly requested first installation, never routine branch migration or boot refresh.

### Development findings {#packaging-findings}

- 2026-12-19 Apple Account live reproduction on 93e8950 \(3705933\): setup/familykit/childAccountCutOffAge and setup/account/getPhoto returned HTTP 200, while setup/signin/v2/login returned HTTP 400 x-apple-reason-code=3005. FuxiAppleID simultaneously skipped the native AAURLSessionContext Absinthe path because no relay was configured and omitted X-MMe-Nas-E. Changed package/FuxiAppleID.mm to call the original AAAbsintheSigner when the relay is absent/fails, always enter the original AAURLSessionContext signing path, preserve valid X-MMe-Nas-E values, and strip only null/non-positive numeric placeholders. Device verification on 315f21e \(3705933\) still failed: native signing logged err=Code=-4403 AAAbsintheError=-42184 \(sigLen=0\), setup/signin/v2/login remained HTTP 400 reason=3005, and the stripped placeholder kept Could not communicate with the server; no attestation values are synthesized.
- 2026-12-19 System app bootstrap Waiting... fix \(device-verified root cause; follow-up PAC fix pending CI\): live syslog on 315f21e showed appstored queuing 39 system apps for bootstrap and failing every com.apple.mobileassetd.v2 lookup \(xpc\_error 3: No such process, MAAssetQuery error 1\) because BootWatchdogPolicy.c lite\_jobs disabled com.apple.mobileassetd. Removing it from lite\_jobs \(vmd/nearbyd/lskdd/airplayd still disabled\) made mobileassetd launch on 7e767bf, but it crash-looped every 10 s with EXC\_BAD\_ACCESS SIGBUS code 0x105 \(EXC\_ARM\_PAC\_FAIL\) at blraaz x8 in an arm64 process; scripts/check-boot-watchdog-policy.py asserts lite=1 leaves mobileassetd enabled and passes on the host.
- 2026-12-19 ARM64 user-JOP PAC key-off fix \(host and patch-series verified; CI and device pending\): device crash reports from 7e767bf show mobileassetd \(arm64 process\) taking PAC\_FAIL \(0x105\) at blraaz x8 because patches/xnu-11417/native-pac-arm64-user-jop.patch inserted its SCTLR\_EL1 clear-SCTLR\_PAC\_KEYS\_ENABLED hunk after ppl\_dispatch\_exit's unconditional branch \(unreachable\) instead of the EL0 exception-return path. Moved the hunk to Lexception\_return\_restore\_registers right after CPU\_SYNC\_ON\_CSWITCH is cleared, where SPSR\_EL1 is already loaded and x2/x3 are still scratch before saved registers are restored; the whole 118-patch xnu-11417 series applies cleanly to xnu-11417.140.69 and the block now sits before /\* Restore arm\_saved\_state64 \*/.
- 2026-12-19 Blank persistent Data store auto-init packaging \(host-verified; CI and device pending\): package.yml applies patches/ramblock/0001-auto-init-blank-persistent-store.patch to UniXNU/drivers/RamBlock alongside the AdrenoMetal and GopFramebuffer series; PersistOverlay.h initialises a clean header-1 window on the first write-mode boot so a freshly flashed unixnu partition gets Fresh/Resumed persistent Data instead of Kept read-only state 7.
- 2026-12-19 Dual-system packaging \(host-verified only; CI and device pending\): added scripts/build-cust-image.py \(2 GiB cust: 2032 MiB FAT32 with 4096-byte sectors, 16 KiB clusters, volume NUWAESP, OEM MTOO4043, EFI/UniXNU payload, /diag, 16 MiB zero log tail\) and scripts/build-unixnu-root-image.py \(v1-&gt;v2 SHNGROOT with vroot tables, pinned image/manifest SHA-256 and 32 sparse pieces\). package.yml cleans out/ipsw and the raw root image after conversion, removes payload.img from the images artifact, and uploads 32 pieces in two artifacts \(unixnu-pieces-a/b\) plus cust.img/boot.img/reports. prepare-usb-flash.py verifies the boot\_a/cust/unixnu three-piece set, dynamic APFS signature + FIPS HMAC and rejects boot\_b/userdata/super; finish-usb-preparation.py downloads and hardlinks both piece artifacts.
- 2026-12-16 Camera black-screen/crash diagnosis on usb-df84daf-hotfix-armvm-flash \(device 3705933\): CameraUI crashed with SIGABRT \(\_\_NSPlaceholderArray initWithObjects:count: nil archive after newBinaryArchiveWithDescriptor: rejected CameraUI ShutterLiquid.metallib Mach-O/AIR as non-NMBAR002\) and cameracaptured crash-looped with SIGSEGV in CoreImage +\[CIKernel kernelWithString:fromMetalLibraryData:\] during PortraitFilters prewarm; Camera.app launched at 13:39 without cameracaptured and showed black screen. Fixes staged in source only: AdrenoMetal 0005-0008, board.toml cameracaptured launchd env \(CI\_ENABLE\_METAL\_GPU=0, CI\_SKIP\_PREWARMING\_SDOF\_RENDERING=1\), XNU self-VM kobject grant. No CI or device verification yet; Camera icon is present on home page 2 last icon.
- 2026-12-16 Camera Phase 1 and VPU firmware runtime wiring \(uncommitted; source/host checks only, no Xcode on host\): camera/NuwaIspCapture.m provides arm64e H13ISP.mediacapture mock HAL \(PortTypeFront 0x0514 white 4032x3024, PortTypeBack 0x0703 blue 4224x3024, D64 formats\), NuwaCameraFill.h host-tested, scripts/sanitize-camera-d64.py self-test and real 10-plist sanitize pass \(2 modified, 5 Path B1 overrides, 1,069,614 bytes\), scripts/build-camera-hal.py builds/codesigns/stages MediaCapture+D64, NuwaCameraService.cpp/NuwaCameraProbe.cpp publish AppleH13CamIn, xnu nuwa-camera-d64-mount.patch mounts /private/var/ngpu/camera/&\#123;MediaCapture,D64&\#125;, and 0009 runtime patch stages camera dirs and camera-owner-trust.bundle. CI must compile the HAL and verify on device; Phase 2 live sensor pipeline remains unimplemented.
- 2026-12-15 CI 49473024910 build fix: added patches/ath12kwifi/0007-fetch-archive-mirrors.patch \(fallback mirrors with strict SHA-256 verification for wpa\_supplicant-2.12.tar.gz\) and wired tests/source\_fetch\_test.py into .github/workflows/package.yml. Hardware verification pending.
- 2026-12-15 Batch 1 App Store Phase 1 &amp; archive wiring: ported fuxi 6229f23 kRoleStoreCatalog \(CN storefront fallback, AMSDefaults/AMSURLRequestEncoder, AMSMescalFairPlay stub\) into package/FuxiAppleID.mm while preserving 04e6498 iOS 18 \_additionalAbsintheHeadersForData:completion: and 127.0.0.1:6969 Absinthe proxy; wired NuwaHapticsProbe.o, ThermalLevel.late.o, and all Batch 1 headers into scripts/build-nuwa-legacy-display-27.py and CI host tests into .github/workflows/package.yml. Hardware verification pending.
- 2026-12-15 2617d89 live USB unified logs on 3705933 confirmed: \(1\) UniXNU AppSync loaded cleanly in SpringBoard and installd \(props=0xF\); i4Tools-installed Aweme/SchubertAppStore failed solely in kernel set\_code\_unprotect\(\) error 4 \(EBADEXEC 85\) because they are FairPlay-encrypted App Store binaries \(ITSDRMScheme=v2, cryptid=1\) unsupported without Apple SEP \(decrypted cryptid=0 IPAs required\). \(2\) Redwood fuxi-anisetted provisioned GSA OK \(rinfo=50660608\), cleared 2FA, and fetched iCloud avatar HTTP 200 \(154 KB\), then setup.icloud.com/setup/signin/v2/login returned HTTP 400 reason=3005 because 22G100 AAURLSessionContext uses \_additionalAbsintheHeadersForData:completion: \(not iOS 27 withFlowID:\) and AAAbsintheSigner timed out against hardcoded 192.168.1.25:16969. Added iOS 18 \_additionalAbsintheHeadersForData:completion: hook + X-MMe-Nas-E scrubbing in package/FuxiAppleID.mm, ported concurrent unsandboxed 127.0.0.1:6969 /absinthe-healthz and /absinthe-sign proxy into package/fuxi-anisetted.mm \(reading /private/var/mobile/Media/fuxi-absinthe-relay.txt first with zero hardcoded dead IP fallback\), and added GET /healthz to package/fuxi-absinthe-relay.m. Hardware verification pending.
- 2026-12-14 Added 22G100 AppSync userspace \(package/NuwaAppSync.m + scripts/build-appsync.py targeting arm64e-apple-ios18.0 for installd, MobileInstallationHelperService, SpringBoard, and static libunixnu-ldid.dylib\) and Apple ID / iCloud compat layer \(package/FuxiAppleID.mm, Redwood pure C++20 package/fuxi-anisetted.mm + fuxi-anisetted-http.h + patches/apple-auth-store-v1-md.patch, optional package/fuxi-absinthe-relay.m, scripts/build-fuxi-redwood-anisetted.py, scripts/build-appleid-userspace.py, org.unixnu.fuxi.anisetted launchd job\), wired via unixnu-patches/0007-nuwa-ios18-appsync-appleid-runtime.patch and CI host gates \(test-native-ios18-bt.py, anisetted\_http\_host.c, updated check-nuwa-bluetooth.py\). Hardware verification pending.
- 2026-12-14 Test the opt-in IDS boot policy with simulated syscalls and inspect the final 22G100 addon for 11 native launchd definitions. The default, USB debug and install entries retain their previous kernel arguments. The 24A446 payload keeps its original menu.
- 2026-12-14 Bluetooth 22G100 packaging integration: build-nuwa-legacy-display-27.py compiles QcaBluetooth \(--external-gcc\) and BluetoothProbe.o for 22G100 with archive symbol checks and defines NUWA\_QCA\_BLUETOOTH=1 for NuwaStage1Stubs.cpp; stage-bluetooth-firmware.py emits report.json for firmware\_tools; no seed, cache key, or ios-27.0.1-24A446 deployment profile changes.
- 2026-12-14 added wifi\_scan\_host.c and check-ath12k-reg-5ghz.py host gates to package.yml; no seed, cache key, or deployment profile changes.
- 2026-12-13 added package/WifiProtocol.h to build-nuwa-legacy-display-27.py build-report source hashes; no seed, cache key, or deployment profile changes.
- 2026-12-13 added the C11 production HAL output and log-row host test to the audio step with ASan/UBSan on macOS. The Wi-Fi tests now include 900-byte requests. No changes to deployment profile, cache keys or seed inputs.
- 2026-12-12 added actual audiopd transport/service C++17/gnu++2b gates and Wi-Fi association ASan/UBSan gate. Manual CI uses macos-15 ARM64 per user; architecture-keyed rustup and minimal fileset caches unchanged. New normal/debug args 941/967 bytes include log-wifi=1; no source patch series, seed identity or userdata changes.
- 2026-12-08 0004 adds pm\_host to the existing QcomDwc3 host gate and a separate audio I2C diagnostic gate; new headers enter build-report source hashes. Dispatch one package run with runner=macos-15, os=ios-18.6.2-22G100, init\_data=false; commit skip-ci prevents a duplicate push run. No image/device action is implied by host checks.
- build-nuwa-legacy-display-27.py builds libNativeLegacyDisplay.late.a for D94AP without sheng-only firmware files \(nanosic/MCU\_Upgrade.bin or novatek\_nt36532\).
- Aligned NativeHidInput.cpp include precedence in build-nuwa-legacy-display-27.py with build-sheng-source-drivers.py \(-I hid-headers/include -idirafter SDK Kernel headers first\).
- payload.runtime disables gpu\_addon for Stage 1 while keeping Data seed \(180 GiB\) and trust cache bundling active.
- Routed ShengUfs via \[kernel.embedded\_components\] to build-sheng-source-storage.py --policy-dir scripts/policies/ios-27.0.1-24A446 so component-ShengUfs does not invoke ambiguous \*24A446 lookup.
- Emitted build/native-legacy-display/build-report.json in build-nuwa-legacy-display-27.py so XNU final link verification accepts libNativeLegacyDisplay.late.a.
- Added all 41 arm64e weak\_import link fallbacks in NuwaStage1Stubs.cpp \(BootLog.c multi-line counters, ml\_static\_mfree\_prepare, D94AP native\_legacy\_request\_layout, and deferred probes\).
- Removed duplicate boot\_kthread\_report\_nth stub from NuwaStage1Stubs.cpp \(already provided by BootUiTraceProbe.o in libShengSourceStorage.a\).
- Dropped \_\_attribute\_\_\(\(weak\)\) from NuwaStage1Stubs.cpp so Apple ld -fixup\_chains does not emit DYLD\_CHAINED\_IMPORT entries rejected by XnuPrelink/kc\_image.py.
- Added aston-iouserserver-compact-dispatch.patch \(-160 KiB \_\_DATA\_CONST\) and 1-element strong native\_wifi\_\* overrides in NuwaStage1Stubs.cpp \(-72 KiB \_\_DATA\) to fit iPhone17,2 24A446 retained segment bounds.
- Updated .github/workflows/package.yml to apply patches/shengufs/\*.patch to device/drivers/ShengUfs and verified hardware-bootable artifacts in CI run 46107285654.
- Phase 1: build-nuwa-legacy-display-27.py now links NuwaFtm5Touch.o, CpuFreqProbe.o, and ThermalProbe.o into libNativeLegacyDisplay.late.a.
- Phase 2: added glslang, shaderc, spirv-tools, bison, pkgconf, and rustup toolchain 1.98.0 \(rust-src\) to package.yml for AdrenoMetal/Turnip; linked GpuPowerProbe.o in build-nuwa-legacy-display-27.py; exported Homebrew rustup/bin alongside cargo/bison PATH and applied patches/adrenometal/\*.patch in package.yml; cleaned NuwaStage1Stubs.cpp \(iokit\_physical\_descriptor\_close\_notify stub, 4 BootLog weak-ring overrides, no duplicate vfs\_lookup/sleh symbols\) for final XNU link.
- Phase 2 Run 2 fix: added patches/gopframebuffer/\*.patch application loop in package.yml and set wallpapers = \[\] in board.toml \[payload.runtime\].
- 2026-12-05: original zero-stub package run 47524691834 succeeded at 5ac4cc89a8346bc958163b8292cbc8df729f4c76; its prelink log reports 97 reviewed anchors, zero unresolved closure references and zero stubbed functions, with runtime qualification pending. Documentation-only ed7a6ad package run 47529708078 also succeeded; artifacts from the two runs remain separate.
- 2026-12-05: sibling-branch Actions caches are not shared. The first a-track-ios18 push can import installation-seed artifact 15935826913 from run 47524691834, verifying data.dbr SHA-256 f4ce1659726082b5b4a3efa6bfaa99cf3f9dddf32cb031ffaca4b2ebd39bc523 and copying its inputs.json. If neither an original backup nor a cache is available, push stops rather than creating a new seed. Explicit init\_data only applies when no seed already exists.

### Completion criteria {#packaging-completion}

- GitHub Actions package workflow produces boot.img, payload.img, kernel.macho, and package.manifest.json.

### Current limits {#packaging-limits}

- Requires UNIXNU\_UNIQUE\_CHIP\_ID and the matching saved installation seed. Historical iOS 27 device evidence does not qualify the iOS 18 package; current display and IOReport behavior are still pending hardware tests. The pinned seed artifact expires; if both it and the branch cache are unavailable, provide the original seed URL and SHA-256 rather than selecting init\_data.

### Next action {#packaging-next_action}

- Validate a-track-ios18 package CI, preserving seed identity and per-run artifacts. Independently verify the existing successful 5ac4cc8 package before resuming boot\_a/boot\_b-only tests; do not access userdata or use an install/reset entry.

### Evidence {#packaging-evidence}

- `source`: [Legacy display + KeyStore + HID + button + FTM5 touch + CPUFreq + Thermal + GpuPowerProbe archive recipe for D94AP](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/scripts/build-nuwa-legacy-display-27.py)
- `device`: [Phase 1 boot.img + payload.img resumed SHNGDATA and unlocked iOS 27.0.1 via touch](https://github.com/pubglite55/UniXNU-nuwa/actions/runs/46116260120)
  Command: <code>Flash package.yml run 46116260120 boot.img + payload.img to 3705933 and boot iOS 27.0.1</code>. Revision: `ff754baa5e7c63b9a7d8e472438248c29230e5b5`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- panic\_screen=true framebuffer text and kernel boot-args \(debug=0x14e, log=1\).

### Configuration {#diagnostics-configuration}

- panic\_screen = true, serial=3 omitted because nuwa exposes no wired UART.

### Procedure {#diagnostics-procedure}

- Inspect on-screen panic output or persistent logs during Stage 1 bring-up.

### Development findings {#diagnostics-findings}

- 2026-12-19 Added \[staged placeholders\] BootLog row \(weak\_import native\_staged\_placeholder\_status/moved/error from kern\_exec.c native\_staged\_placeholder\_cleanup\): status bit 0 reports the 38 placeholder containers quarantined, bit 1 the read-only AppPlaceholders bind, moved counts containers moved this boot and err the first error. No new boot-arg; kernel\_args remain unchanged and under 1000 B.
- 2026-12-19 pre-push-check.py now verifies the unixnu userdata geometry 31946752..61850618, data\_gib=100, git apply --check for patches/shengufs/\*.patch when drivers/ShengUfs is initialized, and runs build-cust-image.py / build-unixnu-root-image.py --self-test in check\_python\_scripts.
- 2026-12-16 Diagnostic batch updates BootLog.c with \[nuwa refresh\], \[flash\], and \[camera\] rows; scripts/pre-push-check.py now runs nuwa\_flash\_host, nuwa\_camera\_fill\_host, sanitize-camera-d64 --self-test, sheng\_sleep\_host, qrtr\_host, qcom\_adsp\_host, and optional video\_platform; package.yml adds the same host gates plus check-video-platform.py post-package. No CI run or device flash was performed.
- 2026-12-15 Ported fuxi B2-5 diagnostic toolchain: added package/fuxi-logdump.m \(gated on qcom-usb-debug=1, wired in scripts/build-wifi-userspace.py for arm64e-apple-ios18.0\), scripts/pre-push-check.py \(7-stage local pre-push gate passing across 123 patches, 217 Python scripts, and 9 C/battery host suites\), and .github/workflows/symbolicate.yml \(ios-18.6.2-22G100 / macos-15-intel dyld\_shared\_cache symbolication\). Aligned package/BootLog.c vt\_host\_trace\[8\]\[112\] view with compacted drivers/QcomIris/kernel/VtHost.cpp. Hardware logdump capture pending next CI build.
- 2026-12-15 Added \[haptics\] SHLOG row \(weak\_import native\_ahs\_notifier\_state and native\_haptics\_stats\[10\], under LogAudio\) in package/BootLog.c; verified -Wall -Wextra -Wformat=2 -Wformat-signedness -Werror.
- 2026-12-14 Bluetooth build integration: guarded sheng\_bluetooth\_probe stub in NuwaStage1Stubs.cpp under \#ifndef NUWA\_QCA\_BLUETOOTH so existing BootLog.c \[bluetooth\] telemetry becomes active when bluetooth=2 runs; no SHLOG format changes.
- 2026-12-13 extended \[timebase\] row in BootLog.c with weak\_import ml\_timebase\_user\_fixups and native\_vmm\_hide\_hits counters \(user=%u vmm-hide=%u\) to confirm 24 MHz user timebase fixups and vmm-present process filtering on device without adding extra SHLOG rows.
- 2026-12-13 added \[audio-route\] per-device HAL starts/stops and bounded distinct speaker client count, plus \[audio-mix\] silent, sub-LSB, nonfinite and actuator write counts. Preserve all existing control-page offsets and assert disjoint ranges. The first eight output previews use unified logging. No microphone samples are logged.
- 2026-12-12 added \[audio-pd\] under existing log-audio prefix: stage, channel up, RX, send result, actual reply status, ignored replies, mapping mask, physical page and elapsed time. log-wifi=1 enables association failure evidence. Diagnostics are host-checked, not yet device-qualified.
- 2026-12-08 0004 adds \[usb pm\] under log-sys and two \[audio-i2c\] rows under log-audio. PM props bits report property presence only, never assert PMinit; return 8 remains not-initialized evidence. Audio live IRQ status can be zero after poll clears it; latched error\_status is retained. New rows are not yet device-verified; historical evidence below does not qualify them. Full check-boot-log-host.py remains unrun on Windows \(termios\).
- Leaving out serial=3 avoids probing an unwired UART console during early boot.
- Moved board.toml path ownership solely to configuration area; ShengUfs is now bound via \[kernel.embedded\_components\] in board.toml.
- Added BootLog.c multi-line weak\_import counters \(vt\_paravirt\_\*, vt\_host\_\*, cs\_native4k\_\*\) and BootDiagExport weak fallbacks to NuwaStage1Stubs.cpp.
- Removed duplicate boot\_kthread\_report\_nth stub from NuwaStage1Stubs.cpp \(already provided by BootUiTraceProbe.o\).
- Made all stubs in NuwaStage1Stubs.cpp strong non-weak definitions so ld -fixup\_chains emits zero chained fixup imports.
- Added 1-element strong native\_wifi\_\* overrides in NuwaStage1Stubs.cpp \(-72 KiB \_\_DATA\) alongside aston-iouserserver-compact-dispatch.patch \(-160 KiB \_\_DATA\_CONST\) to fit iPhone17,2 prelink layout.
- 2026-11-28 hardware test extracted 32 MiB SHLOG001 v5 ring from userdata tail \(ios27-log-2: uptime=284s, rounds=143, slots=143, msgbuf=131072 B\) with log-display/sys/input active.
- Phase 2: added log-gpu=1, retained 4 non-conflicting guarded 1-element overrides for unused BootLogDefaults.o weak rings \(-13.8 KiB \_\_DATA; removed duplicate vfs\_lookup/sleh overrides\), and stubbed iokit\_physical\_descriptor\_close\_notify in NuwaStage1Stubs.cpp while preserving all active GPU/display/input telemetry.

### Completion criteria {#diagnostics-completion}

- Boot stages and any failure diagnostics are readable on nuwa.

### Current limits {#diagnostics-limits}

- No wired UART; live logs require TWRP tail extraction or future USB CDC shell.

### Next action {#diagnostics-next_action}

- Inspect Phase 1 touch/cpufreq/thermal slots in SHLOG001 after booting.

### Evidence {#diagnostics-evidence}

- `device`: [SHLOG001 v5 captured 143 slots + 128 KiB msgbuf with zero write errors](https://github.com/pubglite55/UniXNU-nuwa/blob/549841a38dc8b3b651073f5f18b70a96cebdc24a/configs/nuwa_ios27_defconfig)
  Command: <code>Dump final 8192 blocks of userdata in TWRP after booting cea9aa7 with log-display=1 log-sys=1 log-input=1</code>. Revision: `cea9aa76d2b45778899328924c2f83a5857910c8`.

</div>
