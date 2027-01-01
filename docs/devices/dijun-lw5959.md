# Xiaomi 15S Pro \(dijun, XRING O1\) \(Lw5959\)

[Lw5959/UniXNU-dijun](https://github.com/Lw5959/UniXNU-dijun)

<div v-pre>

Standalone Makefile port of native iOS 27.0.1 \(24A446\) to Xiaomi 15S Pro \(dijun, XRING O1\) using custom EDK II UEFI \(O1Pkg\), DarwinBoot, and localized XNU 12377 forward-adapted to the 24A446 ABI. Verified on live hardware for 120 Hz LTPO display and Panthor G925 GPU/Metal, MediaTek T800 5G/Dual-SIM/IMS, MT6639 Wi-Fi 7/BT, R82 60 fps ISP camera, ADSP audio, charging, and IDB v2 while keeping stock Android slot A and dual-CRC GPT intact.

Source record: [porting.toml](https://github.com/Lw5959/UniXNU-dijun/blob/5ce3fe88e6d8c87835e4569b9544858d1302ceeb/porting.toml), `5ce3fe88e6d8c87835e4569b9544858d1302ceeb`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `device-verified` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `device-verified` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `device-verified` |
| [GPU](#gpu) | `device-verified` |
| [Network](#network) | `device-verified` |
| [Audio](#audio) | `device-verified` |
| [Power](#power) | `device-verified` |
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`device-verified`

Components: `ArmDTPlatform`, `O1BoardConfig`.

### Hardware and dependencies {#configuration-inputs}

- Xiaomi 15S Pro \(dijun\) XRING O1 live FDT and OS4.0.4.0 stock device-tree overlays
- iOS 27.0.1 \(24A446\) ADT bindings and cross-referenced O1 BSP manifests in config/

### Configuration {#configuration-configuration}

- Generates O1 board Apple Device Tree with 10 GiB contiguous RAM, GICv3, UFS, DPU0, and peripheral nodes
- Enforces reference-review manifests via make check-references \(2,040 tracked files in Batch 73\)

### Procedure {#configuration-procedure}

- Validate reference manifests and host configuration with make check-references &amp;&amp; make test-ufs-guard
- Assemble board ADT and single-OS configuration via DIJUN\_BOOT\_SLOT=b make board-single-os

### Development findings {#configuration-findings}

- Dual-CRC GPT and protected partitions \(xloader, xrse, sec\_\*, uefi\_a/b, persist\) must remain strictly read-only
- Keeping all device-tree constants cross-checked against live DTB prevents silent MMIO or IRQ drift

### Completion criteria {#configuration-completion}

- Board ADT boots XNU on live hardware with ArmDTPlatform matching all active O1 peripherals and zero manifest drift

### Current limits {#configuration-limits}

- Standalone Makefile repository rather than upstream UniXNU workspace layout; users supply their own 24A446 OS files

### Next action {#configuration-next_action}

- Keep reference-review manifests synchronized as new peripheral drivers and board refinements land

### Evidence {#configuration-evidence}

- `device`: [Batch 73 \(o1-267dbe6c\): DIJUN\_REFERENCE\_CHECK\_OK \(2040 files\), board ADT booted native iOS 27.0.1 cleanly in 17.4s](https://github.com/Lw5959/UniXNU-dijun/blob/5ce3fe88e6d8c87835e4569b9544858d1302ceeb/docs/dijun-b73-acceptance.md)
  Command: <code>make check-references &amp;&amp; DIJUN_BOOT_SLOT=b make board-single-os</code>. Revision: `799df437239f5786306fb473779e0bd087bd909d`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`, `XnuPrelink`, `O1Edk2Uefi`.

### Hardware and dependencies {#firmware-inputs}

- ARM64 BootShim receiving EL1/MMU-off handoff from stock Android boot v4 loader with 38.4 MHz CNTFRQ
- EDK II O1Pkg/O1Dijun.dsc UEFI firmware, open-source DarwinBoot loader, and 38-entry MH\_FILESET XnuPrelink output

### Configuration {#firmware-configuration}

- Places 48 MiB UEFI FD at 0x100000000 and 1 GiB UEFI arena at 0x120000000 with Retina pure-black Apple boot logo
- Forward-adapts public XNU 12377.121.6 to 24A446 ABI \(amfi\_t 536 B, Image4 v20, TrustCache v5\) without Intel boot.efi

### Procedure {#firmware-procedure}

- Run python3 -B tools/prebuild\_kernel\_check.py to verify -DKERNEL units, \_\_DATA &lt;= 16 KiB, and FV\_COMPACT &lt; 96%
- Flash boot\_b only with DIJUN\_BOOT\_SLOT=b make flash-single-os-fastboot and observe boot via ./idb boot-watch

### Development findings {#firmware-findings}

- BootShim and SEC must validate /chosen initrd bounds before cache maintenance to avoid overlapping FD or arena
- EndOfDxe and ReadyToBoot events plus -Oz on cold XNU slots keep \_\_TEXT\_EXEC and FV\_COMPACT within boot\_b limits

### Completion criteria {#firmware-completion}

- Cold and warm boots on boot\_b consistently enter iOS 27 SpringBoard and expose USB IDB within \~17.4s

### Current limits {#firmware-limits}

- Requires an unlocked bootloader; stock slot A Android stays intact and is never modified or relocked

### Next action {#firmware-next_action}

- Maintain \_\_TEXT\_EXEC headroom and zero-regression prelink checks across upcoming kernel batches

### Evidence {#firmware-evidence}

- `device`: [Batch 73 \(o1-267dbe6c\): boot\_b flashed in 2.272s, UEFI+DarwinBoot launched 24A446 XNU and enumerated IDB in 17.4s](https://github.com/Lw5959/UniXNU-dijun/blob/5ce3fe88e6d8c87835e4569b9544858d1302ceeb/docs/dijun-b73-acceptance.md)
  Command: <code>DIJUN_BOOT_SLOT=b make flash-single-os-fastboot &amp;&amp; ./idb boot-watch</code>. Revision: `799df437239f5786306fb473779e0bd087bd909d`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`, `O1GicV3Timer`.

### Hardware and dependencies {#cpu-inputs}

- XRING O1 10-core 4-cluster ARM64 CPU topology with 38.4 MHz generic timer and QARMA3 PAC
- GICv3 distributor at 0xEBC00000, ITS at 0xEBC40000, and 10 redistributors at 0xEBC80000 \(stride 0x40000, DS=0\)

### Configuration {#cpu-configuration}

- Restores GICD\_CTLR Group 1 NS enable after EDK II GicV3ExitBootServicesEvent with RWP readback verification
- Preserves locked v57 optimization levels on five XNU core units and maintains SMP handoff and WDT safety bounds

### Procedure {#cpu-procedure}

- Compile all SMP/timer kernel units with python3 -B tools/prebuild\_kernel\_check.py
- Verify 10-core online bringup, timer interrupts, and sustained stability over 600s+ live runs via ./idb info

### Development findings {#cpu-findings}

- EDK II ExitBootServices disables GICD Group 1; ArmCpu must safely re-enable Group 1 NS before enabling CPU IRQs
- Pre-touching kernel\_task pages ahead of hard GPU IRQs eliminated the +28.9s hard lockup observed during Batch 73

### Completion criteria {#cpu-completion}

- All 10 cores, GICv3 IRQs, generic timer, and SMP scheduling run stably for 635s+ with zero watchdogs or reboots

### Current limits {#cpu-limits}

- Deep platform suspend-to-RAM \(S2R\) and full 10-core retention sleep remain under active development outside main

### Next action {#cpu-next_action}

- Complete and validate LPCTRL deep sleep / retention paths without violating locked libArmCpu boot contracts

### Evidence {#cpu-evidence}

- `device`: [Batch 73 \(o1-267dbe6c\): 10-core XRING O1 ran 635.2s continuously with zero reboots, zero lockups, and zero Dijun crashes](https://github.com/Lw5959/UniXNU-dijun/blob/5ce3fe88e6d8c87835e4569b9544858d1302ceeb/docs/dijun-b73-acceptance.md)
  Command: <code>./idb info &amp;&amp; ./idb dumpsys all</code>. Revision: `799df437239f5786306fb473779e0bd087bd909d`.

## Memory and DMA {#memory}

`device-verified`

Components: `O1ArmSmmuV3`, `O1DramReservations`.

### Hardware and dependencies {#memory-inputs}

- 16 GiB LPDDR5T DRAM banks \[0, 0xC0000000\), \[0x100000000, 0x400000000\), and firmware-reserved \[0x800000000, 0x840000000\)
- XRING O1 ARM SMMUv3 domains for GPU/NPU/VPU/ISP and low-4 GiB Normal-NC DMA windows

### Configuration {#memory-configuration}

- Bounds contiguous XNU main RAM to 0x160000000-0x3FC000000 \(10 GiB\), keeping a 64 MiB margin below border\_prot\_mem1
- Hard-excludes reserved high DRAM 0x800000000-0x83FFFFFFF and preserves 0xA0040000-0xA00C0000 ramoops pstore ring

### Procedure {#memory-procedure}

- Audit memory map and reserved regions during UEFI/XNU prebuild checks and NPU/GPU host tests
- Verify zero SMMU faults and intact ramoops ring across warm reboots on hardware via ./idb dumpsys all

### Development findings {#memory-findings}

- Low-4 GiB Normal-NC pmap allocation with SMMUv3 teardown guarantees zero smmu\_events during VIP9000 NPU inference
- Two-phase vm\_remap page swap avoids non-executable windows when patching DSC stubs under 24A446

### Completion criteria {#memory-completion}

- 10 GiB contiguous XNU RAM, SMMUv3 DMA domains, and reserved DRAM exclusions operate with zero faults on hardware

### Current limits {#memory-limits}

- Upper DRAM regions reserved by stock firmware remain intentionally unmapped for safety against TZ/TEE conflicts

### Next action {#memory-next_action}

- Keep DMA teardown and SMMUv3 isolation verified as camera, VPU, and NPU concurrency increases

### Evidence {#memory-evidence}

- `device`: [Batch 73 \(o1-267dbe6c\): 10 GiB XNU RAM stable, warm-reboot ramoops DBGC ring seeded \(status=1 tail=65536B\), zero SMMU faults](https://github.com/Lw5959/UniXNU-dijun/blob/5ce3fe88e6d8c87835e4569b9544858d1302ceeb/docs/dijun-b73-acceptance.md)
  Command: <code>./idb boot-watch &amp;&amp; ./idb info</code>. Revision: `799df437239f5786306fb473779e0bd087bd909d`.

## Storage and root {#storage}

`device-verified`

Components: `RamBlock`, `VerifiedRoot`, `AppleKeyStoreState`, `SoftwareAES`, `O1Ufs41SingleOs`.

### Hardware and dependencies {#storage-inputs}

- XRING O1 UFS 4.0/4.1 MCQ controller \(0xE1A40000, 4 KiB blocks\) and stock userdata partition geometry
- Read-only SHNGROOT SystemOS volume, Owner TrustCache v2, MI-TEE FF-A, and controlled WLUN 0xC4 RPMB passthrough

### Configuration {#storage-configuration}

- Mounts read-only SHNGROOT paired with a persistent 432 GiB APFS Data slice hardware-clamped by o1\_ufs\_data\_guard
- Bridges O1\_AKS, O1\_ACM, O1\_EFF, SoftwareAES, and /dev/dijun\_fp pager without exposing /dev/rpmb\* to userspace

### Procedure {#storage-procedure}

- Run make test-ufs-guard and python3 -B tests/host/test\_dijun\_files\_fskit\_hardening.py before every board build
- Boot device and confirm persistent APFS Data writes, Keychain/NE migration persistence, and zero GPT mutation

### Development findings {#storage-findings}

- o1\_ufs\_data\_guard blocks any out-of-slice block write, protecting stock Android slot A and dual-CRC GPT
- Controlled kernel WLUN 0xC4 passthrough rejects RPMB\_PROGRAM\_KEY \(0x01\) while enabling MI-TEE credential persistence

### Completion criteria {#storage-completion}

- Read-only SHNGROOT, persistent 432 GiB APFS Data, SoftwareAES, and AppleKeyStoreState persist across reboots on hardware

### Current limits {#storage-limits}

- No physical Apple hardware SEP; O1\_AKS/MI-TEE bridges provide daily-use functional closure rather than SEP equivalence

### Next action {#storage-next_action}

- Preserve o1\_ufs\_data\_guard invariants and keep get\_tier\_kek KDF untouched to protect existing Keychain data

### Evidence {#storage-evidence}

- `device`: [Batch 73 \(o1-267dbe6c\): UFS guard passed, SHNGROOT RO + 432 GiB APFS Data persisted NE migration across boot with zero GPT writes](https://github.com/Lw5959/UniXNU-dijun/blob/5ce3fe88e6d8c87835e4569b9544858d1302ceeb/docs/dijun-b73-acceptance.md)
  Command: <code>make test-ufs-guard &amp;&amp; ./idb info</code>. Revision: `799df437239f5786306fb473779e0bd087bd909d`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`, `O1Dsi120HzLtpo`, `O1AodDoze`.

### Hardware and dependencies {#display-inputs}

- XRING O1 DPU0 Online0/Scene0 pipeline and 460 PPI 120 Hz LTPO OLED panel handed off from UEFI GOP
- O1DijunBacklight EDR/HBM/Night Shift/True Tone service and hardware 1 Hz AOD DOZE controller

### Configuration {#display-configuration}

- Drives 120 Hz LTPO refresh with TE synchronization, 460 PPI CacheData scaling, and global EDR backlight relay
- Transitions cleanly between 120 Hz active display and hardware 1 Hz AOD DOZE with Accessibility Double-Tap to Wake

### Procedure {#display-procedure}

- Run home-screen scroll benchmark, screenshot capture, and AOD lock cycle via ./idb key and ./idb screencap
- Check DPU0 swap cadence, TE frequency, over-12.5ms frame count, and AOD power telemetry

### Development findings {#display-findings}

- Binding O1DijunBacklight while keeping NativeLegacyDisplay white-level intact eliminated backboardd edr-relay-fail
- Fixing O1\_PMIC\_RTC rc=-5 unblocked hardware 1 Hz DOZE entry and stable AOD VSYNC stepping \(120 Hz -&gt; 1 Hz\)

### Completion criteria {#display-completion}

- Sustained 119.07 fps home scrolling \(TE 121.1 Hz, over12\_5ms=0\), global EDR, native screenshots, and 1 Hz AOD verified on device

### Current limits {#display-limits}

- Ambient light sensor auto-brightness stays user-opt-in/unverified under current test constraints

### Next action {#display-next_action}

- Harden LTPO VRR profile resynchronization across full-screen AOD transitions in the next integration batch

### Evidence {#display-evidence}

- `device`: [Batch 73 \(o1-267dbe6c\): 119.07 fps home scroll \(over12\_5ms=0, p99=8.21ms\), EDR active, 3x screenshots clean, 1 Hz AOD DOZE verified](https://github.com/Lw5959/UniXNU-dijun/blob/5ce3fe88e6d8c87835e4569b9544858d1302ceeb/docs/dijun-b73-acceptance.md)
  Command: <code>./idb screencap /tmp/screen.png &amp;&amp; ./idb key screenshot</code>. Revision: `799df437239f5786306fb473779e0bd087bd909d`.

## Input {#input}

`device-verified`

Components: `O1SynapticsS3910Touch`, `O1GoodixUltrasonicFod`, `O1Cs40l26aHaptics`.

### Hardware and dependencies {#input-inputs}

- Synaptics S3910/TCM SPI9 touch controller with IOHIDEvent injection, AOD handoff, and double-tap wake
- Goodix ultrasonic under-display fingerprint sensor \(dijun\_fp\_daemon\) and CS40L26A DW-I2C0 linear haptic actuator

### Configuration {#input-configuration}

- Exposes native Accessibility Double-Tap to Wake toggle and renders full-screen AOD ultrasonic FOD ring immediately
- Routes UIImpact/UISelection/UINotificationFeedbackGenerator through selector 22 to CS40L26A with 40 ms coalescing

### Procedure {#input-procedure}

- Verify touch scroll, Accessibility Touch toggle, and AOD FOD ring response on device via ./idb screencap and touch ops
- Verify CS40L26A I2C0 probe \(devid=0x40a260 revid=0xa1\) and queued ROM triggers via IDB perf telemetry

### Development findings {#input-findings}

- Dedicated 40 ms cooldown coalescing in o1\_dijun\_haptics prevents I2C0 saturation during burst haptic calls
- Aligning 24A446 Settings subclass names restored native Accessibility Double-Tap to Wake UI injection

### Completion criteria {#input-completion}

- SPI9 multi-touch, double-tap wake switch, AOD ultrasonic FOD ring, and CS40L26A ROM haptics all verified on hardware

### Current limits {#input-limits}

- Physical blind AOD unlock, second-finger enrollment, and 2D Face enrollment await interactive user verification; CoreHaptics private IPC is unbridged

### Next action {#input-next_action}

- Validate SPI9/TCM 0xFF truncation resilience and complete interactive multi-finger/2D Face enrollment checks

### Evidence {#input-evidence}

- `device`: [Batch 73 \(o1-267dbe6c\): 20/20 touch swipes \(0 skipped\), Accessibility Double-Tap to Wake toggle live, AOD FOD ring active](https://github.com/Lw5959/UniXNU-dijun/blob/5ce3fe88e6d8c87835e4569b9544858d1302ceeb/docs/dijun-b73-acceptance.md)
  Command: <code>./idb screencap /tmp/touch.png &amp;&amp; ./idb info</code>. Revision: `799df437239f5786306fb473779e0bd087bd909d`.
- `device`: [CS40L26A PASS \(devid=0x40a260 revid=0xa1\): queued ROM 1/3/5 and burst 1..4 played with 0 failures and 40 ms coalescing](https://github.com/Lw5959/UniXNU-dijun/blob/5ce3fe88e6d8c87835e4569b9544858d1302ceeb/docs/haptics-bringup.md)
  Command: <code>./idb perf show</code>. Revision: `799df437239f5786306fb473779e0bd087bd909d`.

## GPU {#gpu}

`device-verified`

Components: `O1PanthorG925`, `O1Metal2Vulkan`, `O1VpuVc9000`, `O1NpuVip9000`.

### Hardware and dependencies {#gpu-inputs}

- Arm Immortalis-G925 MP16 CSF GPU, VeriSilicon VC9000D/E VPU, VIP9000 NanoQI MP6 NPU, and XSP1 R82 ISP
- 100% native Darwin ARM64e stack: Metal 3 -&gt; NativeDijunMetal.bundle -&gt; metal2vulkan -&gt; Mesa PanVK -&gt; Panthor CSF \(zero Android HAL\)

### Configuration {#gpu-configuration}

- Openly enables Metal 3, OpenGL ES 3.0 bridge, VC9000 H8.videodecoder/H264H7.videoencoder, VIP9000 dijunnpud, and R82 ISP
- Enforces zero MMIO when powered off, strict idle\_pwr=off for VPU/NPU, and never issues FF-A 12 OFF to VPU/GPC

### Procedure {#gpu-procedure}

- Run make test-host-vpu MEDIA\_IOSURFACE=1, make test-host-npu, and python3 -B tools/build\_dijun\_metal\_bundle.py --skip-mesa
- Exercise 120 Hz Metal UI, R82 4096x2560 hardware NV12 camera stream, VC9000 decode, and VIP9000 .nb inference on device

### Development findings {#gpu-findings}

- Fixing R82 a3\_srv 0x31F and running MCU at 1200 MHz \(ISP 725 MHz\) eliminated frame-5 blackout for 319 consecutive \~60 fps NV12 frames
- Eliminating backboardd m2vw stalls lifted compositor stability to 119.07 fps with zero Panthor hard lockups

### Completion criteria {#gpu-completion}

- Panthor G925 120 Hz Metal rendering, R82 60 fps hardware ISP, VC9000 multi-codec VPU, and VIP9000 NPU inference verified on silicon

### Current limits {#gpu-limits}

- Zero hardware Apple AGX firmware; some proprietary Metal/VFX shader edge cases still require incremental metal2vulkan fixes

### Next action {#gpu-next_action}

- Continue hardening metal2vulkan AIR/MTLB coverage, VPU active-state reporting, and camera AWB/portrait pipelines

### Evidence {#gpu-evidence}

- `device`: [Batch 73 \(o1-267dbe6c\): G925 Metal 119.07 fps, R82 ISP 4096x2560 NV12 319 frames at \~60 fps \(AF dac=930, quiesce drained=1\), VPU/NPU idle\_pwr=off](https://github.com/Lw5959/UniXNU-dijun/blob/5ce3fe88e6d8c87835e4569b9544858d1302ceeb/docs/dijun-b73-acceptance.md)
  Command: <code>python3 -B tools/build_dijun_metal_bundle.py --skip-mesa &amp;&amp; ./idb info</code>. Revision: `799df437239f5786306fb473779e0bd087bd909d`.

## Network {#network}

`device-verified`

Components: `O1Mt6639Wifi`, `O1Mt6639Bluetooth`, `O1T800BasebandIms`, `O1GnssMtknav`.

### Hardware and dependencies {#network-inputs}

- MediaTek MT6639 PCIe Wi-Fi 7 \(WFDMA/ASPM L1\) and UART3 H4 Bluetooth controller with com.apple.BlueTool shim
- MediaTek T800 5G SA/LTE Dual-SIM baseband \(CLDMA/DPMAIF/MIPC/RFS/IMS\) and SAP/GCCI GNSS with QEPO/MTKNAV assistance

### Configuration {#network-configuration}

- Enables 5 GHz Wi-Fi 7, Private Wi-Fi Address, Low Data Mode, AOD MAX\_PS, and atomic NE .mirror -&gt; primary rule migration
- Exposes native Dual-SIM cellular, IMS/VoNR/SMS-over-IP, idempotent auto network select, and top-level Personal Hotspot menu

### Procedure {#network-procedure}

- Verify Wi-Fi 5 GHz link, WeatherKit HTTP 200, Safari page load, Dual-SIM IMS registration, and Hotspot Settings on device
- Confirm single-PID gpsd/locationd operation and AGNSS QEPO delivery without making unauthorized calls or SMS

### Development findings {#network-findings}

- Crash-safe one-shot NE migration moved 10 user rules to primary and cleared 41 stale .mirror rules, restoring cold-start WeatherKit HTTP 200
- Idempotent T800 AtNetList SelectAuto with locked two-stage deadlines eliminated baseband drops when exiting Network Selection

### Completion criteria {#network-completion}

- 5 GHz Wi-Fi 7 \(0 drops\), BT H4 scan, Dual-SIM 5G/IMS registration, Personal Hotspot UI, and AGNSS services verified on hardware

### Current limits {#network-limits}

- Outdoor open-sky GNSS satellite fix, external-client SoftAP/USB tethering join, and live voice/SMS carrier tests await external conditions

### Next action {#network-next_action}

- Complete outdoor open-sky GNSS fix testing and external-client SoftAP / pure-5G throughput checks

### Evidence {#network-evidence}

- `device`: [Batch 73 \(o1-267dbe6c\): 5 GHz ch=149 txOk=4560/rxOk=15728 \(0 drop\), Dual-SIM slots=5/5 IMS reg=2, top-level Hotspot UI live, Weather HTTP 200](https://github.com/Lw5959/UniXNU-dijun/blob/5ce3fe88e6d8c87835e4569b9544858d1302ceeb/docs/dijun-b73-acceptance.md)
  Command: <code>./idb wifi status &amp;&amp; ./idb app open-url https://www.apple.com.cn</code>. Revision: `799df437239f5786306fb473779e0bd087bd909d`.

## Audio {#audio}

`device-verified`

Components: `O1AdspCs35l43Audio`, `O1VoiceCallRoute`.

### Hardware and dependencies {#audio-inputs}

- XRING O1 ADSP audio DSP, dual CS35L43 Halo DSP1 Protect Lite smart amplifiers with factory CAL\_R, CS47L92 codec, and USB-C UAC2
- iOS 27 IOAudio2Family 48 kHz Q32.32 stream publishing and CCUIMuteModule ring/mute integration

### Configuration {#audio-configuration}

- Enforces tiered Halo DSP1 + read-only CAL\_R gain caps, hard 0-permille cold-boot mute, and hardware reset on I2C fault
- Publishes 48 kHz Mach-timed 20 ms audio periods to audiomxd and supports USB-C UAC2 and voice-call dual-routing

### Procedure {#audio-procedure}

- Run host audio/voice regressions and verify cold-boot mute guard \(volume=0, muted=true, cs35Code=0\) on every live acceptance
- Validate ADSP power handshake, 48 kHz Safari WAV/AAC I/O timestamps, and Control Center mute toggle on device

### Development findings {#audio-findings}

- ADSP power-state 3 fast-path voting removed 1s polling delays; releasing amp digital mute only after first PCM prevents pops
- Aligning 20 ms audio timestamps to single-I/O Mach start time kept 48 kHz playback clock drift-free across Safari WAV/AAC

### Completion criteria {#audio-completion}

- ADSP + CS35L43 speaker output \(660 Hz verified\), 48 kHz CoreAudio clock, Control Center mute switch, and mute safety guard verified on device

### Current limits {#audio-limits}

- Audible speaker playback, call recording acoustics, and physical USB-C DAC listening are deferred during quiet-mode acceptance runs

### Next action {#audio-next_action}

- Complete audible speaker, speakerphone call-routing, and physical USB-C UAC2 DAC listening checks when audio output is permitted

### Evidence {#audio-evidence}

- `device`: [Verified 660 Hz speaker capture \(o1-2452cdfc\), 48 kHz WAV/AAC I/O timestamps \(o1-249ef44d\), CC mute toggle \(o1-241866d2\), and B73 0-permille mute guard](https://github.com/Lw5959/UniXNU-dijun/blob/5ce3fe88e6d8c87835e4569b9544858d1302ceeb/docs/audio-bringup.md)
  Command: <code>./idb perf show &amp;&amp; node tools/dijun_lan_media.mjs --check</code>. Revision: `799df437239f5786306fb473779e0bd087bd909d`.

## Power {#power}

`device-verified`

Components: `O1PmicRtcCharger`, `O1SensorHubCompass`, `O1ThermalGuard`.

### Hardware and dependencies {#power-inputs}

- XRING O1 PMIC RTC, SC6601A + SC8585 + BQ27Z561 HMAC battery gauge, and SensorHub 0xA3/0x6B 16-sensor subsystem
- iOS 27 native Battery Health &amp; Charging Settings UI and SoC thermal/DVFS guardrails

### Configuration {#power-configuration}

- Synchronizes PMIC RTC on boot/sleep and injects BQ27Z561 Max Capacity, Cycle Count, 80% Charge Limit, and Bypass Charging into Settings
- Batches SensorHub 0xA3/0x6B packets with mag-cal push confirmation and enforces L0-L4 thermal throttling without disabling protection

### Procedure {#power-procedure}

- Inspect native Settings -&gt; Battery -&gt; Battery Health &amp; Charging, PMIC RTC logs, SensorHub telemetry, and 20s AOD idle power
- Verify external power vs active battery charging separation and zero thermal runaway over sustained live runs

### Development findings {#power-findings}

- Eliminating O1\_PMIC\_RTC rc=-5 restored clean sleep alarm disarm and hardware AOD 1 Hz DOZE at 208 MHz / 0% GPU / +253 mA / 40 C
- SensorHub 0xA3/0x6B batching converged IRQ rates and confirmed mag-cal push \(push\_confirmed ok=1\) without 768 Hz storms

### Completion criteria {#power-completion}

- PMIC RTC sync, native Battery Health UI \(86% BQ27Z561\), SensorHub batching, and 40 C L0 AOD idle power verified on hardware

### Current limits {#power-limits}

- MiPD 9V/PPS fast-charge ramp below 80% SoC, 80% charge cutoff, and wireless pad charging require external accessories to verify

### Next action {#power-next_action}

- Test MiPD fast charger below 80% SoC, 80% cutoff transition, and wireless charging pad once accessories are connected

### Evidence {#power-evidence}

- `device`: [Batch 73 \(o1-267dbe6c\): PMIC RTC synced \(0 errors\), Battery Health UI live \(86% BQ27Z561\), AOD steady at 208 MHz / 0% GPU / 40 C / +253 mA](https://github.com/Lw5959/UniXNU-dijun/blob/5ce3fe88e6d8c87835e4569b9544858d1302ceeb/docs/dijun-b73-acceptance.md)
  Command: <code>./idb info &amp;&amp; ./idb perf show</code>. Revision: `799df437239f5786306fb473779e0bd087bd909d`.

## Image assembly {#packaging}

`device-verified`

Components: `O1SingleOsImage`, `O1TrustCache`.

### Hardware and dependencies {#packaging-inputs}

- Cache-free single-OS build directory targeting 96 MiB \(100,663,296 B\) boot\_b Android v4 image
- NativeDijunMetal.bundle, 7 Darwin framework bridge dylibs, native daemons, launchd plists, and Owner TrustCache v2

### Configuration {#packaging-configuration}

- Packages 55 TrustCache entries \(17,454,484 B bundle in Batch 73\) and verifies 100% CDHash registration before image assembly
- Restricts flashing strictly to boot\_b \(DIJUN\_BOOT\_SLOT=b\) with SHA-256 verification and zero cache reuse

### Procedure {#packaging-procedure}

- Run python3 -B tools/build\_dijun\_metal\_bundle.py --skip-mesa and python3 -B tools/prebuild\_kernel\_check.py
- Build with CCACHE\_DISABLE=1 SCCACHE\_DISABLE=1 DIJUN\_BOOT\_SLOT=b make board-single-os and verify boot\_b receipt

### Development findings {#packaging-findings}

- Cache-free builds with single-directory reuse eliminate stale object skew and keep total workspace footprint under the 300 GB budget
- Automated sandbox and TrustCache audits catch missing CDHashes or blocked IOKit services prior to flashing

### Completion criteria {#packaging-completion}

- Reproducible 100,663,296 B boot\_b image and 55-entry TrustCache bundle build cleanly and boot on live hardware

### Current limits {#packaging-limits}

- No proprietary Apple IPSW, dyld shared cache, keys, or decrypted O1 firmware are redistributed in the repository

### Next action {#packaging-next_action}

- Resolve DijunMonitor.app FBS launch error 4 \(codesign/entitlement alignment\) without affecting system services

### Evidence {#packaging-evidence}

- `device`: [Batch 73 \(o1-267dbe6c\): boot\_b 100,663,296 B \(SHA-256 4c4fa0fa...\), METAL\_BUNDLE\_OK pack=17454484 B trust\_entries=55, booted cleanly](https://github.com/Lw5959/UniXNU-dijun/blob/5ce3fe88e6d8c87835e4569b9544858d1302ceeb/docs/dijun-b73-acceptance.md)
  Command: <code>CCACHE_DISABLE=1 SCCACHE_DISABLE=1 DIJUN_BOOT_SLOT=b make board-single-os</code>. Revision: `799df437239f5786306fb473779e0bd087bd909d`.

## Diagnostics {#diagnostics}

`device-verified`

Components: `O1IdbV2`, `O1RamoopsConsole`.

### Hardware and dependencies {#diagnostics-inputs}

- DWC3 USB-C 480 Mbps dual Bulk transport \(transferErrors=0\) and native on-device dijun\_idb\_execd daemon
- Swift IDB v2 CLI, macOS Dijun Studio.app, and ramoops DBGC warm-reboot kernel console ring

### Configuration {#diagnostics-configuration}

- Exposes 28 IDB v2 capabilities including /bin/sh-free exec-out, FrontBoard app launch, open-url, doctor, dumpsys, screencap, and bugreport
- Seeds ramoops DBGC ring at 0xA0040000 for post-reboot kernel log recovery and hard-blocks destructive writes to /System

### Procedure {#diagnostics-procedure}

- Build and test host CLI via make idb-build &amp;&amp; make idb-test, then verify live USB session with ./idb doctor
- Collect live diagnostics via ./idb dumpsys all, ./idb logcat --source kernel, and ./idb bugreport

### Development findings {#diagnostics-findings}

- Replacing /bin/sh, uiopen, and /usr/bin/log dependencies with native Darwin APIs made exec-out, app launch, and open-url work on sealed 24A446
- oslog streaming fails on sealed 24A446 \(reason=4\) and now returns a clear diagnostic directing users to --source kernel/all

### Completion criteria {#diagnostics-completion}

- IDB v2 Phase 2 \(28 capabilities, doctor 6/6, bugreport 6/6, 1125-line kernel logcat\) and warm-reboot ramoops verified on device

### Current limits {#diagnostics-limits}

- logcat --source oslog remains constrained by sealed 24A446 OSLogEventStream entitlements; kernel/all sources provide full logs

### Next action {#diagnostics-next_action}

- Keep IDB v2 host CLI synchronized with standalone ../dijun-idb repo and monitor crash-free boot telemetry

### Evidence {#diagnostics-evidence}

- `device`: [Batch 73 \(o1-267dbe6c\): doctor 6/6 PASS \(28 caps\), exec-out/app launch/open-url OK, dumpsys 196 lines, bugreport 6/6 0 warnings, ramoops tail=65536B](https://github.com/Lw5959/UniXNU-dijun/blob/5ce3fe88e6d8c87835e4569b9544858d1302ceeb/docs/dijun-b73-acceptance.md)
  Command: <code>./idb doctor &amp;&amp; ./idb dumpsys all &amp;&amp; ./idb bugreport /tmp/bugreport.tar.gz</code>. Revision: `799df437239f5786306fb473779e0bd087bd909d`.

</div>
