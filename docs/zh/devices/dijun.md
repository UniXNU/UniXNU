# Xiaomi 15S Pro \(O2S, XRING O1\)

[ayyy7128/UniXNU-dijun](https://github.com/ayyy7128/UniXNU-dijun)

<div v-pre>

Xiaomi 15S Pro \(dijun / O2S / XRING O1 / 16 GiB LPDDR5T / Immortalis-G925 MC16\) running macOS 27.3 \(26C5035r, arm64e, 16 KiB CPU pages\) via Project Silicium multi-boot UEFI and UniXNU \(Boot 6g baseline with native ultrasonic Touch ID and in-OS OTA updater\).

源记录: [porting.toml](https://github.com/ayyy7128/UniXNU-dijun/blob/1205ad5c2500dc45dc3b43f817f30962ef8cfd89/porting.toml), `1205ad5c2500dc45dc3b43f817f30962ef8cfd89`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `device-verified` |
| [固件与启动](#firmware) | `device-verified` |
| [CPU 与中断](#cpu) | `device-verified` |
| [内存与 DMA](#memory) | `device-verified` |
| [存储与根卷](#storage) | `device-verified` |
| [显示](#display) | `device-verified` |
| [输入](#input) | `device-verified` |
| [GPU](#gpu) | `device-verified` |
| [网络](#network) | `device-verified` |
| [音频](#audio) | `device-verified` |
| [电源](#power) | `device-verified` |
| [镜像组装](#packaging) | `device-verified` |
| [诊断](#diagnostics) | `device-verified` |

## 配置 {#configuration}

`device-verified`

组件: `ArmDTPlatform`, `XnuPrelink`, `AppleKeyStoreState`, `SoftwareAES`.

### 硬件与依赖 {#configuration-inputs}

- Xiaomi XRING O1 \(O2S\), macOS 27.3 \(26C5035r\) arm64e 16 KiB profile, UniXNU-xring-o1-common, and NativeMaliMetal.

### 配置 {#configuration-configuration}

- schema\_version = 2; board.name = dijun; board.soc = XRING O1; page\_size = 16384; Mac17,11 identity with SoftwareAES and AppleKeyStoreState.

### 操作步骤 {#configuration-procedure}

- Apply patches/upstream/\*.patch and patches/xnu/\*.patch.
- Select dijun\_macos\_defconfig and build kernel.macho, kernel.macho.adt, kernel.macho.gpuaddon, and kernel.macho.trustcache.

### 开发经验 {#configuration-findings}

- Prelink output requires inner Mach-O subtype @0x8008 patched from 0x80000002 to 0xC0000002 before arm64e POST sealing.
- Non-SEP macOS 27 requires vmm-present=1 for AMFI bring-up alongside SoftwareAES and AppleKeyStoreState.

### 完成条件 {#configuration-completion}

- Board configuration, DTS, defconfig, and XNU patches build and boot to macOS 27.3 desktop on Xiaomi 15S Pro.

### 当前范围 {#configuration-limits}

- No hardware Apple SEP; BAA attestation is unavailable.

### 下一步 {#configuration-next_action}

- Keep board pins aligned with upstream UniXNU and NativeMaliMetal.

### 证据 {#configuration-evidence}

- `device`: [Boot 6g booted macOS 27.3 \(26C5035r\) on XiaoMi,Xring\_o1-o2s with SoftwareAES and AppleKeyStoreState active.](https://github.com/ayyy7128/UniXNU-dijun/blob/1205ad5c2500dc45dc3b43f817f30962ef8cfd89/board.toml)
  Command: <code>ioreg -rd1 -c IOPlatformExpertDevice | grep compatible &amp;&amp; sw_vers</code>. Revision: `9affa732c3be94db8e6a266560771b720ed74abc`.

## 固件与启动 {#firmware}

`device-verified`

组件: `DarwinBoot`.

### 硬件与依赖 {#firmware-inputs}

- Project Silicium multi-boot UEFI \(Mu-XringO1 v84 OLED\) embedding UniXNU.efi and DarwinBoot.efi.

### 配置 {#firmware-configuration}

- Loads \\EFI\\UniXNU\\unixnu.toml and Payloads directly from 4096 B FAT32 UFS ESP while preserving Android, Windows 11, and Linux entries.

### 操作步骤 {#firmware-procedure}

- Build or flash Mu-dijun-v84-oled-macos.img to inactive boot slot and stage Payloads + dynamic-LBA unixnu.toml on ESP.

### 开发经验 {#firmware-findings}

- Loading kernel.macho and payloads from ESP bypasses the 96 MiB Android boot\_a/boot\_b partition size limit.

### 完成条件 {#firmware-completion}

- UEFI v84 boots macOS 27.3 reliably on Xiaomi 15S Pro with zero GPT modification.

### 当前范围 {#firmware-limits}

- Requires unlocked bootloader and Project Silicium UEFI in Mu-XringO1.

### 下一步 {#firmware-next_action}

- Maintain compatibility with O1 multiboot deployer UEFI validation rules.

### 证据 {#firmware-evidence}

- `device`: [UEFI v84 loaded Boot 6g kernel.macho \(147,996,672 B\), kernel.macho.adt \(22,528 B\), gpuaddon \(6,981,000 B\), and 33-entry trustcache directly from ESP.](https://github.com/ayyy7128/UniXNU-dijun/blob/1205ad5c2500dc45dc3b43f817f30962ef8cfd89/configs/unixnu.toml.example)
  Command: <code>Boot Mu-dijun-v84-oled-macos.img -&gt; DarwinBoot.efi -&gt; Payloads/kernel.macho</code>. Revision: `9affa732c3be94db8e6a266560771b720ed74abc`.

## CPU 与中断 {#cpu}

`device-verified`

组件: `ArmCpu`.

### 硬件与依赖 {#cpu-inputs}

- XRING O1 10-core 3-cluster ARMv9.2 AMP CPU \(2x X925 + 4x A725 + 4x A520\), GIC-700, 24 MHz timebase.

### 配置 {#cpu-configuration}

- cpus=10 smp=1 armcpu-self-ipi=1 timebase-hz=24000000 timebase-user=1.

### 操作步骤 {#cpu-procedure}

- Configure 10-CPU topology in dts/dijun.dts and boot with SMP + 24 MHz timebase.

### 开发经验 {#cpu-findings}

- All 10 XRING O1 cores bring up cleanly on dijun with 16 KiB CPU granule.

### 完成条件 {#cpu-completion}

- 10-core SMP verified online under macOS 27.3.

### 当前范围 {#cpu-limits}

- Deep platform-sleep and full Apple PMGR telemetry remain follow-up work.

### 下一步 {#cpu-next_action}

- Port platform-sleep PSCI CPU\_OFF/CPU\_ON validation from UniXNU-jinghu.

### 证据 {#cpu-evidence}

- `device`: [Boot 6g verified hw.ncpu=10 and hw.activecpu=10 on XiaoMi,Xring\_o1-o2s.](https://github.com/ayyy7128/UniXNU-dijun/blob/1205ad5c2500dc45dc3b43f817f30962ef8cfd89/dts/dijun.dts)
  Command: <code>sysctl hw.ncpu hw.activecpu</code>. Revision: `9affa732c3be94db8e6a266560771b720ed74abc`.

## 内存与 DMA {#memory}

`device-verified`

组件: `RamBlock`.

### 硬件与依赖 {#memory-inputs}

- 16 GiB LPDDR5T DRAM; Bank 1 \(0x100000000..0x3FFFFE000\) provides 11.81 GiB contiguous usable RAM cleanly above the \[0xC0000000..0x100000000\) MMIO hole.

### 配置 {#memory-configuration}

- owned\_memory\_size=0x2F4000000 \(11.8125 GiB\) covering Bank 1 \(0x10C000000..0x3FFFFE000\) without touching Bank 0 carveouts or MMIO.

### 操作步骤 {#memory-procedure}

- Generate ADT via tools/build\_dijun\_adt.py and apply patches/xnu/05-xring-o1-pmap-wc-and-sh-inner.patch.

### 开发经验 {#memory-findings}

- Keeping dram-base at Bank 1 gives 11.81 GiB usable macOS RAM while avoiding Device-GRE overlap on Bank 0 MMIO.

### 完成条件 {#memory-completion}

- 11.81 GiB usable RAM verified stable under WindowServer, Mali GPU, and VDEC workloads.

### 当前范围 {#memory-limits}

- Bank 0 RAM \(\~2 GiB usable\) is left unmapped intentionally for simplicity and safety.

### 下一步 {#memory-next_action}

- Evaluate optional Bank 0 outside-ranges expansion if workloads require &gt;12 GiB.

### 证据 {#memory-evidence}

- `device`: [Boot 6g booted with \~11.81 GiB Bank 1 RAM and zero MMIO/DMA faults.](https://github.com/ayyy7128/UniXNU-dijun/blob/1205ad5c2500dc45dc3b43f817f30962ef8cfd89/tools/build_dijun_adt.py)
  Command: <code>sysctl hw.memsize</code>. Revision: `9affa732c3be94db8e6a266560771b720ed74abc`.

## 存储与根卷 {#storage}

`device-verified`

组件: `VerifiedRoot`.

### 硬件与依赖 {#storage-inputs}

- UFS 4.1 LUN2 \(sdc, 4096 B LBA\) dedicated macOS partition \(unixnu/linux\) and 4096 B FAT32 ESP.

### 配置 {#storage-configuration}

- xring-ufs-data=2 xring-ufs-esp=1 native-source-storage=1 apfs-boot-shim=1; 6-layer hardware write fencing via JinghuShngPartition.h.

### 操作步骤 {#storage-procedure}

- Deploy SHNGROOT v2 + clean APFS Data via O1-macOSPack and perform in-OS ESP updates via scripts/status/dijun\_ota\_updater.pl.

### 开发经验 {#storage-findings}

- Hardware-fenced ESP discovery \(/dev/rdisk3, FAT1==FAT2\) supports safe in-OS Wi-Fi OTA updates with 100% SHA-256 readback verification.

### 完成条件 {#storage-completion}

- Persistent APFS Data, VerifiedRoot mount, and fenced ESP OTA engine verified on hardware.

### 当前范围 {#storage-limits}

- Dedicated macOS partition must reside on LUN2 \(sdc\) with 4096 B LBA.

### 下一步 {#storage-next_action}

- Maintain dynamic \[storage\] LBA compatibility with O1 Multiboot Deployer.

### 证据 {#storage-evidence}

- `device`: [Verified ok=true, device=dijun, esp\_device=/dev/rdisk3 \(FAT32 4096B, FAT1==FAT2\), os\_build=27.3\_26C5035r.](https://github.com/ayyy7128/UniXNU-dijun/blob/1205ad5c2500dc45dc3b43f817f30962ef8cfd89/scripts/status/dijun_ota_updater.pl)
  Command: <code>sudo perl /Applications/DijunStatus.app/Contents/Resources/dijun_ota_updater.pl --status</code>. Revision: `9affa732c3be94db8e6a266560771b720ed74abc`.

## 显示 {#display}

`device-verified`

组件: `GopFramebuffer`.

### 硬件与依赖 {#display-inputs}

- 1440x3200 120Hz portrait OLED panel, DPU TBU zero-copy scanout, 14-bit DBV backlight.

### 配置 {#display-configuration}

- vsync=120 vsync-fixed=1 early-retire=1; RT pri=81 DPU TBU scanout with transient-failure last-frame hold.

### 操作步骤 {#display-procedure}

- Build libNativeLegacyDisplay.late.a and libDijunSourceStorage.a via tools/build\_dijun\_legacy\_display.py and tools/build\_dijun\_source\_storage.py.

### 开发经验 {#display-findings}

- 1440x3200 120Hz OLED scanout and native brightness control run smoothly on hardware.

### 完成条件 {#display-completion}

- 1440x3200 120Hz OLED desktop scanout and 14-bit DBV backlight control verified on hardware.

### 当前范围 {#display-limits}

- USB-C DP Alt-Mode external output \(DijunDp.cpp\) remains staged and disabled by default.

### 下一步 {#display-next_action}

- Validate USB-C DP external monitor hotplug and dual-display scanout.

### 证据 {#display-evidence}

- `device`: [Boot 6g verified 1440x3200 120Hz OLED desktop scanout and DBV backlight control.](https://github.com/ayyy7128/UniXNU-dijun/blob/1205ad5c2500dc45dc3b43f817f30962ef8cfd89/package/DijunSourceStorage.cpp)
  Command: <code>system_profiler SPDisplaysDataType</code>. Revision: `9affa732c3be94db8e6a266560771b720ed74abc`.

## 输入 {#input}

`device-verified`

### 硬件与依赖 {#input-inputs}

- Synaptics S3910P SPI touch controller, Goodix Pacific/Tokyo ultrasonic under-display fingerprint sensor, SPMI power/volume keys, macOS LoginWindow Accessibility Virtual Keyboard helper.

### 配置 {#input-configuration}

- touch-hid=1 touch=1 offline-hid-input=1 offline-key-events=1; kern.jinghu\_fp\_fod kernel touch gate at \(720, 2502\) r=195px; /private/var/ngpu/libexec union mount for biometrickitd; LoginWindow LaunchAgent org.unixnu.dijun-login-keyboard running dijun-login-kb-watch.sh + dijun-login-kb.

### 操作步骤 {#input-procedure}

- Build DijunSynapticsTouch + DijunFingerprint + MinimalAppleACM into kernel; deploy dijun-biometricd in gpuaddon, DijunFodOverlay.swift, and dijun-login-kb \(16K-signed, registered in kernel.macho.trustcache\) + dijun-login-kb-watch.sh as LaunchAgents.

### 开发经验 {#input-findings}

- Kernel FOD touch gate suppresses phantom touch clicks during fingerprint capture while feeding press/release state directly to jinghu\_goodix\_bridge.c; UsAlgo::updateBase \(1001, 22\) and tempered-glass ultrasonic calibration enable reliable enrollment and lockscreen unlock; waiting for Installer Progress to finish before calling UniversalAccess UAVirtualKeyboardSetEnabled\(true\) via dijun-login-kb-watch.sh prevents premature dismissal during the Lock Screen transition and keeps the virtual keyboard available on touch-only Xiaomi 15S Pro.

### 完成条件 {#input-completion}

- Multi-touch, physical buttons, FOD overlay ring, LoginWindow auto-popup virtual keyboard, and native Apple Touch ID enrollment + unlock verified on hardware.

### 当前范围 {#input-limits}

- Ultrasonic factory calibration \(reefs.bin\) must be supplied from the user's own Android persist partition.

### 下一步 {#input-next_action}

- Improve under-display Touch ID low-power wake directly from screen-off state.

### 证据 {#input-evidence}

- `device`: [Boot 6g verified native ultrasonic Touch ID enrollment and unlock with FOD touch gate and DijunFodOverlay active.](https://github.com/ayyy7128/UniXNU-dijun/blob/1205ad5c2500dc45dc3b43f817f30962ef8cfd89/drivers/DijunTouch/DijunSynapticsTouch.cpp)
  Command: <code>bioutil -r &amp;&amp; sysctl kern.jinghu_fp_status kern.jinghu_fp_fod</code>. Revision: `9affa732c3be94db8e6a266560771b720ed74abc`.

## GPU {#gpu}

`device-verified`

### 硬件与依赖 {#gpu-inputs}

- Immortalis-G925 MC16 \(Mali CSF v13\), Mesa Panfrost Valhall compiler, NativeMaliMetalV2, and VC9000D hardware video decoder.

### 配置 {#gpu-configuration}

- xring-mali=1 gpu-addon=1 gpu-bundle-system=1 mali-native-v2=1; TILER\_OOM dynamic chunk growth, AFBC 16x16, hardware CSF reset recovery; synced UniXNU-jinghu v1.0.9 Stage 2O cross-process IOSurface sync + Stage 2P-r2 unique CSG slot priority + Mali KMD V28.

### 操作步骤 {#gpu-procedure}

- Apply patches/upstream/NativeMaliMetal-jinghu-macos27.patch and run tools/build\_dijun\_mali\_metal\_bundle.py.

### 开发经验 {#gpu-findings}

- Hardware-accelerated WindowServer/desktop/apps and VC9000D video decode run cleanly on Xiaomi 15S Pro.

### 完成条件 {#gpu-completion}

- Immortalis-G925 MC16 Metal acceleration and VC9000D decode verified on hardware.

### 当前范围 {#gpu-limits}

- Some Apple private VFX / VectorKit render passes \(Weather/Maps 3D\) still exhibit artifacts shared with NativeMaliMetal.

### 下一步 {#gpu-next_action}

- Track upstream NativeMaliMetal / Panfrost Valhall fixes for VFX and VectorKit.

### 证据 {#gpu-evidence}

- `device`: [Boot 6g loaded NativeMaliMetalV2 \(11,789,668 B\) in gpuaddon with WindowServer running at 120Hz.](https://github.com/ayyy7128/UniXNU-dijun/blob/1205ad5c2500dc45dc3b43f817f30962ef8cfd89/drivers/NativeMaliMetal/NativeMaliMetalV2_macos27.mm)
  Command: <code>sysctl kern.jinghu_mali_status</code>. Revision: `9affa732c3be94db8e6a266560771b720ed74abc`.

## 网络 {#network}

`device-verified`

### 硬件与依赖 {#network-inputs}

- PCIe1 MediaTek MT6639 Wi-Fi 7 \(en0\) and UART3 4Mbps MT6639 Bluetooth \(/dev/cu.BLTH\).

### 配置 {#network-configuration}

- ethernet=1 xring-pcie=1 wifi-hw-csum=0 bluetooth=1.

### 操作步骤 {#network-procedure}

- Extract MT6639 firmware read-only from device Android /vendor/firmware to ESP and deploy Type-0 bluetoothd in gpuaddon.

### 开发经验 {#network-findings}

- MT6639 Wi-Fi 7 associates reliably with SSH/OTA throughput and Type-0 Bluetooth stack initializes cleanly.

### 完成条件 {#network-completion}

- Wi-Fi 7 and Bluetooth verified on hardware.

### 当前范围 {#network-limits}

- AWDL AirDrop stack and Wi-Fi geolocation require optional userland compat libraries.

### 下一步 {#network-next_action}

- Port optional AWDL + hvg\_sysctl compat stack from UniXNU-jinghu.

### 证据 {#network-evidence}

- `device`: [Boot 6g verified en0 Wi-Fi 7 UP/ACTIVE with stable SSH and OTA connectivity.](https://github.com/ayyy7128/UniXNU-dijun/blob/1205ad5c2500dc45dc3b43f817f30962ef8cfd89/drivers/JinghuWifi/JinghuWifiGlue.cpp)
  Command: <code>ifconfig en0</code>. Revision: `9affa732c3be94db8e6a266560771b720ed74abc`.

## 音频 {#audio}

`device-verified`

### 硬件与依赖 {#audio-inputs}

- HiFi5 ADSP and dual Halo DSP stereo speakers on Xiaomi 15S Pro.

### 配置 {#audio-configuration}

- DijunAudio.cpp + DijunHaloDsp.c paired with ShengAudio.driver CoreAudio HAL plugin in gpuaddon.

### 操作步骤 {#audio-procedure}

- Build DijunAudio into kernel and include ShengAudio.driver in kernel.macho.gpuaddon.

### 开发经验 {#audio-findings}

- Dual speaker audio path initializes cleanly with CoreAudio HAL output.

### 完成条件 {#audio-completion}

- Stereo speaker playback verified on hardware.

### 当前范围 {#audio-limits}

- Multi-mic spatial capture and voice-call AEC tuning remain follow-up work.

### 下一步 {#audio-next_action}

- Refine microphone array capture routing and speaker EQ curves.

### 证据 {#audio-evidence}

- `device`: [Boot 6g enumerated ShengAudio CoreAudio device backed by DijunAudio + DijunHaloDsp.](https://github.com/ayyy7128/UniXNU-dijun/blob/1205ad5c2500dc45dc3b43f817f30962ef8cfd89/drivers/DijunAudio/DijunAudio.cpp)
  Command: <code>system_profiler SPAudioDataType</code>. Revision: `9affa732c3be94db8e6a266560771b720ed74abc`.

## 电源 {#power}

`device-verified`

### 硬件与依赖 {#power-inputs}

- Battery fuel gauge, SC6601A PD + SC8577 charge pump, DWC3 xHCI USB-C Host, SPMI PMIC RTC &amp; keys.

### 配置 {#power-configuration}

- usb=1; SC660X DRP + SC8577 OVPGATE interlock + 20ms 5V OTG precharge; SPMI PMIC RTC.

### 操作步骤 {#power-procedure}

- Build DijunBattery, JinghuButtons, and DijunUsbXhci into kernel and monitor via DijunStatus.app.

### 开发经验 {#power-findings}

- Battery telemetry, USB-C Host enumeration, and PMIC hardware RTC persistence work reliably on dijun.

### 完成条件 {#power-completion}

- Battery/charging telemetry, USB-C xHCI Host, and hardware RTC verified on hardware.

### 当前范围 {#power-limits}

- Wireless charging coil telemetry and deep platform-sleep remain follow-up work.

### 下一步 {#power-next_action}

- Port platform-sleep and add wireless charging telemetry to DijunBattery.

### 证据 {#power-evidence}

- `device`: [Boot 6g reported live battery percentage, voltage, current, and temperature telemetry.](https://github.com/ayyy7128/UniXNU-dijun/blob/1205ad5c2500dc45dc3b43f817f30962ef8cfd89/drivers/DijunPower/DijunBattery.cpp)
  Command: <code>pmset -g batt</code>. Revision: `9affa732c3be94db8e6a266560771b720ed74abc`.

## 镜像组装 {#packaging}

`device-verified`

### 硬件与依赖 {#packaging-inputs}

- Cross-compiled XNU kernel.macho, Bank 1 kernel.macho.adt, NGPUADD2 kernel.macho.gpuaddon, TrustCache, root-policies.bin, and O1-macOSPack v1 release spec.

### 配置 {#packaging-configuration}

- o1\_macospack\_v1 compliant zip layout with SHA256SUMS.txt, dynamic LBA unixnu.toml template, zero Apple IPSW/OEM firmware blobs, and clean OOBE gate.

### 操作步骤 {#packaging-procedure}

- Assemble ESP payloads and system\_overlay, then package and validate with o1\_multiboot\_deployer scripts/make\_pack.py --device dijun.

### 开发经验 {#packaging-findings}

- O1-macOSPack-dijun-27.3\_26C5035r-v1.0.0.zip passes check\_macospack\(\), validate\_clean\_oobe\_tree\(\), and live dijun\_ota\_updater.pl --verify-pack &amp; --apply --dry-run.

### 完成条件 {#packaging-completion}

- Reproducible O1-macOSPack-dijun release zip verified against O1 Multiboot Deployer and live in-OS OTA updater.

### 当前范围 {#packaging-limits}

- Users must supply official UniversalMac\_27.3\_26C5035r\_Restore.ipsw and extract OEM firmware read-only from their own Android partition.

### 下一步 {#packaging-next_action}

- Publish O1-macOSPack-dijun-27.3\_26C5035r-v1.0.0.zip on GitHub Releases.

### 证据 {#packaging-evidence}

- `device`: [Boot 6g payloads and DijunStatus.app v1.1 overlay packaged and validated for o1\_macospack\_v1.](https://github.com/ayyy7128/UniXNU-dijun/blob/1205ad5c2500dc45dc3b43f817f30962ef8cfd89/tools/repack_dijun_touchid_addon.py)
  Command: <code>python scripts/make_pack.py --device dijun &lt;stage&gt; O1-macOSPack-dijun-27.3_26C5035r-v1.0.0.zip</code>. Revision: `9affa732c3be94db8e6a266560771b720ed74abc`.

## 诊断 {#diagnostics}

`device-verified`

### 硬件与依赖 {#diagnostics-inputs}

- 0xA0040000 persistent RAMOOPS console, VIP9000 MP6 NPU Stage 3 RO telemetry \(1.2 GHz\), SensorHub telemetry, and DijunStatus.app v1.1 companion.

### 配置 {#diagnostics-configuration}

- violin\_ramoops=1; DijunStatus.app v1.1 menu-bar + portrait/landscape dashboard + in-OS OTA tab; username-agnostic org.unixnu.dijun-od-health.sh.

### 操作步骤 {#diagnostics-procedure}

- Build and deploy DijunStatus.app v1.1 with tools/build\_deploy\_dijun\_status.py and monitor telemetry live on device.

### 开发经验 {#diagnostics-findings}

- DijunStatus.app v1.1 displays live CPU/GPU/NPU/Battery/Wi-Fi/Touch ID/SensorHub telemetry and verifies OTA packs directly on Xiaomi 15S Pro.

### 完成条件 {#diagnostics-completion}

- Persistent RAMOOPS, NPU/SensorHub sysctl telemetry, and DijunStatus.app v1.1 verified on hardware.

### 当前范围 {#diagnostics-limits}

- VIP9000 NPU Stage 4/5 NNRT compute execution is still in progress.

### 下一步 {#diagnostics-next_action}

- Add NPU M3 firmware power-domain bring-up for Stage 4/5 inference.

### 证据 {#diagnostics-evidence}

- `device`: [Boot 6g verified DijunStatus.app v1.1 live menu-bar daemon and OTA engine status probe on XiaoMi,Xring\_o1-o2s.](https://github.com/ayyy7128/UniXNU-dijun/blob/1205ad5c2500dc45dc3b43f817f30962ef8cfd89/scripts/status/DijunStatus.swift)
  Command: <code>perl /Applications/DijunStatus.app/Contents/Resources/dijun_ota_updater.pl --status</code>. Revision: `9affa732c3be94db8e6a266560771b720ed74abc`.

</div>
