# Xiaomi Pad 7S Pro 12.5 \(O81A, XRING O1\) \(ayyy7128\)

[ayyy7128/UniXNU-violin](https://github.com/ayyy7128/UniXNU-violin)

<div v-pre>

Xiaomi Pad 7S Pro 12.5 \(violin / O81A / XRING O1 / Immortalis-G925 MC16 / Video-mode LCD\) early macOS 27.3 \(26C5035r, arm64e, 16 KiB pages\) bring-up via Project Silicium multi-boot UEFI and UniXNU \(Boot 1 collaborative baseline\).

Source record: [porting.toml](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/porting.toml), `e5f9a60f6d115d9f936d0d5494c0443564808709`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `host-verified` |
| [CPU and interrupts](#cpu) | `host-verified` |
| [Memory and DMA](#memory) | `host-verified` |
| [Storage and root](#storage) | `host-verified` |
| [Display](#display) | `host-verified` |
| [Input](#input) | `implemented` |
| [GPU](#gpu) | `host-verified` |
| [Network](#network) | `host-verified` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `host-verified` |
| [Diagnostics](#diagnostics) | `host-verified` |

## Configuration {#configuration}

`host-verified`

Components: `ArmDTPlatform`, `XnuPrelink`, `AppleKeyStoreState`, `SoftwareAES`.

### Hardware and dependencies {#configuration-inputs}

- Xiaomi XRING O1 \(O81A\), macOS 27.3 \(26C5035r\) arm64e 16 KiB profile, UniXNU-xring-o1-common, and NativeMaliMetal.

### Configuration {#configuration-configuration}

- schema\_version = 2; board.name = violin; board.soc = XRING O1; page\_size = 16384; Mac17,11 identity with dynamic RAM sizing \(8/12/16 GiB SKUs\).

### Procedure {#configuration-procedure}

- Apply patches/upstream/\*.patch and patches/xnu/\*.patch.
- Select violin\_macos\_defconfig and build via tools/build\_violin\_boot1.sh.

### Development findings {#configuration-findings}

- Isolated violin XNU build links cleanly without any cross-board OLED/touch/audio contamination from jinghu or dijun.

### Completion criteria {#configuration-completion}

- Board definition, DTS, defconfig, XNU patches, and Boot 1 kernel.macho + ADT build cleanly on Linux/WSL2.

### Current limits {#configuration-limits}

- Initial Boot 1 baseline; touch, audio, and USB-C Host bring-up are under active collaborative hardware testing.

### Next action {#configuration-next_action}

- Integrate Novatek NT36536 touch HID driver and USB-C xHCI diagnostics from on-device testing.

### Evidence {#configuration-evidence}

- `host`: [Built and audited Boot 1 kernel.macho \(147,816,448 B\) and kernel.macho.adt \(22,764 B\) with zero cross-board markers.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/tools/build_violin_boot1.sh)
  Command: <code>bash tools/build_violin_boot1.sh</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## Firmware and boot {#firmware}

`host-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Project Silicium multi-boot UEFI \(Mu-violin-v84-oled-macos.img\) with O1DynamicRam and DarwinBoot.

### Configuration {#firmware-configuration}

- Loads \\EFI\\UniXNU\\unixnu.toml, Payloads/kernel.macho, and Payloads/scratch-data.img directly from UFS ESP.

### Procedure {#firmware-procedure}

- Flash Mu-violin-v84-oled-macos.img to inactive boot slot and stage Payloads + unixnu.toml on ESP.

### Development findings {#firmware-findings}

- DarwinDynamicHighWindowSize automatically scales high-RAM window for 8 GiB / 12 GiB / 16 GiB violin SKUs.

### Completion criteria {#firmware-completion}

- UEFI payload layout, unixnu.toml entries, and ADT generation verified.

### Current limits {#firmware-limits}

- Requires unlocked bootloader and Project Silicium UEFI from Mu-XringO1.

### Next action {#firmware-next_action}

- Collect on-device boot logs and ramoops across 8/12/16 GiB violin SKUs.

### Evidence {#firmware-evidence}

- `host`: [Generated violin kernel.macho.adt \(22,764 B\) and verified unixnu.toml args &lt; 1000 B with initrd = Payloads/scratch-data.img.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/configs/unixnu.toml.example)
  Command: <code>python3 tools/build_violin_adt.py</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## CPU and interrupts {#cpu}

`host-verified`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- XRING O1 10-core 3-cluster ARMv9.2 AMP CPU, GIC-700, 24 MHz timebase.

### Configuration {#cpu-configuration}

- cpus=10 smp=1 armcpu-self-ipi=1 timebase-hz=24000000 timebase-user=1.

### Procedure {#cpu-procedure}

- Configure 10-CPU topology in dts/violin.dts and link ArmCpu archive into Boot 1 kernel.

### Development findings {#cpu-findings}

- Matches verified XRING O1 SMP configuration shared with UniXNU-jinghu and UniXNU-dijun.

### Completion criteria {#cpu-completion}

- 10-core SMP topology compiled into violin DTS and Boot 1 kernel.

### Current limits {#cpu-limits}

- Awaiting on-device sysctl hw.activecpu capture on violin hardware.

### Next action {#cpu-next_action}

- Verify 10/10 CPUs online and port armcpu-edge + platform-sleep after Boot 1 bring-up.

### Evidence {#cpu-evidence}

- `host`: [Compiled 10-CPU violin DTS into kernel.macho.adt cleanly.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/dts/violin.dts)
  Command: <code>python3 tools/build_violin_adt.py</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## Memory and DMA {#memory}

`host-verified`

Components: `RamBlock`.

### Hardware and dependencies {#memory-inputs}

- LPDDR5T 8/12/16 GiB RAM SKUs on Xiaomi Pad 7S Pro with dynamic high-window sizing.

### Configuration {#memory-configuration}

- owned\_memory\_size=0x1F4000000 default fallback; dynamically resized by DarwinBoot for 8/12/16 GiB SKUs.

### Procedure {#memory-procedure}

- Generate ADT with tools/build\_violin\_adt.py and apply pmap Normal-NC write-combining patch.

### Development findings {#memory-findings}

- Dynamic RAM window avoids hardcoding a single SKU memory ceiling.

### Completion criteria {#memory-completion}

- Memory map, pmap WC patch, and dynamic RAM ADT verified on host.

### Current limits {#memory-limits}

- Awaiting live hw.memsize confirmation across 8/12/16 GiB SKUs.

### Next action {#memory-next_action}

- Confirm Bank 1 + Bank 0 usable RAM sizing on live violin hardware.

### Evidence {#memory-evidence}

- `host`: [ADT generated with dynamic RAM sizing and 64 excluded/outside ranges.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/board.toml)
  Command: <code>python3 tools/build_violin_adt.py</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## Storage and root {#storage}

`host-verified`

Components: `VerifiedRoot`, `RamBlock`.

### Hardware and dependencies {#storage-inputs}

- UFS 4.1 LUN2 \(4096 B LBA\) dedicated macOS partition \(unixnu/linux\) and 4096 B FAT32 ESP.

### Configuration {#storage-configuration}

- xring-ufs-data=2 xring-ufs-esp=1 native-source-storage=1 apfs-boot-shim=1; 6-layer hardware write fencing via JinghuShngPartition.h.

### Procedure {#storage-procedure}

- Build libViolinSourceStorage.a with IOStorageFamily PAC vtable audit against 26C5035r kernelcache.

### Development findings {#storage-findings}

- Dynamic GPT partition lookup supports 256 GB / 512 GB / 1 TB violin UFS layouts without hardcoding LBAs.

### Completion criteria {#storage-completion}

- PAC-audited UFS storage stack and VerifiedRoot binding linked into Boot 1 kernel.

### Current limits {#storage-limits}

- Requires live verification of SHNGROOT + persistent SHNGDATA mount on violin.

### Next action {#storage-next_action}

- Validate full SHNGROOT + clean OOBE scratch-data.img first boot on violin hardware.

### Evidence {#storage-evidence}

- `host`: [Passed 26C5035r IOStorageFamily PAC vtable audit and built libViolinSourceStorage.a.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/tools/build_violin_source_storage.py)
  Command: <code>python3 tools/build_violin_source_storage.py --tree $TREE</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## Display {#display}

`host-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- 12.5-inch 3200x2136 Video-mode LCD panel on Xiaomi Pad 7S Pro \(FB 0x29BFF000\).

### Configuration {#display-configuration}

- vsync=120 vsync-fixed=1 early-retire=1; Video-mode LCD safe presenter excluding all OLED DSI-CMD sequences.

### Procedure {#display-procedure}

- Build libNativeLegacyDisplay.late.a and libViolinSourceStorage.a via tools/build\_violin\_legacy\_display.py and tools/build\_violin\_source\_storage.py.

### Development findings {#display-findings}

- Boot 1 binary audit verified VIOLIN\_DPU / VIOLIN\_BL / VIOLIN\_FASTFB present and zero JINGHU\_OLED / JINGHU\_DPU\_TBU symbols.

### Completion criteria {#display-completion}

- Video-mode LCD display presenter and backlight driver linked into Boot 1 kernel.

### Current limits {#display-limits}

- Awaiting on-device 120Hz/144Hz panel timing and backlight calibration logs.

### Next action {#display-next_action}

- Verify live frame pacing and backlight curve on violin hardware.

### Evidence {#display-evidence}

- `host`: [Compiled ViolinDisplayPerf and verified VIOLIN\_DPU / VIOLIN\_BL markers in linked Boot 1 kernel.macho.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/drivers/ViolinDisplay/ViolinDisplayPerf.cpp)
  Command: <code>python3 tools/build_violin_legacy_display.py --tree $TREE</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## Input {#input}

`implemented`

### Hardware and dependencies {#input-inputs}

- SPMI physical buttons, NativeHidInput bridge, and Novatek NT36536 touch controller \(collaborative bring-up\).

### Configuration {#input-configuration}

- offline-key-events=1 offline-hid-input=1 offline-hid-home=1 touch=0 \(Boot 1 safe default until NT36536 driver lands\).

### Procedure {#input-procedure}

- Keep touch stubbed cleanly in ViolinBoardStubs.cpp while integrating NT36536 SPI/HID driver.

### Development findings {#input-findings}

- NativeHidInput and SPMI button driver compile and link cleanly with 26C5035r IOHIDFamily PAC audit.

### Completion criteria {#input-completion}

- NativeHidInput bridge and SPMI buttons ready; NT36536 touch integration in progress.

### Current limits {#input-limits}

- Touchscreen input is disabled in Boot 1 until NT36536 driver is merged and tested on device.

### Next action {#input-next_action}

- Merge collaborative Novatek NT36536 touch driver and enable touch-hid=1 touch=1.

### Evidence {#input-evidence}

- `host`: [Passed 26C5035r IOHIDFamily PAC vtable audit for NativeHidInput and linked ViolinButtons.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/drivers/ViolinPower/NativeHidInput.cpp)
  Command: <code>python3 tools/build_violin_legacy_display.py --tree $TREE</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## GPU {#gpu}

`host-verified`

### Hardware and dependencies {#gpu-inputs}

- Immortalis-G925 MC16 \(Mali CSF v13\), NativeMaliMetalV2, and VC9000D hardware video decoder.

### Configuration {#gpu-configuration}

- xring-mali=1 gpu-addon=1 gpu-bundle-system=1 mali-native-v2=1.

### Procedure {#gpu-procedure}

- Link XringMaliCsf and JinghuVdecMedia into Boot 1 kernel and pair with XRING O1 NativeMaliMetalV2 gpuaddon.

### Development findings {#gpu-findings}

- GROUP\_RECOVERED hardware CSF reset path and VC9000D decode symbols verified in Boot 1 kernel.

### Completion criteria {#gpu-completion}

- Mali-G925 CSF kernel driver and VC9000D bridge linked cleanly.

### Current limits {#gpu-limits}

- Awaiting live desktop GPU &amp; VDEC validation on violin hardware.

### Next action {#gpu-next_action}

- Verify WindowServer 120Hz GPU acceleration and 0 Mali faults on live violin.

### Evidence {#gpu-evidence}

- `host`: [Linked XringMaliCsf and verified GROUP\_RECOVERED symbol present in Boot 1 kernel.macho.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/drivers/XringMaliCsf/JinghuMaliCsf.cpp)
  Command: <code>bash tools/build_violin_boot1.sh</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## Network {#network}

`host-verified`

### Hardware and dependencies {#network-inputs}

- PCIe1 MediaTek MT6639 Wi-Fi 7 \(en0\) and UART3 4Mbps MT6639 Bluetooth.

### Configuration {#network-configuration}

- ethernet=1 xring-pcie=1 wifi-hw-csum=0 bluetooth=1.

### Procedure {#network-procedure}

- Compile XringPcie, XringWifiNet, JinghuWifiGlue, JinghuBtUart, and JinghuBtTty via tools/build\_violin\_legacy\_display.py.

### Development findings {#network-findings}

- XRING\_MT6639 markers verified in Boot 1 kernel binary.

### Completion criteria {#network-completion}

- MT6639 Wi-Fi 7 and Bluetooth kernel drivers linked into Boot 1 kernel.

### Current limits {#network-limits}

- Awaiting on-device association and SSH/OTA verification on violin.

### Next action {#network-next_action}

- Verify en0 Wi-Fi 7 link and SSH/OTA loop on live violin.

### Evidence {#network-evidence}

- `host`: [Verified XRING\_MT6639 Wi-Fi/BT drivers linked cleanly into Boot 1 kernel.macho.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/drivers/JinghuWifi/JinghuWifiGlue.cpp)
  Command: <code>bash tools/build_violin_boot1.sh</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Xiaomi Pad 7S Pro speaker amplifier and ADSP topology \(pending violin DTS audit\).

### Configuration {#audio-configuration}

- Audio hardware probes cleanly stubbed in Boot 1 to avoid cross-board PA bus collisions.

### Procedure {#audio-procedure}

- Keep audio stubbed until violin DTS PA addresses and firmware blobs are verified on hardware.

### Development findings {#audio-findings}

- Zero jinghu/dijun CS35L45/CS35L43 symbols present in Boot 1 kernel.

### Completion criteria {#audio-completion}

- Safe stub isolation verified; native audio bring-up not yet started.

### Current limits {#audio-limits}

- No speaker or microphone audio in Boot 1.

### Next action {#audio-next_action}

- Audit violin DTS speaker PA topology and port Halo DSP audio driver.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- Dual-parallel battery fuel gauge \(read-only\), SPMI PMIC buttons/RTC, DWC3 USB-C xHCI \(GPIO7\[14\]\).

### Configuration {#power-configuration}

- usb=1; strictly read-only battery telemetry in Boot 1 \(no charge-pump writes\).

### Procedure {#power-procedure}

- Compile ViolinBattery, ViolinButtons, and PAC-audited JinghuUsbXhci into Boot 1 kernel.

### Development findings {#power-findings}

- Boot 1 binary audit verified VIOLIN\_BATT / VIOLIN\_BTN present and zero SC8577/SC8585/NU1652 markers.

### Completion criteria {#power-completion}

- Read-only battery, buttons, and USB-C xHCI linked; USB diagnostics under active collaborative testing.

### Current limits {#power-limits}

- Fast-charge pump control and platform-sleep not yet enabled on violin.

### Next action {#power-next_action}

- Merge collaborative USB diagnostic patch and verify live xHCI enumeration on violin.

### Evidence {#power-evidence}

- `host`: [Passed 26C5035r AppleUSBXHCI PAC vtable audit and linked ViolinBattery + ViolinButtons.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/drivers/ViolinUsb/JinghuUsbXhci.cpp)
  Command: <code>python3 tools/build_violin_legacy_display.py --tree $TREE</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## Image assembly {#packaging}

`host-verified`

### Hardware and dependencies {#packaging-inputs}

- Boot 1 kernel.macho, violin kernel.macho.adt, unixnu.toml, and XRING O1 gpuaddon/trustcache.

### Configuration {#packaging-configuration}

- Isolated violin build pipeline targeting out/violin/macos-27.3-26C5035r with @0x8008 patch and arm64e POST sealing.

### Procedure {#packaging-procedure}

- Run tools/build\_violin\_boot1.sh and stage payloads to ESP.

### Development findings {#packaging-findings}

- Reproducible Boot 1 kernel.macho and ADT build end-to-end without touching jinghu or dijun trees.

### Completion criteria {#packaging-completion}

- Boot 1 build and audit scripts verified on Linux/WSL2.

### Current limits {#packaging-limits}

- O1-macOSPack-violin release zip will be published after Boot 1 live hardware verification.

### Next action {#packaging-next_action}

- Publish O1-macOSPack-violin-27.3\_26C5035r once touch and USB bring-up are verified on hardware.

### Evidence {#packaging-evidence}

- `host`: [Completed full 6-step Boot 1 build, @0x8008 patch, arm64e POST seal, and binary audit.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/tools/build_violin_boot1.sh)
  Command: <code>bash tools/build_violin_boot1.sh</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## Diagnostics {#diagnostics}

`host-verified`

### Hardware and dependencies {#diagnostics-inputs}

- 0xA0040000 persistent RAMOOPS console and VIP9000 MP6 NPU Stage 3 read-only telemetry.

### Configuration {#diagnostics-configuration}

- violin\_ramoops=1 xring-wdt-kick=1; diag entry with 90s auto-reboot for headless ramoops capture.

### Procedure {#diagnostics-procedure}

- Boot diag entry if early panic occurs and inspect 0xA0040000 RAMOOPS buffer.

### Development findings {#diagnostics-findings}

- RAMOOPS patch and NPU read-only telemetry linked cleanly into Boot 1 kernel.

### Completion criteria {#diagnostics-completion}

- RAMOOPS console and diag boot entry ready for on-device bring-up.

### Current limits {#diagnostics-limits}

- Awaiting first on-device ramoops/dmesg log capture from violin.

### Next action {#diagnostics-next_action}

- Collect live violin boot logs to guide NT36536 touch and USB fixes.

### Evidence {#diagnostics-evidence}

- `host`: [Verified violin\_ramoops=1 and diag 90s auto-reboot boot entry in Boot 1 config.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/patches/xnu/01-violin-ramoops-console-psci.patch)
  Command: <code>bash tools/build_violin_boot1.sh</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

</div>
