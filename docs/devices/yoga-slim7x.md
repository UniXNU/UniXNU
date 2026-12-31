# Lenovo Yoga Slim 7x \(Snapdragon X Elite X1E-78-100, Adreno X1-85\): native EL1 4 KiB macOS 27.3 bring-up via stock ARM64 UEFI

[ccmd16/UniXNU-yoga-slim7x](https://github.com/ccmd16/UniXNU-yoga-slim7x)

<div v-pre>

Lenovo Yoga Slim 7x \(X1E-78-100, Adreno X1-85\): Stage 1 Format 2 macOS 27.3 bring-up repository via native ARM64 UEFI.

Source record: [porting.toml](https://github.com/ccmd16/UniXNU-yoga-slim7x/blob/e510f2ec92c971fc2e2c824d76036c1109da2594/porting.toml), `e510f2ec92c971fc2e2c824d76036c1109da2594`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `planned` |
| [Firmware and boot](#firmware) | `planned` |
| [CPU and interrupts](#cpu) | `planned` |
| [Display](#display) | `planned` |
| [Storage and root](#storage) | `planned` |
| [GPU](#gpu) | `planned` |
| [Memory and DMA](#memory) | `planned` |
| [Input](#input) | `planned` |
| [Network](#network) | `planned` |
| [cellular](#cellular) | `not-applicable` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Diagnostics](#diagnostics) | `planned` |
| [Image assembly](#packaging) | `planned` |

## Configuration {#configuration}

`planned`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- Lenovo Yoga Slim 7x \(Qualcomm Snapdragon X Elite X1E-78-100, 12x Oryon, Adreno X1-85 0x43050c01, 32 GiB RAM, stock ARM64 UEFI + GOP\).

### Configuration {#configuration-configuration}

- Format 2 board.toml targets macos-27.3-26C5035r with yoga\_slim7x\_macos\_defconfig and the verified source storage runtime.

### Procedure {#configuration-procedure}

- Validate configuration with ./unixnu defconfig yoga\_slim7x\_macos\_defconfig -D ../UniXNU-yoga-slim7x and porting-record.py check.

### Development findings {#configuration-findings}

- LICENSE and NOTICE define the default BSD-2-Clause-Patent grant and its exceptions. The stage 1 stub builder carries the corresponding SPDX header.
- Local firmware staged under the root .cache/firmware directory is ignored by Git; keep proprietary inputs out of the repository.
- Added XNU object/fakeroot/xnu-work caching and switched the macOS 27.3 GPU addon build in .github/workflows/stage1-kernel.yml to standalone UniXNU/NativeMetal \(NativeAdrenoMetalV2: AIR-&gt;NIR-&gt;IR3 + PM4, zero metal2vulkan/Vulkan/Turnip\).
- Snapshot 1102 \(\#76, 53b80f1\) hit wrong externalMethod for IOUserClient2022 @IOUserClient.cpp:6721 at 5.345 s from the legacy offline-mobile-graphics-client=1 probe on macOS 27.3 IOMobileFramebufferUserClient. Removed offline-mobile-graphics-client=1 from board.toml and added gpu-owned-coherent=1 explicitly.
- Applied upstream UniXNU\#361 rust-pac-rewrite.py outlined tail-call x0-x28 classification in tools/build-yoga-gpu-addon-ci.py \(fixing CI \#74 FAIL-CLOSED br x23 in \_OUTLINED\_FUNCTION\_37 on Rust 1.98.0 macOS 26 runner\) and fixed stage1-kernel.yml bridge cache path to yoga\_slim7x\_macos.
- Added SoftwareAES component, offline-mobile-graphics-client=1, ethernet=1, gpu-addon=1, and gpu\_addon=true in board.toml to unblock AppleImage4 \(/defaults expert lock\), IOTimeSyncFamily/clocksyncd \(WindowServer TimeSync clock\), and /Library/GPUBundles Metal plugin installation on macOS 27.3.
- Pinned Sm8550Platform sparse path kits/Sm8550Platform in feeds.toml so UniXNU kernel preflight resolves Adreno740 header/source dependencies cleanly without compiling SM8550 GMU code.
- Set /defaults kern.maxvnodes=99328, sleep-disabled=1 and vmm-present=1 in board.toml \(matching UniXNU-sheng macOS 27.3\) and verify all three in tools/pack-stage1-esp.py. Without kern.maxvnodes, BCM2837 CONFIG\_VNODES=1024 triggered vnode-limit kills at 172.8 s in \#58.
- Request the stock IOGPU family load and a single late CX voting test. Leave panic and crash behavior unchanged. Build YogaWatchdog independently from the optional keystore.
- Append board IOUserClient GUI observations after the platform series. No change to service matching, entitlement or MACF results.
- The stage1 USB workflow now exercises the detached snapshot writer under simulated telemetry stalls before fetching IPSW components. This test does not establish live scheduler or USB progress.
- Test the first-install launchd policy with the pinned builder before assembling the kernel. Log both policy lookups in the existing owner Data startup hook.
- The 00ba909 storage build remains pinned. Its display generator lacked queuedAfter and finfoSupportIOSharedQueue in CI 51. Pair display with the corresponding ABI fixture instead.
- Apply the console batch patch after the earlier panic and serial log taps.
- Select GopFramebuffer and validate the fixed macOS IOSurface and IOMobileGraphicsFamily closure. Keep the CPU copy as the unowned GPU ring fallback.
- Apply the Darwin 26 startup changes after the profile Hardware patch. Preserve signed payloads, root policies and boot arguments.
- CI creates the empty ISC in runner scratch and compares all encoded pages with that disk. Add the adapted source directory to the include search for its generated seed. Require the X1-85 chip ID in the packed ADT.
- Yoga Slim 7x ships standard ARM64 UEFI with GOP framebuffer, removing the need for a Mu-Silicium UEFI port.
- The Stage 1 configuration reuses the SM8750 Oryon kernel fragment pinned by the Xiaomi Pad 8 Pro macOS port. Hardware nodes stay in the X1E-78-100 DTS.
- The Hamoa series applies the guarded shared power hook and board CPU topology before the macOS 27.3 patch series. The standalone build uses CONFIG\_XNU\_CRYPTO\_BOOTSTRAP=source, ArmDTPlatform and ArmCpu.
- Stage 1 CI applies a Hamoa overlay to the pinned ArmCpu source before building the driver archive.
- The Yoga kernel archive provides the platform sleep and exit tracing hooks. XNU's owner root audit defines the verified boot state.
- Updated .github/workflows/stage1-kernel.yml to query Format 2 output path via unixnu status --json after Stage 1 kernel link verification.
- Stage 1 CI pins the UniXNU revision used for the source entry probes and kernel seal.
- The macOS prelink bindings expect unixnu\_kernel\_stack\_shift. The board's 4 KiB XNU patch exports it from the alignment of each stack and its three guard pages.
- The Data seed workflow uses the same 26C5035r System image as the external root media and verifies its SHA-256 before seeding.
- The USB root build requires the external disk extent and the source storage archive. CI checks for APFS and IOStorageFamily in the prelinked closure.
- The ESP workflow pins the UniXNU ADT generator that exports Apple interrupt-controller phandles.
- The native USB root payload requests contiguous-hint handling suitable for the 4 KiB lockdown mappings.
- The default startup uses the framebuffer. The native SS1 CDC console is available with yoga-early-usb-debug=1 and yoga-usb-cdc=1.
- X1E lacks Apple CTRR. Supply the four-byte zero capability in /chosen so ml\_unsafe\_kernel\_text\_init records the actual hardware state. Enable root and process diagnostics and the macOS SystemOS union mount mode.
- The USB workflow bundles the unchanged 26C5035r Static, System and App caches in that order. Their source hashes were checked against the k114cap Erase BuildManifest on the local IPSW.

### Completion criteria {#configuration-completion}

- Source pins resolve cleanly, porting-record check passes, and Stage 1 macOS 27.3 kernel builds in CI.

### Current limits {#configuration-limits}

- PID 1 started mount phase one on 1775a1a. Stable services and interactive display remain unverified.

### Next action {#configuration-next_action}

- Confirm the live TTBR sizes and inspect child execs and mount task exits.

### Evidence {#configuration-evidence}

- `device`: [USB build 56 reached WindowServer and loginwindow exec.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48995969789)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `4894ab44d169387db4245992fac36d0335c0633f`.

## Firmware and boot {#firmware}

`planned`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Stock Lenovo ARM64 UEFI firmware with GOP 2944x1840 eDP scanout and external USB ESP \(Disk 1 Partition 2\).

### Configuration {#firmware-configuration}

- Boot UniXNU.efi / Payloads/DarwinBoot.efi directly from external USB ESP without modifying internal NVMe.

### Procedure {#firmware-procedure}

- Build DarwinBoot.efi and verify UEFI handoff to EL1 kernel entry.

### Development findings {#firmware-findings}

- The ESP packer and DarwinBoot patch script carry BSD-2-Clause-Patent headers. Firmware inputs retain their own terms.
- Expanded memory@80000000 in dts/yoga\_slim7x.dts from 16 GiB \(0x4\_0000\_0000\) to 64 GiB span \(0x10\_0000\_0000\) covering Yoga's high DRAM window \(0x8\_8000\_4000..0xa\_0000\_4000\) so XNU \_wimg\_to\_pte\(VM\_WIMG\_WCOMB\) maps DRAM BOs as Normal NC \(0x44\) instead of Device-GRE \(0x0c\), and extended pack-stage1-esp.py to validate optional GpuAddon ADT slots and 4-module extended TrustCaches.
- Require the X1E GPUCC base and size as well as chip ID in the packed ADT. No new firmware.
- Use the pinned matching framebuffer bindings without altering firmware or the original collection.
- Use the firmware GOP extent only if stable at IOBSD. There is no q1n1 GMU, SQE or GPU SMMU handoff on stock UEFI.
- The packed ADT must identify the Hamoa GPU under chosen and retain exactly one TrustCache slot. No GPU firmware is installed.
- 8e34b7d handed off 451264 trust bytes at EL1. XNU sequence 14 loaded external modules 0, 1 and 2 and completed static trust initialization.
- Stock UEFI provides GOP and GetMemoryMap\(\) directly; payload loader set to payload for ESP-loaded DarwinBoot.efi.
- Updated dts/yoga\_slim7x.dts GICv3 node to unixnu,adt-name = "intc" and verified Hamoa GIC addresses \(GICD 0x17000000, GICR 0x17080000 len 0x300000, stride 0x40000\) for ArmDTPlatform/AppleARMPE.
- Added tools/patch-darwinboot-el2.py so DarwinBoot accepts CurrentEL == 8 from stock Yoga Slim 7x ARM64 UEFI and drops cleanly from EL2 to EL1h \(configuring HCR\_EL2.RW, CNTHCTL\_EL2, CPTR\_EL2, and ICC\_SRE\_EL2\) before entering XNU.
- DarwinBoot verifies the APSS watchdog mapping, enable bit, and bite interval before exiting UEFI. The Stage 1 handoff can arm a 28-second watchdog when firmware enters at EL2.
- DarwinBoot appends and flushes the watchdog decision and XNU handoff attempt to the boot ESP before acquiring the final UEFI memory map. The watchdog check records whether the firmware requested a software reset.
- The combined test records the optional UEFI timer status separately from the APSS mapping and register readback. A verified APSS timer permits the XNU handoff. A refusal logs its specific result and requests ResetSystem while still in UEFI.
- The regular Stage 1 entry continues a native EL1 handoff with manual recovery. The packaged reset diagnostic remains available for development.
- The before-ExitBootServices handoff record includes the loader exception level, CPU identity, memory bases, usable bootstrap bytes and the offered outside-window ranges.
- Build 0b1a04bb187c reported EL1, MIDR 0x512F0011, MPIDR 0x80000000, physical base 0x880004000 and a 6 GiB window before reaching the magenta marker on Yoga.
- The Stage 1 deployment bundle includes the panic font notice and a SHA-256 manifest. The Windows script accepts a FAT32 EFI System Partition on external USB and verifies the copied files by readback.
- 8134a67 omitted both the cache file and the ADT slot. The USB packer now requires the exact original bundle and a single 16-byte TrustCache slot. DarwinBoot checks the copied bytes and the final address and length before handoff.
- The USB bundle uses DarwinBoot's standard fileset, RootPolicies and PackedRAMDisk handoffs. It stages a new payload folder on the same USB disk and only switches the menu after readback.

### Completion criteria {#firmware-completion}

- DarwinBoot validates kernel/ADT/trustcache and hands off at EL1 with GOP framebuffer active.

### Current limits {#firmware-limits}

- Consumption confirmed on 26C5035r only.

### Next action {#firmware-next_action}

- Retain the three original modules and check for signature errors on subsequent execs.

### Evidence {#firmware-evidence}

Collect evidence using the next action.

## CPU and interrupts {#cpu}

`planned`

Components: `ArmCpu`, `ArmDTPlatform`.

### Hardware and dependencies {#cpu-inputs}

- Yoga firmware MADT: 12 Oryon v1 cores in three four-core clusters, GIC distributor at 0x17000000, and GIC redistributors at 0x17080000 with 0x40000 stride. GTDT virtual timer PPI 27, logged counter frequency 19.2 MHz and FADT PSCI via SMC.

### Configuration {#cpu-configuration}

- ArmCpu and ArmDTPlatform with the SM8750 Oryon fragment, Hamoa affinity support, timebase-hz=19200000, smp=1 and armcpu-self-ipi=1.

### Procedure {#cpu-procedure}

- Verify single-core and SMP bring-up at EL1 with native 4 KiB translation tables.

### Development findings {#cpu-findings}

- Snapshot 1214 \(\#76, 53b80f1, 230.8 s, panic=0\) reported up=0xfff timer=0xfff ipi=0xfff sched=1 with CPU0 2976 MHz / CPU1-2 3418 MHz; removing offline-mobile-graphics-client=1 and adding gpu-owned-coherent=1 in board.toml leaves CPU topology and timers unchanged.
- Expanded dts/yoga\_slim7x.dts memory@80000000 span to 0x10\_0000\_0000 without altering the 12-core Oryon CPU topology or 19.2 MHz timer.
- Keep the IRQ sampler intact. Classify the last full CPU report against a critical-exit phase rather than assuming a timer stall.
- Keep AMU collection active while the sampler runs at the slower cadence. No scheduler or clock policy changes.
- Display ABI only. Keep symmetric CPU scheduling and timers unchanged.
- Sparse reporting continues beyond 180 seconds. Frequency policy unchanged.
- Compare busy intervals separately from isolated active MHz samples. Do not infer a sustained all-core frequency.
- AMU sampling now reports a per-cluster mean and sample count for intervals with at least 85 percent duty alongside the active peak.
- Only the last PSCI helper may report scheduler initialization, after all twelve XNU online bits and secondary starts agree. Retain armcpu-edge=0 as opt-out.
- Sample per-core active cycles versus the constant AMU counter on timer interrupts for up to 45 reports. Zero samples means no recent valid measurement.
- The SM8750 kernel fragment enables the architectural timer, native PAN and the device-tree panic region.
- The Hamoa patch adapts the SM8750 affinity logic: core in Aff1, cluster in Aff2, no Apple CPU\_OVRD access, and a single Clutch processor set. XNU now allows 12 cores across three clusters.
- The Stage 1 ADT advertises all 12 firmware-listed affinities. ArmCpu uses 12 logical slots, preserves Aff2 during CPU\_ON validation, and logs the running count after the PSCI startup calls.
- The USB root profile continues to use all 12 affinity entries and the 19.2 MHz counter. The transport uses that counter for polling timeouts.
- The optional early CDC console runs after IOKit initializes and local interrupts are enabled. Right USB storage and log setup run when BSD requests the root disk.
- The CDC takeover and final polled panic drain use the same 19.2 MHz architectural counter for their time limits.
- 4ded231 reported 10 of 12 cores at the PSCI return snapshot. The count after secondary startup is unknown.

### Completion criteria {#cpu-completion}

- All 12 Oryon cores initialize and timer/IPI delivery is stable.

### Current limits {#cpu-limits}

- Steady-state parallel throughput remains unverified.

### Next action {#cpu-next_action}

- Check simultaneous up=0xfff, timer and IPI bitmaps and sched=1.

### Evidence {#cpu-evidence}

- `device`: [Snapshot 91 reported up, timer and IPI masks of 0xfff and sched=1 at 123.16 s.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48976315703)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `b1ca560dfd6bdb962d684af0c09c3575c925ffac`.
- `device`: [Twelve CPU online bits, timer and IPI masks complete in 32 of 34 samples. Only cluster zero had sustained busy samples at 2976 MHz.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48965226815)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `c6e22669293c04f00480060a5fb8030efd4dfa23`.
- `device`: [All twelve online bits were present, with timer and IPI coverage across all twelve cores in 34 of 36 reports.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48942388663)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `1775a1aa3242b709509a3957d55893b42af4ea66`.
- `device`: [PSCI returned with 10/12 running, AMU sampled four cores in each cluster at different times.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48937257942)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `f32c94597f9e4fa0018ed202b243e7d1e715f78c`.
- `device`: [The initial PSCI report counted 10/12 running cores. This is not a steady-state count.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48932926399)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `aed92f2f6a611d0bc3955121a52a7660930da4da`.

## Display {#display}

`planned`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- UEFI GOP framebuffer for 14.5-inch 2944x1840 OLED eDP panel.

### Configuration {#display-configuration}

- Stage 1 uses macos-verbose-text-console \(vc-text=1\) on DarwinBoot GOP PE\_state.video; GopFramebuffer is enabled for the IOBSD transition.

### Procedure {#display-procedure}

- Confirm vc-text=1 kernel console renders on panel during Stage 1 boot.

### Development findings {#display-findings}

- The ESP packer has a separate license from the Android font. Font.h retains its original notice.
- Fixed build-yoga-display.py patch targets to match the exact pinned GopFramebuffer 2bb3503f0d6206a14011abe5104448e82700f19d NativeLegacyDisplay.cpp \(which uses native\_legacy\_surface\_bounds in validateSwap and transfer\).
- Snapshot 2208 \(\#85, 9a5a6e7, 125.9 s, panic=0\) cleared the WindowServer SIGABRT loop completely \(zero NMV2ERR errors; only 1 diagnostic iosurface\_xr10\_compat hit: mtlFmt=550 fourcc=0x62336138 plane=0/2 bpr=11776 alloc=27086848 2944x1840\) and WindowServer rendered and submitted 1039 live swaps to NativeLegacyDisplay starting at 99.38 s, all rejected at validateSwap reason=4 because NativeLegacyDisplay only accepted BGRA/'&amp;BGA'/'RGhA' \(fmt=62336138 planes=2 stride=2944 allocation=27086848\). Round \#86 patches NativeLegacyDisplay.cpp in scripts/build-yoga-display.py to accept 2-plane 'b3a8' \(0x62336138\), derive plane-0 stride \(\(surfW\*4+63\)&amp;\~63 = 11776\) when IOSurface::getBytesPerRow\(\) reports plane-1 stride \(2944\), and convert plane-0 32-bit BGR10A2 pixels to BGRA8888 on the 2944x1840 GOP scanout.
- Snapshot 1214 \(\#76, 53b80f1 without offline-mobile-graphics-client=1, 230.8 s, panic=0\) confirmed SoftwareAES \(IOAES=1\) and YogaEthernet \(IOEth=1\) unblocked WindowServer: WindowServer opened NativeLegacyDisplay \(clients=22, hz=60\), discovered AGXAccelerator, and loaded NativeAdrenoMetal.bundle + Turnip.
- Snapshot 1100 \(\#73, e56337e\) ran 464 s with panic=0 and IOAccelerator=1, but WindowServer stalled after lookup AppleDisplayManager \(clients=2 remained only IOMFB\_FDR\_Loader and IOMFB\_bics\_daemo\). Added SoftwareAES \(NativeAES / IOAESAccelerator verified against software-aes-26C5035r.json\) to unblock AppleImage4 on /defaults and minimal en0 YogaEthernet \(IOEthernetController verified against net-ether-26C5035r.json\) to give IOTimeSyncFamily/clocksyncd a MAC-derived clock so WindowServer proceeds to IOMobileFramebuffer and AGXAccelerator.
- Remove dead AppleDisplayManager kext load \(0xdc008011, not in 26C5035r prelink closure\) and log native\_iogpu\_load\_status instead. Enable offline-legacy-unit-scale=2 and fb-half=2 alongside /defaults/vmm-present=1, and trace IONameMatch plus open client type in yoga-gui-progress.patch.
- Request the original com.apple.driver.AppleDisplayManager after IOSurface and publish the attached panel nub. Record manager matching, class subscriptions and quiet waits separately from query and open. No synthetic display manager or frame success.
- The worker tried to instantiate abstract IODisplay. Stage a private copy of the pinned driver and try concrete AppleDisplay only on nil allocation. Require an IODisplay and 256-byte EDID. Attach metadata only, without starting a second framebuffer. Trace bounded GUI class queries and opens separately from IOMFB helpers.
- Report the requesting PID and client type on open, actual open success, power callback results, timer activity, swap validation and rejected surface geometry. Read counters every sample from report 31 onward.
- Check the first slow sample for display clients and completed transfers as well as service presence.
- Pin the separate sheng 632d260 display ABI and matching queue accessor for GopFramebuffer 2bb3503. Validate slot 461 and use the upstream release notification. The original collection digest is unchanged. The GPU fence hooks explicitly report unavailable without ownership.
- Batch full-screen text scrolls in 24-line steps while retaining the previous lines, narrow regions and the independent raw console stream. QEMU simulated 79 scrolls for 2000 lines at 115 rows.
- Build the pinned macOS Legacy ABI subset for real GOP, register after IOBSD and report opens, IOSurface offers, copies and retirements. No SM8550 DPU or fake completion.
- The new GPU resource check leaves the GOP console active. Service counts distinguish framebuffer registration from WindowServer progress.
- EFI on 8e34b7d reported 2944x1840, stride 11776 bytes, depth 32. This describes GOP only.
- The prelinked USB bundle retains the GOP console and source arm\_init markers.
- Stock UEFI leaves GOP framebuffer active across ExitBootServices.
- Stage 1 kernel uses built-in vc-text=1 without GopFramebuffer C++ kext dependency.
- Retained verified GOP framebuffer ADT compatibility alongside Hamoa GIC/CPU updates in dts/yoga\_slim7x.dts.
- Green marks entry into DarwinEnter after ExitBootServices. Yellow marks the last EL2 handoff instructions before ERET. Blue marks XNU entry. Magenta marks the XNU MMU-enable site. The instrumented source kernel also includes the panic screen.
- The panic font stores the 95 printable ASCII glyphs used by the renderer so it fits the Stage 1 entry padding without changing the kernel layout.
- Build 0b1a04bb187c painted magenta on the Yoga panel. The revised marker executes before the final SCTLR value load and preserves the original adjacent SCTLR write and ISB.
- Build 9923e78e1987 reached magenta again with the original SCTLR and ISB sequence. Red now marks execution after the MMU switch. Cyan marks the cold return to arm\_init. Both markers draw through the physical GOP address from the identity-mapped entry code.
- On Yoga, build 4ad9b16618e9 displayed both red and cyan. The upper row now marks entry into the C function in orange, completion of image rebasing in white, and return from the first PE\_init\_platform call in yellow.
- On Yoga, build 941c884c37a0 displayed orange and white. The yellow marker after PE\_init\_platform\(FALSE\) was absent.
- The default kernel keeps the entry markers and panic screen during the full CPU and memory bring-up.
- The EFI handoff records GOP width, height, byte stride and depth. The first user process died before any WindowServer evidence on 8134a67.

### Completion criteria {#display-completion}

- Kernel console and macOS WindowServer scanout present cleanly.

### Current limits {#display-limits}

- GOP text and panic output are available. Desktop scanout, IOSurface and graphics acceleration remain unverified.

### Next action {#display-next_action}

- Compare native manager load and census with WindowServer subscriptions, IOMFB opens and actual validated transfers.

### Evidence {#display-evidence}

- `device`: [Snapshot 2208 \(125.9 s, panic=0\): WindowServer stayed alive without SIGABRT and submitted 1039 swaps \(swap id 1..1039 from 99.38 s\) to NativeLegacyDisplay; every swap failed validateSwap reason=4 on 2-plane 'b3a8' \(2944x1840 fmt=62336138 planes=2 stride=2944 allocation=27086848\). data-journal-9a5a6e7.bin confirmed plane 0 bpr=11776 with zero Metal errors.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49746156463)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `9a5a6e7edec8fc0d30786f24389dcad2a5b08f76`.
- `device`: [Snapshot 605 \(1264 s, panic=0\): IOGPUFamily load=0, AppleDisplay + 256-byte EDID attached. WindowServer \(106\) and loginwindow \(114\) stayed alive; WindowServer opened IOHIDSystem and failed AppleDisplayManager lookup \(0xe00002f0\), then waited with IOAccelerator=-1 and zero IOMFB swaps.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49087459027)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `db4252d07c77f634be399bcef53d38eb01f9a3f0`.
- `device`: [AppleDisplayManager kext load returned 0xdc008011 \(not prelinked\). Concrete AppleDisplay attached with 256-byte EDID. WindowServer opened IOHIDSystem and failed AppleDisplayManager lookup \(0xe00002f0\); only two helper opens, zero swaps.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49069304889)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `a4abc26774f7611185d0fe0e9ae2a42406367ada`.
- `device`: [The concrete panel attached with 256-byte EDID. WindowServer opened IOHIDSystem but AppleDisplayManager lookup returned 0xe00002f0. Only two helper opens, zero swaps.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49001918397)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `38cf9cd607afaa71e4e204be0e2a38e06d2fea71`.
- `device`: [Display object not attached despite kext 0. WindowServer and loginwindow executed at 129.20 and 129.39 s. Two helper opens, zero validated swaps or copies.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48995969789)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `4894ab44d169387db4245992fac36d0335c0633f`.
- `device`: [WindowServer \(105\) and loginwindow \(110\) executed at 128.48 and 128.53 s. Only IOMFB\_FDR\_Loader \(42\) and IOMFB\_bics\_daemo \(48\) opened the display. Vsyncs, offers, validations and copies stayed zero.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48986192306)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `4c105a9b8f7a63d80262137566d5c41d5ce2d635`.
- `device`: [WindowServer and loginwindow executed at 128.85 s and 130.00 s. Two framebuffer opens succeeded, with no recorded first transfer before panic. Caller identity was not logged.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48981244750)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `d13b847b5bff2aae38977030d8ab44ced0c871fd`.
- `device`: [The default 2944x1840 surface was valid and IOMobileFramebuffer was present. The last display sample at 86 s still had zero clients and copies. No later GUI evidence survived.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48976315703)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `b1ca560dfd6bdb962d684af0c09c3575c925ffac`.
- `device`: [WindowServer and loginwindow executed at about 176 s. No framebuffer or proof of panel content.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48969832531)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `9b49c6c1bedfb1e7a3dbeaf8654850f666b4bf84`.

## Storage and root {#storage}

`planned`

Components: `ShengUfs`, `RamBlock`, `VerifiedRoot`, `VirtioMmioBlock`.

### Hardware and dependencies {#storage-inputs}

- Yoga right-side USB 1 SS2, the 26C5035r IPSW System and cryptex volumes, and the APFS Data seed.

### Configuration {#storage-configuration}

- Use the right xHCI controller with 512-byte logical USB sectors, the verified System and cryptex windows, and a packed APFS Data seed held in RAM.

### Procedure {#storage-procedure}

- Build and verify the root windows, confirm the physical external USB sector ranges, and publish the System and Data devices from the native USB transport.

### Development findings {#storage-findings}

- The Yoga storage build and USB deployment scripts carry BSD-2-Clause-Patent headers. Generated storage sources retain applicable upstream terms.
- Snapshot 1855 \(\#81, 7ede8b4, 324.0 s, panic=0\) ran 55625+ root reads \(errors=0\) and 7281+ Data writes \(failures=0\) on 4 GiB contiguous data-journal-7ede8b4.bin while staging the 5-file NativeAdrenoMetalV2 addon \(GPUBundles stage 5, status 0\); \#82 updates only YogaAdrenoRuntime.cpp GPU IRQ/method telemetry leaving USB storage/journal unchanged.
- Snapshot 1732 \(\#79, db4ad32, 495.0 s, panic=0\) ran 61292 root reads \(1031.1 MB, errors=0\), 2927 Data reads, and 12372 Data writes with failures=0 while delivering the 12088-byte ZAP shader; the \#80 coherence-probe update in YogaAdrenoRuntime.cpp leaves USB storage/journal unchanged.
- Snapshot 1591 \(\#78, 60e7598, 895.85 s, panic=0\) confirmed yoga\_usb\_read\_zap\(\) delivered the 12088-byte Lenovo 83ED ZAP shader cleanly from external USB while running 55398 root reads \(965.9 MB, errors=0\), 2379 Data reads, and 12217 Data writes with failures=0 across 15 minutes; the \#79 coherence-probe fix in YogaAdrenoRuntime.cpp leaves USB storage/journal unchanged.
- Snapshot 1401 \(\#77, e703f06, 847.3 s, panic=0\) proved the 4 GiB persistent Data journal + 2 GiB YogaDataOverlay eliminated the 219 s I/O error storm: 55454 root reads \(966.5 MB, errors=0\), 2350 Data reads, and 12160 Data writes with failures=0 across 14 minutes. Added bounded yoga\_usb\_read\_zap\(\) in YogaUsbTransport.cpp \(validated against root/log/journal extents\) and fixed Int64 + single-extent contiguous 4 GiB allocation and optional local DriverStore ZAP shader staging in tools/deploy-usb-root.ps1.
- Snapshot 1214 \(\#76, 53b80f1, 230.8 s, panic=0\) exhausted the 1 GiB append-only Data journal \(261263/262143 blocks, 1020.6 MiB used across 20578 records\) at 219.2 s when a 10.7 MiB write arrived, poisoning disk5 with 0xe00002ca. Expanded YogaDataJournal and deploy-usb-root.ps1 to 4 GiB \(1048576 blocks\) and YogaDataOverlay::limit to 2048 MiB.
- Snapshot 1100 \(\#73, e56337e\) ran 464 s with panic=0, 50758 root reads \(903 MB, errors=0\), 2231 Data reads and 8078 Data writes with failures=0, confirming the 1024 MiB YogaDataOverlay limit resolved the 161 s \#65 I/O storm; deploy-usb-root.ps1 and YogaUsbTransport.cpp updated for optional kernel.macho.gpuaddon and IOAES/IOEth service counts.
- Snapshot 962 \(\#71, 2f783a0\) mounted Data/SystemOS/App cleanly and launched PID 1 before YogaAdrenoRuntime.cpp hit \_bzero DC ZVA on IODeviceMemory-mapped gGpuCpu\[3\]; staging pwrup in RAM and mapping GPU kernel BOs via IOMemoryDescriptor leaves USB storage/overlay unchanged.
- Snapshot 958 \(\#65, 1eb4e72\) ran 431 s with panic=0 and 0 root read errors \(51664 reads, 876 MB\), but hit YogaDataOverlay::limit \(512 MiB\) at 161.48 s returning 0xe00002bd \(kIOReturnNoMemory\), which left YogaDataJournal::failed=true and caused 7183 subsequent 0xe00002ca \(kIOReturnIOError\) writes. Raised YogaDataOverlay::limit to 1024 MiB to match the 1 GiB persistent Data journal.
- Rename YogaKeyClient to AppleKeyStoreUserClient so macOS sandbox/MACF allows sandboxed daemons \(PerfPowerService, contextstored, containermanager, dasd, biomed, securityd\_system\), set macOS sls=0 instead of iPadOS-only sls=3, and return kIOReturnNotFound for per-user uid handles \(&lt; -3\) on selectors 17/35. Add cs-lazy=1, timebase-hz=24000000, timebase-user=1, sched\_preemption\_disable\_debug\_mode=0 and interrupt-masked-debug-mode=0 in board.toml \(omitting validation\_disables because corecrypto POST seal forbids static\_if-flipping boot-args\).
- Upgrade AppleKeyStore to development software compatibility \(UniXNU AppleKeyStoreState protocol: lock/device state, generation, and IOPlatformUUID-keyed SHA-256 wrap/unwrap\) while explicitly advertising HardwareProtectionAvailable=false and SecureEnclaveAvailable=false and retaining burst pacing.
- Checkpoint any fatal userspace exit before core collection and after sync. The ordinary writer also records the last fatal PID and phase \(1 core, 2 sync, 3 panic\). Preserve sync and the panic decision.
- Add one-reservation writer records with missed saves since tick 60 and previous duration including queue time. No change to Data, log extents or sync requirements.
- Check that the owner Data path sees both launchd files before PID 1 exec. Keep old versioned journals and use a fresh journal for the new seed.
- Queue the periodic writer on the normal USB lock. The critical exit path retains its bounded try-lock. Panic polls only for DMA ownership for up to 100 delays of 50 us and never takes over another transfer.
- Retain the existing signed window and journal implementation when selecting a separate display checkout.
- Provide an availability-only AKS user client using UniXNU AppleKeyStoreState 309cf58 selector numbers. Only a valid connection handshake succeeds. Missing keybag queries report NotFound. Wrap and unwrap stay unavailable. No device-ID derived keys.
- New versions use a 1 GiB external append journal with immutable end anchors. Bound normal I/O wait for the panic snapshot and coalesce payload with its zero tail before durable header commit. QEMU replay at block 268912 returned 16384 bytes with two writes with and without simulated contention.
- Preserve the exact Hardware basename across the Data firmlink to allow apfs\_boot\_util to resolve the mount. The iSC image remains volatile. Use a 16 MiB four-way cache for small reads and prefetch tails. Split misses before resident pages and count single and full BOT requests.
- Build against the generated ISC seed header and publish a separate blank volatile ISC GPT before root windows, with independent xART, Preboot and Hardware roles. Check both GPTs and bound writes to the APFS partition. Use only original IPSW trust modules to check ARM boot component CDHashes. Reconstruct each immutable page under the block lock and compare all stored pages to the formatter output in CI. Honor SuperSpeed bulk companion burst limits and remove a duplicate polling delay.
- Use compiler byte copies in the cache header independently of IOKit include order \(Actions 48940798520\). Cache signed root transport reads with bounded stream lookahead. Replay a separate seed-bound Data file before publishing packed media. Commit payload and SHA256 header with separate syncs, reject corruption and stop on exhaustion. No compaction.
- Use a gated 512 MiB bounded volatile copy-on-write layer on the 64 GiB packed Data seed. The verified USB source stays read-only. Cross-boot persistence is not implemented.
- The native xHCI kernel runtime uses the port and controller from Snapintosh-X1E a33e9de7dcdf7f6b5615c5b37a60a2cfacfb90a8. It publishes the signed root and cryptex windows through source IOStorageFamily and APFS.
- tools/build-usb-root.py writes and verifies the three read-only APFS windows using the profile digests and the existing SHNGROOT format.
- The Yoga Data seed uses the macOS template, a fixed APFS volume UUID d6b9737f-ddf2-4d54-b58c-0c465914aa11 and a 64 GiB logical capacity. Setup Assistant remains enabled.
- On the Yoga USB, the 17466130432-byte root image and the packed Data seed each occupy one exFAT extent. The first block of each file matched a read from its external disk LBA.
- The controller opens the distinct external log file only after verifying its provisioned identity and sector range.
- The early console buffer supplies both the right USB snapshot writer and the left USB CDC stream. The default boot reaches BSD before starting the right-side root transport.

### Completion criteria {#storage-completion}

- APFS System + Data volumes mount and launchd starts.

### Current limits {#storage-limits}

- Data replay across boots is seed-specific and needs hardware validation. The auxiliary ISC is volatile and has no SEP backing.

### Next action {#storage-next_action}

- Check live sync times, raw record digest and replay on a second boot of the same build.

### Evidence {#storage-evidence}

- `device`: [Snapshot 1855 \(324.0 s, panic=0\): 4 GiB data-journal-7ede8b4.bin ran cleanly with zero root read errors and zero Data write failures while hosting NativeAdrenoMetalV2 addon and ReportCrashService .ips writes.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49357589201)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `7ede8b40295352511210f9b58696c49cd089a141`.
- `device`: [Snapshot 1732 \(495.0 s, panic=0\): yoga\_usb\_read\_zap\(\) delivered 12088 bytes cleanly; 61292 root reads \(1031.1 MB, errors=0\), 2927 Data reads, and 12372 Data writes with failures=0 on 4 GiB contiguous data-journal-db4ad32.bin.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49333595846)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `db4ad328ba160cbf6989440bcf7e1515088296fb`.
- `device`: [Snapshot 1591 \(895.85 s, panic=0\): yoga\_usb\_read\_zap\(\) delivered 12088 bytes from yoga-zap-lba=226684928; 55398 root reads \(965.9 MB, errors=0\), 2379 Data reads, and 12217 Data writes with failures=0 on 4 GiB contiguous data-journal-60e7598.bin.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49285145324)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `60e7598900ab99d64f0c64a127f44ddaae58271e`.
- `device`: [Snapshot 1401 \(847.3 s, panic=0\): 55454 root reads \(966.5 MB, errors=0\), 2350 Data reads, and 12160 Data writes with failures=0 across 14 minutes on the 4 GiB contiguous data-journal-e703f06.bin and 2 GiB YogaDataOverlay.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49217737439)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `e703f06a062cd2f869015ffad3cab771ce15bcd1`.
- `device`: [Snapshot 1214 \(230.8 s, panic=0, with offline-mobile-graphics-client=1 stripped\): 53303 root reads \(923.7 MB, errors=0\) and 7961 Data writes with failures=0 through 217.6 s; at 219.2 s a 10.7 MiB write exceeded the remaining 880 blocks of the 1 GiB append-only data-journal-53b80f1.bin \(261263/262143 blocks, 20578 records, 940.2 MiB payload\) and returned 0xe00002ca.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49200152208)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `53b80f1a26f109856cc34af2800de0d055612b2a`.
- `device`: [Snapshot 1100 \(464 s, panic=0\): 50758 root reads \(903 MB, errors=0\), 2231 Data reads and 8078 Data writes with failures=0 across the full boot, confirming 1024 MiB YogaDataOverlay eliminated the 161 s I/O storm.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49184719601)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `e56337e3c2f60eb8877195d2014e2d9e53535c62`.
- `device`: [Snapshot 958 \(431.67 s, panic=0\): 51664 root reads \(876 MB, 0 errors\), 1632 Data reads, 12213 writes; hit 512 MiB YogaDataOverlay cap at 161.48 s \(0xe00002bd -&gt; 7183 poisoned 0xe00002ca failures\).](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49110227082)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `1eb4e729a4a6ef5b8800601aa99c4d3a962c6c7d`.
- `device`: [Snapshot 605 \(1264 s, panic=0\): 157171 root reads \(3.35 GB, 0 errors\), 2923 Data reads and 8331 Data writes with 0 failures. Zero vnode-limit kills under kern.maxvnodes=99328.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49087459027)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `db4252d07c77f634be399bcef53d38eb01f9a3f0`.
- `device`: [Snapshots 265 and 266 passed CRC. Last recorded counters were 140299 root reads, 1777 Data writes, no recorded I/O failures.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48995969789)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `4894ab44d169387db4245992fac36d0335c0633f`.
- `device`: [Snapshot 203 recorded a durable first Data write and 1662 writes with zero reported failures. Persistence across reboots of this build is untested.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48986192306)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `4c105a9b8f7a63d80262137566d5c41d5ce2d635`.
- `device`: [Data mounted at 5.45 s, first durable write at 118.92 s. At 160.14 s the transport reported 1587 writes and no failures.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48981244750)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `d13b847b5bff2aae38977030d8ab44ced0c871fd`.
- `device`: [Data mounted at 5.46 s and Hardware at 120.81 s. At 123.17 s the root and Data error counters were zero. Both CRC-valid slots predated the photographed panic.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48976315703)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `b1ca560dfd6bdb962d684af0c09c3575c925ffac`.
- `device`: [Hardware mounted and APFS flushed Data. Prior journal contained 5282 verified records through page 61646. A post-panic Data error coincided with the snapshot path.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48969832531)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `9b49c6c1bedfb1e7a3dbeaf8654850f666b4bf84`.
- `device`: [Both mount phases passed, xART and iSC Preboot mounted, Hardware lookup used hardware-volume and failed with ENOENT. Data journal replay was enabled. ASP to dyld took 107.52 seconds.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48965226815)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `c6e22669293c04f00480060a5fb8030efd4dfa23`.
- `device`: [The verified OS reached launchd. The first mount phase timed out on missing iSC role 256 after fsck completed. Data committed 29 validated journal entries.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48942388663)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `1775a1aa3242b709509a3957d55893b42af4ea66`.
- `device`: [Data mounted and first 4 KiB volatile write completed during sync. Cache load interval 108.66 s, about 22.72 MiB/s with no transport errors.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48937257942)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `f32c94597f9e4fa0018ed202b243e7d1e715f78c`.
- `device`: [Snapshot 20 shows signed mounts and dyld mapping followed by PID 1 signal 11 and disk2 not ready on sync.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48932926399)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `aed92f2f6a611d0bc3955121a52a7660930da4da`.
- `device`: [CRC-valid sequence 14 recorded root disk7s1, SystemOS disk3s1, Data disk2s1 and App disk5s1 mount completion. PID 1 mapped the dyld cache before the VA panic. No launchd child was recorded.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48928727156)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `8e34b7d9c248a7c539f42bf8a0333333c0d8f462`.
- `source`: [Right-port enumeration keeps an enabled SuperSpeed link and has the Snapintosh warm reset fallback. ARM64 syntax checking succeeded.](https://github.com/ccmd16/UniXNU-yoga-slim7x/blob/e510f2ec92c971fc2e2c824d76036c1109da2594/package/yoga-usb/xhci.c)
- `source`: [The host harness produced boot and panic snapshots with the same writer. The decoder verified the snapshot CRC and selected the panic record.](https://github.com/ccmd16/UniXNU-yoga-slim7x/blob/e510f2ec92c971fc2e2c824d76036c1109da2594/package/yoga-usb/YogaBootLog.cpp)
- `source`: [A panic snapshot reports success after the data and commit header are synchronized. The left CDC drain reports success after the connected host completes the queued transfers. The console uses these results to decide when to hold the panic on screen.](https://github.com/ccmd16/UniXNU-yoga-slim7x/blob/e510f2ec92c971fc2e2c824d76036c1109da2594/package/yoga-usb/YogaBootLog.cpp)
- `source`: [Yoga 1fb9bdf stopped at IOService.cpp:5399 while the IOMedia metaclass was absent. The verified kernel contains IOStorageFamily and APFS. A publication request with no parent now waits for a later registry quiet transition if the metaclass is absent.](https://github.com/ccmd16/UniXNU-yoga-slim7x/blob/e510f2ec92c971fc2e2c824d76036c1109da2594/patches/xnu/defer-early-media-publication.patch)
- `source`: [Yoga be61b52 reached BSD root storage setup and APFS module start. The first panic maps to memcpy from the BOT command builder with an unaligned destination at offset 15. The SCSI descriptor now uses byte stores for that DMA mapping.](https://github.com/ccmd16/UniXNU-yoga-slim7x/blob/e510f2ec92c971fc2e2c824d76036c1109da2594/package/yoga-usb/usb_msc.c)
- `source`: [Yoga 0ed4a2c read the right USB disk capacity and started the SourceStorage and Data block devices. NativeUfs timed out waiting for signed SystemOS volume discovery. The transport now validates the dedicated external log region before handing off to media publication.](https://github.com/ccmd16/UniXNU-yoga-slim7x/blob/e510f2ec92c971fc2e2c824d76036c1109da2594/package/yoga-usb/YogaUsbTransport.cpp)
- `device`: [Both snapshots passed CRC. Sequence 2 recorded SystemOS publication, Data device startup and stage 11 followed by the \_unsafe\_kernel\_text\_initialized assertion. No signed media match or mount was established.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48722065271)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `4ded231bec36f94cf84aaa1f95eeaf047a9baa9a`.
- `source`: [startRoot owns the single IOService start. Observe first completions, verified reads, matching UUID candidates and their ancestry without changing the signed publication gate or triggering a diagnostic panic. Periodic snapshots skip a busy USB lock.](https://github.com/ccmd16/UniXNU-yoga-slim7x/blob/e510f2ec92c971fc2e2c824d76036c1109da2594/scripts/build-yoga-usb-storage.py)
- `device`: [Snapshot 8 passed CRC. All three signed windows matched their providers with 210 verified blocks and no read or integrity errors. APFS completed mounts for Macintosh HD, SystemOS, Data and App. AMFI rejected launchd and dyld with no external caches and the kernel reported PID 1 SIGKILL.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48924135342)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `8134a67b17ebff833c783b8eed00aa1111e818fe`.

## GPU {#gpu}

`planned`

Components: `Adreno740`, `AdrenoMetal`, `ArmSmmu4K`, `AdrenoPM4`, `AdrenoFirmware`, `Sm8550Platform`.

### Hardware and dependencies {#gpu-inputs}

- Qualcomm Adreno X1-85 \(chip\_id 0x43050c01, A7xx architecture\).

### Configuration {#gpu-configuration}

- Target UniXNU/Adreno740 + UniXNU/AdrenoMetal \(ADRENO\_7XX\_GEN2 lineage\) with live EL1 X1E GMU/SMMU/GX bring-up.

### Procedure {#gpu-procedure}

- Keep X1-85 GPUCC/SMMU-CB1/GMU/HFI/OOB GX live from EL1, hand off to Adreno740 SMMU CB0 + NativeAdrenoRing + NativeAdrenoSubmit + native\_adreno\_publish + AGXAccelerator \(IOAccelerator\), and pair with macOS 27.3 AdrenoMetal/Turnip bundle.

### Development findings {#gpu-findings}

- The GPU add-on build script carries a BSD-2-Clause-Patent header. The MIT headers on the Adreno tools remain in place.
- Snapshot 2147 \(\#84, 9a9a007, 526.9 s, panic=0\) showed that withholding supportsExtendedXR10Formats alone did not stop macOS 27.3 WindowServer from requesting mtlFmt=550 \(MTLPixelFormatRGB10A8\_2P\_XR10, 2944x1840 usage=0x5, 111 NMV2ERR hits in data-journal-9a9a007.bin\) even with QuartzCore BGRA text-fixup applied \(59.89 s\) and 8-bit SDR NativeLegacyDisplay; GPU/IRQ stayed completely healthy \(fences=1:23/23, cnt=21, rbbm=1 fsr=400 rst=0\). Round \#85 withholds supportsBGR10A2 and isRGB10A2GammaSupported in NativeAdrenoMetalV2.mm, logs exact XR10 IOSurface fourcc/plane/bpr/alloc, and maps XR10 formats \(550/551/554/555 -&gt; Bgr10A2Unorm, plane-1 -&gt; R8Unorm; 552/553 -&gt; Rgba16Float\) in nm\_v2\_map\_mtl\_pixel\_format\(\) so WSCompositeDestinationCreateWithMetalTexture never returns nil / SIGABRT.
- Snapshot 1998 \(\#83, 1d21b6e, 478.9 s, panic=0\) proved X1E GPU SPI 300 \(INTID 332, level-high\) hardware interrupts live on first try \(Yoga GPU irq init: st=0 rb=a003 rtr=0 cnt=0-&gt;2 nop=1 seen=100000; cnt reached 18 with fences=1:20/20, rbbm=1 fsr=400 rst=0\) and surfaced the exact WindowServer SIGABRT root cause via our nmv2-err.log mirror: every WindowServer instance logged a single error before aborting: 'newTextureWithDescriptor:iosurface:plane: -&gt; nil \(iosurface\_unsupported\_fmt\_or\_dims rc=-1 mtlFmt=550 nmFmt=0 type=2 2944x1840 ...\)'. NativeAdrenoMetalV2.mm:31127 returned supportsExtendedXR10Formats=YES even though nm\_v2\_map\_mtl\_pixel\_format\(\) returns NM\_FMT\_NONE for all XR10 formats \(550..555, including MTLPixelFormatRGB10A8\_2P\_XR10=550\), causing SkyLight WSCompositeDestinationCreateWithMetalTexture to pick mtlFmt=550 and assert on nil. Patched supportsExtendedXR10Formats to NO in tools/build-yoga-gpu-addon-ci.py \(matching UniXNU/AdrenoMetal NativeMetalCapabilities.rs\).
- Fixed CI \#82 \(c09c433\) kernel freestanding compile in package/yoga-usb/YogaAdrenoRuntime.cpp: removed non-kernel &lt;stdio.h&gt; \(snprintf comes from IOKit/IOLib.h -&gt; libkern/libkern.h\), split the errs ternary snprintf to satisfy -Werror=format-extra-args, and clamped mpos against buffer bounds.
- Snapshot 1855 \(\#81, 7ede8b4, 324.0 s, panic=0\) achieved two major GPU milestones: \(1\) full bidirectional hardware IO-coherence passed 100% on Adreno X1-85 \(r=1024/0 rc=1024 w=1024/1024 st=0x0 k=6 -&gt; io=1 owned=1, flags\_coh=1\); \(2\) standalone UniXNU/NativeMetal \(NativeAdrenoMetalV2\) loaded in WindowServer and MenuBarAgent over AGXAccelerator \(type=0x4147 result=0\), spawned rt-completion, and executed/retired real user-space GPU fences \(fences=1:8/8 -&gt; 1:15/15, rbbm=1 fsr=400 rst=0\). Extracted WindowServer .ips crash reports from data-journal-7ede8b4.bin show each WindowServer instance aborting \~30 s after opening AGXAccelerator at WS::Displays::SLCADisplay::render\_update -&gt; WSCompositeDestinationCreateWithMetalTexture + 1036 \(\_\_assert\_rtn, x26=0\) with Yoga FB offers=0 copies=0. Round \#82 attaches X1E GPU SPI 300 \(INTID 332, level high\) to native\_adreno\_gpu\_interrupt + IRQ-driven ringIdle, adds full kernel method/import/mapfail telemetry in YogaAdrenoRuntime.cpp, patches A740\_GEN2 chip\_id checks in pm4-a740 emitter.cpp for 0x43050c01, and mirrors nm\_v2\_oslog\_err to /private/var/tmp/NativeAdrenoMetal.cache/nmv2-err.log.
- Snapshot 1732 \(\#79, db4ad32, 495.0 s, panic=0\) cleared the \#78 k=2 preflight error \(st=0x0, all 8 non-coherent GPU copies completed cleanly advancing selftest fence 5-&gt;13 with fsr=400 and got=badc0de/feed0001/600d0003\), and proved that on Oryon v1 \(X1E-78-100\) CPU VM\_WIMG\_IO Device-GRE reads \(dpar=0c000008b19c9b00\) snoop CPU WB-WA cache \(w0=0x22220000, d=0/64\) and GPU Normal-NC Outer-Shareable \(wb=0, sh=2\) also gave dg=0/64 so the dirty-line precondition exited early at k=3 before ever testing hCoh Step 4-6. Updated yogaCoherenceProbe\(\) to run a single diagnostic hNc pass \(logging dnc0/d0/t0/w0\) and always execute the full bidirectional hCoh \(wb=1, sh=3\) CPU-&gt;GPU read and hot-L1D GPU-&gt;CPU write snoop proof \(requiring rdNew==1024, rdCpu==1024, wrCpu==1024, wrDram==1024 without dc ivac\).
- Snapshot 1591 \(\#78, 60e7598, 895.85 s, panic=0\) achieved end-to-end Adreno X1-85 hardware GPU execution: Lenovo 83ED PAS 13 ZAP shader authenticated and exited secure mode \(len=12088 stg=9 init=0/0 mem=0/0 auth=0/0 sec=0 trust=1-&gt;0\), qcom\_scm\_set\_gpu\_smmu\_aperture\(0\) opened CP SMMU aperture \(avail=1 res=0, tbl=2\), and runPublishedSelfTest passed 100% with zero faults \(st=0x0 stage=11 chip=43050c01 ias=48 oas=40 fence=5 got=badc0de/feed0001/600d0003 tbl=2 fsr=400 bo\_par=44000008b59a0b00\). The sole remaining metal2vulkan blocker \('PUB:runtime floor: BelowFloor &\#123; missing: \[MemoryType &\#123; flags: '\) was yogaCoherenceProbe mapping both kIovaCoh \(wb=1, sh=3\) and kIovaNc \(wb=0, sh=2\) simultaneously onto the same physical pages, which NativeAdrenoVm::preflight rejected with kIOReturnBadArgument \(0xe00002c2 at k=2\) before any cache probe ran. Fixed yogaCoherenceProbe to map only one cache/shareability class at a time \(unmapping hCoh before the optional non-coherent fallback and re-dirtying S after vm-&gt;map's publishForDevice\) and log both DRAM and CPU readback counts.
- Snapshot 1401 \(\#77, e703f06, 847.3 s, panic=0\) confirmed 19.2 MHz CP counter \(ticks=3023691-&gt;3025987\), Normal NC user BO \(bo\_par=44000008bd567b00\), and surfaced the exact metal2vulkan refusal \('PUB:runtime floor: BelowFloor &\#123; missing: \[MemoryType &\#123; flags: '\) because yogaCoherenceProbe returned d=0/64 \(kIOMapInhibitCache on managed DRAM snooped CPU stores instead of raw VM\_WIMG\_IO\) leaving flags\_coh=0. It also captured the exact selftest stall at ring word 0x27..0x28 \(r=29 w=64 bvr=64 sqe=12d/70970001 CP\_THREAD\_CONTROL SYNC\_THREADS\|BOTH, mp=28/2/0/0, cp\[6\]=80010206, rbbm=e00005, hang\#1 recovered cleanly\). Mainline Linux x1e80100-lenovo-yoga-slim7x.dts and hamoa.dtsi confirm Lenovo 83ED requires PAS 13 ZAP shader loading \(gpu\_microcode\_mem 0x8d9fe000, 0x2000 bytes, qcdxkmsuc8380.mbn\) + CP\_SET\_SECURE\_MODE 0 and dma-coherent adreno\_smmu. Switched readDramPage/yogaCoherenceProbe to ml\_io\_map\_unmappable\(VM\_WIMG\_IO\) + IOMallocAligned with dual coherent/non-coherent SMMU PTE dirty verification, added PAS 13 ZAP + CP\_SET\_SECURE\_MODE 0 \(loaded locally via yoga-zap-lba without committing blobs\), qcom\_scm\_set\_gpu\_smmu\_aperture\(0\), X1-85 TPL1 bicubic weights + preempt hw\_init baseline, and full BV/SQE/Trust stall diagnostics.
- Snapshot 1214 \(\#76, 53b80f1 without offline-mobile-graphics-client=1, 230.8 s, panic=0\) proved 4-module TrustCache load \(0..3\), Normal NC kernel BOs \(par=44000008bd28eb00\), GPU addon staging \(12/12 files written, GPUBundles stage 5 status 0\), and WindowServer loading NativeAdrenoMetal.bundle + Turnip over AGXAccelerator \(open=16/16/15, name=3\(WindowServer\), marks=12\). metal2vulkan rejected the device \('PUB no device: no bundled Vulkan device meets the runti...'\) because YogaAdrenoRuntime.cpp hardcoded native\_adreno\_io\_coherent=0 and native\_adreno\_owned\_coherent=0, withholding NativeAdrenoParamsOwnedCoherent so Turnip did not expose HOST\_VISIBLE\|HOST\_COHERENT\|HOST\_CACHED \(SHARED\_MEMORY floor\). Added hardware IO-coherence + SMMU walk probes \(yogaCoherenceProbe/yogaWalkProbe\), enabled gpu-owned-coherent=1 by default once proved, added CP/GMU 19.2 MHz timestamp verification for VK\_EXT\_calibrated\_timestamps, and added full CP/SQE/SMMU stall telemetry to runPublishedSelfTest.
- Snapshot 1100 \(\#73, e56337e\) proved live Adreno X1-85 CP \(pwrup=144B cp\_ok=1 scratch=5e9a740 wr=0/0 rbbm=1 fsr=400\), native\_adreno\_publish \(st=0x0 ias=48 tbl=1 timer=0\), and AGXAccelerator \(Yoga Metal: stage=5 kext=0x0 status=0x0 reg=1, IOAccelerator=1\) for 464 s with panic=0. It also revealed two root causes: pwrup\_pa=0x8c20a5000 mapped with PAR\_EL1=0x0c \(Device-GRE\) because dts/yoga\_slim7x.dts dram-size was 0x4\_0000\_0000 \(&lt; 0x8\_8000\_4000\), and runPublishedSelfTest passed open type 0 instead of 0x4147 \(NativeAdrenoPluginOpenType\). Fixed both, added Metal plugin diag reporting, and integrated macOS 27.3 Turnip \(which matches Adreno X1-85 0x43050c01 natively via 0xffff43050c01\) + Rust metal2vulkan + NativeAdrenoMetal.bundle gpuaddon.bin + 4-module TrustCache.
- Snapshot 962 \(\#71, 2f783a0\) confirmed live EL1 GMU/HFI/OOB GX bring-up \(phase=gx-live faults=0 ver=40030011 hfi=1f err=0 oob=80000000 pwr=0 gx\_on=1 rbbm=1\) and upstream Adreno740 SMMU CB0 bring-up \(st=0x0 step=7 prog=0/1 route=0/2 spans=11 id1=40000016 id2=5522\) at 10.41 s, then hit Unaligned kernel data abort at \_bzero+0x48 \(dc zva, x3\) called from NativeAdrenoPwrupList::pack on IODeviceMemory-mapped gGpuCpu\[3\]. Switched kernel BO mapping to IOMemoryDescriptor::withPhysicalAddress + createMappingInTask\(kernel\_task, 0, kIOMapAnywhere\|kIOMapWriteCombineCache\), staged NativeAdrenoPwrupList::buildA740 through normal RAM + volatile 32-bit stores \(avoiding DC ZVA on WC/device mappings\), and logged PAR\_EL1 hardware attributes for both gGpuCpu\[3\] and the user-client BO.
- Provide hidden weak stubs \(\_\_attribute\_\_\(\(weak, visibility\("hidden"\)\)\)\) in YogaAdrenoRuntime.cpp for upstream Adreno740 optional hooks \(native\_gpu\_dcvs, native\_pmap\_user\_mappings, sheng\_sched\_note\_gpu\_client\_thread, boot\_log\_export\_put\) so ld64 -fixup\_chains resolves them without DYLD\_CHAINED\_IMPORT entries \(which XnuPrelink rejects\), and deduplicate embedded gen70500 GMU/SQE firmware bytes via yoga\_gen70500\_\* accessors so native text fits \_\_PRELINK\_TEXT.
- Snapshot 958 \(\#65, 1eb4e72\) proved full EL1 Adreno X1-85 bring-up with faults=0 and panic=0: Write-Combine cmd-db mapping eliminated \#62 esr=0x96000010 \(cmddb=c0330db mask=ff\), GPUCC clk\_mask=bf, SMMU CB1/CB0 programmed directly from EL1 with zero faults \(cb1\_fsr=400, cb0\_fsr=400\), gen70500\_gmu.bin booted \(ver=40030011 init=100 ready=1 hfi=1\), all 5 HFI messages ACKed \(steps=1f err=0\), OOB GPU\_SET powered GX ON \(oob=80000000 pwr=0 gx\_on=1 rbbm=1\), and gen70500\_sqe.fw executed CP PM4 fences cleanly \(fence=deadbeef ok=1 r=15 w=15 hwf=0, a2d\_fence=11223344\). Linux a7xx\_catalog.c and ubwc\_config.c confirm 0x43050c01 is ADRENO\_7XX\_GEN2 with identical 3 MiB GMEM, a740\_hwcg, a730\_protect, a7xx\_pwrup\_reglist, and ubwc\_4\_0\_hbb16 \(no ZAP shader\). Round \#66 integrates live upstream Adreno740 \(ArmSmmu4K + AdrenoPM4 + NativeAdrenoGpu + staged AGXAccelerator/IOAccelerator\) via YogaAdrenoRuntime.cpp at report 2 \(\~10 s, before WindowServer at \~24 s\) plus 26C5035r QuartzCore BGRA text\_fixups and desktop boot-args.
- Snapshot 828 \(\#62, d72db4c\) passed all 6 MMIO mappings and all 9 EL1 DMA allocations at 85.45 s \(report 20\), then panicked 34 ms later with Synchronous External Abort esr=0x96000010 far=0xfffffff692ec0800 \(page offset 0x800\). Added PC-pinned EL1 guarded MMIO helpers \(yoga\_safe\_mmio\_rd32/wr32 in patches/xnu/yoga-mmio-guard.patch\) so GPU probe aborts never panic XNU and record exact step/region/offset/rw/esr, switched cmd-db@0x81c60000 to kIOMapWriteCombineCache \(matching Linux MEMREMAP\_WC\), and added MMIO VA bases plus SMMU SCR0/SMR/S2CR/SCTLR write readbacks.
- Snapshot 787 \(\#61, 3204574\) confirmed X1E Stage-3 CX power-on and SMMU readback live from EL1: cx-confirmed in 2 polls \(vote=f822f800, hw=b8889fe0\), gpu\_cc\_hlos1\_vote\_gpu\_smmu\_clk cleared CLK\_OFF in 0 polls, SMMU GR0 reported scr0=2d0406 idr0=4c017e18 idr1=40000016 \(22 CBs, 4 KiB pages, CB0=+0x20000\) idr2=5522 \(40-bit PA\) gfsr=0 with 24 SMRs and 0 valid, then cleanly restored to cx=22f801/hw=dff4. Ported the hardware-verified Snapintosh-X1E X1-85 bring-up sequence \(8 GPUCC clocks, SMMU CB1 SID 5, SHA-pinned gen70500\_gmu.bin fetched at CI time, AOP cmd-db HFI handshake, OOB GPU\_SET -&gt; GX ON, SMMU CB0 SID 0/1, A7xx hw\_init, SHA-pinned gen70500\_sqe.fw, CP\_MEM\_WRITE fence 0xDEADBEEF and 2D offscreen clear verify, with clean quiesce\) into YogaGpuBringup.h triggered at report 20 \(\~85 s\).
- Snapshot 605 proved X1E GPU\_CC\_CX\_GDSCR \(0x03d99108\) responds live from EL1: clearing SW\_COLLAPSE moved 0x0022f801 -&gt; 0x0822f800 -&gt; 0x6822f801 and settled back to 0x0022f801/0x0000dff4. Mask writable control bits 23..0 \(ignoring RO FSM status bits 31..24\), wait 1 us before polling 0x03d9953c bit 31, and add Stage-3 read-only GCC/GPUCC clock snapshot plus bounded gpu\_cc\_ahb\_clk \(0x911c\) and gpu\_cc\_hlos1\_vote\_gpu\_smmu\_clk \(0x7000\) enable to read Adreno SMMU GR0 \(0x03da0000\) before restoring clocks and withdrawing CX.
- Extend YogaCxVote to sample read-only GPUCC bus/GMU clock registers \(0x03d9911c, 0x03d9913c\) on the same mapped 4 KiB page while CX is confirmed on, before withdrawing our vote. No clock writes or GX access.
- X1E GPUCC at 0x03d90000, Linux hamoa.dtsi, gpucc-x1e80100.c and gdsc.c. With yoga-cx-probe=1 test bit 0 of the CX vote once at report 47 after two checks of the observed off state. Read hardware bit 31 twice and withdraw the vote even on timeout. No GX access during this test, no GMU boot, clock writes, DMA or ring ownership.
- Sample both GPUCC CX vote at 0x9108 and physical status at 0x953c as in Linux gpucc-x1e80100.c and gdsc.c. Require stable on status, local vote and both enabled AHB/CX\_GMU branches before probing GX at startup. No writes or queue ownership.
- After the initial validated resource probe, sample only the CX status page on the worker during userspace startup. Do not infer GMU ownership from live power or display clients.
- Sample display and provider counters at report 46 without starting the GPU or altering rail state.
- Do not report a zero or retired fence on an unowned ring. Only the GOP path can currently retire a copied surface.
- Confirmed CP\_MEM\_WRITE header against UniXNU AdrenoPM4 282606b in ARM64 QEMU. Packet encoding is not a physical completion test.
- Snapintosh-X1E 9a2bc41 A7xx CX, GX, AHB, SQE and ring checks run without power writes. Exercise CP\_MEM\_WRITE token plus RPTR matching in host tests. Adreno740 uses SM8550 power and firmware. The Metal bridge expects an active Turnip user client. No GPU submissions or accelerated device advertised.
- Start a platform service after validating all 13 X1-85 ADT fields. Register GPU, GMU and SMMU device memory descriptors without mapping registers or claiming acceleration.
- Check Hamoa X1-85 GPU, GMU and SMMU apertures, interrupts and stream IDs in the ADT against the board profile before considering hardware access. Record graphics service availability.
- Prior hardware testing confirmed X1-85 requires A7xx sysmem buffers\_location and disabled FS tex prefetch.

### Completion criteria {#gpu-completion}

- Hardware-accelerated Metal WindowServer desktop on Adreno X1-85.

### Current limits {#gpu-limits}

- EL1 X1-85 GMU/HFI/OOB/SMMU/SQE bring-up is hardware-verified \(\#65 seq 958, faults=0\). Round \#66 brings up live NativeAdrenoGpu + AGXAccelerator \(IOAccelerator\) on X1-85; userspace AdrenoMetal/Turnip bundle \(gpuaddon.bin + owner TrustCache\) is the next step for Metal WindowServer rendering.

### Next action {#gpu-next_action}

- Verify \#66 live NativeAdrenoGpu CB0 + CP\_MEM\_WRITE + published IOUserClient selftest + AGXAccelerator \(IOAccelerator\) discovery by WindowServer, then build and package the macOS 27.3 AdrenoMetal/Turnip gpuaddon.bin for full desktop rendering.

### Evidence {#gpu-evidence}

- `device`: [Snapshot 2208 \(125.9 s, panic=0\): NativeAdrenoMetalV2 XR10 format mapping eliminated WindowServer SIGABRT \(zero NMV2ERR errors; 1 diagnostic hit iosurface\_xr10\_compat mtlFmt=550 fourcc=0x62336138 plane=0/2 bpr=11776 alloc=27086848 2944x1840\), GPU/IRQ ran fault-free \(fences=1:10/10, cnt=8, rbbm=1 fsr=400 rst=0\), and WindowServer submitted 1039 rendered swaps to NativeLegacyDisplay.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49746156463)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `9a5a6e7edec8fc0d30786f24389dcad2a5b08f76`.
- `device`: [Snapshot 2147 \(526.9 s, panic=0\): GPU and SPI 300 IRQ ran fault-free \(fences=1:23/23, cnt=21, rbbm=1 fsr=400 rst=0, text-fixup 0x5de1134 applied at 59.89 s\); nmv2-err.log in data-journal-9a9a007.bin showed WindowServer still requesting mtlFmt=550 \(2944x1840 usage=0x5\) despite supportsExtendedXR10Formats=NO and aborting with status 0x6 before submitting swaps \(Yoga FB offers=0\).](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49733858723)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `9a9a007f95558c51d8affe01cb1786781f0eb41b`.
- `device`: [Snapshot 1998 \(478.9 s, panic=0\): X1E GPU SPI 300 \(INTID 332\) hardware IRQ verified live \(st=0 rb=a003 rtr=0 cnt=0-&gt;2-&gt;18 nop=1 seen=100000, fences=1:20/20, rbbm=1 fsr=400 rst=0\); nmv2-err.log in data-journal-1d21b6e.bin captured the sole WindowServer error before SIGABRT: newTextureWithDescriptor:iosurface:plane: -&gt; nil \(iosurface\_unsupported\_fmt\_or\_dims rc=-1 mtlFmt=550 nmFmt=0 type=2 2944x1840\) caused by NativeAdrenoMetalV2 advertising supportsExtendedXR10Formats=YES without XR10 mapping in nm\_v2\_map\_mtl\_pixel\_format\(\).](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49719182891)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `1d21b6e76210960144d2259e8005964a09eeb615`.
- `device`: [Snapshot 1855 \(324.0 s, panic=0\): bidirectional hardware IO-coherence proved \(r=1024/0 rc=1024 w=1024/1024 st=0x0 k=6 -&gt; io=1 owned=1, flags\_coh=1\); standalone NativeAdrenoMetalV2 bundle loaded in WindowServer and MenuBarAgent \(GPUBundles stage 5 status 0, AGXAccelerator type=16711 result=0\) and retired user-space GPU fences \(fences=1:8/8-&gt;1:15/15, rbbm=1 fsr=400 rst=0\); WindowServer .ips crash reports show SIGABRT at WS::Displays::SLCADisplay::render\_update -&gt; WSCompositeDestinationCreateWithMetalTexture+1036 \(\_\_assert\_rtn\) \~30 s after open with Yoga FB offers=0.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49357589201)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `7ede8b40295352511210f9b58696c49cd089a141`.
- `device`: [Snapshot 1732 \(495.0 s, panic=0\): PAS 13 ZAP \(trust=1-&gt;0\), CP SMMU aperture \(avail=1 res=0\), and IOUserClient selftest \(st=0x0 stage=11 fence=13 got=badc0de/feed0001/600d0003 tbl=2 fsr=400\) all passed zero-fault; yogaCoherenceProbe returned st=0x0 k=3 d=0/64 dg=0/64 a=8 bpar=ff000008b19c9b00 dpar=c000008b19c9b00 w0=22220000 because Oryon v1 Device-GRE and hNc snooped CPU stores, exiting before hCoh Step 4-6 and leaving flags\_coh=0.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49333595846)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `db4ad328ba160cbf6989440bcf7e1515088296fb`.
- `device`: [Snapshot 1591 \(895.85 s, panic=0\): PAS 13 ZAP shader authenticated and exited secure mode \(len=12088 stg=9 init=0/0 mem=0/0 auth=0/0 sec=0 trust=1-&gt;0\); CP SMMU aperture opened \(avail=1 res=0, tbl=2\); end-to-end IOUserClient selftest passed with zero faults \(st=0x0 stage=11 chip=43050c01 ias=48 oas=40 fence=5 got=badc0de/feed0001/600d0003 tbl=2 fsr=400 bo\_par=44000008b59a0b00\); yogaCoherenceProbe failed at k=2 with st=0xe00002c2 \(kIOReturnBadArgument\) due to simultaneous cross-class SMMU aliasing of kIovaCoh and kIovaNc, leaving flags\_coh=0 and WindowServer hitting PUB:runtime floor BelowFloor.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49285145324)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `60e7598900ab99d64f0c64a127f44ddaae58271e`.
- `device`: [Snapshot 1401 \(847.3 s, panic=0\): CP 19.2 MHz counter verified \(timer=cp:0 ticks=3023691-&gt;3025987\); yogaCoherenceProbe returned d=0/64 a=8 k=3 -&gt; io=0 \(flags\_coh=0\), so WindowServer \(open=81/81/80, name=16\(WindowServer\), marks=64\) logged 'PUB:runtime floor: BelowFloor &\#123; missing: \[MemoryType &\#123; flags: '; selftest timed out on CP\_THREAD\_CONTROL SYNC\_THREADS\|BOTH \(r=29 w=64 bvr=64 mp=28/2/0/0 sqe=12d/70970001 cp\[6\]=80010206 bo\_par=44000008bd567b00\) and recovered cleanly \(hang \#1 end st=0 guilty=1\).](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49217737439)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `e703f06a062cd2f869015ffad3cab771ce15bcd1`.
- `device`: [Snapshot 1214 \(230.8 s, panic=0, offline-mobile-graphics-client=1 stripped\): 4-module TrustCache loaded \(0..3\); pwrup\_pa=8bd28e000 par=44000008bd28eb00 \(Normal NC\); CP scratch=5e9a740 ok; selftest timed out at stage=10 fence=3 \(st=0xe00002d6, fsr=400, rst=1\); GPU addon wrote 12/12 files \(GPUBundles stage 5 status 0\); WindowServer opened NativeLegacyDisplay \(clients=22, hz=60\) and AGXAccelerator type=0x4147 \(open=16/16/15, name=3\(WindowServer\), marks=12\), failing floor check \('PUB no device: no bundled Vulkan device meets the runti...'\) with native\_adreno\_io\_coherent=0/owned\_coherent=0.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49200152208)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `53b80f1a26f109856cc34af2800de0d055612b2a`.
- `device`: [Snapshot 1100 \(464 s, panic=0\): live EL1 Adreno X1-85 GMU/CB0/CP \(pwrup=144B cp\_ok=1 scratch=5e9a740 wr=0/0 rbbm=1 fsr=400\), native\_adreno\_publish \(st=0x0 ias=48 tbl=1 timer=0\), and staged AGXAccelerator \(Yoga Metal: stage=5 kext=0x0 status=0x0 reg=1, IOAccelerator=1\) ran cleanly. PAR\_EL1 on pwrup\_pa=0x8c20a5000 read 0x0c000008c20a5b00 \(Device-GRE due to 16 GiB DTS dram-size\), and selftest newUserClient failed 0xe00002c7 \(open type 0 instead of 0x4147\).](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49184719601)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `e56337e3c2f60eb8877195d2014e2d9e53535c62`.
- `device`: [Snapshot 962 \(10.44 s, panic=1\): live EL1 GMU/HFI/OOB GX \(phase=gx-live faults=0 ver=40030011 hfi=1f oob=80000000 gx\_on=1 rbbm=1\) and upstream Adreno740 SMMU CB0 \(st=0x0 step=7 prog=0/1 route=0/2 spans=11 id1=40000016 id2=5522\) succeeded, then \_bzero+0x48 \(dc zva, x3\) inside NativeAdrenoPwrupList::pack faulted with Unaligned kernel data abort on IODeviceMemory-mapped gGpuCpu\[3\] \(0xfffffffb21e3c040\).](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49139442355)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `2f783a0314f01aaf6e957de2e86677d211edfee4`.
- `device`: [Snapshot 958 \(431.67 s, panic=0\): EL1 Adreno X1-85 Stage-4/5 succeeded with faults=0 \(clk\_mask=bf, SMMU CB1/CB0 rb5=80000005/1/167 rb0=80000000/0/167 cb1\_fsr=400 cb0\_fsr=400, GMU ver=40030011 init=100 hfi=1, cmd-db=c0330db mask=ff steps=1f err=0, oob=80000000 pwr=0 gx\_on=1 rbbm=1, SQE fence=deadbeef ok=1 r=15 w=15 hwf=0, a2d\_fence=11223344\).](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49110227082)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `1eb4e729a4a6ef5b8800601aa99c4d3a962c6c7d`.
- `device`: [Snapshot 828 \(85.48 s, panic=1\): reached report 20 Yoga CX Stage-4/5 vote begin with all 6 MMIO maps and all 9 EL1 DMA buffers allocated \(gcc=1 vote=1 smmu=1 gpu=1 cmddb=1 dma=1\), then panicked 34 ms later with Synchronous External Abort esr=0x96000010 far=0xfffffff692ec0800 \(page offset 0x800\).](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49101087055)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `d72db4cd3375b462e9413dcb75815313ccfba96c`.
- `device`: [Snapshot 787 \(816 s, panic=0\): Yoga CX cx-confirmed in 2 polls \(vote=f822f800 hw=b8889fe0\), SMMU vote clock cleared CLK\_OFF in 0 polls, SMMU GR0 read cleanly \(scr0=2d0406 idr0=4c017e18 idr1=40000016 idr2=5522 gfsr=0 num\_smr=24 num\_cb=22 valid=0\), and clocks/CX settled cleanly back to 22f801/dff4.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49096094217)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `320457474ec3e05fa4b016c1a49d9119ea3407e0`.
- `device`: [At 216.25 s \(report 47\), clearing SW\_COLLAPSE on 0x03d99108 transitioned hardware FSM 0x0022f801 -&gt; 0x0822f800 -&gt; 0x6822f801 and settled cleanly back to 0x0022f801/0x0000dff4; polls=0 occurred only because YogaCxVote masked bit 31 instead of RO status bits 31..24.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49087459027)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `db4252d07c77f634be399bcef53d38eb01f9a3f0`.
- `device`: [Boot stopped at report 41 under watchdogd critical exit stage 2 and 1024-vnode exhaustion before reaching report 47, so Yoga CX did not execute. Userspace GPUCC stayed cx-off 0x22f801 / 0xdff4.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49069304889)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `a4abc26774f7611185d0fe0e9ae2a42406367ada`.
- `device`: [GPUCC CX vote 0x22f801 and independent hardware status 0xdff4 at boot and in userspace. No GMU or SMMU handoff.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49001918397)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `38cf9cd607afaa71e4e204be0e2a38e06d2fea71`.
- `device`: [CX vote 0x22f801 with collapse requested. Previous CX-off label did not measure shared rail state. Adreno registered without an IOGPU iterator.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48995969789)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `4894ab44d169387db4245992fac36d0335c0633f`.
- `device`: [Adreno was registered but the user-space CX read still reported cx-off and owned=0. The service sweep did not obtain an IOGPU iterator.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48986192306)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `4c105a9b8f7a63d80262137566d5c41d5ce2d635`.
- `device`: [The early probe reported cx-off. The framebuffer opened twice after the last provider sweep. GPU acceleration remains unconfirmed.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48981244750)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `d13b847b5bff2aae38977030d8ab44ced0c871fd`.
- `device`: [The GPU probe reported cx-off and no owned ring. Adreno resources registered but no IOGPU iterator was available.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48976315703)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `b1ca560dfd6bdb962d684af0c09c3575c925ffac`.
- `device`: [Adreno resource service present, IOSurfaceRoot present. No IOGPU iterator.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48969832531)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `9b49c6c1bedfb1e7a3dbeaf8654850f666b4bf84`.
- `device`: [The X1-85 descriptor matched. IOSurfaceRoot was present, framebuffer and accelerator queries had no iterator.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48965226815)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `c6e22669293c04f00480060a5fb8030efd4dfa23`.

## Memory and DMA {#memory}

`planned`

### Hardware and dependencies {#memory-inputs}

- Yoga with 34359738368 bytes of installed LPDDR5X. Windows reports 33626505216 bytes of usable physical memory.

### Configuration {#memory-configuration}

- Base memory node in dts/yoga\_slim7x.dts updated at boot by DarwinBoot.

### Procedure {#memory-procedure}

- Verify full physical RAM visibility under EL1 4 KiB XNU.

### Development findings {#memory-findings}

- Both QEMU address translation test scripts carry BSD-2-Clause-Patent headers. Test instructions are unchanged.
- Snapshot 1214 \(\#76, 53b80f1\) confirmed 64 GiB DTS memory span fixed VM\_WIMG\_WCOMB on high DRAM \(pwrup\_pa=8bd28e000 PAR\_EL1=0x44 Normal NC\); board.toml adds gpu-owned-coherent=1 so GPU BOs use hardware IO-coherent WB-IS mappings once proved.
- Snapshot 1100 \(\#73, e56337e\) exposed that dts/yoga\_slim7x.dts dram-size=0x4\_0000\_0000 \(ending at 0x4\_8000\_0000\) excluded Yoga's 6 GiB owned DRAM window at 0x8\_8000\_4000..0xa\_0000\_4000 from gDramBase/gDramSize, causing \_wimg\_to\_pte\(VM\_WIMG\_WCOMB\) to emit Device-GRE \(0x0c\) instead of Normal NC \(0x44\); verified \_arm\_vm\_init disassembly only uses gDramSize for bounds checks and expanded memory@80000000 reg to 0x10\_0000\_0000.
- Preserve the existing RAM window. Restrict the optional CX vote mapping to one verified 4 KiB device page and release after readback.
- No change to memory ownership. The queue helper reads the next link offset from the exact 26C5035r request layout.
- Check GOP dimensions, stride and mapping extent twice. The GPU sample accesses only read-only register pages and cannot initiate DMA.
- Budget up to 64 MiB of separate volatile ISC pages including lookup tables. Compress seed runs by page to keep prelink space available.
- Test 47-bit TTBR0 signing width with a single populated outer entry, unchanged software range and TTBR1. No high-address alias. Check T0SZ on unresolved PID1 abort.
- The pinned 4K user pmap derives its bound from T0SZ\_BOOT. The old 256-entry root covered 256 GiB despite a 47-bit VM limit. Use a full L1 for both TTBRs and a matching 512 GiB exclusive user limit. No physical window or reservation changes. Run bash tests/va39-qemu.sh for the diskless EL1 comparison.
- Eliminates Snapintosh EL2 memory window restriction.
- Cleaned /soc node unit-address warning in yoga\_slim7x.dts so dtc compiles with zero warnings.
- Configured \[payload.adt\] in board.toml with owned\_memory\_size=0x180000000 \(6 GiB window\), excluded/outside range slots \(64\), and loader\_inputs=true alongside the Stage 1 DTS memory map.
- The pinned DarwinBoot may auto-expand that window to 16 GiB. Native 4 KiB XNU reserves 16 bootstrap pages for both mappings and stops before enabling the MMU if that pool is exhausted.
- Stage 1 sets window-auto=0 so DarwinBoot uses the 6 GiB bootstrap window. The loader still describes usable memory outside that window.
- The firmware log records the outside-window bytes offered to XNU before ExitBootServices. The upstream EARLY\_BOOT adoption path probes each offered page and exports the accepted and refused counts.
- 4ded231 recorded 274016 pages adopted and zero refused outside the span. This does not measure the final hw.memsize.
- Build 9923e78e1987 offered 6 GiB within the window and 25.065 GiB across 14 outside ranges. The run reached magenta and was manually restarted. XNU memory adoption remains unmeasured.
- DarwinBoot hands off the packed APFS Data seed and signed hash tables with the USB fileset inside the existing boot window.
- After correcting the interrupt provider, Yoga reached MAC policy initialization and hit the arm\_vm\_init contiguous-hint assertion. The next payload sets use\_contiguous\_hint=0 during this 4 KiB bring-up.
- The repeated Cortex-A710 comparison in Yoga WSL QEMU reproduced arm\_vm\_init.c:1376 with the hint enabled and returned from arm\_vm\_prot\_finalize with it disabled. The 1fb9bdf hardware run panicked during IOMedia publication before page-table finalization.

### Completion criteria {#memory-completion}

- Full physical RAM reported by sysctl hw.memsize.

### Current limits {#memory-limits}

- The page adoption count has not been reconciled with the firmware ranges or final memory totals.

### Next action {#memory-next_action}

- Compare T0SZ, FAR and launchd main marker. Hardware: NOT RUN for outer root.

### Evidence {#memory-evidence}

- `device`: [After dyld mapped the shared cache, PID1 took an EL0 translation fault with nonzero bits above bit 38 and exited before main.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48937257942)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `f32c94597f9e4fa0018ed202b243e7d1e715f78c`.
- `device`: [Sequence 14 first panic was pmap\_enter\_options\_internal illegal VA 0x750a000000 after dyld cache mapping. This needs L1 entry 468. The failing pmap owner was not recorded.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48928727156)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `8e34b7d9c248a7c539f42bf8a0333333c0d8f462`.

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- Built-in I2C-HID keyboard and precision touchpad on Yoga Slim 7x.

### Configuration {#input-configuration}

- Staged for Stage 4 after Stage 2 userland bring-up.

### Procedure {#input-procedure}

- Port I2C-HID keyboard and touchpad driver to UniXNU.

### Development findings {#input-findings}

- External USB HID works through prelinked AppleUSBXHCI / IOUSBHostHIDDevice once QcomDwc3 is active.

### Completion criteria {#input-completion}

- Built-in keyboard and trackpad input work in macOS.

### Current limits {#input-limits}

- Not yet implemented.

### Next action {#input-next_action}

- Enable USB HID in Stage 2, then port I2C-HID in Stage 4.

### Evidence {#input-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Qualcomm WCN7850 Wi-Fi 7 \(17cb:1107\) and Bluetooth.

### Configuration {#network-configuration}

- Target UniXNU/Ath12kWifi and UniXNU/QcaBluetooth in Stage 4.

### Procedure {#network-procedure}

- Bring up X1E PCIe + SMMU, then integrate Ath12kWifi and QcaBluetooth.

### Development findings {#network-findings}

- Upstream UniXNU already ships Ath12kWifi and QcaBluetooth for WCN7850.

### Completion criteria {#network-completion}

- Native macOS Wi-Fi 7 and Bluetooth working.

### Current limits {#network-limits}

- Deferred to Stage 4.

### Next action {#network-next_action}

- Enable after Stage 3 GPU bring-up.

### Evidence {#network-evidence}

Collect evidence using the next action.

## cellular {#cellular}

`not-applicable`

### Hardware and dependencies {#cellular-inputs}

- Linux hamoa.dtsi and x1e80100-lenovo-yoga-slim7x.dts at torvalds/linux b83b037f934ea2bca81cc159e11e6814bb435ac7.

### Configuration {#cellular-configuration}

- No baseband or cellular component is selected.

### Procedure {#cellular-procedure}

- Re-check the scope if a WWAN SKU or M.2 modem appears.

### Development findings {#cellular-findings}

- Lenovo lists WWAN as unsupported on the Yoga Slim 7x 83ED; neither hamoa.dtsi nor the 83ED Linux DTS describes an MPSS remoteproc or modem node.

### Completion criteria {#cellular-completion}

- Cellular scope confirmed as absent.

### Current limits {#cellular-limits}

- Not applicable to the documented Yoga Slim 7x 83ED configurations.

### Next action {#cellular-next_action}

- None unless a cellular variant is found.

### Evidence {#cellular-evidence}

- `source`: [No MPSS remoteproc or modem node.](https://github.com/torvalds/linux/blob/b83b037f934ea2bca81cc159e11e6814bb435ac7/arch/arm64/boot/dts/qcom/hamoa.dtsi)
- `source`: [No modem or WWAN node in the device tree.](https://github.com/torvalds/linux/blob/b83b037f934ea2bca81cc159e11e6814bb435ac7/arch/arm64/boot/dts/qcom/x1e80100-lenovo-yoga-slim7x.dts)
- `source`: [WWAN listed as not supported.](https://psref.lenovo.com/Product/Yoga/Yoga_Slim_7_14Q8X9)

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Qualcomm X1E ADSP / SoundWire audio subsystem.

### Configuration {#audio-configuration}

- Deferred until core desktop bring-up is complete.

### Procedure {#audio-procedure}

- Inventory X1E audio codecs and ADSP routing.

### Development findings {#audio-findings}

- Not yet investigated.

### Completion criteria {#audio-completion}

- Internal speakers and microphone work in macOS.

### Current limits {#audio-limits}

- Planned for post-Stage 4.

### Next action {#audio-next_action}

- Defer until Stage 1-4 milestones pass.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- Qualcomm PMIC / ADSP GLINK battery and thermal telemetry.

### Configuration {#power-configuration}

- CPU observability only. Temporary CX voting does not establish GPU ownership.

### Procedure {#power-procedure}

- Integrate battery telemetry and CPU DVFS/thermal limits.

### Development findings {#power-findings}

- Added yoga\_usb\_read\_zap\(\) in YogaUsbTransport.cpp to read local Lenovo 83ED ZAP firmware from a verified USB extent without changing CPU DVFS or thermal telemetry.
- Expanded YogaUsbTransport.cpp journalBlocks to 1048576 \(4 GiB\) while keeping CPU DVFS/thermal telemetry unchanged.
- Report IOAESAccelerator and IOEthernetInterface service counts alongside existing GPU/display telemetry without changing CPU DVFS or thermal sampling.
- The late CX test requires no pending critical exit and an unchanged 0x22f801 / 0xdff4 power pair. Abort on mismatch. Inspect release readback separately from shared-domain power status.
- Print sampler and independent writer state together on-screen to distinguish stalled saves from the transition to slower telemetry. Do not change CPU levels.
- Retain the read-only sampling lifecycle through GUI startup. Power events from the display client are logged separately from the GPU CX status.
- Keep the three read-only TSENS maps and the channel map for the lifetime of the worker. The previous 45-report teardown no longer matched the continuing schedule.
- The ABI revision does not change clock or panel power configuration.
- Read the X1E GPU\_CC\_CX\_GDSCR power bit before GMU status, and reject GX clock-off or a fenced AHB before accessing CP. No clock or voltage writes.
- Retain raw SCMI status and separate sustained samples. Service scans now report unavailable iterators explicitly.
- Measure high-load AMU samples independently of SCMI level readback. Keep firmware in control until level table, ownership, acknowledgement and rollback are established.
- Estimate AMU reference duty per core and derive a shadow per-cluster demand with sensor gating and hysteresis. Firmware retains DVFS ownership.
- Read X1E TM0..2 channels 1..10 and raw SCMI LEVEL\_GET per cluster. No frequency or thermal control writes. First EL1 readings pending.
- Snapintosh a33e9de7 and Linux v6.16 x1e80100.dtsi supply reference addresses.

### Completion criteria {#power-completion}

- Accurate battery status and thermal management.

### Current limits {#power-limits}

- CPU observability only. Temporary CX voting does not establish GPU ownership.

### Next action {#power-next_action}

- Confirm reports 46 and 50 complete with fresh frequency and temperature values before considering policy changes.

### Evidence {#power-evidence}

- `device`: [Tick 89 saw report 44 idle at 182.406 s before the longer interval. CPU masks up, timer and IPI were 0xfff.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48995969789)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `4894ab44d169387db4245992fac36d0335c0633f`.
- `device`: [45 full IO reports through 185.57 s. A later photograph ends mid CPU0 line after the extra service sweep, consistent with report 46 but insufficient to locate the stall.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48986192306)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `4c105a9b8f7a63d80262137566d5c41d5ce2d635`.
- `device`: [All 12 timer and IPI bits were set. The panic preempted report 46 after 39 CPU samples.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48981244750)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `d13b847b5bff2aae38977030d8ab44ced0c871fd`.
- `device`: [Three clusters reported active samples through report 30. The photographed panic PC mapped to yogaSampleReport + 0x9e4 and the return address to worker + 0x54 in the matching native symbols.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48976315703)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `b1ca560dfd6bdb962d684af0c09c3575c925ffac`.
- `device`: [SCMI level zero on every domain with active peaks of 2976, 3417 and 3418 MHz. No sustained cluster one or two result.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48965226815)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `c6e22669293c04f00480060a5fb8030efd4dfa23`.
- `device`: [Active peaks reached 2978, 3420 and 3420 MHz. A zero level readback did not identify a usable performance table.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48942388663)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `1775a1aa3242b709509a3957d55893b42af4ea66`.
- `device`: [AMU peak active MHz 2976/3420/3420, temperatures about 40 to 51 C, raw LEVEL\_GET zero on all clusters.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48937257942)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `f32c94597f9e4fa0018ed202b243e7d1e715f78c`.

## Diagnostics {#diagnostics}

`planned`

### Hardware and dependencies {#diagnostics-inputs}

- GOP vc-text=1 framebuffer console and USB CDC serial logging.

### Configuration {#diagnostics-configuration}

- Select the GOP text console with -v serial=0 vc-text=1.

### Procedure {#diagnostics-procedure}

- Capture early DarwinBoot and XNU console output on screen and serial.

### Development findings {#diagnostics-findings}

- The Yoga boot log reader and ESP tooling carry BSD-2-Clause-Patent headers. Log formats are unchanged.
- Extended pack-stage1-esp.py to validate optional /chosen/memory-map/GpuAddon slots and 4-module TrustCaches \(3 unchanged 26C5035r Apple modules plus 1 sorted owner module\) while keeping existing console/panic logging intact.
- Snapshot 605 confirmed watchdogd \(pid 58\) opened IOWatchdog with type=1 rc=0, queried selector=0 rc=0, and exited cleanly with status 0; zero critical exits across 1264 s \(tick=628, report=98\). Extend yoga-gui-progress.patch to log IONameMatch arrays, IOMatchCategory, IOPropertyMatch first key, and fallback dict matches for WindowServer/loginwindow.
- Snapshot 389 proved all three watchdogd launches failed IOServiceOpen on IOWatchdog with 0xe00002c7 because YogaWatchdog rejected client type \!= 0, then entered critical\_stage=2 \(sync\) at 151.02 s and hit 1024-vnode table exhaustion at 172.81 s. Allow client types 0 and 1 in YogaWatchdog while keeping read-only disabled status and logging opens.
- Snapshot 329 contains the proc\_handle\_critical\_exit message for watchdogd at 151.61 s, before the 182 s gap. Add a separate IOWatchdog status service based on the read queries in mataht/sheng-macos-link-lab 5ca6b8b. Expose that there is no active userspace monitor. Reject unsupported operations, including check-ins. No APSS changes.
- Pace same-PID keystore bursts after eight opens per second with a 100 ms yield before allocation. Keep access checks and errors. Rotate full-screen verbose console rows on overflow instead of redrawing a screen under the console lock. Writer records retain the sampler phase even when console output is concurrent.
- Keep panic capture and the report 46 checkpoint. The launchd policy file lookup records visibility only, not policy acceptance.
- Separate writer and sampler threads. After tick 60 the writer adds an in-memory heartbeat before saving, independently of console progress. Phase 0 is idle, 1 init, 2 display, 3 GPU, 4 services, 10/12/14 CPU reads, 11/13/15 CPU output, 20 I/O summary. Repeated active phases across ticks distinguish stalls from the normal 20 s slow cadence. Test with python3 tests/yoga-worker.py.
- Release notifications use the real binding and frame counters stay distinct from GPU activity.
- Report bounded AKS selector IDs and calling PIDs without key or request contents. No state, identity or credential is fabricated.
- Record actual random read and reseed results without payloads and unsupported AKS client type. No synthetic entropy, scheduled count or key responses.
- Expose the public read-only alias for the existing Lockdown Mode state. Trace bounded PID 1 sysctl errors and SIGABRT provenance. Publish real successful random write counts only if absent. Report random device and seed path lookup status without content. Add optional AKS matching notifications with no key backend and no user clients.
- Record READ10 command, payload and status latency separately and report graphics and AppleKeyStore service counts.
- Record T0SZ on PID1 faults, simultaneous online and interrupt masks, cache and journal status.
- Timestamp the captured console in microseconds since its first line. Capture unresolved PID 1 aborts, checkpoint before sync, then attempt one panic commit with a debugger retry if needed. Hardware: NOT RUN.
- Log live TCR fields after finalization and include pmap bounds and kernel identity in the existing illegal VA panic. Require a CRC-valid sequence above 14, PID 1 activity after dyld and real mount results.
- vc-text=1 gives immediate visual feedback on Yoga's eDP panel.
- EFI/UniXNU/yoga-boot.log records watchdog decisions, firmware time when available, the physical counter, and the selected handoff memory layout and CPU.
- Three early-reset handoffs recorded apss=not-el2 on this Yoga. Two earlier regular entries requested a return to Windows in firmware for the same reason.
- Build 0b1a04bb187c reached the magenta marker and the operator forced a restart after about 30 seconds. The result establishes the pre-MMU checkpoint; platform initialization remains unverified.
- The new cold-entry checkpoints split the previous magenta boundary at the first post-MMU code and the return to arm\_init.
- The C markers read the boot arguments through the current virtual mapping, draw at the physical alias before arm\_vm\_init replaces the bootstrap mappings, and return to the caller at its original virtual address.
- After the 941c884c37a0 result, the row above the original entry markers adds violet after static conditional initialization, lime after copying the boot arguments, pink before PE\_init\_platform, teal after SecureDTInit, and blue after pe\_identify\_machine. Orange, white, and yellow retain their checkpoint meanings. Read the row from left to right.
- The Stage 1 artifact retains the full prelink log, including any refused ABI bindings. When prelink succeeds, the separate kernel artifact carries the binding report.
- The default XNU entry continues towards platform initialization, with host-visible diagnostics before handoff and the XNU panic renderer after console mapping.
- The Restart menu action returns through UEFI while boot services are available.
- The USB root kernel prints xHCI and BOT initialization stages, the attached disk capacity, and the selected external extent on the GOP console.
- The ca4bdc3 boot reached the corecrypto self-tests. The panic PC symbolicated to IODTGetICellCounts + 0x34 during IOKit interrupt mapping, with a fault address of zero.
- XNU buffers native console characters from the start. Early CDC is opt-in. The default root transport verifies the provisioned external log region after reading disk capacity and before publishing media.
- The early console uses a 256 KiB static prefix. The snapshot workspace and the rest of the 2 MiB capture are allocated during storage setup to fit the native prelink segment. The snapshot worker can save before an APFS mount.
- The optional CDC console reuses the Snapintosh SS1 DWC3 CDC ACM implementation. The arena is checked for physical contiguity, and Windows opens the debug port with DTR asserted.
- CDC register mapping and DMA address translation use two helpers compiled inside the source kernel, so the archive does not depend on declarations hidden by the SDK-facing headers.
- Framebuffer panic reports retain the last stage and the first six logical lines of the first formatted panic at four times normal glyph size on Yoga. Default stage records cover IOKit, VM finalization, BSD entry, and the return from its root storage startup.
- Yoga WSL QEMU 8.2.2 with Cortex-A710 reproduced arm\_vm\_init.c:1376 with use\_contiguous\_hint=1. The same kernel returned from arm\_vm\_prot\_finalize with use\_contiguous\_hint=0. Hardware confirmation is pending.
- Yoga 1fb9bdf displayed stage 04 and the first panic at IOService.cpp:5399 on its panel. Windows found two empty USB snapshot slots. The x86 monitor captured zero CDC bytes.
- Yoga be61b52 displayed stage 10 and the first six logical lines of the alignment panic. Stage 10 establishes that page-table finalization returned and BSD startup reached the root transport.
- Yoga 0ed4a2c continued printing normal console characters across the enlarged panic text. The panic screen now takes ownership before the pinned boot progress redirect and normal framebuffer output. The first formatted panic is appended explicitly to the captured console stream.
- 4ded231 yielded two CRC-valid external snapshots including the first panic. exec-log=1 is selected to distinguish image activation and early exits once root mounting succeeds.
- 8134a67 logged exec: pid 1 launchd even as AMFI killed init. Require evidence of subsequent processes. Compare the EFI trust length and the first signature error with a snapshot newer than sequence 8.

### Completion criteria {#diagnostics-completion}

- Early boot logs captured cleanly for every stage.

### Current limits {#diagnostics-limits}

- XNU USB persistence depends on the controller and the external log extent becoming available. The writer preserves the first and last MiB if the log exceeds 2 MiB. CDC preserves console output from before enumeration once the native poller starts; failures before that startup point cannot be transmitted by the poller.

### Next action {#diagnostics-next_action}

- Verify Yoga WD open, selector and exit, absence of fatal exit, then reports 46 and 50. A fatal exit must retain the PID and last stage.

### Evidence {#diagnostics-evidence}

- `device`: [Snapshot 787 \(816 s, panic=0\): cs-lazy=1 and 24MHz user timebase cut launchd-&gt;WindowServer boot from 143 s to 24.0 s and root USB reads from 3.35 GB to 889 MB \(errors=0, data writes=8081, failures=0\); AppleKeyStoreUserClient eliminated MACF denials for PerfPowerService, containermanager, dasd, biomed, securityd\_system and analyticsd \(aks\_paced=3\); watchdogd exited status 0 at 26.45 s with critical\_pid=0.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49096094217)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `320457474ec3e05fa4b016c1a49d9119ea3407e0`.
- `device`: [Snapshot 605 \(1264 s, panic=0\): watchdogd opened IOWatchdog type=1 rc=0, selector=0 rc=0 and exited status 0; critical\_pid=0, critical\_stage=0, tick=628, report=98, missed=0; pid reached 605 with Spotlight, coreaudiod, DriverKit and WindowServer/loginwindow running.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49087459027)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `db4252d07c77f634be399bcef53d38eb01f9a3f0`.
- `device`: [Snapshot 389 \(panic=0\) isolated both stalls: watchdogd open on IOWatchdog returned 0xe00002c7 three times, pid 170 entered critical\_stage=2 \(sync\) at 151.02 s and never returned through tick 85 \(176.01 s\), and vnode table filled at 1024 desired from 172.81 s killing idle daemons.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49069304889)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `a4abc26774f7611185d0fe0e9ae2a42406367ada`.
- `device`: [Both CRCs passed \(328,329\). The third watchdogd SIGTRAP took the fatal exit branch before core collection. Last writer tick 88 at 182.078 s saw report 42 idle, missed 0, panic 0. Sync completion unknown.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/49001918397)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `38cf9cd607afaa71e4e204be0e2a38e06d2fea71`.
- `device`: [Snapshot 266 panic=0 ended with tick 89, report 44 phase 0 amid repeated analyticsd MACF errors. No deadlock or panic site identified.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48995969789)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `4894ab44d169387db4245992fac36d0335c0633f`.
- `device`: [Snapshots 202 and 203 passed CRC with panic=0. The newest ends at 186.23 s. Repeated YogaKeyClient MACF denials preceded additional successful activity. No sample 46 completion was saved.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48986192306)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `4c105a9b8f7a63d80262137566d5c41d5ce2d635`.
- `device`: [Snapshot 142 passed CRC with panic=1. Watchdogd exited three times with reason 2:5. Its last exit at 146.64 s led to the first panic at 161.23 s. AKS connections succeeded but reported no bag provider.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48981244750)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `d13b847b5bff2aae38977030d8ab44ced0c871fd`.
- `device`: [Snapshots 90 and 91 passed CRC with panic=0. Early boot completed at 125.19 s and the last line was PID 36 at 125.23 s. A separate screen photo recorded PID 212 and a DA pointer authentication fault. The last saved report cannot establish the exact failing tick.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48976315703)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `b1ca560dfd6bdb962d684af0c09c3575c925ffac`.
- `device`: [The keystore-init process left at 151.30 s. The first recorded AKS open refusal was later at 179.47 s.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48969832531)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `9b49c6c1bedfb1e7a3dbeaf8654850f666b4bf84`.
- `device`: [User reseed count is readable. Scheduled counter and seed file absent. Notification-only AKS does not implement key operations.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48969832531)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `9b49c6c1bedfb1e7a3dbeaf8654850f666b4bf84`.
- `device`: [launchd logged both mount phases then PID 1 exited by SIGABRT after init\_exclavekit. applekeystored exited 0x100 and prng\_seedctl 0xd00.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48965226815)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `c6e22669293c04f00480060a5fb8030efd4dfa23`.
- `device`: [Snapshot 28 marked panic, PID1 main=0 signal=11. First panic persisted at about 132 seconds.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48937257942)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `f32c94597f9e4fa0018ed202b243e7d1e715f78c`.
- `device`: [CRC-valid 19 ended near ASP AMFI initialization. Snapshot 20 recorded launchd signal 11 after dyld. Neither carried a panic flag.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48932926399)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `aed92f2f6a611d0bc3955121a52a7660930da4da`.

## Image assembly {#packaging}

`planned`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- UniXNU Format 2 packaging and macos-26 GitHub Actions CI.

### Configuration {#packaging-configuration}

- stage1-kernel.yml validates the porting record, signs and validates the pinned IPSW windows, prelinks the native EL1 4 KiB kernel, and packages it with the EFI loaders, verified policy bundle and Data seed.

### Procedure {#packaging-procedure}

- Run stage1-kernel.yml and porting-record.yml on every push to main.

### Development findings {#packaging-findings}

- NOTICE records the source of the UniXNU packaging template and the licenses for Yoga build tools. The package layout is unchanged.
- The stock ARM64 UEFI external USB ESP is built by .github/workflows/stage1-kernel.yml. The generic scripts/package.sh route calls unixnu release to produce an Android boot image, not the Yoga USB ESP. The device workflow resolves its configured inputs during fetch; there is no checked-in unixnu.lock.
- Extended tools/build-yoga-gpu-addon-ci.py to withhold supportsBGR10A2 and isRGB10A2GammaSupported alongside supportsExtendedXR10Formats=NO in NativeAdrenoMetalV2.mm, log exact XR10 IOSurface fourcc/plane/bpr/alloc, and map XR10 pixel formats \(550/551/554/555 -&gt; Bgr10A2Unorm + plane-1 R8Unorm, 552/553 -&gt; Rgba16Float\) in rust/native-metal-v2-ffi/src/lib.rs.
- Patched NativeAdrenoMetalV2.mm supportsExtendedXR10Formats to NO in tools/build-yoga-gpu-addon-ci.py so macOS 27.3 WindowServer does not select unmapped MTLPixelFormatRGB10A8\_2P\_XR10 \(550\) for its 2944x1840 composite destination IOSurface.
- Extended tools/build-yoga-gpu-addon-ci.py to patch A740\_GEN2 chip\_id checks in pm4-a740/src/emitter.cpp for Adreno X1-85 \(0x43050c01\) and mirror nm\_v2\_oslog\_err \(ensuring cache dir via mkdir and warning-clean write\) into plain ASCII at /private/var/tmp/NativeAdrenoMetal.cache/nmv2-err.log for direct host inspection.
- Replaced the metal2vulkan/Turnip userspace bundle in tools/build-yoga-gpu-addon-ci.py and stage1-kernel.yml with standalone UniXNU/NativeMetal \(aaaa1f9b, NativeAdrenoMetalV2: Apple AIR 2.9 -&gt; Mesa NIR -&gt; Adreno IR3 + PM4 over our existing NativeAdrenoABI v2 AGXAccelerator, zero Vulkan/Turnip/libLLVM\), adding Adreno X1-85 \(0x43050c01 / Mesa 0xffff43050c01 a7xx\_gen2\) support and caching both NativeMetal Rust target and Mesa NIR/IR3 static compiler archives.
- Added actions/cache@v4 for XNU build objects \(tree/build/xnu/ios-obj, obj\), fakeroot, and patched xnu-work + xnu-inputs.json in .github/workflows/stage1-kernel.yml keyed by feeds.toml, defconfig, and patches/\*\* so driver-only edits in package/yoga-usb skip the full XNU bootstrap and compilation passes.
- Fixed Int64 4 GiB journal zero-fill and added a single-extent contiguous exFAT allocation loop plus optional local DriverStore qcdxkmsuc8380.mbn staging \(yoga-zap-83ed.bin -&gt; yoga-zap-lba/yoga-zap-bytes\) in tools/deploy-usb-root.ps1 without committing proprietary firmware.
- Updated tools/deploy-usb-root.ps1 for 4 GiB Data journals \(1048576 blocks\) and patched NativeAdrenoMetalPlugin.mm PUB diagnostic in tools/build-yoga-gpu-addon-ci.py to surface exact metal2vulkan floor refusal reasons without invalidating the Rust bridge cache.
- Patched tree/scripts/rust-pac-rewrite.py in tools/build-yoga-gpu-addon-ci.py per upstream UniXNU\#361 \(accepting x0-x28 in outlined tail calls and running test-rust-pac-rewrite.py\) after CI \#74 failed closed on br x23 in \_OUTLINED\_FUNCTION\_37, and corrected stage1-kernel.yml bridge cache path to yoga\_slim7x\_macos.
- Added tools/build-yoga-gpu-addon-ci.py and stage1-kernel.yml Cargo/bridge caching to build macOS 27.3 Turnip, Rust metal2vulkan bridge, NativeAdrenoMetal.bundle, NGPUADD2 kernel.macho.gpuaddon, and a 4-module TrustCache \(3 unchanged 26C5035r modules + owner module\), with pack-stage1-esp.py and deploy-usb-root.ps1 supporting the optional 8th payload.
- Drop the ineffective watchdogd override on fresh Data, preserve unrelated job keys, and test the migration marker and copied policy. Initialize the optional watchdog metaclasses only if no IOWatchdog class already exists.
- On fresh development Data only, follow UniXNU-sheng 00ba909 BootWatchdogPolicy.c and add the empty disabled.migrated marker next to the watchdogd override. Check both files on scratch and final volumes. This temporarily leaves the board without the userspace watchdog. Preserve other launch jobs.
- Use the upstream 26C5035r release-buffer notification binding. Remove the temporary opt-out from boot arguments.
- Keep the key session in the deferred YogaKeyEvents unit and preserve the prior external version. Hardware: NOT RUN for this change.
- Apply and verify a single launchd override for com.apple.watchdogd on the new development Data seed only. This loses the userspace watchdog until a hardware provider is implemented. Do not modify system binaries or old installations. Hardware: NOT RUN for this change.
- Link YogaKeyEvents as a separate deferred initializer only used when no AKS class exists. Keep platform resources in the deferred storage translation unit. Hardware: NOT RUN for this change.
- Verify the run-length encoded pages before prelink. Report both host resource-rule failures separately from ARM CodeDirectory membership for stock loginwindow. The host custom omit diagnostic is unresolved and guest launch remains unverified. Pin the CrossDarwin macOS-ForSheng prepare\_qemu\_isc.py formatter by revision and digest. Validate sparse disk geometry and APFS identities. Run host codesign checks against read-only OS files in addition to the three pinned trust caches.
- EnableDataJournal optionally provisions a revision-specific 256 MiB external file. Validate extent isolation and both raw anchors before publishing the two menu arguments.
- macos-26 hosted runner starts immediately without queue delay.
- The USB root ESP requires a successful prelink. CI seals the fileset and includes the owner policy bundle and packed Data on the ESP. DarwinBoot accepts the complete policy bundle for this profile.
- The 26C5035r USB archive must carry kernel.macho.trustcache with the three original IPSW modules \(451264 bytes\). The deployment script checks the pinned digest and verifies the file beside the selected kernel before switching the menu.
- Resolved exact Format 2 output directory \(out/yoga-slim7x/macos-27.3-26C5035r/yoga\_slim7x\_macos/\) dynamically from unixnu status --json after Stage 1 kernel.macho linked cleanly.
- Added tools/pack-stage1-esp.py to emit kernel.macho.adt, unixnu.toml, EFI/BOOT/BOOTAA64.EFI \(UniXNU.efi\), Payloads/DarwinBoot.efi, sealed kernel.macho, deploy-usb.ps1, and yoga-slim7x-stage1-esp.zip.
- Verified Stage 1 native EL1 4 KiB macOS 27.3 kernel.macho builds and links cleanly with libYogaStage1Stubs.a \(sha256 415714ad3dfa...\).
- Verified UniXNU.efi \(97K\) and EL2-capable DarwinBoot.efi \(48K\) compile cleanly with CLANGPDB/RELEASE; fixed unixnu status argument order in tools/pack-stage1-esp.py.
- Fixed tools/pack-stage1-esp.py to pass dtb\_path \(Path\) rather than raw bytes to unixnu.devicetree.generate\(\).
- Stage 1 CI run 48047181115 built the panic renderer with the printable ASCII font, applied the entry probes, resealed the kernel, and verified the ESP archive hashes before upload.
- The DarwinBoot EFI in the Stage 1 archive owns the on-disk UEFI log. The initial ESP files are still covered by the manifest, and runtime log records append separately.
- The combined watchdog and XNU test uses the standard XNU menu entry and the rebuilt DarwinBoot EFI.
- CI builds and seals the regular and early-reset kernels from the same source build. The ESP manifest includes the early-reset checkpoint, its delay, and hashes for both payloads.
- The Stage 1 manifest records window-auto=0 for both payloads and covers the DarwinBoot EFI containing the extended handoff record.
- The Stage 1 menu exposes the regular XNU entry and the firmware restart action.
- The ESP build applies the Hamoa ArmCpu overlay and the adjusted entry marker against their exact pinned inputs before verifying the archive.
- The image builder verifies the native cold return instruction sequence and empty low vector padding before inserting post-MMU markers.
- The root image packer checks the IPSW window digests and reads every packaged window back before renaming the image. The Yoga external USB boot passes the measured contiguous root file extent as a per-disk boot argument.
- The corrected Yoga ADT resolves the GIC interrupt-parent through its AAPL,phandle. The existing sealed kernel and the RootPolicies and PackedRAMDisk handoffs can be reused for the next boot.
- The USB deploy script provisions a contiguous log file on the external data partition and verifies its header against a physical-disk read before adding its identity and LBA to the menu.
- tools/capture-yoga-cdc.ps1 writes a separate raw CDC capture and listener log on the x86 host; it identifies the USB device using the UniXNU CDC serial string.

### Completion criteria {#packaging-completion}

- CI produces verified DTB, DarwinBoot.efi, and macOS 27.3 kernelcache.

### Current limits {#packaging-limits}

- Cache loading does not establish all later service or entitlement requirements.

### Next action {#packaging-next_action}

- Verify the fresh seed contains no watchdogd override and the watchdog service is registered separately.

### Evidence {#packaging-evidence}

- `device`: [Both disabled.plist and disabled.migrated were visible before PID 1. Watchdogd still executed and exited three times with signal 5. No critical-service panic was recorded by 186.23 s.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48986192306)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `4c105a9b8f7a63d80262137566d5c41d5ce2d635`.
- `device`: [The d13b847 seed contained the watchdogd override without disabled.migrated. The kernel recorded three watchdogd launches despite that override.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48981244750)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `d13b847b5bff2aae38977030d8ab44ced0c871fd`.
- `device`: [Three watchdogd traps preceded the critical-process panic near 238 s. The precise trap cause remains unknown.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48969832531)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `9b49c6c1bedfb1e7a3dbeaf8654850f666b4bf84`.
- `device`: [Static, System and App caches loaded before launchd and mount phase one.](https://github.com/ccmd16/UniXNU-yoga-slim7x/actions/runs/48942388663)
  Command: <code>python3 tools/read-yoga-boot-log.py kernel-boot-log.bin</code>. Revision: `1775a1aa3242b709509a3957d55893b42af4ea66`.

</div>
