# Xiaomi Pad 7 Ultra \(O80, XRING O1\) \(ayyy7128\)

[ayyy7128/UniXNU-jinghu](https://github.com/ayyy7128/UniXNU-jinghu)

<div v-pre>

Xiaomi Pad 7 Ultra \(jinghu / O80 / XRING O1 / Immortalis-G925 MC16\) running macOS 27.3 \(26C5035r, arm64e, 16 KiB CPU pages\) via Project Silicium multi-boot UEFI and UniXNU \(Boot 140 baseline\).

Source record: [porting.toml](https://github.com/ayyy7128/UniXNU-jinghu/blob/8c6f56125775a46091ab610b1026157391cfaeb1/porting.toml), `8c6f56125775a46091ab610b1026157391cfaeb1`.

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

Components: `ArmDTPlatform`, `XnuPrelink`, `AppleKeyStoreState`, `SoftwareAES`.

### Hardware and dependencies {#configuration-inputs}

- Xiaomi XRING O1 \(O80\), macOS 27.3 \(26C5035r\) arm64e 16 KiB profile, UniXNU-xring-o1-common, and NativeMaliMetal.

### Configuration {#configuration-configuration}

- schema\_version = 2; board.name = jinghu; board.soc = XRING O1; page\_size = 16384; Mac17,11 identity with hvg\_sysctl per-process vmm-present hiding.

### Procedure {#configuration-procedure}

- Apply patches/upstream/\*.patch and patches/xnu/\*.patch.
- Select jinghu\_macos\_defconfig and build kernel, NativeMaliMetalV2 bundle, and trustcache.

### Development findings {#configuration-findings}

- Prelink output requires inner Mach-O subtype @0x8008 patched from 0x80000002 to 0xC0000002 before arm64e POST sealing.
- Non-SEP macOS 27 requires vmm-present=1 for AMFI boot with hvg\_sysctl hiding for Apple ID, App Store, AirDrop, locationd, Maps, and Weather.

### Completion criteria {#configuration-completion}

- Board configuration, DTS, defconfig, and XNU patches build and boot to macOS 27.3 desktop.

### Current limits {#configuration-limits}

- No hardware Apple SEP; BAA attestation is unavailable and some Apple ID keychain credentials require re-authentication.

### Next action {#configuration-next_action}

- Keep board pins aligned with upstream UniXNU and NativeMaliMetal.

### Evidence {#configuration-evidence}

- `device`: [Boot 140 booted macOS 27.3 \(26C5035r\) on XiaoMi,Xring\_o1-o80-pad with SoftwareAES, AppleKeyStoreState, and hvg\_sysctl active.](https://github.com/ayyy7128/UniXNU-jinghu/blob/8c6f56125775a46091ab610b1026157391cfaeb1/board.toml)
  Command: <code>ioreg -rd1 -c IOPlatformExpertDevice | grep compatible &amp;&amp; uname -v</code>. Revision: `8dbf1fa9b58ef845ef46d8b6becab4a62fdb6a46`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Project Silicium multi-boot UEFI \(Mu-XringO1 v82\) embedding UniXNU.efi and DarwinBoot.efi.

### Configuration {#firmware-configuration}

- Loads \\EFI\\UniXNU\\unixnu.toml and payloads directly from UFS ESP \(sdc81, 512 MiB FAT32\) while preserving Android, Windows 11, and Linux entries.

### Procedure {#firmware-procedure}

- Build or flash Mu-jinghu-v82-macos.img to inactive boot slot and place Payloads + unixnu.toml on ESP.

### Development findings {#firmware-findings}

- Loading kernel and payloads from ESP bypasses the 96 MiB Android boot\_a/boot\_b partition size limit.

### Completion criteria {#firmware-completion}

- UEFI boots macOS 27.3 by default with 5s multi-boot menu and zero GPT modification.

### Current limits {#firmware-limits}

- Requires unlocked bootloader and Project Silicium UEFI in Mu-XringO1.

### Next action {#firmware-next_action}

- Maintain compatibility with O1 multiboot deployer UEFI validation rules.

### Evidence {#firmware-evidence}

- `device`: [UEFI v82 loaded Boot 140 kernel.macho \(148,504,576 B\), gpuaddon, and 36-hash trustcache directly from ESP.](https://github.com/ayyy7128/UniXNU-jinghu/blob/8c6f56125775a46091ab610b1026157391cfaeb1/configs/unixnu.toml.example)
  Command: <code>Boot Mu-jinghu-v82-macos.img -&gt; DarwinBoot.efi -&gt; Payloads/kernel.macho</code>. Revision: `8dbf1fa9b58ef845ef46d8b6becab4a62fdb6a46`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- XRING O1 10-core 3-cluster ARMv9.2 AMP CPU \(2x X925 + 4x A725 + 4x A520\), GIC-700, 24 MHz timebase.

### Configuration {#cpu-configuration}

- cpus=10 smp=1 armcpu-self-ipi=1 armcpu-edge=1 timebase-hz=24000000 timebase-user=1 platform-sleep=1.

### Procedure {#cpu-procedure}

- Compile XNU objects with -D\_\_ARM\_AMP\_\_=1 and boot with armcpu-edge=1 so all 10 CPUs complete ml\_cpu\_init\_completed\(\).

### Development findings {#cpu-findings}

- Enabling armcpu-edge=1 resolves the sched\_prim.c:8105 sleep panic \(pcs\_init\_completed=false\) and allows PSCI CPU\_OFF/CPU\_ON across all 9 secondary cores.

### Completion criteria {#cpu-completion}

- All 10 cores online, AMP Edge scheduling active, and PSCI CPU\_OFF/ON sleep-wake verified.

### Current limits {#cpu-limits}

- CPU DVFS relies on firmware/perf tiering rather than full Apple PMGR telemetry.

### Next action {#cpu-next_action}

- Tune AMP cluster thermal and frequency residency under sustained workloads.

### Evidence {#cpu-evidence}

- `device`: [Boot 140 verified hw.ncpu=10, hw.activecpu=10, and 6000 ms PSCI sleep-wake with cpu\_off\_fail=0.](https://github.com/ayyy7128/UniXNU-jinghu/blob/8c6f56125775a46091ab610b1026157391cfaeb1/drivers/JinghuPower/JinghuSleep.cpp)
  Command: <code>sysctl hw.ncpu hw.activecpu kern.jinghu_sleep_status</code>. Revision: `8dbf1fa9b58ef845ef46d8b6becab4a62fdb6a46`.

## Memory and DMA {#memory}

`device-verified`

Components: `RamBlock`.

### Hardware and dependencies {#memory-inputs}

- 12 GiB LPDDR5T dual-bank DRAM \(Bank 0 + Bank 1, excluding \[0xC0000000..0x100000000\) MMIO hole\).

### Configuration {#memory-configuration}

- owned\_memory\_size=0x1F4000000 with Bank 0 outside-ranges adopting \~9.35 GiB usable RAM; Normal-NC WC and FlushPoC applied across both DRAM banks.

### Procedure {#memory-procedure}

- Build dual-bank ADT with tools/build\_jinghu\_adt.py and apply patches/xnu/10-jinghu-pmap-dualbank-wc-flushpoc.patch.

### Development findings {#memory-findings}

- UniXNU PR \#465 extends Normal-NC write-combining to Bank 0 \(is\_dram\_addr\(pa\) \|\| pa\_valid\(pa\)\) and PR \#464 flushes dirty CPU cache lines to PoC on cache-attribute transitions.

### Completion criteria {#memory-completion}

- 9.35 GiB usable RAM verified stable under multi-app load and GPU/VDEC DMA.

### Current limits {#memory-limits}

- Memory reserved by TrustZone/firmware remains outside XNU ownership \(\~2.65 GiB\).

### Next action {#memory-next_action}

- Audit Bank 0 DMA coherency with any newly enabled peripherals.

### Evidence {#memory-evidence}

- `device`: [Boot 140 booted 9.35 GiB dual-bank RAM with pmap PR \#464/\#465 active and 0 Mali/DMA faults.](https://github.com/ayyy7128/UniXNU-jinghu/blob/8c6f56125775a46091ab610b1026157391cfaeb1/patches/xnu/10-jinghu-pmap-dualbank-wc-flushpoc.patch)
  Command: <code>sysctl hw.memsize &amp;&amp; dmesg | grep JINGHU_HB</code>. Revision: `8dbf1fa9b58ef845ef46d8b6becab4a62fdb6a46`.

## Storage and root {#storage}

`device-verified`

Components: `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- UFS 4.1 LUN2 sdc83 \(88.96 GiB\) for SHNGROOT v2 + 64 GiB persistent APFS Data, and fenced sdc81 ESP.

### Configuration {#storage-configuration}

- xring-ufs-data=2 xring-ufs-esp=1 native-source-storage=1 apfs-boot-shim=1; zero GPT modification.

### Procedure {#storage-procedure}

- Write SHNGROOT v2 + Data seed to sdc83 and use tools/macos\_ota\_esp\_fat32.pl for verified ESP OTA updates.

### Development findings {#storage-findings}

- Hardware-fenced ESP window enables safe in-OS Wi-Fi OTA flashing of kernel.macho, gpuaddon, and trustcache with 100% SHA-256 readback verification.

### Completion criteria {#storage-completion}

- Persistent APFS Data, VerifiedRoot mount, and in-OS ESP OTA updates verified.

### Current limits {#storage-limits}

- Shares the third-OS partition slot \(sdc83\) mutually exclusively with Linux.

### Next action {#storage-next_action}

- Preserve SHNGROOT/SHNGDATA split compatibility for in-place macOS upgrades.

### Evidence {#storage-evidence}

- `device`: [Boot 140 OTA write and readback SHA-256 verification passed 100% across kernel.macho, gpuaddon, and trustcache.](https://github.com/ayyy7128/UniXNU-jinghu/blob/8c6f56125775a46091ab610b1026157391cfaeb1/tools/macos_ota_esp_fat32.pl)
  Command: <code>sudo perl macos_ota_esp_fat32.pl --verify /dev/rdisk4 EFI/UniXNU/Payloads/kernel.macho /tmp/kernel.macho</code>. Revision: `8dbf1fa9b58ef845ef46d8b6becab4a62fdb6a46`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- 3200x2136 120Hz Dual-DSI2 OLED panel, DPU TBU zero-copy scanout, 14-bit DBV backlight, SensorHub stk3bcx ALS.

### Configuration {#display-configuration}

- vsync=120 vsync-fixed=1 als=1; RT pri=81 DPU TBU presenter with transient-failure last-frame hold; CoreBrightness ALS loop.

### Procedure {#display-procedure}

- Build libNativeLegacyDisplay.late.a and libJinghuSourceStorage.a with JinghuDisplayPerf, JinghuAls, and ShengAlsHidService.

### Development findings {#display-findings}

- SensorHub stk3bcx ALS drives native CoreBrightness smoothly across 0-800 lux; DPU TBU last-frame hold prevents transient black flashes under load.

### Completion criteria {#display-completion}

- 120Hz desktop scanout, native brightness slider, and ALS auto-brightness verified on hardware.

### Current limits {#display-limits}

- First-boot pre-login screen can still show a black wallpaper and omit automatic on-screen keyboard popup; USB-C DP external output remains staged \(jinghu-dp-auto=0\).

### Next action {#display-next_action}

- Investigate pre-login WindowServer wallpaper/accessibility keyboard initialization and test USB-C DP dual display.

### Evidence {#display-evidence}

- `device`: [120Hz OLED scanout active \(dpu=4763\) and CoreBrightness ALS loop verified \(0 lux -&gt; 64.5 nits, 800 lux -&gt; 361.8 nits, 10 lux -&gt; 200.8 nits\).](https://github.com/ayyy7128/UniXNU-jinghu/blob/8c6f56125775a46091ab610b1026157391cfaeb1/drivers/JinghuPower/JinghuAls.cpp)
  Command: <code>sysctl kern.jinghu_als_inject &amp;&amp; dmesg | grep JINGHU_HB</code>. Revision: `8dbf1fa9b58ef845ef46d8b6becab4a62fdb6a46`.

## Input {#input}

`device-verified`

### Hardware and dependencies {#input-inputs}

- Goodix 7997F SPI9 10-finger touch + Xiaomi Focus Pen M80P \(TLV 0x5A\), Nanosic WN8030 Pogo keyboard/trackpad, Goodix 3956 side Touch ID, Hall lid sensor, SPMI buttons.

### Configuration {#input-configuration}

- touch-hid=1 touch=4 offline-hid-input=1 offline-key-events=1; /private/var/ngpu/libexec union mount for jinghu-biometricd.

### Procedure {#input-procedure}

- Build touch/pen/Pogo/ACM drivers into kernel and deploy jinghu-biometricd + JinghuPenHud.swift.

### Development findings {#input-findings}

- Restoring kern\_exec.o union mount in Boot 139-140 restored native BiometricKit Policy 1 &amp; Policy 2 \(KofN type=7\) with 2 enrolled fingerprints.

### Completion criteria {#input-completion}

- Multi-touch, 4096-level stylus + magnetic dock HUD, Pogo keyboard/trackpad, Hall lid, buttons, and native Touch ID verified.

### Current limits {#input-limits}

- Pre-login on-screen accessibility keyboard still fails to auto-pop on cold boot.

### Next action {#input-next_action}

- Debug pre-login Accessibility virtual keyboard launch before user login.

### Evidence {#input-evidence}

- `device`: [Boot 140 verified /private/var/ngpu/libexec bindfs union mount and bioutil -c reported User 501: 2 biometric template\(s\).](https://github.com/ayyy7128/UniXNU-jinghu/blob/8c6f56125775a46091ab610b1026157391cfaeb1/drivers/MinimalAppleACM/MinimalAppleACMRegistry.c)
  Command: <code>mount | grep libexec &amp;&amp; bioutil -c</code>. Revision: `8dbf1fa9b58ef845ef46d8b6becab4a62fdb6a46`.

## GPU {#gpu}

`device-verified`

### Hardware and dependencies {#gpu-inputs}

- Immortalis-G925 MC16 \(Mali CSF v13\), Mesa Panfrost Valhall compiler, NativeMaliMetalV2, and VC9000D hardware video decoder.

### Configuration {#gpu-configuration}

- xring-mali=1 gpu-addon=1 gpu-bundle-system=1 mali-native-v2=1; TILER\_OOM 128 MiB growth, AFBC 16x16, hardware CSF reset recovery.

### Procedure {#gpu-procedure}

- Apply patches/upstream/NativeMaliMetal-jinghu-macos27.patch and run tools/build\_jinghu\_mali\_metal\_bundle.py.

### Development findings {#gpu-findings}

- Enabling VS/FS buffer VA table materialization at SRT slot 31 eliminated Weather VFX Cmp missing SSA operand shader compile errors, and VC9000D decoded 4K 10-bit HEVC at 71 FPS and 40/40 AVAssetReader frames with 0 timeouts.

### Completion criteria {#gpu-completion}

- Hardware-accelerated WindowServer/desktop/apps and 4K 10-bit video decode verified with 0 Mali hardware faults.

### Current limits {#gpu-limits}

- Weather app still exhibits block artifacts and Maps 3D VectorKit still renders black on device despite zero kernel Mali faults.

### Next action {#gpu-next_action}

- Trace Weather VFX and Maps VectorKit render passes in NativeMaliMetalV2 and Panfrost Valhall.

### Evidence {#gpu-evidence}

- `device`: [Boot 140 loaded NativeMaliMetalV2 \(11,789,940 B\) with mali sub=10027 flt=0 and 0 V2\_ERR in Weather foreground.](https://github.com/ayyy7128/UniXNU-jinghu/blob/8c6f56125775a46091ab610b1026157391cfaeb1/drivers/NativeMaliMetal/NativeMaliMetalV2_macos27.mm)
  Command: <code>dmesg | grep JINGHU_HB</code>. Revision: `8dbf1fa9b58ef845ef46d8b6becab4a62fdb6a46`.

## Network {#network}

`device-verified`

### Hardware and dependencies {#network-inputs}

- PCIe1 MediaTek MT6639 Wi-Fi 7 \(en0\), software AWDL \(awdl0\), and UART3 4Mbps MT6639 Bluetooth \(/dev/cu.BLTH\).

### Configuration {#network-configuration}

- ethernet=1 xring-pcie=1 wifi-hw-csum=0 bluetooth=1 awdl=1 vmm-hide=wifip2pd,sharingd,rapportd.

### Procedure {#network-procedure}

- Extract MT6639 firmware from device Android /vendor/firmware and deploy Type-0 bluetoothd + AirDrop/IDS compat dylibs.

### Development findings {#network-findings}

- MT6639 sustains 1201 Mbps 5GHz/80MHz links, airportd scans 25-28 APs, awdl0 comes UP/RUNNING with rapportd hooks, and hvg\_sysctl hides VM state from locationd/geod/wifip2pd.

### Completion criteria {#network-completion}

- Wi-Fi 7, Bluetooth \(audio + BLE stylus\), and AWDL AirDrop stack verified on hardware.

### Current limits {#network-limits}

- Wi-Fi geolocation requires real router BSSIDs \(randomized mobile hotspots are absent from Apple's location database\).

### Next action {#network-next_action}

- Test multi-device AirDrop transfer throughput and real-router Wi-Fi geolocation.

### Evidence {#network-evidence}

- `device`: [en0 linked at 1201.0 Mbps \(5g157/80, 25 cached scan APs\), awdl0 UP/RUNNING, and locationd logged 0 guest-device bypasses.](https://github.com/ayyy7128/UniXNU-jinghu/blob/8c6f56125775a46091ab610b1026157391cfaeb1/drivers/JinghuWifi/JinghuAwdlGlue.cpp)
  Command: <code>sudo wdutil info &amp;&amp; ifconfig awdl0</code>. Revision: `8dbf1fa9b58ef845ef46d8b6becab4a62fdb6a46`.

## Audio {#audio}

`device-verified`

### Hardware and dependencies {#audio-inputs}

- HiFi5 ADSP, 8x Halo DSP speakers \(4x CS35L43 + 4x CS35L45\), and CS47L92 codec on I2C2 0x1A with 4-mic TDM9 capture.

### Configuration {#audio-configuration}

- 38 RevA silicon errata patches, FLL1HJ locked to AIF1 LRCLK 48kHz, TDM9 4x32-bit 128 BCPF, ShengAudio HAL plugin.

### Procedure {#audio-procedure}

- Build JinghuAudio.cpp + JinghuHaloDsp.c and install ShengAudio.driver in gpuaddon.

### Development findings {#audio-findings}

- POST\_PMU IN\_VU latch unmuting plus FLL1HJ lock enabled balanced full-duplex 4-mic capture concurrently with 8-speaker playback.

### Completion criteria {#audio-completion}

- Full-duplex 8-speaker output and 4-mic array input verified on hardware.

### Current limits {#audio-limits}

- Spatial audio head-tracking is not implemented.

### Next action {#audio-next_action}

- Refine acoustic echo cancellation tuning for voice calls.

### Evidence {#audio-evidence}

- `device`: [CS47L92 locked FLL1HJ \(fll1=1, irq2=0x0100, in\_sts=0x000f\), capturing 218/218 periods with balanced 4-mic peaks \[105,181,96,88\].](https://github.com/ayyy7128/UniXNU-jinghu/blob/8c6f56125775a46091ab610b1026157391cfaeb1/drivers/JinghuAudio/JinghuAudio.cpp)
  Command: <code>Verify CS47L92 TDM9 4-mic capture and 8-speaker Halo DSP playback (Boot 137d-140)</code>. Revision: `8dbf1fa9b58ef845ef46d8b6becab4a62fdb6a46`.

## Power {#power}

`device-verified`

### Hardware and dependencies {#power-inputs}

- SC8577 2:1 charge pump \(65W/120W Mi-PPS\), fuel gauge, SPMI PMIC RTC &amp; power button, GPIO0 Hall lid &amp; FP wake IRQ.

### Configuration {#power-configuration}

- platform-sleep=1 armcpu-edge=1; GPIO0 SPI 183 armed for Hall lid \(GPIO\_010\) and FP/power touch \(GPIO\_005\), SPMI power key bit 5 \(0x20\), WillPowerOn Full-Wake unblank.

### Procedure {#power-procedure}

- Build JinghuBattery, JinghuSleep, and JinghuButtons; verify 6s sleep cycle via kern.jinghu\_sleep\_wake\_after=6.

### Development findings {#power-findings}

- 65W Xiaomi Mi-PPS charger achieved 55.1W steady pumping \(17.24V/3.20A, +5853mA @ 34.5C\); fixing power-key mask \(0x10-&gt;0x20\) and WillPowerOn unblank completed true platform sleep.

### Completion criteria {#power-completion}

- Battery telemetry, 65W charge-pump fast charging, PMIC RTC persistence, and 10-core true platform sleep verified.

### Current limits {#power-limits}

- Deep SoC power-gating beyond PSCI CPU\_OFF + WFI is not yet implemented.

### Next action {#power-next_action}

- Measure long-duration overnight idle drain in platform-sleep.

### Evidence {#power-evidence}

- `device`: [Boot 140 verified entries=1, phase=5, asleep\_ms=6000, by=timer, intid=183, cpu\_off\_fail=0 with 10/10 CPUs resumed.](https://github.com/ayyy7128/UniXNU-jinghu/blob/8c6f56125775a46091ab610b1026157391cfaeb1/drivers/JinghuPower/JinghuSleep.cpp)
  Command: <code>sudo sysctl -w kern.jinghu_sleep_wake_after=6 &amp;&amp; sudo pmset sleepnow &amp;&amp; sysctl kern.jinghu_sleep_status</code>. Revision: `8dbf1fa9b58ef845ef46d8b6becab4a62fdb6a46`.

## Image assembly {#packaging}

`device-verified`

### Hardware and dependencies {#packaging-inputs}

- Cross-compiled XNU kernel.macho, dual-bank kernel.macho.adt, NGPUADD2 kernel.macho.gpuaddon, 4-module trustcache, and O1-macOSPack release spec.

### Configuration {#packaging-configuration}

- o1\_macospack\_v1 compliant zip layout with SHA256SUMS.txt, dynamic LBA unixnu.toml template, zero Apple IPSW/OEM firmware blobs, and clean OOBE gate.

### Procedure {#packaging-procedure}

- Assemble ESP payloads and validate with o1\_multiboot\_deployer scripts/make\_pack.py --device jinghu.

### Development findings {#packaging-findings}

- Merging all 36 engineering CDHashes into the 4-module trustcache preserves Touch ID, Bluetooth, audio HAL, Metal bundle, and Apple service compat dylibs together.

### Completion criteria {#packaging-completion}

- Reproducible O1-macOSPack zip passes check\_macospack\(\) and boots on hardware.

### Current limits {#packaging-limits}

- Users must supply their own official UniversalMac\_27.3\_26C5035r\_Restore.ipsw and device Android firmware.

### Next action {#packaging-next_action}

- Publish O1-macOSPack-jinghu-27.3\_26C5035r-v1.0.0.zip on GitHub Releases.

### Evidence {#packaging-evidence}

- `device`: [Built, sealed, merged 36 TrustCache CDHashes, and verified Boot 140 payloads live on jinghu.](https://github.com/ayyy7128/UniXNU-jinghu/blob/8c6f56125775a46091ab610b1026157391cfaeb1/tools/build_jinghu_mali_metal_bundle.py)
  Command: <code>python3 tools/build_jinghu_mali_metal_bundle.py &amp;&amp; perl tools/macos_ota_esp_fat32.pl --verify ...</code>. Revision: `8dbf1fa9b58ef845ef46d8b6becab4a62fdb6a46`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- 0xA0040000 persistent RAMOOPS console, sysctl telemetry \(sleep/ALS/FP/NPU/DP\), and JinghuStatus.app menu-bar companion.

### Configuration {#diagnostics-configuration}

- violin\_ramoops=1 with automatic DBGC header self-healing in JinghuSleep.cpp and live kern.jinghu\_ramoops\_tail readout.

### Procedure {#diagnostics-procedure}

- Inspect kern.jinghu\_ramoops\_tail after panic/reboot and monitor hardware telemetry via JinghuStatus.app.

### Development findings {#diagnostics-findings}

- RAMOOPS header self-healing reliably captures early kernel panics even after hard 0% battery cutoffs; VIP9000 NPU Stage 3 RO telemetry reports vring CRC=0x501bd0a6.

### Completion criteria {#diagnostics-completion}

- Persistent RAMOOPS, live sysctl diagnostics, and JinghuStatus.app verified on hardware.

### Current limits {#diagnostics-limits}

- VIP9000 NPU Stage 4/5 NNRT compute execution is still in progress.

### Next action {#diagnostics-next_action}

- Add NPU M3 firmware power-domain bringup for Stage 4/5 inference.

### Evidence {#diagnostics-evidence}

- `device`: [Boot 140 verified healthy RAMOOPS header \(sig=0x43474244\), live sysctl telemetry, and JinghuStatus.app menu-bar daemon.](https://github.com/ayyy7128/UniXNU-jinghu/blob/8c6f56125775a46091ab610b1026157391cfaeb1/scripts/status/JinghuStatus.swift)
  Command: <code>sysctl kern.jinghu_ramoops_tail kern.jinghu_fp_status kern.jinghu_sleep_status</code>. Revision: `8dbf1fa9b58ef845ef46d8b6becab4a62fdb6a46`.

</div>
