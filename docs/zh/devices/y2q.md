# Samsung Galaxy S20+ 5G \(SM-G9860, y2q\) / SM8250 UniXNU bring-up

[joelammm/UniXNU-y2q](https://github.com/joelammm/UniXNU-y2q)

<div v-pre>

Samsung Galaxy S20+ 5G \(SM-G9860, y2q, SM8250\) UniXNU Format 2 port running iPadOS 17.7.11 \(21H461\) with lossless Android dual-boot, Adreno 650 GPU + DPU direct scanout, stereo CS35L41 audio, touchscreen, battery/charging, and Stage 11b USB + backlight.

源记录: [porting.toml](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/porting.toml), `8eedbbba877de261a798db9250e5c48b2a4739b0`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `implemented` |
| [固件与启动](#firmware) | `implemented` |
| [CPU 与中断](#cpu) | `device-verified` |
| [内存与 DMA](#memory) | `device-verified` |
| [存储与根卷](#storage) | `device-verified` |
| [显示](#display) | `implemented` |
| [GPU](#gpu) | `device-verified` |
| [输入](#input) | `device-verified` |
| [电源](#power) | `device-verified` |
| [音频](#audio) | `device-verified` |
| [usb](#usb) | `implemented` |
| [sensors](#sensors) | `planned` |
| [haptics](#haptics) | `planned` |
| [wifi](#wifi) | `planned` |
| [bluetooth](#bluetooth) | `planned` |
| [camera](#camera) | `planned` |
| [诊断](#diagnostics) | `device-verified` |
| [网络](#network) | `planned` |
| [镜像组装](#packaging) | `implemented` |

## 配置 {#configuration}

`implemented`

组件: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`, `AppleKeyStoreState`.

### 硬件与依赖 {#configuration-inputs}

- Stock SM-G9860 \(TGY, G9860ZHSCHYA1\) boot.img \(Android boot header v2, page\_size=4096, 64 MiB partition\).
- Live TWRP dump: Machine model 'Samsung Y2Q PROJECT - PVR Rev05 \(board-id,14\)', qcom,msm-id=&lt;0x164 0x20001&gt;, qcom,board-id=&lt;0x8 0xe&gt;.
- Reference ports: FFT-infra/UniXNU-sm8250-common, rui12366B/UniXNU-gts7xlwifi \(Samsung SM8250\), leh0726/G986N-iOS \(y2qPkg UEFI\).

### 配置 {#configuration-configuration}

- board.toml schema\_version=2 targeting SM8250 and ipados-17.7.11-21H461; configs/y2q\_defconfig; feeds.toml pinned to UniXNU-sm8250-common.

### 操作步骤 {#configuration-procedure}

- Configured WSL2 Ubuntu-24.04 Linux cross-build toolchain \(clang-24, lld, iPhoneOS17.5.sdk, Rust aarch64-apple-ios, Meson 1.12.1, rcodesign 4K signing shim\) and built kernel + payload + userspace GPU/Audio addons.

### 开发经验 {#configuration-findings}

- ABL requires Android boot v2 with BootShim text\_offset=0x80000.
- Rebooting from TWRP via \`adb reboot\` leaves PARAM\_BOOT\_RECOVERY\_ENTER set; must use TWRP UI Reboot-&gt;System.

### 完成条件 {#configuration-completion}

- All board configs, patches, and userspace cross-builds succeed reproducibly.

### 当前范围 {#configuration-limits}

- External upstream diffs for UniXNU/AdrenoMetal/Mesa/metal2vulkan are stored in patches/external/.

### 下一步 {#configuration-next_action}

- Run porting-record.py check in CI.

### 证据 {#configuration-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/board.toml)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/configs/y2q_defconfig)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/patches/xnu/series)

## 固件与启动 {#firmware}

`implemented`

### 硬件与依赖 {#firmware-inputs}

- SM-G9860 /vendor/firmware \(a650\_gmu.bin, a650\_sqe.fw\), /dev/block/by-name/apnhlos \(a650\_zap.\*, adsp.\*\), Mu-Silicium y2qPkg.

### 配置 {#firmware-configuration}

- board.toml \[firmware\] points to Platforms/Samsung/y2qPkg/y2q.dsc; proprietary blobs excluded from git and indexed by SHA-256 in proprietary-files.txt.

### 操作步骤 {#firmware-procedure}

- Built SILICIUM\_UEFI.fd, packed Samsung v2 boot.img, verified UEFI -&gt; UniXNU Boot Manager -&gt; DarwinBoot -&gt; XNU handoff on real SM-G9860.

### 开发经验 {#firmware-findings}

- Stages 1-6 verified on real SM-G9860 hardware: Mu-Silicium UEFI, UniXNU menu, FAT32 payload, DarwinBoot handoff, XNU MMU/AMFI/PMGR init.
- Samsung-signed a650\_zap \(PAS 13\) and adsp.mbn \(PAS 1\) authenticate cleanly via QCOM SCM.

### 完成条件 {#firmware-completion}

- UEFI boots cleanly, loads kernel payload from sda38 ESP, and all signed DSP/GPU firmwares authenticate.

### 当前范围 {#firmware-limits}

- Broadcom BCM4375B1 Wi-Fi/BT firmware extraction pending Stage 12c.

### 下一步 {#firmware-next_action}

- Extract slpi.\* for Stage 12a sensors and bcmdhd\_\* for Stage 12c Wi-Fi.

### 证据 {#firmware-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/proprietary-files.txt)

## CPU 与中断 {#cpu}

`device-verified`

组件: `ArmCpu`.

### 硬件与依赖 {#cpu-inputs}

- SM8250 8-core MPIDR affinities \(0..0x700\), EPSS domains at 0x18591000/2000/3000.

### 配置 {#cpu-configuration}

- smp=1 armcpu-spi-ipi=1 armcpu-spi-ipi-base=544 armcpu-self-ipi=1 cpufreq=3 cpufreq-cap=2000.

### 操作步骤 {#cpu-procedure}

- Relocated software-pended SPI IPI base to 544 \(avoiding Samsung TZ Group 0 reservation 1008..1015\) and enabled 3-cluster EPSS DVFS.

### 开发经验 {#cpu-findings}

- All 8 cores reach step7 SMP cleanly; CPUFREQ votes 1804/1958/1977 MHz across clusters d0/d1/d2 at 44-48C.

### 完成条件 {#cpu-completion}

- All 8 CPUs active with working IPIs, timer \(19.2 MHz\), and EPSS frequency scaling.

### 当前范围 {#cpu-limits}

- None.

### 下一步 {#cpu-next_action}

- Maintain stability.

### 证据 {#cpu-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/CpuFreqProbe.cpp)
- `device`: [cpu verified on real Samsung Galaxy S20+ 5G \(SM-G9860, TGY\).](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/board.toml)
  Command: <code>Boot Stage 11 on SM-G9860 and verify SHLOG001 ring log via TWRP adb</code>. Revision: `f973643a155d56d4b8ad42858cf60aff067b6d8f`.

## 内存与 DMA {#memory}

`device-verified`

### 硬件与依赖 {#memory-inputs}

- SM-G9860 12 GiB DRAM map \(3 banks\), cont\_splash\_region@9c000000, pil\_adsp\_region@8a700000, pil\_cvp\_region@8de00000, GPU ZAP@9031a000.

### 配置 {#memory-configuration}

- t970-dram-end=0x280000000; 7,103 MiB available to XNU; reserved holes match live FDT.

### 操作步骤 {#memory-procedure}

- Verified all reserved regions against SM-G9860 /proc/iomem and live\_fdt.dts.

### 开发经验 {#memory-findings}

- XNU reports MEM totalMiB=7103 with zero DRAM conflicts across GPU, DPU, UFS, and ADSP.

### 完成条件 {#memory-completion}

- All handoff and peripheral carveouts mapped without conflict.

### 当前范围 {#memory-limits}

- None.

### 下一步 {#memory-next_action}

- Maintain carveout map when adding SLPI/PCIe.

### 证据 {#memory-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/dts/board.dts)
- `device`: [memory verified on real Samsung Galaxy S20+ 5G \(SM-G9860, TGY\).](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/board.toml)
  Command: <code>Boot Stage 11 on SM-G9860 and verify SHLOG001 ring log via TWRP adb</code>. Revision: `f973643a155d56d4b8ad42858cf60aff067b6d8f`.

## 存储与根卷 {#storage}

`device-verified`

组件: `ShengUfs`, `VirtioMmioBlock`, `VerifiedRoot`.

### 硬件与依赖 {#storage-inputs}

- SM-G9860 128 GiB UFS sda GPT resized losslessly: sda37 \(82.6 GiB Android userdata untouched\), sda38 \(512 MiB FAT32 ESP\), sda39 \(24.484 GiB unixnu\).

### 配置 {#storage-configuration}

- native-ufs-root=1 native-ufs-stream=0xe0 native-ufs-stream2=0x4e0 t970-ufs-data=1 ufsrw=1 t970-fsid=1 log=1.

### 操作步骤 {#storage-procedure}

- Locked ShengUfs to sda39 \(0x17a6c00..0x1dc5ffa\), verified SHNGROOT OS + SystemOS + 15 GiB RW APFS Data + 512 MiB SHLOG001 BootLog.

### 开发经验 {#storage-findings}

- Over 300k UFS requests and 1.1M 4K verified blocks with 0 failures.
- Preloaded iPadOS system apps \(445 MiB, 4214 files\) copied and migrated cleanly \(fail=0 err=0\).

### 完成条件 {#storage-completion}

- Full verified root + SystemOS union + RW APFS Data + persistent SHLOG001 ring buffer on sda39 with Android sda37 untouched.

### 当前范围 {#storage-limits}

- None.

### 下一步 {#storage-next_action}

- Keep ShengUfs locked to sda39.

### 证据 {#storage-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/board.toml)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/patches/xnu/t970-ufs-data-mount.patch)
- `device`: [storage verified on real Samsung Galaxy S20+ 5G \(SM-G9860, TGY\).](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/board.toml)
  Command: <code>Boot Stage 11 on SM-G9860 and verify SHLOG001 ring log via TWRP adb</code>. Revision: `f973643a155d56d4b8ad42858cf60aff067b6d8f`.

## 显示 {#display}

`implemented`

组件: `GopFramebuffer`.

### 硬件与依赖 {#display-inputs}

- Samsung S6E3HAB\_AMB677TY01 WQHD AMOLED panel \(1440x3200, dsi\_cmd\_mode, bl\_ctrl\_dcs, single DSI0 @ 0xae94000, GOP @ 0x9c000000\).

### 配置 {#display-configuration}

- offline-mobile-graphics-load=1 offline-legacy-gop=1 dpu-scanout=2 wallpaper-freeze=1 vsync=60 t970-fb-wc=1 t970-fb-src-wb=1.

### 操作步骤 {#display-procedure}

- Enabled GOP scanout, DPU direct scanout \(dpu-scanout=2\), and adapted BacklightProbe for S6E3HAB single-DSI0.

### 开发经验 {#display-findings}

- DPU direct scanout verified: \[direct\] st 1 flips 6501 mapfail 0 copy 0.
- BacklightProbe published AppleARMBacklight \(L st=3, 0 transfer errors\); Stage 11b fixes sawtooth flicker by using monotonic 4..255 little-endian 0x51 + one-shot 0x53 0x28 smooth dimming.

### 完成条件 {#display-completion}

- Smooth 60 Hz direct scanout and linear flicker-free panel brightness control.

### 当前范围 {#display-limits}

- Stage 11b monotonic backlight fix deployed to sda38, awaiting reboot verification.

### 下一步 {#display-next_action}

- Verify Stage 11b brightness slider on real SM-G9860.

### 证据 {#display-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/BacklightProbe.cpp)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/BacklightCore.h)

## GPU {#gpu}

`device-verified`

组件: `Adreno650`.

### 硬件与依赖 {#gpu-inputs}

- Adreno 650 \(SM8250\), Samsung a650\_gmu.bin / a650\_sqe.fw / a650\_zap.\*, Mesa Turnip \(ios\), metal2vulkan Rust bridge, NativeAdrenoMetal.bundle.

### 配置 {#gpu-configuration}

- pipa-gpu=12 pipa-turnip-debug=noubwc,nocb gpu-addon=1 fb-gpu=1 + 21H461 BGRA8 text\_fixups.

### 操作步骤 {#gpu-procedure}

- Brought up A650 kernel driver \(GMU v20010008, HFI, GX 670 MHz, CP a6500c0d, ZAP PAS 13, SPI 300\), cross-built Mesa Turnip + metal2vulkan on Linux with A650 8-bit lowering and XR10 \(550..555/94/92..93\) format remapping, 4K-signed and embedded in gpu.addon.

### 开发经验 {#gpu-findings}

- Hardware-verified in Stage 9h/10/11: 4,504/4,504 GPU frames \(0 fail/abandon\), 10,018 submissions, 17,141 IBs, backboardd + SpringBoard + Preferences + Widgets all GPU-accelerated with 0 crashes.

### 完成条件 {#gpu-completion}

- Full Adreno 650 kernel + Turnip Vulkan + metal2vulkan Metal stack rendering iPadOS SpringBoard and apps cleanly.

### 当前范围 {#gpu-limits}

- Some sandboxed apps \(e.g. PosterBoard/mediaserverd\) still report VK\_ERROR\_INITIALIZATION\_FAILED; core UI and Settings work cleanly.

### 下一步 {#gpu-next_action}

- Optional: investigate remaining sandboxed app Vulkan init.

### 证据 {#gpu-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/patches/external/0097-y2q-optional-storage-8bit.patch)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/patches/external/AdrenoMetal.diff)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/patches/external/mesa_turnip.diff)
- `device`: [gpu verified on real Samsung Galaxy S20+ 5G \(SM-G9860, TGY\).](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/board.toml)
  Command: <code>Boot Stage 11 on SM-G9860 and verify SHLOG001 ring log via TWRP adb</code>. Revision: `f973643a155d56d4b8ad42858cf60aff067b6d8f`.

## 输入 {#input}

`device-verified`

组件: `ShengHidInput`, `QcomGeniSpi`, `ShengNovatekTouch`.

### 硬件与依赖 {#input-inputs}

- Samsung sec\_ts Y79A touchscreen \(TLMM NORTH GPIO 12/13/15\) + s2dos05 display PMIC \(TLMM SOUTH GPIO 62/63\); PM8150L PON/GPIO physical buttons.

### 配置 {#input-configuration}

- offline-hid-input=1 offline-key-events=1 alioth-bt=3 native-touch=1 touch-hid=1 t970-touch-xform=0.

### 操作步骤 {#input-procedure}

- Implemented Y2qSecTsTouch.cpp for s2dos05 power + sec\_ts Y79A polling and mapped Power / Vol+ / Vol- in ButtonProbe.cpp.

### 开发经验 {#input-findings}

- Touchscreen ready=1@67ms with 0 errors and smooth multi-touch/edge gestures; Power, Vol+, Vol- all verified.

### 完成条件 {#input-completion}

- Touchscreen and all 3 physical buttons working in iPadOS.

### 当前范围 {#input-limits}

- None.

### 下一步 {#input-next_action}

- Maintain stability.

### 证据 {#input-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/Y2qSecTsTouch.cpp)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/ButtonProbe.cpp)
- `device`: [input verified on real Samsung Galaxy S20+ 5G \(SM-G9860, TGY\).](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/board.toml)
  Command: <code>Boot Stage 11 on SM-G9860 and verify SHLOG001 ring log via TWRP adb</code>. Revision: `f973643a155d56d4b8ad42858cf60aff067b6d8f`.

## 电源 {#power}

`device-verified`

组件: `ShengPlatformPower`.

### 硬件与依赖 {#power-inputs}

- MAX77705 fuel gauge &amp; charger on QUP SE0 I2C \(0x36/0x66/0x69\); SM8250 APPS RSC DRV2 RPMh \(0x18220000\).

### 配置 {#power-configuration}

- pmgr=2 t970-battery=1.

### 操作步骤 {#power-procedure}

- Implemented Y2qSe0I2c.cpp and shared Y2qRpmh.cpp \(t970\_rpmh\_write/lock/unlock\) for battery, USB, and ADSP rails.

### 开发经验 {#power-findings}

- \[t970 battery\] st 2 soc 100.0% 4335mV 50mA 32.3C, charging and clean shutdown verified.

### 完成条件 {#power-completion}

- Accurate battery %, charging detection, clean shutdown, and shared RPMh rail voting.

### 当前范围 {#power-limits}

- None.

### 下一步 {#power-next_action}

- None.

### 证据 {#power-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/Y2qSe0I2c.cpp)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/T970Battery.cpp)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/Y2qRpmh.cpp)
- `device`: [power verified on real Samsung Galaxy S20+ 5G \(SM-G9860, TGY\).](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/board.toml)
  Command: <code>Boot Stage 11 on SM-G9860 and verify SHLOG001 ring log via TWRP adb</code>. Revision: `f973643a155d56d4b8ad42858cf60aff067b6d8f`.

## 音频 {#audio}

`device-verified`

### 硬件与依赖 {#audio-inputs}

- SM-G9860 adsp.mdt+b00..b20 -&gt; adsp.mbn \(23 MB\); pil\_adsp\_region@8a700000; pil\_cvp\_region@8de00000; dual CS35L41 stereo amps on QUP SE11 \(GPIO 60/61\) at 0x40 \(bottom/R, reset GPIO 69\) and 0x41 \(earpiece/L, reset GPIO 75\).

### 配置 {#audio-configuration}

- t970-adsp=2 t970-audio=32 + T970Audio.driver HAL in gpu.addon mounted over /System/Library/Audio/Plug-Ins/HAL.

### 操作步骤 {#audio-procedure}

- Squashed S20+ adsp.mbn, adapted T970Audio.cpp for dual stereo CS35L41 amps \(GPIO 69 &amp; 75\), cross-compiled and 4K-signed T970Audio.driver on Linux.

### 开发经验 {#audio-findings}

- Hardware-verified in Stage 11: \[adsp\] st=13 rdy=132ms, both CS35L41 amps \(35a40/b03a0\) 0 I2C errors, 1 kHz test tone + 1.8M iOS CoreAudio frames played with 0 gaps and working volume control.

### 完成条件 {#audio-completion}

- Stereo speaker output and volume control working in iPadOS.

### 当前范围 {#audio-limits}

- Microphone capture not yet tuned.

### 下一步 {#audio-next_action}

- Optional: test microphone capture path.

### 证据 {#audio-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/T970Adsp.cpp)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/T970Audio.cpp)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/hal/T970AudioPlugIn.c)
- `device`: [audio verified on real Samsung Galaxy S20+ 5G \(SM-G9860, TGY\).](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/board.toml)
  Command: <code>Boot Stage 11 on SM-G9860 and verify SHLOG001 ring log via TWRP adb</code>. Revision: `f973643a155d56d4b8ad42858cf60aff067b6d8f`.

## usb {#usb}

`implemented`

组件: `QcomDwc3`.

### 硬件与依赖 {#usb-inputs}

- SM8250 DWC3 @ 0xa600000, HS PHY @ 0x88e3000 \(ldoa5/12/2\), QMP SS PHY @ 0x88e8000 \(ldoa18/9\), MAX77705 MUIC @ 0x66 \(COM\_USB 0x09\).

### 配置 {#usb-configuration}

- t970-usb=39 t970-fsid=1 + AppleUSBXDCI &amp; AppleUSBDeviceMux in \[kernel.prelink\] roots.

### 操作步骤 {#usb-procedure}

- Adapted build-qcom-dwc3.py Mach-O symbol globalization for Linux, added MAX77705 MUIC COM\_USB switch and CC status read in T970UsbProbe.cpp.

### 开发经验 {#usb-findings}

- Stage 11b verified real libQcomDwc3.a \(QcomDwc3Sm8250.late.o + T970UsbProbe.o + usb-bindings.o\) linked and deployed to sda38.

### 完成条件 {#usb-completion}

- Host PC \(Finder/iTunes/usbmuxd\) enumerates iPadOS over USB-C and completes pairing.

### 当前范围 {#usb-limits}

- Awaiting Stage 11b reboot test on real SM-G9860.

### 下一步 {#usb-next_action}

- Boot Stage 11b and verify USB enumeration + \[dwc3\] log.

### 证据 {#usb-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/T970UsbProbe.cpp)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/scripts/build-qcom-dwc3.py)

## sensors {#sensors}

`planned`

### 硬件与依赖 {#sensors-inputs}

- SM-G9860 slpi.mdt + slpi.b00..b20 available on /dev/block/by-name/apnhlos.

### 配置 {#sensors-configuration}

- Pending Stage 12a.

### 操作步骤 {#sensors-procedure}

- Squash slpi.mbn, pack into gpu.addon, integrate T970Sensors.cpp.

### 开发经验 {#sensors-findings}

- SLPI firmware files confirmed present on apnhlos partition.

### 完成条件 {#sensors-completion}

- Accelerometer/gyroscope reporting and iPadOS auto-rotation working.

### 当前范围 {#sensors-limits}

- Not yet started.

### 下一步 {#sensors-next_action}

- Stage 12a bring-up after Stage 11b USB/backlight verification.

### 证据 {#sensors-evidence}

按下一步操作收集证据。

## haptics {#haptics}

`planned`

### 硬件与依赖 {#haptics-inputs}

- Cirrus Logic cs40l25a haptic driver on I2C \(live\_fdt.dts line 30080\) + cs40l25a.wmfw in /vendor/firmware.

### 配置 {#haptics-configuration}

- Pending Stage 12b.

### 操作步骤 {#haptics-procedure}

- Write I2C driver for cs40l25a or adapt T970Haptics.

### 开发经验 {#haptics-findings}

- S20+ uses cs40l25a \(I2C\) instead of Tab S7+'s RPMh LRA.

### 完成条件 {#haptics-completion}

- Haptic feedback working in iPadOS.

### 当前范围 {#haptics-limits}

- Not yet started.

### 下一步 {#haptics-next_action}

- Stage 12b bring-up.

### 证据 {#haptics-evidence}

按下一步操作收集证据。

## wifi {#wifi}

`planned`

### 硬件与依赖 {#wifi-inputs}

- Broadcom BCM4375B1 Wi-Fi on PCIe RC0 \(firmware in /vendor/etc/wifi: bcmdhd\_sta.bin\_b1, bcmdhd\_clm.blob, nvram.txt\_CS01\_semco\_b1\).

### 配置 {#wifi-configuration}

- Pending Stage 12c.

### 操作步骤 {#wifi-procedure}

- Bring up SM8250 PCIe RC0 enumeration for Broadcom BCM4375B1 and port bcmdhd/mac80211 interface.

### 开发经验 {#wifi-findings}

- Verified from SM-G9860 EROFS /vendor partition: S20+ uses Broadcom BCM4375B1 \(bcmdhd\), NOT Qualcomm QCA6390 \(ath11k\).

### 完成条件 {#wifi-completion}

- Wi-Fi scanning, association, and IP connectivity working in iPadOS.

### 当前范围 {#wifi-limits}

- Requires Broadcom driver \(cannot reuse gts7xlwifi ath11k directly\).

### 下一步 {#wifi-next_action}

- Stage 12c PCIe RC0 + BCM4375B1 bring-up.

### 证据 {#wifi-evidence}

按下一步操作收集证据。

## bluetooth {#bluetooth}

`planned`

### 硬件与依赖 {#bluetooth-inputs}

- Broadcom BCM4375B1 Bluetooth companion over QUP UART.

### 配置 {#bluetooth-configuration}

- Pending Stage 12c.

### 操作步骤 {#bluetooth-procedure}

- Identify BT UART/GPIO pins in live\_fdt.dts and bring up Broadcom HCI firmware download.

### 开发经验 {#bluetooth-findings}

- Paired with Broadcom BCM4375B1 \(not QCA6390\).

### 完成条件 {#bluetooth-completion}

- Bluetooth scanning and pairing working in iPadOS.

### 当前范围 {#bluetooth-limits}

- Not yet started.

### 下一步 {#bluetooth-next_action}

- Stage 12c alongside Wi-Fi.

### 证据 {#bluetooth-evidence}

按下一步操作收集证据。

## camera {#camera}

`planned`

### 硬件与依赖 {#camera-inputs}

- SM-G9860 Qualcomm CCI camera sensors.

### 配置 {#camera-configuration}

- Pending Stage 13.

### 操作步骤 {#camera-procedure}

- Identify sensor I2C/CCI IDs and power rails from live\_fdt.dts.

### 开发经验 {#camera-findings}

- Pending.

### 完成条件 {#camera-completion}

- Front/rear camera preview working in iPadOS.

### 当前范围 {#camera-limits}

- Not yet started.

### 下一步 {#camera-next_action}

- Stage 13 after sensors, haptics, and wireless.

### 证据 {#camera-evidence}

按下一步操作收集证据。

## 诊断 {#diagnostics}

`device-verified`

### 硬件与依赖 {#diagnostics-inputs}

- Dedicated 512 MiB SHLOG001 ring buffer at the tail of sda39 \(block 6410235\), framebuffer panic screen \(--panic-screen --no-reset\).

### 配置 {#diagnostics-configuration}

- boot-progress=3 log=1 panic\_on\_crash\_disabled=1.

### 操作步骤 {#diagnostics-procedure}

- Enabled persistent 2-second ring buffer logging to sda39 and on-screen panic output; verified binary pull via TWRP adb exec-out dd.

### 开发经验 {#diagnostics-findings}

- SHLOG001 captures full kernel, UFS, GPU, DPU, Backlight, Battery, ADSP, Audio, and USB telemetry across reboots.

### 完成条件 {#diagnostics-completion}

- Persistent boot logs and panic diagnostics readable offline from TWRP.

### 当前范围 {#diagnostics-limits}

- None.

### 下一步 {#diagnostics-next_action}

- Maintain diagnostic rows as Stage 12/13 drivers are added.

### 证据 {#diagnostics-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/BootLog.c)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/BootProgress.c)
- `device`: [diagnostics verified on real Samsung Galaxy S20+ 5G \(SM-G9860, TGY\).](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/board.toml)
  Command: <code>Boot Stage 11 on SM-G9860 and verify SHLOG001 ring log via TWRP adb</code>. Revision: `f973643a155d56d4b8ad42858cf60aff067b6d8f`.

## 网络 {#network}

`planned`

### 硬件与依赖 {#network-inputs}

- Broadcom BCM4375B1 Wi-Fi \(PCIe RC0\) and Bluetooth \(QUP UART\); firmware extracted from /vendor/etc/wifi.

### 配置 {#network-configuration}

- Pending Stage 12c.

### 操作步骤 {#network-procedure}

- Bring up SM8250 PCIe RC0 for Broadcom BCM4375B1 and integrate network interface with iPadOS.

### 开发经验 {#network-findings}

- S20+ uses Broadcom BCM4375B1 \(bcmdhd\), distinct from Tab S7+ QCA6390 \(ath11k\).

### 完成条件 {#network-completion}

- Wi-Fi / network stack operational in iPadOS.

### 当前范围 {#network-limits}

- Requires Broadcom bcmdhd driver bring-up.

### 下一步 {#network-next_action}

- Start Stage 12c PCIe RC0 enumeration.

### 证据 {#network-evidence}

按下一步操作收集证据。

## 镜像组装 {#packaging}

`implemented`

组件: `XnuPrelink`, `DarwinBoot`.

### 硬件与依赖 {#packaging-inputs}

- UniXNU Format 2 board repository layout, Linux/WSL2 cross-build scripts, 4K codesign workflow.

### 配置 {#packaging-configuration}

- board.toml \[package\] and \[payload.adt\]; clean .gitignore excluding all proprietary firmware blobs.

### 操作步骤 {#packaging-procedure}

- Packaged kernel.macho, kernel.macho.adt, kernel.macho.trustcache, unixnu.toml, and gpu.addon \(GPU + ADSP + Audio HAL\) for sda38 ESP deployment.

### 开发经验 {#packaging-findings}

- End-to-end Linux cross-build and sda38 deployment verified through Stage 11b.

### 完成条件 {#packaging-completion}

- Clean public board repository passing porting-record CI with reproducible patches and firmware manifest.

### 当前范围 {#packaging-limits}

- Requires user-extracted SM-G9860 firmware per proprietary-files.txt.

### 下一步 {#packaging-next_action}

- Keep unixnu.lock and porting.toml updated on each milestone.

### 证据 {#packaging-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/scripts/package.sh)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/proprietary-files.txt)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/README.md)

</div>
