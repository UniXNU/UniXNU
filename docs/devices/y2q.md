# Samsung Galaxy S20+ 5G \(SM-G9860, y2q\) / SM8250 UniXNU bring-up

[joelammm/UniXNU-y2q](https://github.com/joelammm/UniXNU-y2q)

<div v-pre>

Samsung Galaxy S20+ 5G \(SM-G9860, y2q, SM8250\) UniXNU Format 2 port running iPadOS 17.7.11 \(21H461\) with lossless Android dual-boot, Adreno 650 GPU + DPU direct scanout, stereo CS35L41 audio, touchscreen, battery/charging, and Stage 11b USB + backlight.

Source record: [porting.toml](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/porting.toml), `8eedbbba877de261a798db9250e5c48b2a4739b0`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `device-verified` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `implemented` |
| [GPU](#gpu) | `device-verified` |
| [Input](#input) | `device-verified` |
| [Power](#power) | `device-verified` |
| [Audio](#audio) | `device-verified` |
| [usb](#usb) | `implemented` |
| [sensors](#sensors) | `planned` |
| [haptics](#haptics) | `planned` |
| [wifi](#wifi) | `planned` |
| [bluetooth](#bluetooth) | `planned` |
| [camera](#camera) | `planned` |
| [Diagnostics](#diagnostics) | `device-verified` |
| [Network](#network) | `planned` |
| [Image assembly](#packaging) | `implemented` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`, `AppleKeyStoreState`.

### Hardware and dependencies {#configuration-inputs}

- Stock SM-G9860 \(TGY, G9860ZHSCHYA1\) boot.img \(Android boot header v2, page\_size=4096, 64 MiB partition\).
- Live TWRP dump: Machine model 'Samsung Y2Q PROJECT - PVR Rev05 \(board-id,14\)', qcom,msm-id=&lt;0x164 0x20001&gt;, qcom,board-id=&lt;0x8 0xe&gt;.
- Reference ports: FFT-infra/UniXNU-sm8250-common, rui12366B/UniXNU-gts7xlwifi \(Samsung SM8250\), leh0726/G986N-iOS \(y2qPkg UEFI\).

### Configuration {#configuration-configuration}

- board.toml schema\_version=2 targeting SM8250 and ipados-17.7.11-21H461; configs/y2q\_defconfig; feeds.toml pinned to UniXNU-sm8250-common.

### Procedure {#configuration-procedure}

- Configured WSL2 Ubuntu-24.04 Linux cross-build toolchain \(clang-24, lld, iPhoneOS17.5.sdk, Rust aarch64-apple-ios, Meson 1.12.1, rcodesign 4K signing shim\) and built kernel + payload + userspace GPU/Audio addons.

### Development findings {#configuration-findings}

- ABL requires Android boot v2 with BootShim text\_offset=0x80000.
- Rebooting from TWRP via \`adb reboot\` leaves PARAM\_BOOT\_RECOVERY\_ENTER set; must use TWRP UI Reboot-&gt;System.

### Completion criteria {#configuration-completion}

- All board configs, patches, and userspace cross-builds succeed reproducibly.

### Current limits {#configuration-limits}

- External upstream diffs for UniXNU/AdrenoMetal/Mesa/metal2vulkan are stored in patches/external/.

### Next action {#configuration-next_action}

- Run porting-record.py check in CI.

### Evidence {#configuration-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/board.toml)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/configs/y2q_defconfig)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/patches/xnu/series)

## Firmware and boot {#firmware}

`implemented`

### Hardware and dependencies {#firmware-inputs}

- SM-G9860 /vendor/firmware \(a650\_gmu.bin, a650\_sqe.fw\), /dev/block/by-name/apnhlos \(a650\_zap.\*, adsp.\*\), Mu-Silicium y2qPkg.

### Configuration {#firmware-configuration}

- board.toml \[firmware\] points to Platforms/Samsung/y2qPkg/y2q.dsc; proprietary blobs excluded from git and indexed by SHA-256 in proprietary-files.txt.

### Procedure {#firmware-procedure}

- Built SILICIUM\_UEFI.fd, packed Samsung v2 boot.img, verified UEFI -&gt; UniXNU Boot Manager -&gt; DarwinBoot -&gt; XNU handoff on real SM-G9860.

### Development findings {#firmware-findings}

- Stages 1-6 verified on real SM-G9860 hardware: Mu-Silicium UEFI, UniXNU menu, FAT32 payload, DarwinBoot handoff, XNU MMU/AMFI/PMGR init.
- Samsung-signed a650\_zap \(PAS 13\) and adsp.mbn \(PAS 1\) authenticate cleanly via QCOM SCM.

### Completion criteria {#firmware-completion}

- UEFI boots cleanly, loads kernel payload from sda38 ESP, and all signed DSP/GPU firmwares authenticate.

### Current limits {#firmware-limits}

- Broadcom BCM4375B1 Wi-Fi/BT firmware extraction pending Stage 12c.

### Next action {#firmware-next_action}

- Extract slpi.\* for Stage 12a sensors and bcmdhd\_\* for Stage 12c Wi-Fi.

### Evidence {#firmware-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/proprietary-files.txt)

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- SM8250 8-core MPIDR affinities \(0..0x700\), EPSS domains at 0x18591000/2000/3000.

### Configuration {#cpu-configuration}

- smp=1 armcpu-spi-ipi=1 armcpu-spi-ipi-base=544 armcpu-self-ipi=1 cpufreq=3 cpufreq-cap=2000.

### Procedure {#cpu-procedure}

- Relocated software-pended SPI IPI base to 544 \(avoiding Samsung TZ Group 0 reservation 1008..1015\) and enabled 3-cluster EPSS DVFS.

### Development findings {#cpu-findings}

- All 8 cores reach step7 SMP cleanly; CPUFREQ votes 1804/1958/1977 MHz across clusters d0/d1/d2 at 44-48C.

### Completion criteria {#cpu-completion}

- All 8 CPUs active with working IPIs, timer \(19.2 MHz\), and EPSS frequency scaling.

### Current limits {#cpu-limits}

- None.

### Next action {#cpu-next_action}

- Maintain stability.

### Evidence {#cpu-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/CpuFreqProbe.cpp)
- `device`: [cpu verified on real Samsung Galaxy S20+ 5G \(SM-G9860, TGY\).](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/board.toml)
  Command: <code>Boot Stage 11 on SM-G9860 and verify SHLOG001 ring log via TWRP adb</code>. Revision: `f973643a155d56d4b8ad42858cf60aff067b6d8f`.

## Memory and DMA {#memory}

`device-verified`

### Hardware and dependencies {#memory-inputs}

- SM-G9860 12 GiB DRAM map \(3 banks\), cont\_splash\_region@9c000000, pil\_adsp\_region@8a700000, pil\_cvp\_region@8de00000, GPU ZAP@9031a000.

### Configuration {#memory-configuration}

- t970-dram-end=0x280000000; 7,103 MiB available to XNU; reserved holes match live FDT.

### Procedure {#memory-procedure}

- Verified all reserved regions against SM-G9860 /proc/iomem and live\_fdt.dts.

### Development findings {#memory-findings}

- XNU reports MEM totalMiB=7103 with zero DRAM conflicts across GPU, DPU, UFS, and ADSP.

### Completion criteria {#memory-completion}

- All handoff and peripheral carveouts mapped without conflict.

### Current limits {#memory-limits}

- None.

### Next action {#memory-next_action}

- Maintain carveout map when adding SLPI/PCIe.

### Evidence {#memory-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/dts/board.dts)
- `device`: [memory verified on real Samsung Galaxy S20+ 5G \(SM-G9860, TGY\).](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/board.toml)
  Command: <code>Boot Stage 11 on SM-G9860 and verify SHLOG001 ring log via TWRP adb</code>. Revision: `f973643a155d56d4b8ad42858cf60aff067b6d8f`.

## Storage and root {#storage}

`device-verified`

Components: `ShengUfs`, `VirtioMmioBlock`, `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- SM-G9860 128 GiB UFS sda GPT resized losslessly: sda37 \(82.6 GiB Android userdata untouched\), sda38 \(512 MiB FAT32 ESP\), sda39 \(24.484 GiB unixnu\).

### Configuration {#storage-configuration}

- native-ufs-root=1 native-ufs-stream=0xe0 native-ufs-stream2=0x4e0 t970-ufs-data=1 ufsrw=1 t970-fsid=1 log=1.

### Procedure {#storage-procedure}

- Locked ShengUfs to sda39 \(0x17a6c00..0x1dc5ffa\), verified SHNGROOT OS + SystemOS + 15 GiB RW APFS Data + 512 MiB SHLOG001 BootLog.

### Development findings {#storage-findings}

- Over 300k UFS requests and 1.1M 4K verified blocks with 0 failures.
- Preloaded iPadOS system apps \(445 MiB, 4214 files\) copied and migrated cleanly \(fail=0 err=0\).

### Completion criteria {#storage-completion}

- Full verified root + SystemOS union + RW APFS Data + persistent SHLOG001 ring buffer on sda39 with Android sda37 untouched.

### Current limits {#storage-limits}

- None.

### Next action {#storage-next_action}

- Keep ShengUfs locked to sda39.

### Evidence {#storage-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/board.toml)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/patches/xnu/t970-ufs-data-mount.patch)
- `device`: [storage verified on real Samsung Galaxy S20+ 5G \(SM-G9860, TGY\).](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/board.toml)
  Command: <code>Boot Stage 11 on SM-G9860 and verify SHLOG001 ring log via TWRP adb</code>. Revision: `f973643a155d56d4b8ad42858cf60aff067b6d8f`.

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- Samsung S6E3HAB\_AMB677TY01 WQHD AMOLED panel \(1440x3200, dsi\_cmd\_mode, bl\_ctrl\_dcs, single DSI0 @ 0xae94000, GOP @ 0x9c000000\).

### Configuration {#display-configuration}

- offline-mobile-graphics-load=1 offline-legacy-gop=1 dpu-scanout=2 wallpaper-freeze=1 vsync=60 t970-fb-wc=1 t970-fb-src-wb=1.

### Procedure {#display-procedure}

- Enabled GOP scanout, DPU direct scanout \(dpu-scanout=2\), and adapted BacklightProbe for S6E3HAB single-DSI0.

### Development findings {#display-findings}

- DPU direct scanout verified: \[direct\] st 1 flips 6501 mapfail 0 copy 0.
- BacklightProbe published AppleARMBacklight \(L st=3, 0 transfer errors\); Stage 11b fixes sawtooth flicker by using monotonic 4..255 little-endian 0x51 + one-shot 0x53 0x28 smooth dimming.

### Completion criteria {#display-completion}

- Smooth 60 Hz direct scanout and linear flicker-free panel brightness control.

### Current limits {#display-limits}

- Stage 11b monotonic backlight fix deployed to sda38, awaiting reboot verification.

### Next action {#display-next_action}

- Verify Stage 11b brightness slider on real SM-G9860.

### Evidence {#display-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/BacklightProbe.cpp)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/BacklightCore.h)

## GPU {#gpu}

`device-verified`

Components: `Adreno650`.

### Hardware and dependencies {#gpu-inputs}

- Adreno 650 \(SM8250\), Samsung a650\_gmu.bin / a650\_sqe.fw / a650\_zap.\*, Mesa Turnip \(ios\), metal2vulkan Rust bridge, NativeAdrenoMetal.bundle.

### Configuration {#gpu-configuration}

- pipa-gpu=12 pipa-turnip-debug=noubwc,nocb gpu-addon=1 fb-gpu=1 + 21H461 BGRA8 text\_fixups.

### Procedure {#gpu-procedure}

- Brought up A650 kernel driver \(GMU v20010008, HFI, GX 670 MHz, CP a6500c0d, ZAP PAS 13, SPI 300\), cross-built Mesa Turnip + metal2vulkan on Linux with A650 8-bit lowering and XR10 \(550..555/94/92..93\) format remapping, 4K-signed and embedded in gpu.addon.

### Development findings {#gpu-findings}

- Hardware-verified in Stage 9h/10/11: 4,504/4,504 GPU frames \(0 fail/abandon\), 10,018 submissions, 17,141 IBs, backboardd + SpringBoard + Preferences + Widgets all GPU-accelerated with 0 crashes.

### Completion criteria {#gpu-completion}

- Full Adreno 650 kernel + Turnip Vulkan + metal2vulkan Metal stack rendering iPadOS SpringBoard and apps cleanly.

### Current limits {#gpu-limits}

- Some sandboxed apps \(e.g. PosterBoard/mediaserverd\) still report VK\_ERROR\_INITIALIZATION\_FAILED; core UI and Settings work cleanly.

### Next action {#gpu-next_action}

- Optional: investigate remaining sandboxed app Vulkan init.

### Evidence {#gpu-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/patches/external/0097-y2q-optional-storage-8bit.patch)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/patches/external/AdrenoMetal.diff)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/patches/external/mesa_turnip.diff)
- `device`: [gpu verified on real Samsung Galaxy S20+ 5G \(SM-G9860, TGY\).](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/board.toml)
  Command: <code>Boot Stage 11 on SM-G9860 and verify SHLOG001 ring log via TWRP adb</code>. Revision: `f973643a155d56d4b8ad42858cf60aff067b6d8f`.

## Input {#input}

`device-verified`

Components: `ShengHidInput`, `QcomGeniSpi`, `ShengNovatekTouch`.

### Hardware and dependencies {#input-inputs}

- Samsung sec\_ts Y79A touchscreen \(TLMM NORTH GPIO 12/13/15\) + s2dos05 display PMIC \(TLMM SOUTH GPIO 62/63\); PM8150L PON/GPIO physical buttons.

### Configuration {#input-configuration}

- offline-hid-input=1 offline-key-events=1 alioth-bt=3 native-touch=1 touch-hid=1 t970-touch-xform=0.

### Procedure {#input-procedure}

- Implemented Y2qSecTsTouch.cpp for s2dos05 power + sec\_ts Y79A polling and mapped Power / Vol+ / Vol- in ButtonProbe.cpp.

### Development findings {#input-findings}

- Touchscreen ready=1@67ms with 0 errors and smooth multi-touch/edge gestures; Power, Vol+, Vol- all verified.

### Completion criteria {#input-completion}

- Touchscreen and all 3 physical buttons working in iPadOS.

### Current limits {#input-limits}

- None.

### Next action {#input-next_action}

- Maintain stability.

### Evidence {#input-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/Y2qSecTsTouch.cpp)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/ButtonProbe.cpp)
- `device`: [input verified on real Samsung Galaxy S20+ 5G \(SM-G9860, TGY\).](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/board.toml)
  Command: <code>Boot Stage 11 on SM-G9860 and verify SHLOG001 ring log via TWRP adb</code>. Revision: `f973643a155d56d4b8ad42858cf60aff067b6d8f`.

## Power {#power}

`device-verified`

Components: `ShengPlatformPower`.

### Hardware and dependencies {#power-inputs}

- MAX77705 fuel gauge &amp; charger on QUP SE0 I2C \(0x36/0x66/0x69\); SM8250 APPS RSC DRV2 RPMh \(0x18220000\).

### Configuration {#power-configuration}

- pmgr=2 t970-battery=1.

### Procedure {#power-procedure}

- Implemented Y2qSe0I2c.cpp and shared Y2qRpmh.cpp \(t970\_rpmh\_write/lock/unlock\) for battery, USB, and ADSP rails.

### Development findings {#power-findings}

- \[t970 battery\] st 2 soc 100.0% 4335mV 50mA 32.3C, charging and clean shutdown verified.

### Completion criteria {#power-completion}

- Accurate battery %, charging detection, clean shutdown, and shared RPMh rail voting.

### Current limits {#power-limits}

- None.

### Next action {#power-next_action}

- None.

### Evidence {#power-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/Y2qSe0I2c.cpp)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/T970Battery.cpp)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/Y2qRpmh.cpp)
- `device`: [power verified on real Samsung Galaxy S20+ 5G \(SM-G9860, TGY\).](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/board.toml)
  Command: <code>Boot Stage 11 on SM-G9860 and verify SHLOG001 ring log via TWRP adb</code>. Revision: `f973643a155d56d4b8ad42858cf60aff067b6d8f`.

## Audio {#audio}

`device-verified`

### Hardware and dependencies {#audio-inputs}

- SM-G9860 adsp.mdt+b00..b20 -&gt; adsp.mbn \(23 MB\); pil\_adsp\_region@8a700000; pil\_cvp\_region@8de00000; dual CS35L41 stereo amps on QUP SE11 \(GPIO 60/61\) at 0x40 \(bottom/R, reset GPIO 69\) and 0x41 \(earpiece/L, reset GPIO 75\).

### Configuration {#audio-configuration}

- t970-adsp=2 t970-audio=32 + T970Audio.driver HAL in gpu.addon mounted over /System/Library/Audio/Plug-Ins/HAL.

### Procedure {#audio-procedure}

- Squashed S20+ adsp.mbn, adapted T970Audio.cpp for dual stereo CS35L41 amps \(GPIO 69 &amp; 75\), cross-compiled and 4K-signed T970Audio.driver on Linux.

### Development findings {#audio-findings}

- Hardware-verified in Stage 11: \[adsp\] st=13 rdy=132ms, both CS35L41 amps \(35a40/b03a0\) 0 I2C errors, 1 kHz test tone + 1.8M iOS CoreAudio frames played with 0 gaps and working volume control.

### Completion criteria {#audio-completion}

- Stereo speaker output and volume control working in iPadOS.

### Current limits {#audio-limits}

- Microphone capture not yet tuned.

### Next action {#audio-next_action}

- Optional: test microphone capture path.

### Evidence {#audio-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/T970Adsp.cpp)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/T970Audio.cpp)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/hal/T970AudioPlugIn.c)
- `device`: [audio verified on real Samsung Galaxy S20+ 5G \(SM-G9860, TGY\).](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/board.toml)
  Command: <code>Boot Stage 11 on SM-G9860 and verify SHLOG001 ring log via TWRP adb</code>. Revision: `f973643a155d56d4b8ad42858cf60aff067b6d8f`.

## usb {#usb}

`implemented`

Components: `QcomDwc3`.

### Hardware and dependencies {#usb-inputs}

- SM8250 DWC3 @ 0xa600000, HS PHY @ 0x88e3000 \(ldoa5/12/2\), QMP SS PHY @ 0x88e8000 \(ldoa18/9\), MAX77705 MUIC @ 0x66 \(COM\_USB 0x09\).

### Configuration {#usb-configuration}

- t970-usb=39 t970-fsid=1 + AppleUSBXDCI &amp; AppleUSBDeviceMux in \[kernel.prelink\] roots.

### Procedure {#usb-procedure}

- Adapted build-qcom-dwc3.py Mach-O symbol globalization for Linux, added MAX77705 MUIC COM\_USB switch and CC status read in T970UsbProbe.cpp.

### Development findings {#usb-findings}

- Stage 11b verified real libQcomDwc3.a \(QcomDwc3Sm8250.late.o + T970UsbProbe.o + usb-bindings.o\) linked and deployed to sda38.

### Completion criteria {#usb-completion}

- Host PC \(Finder/iTunes/usbmuxd\) enumerates iPadOS over USB-C and completes pairing.

### Current limits {#usb-limits}

- Awaiting Stage 11b reboot test on real SM-G9860.

### Next action {#usb-next_action}

- Boot Stage 11b and verify USB enumeration + \[dwc3\] log.

### Evidence {#usb-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/T970UsbProbe.cpp)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/scripts/build-qcom-dwc3.py)

## sensors {#sensors}

`planned`

### Hardware and dependencies {#sensors-inputs}

- SM-G9860 slpi.mdt + slpi.b00..b20 available on /dev/block/by-name/apnhlos.

### Configuration {#sensors-configuration}

- Pending Stage 12a.

### Procedure {#sensors-procedure}

- Squash slpi.mbn, pack into gpu.addon, integrate T970Sensors.cpp.

### Development findings {#sensors-findings}

- SLPI firmware files confirmed present on apnhlos partition.

### Completion criteria {#sensors-completion}

- Accelerometer/gyroscope reporting and iPadOS auto-rotation working.

### Current limits {#sensors-limits}

- Not yet started.

### Next action {#sensors-next_action}

- Stage 12a bring-up after Stage 11b USB/backlight verification.

### Evidence {#sensors-evidence}

Collect evidence using the next action.

## haptics {#haptics}

`planned`

### Hardware and dependencies {#haptics-inputs}

- Cirrus Logic cs40l25a haptic driver on I2C \(live\_fdt.dts line 30080\) + cs40l25a.wmfw in /vendor/firmware.

### Configuration {#haptics-configuration}

- Pending Stage 12b.

### Procedure {#haptics-procedure}

- Write I2C driver for cs40l25a or adapt T970Haptics.

### Development findings {#haptics-findings}

- S20+ uses cs40l25a \(I2C\) instead of Tab S7+'s RPMh LRA.

### Completion criteria {#haptics-completion}

- Haptic feedback working in iPadOS.

### Current limits {#haptics-limits}

- Not yet started.

### Next action {#haptics-next_action}

- Stage 12b bring-up.

### Evidence {#haptics-evidence}

Collect evidence using the next action.

## wifi {#wifi}

`planned`

### Hardware and dependencies {#wifi-inputs}

- Broadcom BCM4375B1 Wi-Fi on PCIe RC0 \(firmware in /vendor/etc/wifi: bcmdhd\_sta.bin\_b1, bcmdhd\_clm.blob, nvram.txt\_CS01\_semco\_b1\).

### Configuration {#wifi-configuration}

- Pending Stage 12c.

### Procedure {#wifi-procedure}

- Bring up SM8250 PCIe RC0 enumeration for Broadcom BCM4375B1 and port bcmdhd/mac80211 interface.

### Development findings {#wifi-findings}

- Verified from SM-G9860 EROFS /vendor partition: S20+ uses Broadcom BCM4375B1 \(bcmdhd\), NOT Qualcomm QCA6390 \(ath11k\).

### Completion criteria {#wifi-completion}

- Wi-Fi scanning, association, and IP connectivity working in iPadOS.

### Current limits {#wifi-limits}

- Requires Broadcom driver \(cannot reuse gts7xlwifi ath11k directly\).

### Next action {#wifi-next_action}

- Stage 12c PCIe RC0 + BCM4375B1 bring-up.

### Evidence {#wifi-evidence}

Collect evidence using the next action.

## bluetooth {#bluetooth}

`planned`

### Hardware and dependencies {#bluetooth-inputs}

- Broadcom BCM4375B1 Bluetooth companion over QUP UART.

### Configuration {#bluetooth-configuration}

- Pending Stage 12c.

### Procedure {#bluetooth-procedure}

- Identify BT UART/GPIO pins in live\_fdt.dts and bring up Broadcom HCI firmware download.

### Development findings {#bluetooth-findings}

- Paired with Broadcom BCM4375B1 \(not QCA6390\).

### Completion criteria {#bluetooth-completion}

- Bluetooth scanning and pairing working in iPadOS.

### Current limits {#bluetooth-limits}

- Not yet started.

### Next action {#bluetooth-next_action}

- Stage 12c alongside Wi-Fi.

### Evidence {#bluetooth-evidence}

Collect evidence using the next action.

## camera {#camera}

`planned`

### Hardware and dependencies {#camera-inputs}

- SM-G9860 Qualcomm CCI camera sensors.

### Configuration {#camera-configuration}

- Pending Stage 13.

### Procedure {#camera-procedure}

- Identify sensor I2C/CCI IDs and power rails from live\_fdt.dts.

### Development findings {#camera-findings}

- Pending.

### Completion criteria {#camera-completion}

- Front/rear camera preview working in iPadOS.

### Current limits {#camera-limits}

- Not yet started.

### Next action {#camera-next_action}

- Stage 13 after sensors, haptics, and wireless.

### Evidence {#camera-evidence}

Collect evidence using the next action.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- Dedicated 512 MiB SHLOG001 ring buffer at the tail of sda39 \(block 6410235\), framebuffer panic screen \(--panic-screen --no-reset\).

### Configuration {#diagnostics-configuration}

- boot-progress=3 log=1 panic\_on\_crash\_disabled=1.

### Procedure {#diagnostics-procedure}

- Enabled persistent 2-second ring buffer logging to sda39 and on-screen panic output; verified binary pull via TWRP adb exec-out dd.

### Development findings {#diagnostics-findings}

- SHLOG001 captures full kernel, UFS, GPU, DPU, Backlight, Battery, ADSP, Audio, and USB telemetry across reboots.

### Completion criteria {#diagnostics-completion}

- Persistent boot logs and panic diagnostics readable offline from TWRP.

### Current limits {#diagnostics-limits}

- None.

### Next action {#diagnostics-next_action}

- Maintain diagnostic rows as Stage 12/13 drivers are added.

### Evidence {#diagnostics-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/BootLog.c)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/package/BootProgress.c)
- `device`: [diagnostics verified on real Samsung Galaxy S20+ 5G \(SM-G9860, TGY\).](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/board.toml)
  Command: <code>Boot Stage 11 on SM-G9860 and verify SHLOG001 ring log via TWRP adb</code>. Revision: `f973643a155d56d4b8ad42858cf60aff067b6d8f`.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Broadcom BCM4375B1 Wi-Fi \(PCIe RC0\) and Bluetooth \(QUP UART\); firmware extracted from /vendor/etc/wifi.

### Configuration {#network-configuration}

- Pending Stage 12c.

### Procedure {#network-procedure}

- Bring up SM8250 PCIe RC0 for Broadcom BCM4375B1 and integrate network interface with iPadOS.

### Development findings {#network-findings}

- S20+ uses Broadcom BCM4375B1 \(bcmdhd\), distinct from Tab S7+ QCA6390 \(ath11k\).

### Completion criteria {#network-completion}

- Wi-Fi / network stack operational in iPadOS.

### Current limits {#network-limits}

- Requires Broadcom bcmdhd driver bring-up.

### Next action {#network-next_action}

- Start Stage 12c PCIe RC0 enumeration.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`implemented`

Components: `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#packaging-inputs}

- UniXNU Format 2 board repository layout, Linux/WSL2 cross-build scripts, 4K codesign workflow.

### Configuration {#packaging-configuration}

- board.toml \[package\] and \[payload.adt\]; clean .gitignore excluding all proprietary firmware blobs.

### Procedure {#packaging-procedure}

- Packaged kernel.macho, kernel.macho.adt, kernel.macho.trustcache, unixnu.toml, and gpu.addon \(GPU + ADSP + Audio HAL\) for sda38 ESP deployment.

### Development findings {#packaging-findings}

- End-to-end Linux cross-build and sda38 deployment verified through Stage 11b.

### Completion criteria {#packaging-completion}

- Clean public board repository passing porting-record CI with reproducible patches and firmware manifest.

### Current limits {#packaging-limits}

- Requires user-extracted SM-G9860 firmware per proprietary-files.txt.

### Next action {#packaging-next_action}

- Keep unixnu.lock and porting.toml updated on each milestone.

### Evidence {#packaging-evidence}

- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/scripts/package.sh)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/proprietary-files.txt)
- `source`: [Tracked in UniXNU-y2q repository.](https://github.com/joelammm/UniXNU-y2q/blob/8eedbbba877de261a798db9250e5c48b2a4739b0/README.md)

</div>
