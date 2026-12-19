# Xiaomi 15 Ultra native arm64e kernel bring-up

[Chiron525/UniXNU-xuanyuan](https://github.com/Chiron525/UniXNU-xuanyuan)

<div v-pre>

Xiaomi 15 Ultra iPadOS 27.0.1 bring-up, with the xuanyuan 17.7.11 installation retained for recovery and comparison.

Source record: [porting.toml](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/porting.toml), `32e43d67b257557e911f0d44dedca7e00c410b25`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Configuration](#configuration) | `implemented` |
| [arm64e-os](#arm64e-os) | `planned` |
| [Storage and root](#storage) | `planned` |
| [Firmware and boot](#firmware) | `implemented` |
| [ipsw-prelink](#ipsw-prelink) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |
| [Display](#display) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [Input](#input) | `implemented` |
| [Network](#network) | `implemented` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `implemented` |

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Xiaomi 15 Ultra 25019PNF3C stock runtime FDT, OS3.0.8.0.WOACNXM
- SM8750 SoC DTSI and xuanyuan ArmCpu sources used by iPadOS 27.0.1 24A446

### Configuration {#cpu-configuration}

- Boot affinity 0 and secondary affinities 0x100, 0x200, 0x300, 0x400, 0x500, 0x10000, 0x10100. All eight CPUs are enabled.
- The board DTS classifies CPU 0 through 5 as E and CPU 6 through 7 as P. The board XNU patch series enables Edge and sets the initial foreground preference to the P cluster.
- PSCI 1.0 over SMC. GICv3 distributor 0x16000000+0x10000, redistributors 0x16080000+0x200000 with 0x40000 stride.
- Architected timer 19.2 MHz. The four PPIs have indices 13, 14, 11 and 10 within the PPI range and use level-low triggers. ArmCpu uses the virtual timer.

### Procedure {#cpu-procedure}

- Compile the current board DTS with the SM8750 include and inspect the FDT CPU, PSCI, GIC and timer nodes.
- Generate the ADT and compare the CPU affinities, cluster classes, boot CPU, timebase and GIC register offsets with the packed payload. Check the native kernel for the Edge dispatcher.
- Compare two XNU SMP counter snapshots from the same boot and check timer and IPI growth on every core.

### Development findings {#cpu-findings}

- The shared SM8750 timer node records the wiring seen in the stock FDT, while the board DTS supplies the enabled cores. Both platform payload ADTs agree with the generated CPU, PSCI and GIC fields.
- On 2026-11-30 BH547 platform1 and platform2 each finished 180 samples. Timer and IPI counts advanced on every CPU and Android returned after each bounded test.
- On 2026-12-01 BH547 platform-amp7 initialized six E cores and two P cores in two Edge processor sets. Timer and IPI counts increased on all eight cores. SpringBoard and Preferences spent 97.45 and 99.00 percent of CPU time on the P cluster during UI replay. The same boot passed the translated UFS and Wi-Fi checks.
- BH547 platform-amp8-gpu3 verified timer and IPI growth on all eight cores during a 180-sample run. SpringBoard spent 99.06 percent of measured playback CPU time on the P cluster.

### Completion criteria {#cpu-completion}

- The compiled FDT and the packed ADT describe all eight cores, the E and P clusters, the correct boot affinity, GICv3 and the PSCI SMC conduit.
- On hardware, every enabled CPU reaches XNU and receives timer and interprocessor interrupts. Edge initializes both processor sets, and the P cluster accounts for most SpringBoard CPU time during the UI replay.

### Current limits {#cpu-limits}

- The 19.2 MHz architectural counter is separate from CPU performance frequency.
- BH547 platform-amp1 recognized six efficiency cores and two performance cores in Edge. Its first processor-set count was taken before the second set was created, and a persistent allocator panic followed sample 88.
- BH547 platform-amp3 initialized two Edge processor sets, advanced timer and IPI counts on all eight cores and completed 180 samples without a panic or trap. SpringBoard spent 97.9 percent of its CPU time on the performance cluster during scripted UI replay. That run did not retain both Wi-Fi stream readbacks.

### Next action {#cpu-next_action}

- Keep the per-core timer and IPI counts and UI placement evidence for candidates that alter the platform handoff.

### Evidence {#cpu-evidence}

- `source`: [The device enables eight SoC CPU nodes, classifies them as six E and two P cores, and uses the shared SM8750 resources.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/dts/xuanyuan.dts)
- `source`: [The board patch series selects Edge and reports the number of processor sets after initialization.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/patches/xnu-12377/xuanyuan-cpu-amp.patch)
- `source`: [The primary CPU flushes the secondary reset handoff, boot arguments and translation table pointer to the point of coherency before secondary entry.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/patches/xnu-12377/xuanyuan-secondary-cache.patch)

## Memory and DMA {#memory}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#memory-inputs}

- Stock SM8750 FDT, xuanyuan Mu-Silicium memory descriptors and UEFI memory map recovered from the BH547 safari2 ESP
- iPadOS 27.0.1 24A446 BH547 wifi-web66 kernel, ADT and portable ADT reader

### Configuration {#memory-configuration}

- The board handoff describes the 13 GiB contiguous high DRAM range 0x8c0000000 to 0xc00000000. DarwinBoot independently requests 8 GiB and aligns the allocation to the embedded XNU kernel.
- The reserved ranges include PIL 0x89e00000+0x19700000, GOP 0xfc800000+0x2b00000 and the Peach PCIe arena 0xe3800000+0x08000000. Mu-Silicium publishes the Peach arena as reserved before RAM discovery.
- Platform2 uses identity addressing for UFS stream 0x60 and Peach PCIe0 streams 0x1400 and 0x1401. The translated BH547 build assigns bank 81 to UFS and bank 82 to Peach with separate ASIDs and bounded 4 KiB stage-1 mappings. Adreno uses the GPU SMMU.

### Procedure {#memory-procedure}

- Read back the actual boot image, ESP ADT and kernel hashes. Compare the ESP ADT memory values with the compiled hardware FDT and the build manifest.
- Read the UEFI map after temporary boot. Verify descriptor boundaries and ownership, the aligned 8 GiB DarwinBoot window, the three fixed reservations and the 3 MiB firmware volume at 0xa7100000.
- Pair the map with XNU UFS root, GPU completion and Wi-Fi scan evidence. Check the inherited UFS context for other translating streams, and decode the Wi-Fi SMMUv2 context fault mask separately from the format field.

### Development findings {#memory-findings}

- The safari2 map recorded an 8 GiB allocation at 0x8c0004000 and conventional memory covering the fixed Peach DMA arena. The wifi-web66 payload still described a low 2 GiB DRAM interval.
- The platform1 ESP readback confirmed that UEFI reserves 32768 pages starting at 0xe3800000, with PIL and GOP also reserved. It recorded an aligned 8 GiB allocation at 0x8c0004000. The end of that allocation was 16 KiB above the candidate's declared DRAM range.
- The platform2 device ESP confirms the 13 GiB high DRAM handoff contains the same 8 GiB loader allocation. With the stricter SMMU takeover it loaded the OS and SystemOS manifests in bank 1, reached GPU fence 5673/5673 and received Peach firmware messages in bank 82. Both runs observed global SMMU status zero and FSR 0x400 for Peach. The SMMUv2 fault mask excludes this format field.
- The UFS takeover checks ownership across the stream table. Host fault injection verifies withdrawal of a failed new route. Platform1 scanned both Wi-Fi bands. Platform2 reported that the Settings view was unavailable and issued no scan command.
- BH547 platform-amp7 passed the device memory map, both translated DMA domains, firmware readiness and dual-band scanning in the same boot. UFS warm reset and UFS guard recovery preserved the complete 4 KiB block hash and continued root reads. Those two reset trials captured 85 samples as platform sampling started about 152 seconds later. Wi-Fi reset9 cleared the PARF flush and parked its DMA routes after link recovery failed.
- BH547 platform-amp8-gpu3 passed the memory map, UFS and Peach translations, and GPU presentation in one run. BH547 dma-ufs-guard6 completed 180 samples, denied the UFS guard access, verified the full 4 KiB SHA-256 after reset and continued reads on both roots. BH547 dma-wifi-reset12 retrained the PCIe link after two GCC reset readbacks. The endpoint retained its BAR with memory decode and bus mastering disabled.

### Completion criteria {#memory-completion}

- The UEFI map confirms the DRAM range described in the hardware FDT and ADT, the contained loader allocation, the firmware volume as EfiBootServicesData and the display, PIL and device reservations.
- Each active DMA path reaches hardware completion with the recorded stream, address and cache policy. Capture the same run's ownership evidence and Android recovery hash.

### Current limits {#memory-limits}

- GPU and touch own their own DMA mappings. The default display path scans the reserved GOP aperture.
- BH547 dma-isolation1 read both UFS root manifests using the translated build. Wi-Fi stopped before bus mastering while the touch context experiment held the shared SMMU configuration lock.
- BH547 dma-warm2 recorded the DarwinBoot checkpoint and EFI map, and returned to Android ADB after 46.96 seconds. The XYLOG header was unchanged.
- BH547 dma-translate2 reached MHI Mission Mode with translated Wi-Fi DMA. Its XNU panic at sample 74 was traced to a preload callback that overwrote a QMI transaction table pointer.
- BH547 dma-wifi-reset2 verified both translated UFS root reads and Wi-Fi dual-band scanning with the corrected MHI callback across 180 samples with no panic or trap. It parked bank 82. Endpoint reset, rebind and a fresh scan remain pending.
- BH547 dma-ufs-reset2 returned to Android ADB after 47.17 seconds. Its ESP confirmed DarwinBoot loaded, and the XYLOG header was unchanged. The original rescue hash was verified after both reset2 runs.

### Next action {#memory-next_action}

- Verify a new Wi-Fi control session and over-the-air scan after the established PCIe recovery, requester route restoration, bank 82 rebind and MHI/QMI startup.
- After Wi-Fi warm reset passes, verify its guard-page fault and subsequent device recovery.

### Evidence {#memory-evidence}

- `source`: [The high DRAM handoff and fixed low reservations have explicit ranges and mapping policy.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/dts/xuanyuan.dts)
- `source`: [XNU selects 16-bit CPU virtual-memory ASIDs and checks the architectural register before using the enlarged pool.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/patches/xnu-12377/xuanyuan-16bit-asids.patch)
- `source`: [The board build compiles the APPS SMMU and UFS sources with the selected XNU compile records, then supplies the archive named in the defconfig.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/scripts/build-xuanyuan-storage.sh)

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `DarwinBoot`, `XnuPrelink`.

### Hardware and dependencies {#configuration-inputs}

- UniXNU 8542980d02b4d2cc5c32ee3542de1760b2562aac
- sheng c8f92b208068eeaa4cd2b0f592671f04ee70076e
- The iPad17,1 through iPad17,4 iPadOS 27.0.1 24A446 restore and the local J820AP reference extraction

### Configuration {#configuration-configuration}

- The board selects SM8750 hardware, the arm64e iPadOS profile and iPad17,2 J818AP runtime ADT strings.
- The native build uses the XNU 12377 patch sequence with the platform, CPU, crypto and storage archives in dependency order.

### Procedure {#configuration-procedure}

- Run the board's defconfig and status commands, then resolve the ordered patches and archives for the 24A446 configuration.
- Build the native arm64e kernel and compare the staged boot image and ESP to their manifests.

### Development findings {#configuration-findings}

- The local IPSW kernelcache matches the upstream SHA-256 pin. The sheng reference configuration and the xuanyuan configuration both resolve.
- The dedicated LLVM build supports the XNU four-argument signed-null qualifier. The arm64e disassembly records PACDA on null stores and AUTDA on loads. It built the firehose archive that previously failed. XNU completed C and assembly compilation with the equivalent DIT register encoding and reached the final arm64e link. The xuanyuan ArmCpu overlay compiles out the optional XNU platform-suspend registration. Its 87 external definitions match the pinned source build. The native arm64e XNU executable linked with no undefined symbols and contains LC\_DYLD\_CHAINED\_FIXUPS. The resulting source kernel links with the verified 4 KiB stack alignment and exports unixnu\_kernel\_stack\_shift for the reviewed AMFI site.

### Completion criteria {#configuration-completion}

- The board resolves the selected SoC and OS sources with a reproducible configuration. The native link uses the declared ABI and archive inputs.

### Current limits {#configuration-limits}

- The native link and strict prelink have separate results. The strict path still needs four Image4 monitor references.

### Next action {#configuration-next_action}

- Verify the current profile and compiled kernel again when the strict monitor dependency is resolved.

### Evidence {#configuration-evidence}

- `source`: [The defconfig selects the physical arm64e platform, source crypto and storage, the storage archive, and chained fixups.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/configs/xuanyuan_ipados27_defconfig)

## arm64e-os {#arm64e-os}

`planned`

Components: `ArmCpu`, `DarwinBoot`, `XnuPrelink`.

### Hardware and dependencies {#arm64e-os-inputs}

- The native XNU 12377 source build, 24A446 donor kernelcache and compatible arm64e boot firmware

### Configuration {#arm64e-os-configuration}

- The native link emits an arm64e kernel-v0 image with chained fixups. The board starts all eight enabled CPUs.

### Procedure {#arm64e-os-procedure}

- Qualify the arm64e compiler and linker, then verify the native binary and the selected strict fileset before testing the handoff.

### Development findings {#arm64e-os-findings}

- Android EL0 PACIA and AUTIA round-tripped on all eight cores. PACGA produced a consistent result on each core. The patched compiler also passed signed-null stores, loads, structure copies, and schema conversion on all eight cores.
- DarwinBoot recorded the native kernel and ADT checkpoint twice on hardware. EL1 key-register access, the root mount and arm64e userland startup still lack device evidence.
- The arm64e linker opt-in and XNU both emit the kernel-v0 subtype 0xc0000002. The strict Libm fileset and its embedded XNU were accepted by the production DarwinBoot parser.
- The Libm fileset passed the physical loader checkpoint. The controller returned to Android after 72.92 seconds and the original rescue partition passed SHA-256 readback. The test captured no XNU-side checkpoint.
- The strict Libm probe returned to ADB after 36.27 and 47.41 seconds for the 9- and 19-second XNU entry delays.
- The reset-only probes after MMU enable returned after 36.33 and 46.68 seconds. The first 19-second run took 66.17 seconds and logged an ADB daemon error. The same image was retested after starting the host daemon.
- The reset-only probes after ml\_parse\_cpu\_topology in arm\_init returned after 36.29 and 46.96 seconds. The 10-second delay controls support execution through the CPU topology parser on the minimal Libm image.
- The device returned to Android and the original rescue partition passed SHA-256 verification after each probe. The timing probes cover the boot CPU through topology parsing. Secondary CPU initialization, APFS root mount and launchd need device evidence.
- The minimal Libm image returned to ADB after 36.72 and 46.21 seconds with probes immediately after arm\_vm\_init.
- After the second PE\_init\_platform call the minimal Libm image returned to ADB after 36.69 and 46.98 seconds for the 9- and 19-second delay probes. The rebuilt storage kernel in the strict Libm image returned after 36.45 and 47.37 seconds with probes at the same C call.
- All six probe images left their DarwinBoot checkpoint on the temporary ESP. Kernel and ADT readbacks matched. Android returned and the original rescue SHA-256 was verified each time.

### Completion criteria {#arm64e-os-completion}

- Record EL1 pointer authentication on the boot CPU and each enabled secondary CPU. Record XNU handoff, the root mount, and a launchd milestone.

### Current limits {#arm64e-os-limits}

- The current test firmware has no verified backend for the selected 24A446 Image4 monitor calls.

### Next action {#arm64e-os-next_action}

- Resolve the four Image4 imports and capture EL1 pointer authentication, root mount and launchd under the resulting strict build.

### Evidence {#arm64e-os-evidence}

Collect evidence using the next action.

## Storage and root {#storage}

`planned`

### Hardware and dependencies {#storage-inputs}

- The signed OS and SystemOS APFS windows, existing linux partition, board UFS archive and scratch APFS Data seed

### Configuration {#storage-configuration}

- The native build links the UFS storage archive. The tested BH547 diagnostic root is read-only and uses an ephemeral packed Data seed.

### Procedure {#storage-procedure}

- Verify compressed root geometry and both signed windows, check the staged root devices, and compare the same block before and after an authorized reset.

### Development findings {#storage-findings}

- The OS and SystemOS APFS volume identities and SHA-256 values match the 24A446 profile.
- The raw root volumes occupy 15,630,073,856 bytes. The existing linux partition has 12,884,901,888 bytes. The difference is 2,745,171,968 bytes before alignment or metadata. Host measurements with independent 1 MiB Zstandard blocks gave 10,724,474,880 padded bytes and verified a byte-for-byte decompression of both volumes. The storage driver still needs random-access decompression for this backing layout.
- Independent 1 MiB deflate ranges now fit the signed OS and SystemOS root volumes into the existing linux partition. The complete assembled 10,914,627,584-byte image passed readback with 1,970,274,304 bytes left in the partition.
- The authenticated reader verified every 4 KiB block and both complete image hashes. Host APFS mounts exposed the original arm64e launchd and SystemOS shared caches. The launchd CDHash is present in the original IPSW static trust module.
- The source runtime links SM8750 UFS, authenticated compressed reads, the stock cache mount path, and RamBlock for a disposable 512 MiB empty APFS Data seed. A host FAT payload readback verified the original trust bundle, Data seed and ADT placeholders.

### Completion criteria {#storage-completion}

- Verify a read-only backing layout for both APFS windows. Verify post-reset block access, root mount, and Data behavior for the selected mode.

### Current limits {#storage-limits}

- The qualified native UFS physical reset and the strict-fileset root mount still need same-image hardware evidence.

### Next action {#storage-next_action}

- Verify queue restart, finalized link recovery and the complete 4 KiB comparison with the reset8 candidate.

### Evidence {#storage-evidence}

Collect evidence using the next action.

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- The xuanyuan bootloader FDT and firmware image, captured UEFI memory map, arm64e kernel Mach-O and board ADT

### Configuration {#firmware-configuration}

- The firmware requests an 8 GiB DarwinBoot window within the 13 GiB hardware DRAM handoff. The FDT describes the SM8750 PSCI and GIC resources.

### Procedure {#firmware-procedure}

- Verify the boot image format and payload build, then compare the ESP kernel and ADT, DarwinBoot checkpoint and runtime memory map in the device readback.

### Development findings {#firmware-findings}

- Six upstream DarwinBoot host test suites passed on Linux after the test shims stopped assuming alignment for intentionally unaligned pointers. The staged test firmware includes the xuanyuan Gunyah watchdog and a diagnostic checkpoint written to the temporary ESP.
- In the 9-second and 19-second source kernel probes, the ADB return times were 38.99 and 46.60 seconds. The loader checkpoint and matching kernel and ADT hashes were read back from both ESPs. Before each rescue probe the host verified the backup and stage hashes. After each probe Android returned and the backup was restored and verified as d0293243c9b2b56b802208b6ff545e7effd5f874cff42f8ff33094e6de165a6c.
- The two strict Libm probes reset 9 and 19 seconds after the boot CPU returned from cpu\_timebase\_init. ADB returned at 36.26 and 46.69 seconds. Both ESP readbacks matched the intended kernel and baseline ADT. Android and the original rescue partition were verified after both probes.
- The strict Libm probes reached the return from vm\_mem\_bootstrap in kernel\_bootstrap. ADB returned at 37.13 seconds with the 9-second reset and 46.50 seconds with the 19-second reset. Both ESP readbacks matched their intended kernel and baseline ADT. Android and the original rescue partition were verified after both probes.
- The strict Libm probes also confirmed the return from machine\_init. ADB returned after 36.22 and 46.79 seconds with the respective 9-second and 19-second probe delays.
- The corresponding post-PE\_init\_iokit probes returned to ADB after 73.03 and 72.88 seconds. The lack of a delay-dependent reset left the IOKit return unconfirmed. The kernel, ADT and restored rescue hashes matched after each probe.
- On the strict Libm/fileset probes using the same native baseline, the immediate reset before load\_context returned to Android ADB in 27.74 seconds. The immediate reset before PE\_init\_iokit did not appear in the expected interval, and ADB returned after 73.08 seconds. DarwinBoot checkpoints exist and the kernel, ADT and restored rescue hashes matched for both runs.
- The narrowest verified interval on this baseline starts at the call to load\_context and ends before entry to PE\_init\_iokit. The probe at the first idle\_thread\_create call was interrupted by a fastboot USB send timeout. It produced no XNU measurement.
- The temporary boot script now bounds the fastboot launch and recovery commands. Test-RescueProbe.ps1 provides a restore-only path which checks the original backup, device identity, partition size and staged probe hash before restoring.
- After USB debugging was restored, the interrupted probe ESP was removed and the original rescue image was read back with the expected SHA-256. The retest reached the call to idle\_thread\_create in the first bootstrap thread and returned to ADB after 27.75 seconds.
- The Libm-only probes reset before device\_service\_create and immediately before the STARTUP\_SUB\_SYSCTL call, returning to ADB after 27.11 and 26.94 seconds. The reset after STARTUP\_SUB\_SYSCTL did not fire at its 9-second delay, and ADB returned after 72.89 seconds.
- The strict Libm and original CoreCrypto closure carries eight components with zero unresolved mappings. Using that closure and the same native kernel baseline and ADT, the immediate reset before PE\_init\_iokit returned to ADB after 27.79 seconds. A 9-second reset after PE\_init\_iokit returned to ADB after 37.14 seconds. Both ESP readbacks verified the kernel and ADT, and the rescue backup was restored and hashed.
- With the strict eight-component Libm and original CoreCrypto collection, an immediate reset before trust\_cache\_runtime\_init returned to ADB after 27.77 seconds. Probes before machine\_lockdown and bsd\_init returned after 72.32 and 72.91 seconds, respectively, without the expected immediate reset.
- In this native XNU configuration trust\_cache\_runtime\_init requires a registered Image4 interface and AMFI TrustCache interface version 2 or higher. The diagnostic closure contains neither provider. The 39-component kernel still requires a compatible backend for its four Image4 TXM references. APFS mount and launchd remain unverified.
- After the final probe, Android reported boot completed and rescue readback was again d0293243c9b2b56b802208b6ff545e7effd5f874cff42f8ff33094e6de165a6c.

### Completion criteria {#firmware-completion}

- Obtain an admitted fileset and verify root mount and launchd on xuanyuan.

### Current limits {#firmware-limits}

- The normal production payload is blocked at strict XnuPrelink. Historical diagnostic firmware and payloads have their own run records.

### Next action {#firmware-next_action}

- Repeat the loader and XNU handoff checks with the exact fileset admitted by the strict prelink policy.

### Evidence {#firmware-evidence}

- `source`: [The board DTS describes the high DRAM handoff and fixed reservations for the firmware, framebuffer and Peach DMA.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/dts/xuanyuan.dts)

## ipsw-prelink {#ipsw-prelink}

`implemented`

Components: `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#ipsw-prelink-inputs}

- The decompressed 24A446 kernelcache, the matching native Mach-O, and the verified RELEASE-LTO reference

### Configuration {#ipsw-prelink-configuration}

- The standard board recipe supplies the matched fileset reference and keeps strict prelink enabled.

### Procedure {#ipsw-prelink-procedure}

- Build the board native kernel and pass it with the pinned kernelcache and reference to the strict prelink command. Record the unresolved-import report or emitted fileset SHA-256.

### Development findings {#ipsw-prelink-findings}

- The Linux RELEASE-LTO comparison built with ld64 956.6 and LLVM 24 libLTO.
- The complete profile emitted a 95,125,504-byte diagnostic collection of 39 kernel extensions and dependencies. The existing regression policy rejected it. The report lists 41 unresolved references, 364 distinct stub target addresses and 1,455 stub call sites. Its native original branch table is empty.
- The Libm and libkern subset emitted with strict mapping and zero gaps. The production DarwinBoot parser rejected the resulting mixed arm64e pointer authentication subtype tags. Its fileset header uses 0xc0000002 and its native kernel uses 0x80000002.
- The minimal closure exposed an empty retained-constants set. The layout now uses the collection bounds when no retained constants exist. All 66 XnuPrelink host tests passed.
- The runtime XNU links with zero undefined symbols, compiled UFS and RAM-backed Data paths. The released kernelcache is still pinned to 24A446.
- Before the reviewed 24A446 ABI mappings, the 39-bundle policy check reported 2 unresolved data references and 449 trap call sites. The first rejected reference was AppleARMPlatform 0xfffffe000aec7e34.
- The initial strict startup closure of 26 bundles had 205 unresolved references, including 33 in APFS.
- The original 0xfffffe000aec7e34 resolves to ml\_get\_cpu\_count at 0xfffffff007550204. The stock function reads the same CPU count used as the CPU and cluster lookup limit.
- The 24A446 matcher verifies class-specific getMetaClass returns and full pointer authentication layouts for vtables. The fixture contains 139 reviewed function anchors. The vnode\_rele and vnode\_rele\_ext anchors preserve their separate argument contracts.
- Before the IOStateReporter pass, the board regression result covers 39 bundles with 168 trap call sites, 2 unresolved data references and 0 of two required native adapter branches. Its first rejected call is com.apple.driver.AppleARMPlatform at 0xfffffe000b4fc2b4. The strict 26-bundle startup closure still has 90 unresolved references, including 5 in APFS.
- The full collection is diagnostic only. The strict startup closure did not write a kernel. APFS root mount and launchd remain pending on hardware.
- The board and strict checks can be reproduced with bash sm8750-boot/storage/check-runtime-prelink.sh RUN\_NAME in WSL. The final-abi run retains the original address pairing, policy rejection and strict report. All 70 XnuPrelink tests and seven runtime input tests passed.
- The next AppleARMPlatform blocker at 0xfffffe000b4fc2b4 is IOStateReporter::setStateByIndices\(int, int\). The matching native entry preserves the index arguments, the 0xefd4 selector and the reporter lock.
- The rebuilt VFS implementation retains the thread reference when duplicating a context with a marked thread reference. It preserves the credential checks and pairs with the existing vfs\_context\_rele behavior.
- The 39-bundle board check now records six trap call sites and one missing data reference. The regression check rejects the image for missing absolute adapter branch relocations for the IOMobileFramebufferLegacy base constructor and IOHIDDevice::handleOpen.
- The 26-bundle strict startup check has 6 unresolved references. The 20-bundle APFS dependency closure has 6 references in AppleARMPlatform and Image4, and APFS itself has zero. Both strict runs refused emission.
- The iogpu-hid-surface-reviewed reports share the exact verified native binary and pinned 24A446 donor. XnuPrelink passed 71 host tests, and seven runtime input tests passed.
- The ApplePMGR import at 0xfffffe000aec6048 now uses the native stateful ml\_set\_reset\_time. The caller uses mach\_continuous\_time minus the measured elapsed wake interval. The SM8750 kernel initializes and reads the same continuous time domain. Both scheduler rail imports are resolved.
- The strict closure still needs the AppleARMPlatform suspend path and an updated DriverKit RPC, plus four 24A446 Image4 monitor interfaces. APFS and launchd have no confirmed device milestone.
- IOGPUFamily 0xfffffe000ae72a14 is mach\_vm\_region. All examined IOGPUFamily and IOSurface call sites use the 64-bit region-info flavor. The accompanying 0xfffffe000adbb540 pairing now returns the authenticated task map from the native task layout.
- The IOHIDFamily data reference at 0xfffffe000b8b3ce8 controls conditional assertions. An observed branch checks the OSValueObject data member. The native owner and initialization of the shared flag are unresolved.
- The runtime-adapters profile builds xuanyuan GOP display and PMIC power-key drivers with the 24A446 arm64e class ABI. The archive validates 379 IOMobileFramebufferLegacy slots and 207 IOHIDDevice slots against the donor. The native XNU links with zero undefined symbols.
- The 39-bundle display-hid-adapters-assertions run passes the board regression policy. The emitted diagnostic contains 265 verified native branches to retained original code. The base constructor branch targets IOMobileGraphicsFamily at 0xfffffff00a288c74 and IOHIDDevice::handleOpen targets IOHIDFamily at 0xfffffff00a209fbc.
- The remaining IOHIDFamily data reference resolves to the native kext\_assertions\_enable variable. The original 32-bit load gates the OSValueObject.h data assertion. The final diagnostic report has no unpaired data and six trap call sites.
- The strict check of all 39 bundles refuses to write a kernel with six unresolved references. Two remain in AppleARMPlatform and four in Image4. The DarwinBoot parser accepts the diagnostic fileset layout. Hardware qualification, APFS mount and launchd remain pending.
- The late DriverKit CallPlatformFunction RPC uses the native IIG dispatcher. The 24A446 method ID, 140-byte request, 84-byte reply, object counts, field offsets and both arm64e call discriminators match the compiled interface. The receiver uses the platform-driver check and requires a registered typed handler.
- The SM8750 sleep path routes the AppleARMPlatform import to native ml\_arm\_sleep through the existing ArmCpu hook. Timer wake and PSCI CPU\_OFF and CPU\_ON support are prerequisites for installing that hook. IOPMrootDomain rejects system sleep while it is absent. The ArmCpu host tests exercise 1,038 sleep-helper cases. The full suspend and wake sequence awaits hardware verification.
- The 39-bundle platform-driverkit-sleep-final check rebinds both AppleARMPlatform entries. Both emitted GOT entries retain the original pointer authentication metadata. All 265 display and HID branches still target executable code in their retained components.
- Strict prelink now rejects four references, all from Image4. The original 0xfffffe000b2a1694, 0xfffffe000b2a170c, 0xfffffe000b2a1778 and 0xfffffe000b2a1798 enter the 24A446 TXM interface with selectors 0x34 through 0x37. The current target kernel has no compatible monitor backend. No strict fileset was produced and APFS mount and launchd are unverified on hardware.
- The independent image4-backend-audit strictly retested the same 39 components and verified the same four Image4 references. No strict image was produced. The j820ap 24A446 BuildManifest identifies separate signed SPTM and TXM assets. The SM8750 Android device exposes Gunyah and QTEE device nodes. No compatible Image4 monitor service was found in the selected firmware or linked native kernel.
- The native kernel exports kernel\_image4\_monitor\_trap and xnu\_image4\_monitor\_trap. Its no-monitor implementation cannot execute the four original TXM operations. The full boot still requires a compatible implementation of that monitor interface.
- The Apple CDN metadata for the j181ap iPad12,1 24A446 restore lists both SPTM and TXM. The TXM asset exactly matches the user-supplied j820ap IPSW at SHA-256 b81fb0c2db25d77055639bfdf8d1dc4610f31cde914f77d873e757c7405c65ff. The reference comparison did not change the xuanyuan prelink inputs.
- The xuanyuan board configuration now uses strict fileset emission through the normal build prelink command with the same RELEASE-LTO reference. It rejects the 39-component collection with exactly four Image4 targets and writes no candidate.
- The 24A446 donor identifies the four targets as authenticated chained fixups in com.apple.security.Image4 \_\_DATA\_CONST,\_\_auth\_got. Each also occurs in the sheng experimental prelink regression baseline. The stripped donor offsets alone do not establish an available SM8750 monitor implementation.
- The formerly staged allow-missing image and its report were archived together under kernel/diagnostic/image4-allow-missing after verifying the image SHA-256. The default payload command with the existing Data seed now reports the missing strict kernel.

### Completion criteria {#ipsw-prelink-completion}

- Pass the strict 24A446 regression policy and qualify the arm64e kernel ABI before testing the emitted fileset on hardware.

### Current limits {#ipsw-prelink-limits}

- The current RELEASE-LTO reference builds with the board storage and CPU changes. Strict prelink reports four unresolved Image4 references and emits no loadable fileset.

### Next action {#ipsw-prelink-next_action}

- Identify a compatible implementation for the remaining Image4 monitor ABI and rerun strict prelink against the same source and kernelcache identities.

### Evidence {#ipsw-prelink-evidence}

- `source`: [The diagnostic call sites use the platform kprintf declaration and compile with RELEASE string suppression.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/patches/xnu-12377/xuanyuan-boot-log-release-kprintf.patch)

## Image assembly {#packaging}

`implemented`

Components: `DarwinBoot`, `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- The iPadOS 27.0.1 24A446 restore and the arm64e XNU 12377 release reference
- The xuanyuan bootloader FDT and hardware DTB, compiled board ADT, trust cache, and Data seed

### Configuration {#packaging-configuration}

- The board declares an 8 GiB loader allocation and iPad17,2 J818AP runtime ADT identity.
- The release comparison uses an LTO reference. The native link includes the board storage archive.

### Procedure {#packaging-procedure}

- Resolve the board configuration and check the native kernel and strict prelink output before building the normal payload.
- For each authorized diagnostic run, check the staged image and the kernel, ADT, and boot arguments in the actual ESP readback.

### Development findings {#packaging-findings}

- The temporary test format uses an Android v4 boot image for the firmware and an ESP for the selected kernel and sidecars.
- The amp6 and reset8 ESPs pass host checks for their kernel, ADT, firmware and probe selection.

### Completion criteria {#packaging-completion}

- The strict prelinked fileset emits successfully, the normal payload has all required sidecars, and the bootloader accepts the exact packaged image on hardware.

### Current limits {#packaging-limits}

- Strict prelink has four unresolved Image4 references. The diagnostic ESPs have separate device acceptance requirements.

### Next action {#packaging-next_action}

- Obtain compatible Image4 monitor interfaces for the strict 24A446 build and verify the resulting fileset and payload on xuanyuan.

### Evidence {#packaging-evidence}

- `source`: [The board declares the DTS source, loader memory size, ADT identity, ordered archives and RELEASE-LTO prelink reference.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/board.toml)

## Diagnostics {#diagnostics}

`implemented`

Components: `ArmCpu`, `DarwinBoot`.

### Hardware and dependencies {#diagnostics-inputs}

- The temporary ESP readback, the existing 32 MiB linux diagnostic region and the captured Android rescue restoration hash

### Configuration {#diagnostics-configuration}

- The post-OS patch sequence uses the platform kprintf declaration. The Edge patch records the enabled processor sets after initialization.
- Diagnostic builds reserve one 4 KiB slot for the UFS reset phase and use XYLOG for per-core samples and Wi-Fi readbacks.

### Procedure {#diagnostics-procedure}

- Capture the pre-boot XYLOG header and the previous UFS reset slot when the build advertises one.
- After Android returns, confirm the rescue SHA-256, compare the captured ESP identity, and verify fresh raw diagnostic evidence for the run.

### Development findings {#diagnostics-findings}

- UFS reset7 wrote a fresh phase 7 checkpoint before the regular XYLOG header advanced. The validator recovers the checkpoint from the raw slot and preserves the failed whole-platform result.
- Wi-Fi reset7 retained a PARF readback with flush mode set and drain complete, which localized the link recovery stop.
- BH547 dma-ufs-guard6 captured both hardware guard reads and a fresh phase 2 UFS reset record. BH547 dma-wifi-reset12 preserved PARF flush, GCC reset readbacks and a recovered root-port link before the endpoint validation stopped the rebind.
- Legacy work-bh547/ and docs/milestones/ artifacts from 9bcd481 were reorganized into the official UniXNU package/, scripts/bh547/, and reports/ layout.

### Completion criteria {#diagnostics-completion}

- The checked records bind observed milestones, image identity, device result, and rescue restoration to the same run.

### Current limits {#diagnostics-limits}

- The full XYLOG and persistent panic record may remain unchanged after an early reset. The raw checkpoint then establishes only the last UFS phase observed.

### Next action {#diagnostics-next_action}

- Capture post-reset Wi-Fi control initialization and air scan, then verify fault reporting and recovery in the Wi-Fi guard-page run.

### Evidence {#diagnostics-evidence}

- `source`: [The XNU patch publishes the E and P processor set counts after both sets are initialized.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/patches/xnu-12377/xuanyuan-cpu-amp.patch)

## Display {#display}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#display-inputs}

- Xiaomi 15 Ultra GOP splash reservation 0xfc800000+0x2b00000 in dts/xuanyuan.dts
- 24A446 IOMobileFramebufferLegacy and XuanyuanBacklight27 adapter sources

### Configuration {#display-configuration}

- DarwinBoot preserves the linear framebuffer reservation at 0xfc800000 \(43 MiB\) and exports J818AP display artwork properties \(2420 subtype, 2x scale, thin-bezel\).
- Runtime display and backlight adapters implement Control Center brightness control on top of the active framebuffer.

### Procedure {#display-procedure}

- Build the 24A446 display adapter archive and stage the pageflip and backlight overlays.
- Boot the bh-547-ipad11-wifi-web66 image, open Control Center after Safari page verification, drive brightness 38 -&gt; 4094 -&gt; 53/49, and capture readback verification.

### Development findings {#display-findings}

- On bh-547-ipad11-wifi-web66 \(bing74, bing76, bing77\), display output and SpringBoard/Safari rendering remained active through round=180 without panic or trap.
- Late Control Center backlight transitions verified on hardware in bing76 \(38-&gt;4094-&gt;53\) and bing77 \(38-&gt;4094-&gt;49\) with err=0, read=1, verified=True.

### Completion criteria {#display-completion}

- Linear GOP scanout and late backlight brightness control function end-to-end through SpringBoard and Safari playback.

### Current limits {#display-limits}

- Relies on bootloader-initialized linear framebuffer scanout; dynamic display mode switching is not implemented.

### Next action {#display-next_action}

- Co-verify first-frame lock screen backlight and battery telemetry in the same boot window.

### Evidence {#display-evidence}

- `source`: [Implements the 24A446 IOMobileFramebufferLegacy adapter and xuanyuan GOP display probe.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/package/24a446-adapters/LegacyDisplayProbe.cpp)
- `source`: [Hardware bing77 capture showing active display scanout rendering Safari on https://cn.bing.com/.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/reports/bh547-wifi-safari/ui-verify-bing-page.png)

## GPU {#gpu}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#gpu-inputs}

- SM8750 Adreno 830 GPU hardware resources and late GPU/IOGPU adapter probes
- 24A446 IOGPUFamily and IOSurface mach\_vm\_region adapter bindings

### Configuration {#gpu-configuration}

- Adreno uses its dedicated GPU SMMU domain alongside APPS SMMU banks 81 \(UFS\) and 82 \(Peach PCIe\).
- Late Adreno initialization and presentation fence telemetry are integrated into the bh547 build flow.

### Procedure {#gpu-procedure}

- Build the Adreno 830 runtime addon and GPU addon patches and prelink against the 24A446 IOGPUFamily donor.
- Verify GPU presentation fence completion and clean UI composition across SpringBoard, Settings, and Safari on hardware.

### Development findings {#gpu-findings}

- platform-amp8-gpu3 and subsequent bh-547-ipad11-wifi-web66 builds completed GPU initialization and UI composition across SpringBoard, Settings, and Safari with zero GPU faults or traps.
- bing74, bing76, and bing77 rendered https://cn.bing.com/ in MobileSafari through round=180 with panicp=0 and trapp=0.

### Completion criteria {#gpu-completion}

- Adreno GPU initialization and presentation fences sustain SpringBoard and interactive Safari rendering across full 180-round runs.

### Current limits {#gpu-limits}

- Diagnostic late-load integration remains bound to the bh547 verification harness and 24A446 IOGPUFamily ABI.

### Next action {#gpu-next_action}

- Keep GPU presentation stability regression checks active while bringing up next-stage media/audio subsystems.

### Evidence {#gpu-evidence}

- `source`: [Captures SM8750 Adreno 830 presentation fence completion telemetry.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/package/bh547/a830-present-fence.inc)
- `source`: [Builds and stages the Adreno 830 runtime addon and fence checks for xuanyuan 24A446.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/scripts/bh547/build-adreno830-late2-fast.py)

## Input {#input}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#input-inputs}

- Synaptics S3910 touchscreen interrupt/edge event stream and PMIC power/volume button definitions in board.toml \[adt.buttons\]
- 24A446 IOHIDDevice ABI contract and virtual USB test keyboard lifecycle hooks

### Configuration {#input-configuration}

- S3910 edge touch events drive Settings, Wi-Fi modal sheets, and Safari address bar interaction.
- xuanyuan\_ui\_test\_keyboard\_close\(\) tears down the virtual USB test HID device 50 ms after bing-navigation=1 to prevent iPadOS floating input bar constraint aborts.

### Procedure {#input-procedure}

- Build XuanyuanButtonHid against OriginalHidDeviceABI.h and inject S3910/HID replay scripts into bh-547-ipad11-wifi-web66.
- Verify XPOWERHID OPEN during WPA2 passphrase entry followed by XPOWERHID CLOSE \(personality-removed=1 terminate=1\) before Safari focus stabilizes.

### Development findings {#input-findings}

- Clean removal of the virtual test keyboard via xuanyuan\_ui\_test\_keyboard\_close\(\) resolved the MobileSafari TUIInputAssistantHostView NSLayoutAnchor SIGABRT crash on URL submission.
- bing74, bing76, and bing77 passed Wi-Fi UI selection, password entry, and Safari navigation cleanly; cold-boot occasional XPOWERHID BIND bound=0 timeout \(observed in bing75\) is tracked for waitForBinding\(\) retry hardening.

### Completion criteria {#input-completion}

- Physical buttons, S3910 touch replay, and clean HID test-keyboard attach/detach operate without UIKit constraint crashes.

### Current limits {#input-limits}

- Cold-boot XPOWERHID waitForBinding\(\) occasionally misses its initial attach window without retries \(seen in bing75\).

### Next action {#input-next_action}

- Add bounded waitForBinding\(\) retries in scripts/bh547/history/stage-wifi-web-test.py.

### Evidence {#input-evidence}

- `source`: [Implements the 24A446 IOHIDDevice button and input adapter for xuanyuan.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/package/24a446-adapters/XuanyuanButtonHid.cpp)
- `source`: [Exports xuanyuan\_ui\_test\_keyboard\_close\(\) and orchestrates repeatable UI input automation.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/scripts/bh547/history/stage-wifi-web-test.py)

## Network {#network}

`implemented`

Components: `ArmDTPlatform`, `DarwinBoot`.

### Hardware and dependencies {#network-inputs}

- Qualcomm Peach PCIe Wi-Fi controller \(17cb:110e, ADT compatible qcom,wcn7880\) with reserved DMA arena 0xe3800000+0x08000000 and SMMU bank 82 \(streams 0x1400/0x1401\)
- Qualcomm Ganges UART Bluetooth controller \(ADT compatible xiaomi,xuanyuan-bluetooth, 3.2 Mbps\) and proprietary vendor firmware listed in proprietary-files.txt

### Configuration {#network-configuration}

- Ath12kWifi configures .supports\_shadow\_regs = false for R2 direct doorbell writes, CNSS QMI feature flags, MRRS=512B preservation, stack-allocated WifiRasDes telemetry, and defensive null-check guards across all four dp\_rx completion paths.
- UART Bluetooth loads BTFW.GANGES.2.0.0-00355-PATCHZ-2\_DEF and enables LE\_SCAN alongside Peach 2.4+5 GHz Wi-Fi.

### Procedure {#network-procedure}

- Stage bh-547-ipad11-wifi-web66 via scripts/bh547/01-rebuild-wifi-s2b.sh and stage-peach-station-rx.py, verify stock rescue partition SHA-256 on host, and boot transiently.
- Automate Settings Wi-Fi toggle, 2.4+5 GHz scan, 802.11ax WPA2 association, DHCPv4 DORA, DNS resolution, and Safari navigation to https://cn.bing.com/, then restore Android and verify rescue SHA-256.

### Development findings {#network-findings}

- bh-547-ipad11-wifi-web66 achieved 2/2 consecutive passes \(bing76, bing77\) following initial pass bing74 with zero TCL0, CE4, GXI, or WLAON stalls and RC\_RAS err=0/0/0 through +211s.
- bing76 recorded en0 rx=18280 tx=5419 \(reo0=585\); bing77 recorded en0 rx=19335 tx=6328 \(reo0=561\), with WIFI\_WEB path-ready=1 ready=1 primary=1 router=1 dns=2, getaddrinfo=0, bing-navigation=1, and full Safari visual rendering of https://cn.bing.com/.
- Ganges Bluetooth loaded BTFW.GANGES.2.0.0-00355-PATCHZ-2\_DEF, reported LE\_SCAN rc=0, and populated Bluetooth Settings scan results \(MAC DE:29:A4:28:EF:E2; Wi-Fi MAC A4:FF:9F:1E:99:C8\).

### Completion criteria {#network-completion}

- Consecutive 2/2 hardware verification of Wi-Fi dual-band scan, WPA2 association, DHCP/DNS/HTTPS Safari page load, Bluetooth scan, and clean rescue restoration.

### Current limits {#network-limits}

- Requires out-of-tree Peach and Ganges vendor firmware listed in proprietary-files.txt.
- Temporary Wi-Fi test credentials are supplied externally at staging time and never committed to git.

### Next action {#network-next_action}

- Keep bh-547-ipad11-wifi-web66 \(bing76/bing77\) as the clean baseline while diagnosing intermittent early boot heap modification \(XYPAN001\) seen in isolated runs.

### Evidence {#network-evidence}

- `source`: [Applies Peach R2 doorbell, QMI flag, CBC skip, and four-path RX null-safety fixes for xuanyuan.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/scripts/bh547/patch_ath12k_peach.py)
- `source`: [Full engineering handoff and hardware verification log for bing74, bing76, and bing77.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/reports/HANDOFF-BH547.md)
- `source`: [Hardware bing77 capture showing connected Wi-Fi and dual-band network discovery.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/reports/bh547-wifi-safari/ui-verify-wifi-connected.png)
- `source`: [Hardware bing77 capture showing Ganges Bluetooth active and scanning nearby devices.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/reports/bh547-wifi-safari/ui-verify-bluetooth-settings.png)

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Xiaomi 15 Ultra SM8750 LPASS/SoundWire topology from stock runtime FDT

### Configuration {#audio-configuration}

- No audio driver or ADT sound nodes are enabled yet; audio bring-up starts after the bh547 connectivity milestone.

### Procedure {#audio-procedure}

- Extract SM8750 LPASS/codec bindings from stock Android device tree and evaluate shared UniXNU audio components.

### Development findings {#audio-findings}

- Deferred during bh547 so Peach Wi-Fi, Ganges Bluetooth, and Safari networking could converge cleanly.

### Completion criteria {#audio-completion}

- Audio device nodes, codec routing, and speaker/earpiece output verified on xuanyuan hardware.

### Current limits {#audio-limits}

- Audio hardware is uninitialized in bh-547-ipad11-wifi-web66.

### Next action {#audio-next_action}

- Open a feat/bh548-audio branch from main after pushing the bh547 milestone.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`implemented`

Components: `ArmCpu`, `DarwinBoot`.

### Hardware and dependencies {#power-inputs}

- SM8750 PMIC PON register interface and PSCI/ArmCpu sleep-timer hooks
- Stock rescue partition backup flow \(boot\_a / vendor\_boot\_a SHA-256 verification\)

### Configuration {#power-configuration}

- XuanyuanPmicPon adapts power-on/reset handling for 24A446 alongside native ml\_set\_reset\_time and optional platform sleep hooks.
- Temporary boot scripts bound fastboot execution and automatically restore and verify rescue SHA-256 d0293243c9b2b56b802208b6ff545e7effd5f874cff42f8ff33094e6de165a6c.

### Procedure {#power-procedure}

- Build XuanyuanPmicPon with the 24A446 adapters and run bounded 180-round transient tests via scripts/bh547/Test-TemporaryBoot.ps1.
- Verify automatic watchdog/power-cycle return to Android ADB and full rescue SHA-256 readback.

### Development findings {#power-findings}

- Every bh547 validation run including bing74, bing76, and bing77 returned cleanly to Android ADB d4b6c0e7 and verified rescue partition SHA-256 d0293243c9b2b56b802208b6ff545e7effd5f874cff42f8ff33094e6de165a6c.

### Completion criteria {#power-completion}

- Deterministic PMIC reset/recovery and bounded transient boot verification hold without leaving persistent changes on Android partitions.

### Current limits {#power-limits}

- Full deep system sleep/wake cycle requires completing PSCI suspend validation on hardware.

### Next action {#power-next_action}

- Capture first-frame lock-screen battery telemetry and test controlled system suspend/wake transitions.

### Evidence {#power-evidence}

- `source`: [Implements PMIC power-on and reset adapter bindings for xuanyuan on 24A446.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/package/24a446-adapters/XuanyuanPmicPon.cpp)
- `source`: [Routes the 24A446 ApplePMGR reset-time import to native ml\_set\_reset\_time.](https://github.com/Chiron525/UniXNU-xuanyuan/blob/32e43d67b257557e911f0d44dedca7e00c410b25/patches/xnu-12377/xuanyuan-pmgr-reset-time.patch)

</div>
