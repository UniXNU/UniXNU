# Xiaomi Pad 7S Pro 12.5 \(O81A, XRING O1\) \(ayyy7128\)

[ayyy7128/UniXNU-violin](https://github.com/ayyy7128/UniXNU-violin)

<div v-pre>

Xiaomi Pad 7S Pro 12.5 \(violin / O81A / XRING O1 / Immortalis-G925 MC16 / Video-mode LCD\) early macOS 27.3 \(26C5035r, arm64e, 16 KiB pages\) bring-up via Project Silicium multi-boot UEFI and UniXNU \(Boot 1 collaborative baseline\).

源记录: [porting.toml](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/porting.toml), `e5f9a60f6d115d9f936d0d5494c0443564808709`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `host-verified` |
| [固件与启动](#firmware) | `host-verified` |
| [CPU 与中断](#cpu) | `host-verified` |
| [内存与 DMA](#memory) | `host-verified` |
| [存储与根卷](#storage) | `host-verified` |
| [显示](#display) | `host-verified` |
| [输入](#input) | `implemented` |
| [GPU](#gpu) | `host-verified` |
| [网络](#network) | `host-verified` |
| [音频](#audio) | `planned` |
| [电源](#power) | `implemented` |
| [镜像组装](#packaging) | `host-verified` |
| [诊断](#diagnostics) | `host-verified` |

## 配置 {#configuration}

`host-verified`

组件: `ArmDTPlatform`, `XnuPrelink`, `AppleKeyStoreState`, `SoftwareAES`.

### 硬件与依赖 {#configuration-inputs}

- Xiaomi XRING O1 \(O81A\), macOS 27.3 \(26C5035r\) arm64e 16 KiB profile, UniXNU-xring-o1-common, and NativeMaliMetal.

### 配置 {#configuration-configuration}

- schema\_version = 2; board.name = violin; board.soc = XRING O1; page\_size = 16384; Mac17,11 identity with dynamic RAM sizing \(8/12/16 GiB SKUs\).

### 操作步骤 {#configuration-procedure}

- Apply patches/upstream/\*.patch and patches/xnu/\*.patch.
- Select violin\_macos\_defconfig and build via tools/build\_violin\_boot1.sh.

### 开发经验 {#configuration-findings}

- Isolated violin XNU build links cleanly without any cross-board OLED/touch/audio contamination from jinghu or dijun.

### 完成条件 {#configuration-completion}

- Board definition, DTS, defconfig, XNU patches, and Boot 1 kernel.macho + ADT build cleanly on Linux/WSL2.

### 当前范围 {#configuration-limits}

- Initial Boot 1 baseline; touch, audio, and USB-C Host bring-up are under active collaborative hardware testing.

### 下一步 {#configuration-next_action}

- Integrate Novatek NT36536 touch HID driver and USB-C xHCI diagnostics from on-device testing.

### 证据 {#configuration-evidence}

- `host`: [Built and audited Boot 1 kernel.macho \(147,816,448 B\) and kernel.macho.adt \(22,764 B\) with zero cross-board markers.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/tools/build_violin_boot1.sh)
  Command: <code>bash tools/build_violin_boot1.sh</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## 固件与启动 {#firmware}

`host-verified`

组件: `DarwinBoot`.

### 硬件与依赖 {#firmware-inputs}

- Project Silicium multi-boot UEFI \(Mu-violin-v84-oled-macos.img\) with O1DynamicRam and DarwinBoot.

### 配置 {#firmware-configuration}

- Loads \\EFI\\UniXNU\\unixnu.toml, Payloads/kernel.macho, and Payloads/scratch-data.img directly from UFS ESP.

### 操作步骤 {#firmware-procedure}

- Flash Mu-violin-v84-oled-macos.img to inactive boot slot and stage Payloads + unixnu.toml on ESP.

### 开发经验 {#firmware-findings}

- DarwinDynamicHighWindowSize automatically scales high-RAM window for 8 GiB / 12 GiB / 16 GiB violin SKUs.

### 完成条件 {#firmware-completion}

- UEFI payload layout, unixnu.toml entries, and ADT generation verified.

### 当前范围 {#firmware-limits}

- Requires unlocked bootloader and Project Silicium UEFI from Mu-XringO1.

### 下一步 {#firmware-next_action}

- Collect on-device boot logs and ramoops across 8/12/16 GiB violin SKUs.

### 证据 {#firmware-evidence}

- `host`: [Generated violin kernel.macho.adt \(22,764 B\) and verified unixnu.toml args &lt; 1000 B with initrd = Payloads/scratch-data.img.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/configs/unixnu.toml.example)
  Command: <code>python3 tools/build_violin_adt.py</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## CPU 与中断 {#cpu}

`host-verified`

组件: `ArmCpu`.

### 硬件与依赖 {#cpu-inputs}

- XRING O1 10-core 3-cluster ARMv9.2 AMP CPU, GIC-700, 24 MHz timebase.

### 配置 {#cpu-configuration}

- cpus=10 smp=1 armcpu-self-ipi=1 timebase-hz=24000000 timebase-user=1.

### 操作步骤 {#cpu-procedure}

- Configure 10-CPU topology in dts/violin.dts and link ArmCpu archive into Boot 1 kernel.

### 开发经验 {#cpu-findings}

- Matches verified XRING O1 SMP configuration shared with UniXNU-jinghu and UniXNU-dijun.

### 完成条件 {#cpu-completion}

- 10-core SMP topology compiled into violin DTS and Boot 1 kernel.

### 当前范围 {#cpu-limits}

- Awaiting on-device sysctl hw.activecpu capture on violin hardware.

### 下一步 {#cpu-next_action}

- Verify 10/10 CPUs online and port armcpu-edge + platform-sleep after Boot 1 bring-up.

### 证据 {#cpu-evidence}

- `host`: [Compiled 10-CPU violin DTS into kernel.macho.adt cleanly.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/dts/violin.dts)
  Command: <code>python3 tools/build_violin_adt.py</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## 内存与 DMA {#memory}

`host-verified`

组件: `RamBlock`.

### 硬件与依赖 {#memory-inputs}

- LPDDR5T 8/12/16 GiB RAM SKUs on Xiaomi Pad 7S Pro with dynamic high-window sizing.

### 配置 {#memory-configuration}

- owned\_memory\_size=0x1F4000000 default fallback; dynamically resized by DarwinBoot for 8/12/16 GiB SKUs.

### 操作步骤 {#memory-procedure}

- Generate ADT with tools/build\_violin\_adt.py and apply pmap Normal-NC write-combining patch.

### 开发经验 {#memory-findings}

- Dynamic RAM window avoids hardcoding a single SKU memory ceiling.

### 完成条件 {#memory-completion}

- Memory map, pmap WC patch, and dynamic RAM ADT verified on host.

### 当前范围 {#memory-limits}

- Awaiting live hw.memsize confirmation across 8/12/16 GiB SKUs.

### 下一步 {#memory-next_action}

- Confirm Bank 1 + Bank 0 usable RAM sizing on live violin hardware.

### 证据 {#memory-evidence}

- `host`: [ADT generated with dynamic RAM sizing and 64 excluded/outside ranges.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/board.toml)
  Command: <code>python3 tools/build_violin_adt.py</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## 存储与根卷 {#storage}

`host-verified`

组件: `VerifiedRoot`, `RamBlock`.

### 硬件与依赖 {#storage-inputs}

- UFS 4.1 LUN2 \(4096 B LBA\) dedicated macOS partition \(unixnu/linux\) and 4096 B FAT32 ESP.

### 配置 {#storage-configuration}

- xring-ufs-data=2 xring-ufs-esp=1 native-source-storage=1 apfs-boot-shim=1; 6-layer hardware write fencing via JinghuShngPartition.h.

### 操作步骤 {#storage-procedure}

- Build libViolinSourceStorage.a with IOStorageFamily PAC vtable audit against 26C5035r kernelcache.

### 开发经验 {#storage-findings}

- Dynamic GPT partition lookup supports 256 GB / 512 GB / 1 TB violin UFS layouts without hardcoding LBAs.

### 完成条件 {#storage-completion}

- PAC-audited UFS storage stack and VerifiedRoot binding linked into Boot 1 kernel.

### 当前范围 {#storage-limits}

- Requires live verification of SHNGROOT + persistent SHNGDATA mount on violin.

### 下一步 {#storage-next_action}

- Validate full SHNGROOT + clean OOBE scratch-data.img first boot on violin hardware.

### 证据 {#storage-evidence}

- `host`: [Passed 26C5035r IOStorageFamily PAC vtable audit and built libViolinSourceStorage.a.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/tools/build_violin_source_storage.py)
  Command: <code>python3 tools/build_violin_source_storage.py --tree $TREE</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## 显示 {#display}

`host-verified`

组件: `GopFramebuffer`.

### 硬件与依赖 {#display-inputs}

- 12.5-inch 3200x2136 Video-mode LCD panel on Xiaomi Pad 7S Pro \(FB 0x29BFF000\).

### 配置 {#display-configuration}

- vsync=120 vsync-fixed=1 early-retire=1; Video-mode LCD safe presenter excluding all OLED DSI-CMD sequences.

### 操作步骤 {#display-procedure}

- Build libNativeLegacyDisplay.late.a and libViolinSourceStorage.a via tools/build\_violin\_legacy\_display.py and tools/build\_violin\_source\_storage.py.

### 开发经验 {#display-findings}

- Boot 1 binary audit verified VIOLIN\_DPU / VIOLIN\_BL / VIOLIN\_FASTFB present and zero JINGHU\_OLED / JINGHU\_DPU\_TBU symbols.

### 完成条件 {#display-completion}

- Video-mode LCD display presenter and backlight driver linked into Boot 1 kernel.

### 当前范围 {#display-limits}

- Awaiting on-device 120Hz/144Hz panel timing and backlight calibration logs.

### 下一步 {#display-next_action}

- Verify live frame pacing and backlight curve on violin hardware.

### 证据 {#display-evidence}

- `host`: [Compiled ViolinDisplayPerf and verified VIOLIN\_DPU / VIOLIN\_BL markers in linked Boot 1 kernel.macho.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/drivers/ViolinDisplay/ViolinDisplayPerf.cpp)
  Command: <code>python3 tools/build_violin_legacy_display.py --tree $TREE</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## 输入 {#input}

`implemented`

### 硬件与依赖 {#input-inputs}

- SPMI physical buttons, NativeHidInput bridge, and Novatek NT36536 touch controller \(collaborative bring-up\).

### 配置 {#input-configuration}

- offline-key-events=1 offline-hid-input=1 offline-hid-home=1 touch=0 \(Boot 1 safe default until NT36536 driver lands\).

### 操作步骤 {#input-procedure}

- Keep touch stubbed cleanly in ViolinBoardStubs.cpp while integrating NT36536 SPI/HID driver.

### 开发经验 {#input-findings}

- NativeHidInput and SPMI button driver compile and link cleanly with 26C5035r IOHIDFamily PAC audit.

### 完成条件 {#input-completion}

- NativeHidInput bridge and SPMI buttons ready; NT36536 touch integration in progress.

### 当前范围 {#input-limits}

- Touchscreen input is disabled in Boot 1 until NT36536 driver is merged and tested on device.

### 下一步 {#input-next_action}

- Merge collaborative Novatek NT36536 touch driver and enable touch-hid=1 touch=1.

### 证据 {#input-evidence}

- `host`: [Passed 26C5035r IOHIDFamily PAC vtable audit for NativeHidInput and linked ViolinButtons.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/drivers/ViolinPower/NativeHidInput.cpp)
  Command: <code>python3 tools/build_violin_legacy_display.py --tree $TREE</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## GPU {#gpu}

`host-verified`

### 硬件与依赖 {#gpu-inputs}

- Immortalis-G925 MC16 \(Mali CSF v13\), NativeMaliMetalV2, and VC9000D hardware video decoder.

### 配置 {#gpu-configuration}

- xring-mali=1 gpu-addon=1 gpu-bundle-system=1 mali-native-v2=1.

### 操作步骤 {#gpu-procedure}

- Link XringMaliCsf and JinghuVdecMedia into Boot 1 kernel and pair with XRING O1 NativeMaliMetalV2 gpuaddon.

### 开发经验 {#gpu-findings}

- GROUP\_RECOVERED hardware CSF reset path and VC9000D decode symbols verified in Boot 1 kernel.

### 完成条件 {#gpu-completion}

- Mali-G925 CSF kernel driver and VC9000D bridge linked cleanly.

### 当前范围 {#gpu-limits}

- Awaiting live desktop GPU &amp; VDEC validation on violin hardware.

### 下一步 {#gpu-next_action}

- Verify WindowServer 120Hz GPU acceleration and 0 Mali faults on live violin.

### 证据 {#gpu-evidence}

- `host`: [Linked XringMaliCsf and verified GROUP\_RECOVERED symbol present in Boot 1 kernel.macho.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/drivers/XringMaliCsf/JinghuMaliCsf.cpp)
  Command: <code>bash tools/build_violin_boot1.sh</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## 网络 {#network}

`host-verified`

### 硬件与依赖 {#network-inputs}

- PCIe1 MediaTek MT6639 Wi-Fi 7 \(en0\) and UART3 4Mbps MT6639 Bluetooth.

### 配置 {#network-configuration}

- ethernet=1 xring-pcie=1 wifi-hw-csum=0 bluetooth=1.

### 操作步骤 {#network-procedure}

- Compile XringPcie, XringWifiNet, JinghuWifiGlue, JinghuBtUart, and JinghuBtTty via tools/build\_violin\_legacy\_display.py.

### 开发经验 {#network-findings}

- XRING\_MT6639 markers verified in Boot 1 kernel binary.

### 完成条件 {#network-completion}

- MT6639 Wi-Fi 7 and Bluetooth kernel drivers linked into Boot 1 kernel.

### 当前范围 {#network-limits}

- Awaiting on-device association and SSH/OTA verification on violin.

### 下一步 {#network-next_action}

- Verify en0 Wi-Fi 7 link and SSH/OTA loop on live violin.

### 证据 {#network-evidence}

- `host`: [Verified XRING\_MT6639 Wi-Fi/BT drivers linked cleanly into Boot 1 kernel.macho.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/drivers/JinghuWifi/JinghuWifiGlue.cpp)
  Command: <code>bash tools/build_violin_boot1.sh</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## 音频 {#audio}

`planned`

### 硬件与依赖 {#audio-inputs}

- Xiaomi Pad 7S Pro speaker amplifier and ADSP topology \(pending violin DTS audit\).

### 配置 {#audio-configuration}

- Audio hardware probes cleanly stubbed in Boot 1 to avoid cross-board PA bus collisions.

### 操作步骤 {#audio-procedure}

- Keep audio stubbed until violin DTS PA addresses and firmware blobs are verified on hardware.

### 开发经验 {#audio-findings}

- Zero jinghu/dijun CS35L45/CS35L43 symbols present in Boot 1 kernel.

### 完成条件 {#audio-completion}

- Safe stub isolation verified; native audio bring-up not yet started.

### 当前范围 {#audio-limits}

- No speaker or microphone audio in Boot 1.

### 下一步 {#audio-next_action}

- Audit violin DTS speaker PA topology and port Halo DSP audio driver.

### 证据 {#audio-evidence}

按下一步操作收集证据。

## 电源 {#power}

`implemented`

### 硬件与依赖 {#power-inputs}

- Dual-parallel battery fuel gauge \(read-only\), SPMI PMIC buttons/RTC, DWC3 USB-C xHCI \(GPIO7\[14\]\).

### 配置 {#power-configuration}

- usb=1; strictly read-only battery telemetry in Boot 1 \(no charge-pump writes\).

### 操作步骤 {#power-procedure}

- Compile ViolinBattery, ViolinButtons, and PAC-audited JinghuUsbXhci into Boot 1 kernel.

### 开发经验 {#power-findings}

- Boot 1 binary audit verified VIOLIN\_BATT / VIOLIN\_BTN present and zero SC8577/SC8585/NU1652 markers.

### 完成条件 {#power-completion}

- Read-only battery, buttons, and USB-C xHCI linked; USB diagnostics under active collaborative testing.

### 当前范围 {#power-limits}

- Fast-charge pump control and platform-sleep not yet enabled on violin.

### 下一步 {#power-next_action}

- Merge collaborative USB diagnostic patch and verify live xHCI enumeration on violin.

### 证据 {#power-evidence}

- `host`: [Passed 26C5035r AppleUSBXHCI PAC vtable audit and linked ViolinBattery + ViolinButtons.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/drivers/ViolinUsb/JinghuUsbXhci.cpp)
  Command: <code>python3 tools/build_violin_legacy_display.py --tree $TREE</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## 镜像组装 {#packaging}

`host-verified`

### 硬件与依赖 {#packaging-inputs}

- Boot 1 kernel.macho, violin kernel.macho.adt, unixnu.toml, and XRING O1 gpuaddon/trustcache.

### 配置 {#packaging-configuration}

- Isolated violin build pipeline targeting out/violin/macos-27.3-26C5035r with @0x8008 patch and arm64e POST sealing.

### 操作步骤 {#packaging-procedure}

- Run tools/build\_violin\_boot1.sh and stage payloads to ESP.

### 开发经验 {#packaging-findings}

- Reproducible Boot 1 kernel.macho and ADT build end-to-end without touching jinghu or dijun trees.

### 完成条件 {#packaging-completion}

- Boot 1 build and audit scripts verified on Linux/WSL2.

### 当前范围 {#packaging-limits}

- O1-macOSPack-violin release zip will be published after Boot 1 live hardware verification.

### 下一步 {#packaging-next_action}

- Publish O1-macOSPack-violin-27.3\_26C5035r once touch and USB bring-up are verified on hardware.

### 证据 {#packaging-evidence}

- `host`: [Completed full 6-step Boot 1 build, @0x8008 patch, arm64e POST seal, and binary audit.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/tools/build_violin_boot1.sh)
  Command: <code>bash tools/build_violin_boot1.sh</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

## 诊断 {#diagnostics}

`host-verified`

### 硬件与依赖 {#diagnostics-inputs}

- 0xA0040000 persistent RAMOOPS console and VIP9000 MP6 NPU Stage 3 read-only telemetry.

### 配置 {#diagnostics-configuration}

- violin\_ramoops=1 xring-wdt-kick=1; diag entry with 90s auto-reboot for headless ramoops capture.

### 操作步骤 {#diagnostics-procedure}

- Boot diag entry if early panic occurs and inspect 0xA0040000 RAMOOPS buffer.

### 开发经验 {#diagnostics-findings}

- RAMOOPS patch and NPU read-only telemetry linked cleanly into Boot 1 kernel.

### 完成条件 {#diagnostics-completion}

- RAMOOPS console and diag boot entry ready for on-device bring-up.

### 当前范围 {#diagnostics-limits}

- Awaiting first on-device ramoops/dmesg log capture from violin.

### 下一步 {#diagnostics-next_action}

- Collect live violin boot logs to guide NT36536 touch and USB fixes.

### 证据 {#diagnostics-evidence}

- `host`: [Verified violin\_ramoops=1 and diag 90s auto-reboot boot entry in Boot 1 config.](https://github.com/ayyy7128/UniXNU-violin/blob/e5f9a60f6d115d9f936d0d5494c0443564808709/patches/xnu/01-violin-ramoops-console-psci.patch)
  Command: <code>bash tools/build_violin_boot1.sh</code>. Revision: `6d9726670412b7c560d231e55202c4eb1aad7774`.

</div>
