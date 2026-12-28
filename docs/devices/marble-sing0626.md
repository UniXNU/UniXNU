# Redmi Note 12 Turbo \(sing0626\)

[sing0626/UniXNU-marble-ios18](https://github.com/sing0626/UniXNU-marble-ios18)

<div v-pre>

Experimental iOS 18.7.11 \(22H384\) fork for POCO F5 / Redmi Note 12 Turbo. Core Marble board port, UEFI/XNU bring-up, UFS, display, input, Adreno 725/NativeMetal, base Wi-Fi/BT, AudioReach/haptics, power, and RootStage USB come from upstream FoXLinne/UniXNU\_marble and FoXLinne/NativeMetal. Fork additions \(sing0626\) cover Phase 1/2 cellular \(dual-SIM 5G NSA data and VoLTE two-way call audio/routing/mute\), 5 GHz Wi-Fi \(NTM\_TW220 BDF, DFS, 6 GHz scan skip\), Bluetooth radio/power-off fixes, phase2m\_storage 64 GiB Data reporting restore, 20:9 scanout modes, NativeMetal render-fix backport patches, AppSync 22H384 \(MarbleInstaller v1.2\), and rootless Procursus \(/var/jb\) + Sileo 2.5.1. SIM 1 voice calls, SMS, incoming quick-answer race \(mvSent\), marble-aptd cold-boot auto-start, long-run 5 GHz/Phase 2 sleep soak, and clean-build verification remain pending.

Source record: [porting.toml](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/porting.toml), `bea341dfc5bfca6016ecaec7806620d7f1e4049f`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `implemented` |
| [Input](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [Network](#network) | `implemented` |
| [cellular](#cellular) | `implemented` |
| [Audio](#audio) | `implemented` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `SoftwareAES`, `AppleKeyStoreState`.

### Hardware and dependencies {#configuration-inputs}

- SM7475 board, iOS 18.7.11 \(22H384\), pinned upstream inputs

### Configuration {#configuration-configuration}

- board.os\_profile, feeds.toml, the iOS 18 defconfig and ordered XNU patch series

### Procedure {#configuration-procedure}

- Review selected components and pinned inputs before attempting a build.

### Development findings {#configuration-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides the iOS 18.7.11 \(22H384\) board.toml schema v2 configuration, feeds, defconfig, and ordered XNU patch series.

### Completion criteria {#configuration-completion}

- A clean source checkout resolves every required input and produces a reproducible build.

### Current limits {#configuration-limits}

- No clean build from a fresh checkout was run for this record.

### Next action {#configuration-next_action}

- Record the exact resolved revisions and verify a clean build.

### Evidence {#configuration-evidence}

- `source`: [Board configuration and component selections inherited from FoXLinne/UniXNU\_marble.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/board.toml)

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Marble UEFI, DarwinBoot and a local matching payload

### Configuration {#firmware-configuration}

- board.toml firmware.dsc, firmware.fd and payload.loader

### Procedure {#firmware-procedure}

- Check the firmware and system image identities before correlating prior boot results.

### Development findings {#firmware-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides the Marble UEFI firmware package, DarwinBoot integration, and payload loader.
- Local fork test \(sing0626\): local candidates v83 through phase2p\_sileo cold-booted from boot\_a into iOS 18.7.11 userspace.

### Completion criteria {#firmware-completion}

- Record repeatable boot and a matching firmware and payload handoff.

### Current limits {#firmware-limits}

- Local candidates v83 through phase2p\_sileo are not published firmware releases or clean builds of this exact source commit.

### Next action {#firmware-next_action}

- Pin the tested firmware and payload revisions before a new boot test.

### Evidence {#firmware-evidence}

- `source`: [Firmware loader configuration and source layout from FoXLinne/UniXNU\_marble; not a published firmware release.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/board.toml)

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- SM7475 CPU topology, PSCI, GIC and platform timer

### Configuration {#cpu-configuration}

- MarbleCpu implementation and board DTS

### Procedure {#cpu-procedure}

- Compare declared topology and interrupt paths against measured bring-up evidence.

### Development findings {#cpu-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): implements board-specific SM7475 CPU bring-up and idle integration in MarbleCpu.cpp, MarbleCpuSleep.c, and dts/marble.dts.

### Completion criteria {#cpu-completion}

- Verify CPU entry, timer interrupts, IPIs and idle transitions for the enabled cores.

### Current limits {#cpu-limits}

- No fresh timer, IPI or core-coverage measurements accompany this record.

### Next action {#cpu-next_action}

- Record CPU affinity and timer/IPI results from a pinned candidate.

### Evidence {#cpu-evidence}

- `source`: [Board CPU integration source from FoXLinne/UniXNU\_marble; not a fresh timer/IPI measurement.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/package/MarbleCpu.cpp)

## Memory and DMA {#memory}

`implemented`

Components: `ArmSmmu4K`.

### Hardware and dependencies {#memory-inputs}

- DRAM handoff, reservations and DMA-capable device buffers

### Configuration {#memory-configuration}

- Board DTS, payload.dram\_size and Apps SMMU integration

### Procedure {#memory-procedure}

- Review declared intervals against the actual firmware handoff and chip variant.

### Development findings {#memory-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides Apps SMMU integration and board DTS memory configuration.

### Completion criteria {#memory-completion}

- Validate reserved ranges and DMA mappings without overlaps on the tested device.

### Current limits {#memory-limits}

- The configured DRAM profile is not an inventory of all retail variants; no new DRAM map, coherency or DMA validation was run.

### Next action {#memory-next_action}

- Compare the selected variant's map and tested device mappings.

### Evidence {#memory-evidence}

- `source`: [Apps SMMU integration source from FoXLinne/UniXNU\_marble; not a retail-variant memory validation.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/package/MarbleAppsSmmu.c)

## Storage and root {#storage}

`implemented`

Components: `RamBlock`.

### Hardware and dependencies {#storage-inputs}

- UFS host, root image and persistent Data kept separate

### Configuration {#storage-configuration}

- Marble UFS and root-disk implementations with marble-storage-capacity.patch and Data-first disk ordering \(disk0/disk1s1\)

### Procedure {#storage-procedure}

- Compare root-mount and Data capacity results against the boot record for the exact candidate.

### Development findings {#storage-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides MarbleUfs.cpp, MarbleRootDisk.cpp, and the base 240 GiB Data layout.
- Fork addition \(sing0626\): phase2m\_storage and phase2p\_sileo restored marble-storage-capacity.patch, \_marble\_storage\_capacity, and Data-first disk ordering \(disk0/disk1s1\); df -h reports 64Gi on / and /private/var, and iOS Settings displays positive storage \(5.04 GB of 69 GB used\).

### Completion criteria {#storage-completion}

- Demonstrate repeatable root mounts and confirm preservation of existing partitions and Data.

### Current limits {#storage-limits}

- Partition migration and repeated multi-day cold-boot soak are not claimed.

### Next action {#storage-next_action}

- Collect repeated cold-boot and Data-integrity results on a pinned test image.

### Evidence {#storage-evidence}

- `source`: [Upstream UFS driver source; sanitized phase2m\_storage/phase2p\_sileo fork observations are summarized in README.md.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/package/MarbleUfs.cpp)

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- Firmware framebuffer and Marble display/backlight path

### Configuration {#display-configuration}

- Initial GOP framebuffer and board display driver with 20:9 direct-scale modes

### Procedure {#display-procedure}

- Compare the firmware handoff with userspace presentation records.

### Development findings {#display-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides MarbleDisplay.cpp, MarbleBacklight.cpp, MarbleScanout.cpp, and base 1080x2400 Lock/Home Screen presentation.
- Fork addition \(sing0626\): MarbleScanout.cpp adds 20:9 direct-scale modes \(1125x2500, 960x2133\); local Round 6 displayed Lock/Home Screen, browser TestUFO reported 120 Hz, and run12 passed a 6.5-hour overnight wake check.

### Completion criteria {#display-completion}

- Verify geometry, brightness, presentation and resume without corruption.

### Current limits {#display-limits}

- The TestUFO reading is browser-reported, not an independent panel measurement or proof of sustained 120 Hz. Full brightness range remains unverified.

### Next action {#display-next_action}

- Measure independent frame pacing and full brightness range on a pinned image.

### Evidence {#display-evidence}

- `source`: [Upstream display driver source; sanitized fork observations are summarized in README.md.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/package/MarbleDisplay.cpp)

## Input {#input}

`implemented`

Components: `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- Touch controller, board input bus and physical buttons

### Configuration {#input-configuration}

- Marble input drivers, QcomGeniSpi component selection, and dictation throttling in MarblePhoneUI.m \(dfbf2c95\)

### Procedure {#input-procedure}

- Review source and retain separate evidence for touch, keys and recovery input.

### Development findings {#input-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides MarbleTouch.cpp, MarbleButtons.cpp, and MarbleHid18.cpp input drivers.
- Fork addition \(sing0626\): adds dictation availability throttling in MarblePhoneUI.m \(dfbf2c95\); local tests verified Control Center taps and keyboard input.

### Completion criteria {#input-completion}

- Verify coordinates, gestures and keys in iOS, including after resume.

### Current limits {#input-limits}

- Full gesture and hardware-button coverage is not documented.

### Next action {#input-next_action}

- Record physical multi-touch gesture and hardware-button behavior on a pinned candidate.

### Evidence {#input-evidence}

- `source`: [Upstream touch input driver source; sanitized fork observations are summarized in README.md.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/package/MarbleTouch.cpp)

## GPU {#gpu}

`implemented`

### Hardware and dependencies {#gpu-inputs}

- Adreno 725 and matching GMU, kernel and graphics frontend

### Configuration {#gpu-configuration}

- Marble Adreno/GMU source, optional overlay ENOENT fallback in MarbleMetal.c, and NativeMetal render-fix patches

### Procedure {#gpu-procedure}

- Match exact kernel/frontend revisions before comparing frame and fence results.

### Development findings {#gpu-findings}

- Upstream \(FoXLinne/UniXNU\_marble &amp; FoXLinne/NativeMetal\): provides Adreno 725/GMU integration and the companion NativeMetal frontend.
- Fork addition \(sing0626\): archives three NativeMetal render-fix backport patches \(IOSurface presentation/program identity, indirect texture heaps, scheme-less metallib paths\) under patches/nativemetal/ and adds optional overlay ENOENT fallback in MarbleMetal.c; Lock Screen, Home Screen, Safari, and UI apps render on-device.

### Completion criteria {#gpu-completion}

- Verify sustained frames and fences without GPU faults on a pinned build.

### Current limits {#gpu-limits}

- Sustained gaming and long-run rendering benchmarks remain unverified on a clean build of this fork.

### Next action {#gpu-next_action}

- Link reproducible rendering and stability results to matching revisions.

### Evidence {#gpu-evidence}

- `source`: [Upstream GPU driver source; fork render-fix patches are documented under patches/nativemetal/README.md.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/package/MarbleGpu.cpp)

## Network {#network}

`implemented`

### Hardware and dependencies {#network-inputs}

- Wi-Fi and Bluetooth hardware, compatible firmware and OS interfaces

### Configuration {#network-configuration}

- Ath12kWifi feed with NTM\_TW220 BDF, dynamic 2.4/5 GHz + DFS 52-144 channel list, 6 GHz wildcard scan skip, org.unixnu.marblediag disabled, and MarbleBluetoothRadio power-off fixes \(dfbf2c95\)

### Procedure {#network-procedure}

- Check Wi-Fi and Bluetooth results separately from cellular registration.

### Development findings {#network-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides the Ath12kWifi feed integration and base MarbleBluetooth.cpp driver.
- Fork addition \(sing0626\): switched to NTM\_TW220 BDF for 5 GHz Wi-Fi \(run13/phase2: 55-61 APs across 12-13 channels including DFS, -39 to -41 dBm max\), skips 6 GHz wildcard scans, uses dynamic 2.4/5 GHz + DFS 52-144 channels, disables org.unixnu.marblediag, provides Wi-Fi-only public-key SSH, and adds MarbleBluetoothRadio IOService publication and non-blocking power-off \(dfbf2c95\).

### Completion criteria {#network-completion}

- Verify association, packet transfer, reconnect and Bluetooth behavior on the same build.

### Current limits {#network-limits}

- Sustained 5 GHz throughput/stability soak remains pending; NTM\_TW220 reads \~17 dB lower than orig18 on 2.4 GHz \(-27 to -28 dBm nearby\). Stock Android bd\_m16tgfgl.elf triggers MHI\_CB\_EE\_RDDM on LITE amss.bin. Bluetooth pairing, audio, accessories, and AirDrop are not verified.

### Next action {#network-next_action}

- Run a sustained 5 GHz soak and investigate Bluetooth pairing and accessory compatibility.

### Evidence {#network-evidence}

- `source`: [Sanitized summary of local run13/phase2 Wi-Fi and Bluetooth observations; not a public reproduction artifact.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/README.md)

## cellular {#cellular}

`implemented`

### Hardware and dependencies {#cellular-inputs}

- Modem firmware, EFS/NV preservation, QRTR/QMI and compatible iOS telephony integration

### Configuration {#cellular-configuration}

- Upstream Marble QRTR base plus fork Phase 1 Fixes A-H and Phase 2 VoLTE voice/IMS stack on phase2l\_mute\_fix

### Procedure {#cellular-procedure}

- Validate SIM registration, carrier display, IPv4 cellular data, IMS PDNs, and VoLTE voice routing separately.

### Development findings {#cellular-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides base MarbleQrtr.c and modem service plumbing.
- Fork addition \(sing0626\): Phase 1 Fixes A-H and Phase 2 VoLTE stack on run12 through phase2l\_mute\_fix registered both physical USIMs on LTE/5G NSA \(-90 dBm\), passed live 5G browsing with Wi-Fi off, cold-booted dual IMS PDNs \(reg=2, ready=1, mtu=1500\), MarbleCodecDevice \(IOAudio2Device 22H384 197/197 vtable match, ioa2=6\), all 4 voice power rails, LPASS, Forte DSP \(MVOICE01 packs\), dual-speaker speakerphone \(0x0029\), Receiver HAL endpoint \(prec\) with MarbleUiPolicy.c offline stubs gated behind marble-modem \!= 1, Earpiece/Speaker switching \(34/34, err=0\), and repeated Mic Mute/Unmute via AVSystemController\_UplinkMuteAttribute + \!link\[23\] post-settle HPF gating \(3 rounds, mSw=6\).

### Completion criteria {#cellular-completion}

- Verify SIM 1 calls, dual-SIM DDS switching, SMS, incoming quick-answer race, Bluetooth HFP/SCO, and overnight Phase 2 sleep soak.

### Current limits {#cellular-limits}

- SIM 1 voice call and dual-SIM DDS switching, real SMS send/receive, incoming quick-answer race \(mvSent\), Bluetooth HFP/SCO, clean debug-ring removal \(500 ms hal\_final cleanup hung MobilePhone during A/B testing\), and Phase 2 overnight sleep soak remain pending.

### Next action {#cellular-next_action}

- Test SIM 1 voice calls and SMS, resolve the incoming quick-answer race \(mvSent\), and run a Phase 2 overnight soak.

### Evidence {#cellular-evidence}

- `source`: [Sanitized summary of local run12-phase2l\_mute\_fix cellular and VoLTE observations; not a public reproduction artifact.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/README.md)

## Audio {#audio}

`implemented`

### Hardware and dependencies {#audio-inputs}

- ADSP, audio routes, speaker and haptic hardware

### Configuration {#audio-configuration}

- Upstream MarbleAudio/MarbleAdsp/MarbleHaptics plus fork Phase 2 VoLTE route/codec integration \(AW88263 0x34+0x35, GPIO 52 = 0, Receiver HAL endpoint prec\)

### Procedure {#audio-procedure}

- Treat media speaker volume, VoLTE call routing, lock-screen playback, and haptics as separate checks.

### Development findings {#audio-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides MarbleAudio.cpp, MarbleAdsp.cpp, MarbleHaptics.cpp, and base dual-speaker playback \(low media volume reported\).
- Fork addition \(sing0626\): on phase2l\_mute\_fix, live VoLTE testing verified loud echo-free dual-speaker speakerphone \(0x0029, AW88263 0x34+0x35, GPIO 52 = 0\), Receiver HAL endpoint \(prec\), Earpiece/Speaker switching \(34/34, err=0\), and repeated Mic Mute/Unmute with \!link\[23\] post-settle HPF gating.

### Completion criteria {#audio-completion}

- Verify media volume tuning, stable playback, recording, and haptics through lock and resume.

### Current limits {#audio-limits}

- Media volume remains low; playback after locking and physical haptics are not verified.

### Next action {#audio-next_action}

- Tune media speaker gain and run separate lock-screen playback, capture, and haptic acceptance checks.

### Evidence {#audio-evidence}

- `source`: [Upstream audio driver source; sanitized fork phase2l\_mute\_fix VoLTE audio observations are summarized in README.md.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/package/MarbleAudio.cpp)

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- Battery, charging, clocks and board power states

### Configuration {#power-configuration}

- Marble battery, charging and power manager source

### Procedure {#power-procedure}

- Record battery readings and transition behavior using a matched test image.

### Development findings {#power-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides MarbleBattery.cpp, MarbleCharging.cpp, and MarblePmgr.cpp.
- Local fork test \(sing0626\): a 6.5-hour overnight soak \(measured on run10, also cited for run12 wake check\) recorded 391/391 samples with zero cellular drops and clean screen wake; read-only telemetry reports level, voltage, current, temperature and USB power.

### Completion criteria {#power-completion}

- Confirm telemetry units, charging behavior and safe sleep, wake and shutdown.

### Current limits {#power-limits}

- Full charging curve, fast charging, hot-plug behavior, and long-run 5 GHz/Phase 2 sleep soak remain unverified.

### Next action {#power-next_action}

- Collect a full charging curve, thermal profile, and Phase 2 sleep soak on a pinned build.

### Evidence {#power-evidence}

- `source`: [Upstream battery and power driver source; sanitized local overnight soak summary is in README.md.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/package/MarbleBattery.cpp)

## Image assembly {#packaging}

`implemented`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- Matching iOS 18.7.11 input, XNU source and required locally supplied payload and firmware

### Configuration {#packaging-configuration}

- Upstream board payload and kernel settings plus fork AppSync 22H384 \(unixnu-appinst, MarbleInstaller v1.2\) and rootless Procursus \(/var/jb\) + Sileo 2.5.1

### Procedure {#packaging-procedure}

- Resolve inputs and record source and output hashes before any device validation.

### Development findings {#packaging-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides the iOS 18.7.11 build layout, board.toml, docs/BUILDING.md, and XNU patch series.
- Fork addition \(sing0626\): adds the complete AppSync 22H384 toolchain \(unixnu-appinst, MarbleInstaller v1.2 for unencrypted IPAs such as SimpMusic 2.8.0 and LiveContainer\) and rootless Procursus \(/var/jb\) + Sileo 2.5.1 GUI package installs \(libmagic1 5.45 and nano 7.2 via marble-aptd Unix socket daemon, working around MNT\_NOSUID on /private/var\) verified on phase2p\_sileo.

### Completion criteria {#packaging-completion}

- Build from a pinned checkout with declared inputs and a verifiable artifact manifest.

### Current limits {#packaging-limits}

- No system image, development firmware, backup, or clean-build artifact is published. Encrypted App Store/FairPlay IPAs, Apple ID sign-in, and TrollStore are out of scope. marble-aptd cold-boot auto-start is pending due to read-only rootfs /Library/LaunchDaemons.

### Next action {#packaging-next_action}

- Wire marble-aptd auto-start on cold boot and verify the documented build in a clean environment.

### Evidence {#packaging-evidence}

- `source`: [Upstream build workflow documentation; sanitized fork AppSync/Sileo observations are summarized in README.md.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/docs/BUILDING.md)

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- Source revision, candidate identity and minimal sanitized observations

### Configuration {#diagnostics-configuration}

- Upstream debug procedure and fork's published status summary

### Procedure {#diagnostics-procedure}

- Correlate the first failing event across logs; separate evidence and hypotheses.

### Development findings {#diagnostics-findings}

- Upstream \(FoXLinne/UniXNU\_marble\): provides docs/DEBUG.md and base RootStage diagnostic workflow.
- Local fork test \(sing0626\): captures diagnostic logs locally and publishes sanitized summaries in README.md and docs/IOS18-PORT.md for candidates v83 through phase2p\_sileo.

### Completion criteria {#diagnostics-completion}

- A candidate-specific result includes source revision, method and shareable evidence.

### Current limits {#diagnostics-limits}

- Raw logs and private device data are intentionally not published. Ordinary iOS USB pairing, hot-plug recovery, and locked-screen behavior are not claimed.

### Next action {#diagnostics-next_action}

- Document reproducible diagnostic capture and USB pairing checks for a pinned candidate.

### Evidence {#diagnostics-evidence}

- `source`: [Upstream troubleshooting and diagnostic workflow documentation; not raw device logs.](https://github.com/sing0626/UniXNU-marble-ios18/blob/bea341dfc5bfca6016ecaec7806620d7f1e4049f/docs/DEBUG.md)

</div>
