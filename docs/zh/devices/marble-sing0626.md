# Redmi Note 12 Turbo \(sing0626\)

[sing0626/UniXNU-marble-ios18](https://github.com/sing0626/UniXNU-marble-ios18)

<div v-pre>

Experimental iOS 18.7.11 \(22H384\) fork for POCO F5 / Redmi Note 12 Turbo. Core Marble board port, UEFI/XNU bring-up, UFS, display, input, Adreno 725/NativeMetal, base Wi-Fi/BT, AudioReach/haptics, power, and RootStage USB come from upstream FoXLinne/UniXNU\_marble and FoXLinne/NativeMetal. Fork additions \(sing0626\) cover Phase 1/2 cellular \(dual-SIM 5G NSA data and VoLTE two-way call audio/routing/mute\), 5 GHz Wi-Fi \(NTM\_TW220 BDF, DFS, 6 GHz scan skip\), Bluetooth radio/power-off fixes, phase2m\_storage 64 GiB Data reporting restore, 20:9 scanout modes, NativeMetal render-fix backport patches, AppSync 22H384 \(MarbleInstaller v1.2\), and rootless Procursus \(/var/jb\) + Sileo 2.5.1. SIM 1 voice calls, SMS, incoming quick-answer race \(mvSent\), marble-aptd cold-boot auto-start, long-run 5 GHz/Phase 2 sleep soak, and clean-build verification remain pending.

源记录: [porting.toml](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/porting.toml), `bea341dfc5bfca6016ecaec7806620d7f1e4049f`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `implemented` |
| [固件与启动](#firmware) | `implemented` |
| [CPU 与中断](#cpu) | `implemented` |
| [内存与 DMA](#memory) | `implemented` |
| [存储与根卷](#storage) | `implemented` |
| [显示](#display) | `implemented` |
| [输入](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [网络](#network) | `implemented` |
| [cellular](#cellular) | `implemented` |
| [音频](#audio) | `implemented` |
| [电源](#power) | `implemented` |
| [镜像组装](#packaging) | `implemented` |
| [诊断](#diagnostics) | `implemented` |

## 配置 {#configuration}

`implemented`

组件: `ArmDTPlatform`, `SoftwareAES`, `AppleKeyStoreState`.

### 硬件与依赖 {#configuration-inputs}

- SM7475 board, iOS 18.7.11 \(22H384\), pinned upstream inputs

### 配置 {#configuration-configuration}

- board.os\_profile, feeds.toml, the iOS 18 defconfig and ordered XNU patch series

### 操作步骤 {#configuration-procedure}

- Review selected components and pinned inputs before attempting a build.

### 开发经验 {#configuration-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides the iOS 18.7.11 \(22H384\) board.toml schema v2 configuration, feeds, defconfig, and ordered XNU patch series.

### 完成条件 {#configuration-completion}

- A clean source checkout resolves every required input and produces a reproducible build.

### 当前范围 {#configuration-limits}

- No clean build from a fresh checkout was run for this record.

### 下一步 {#configuration-next_action}

- Record the exact resolved revisions and verify a clean build.

### 证据 {#configuration-evidence}

- `source`: [Board configuration and component selections inherited from FoXLinne/UniXNU\_marble.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/board.toml)

## 固件与启动 {#firmware}

`implemented`

组件: `DarwinBoot`.

### 硬件与依赖 {#firmware-inputs}

- Marble UEFI, DarwinBoot and a local matching payload

### 配置 {#firmware-configuration}

- board.toml firmware.dsc, firmware.fd and payload.loader

### 操作步骤 {#firmware-procedure}

- Check the firmware and system image identities before correlating prior boot results.

### 开发经验 {#firmware-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides the Marble UEFI firmware package, DarwinBoot integration, and payload loader.
- Local fork test \(sing0626\): local candidates v83 through phase2p\_sileo cold-booted from boot\_a into iOS 18.7.11 userspace.

### 完成条件 {#firmware-completion}

- Record repeatable boot and a matching firmware and payload handoff.

### 当前范围 {#firmware-limits}

- Local candidates v83 through phase2p\_sileo are not published firmware releases or clean builds of this exact source commit.

### 下一步 {#firmware-next_action}

- Pin the tested firmware and payload revisions before a new boot test.

### 证据 {#firmware-evidence}

- `source`: [Firmware loader configuration and source layout from FoXLinne/UniXNU\_marble; not a published firmware release.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/board.toml)

## CPU 与中断 {#cpu}

`implemented`

组件: `ArmCpu`.

### 硬件与依赖 {#cpu-inputs}

- SM7475 CPU topology, PSCI, GIC and platform timer

### 配置 {#cpu-configuration}

- MarbleCpu implementation and board DTS

### 操作步骤 {#cpu-procedure}

- Compare declared topology and interrupt paths against measured bring-up evidence.

### 开发经验 {#cpu-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): implements board-specific SM7475 CPU bring-up and idle integration in MarbleCpu.cpp, MarbleCpuSleep.c, and dts/marble.dts.

### 完成条件 {#cpu-completion}

- Verify CPU entry, timer interrupts, IPIs and idle transitions for the enabled cores.

### 当前范围 {#cpu-limits}

- No fresh timer, IPI or core-coverage measurements accompany this record.

### 下一步 {#cpu-next_action}

- Record CPU affinity and timer/IPI results from a pinned candidate.

### 证据 {#cpu-evidence}

- `source`: [Board CPU integration source from FoXLinne/UniXNU\_marble; not a fresh timer/IPI measurement.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/package/MarbleCpu.cpp)

## 内存与 DMA {#memory}

`implemented`

组件: `ArmSmmu4K`.

### 硬件与依赖 {#memory-inputs}

- DRAM handoff, reservations and DMA-capable device buffers

### 配置 {#memory-configuration}

- Board DTS, payload.dram\_size and Apps SMMU integration

### 操作步骤 {#memory-procedure}

- Review declared intervals against the actual firmware handoff and chip variant.

### 开发经验 {#memory-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides Apps SMMU integration and board DTS memory configuration.

### 完成条件 {#memory-completion}

- Validate reserved ranges and DMA mappings without overlaps on the tested device.

### 当前范围 {#memory-limits}

- The configured DRAM profile is not an inventory of all retail variants; no new DRAM map, coherency or DMA validation was run.

### 下一步 {#memory-next_action}

- Compare the selected variant's map and tested device mappings.

### 证据 {#memory-evidence}

- `source`: [Apps SMMU integration source from FoXLinne/UniXNU\_marble; not a retail-variant memory validation.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/package/MarbleAppsSmmu.c)

## 存储与根卷 {#storage}

`implemented`

组件: `RamBlock`.

### 硬件与依赖 {#storage-inputs}

- UFS host, root image and persistent Data kept separate

### 配置 {#storage-configuration}

- Marble UFS and root-disk implementations with marble-storage-capacity.patch and Data-first disk ordering \(disk0/disk1s1\)

### 操作步骤 {#storage-procedure}

- Compare root-mount and Data capacity results against the boot record for the exact candidate.

### 开发经验 {#storage-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides MarbleUfs.cpp, MarbleRootDisk.cpp, and the base 240 GiB Data layout.
- Fork addition \(sing0626\): phase2m\_storage and phase2p\_sileo restored marble-storage-capacity.patch, \_marble\_storage\_capacity, and Data-first disk ordering \(disk0/disk1s1\); df -h reports 64Gi on / and /private/var, and iOS Settings displays positive storage \(5.04 GB of 69 GB used\).

### 完成条件 {#storage-completion}

- Demonstrate repeatable root mounts and confirm preservation of existing partitions and Data.

### 当前范围 {#storage-limits}

- Partition migration and repeated multi-day cold-boot soak are not claimed.

### 下一步 {#storage-next_action}

- Collect repeated cold-boot and Data-integrity results on a pinned test image.

### 证据 {#storage-evidence}

- `source`: [Upstream UFS driver source; sanitized phase2m\_storage/phase2p\_sileo fork observations are summarized in README.md.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/package/MarbleUfs.cpp)

## 显示 {#display}

`implemented`

组件: `GopFramebuffer`.

### 硬件与依赖 {#display-inputs}

- Firmware framebuffer and Marble display/backlight path

### 配置 {#display-configuration}

- Initial GOP framebuffer and board display driver with 20:9 direct-scale modes

### 操作步骤 {#display-procedure}

- Compare the firmware handoff with userspace presentation records.

### 开发经验 {#display-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides MarbleDisplay.cpp, MarbleBacklight.cpp, MarbleScanout.cpp, and base 1080x2400 Lock/Home Screen presentation.
- Fork addition \(sing0626\): MarbleScanout.cpp adds 20:9 direct-scale modes \(1125x2500, 960x2133\); local Round 6 displayed Lock/Home Screen, browser TestUFO reported 120 Hz, and run12 passed a 6.5-hour overnight wake check.

### 完成条件 {#display-completion}

- Verify geometry, brightness, presentation and resume without corruption.

### 当前范围 {#display-limits}

- The TestUFO reading is browser-reported, not an independent panel measurement or proof of sustained 120 Hz. Full brightness range remains unverified.

### 下一步 {#display-next_action}

- Measure independent frame pacing and full brightness range on a pinned image.

### 证据 {#display-evidence}

- `source`: [Upstream display driver source; sanitized fork observations are summarized in README.md.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/package/MarbleDisplay.cpp)

## 输入 {#input}

`implemented`

组件: `QcomGeniSpi`.

### 硬件与依赖 {#input-inputs}

- Touch controller, board input bus and physical buttons

### 配置 {#input-configuration}

- Marble input drivers, QcomGeniSpi component selection, and dictation throttling in MarblePhoneUI.m \(dfbf2c95\)

### 操作步骤 {#input-procedure}

- Review source and retain separate evidence for touch, keys and recovery input.

### 开发经验 {#input-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides MarbleTouch.cpp, MarbleButtons.cpp, and MarbleHid18.cpp input drivers.
- Fork addition \(sing0626\): adds dictation availability throttling in MarblePhoneUI.m \(dfbf2c95\); local tests verified Control Center taps and keyboard input.

### 完成条件 {#input-completion}

- Verify coordinates, gestures and keys in iOS, including after resume.

### 当前范围 {#input-limits}

- Full gesture and hardware-button coverage is not documented.

### 下一步 {#input-next_action}

- Record physical multi-touch gesture and hardware-button behavior on a pinned candidate.

### 证据 {#input-evidence}

- `source`: [Upstream touch input driver source; sanitized fork observations are summarized in README.md.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/package/MarbleTouch.cpp)

## GPU {#gpu}

`implemented`

### 硬件与依赖 {#gpu-inputs}

- Adreno 725 and matching GMU, kernel and graphics frontend

### 配置 {#gpu-configuration}

- Marble Adreno/GMU source, optional overlay ENOENT fallback in MarbleMetal.c, and NativeMetal render-fix patches

### 操作步骤 {#gpu-procedure}

- Match exact kernel/frontend revisions before comparing frame and fence results.

### 开发经验 {#gpu-findings}

- Upstream \(FoXLinne/UniXNU\_marble &amp; FoXLinne/NativeMetal\): provides Adreno 725/GMU integration and the companion NativeMetal frontend.
- Fork addition \(sing0626\): archives three NativeMetal render-fix backport patches \(IOSurface presentation/program identity, indirect texture heaps, scheme-less metallib paths\) under patches/nativemetal/ and adds optional overlay ENOENT fallback in MarbleMetal.c; Lock Screen, Home Screen, Safari, and UI apps render on-device.

### 完成条件 {#gpu-completion}

- Verify sustained frames and fences without GPU faults on a pinned build.

### 当前范围 {#gpu-limits}

- Sustained gaming and long-run rendering benchmarks remain unverified on a clean build of this fork.

### 下一步 {#gpu-next_action}

- Link reproducible rendering and stability results to matching revisions.

### 证据 {#gpu-evidence}

- `source`: [Upstream GPU driver source; fork render-fix patches are documented under patches/nativemetal/README.md.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/package/MarbleGpu.cpp)

## 网络 {#network}

`implemented`

### 硬件与依赖 {#network-inputs}

- Wi-Fi and Bluetooth hardware, compatible firmware and OS interfaces

### 配置 {#network-configuration}

- Ath12kWifi feed with NTM\_TW220 BDF, dynamic 2.4/5 GHz + DFS 52-144 channel list, 6 GHz wildcard scan skip, org.unixnu.marblediag disabled, and MarbleBluetoothRadio power-off fixes \(dfbf2c95\)

### 操作步骤 {#network-procedure}

- Check Wi-Fi and Bluetooth results separately from cellular registration.

### 开发经验 {#network-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides the Ath12kWifi feed integration and base MarbleBluetooth.cpp driver.
- Fork addition \(sing0626\): switched to NTM\_TW220 BDF for 5 GHz Wi-Fi \(run13/phase2: 55-61 APs across 12-13 channels including DFS, -39 to -41 dBm max\), skips 6 GHz wildcard scans, uses dynamic 2.4/5 GHz + DFS 52-144 channels, disables org.unixnu.marblediag, provides Wi-Fi-only public-key SSH, and adds MarbleBluetoothRadio IOService publication and non-blocking power-off \(dfbf2c95\).

### 完成条件 {#network-completion}

- Verify association, packet transfer, reconnect and Bluetooth behavior on the same build.

### 当前范围 {#network-limits}

- Sustained 5 GHz throughput/stability soak remains pending; NTM\_TW220 reads \~17 dB lower than orig18 on 2.4 GHz \(-27 to -28 dBm nearby\). Stock Android bd\_m16tgfgl.elf triggers MHI\_CB\_EE\_RDDM on LITE amss.bin. Bluetooth pairing, audio, accessories, and AirDrop are not verified.

### 下一步 {#network-next_action}

- Run a sustained 5 GHz soak and investigate Bluetooth pairing and accessory compatibility.

### 证据 {#network-evidence}

- `source`: [Sanitized summary of local run13/phase2 Wi-Fi and Bluetooth observations; not a public reproduction artifact.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/README.md)

## cellular {#cellular}

`implemented`

### 硬件与依赖 {#cellular-inputs}

- Modem firmware, EFS/NV preservation, QRTR/QMI and compatible iOS telephony integration

### 配置 {#cellular-configuration}

- Upstream Marble QRTR base plus fork Phase 1 Fixes A-H and Phase 2 VoLTE voice/IMS stack on phase2l\_mute\_fix

### 操作步骤 {#cellular-procedure}

- Validate SIM registration, carrier display, IPv4 cellular data, IMS PDNs, and VoLTE voice routing separately.

### 开发经验 {#cellular-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides base MarbleQrtr.c and modem service plumbing.
- Fork addition \(sing0626\): Phase 1 Fixes A-H and Phase 2 VoLTE stack on run12 through phase2l\_mute\_fix registered both physical USIMs on LTE/5G NSA \(-90 dBm\), passed live 5G browsing with Wi-Fi off, cold-booted dual IMS PDNs \(reg=2, ready=1, mtu=1500\), MarbleCodecDevice \(IOAudio2Device 22H384 197/197 vtable match, ioa2=6\), all 4 voice power rails, LPASS, Forte DSP \(MVOICE01 packs\), dual-speaker speakerphone \(0x0029\), Receiver HAL endpoint \(prec\) with MarbleUiPolicy.c offline stubs gated behind marble-modem \!= 1, Earpiece/Speaker switching \(34/34, err=0\), and repeated Mic Mute/Unmute via AVSystemController\_UplinkMuteAttribute + \!link\[23\] post-settle HPF gating \(3 rounds, mSw=6\).

### 完成条件 {#cellular-completion}

- Verify SIM 1 calls, dual-SIM DDS switching, SMS, incoming quick-answer race, Bluetooth HFP/SCO, and overnight Phase 2 sleep soak.

### 当前范围 {#cellular-limits}

- SIM 1 voice call and dual-SIM DDS switching, real SMS send/receive, incoming quick-answer race \(mvSent\), Bluetooth HFP/SCO, clean debug-ring removal \(500 ms hal\_final cleanup hung MobilePhone during A/B testing\), and Phase 2 overnight sleep soak remain pending.

### 下一步 {#cellular-next_action}

- Test SIM 1 voice calls and SMS, resolve the incoming quick-answer race \(mvSent\), and run a Phase 2 overnight soak.

### 证据 {#cellular-evidence}

- `source`: [Sanitized summary of local run12-phase2l\_mute\_fix cellular and VoLTE observations; not a public reproduction artifact.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/README.md)

## 音频 {#audio}

`implemented`

### 硬件与依赖 {#audio-inputs}

- ADSP, audio routes, speaker and haptic hardware

### 配置 {#audio-configuration}

- Upstream MarbleAudio/MarbleAdsp/MarbleHaptics plus fork Phase 2 VoLTE route/codec integration \(AW88263 0x34+0x35, GPIO 52 = 0, Receiver HAL endpoint prec\)

### 操作步骤 {#audio-procedure}

- Treat media speaker volume, VoLTE call routing, lock-screen playback, and haptics as separate checks.

### 开发经验 {#audio-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides MarbleAudio.cpp, MarbleAdsp.cpp, MarbleHaptics.cpp, and base dual-speaker playback \(low media volume reported\).
- Fork addition \(sing0626\): on phase2l\_mute\_fix, live VoLTE testing verified loud echo-free dual-speaker speakerphone \(0x0029, AW88263 0x34+0x35, GPIO 52 = 0\), Receiver HAL endpoint \(prec\), Earpiece/Speaker switching \(34/34, err=0\), and repeated Mic Mute/Unmute with \!link\[23\] post-settle HPF gating.

### 完成条件 {#audio-completion}

- Verify media volume tuning, stable playback, recording, and haptics through lock and resume.

### 当前范围 {#audio-limits}

- Media volume remains low; playback after locking and physical haptics are not verified.

### 下一步 {#audio-next_action}

- Tune media speaker gain and run separate lock-screen playback, capture, and haptic acceptance checks.

### 证据 {#audio-evidence}

- `source`: [Upstream audio driver source; sanitized fork phase2l\_mute\_fix VoLTE audio observations are summarized in README.md.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/package/MarbleAudio.cpp)

## 电源 {#power}

`implemented`

### 硬件与依赖 {#power-inputs}

- Battery, charging, clocks and board power states

### 配置 {#power-configuration}

- Marble battery, charging and power manager source

### 操作步骤 {#power-procedure}

- Record battery readings and transition behavior using a matched test image.

### 开发经验 {#power-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides MarbleBattery.cpp, MarbleCharging.cpp, and MarblePmgr.cpp.
- Local fork test \(sing0626\): a 6.5-hour overnight soak \(measured on run10, also cited for run12 wake check\) recorded 391/391 samples with zero cellular drops and clean screen wake; read-only telemetry reports level, voltage, current, temperature and USB power.

### 完成条件 {#power-completion}

- Confirm telemetry units, charging behavior and safe sleep, wake and shutdown.

### 当前范围 {#power-limits}

- Full charging curve, fast charging, hot-plug behavior, and long-run 5 GHz/Phase 2 sleep soak remain unverified.

### 下一步 {#power-next_action}

- Collect a full charging curve, thermal profile, and Phase 2 sleep soak on a pinned build.

### 证据 {#power-evidence}

- `source`: [Upstream battery and power driver source; sanitized local overnight soak summary is in README.md.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/package/MarbleBattery.cpp)

## 镜像组装 {#packaging}

`implemented`

组件: `XnuPrelink`.

### 硬件与依赖 {#packaging-inputs}

- Matching iOS 18.7.11 input, XNU source and required locally supplied payload and firmware

### 配置 {#packaging-configuration}

- Upstream board payload and kernel settings plus fork AppSync 22H384 \(unixnu-appinst, MarbleInstaller v1.2\) and rootless Procursus \(/var/jb\) + Sileo 2.5.1

### 操作步骤 {#packaging-procedure}

- Resolve inputs and record source and output hashes before any device validation.

### 开发经验 {#packaging-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides the iOS 18.7.11 build layout, board.toml, docs/BUILDING.md, and XNU patch series.
- Fork addition \(sing0626\): adds the complete AppSync 22H384 toolchain \(unixnu-appinst, MarbleInstaller v1.2 for unencrypted IPAs such as SimpMusic 2.8.0 and LiveContainer\) and rootless Procursus \(/var/jb\) + Sileo 2.5.1 GUI package installs \(libmagic1 5.45 and nano 7.2 via marble-aptd Unix socket daemon, working around MNT\_NOSUID on /private/var\) verified on phase2p\_sileo.

### 完成条件 {#packaging-completion}

- Build from a pinned checkout with declared inputs and a verifiable artifact manifest.

### 当前范围 {#packaging-limits}

- No system image, development firmware, backup, or clean-build artifact is published. Encrypted App Store/FairPlay IPAs, Apple ID sign-in, and TrollStore are out of scope. marble-aptd cold-boot auto-start is pending due to read-only rootfs /Library/LaunchDaemons.

### 下一步 {#packaging-next_action}

- Wire marble-aptd auto-start on cold boot and verify the documented build in a clean environment.

### 证据 {#packaging-evidence}

- `source`: [Upstream build workflow documentation; sanitized fork AppSync/Sileo observations are summarized in README.md.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/docs/BUILDING.md)

## 诊断 {#diagnostics}

`implemented`

### 硬件与依赖 {#diagnostics-inputs}

- Source revision, candidate identity and minimal sanitized observations

### 配置 {#diagnostics-configuration}

- Upstream debug procedure and fork's published status summary

### 操作步骤 {#diagnostics-procedure}

- Correlate the first failing event across logs; separate evidence and hypotheses.

### 开发经验 {#diagnostics-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides docs/DEBUG.md and base RootStage diagnostic workflow.
- Local fork test \(sing0626\): captures diagnostic logs locally and publishes sanitized summaries in README.md and docs/IOS18-PORT.md for candidates v83 through phase2p\_sileo.

### 完成条件 {#diagnostics-completion}

- A candidate-specific result includes source revision, method and shareable evidence.

### 当前范围 {#diagnostics-limits}

- Raw logs and private device data are intentionally not published. Ordinary iOS USB pairing, hot-plug recovery, and locked-screen behavior are not claimed.

### 下一步 {#diagnostics-next_action}

- Document reproducible diagnostic capture and USB pairing checks for a pinned candidate.

### 证据 {#diagnostics-evidence}

- `source`: [Upstream troubleshooting and diagnostic workflow documentation; not raw device logs.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/docs/DEBUG.md)

</div>
