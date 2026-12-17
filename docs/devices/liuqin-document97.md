# Xiaomi Pad 6 Pro \(liuqin\): UniXNU first boot on the SM8475 pong stack \(document97\)

[document97/UniXNU-liuqin](https://github.com/document97/UniXNU-liuqin)

<div v-pre>

Xiaomi Pad 6 Pro \(liuqin\) running native 2.8K iPadOS 18.7.10 \(22H374 / Darwin 24\) on SM8475: UEFI, 8-core SMP, UFS/APFS, Adreno 730 GPU, NT36532 touch, KTZ8866 backlight, 2.8K native keyboard, ADSP battery, USB-CDC + panic flush, and QCA6490 Wi-Fi are device-verified; audio \(CS35L41\) and Bluetooth remain pending

Source record: [porting.toml](https://github.com/document97/UniXNU-liuqin/blob/099f2869e51b17c740c449c9432351bc7aae203a/porting.toml), `099f2869e51b17c740c449c9432351bc7aae203a`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `device-verified` |
| [Firmware and boot](#firmware) | `device-verified` |
| [Memory and DMA](#memory) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `device-verified` |
| [Storage and root](#storage) | `device-verified` |
| [Image assembly](#packaging) | `device-verified` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [GPU](#gpu) | `device-verified` |
| [Network](#network) | `device-verified` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `device-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`device-verified`

Components: `PongPlatform24`.

### Hardware and dependencies {#configuration-inputs}

- UniXNU-pong SM8475 stack \(CPU, GICv3, UFS, SMMU, Adreno 730, QCA6490\)
- mainline liuqin tree yzddmr6/linux-sm8450-liuqin fe81794b
- stock V14.0.9.0.TMYCNXM uefiplat.cfg and vendor\_boot Cape DTB

### Configuration {#configuration-configuration}

- board.toml selects dts/liuqin.dts, liuqin\_ipados18\_defconfig, uefi-liuqin liuqinPkg, configs/liuqin-board.json, pong\_kb\_ipad810=1, pong\_usb=1, pong\_wifi=1, pong\_adsp=2, liuqin\_touch=1, pong\_backlight=1, and epoch=1796360000

### Procedure {#configuration-procedure}

- Keep PongPlatform24 as the shared SM8475 implementation; isolate liuqin board data in board.toml, configs/liuqin-\*.json, dts/liuqin.dts, and drivers/LiuqinTouch/.
- Validate all XNU patches with scripts/check-xnu-patches.py before CI compilation.

### Development findings {#configuration-findings}

- liuqin shares pong's SoC peripherals \(GIC 0x17100000/0x17180000 stride 0x40000, UFS 0x1d84000 SID 0xe0 SPI 265, SMMU 0x15000000\) and power/volume keys.
- Touch uses QUP0 SE4 spi@990000 / IRQ gpio21 with Novatek NT36532 instead of Goodix.
- QCA6490 WLAN shares gpio80/gpio204 but omits ldoe7 \(pmr735a\_l7\) and vdd-wlan-ipa \(smpe3\).
- All 78 XNU patches are verified for exact unified-diff hunk counts by scripts/check-xnu-patches.py.

### Completion criteria {#configuration-completion}

- Both stage-1 UEFI and stage-2 iPadOS 18.7.10 images boot to SpringBoard on the tablet via RAM-only fastboot boot.

### Current limits {#configuration-limits}

- Internal component, kernel argument and script names retain pong\_\* for the shared SM8475 implementation.
- Memory table currently targets the 8 GB variant.

### Next action {#configuration-next_action}

- Keep board.toml and ci-volume-layout.json synced with active kernel builds and add 12 GB memory profile documentation if needed.

### Evidence {#configuration-evidence}

- `source`: [Board data file read by scripts/make-pong-adt-ipados18.py --board liuqin.](https://github.com/document97/UniXNU-liuqin/blob/099f2869e51b17c740c449c9432351bc7aae203a/configs/liuqin-board.json)
- `device`: [Booted liuqin-xnu-initial.img via RAM-only fastboot boot to native 1800x2880 iPadOS 18.7.10 SpringBoard with 8-core SMP, GPU, touch, backlight, 2.8K keyboard, USB-CDC console and Wi-Fi.](https://github.com/document97/UniXNU-liuqin/actions/runs/47274391177)
  Command: <code>fastboot boot liuqin-xnu-initial.img</code>. Revision: `2caeaee1b738864218f6b8a0be17af7e88061773`.

## Firmware and boot {#firmware}

`device-verified`

Components: `PongPlatform24`.

### Hardware and dependencies {#firmware-inputs}

- uefi-liuqin branch liuqin: Platforms/Xiaomi/liuqinPkg derived from pongPkg
- stock Cape SoC base DTB from liuqin vendor\_boot \(msm-id 0x212/0x213/0x21c, board-id 0x10008\)

### Configuration {#firmware-configuration}

- FD 0xA7100000 +0x300000 inside the stock UEFI FD window; SimpleFbDxe GOP on 0xB8000000 1800x2880 stride 7200; Android boot v4 + PONGFAT1 payload container

### Procedure {#firmware-procedure}

- Build uefi-liuqin via liuqin-uefi.yml or package.yml, verify PONGFAT1 CRC32 with scripts/check-pongfat-crc.py, and boot with fastboot boot.

### Development findings {#firmware-findings}

- PongBootMemoryDxe Publish\(\) validates the PONGFAT1 CRC32 over the full FAT image and silently drops mismatched payloads; any local boot image edit must run scripts/check-pongfat-crc.py --fix.
- ExitBootServices and DarwinBoot handoff execute reliably from stock ABL via fastboot boot.

### Completion criteria {#firmware-completion}

- Mu-liuqin.img enters the UniXNU menu and liuqin-xnu-initial.img hands off cleanly to XNU.

### Current limits {#firmware-limits}

- FVMAIN free space in liuqinPkg is tight \(\~2.6 KiB free\).

### Next action {#firmware-next_action}

- Maintain uefi-liuqin sync with DarwinBoot updates while keeping FVMAIN within budget.

### Evidence {#firmware-evidence}

- `source`: [Documents the PONGFAT1 CRC32 layout and verification workflow.](https://github.com/document97/UniXNU-liuqin/blob/099f2869e51b17c740c449c9432351bc7aae203a/docs/pongfat-crc.zh.md)
- `device`: [UEFI + DarwinBoot handed off to XNU 11417.140.69 on liuqin hardware via fastboot boot.](https://github.com/document97/UniXNU-liuqin/actions/runs/47274391177)
  Command: <code>fastboot boot liuqin-xnu-initial.img</code>. Revision: `2caeaee1b738864218f6b8a0be17af7e88061773`.

## Memory and DMA {#memory}

`device-verified`

Components: `PongPlatform24`.

### Hardware and dependencies {#memory-inputs}

- 8 GB unit /memory from stock ABL \(5 banks, 7.81 GiB\)
- union of mainline liuqin reserved-memory, stock V14.0.9.0.TMYCNXM uefiplat.cfg, and SM8475 vendor capture

### Configuration {#memory-configuration}

- 58 distinct reserved ranges excluded; 12 allocatable ranges \(6.33 GiB\); 4 GiB XNU owned window mapped cleanly without overlapping ramoops at 0xA7000000

### Procedure {#memory-procedure}

- python3 scripts/gen-liuqin-memory.py \[--fetch\] \[--dram base:size,...\] regenerates memory config and dts/liuqin.dts.

### Development findings {#memory-findings}

- All stock Reserv/RtData regions including HYP Reserved \(0x830000000 +0x10000000\) are excluded.
- XNU boots to full multi-process iPadOS 18 desktop and runs WebKit/Safari under sustained load without memory translation faults.

### Completion criteria {#memory-completion}

- XNU boots cleanly and operates under heavy userspace and DMA load without memory faults.

### Current limits {#memory-limits}

- 12 GB hardware variants require regenerating configs/liuqin-memory-sm8475.json with their own --dram map.

### Next action {#memory-next_action}

- Optionally add a 12 GB profile once a 12 GB device memory map is contributed.

### Evidence {#memory-evidence}

- `source`: [Generates 5 DRAM banks, 99 reserved entries, and 12 allocatable ranges.](https://github.com/document97/UniXNU-liuqin/blob/099f2869e51b17c740c449c9432351bc7aae203a/scripts/gen-liuqin-memory.py)
- `device`: [Device ran iPadOS 18.7.10 SpringBoard, Safari/WebKit, GPU and 64 MiB Wi-Fi SMMU DMA arena cleanly with zero memory faults.](https://github.com/document97/UniXNU-liuqin/actions/runs/47274391177)
  Command: <code>fastboot boot liuqin-xnu-initial.img</code>. Revision: `2caeaee1b738864218f6b8a0be17af7e88061773`.

## Display {#display}

`device-verified`

Components: `PongPlatform24`.

### Hardware and dependencies {#display-inputs}

- CSOT m81\_42\_02\_0b NT36532 TDDI dual-DSI LCD, 1800x2880 \(900x1440 @ 2x\)
- KTZ8866 backlight at QUP0 SE1 \(i2c@984000, gpio4/gpio5\), addr 0x11, 11-bit brightness

### Configuration {#display-configuration}

- Native 1800x2880 @ 2x display with MiniIOMobileFramebuffer + Adreno 730 scanout
- CONFIG\_XNU\_PONG\_BACKLIGHT=y builds LiuqinBacklight.cpp; pong\_backlight=1 enables brightness slider control

### Procedure {#display-procedure}

- Drive KTZ8866 over GENI I2C at 100 kHz \(LSB, MSB, enable bit\), leaving ABL bias/sink setup intact.
- Apply native 2.8K iPadOS 18 UI compatibility hooks via libpong-ui18.dylib.

### Development findings {#display-findings}

- Native 1800x2880 SpringBoard and apps render cleanly with GPU acceleration.
- KTZ8866 brightness control works via Control Center slider without disturbing panel bias.
- Native 2.8K soft keyboard layout required hooking TextInputUI's 815pt threshold, fixing 0x17-&gt;0x19 iPad flick styling, and setting proportional 900x310 keyboard height in userland/ui\_compat18.c.

### Completion criteria {#display-completion}

- Native 2.8K SpringBoard renders smoothly, brightness slider works, and native soft keyboard layout is properly scaled.

### Current limits {#display-limits}

- Refresh rate stays at ABL-configured mode; no dynamic refresh-rate switching.

### Next action {#display-next_action}

- Keep UI adapter synced with future OS profile updates.

### Evidence {#display-evidence}

- `source`: [KTZ8866 GENI I2C backlight driver with CoreBrightness conformance.](https://github.com/document97/UniXNU-liuqin/blob/099f2869e51b17c740c449c9432351bc7aae203a/drivers/PongPower/LiuqinBacklight.cpp)
- `device`: [Verified native 1800x2880 display, KTZ8866 brightness control, and properly scaled 2.8K iPadOS soft keyboard on hardware.](https://github.com/document97/UniXNU-liuqin/actions/runs/47274391177)
  Command: <code>fastboot boot liuqin-xnu-initial.img</code>. Revision: `2caeaee1b738864218f6b8a0be17af7e88061773`.

## Input {#input}

`device-verified`

Components: `PongPlatform24`.

### Hardware and dependencies {#input-inputs}

- NT36532 on QUP0 SE4 spi@990000 CS0, IRQ gpio21, no reset line
- Novatek stock touch firmware images \(CSOT m81\_42\_02\_0b / Tianma m81\_36\_02\_0a\)

### Configuration {#input-configuration}

- liuqin\_touch=1 selects the NT36532 driver; embedded touch firmware downloaded at boot
- pong\_kb\_ipad810=1 enables the 2.8K native iPad soft keyboard sizing/styling path in libpong-ui18.dylib

### Procedure {#input-procedure}

- Download NT36532 firmware over QUP0 SE4 SPI with hardware CRC handshake and feed 65-byte multi-touch reports through /dev/pong-touch.

### Development findings {#input-findings}

- NT36532 firmware download and multi-touch reporting work reliably on native 1800x2880 SpringBoard and apps.
- Native 2.8K iPad soft keyboard height and key layout are verified on device after commit fe99f33.

### Completion criteria {#input-completion}

- Multi-touch and native soft keyboard work reliably across SpringBoard, Settings, and Safari.

### Current limits {#input-limits}

- Stylus/pen-specific events are not yet mapped.

### Next action {#input-next_action}

- Optional stylus input mapping after core Wi-Fi and audio work.

### Evidence {#input-evidence}

- `source`: [NT36532 SPI firmware download and 65-byte touch report driver.](https://github.com/document97/UniXNU-liuqin/blob/099f2869e51b17c740c449c9432351bc7aae203a/drivers/LiuqinTouch/liuqin_nvt.c)
- `device`: [Verified responsive multi-touch and native 2.8K keyboard input on hardware.](https://github.com/document97/UniXNU-liuqin/actions/runs/47274391177)
  Command: <code>fastboot boot liuqin-xnu-initial.img</code>. Revision: `2caeaee1b738864218f6b8a0be17af7e88061773`.

## Storage and root {#storage}

`device-verified`

Components: `PongPlatform24`.

### Hardware and dependencies {#storage-inputs}

- UFS host 0x1d84000, SID 0xe0, SPI 265
- liuqin LUN 0 GPT userdata window 0x2A1600..0x1D143FA \(4 KiB sectors, 105.795 GiB\)

### Configuration {#storage-configuration}

- board.toml \[userdata\] defines the exact 105.795 GiB userdata window; ci-volume-layout.json records the flashed APFS OS/SystemOS/Data volume UUIDs for kernel-only rebuilds

### Procedure {#storage-procedure}

- Flash userdata.sparse.img from a full package.yml run once, then reuse its volume UUIDs via reuse\_userdata\_run for fast kernel/boot-only iterations.

### Development findings {#storage-findings}

- Native UFS driver mounts APFS OS, SystemOS, and Data volumes reliably on hardware.
- Keeping ci-volume-layout.json aligned with the flashed userdata UUIDs prevents root-matching mismatches on kernel-only CI runs.

### Completion criteria {#storage-completion}

- UFS block storage and APFS root/system/data volumes mount and persist cleanly across boots.

### Current limits {#storage-limits}

- Only 128 GB UFS userdata geometry is encoded by default in board.toml; 256/512 GB units must update last\_lba from fastboot getvar partition-size:userdata.

### Next action {#storage-next_action}

- Document 256/512 GB userdata LBA calculation if users report other storage SKUs.

### Evidence {#storage-evidence}

- `source`: [Records LUN 0 GPT derivation and four independent cross-checks.](https://github.com/document97/UniXNU-liuqin/blob/099f2869e51b17c740c449c9432351bc7aae203a/docs/userdata-geometry.zh.md)
- `device`: [Flashed userdata.sparse.img \(105.795 GiB window\) and mounted APFS OS/SystemOS/Data volumes on hardware.](https://github.com/document97/UniXNU-liuqin/actions/runs/46603935169)
  Command: <code>fastboot boot liuqin-xnu-initial.img</code>. Revision: `2caeaee1b738864218f6b8a0be17af7e88061773`.

## Image assembly {#packaging}

`device-verified`

Components: `PongPlatform24`.

### Hardware and dependencies {#packaging-inputs}

- macOS package workflow \(kernel, payload, PONGFAT1 boot image\) plus encrypted stock firmware release
- uefi-liuqin branch liuqin

### Configuration {#packaging-configuration}

- package.yml supports both full IPSW+userdata builds and fast kernel-only builds via reuse\_userdata\_run; build-ui.yml builds libpong-ui18.dylib in \~35s

### Procedure {#packaging-procedure}

- Run package.yml on GitHub Actions, download and decrypt liuqin-package.7z, verify CRC with check-pongfat-crc.py, and boot with fastboot boot.

### Development findings {#packaging-findings}

- Full and reuse\_userdata\_run CI pipelines run green end to end with ccache.
- Standalone build-ui.yml allows rapid userland UI iteration without rebuilding XNU.

### Completion criteria {#packaging-completion}

- Encrypted CI artifacts decrypt cleanly, pass PONGFAT1 CRC check, and boot on hardware.

### Current limits {#packaging-limits}

- Builds require GitHub Actions macOS runners and repository secrets for artifact encryption and stock firmware retrieval.

### Next action {#packaging-next_action}

- Maintain CI workflows and keep build times low via ccache and reuse\_userdata\_run.

### Evidence {#packaging-evidence}

- `host`: [Green kernel-only package run \(reusing userdata run 46603935169\), PONGFAT1 CRC OK \(15f41f48\).](https://github.com/document97/UniXNU-liuqin/actions/runs/47274391177)
  Command: <code>gh workflow run package.yml -R document97/UniXNU-liuqin --ref liuqin -f prelink=true -f reuse_userdata_run=46603935169</code>. Revision: `2caeaee1b738864218f6b8a0be17af7e88061773`.
- `device`: [Booted packaged liuqin-xnu-initial.img directly on Xiaomi Pad 6 Pro via fastboot boot.](https://github.com/document97/UniXNU-liuqin/actions/runs/47274391177)
  Command: <code>fastboot boot liuqin-xnu-initial.img</code>. Revision: `2caeaee1b738864218f6b8a0be17af7e88061773`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `PongPlatform24`.

### Hardware and dependencies {#cpu-inputs}

- SM8475 8-core cluster \(1x Cortex-X3 + 3x Cortex-A710 + 4x Cortex-A510\)
- GICv3 distributor 0x17100000 and redistributors 0x17180000 stride 0x40000

### Configuration {#cpu-configuration}

- cpus=8 in board.toml with ArmCpu GICv3/CNTV driver and SMP cntvoff synchronization patch

### Procedure {#cpu-procedure}

- Bring up secondary CPUs via PSCI with synchronized CNTV timers and ArmCpu SPI attachment.

### Development findings {#cpu-findings}

- All 8 SM8475 cores boot and schedule iPadOS 18 workloads reliably on hardware.
- armcpu\_spi\_attach cleanly routes shared peripheral interrupts \(UFS, GPU, ADSP IPCC, PCIe0\).

### Completion criteria {#cpu-completion}

- All 8 cores online and stable under multi-process workloads.

### Current limits {#cpu-limits}

- No dynamic cpufreq/OPP scaling yet.

### Next action {#cpu-next_action}

- Evaluate OPP/cpufreq tuning after Wi-Fi and audio milestones.

### Evidence {#cpu-evidence}

- `source`: [Synchronizes CNTV offset across SM8475 SMP bring-up.](https://github.com/document97/UniXNU-liuqin/blob/099f2869e51b17c740c449c9432351bc7aae203a/patches/xnu-ipados18/zzzzzzzzzzzzzzzz-liuqin-smp-cntvoff-sync.patch)
- `device`: [8-core SMP verified live on hardware across SpringBoard, WebKit and sustained Wi-Fi traffic.](https://github.com/document97/UniXNU-liuqin/actions/runs/47274391177)
  Command: <code>fastboot boot liuqin-xnu-initial.img</code>. Revision: `2caeaee1b738864218f6b8a0be17af7e88061773`.

## GPU {#gpu}

`device-verified`

Components: `PongPlatform24`.

### Hardware and dependencies {#gpu-inputs}

- Adreno 730 GPU, GMU firmware, and liuqin-signed a730 ZAP firmware from stock vendor partition

### Configuration {#gpu-configuration}

- NativeAdreno + MiniIOMobileFramebuffer + PongMetal enabled for iPadOS 18.7.10 \(22H374\) at native 1800x2880; pong\_gpu\_pwrlevel=4 \(710 MHz, DDR=10\), pong\_gmem=0 \(sysmem,nocb\), interrupt-masked-debug-mode=0, sched\_preemption\_disable\_debug\_mode=0

### Procedure {#gpu-procedure}

- Stage liuqin's signed a730 ZAP firmware during packaging, keep max\_pages=8 cache batching and expanded VA pool, and run with IOSurface explicit sync and OOM retry.

### Development findings {#gpu-findings}

- max\_pages=8, expanded GPU VA leases, and IOSurface explicit cache sync reduced \[gpu cache\] flush traffic 5.0x \(279.3 -&gt; 56.4 MiB/submit\) on run 47310475626 with zero white-screen stalls.
- surfaceBuffer\(\) OOM trim-and-retry rescued a live backboardd 1800x2880 OutOfMemory\(Device\) refusal.
- Experimental fb\_beat=0 + scanout\_opaque zero-flush reached 67 FPS peak but triggered a reproducible 281.7 ms backboardd GPU stall / white screen after 3.5-4.5 min \(even at 710 MHz\); both are now opt-in \(pong\_scanout\_opt=1 / fb\_beat=0\) and off by default.
- Safari complex pages still exhibit blocky 1024x1024 dark/gray tiles and WebKit.GPU 684 MB Jetsam kills due to MiniIOSurface lacking true VM\_PURGABLE\_VOLATILE eviction and selector 44 \(IOSurfaceSetOwnershipIdentity\).
- Turnip GMEM \(pong\_gmem=1 / TU\_DEBUG=nocb\) causes red/blue channel flicker on the current userdata Turnip binary and stays off by default.

### Completion criteria {#gpu-completion}

- SpringBoard and core apps render through Adreno 730 GPU with stable frame delivery and zero watchdog panics.

### Current limits {#gpu-limits}

- Safari WebKit tile corruption and WebKit.GPU 684 MB Jetsam need MiniIOSurface purgeable/ownership fixes and SurfDiag capture on stable fb\_beat=1.
- Experimental fb\_beat=0 / pong\_scanout\_opt=1 need isolated bisecting for the 281.7 ms stall.
- Turnip GMEM requires a rebuilt/fixed libvulkan\_freedreno.dylib.

### Next action {#gpu-next_action}

- Follow docs/HANDOFF-2026-12.zh.md: bisect fb\_beat=0 vs pong\_scanout\_opt=1, capture pong\_surf\_diag=1 on cn.bing.com with WebKit.GPU exec\_inject active, and implement MiniIOSurface VM\_PURGABLE\_VOLATILE + selector 44.

### Evidence {#gpu-evidence}

- `source`: [Full Dec 2026 GPU/Metal/WebKit root-cause findings and handoff checklist.](https://github.com/document97/UniXNU-liuqin/blob/099f2869e51b17c740c449c9432351bc7aae203a/docs/HANDOFF-2026-12.zh.md)
- `device`: [Verified max\_pages=8, expanded GPU VA pool, and 5.0x IOSurface explicit cache sync reduction on Xiaomi Pad 6 Pro via fastboot boot.](https://github.com/document97/UniXNU-liuqin/actions/runs/47310475626)
  Command: <code>fastboot boot liuqin-xnu-initial.img</code>. Revision: `7697ee32b3baf625d06ce56c0efcd2a39130e591`.

## Network {#network}

`device-verified`

Components: `PongPlatform24`.

### Hardware and dependencies {#network-inputs}

- QCA6490 on PCIe0: wlan-enable gpio80, reset gpio94, clkreq gpio95, wake gpio96, xo-clk gpio204
- Stock fw/wlan/ \(amss20.bin, m3.bin, regdb.bin\) and Xiaomi board calibration bd\_m81gf.elf staged as bdwlang.elf/bdwlan.elf

### Configuration {#network-configuration}

- pong\_wifi=1 and CONFIG\_XNU\_PONG\_WIFI=y
- Removed ldoe7 \(pmr735a\_l7\) and vdd-wlan-ipa \(smpe3\) rails absent on liuqin; PCIe0 DesignWare MSI attached on GIC SPI 141

### Procedure {#network-procedure}

- Stage bd\_m81gf.elf as bdwlang.elf/bdwlan.elf, bring up PCIe0 cold link with liuqin PHY sequence, map 64 MiB SMMU SID 0x1c01 DMA arena, and register en0 via PongWifiNet.

### Development findings {#network-findings}

- Removing ldoe7 and syncing layout eliminated the previous white-screen kernel panic after Wi-Fi connect: run 47274391177 transferred 104,257 RX + 61,684 TX packets \(\~150 MB\) with 0 panics and 0 dlil\_input stalls.
- Live telemetry revealed two remaining bottlenecks fixed in commit 974cf3b: waitWorker\(busy ? 1 : 10\) capped polling throughput at \~600 pkt/s, and kAssociate rejected non-0x8 auth\_upper bitmasks with EOPNOTSUPP.
- DesignWare MSI on SPI 141 did not yet fire on Iova+0x40; commit 974cf3b aligns the MSI target to page-aligned Iova and adds 30s MSI/DMA arena telemetry.

### Completion criteria {#network-completion}

- QCA6490 associates reliably on 2.4/5 GHz WPA2-PSK, transfers web traffic smoothly without throughput choke or mid-load disconnects.

### Current limits {#network-limits}

- Throughput/MSI/reconnect optimization \(commit 974cf3b\) is currently under CI/device validation.
- Supports Open and WPA2-Personal only \(no 802.1X enterprise or pure WPA3-SAE\).
- Bluetooth \(QCA6490 BT\) is not yet enabled.

### Next action {#network-next_action}

- Test CI build 974cf3b on hardware to verify burst-drain throughput, SPI 141 MSI delivery, 5 GHz channel visibility, and DMA arena stability.

### Evidence {#network-evidence}

- `source`: [SM8475 PCIe0 cold start, SID 0x1c01 SMMU DMA, SPI 141 DesignWare MSI setup, and burst-drain worker loop.](https://github.com/document97/UniXNU-liuqin/blob/099f2869e51b17c740c449c9432351bc7aae203a/drivers/PongWifi/PongWifiPlatform.cpp)
- `device`: [Verified QCA6490 scan \(41 networks\), WPA2-PSK association, DHCPv4, and 104,257 RX / 61,684 TX packets \(\~150 MB\) on hardware with zero panics.](https://github.com/document97/UniXNU-liuqin/actions/runs/47274391177)
  Command: <code>fastboot boot liuqin-xnu-initial.img</code>. Revision: `2caeaee1b738864218f6b8a0be17af7e88061773`.

## Audio {#audio}

`planned`

Components: `PongPlatform24`.

### Hardware and dependencies {#audio-inputs}

- 4x CS35L41 smart amplifiers \(pong uses TFA9873\) and ADSP audio path

### Configuration {#audio-configuration}

- pong\_audio=0 in \[payload\] kernel\_args; ADSP PAS1 runs for battery/PMIC GLINK while audio output stays disabled

### Procedure {#audio-procedure}

- Port a CS35L41 codec layer under PongAudioService to replace pong's TFA9873 register sequence.

### Development findings {#audio-findings}

- PongAudio targets TFA9873 and cleanly stays disabled on liuqin so it does not interfere with ADSP/battery.

### Completion criteria {#audio-completion}

- System sounds and media playback output cleanly through the four CS35L41 speakers.

### Current limits {#audio-limits}

- No speaker or microphone audio yet.

### Next action {#audio-next_action}

- Extract and port the liuqin CS35L41 initialization/routing sequence after Wi-Fi optimization stabilizes.

### Evidence {#audio-evidence}

- `source`: [kernel\_args keep pong\_audio=0 while pong\_adsp=2 runs battery/PMIC GLINK.](https://github.com/document97/UniXNU-liuqin/blob/099f2869e51b17c740c449c9432351bc7aae203a/board.toml)

## Power {#power}

`device-verified`

Components: `PongPlatform24`.

### Hardware and dependencies {#power-inputs}

- PM8350/PMK8350 family PMICs; PON and PM8350 GPIO6 hardware keys
- ADSP PAS1 at liuqin adsp\_region 0x9fd00000/0x3100000 and PMIC GLINK battery service
- Merged adsp.mbn from stock fw/adsp/

### Configuration {#power-configuration}

- pong\_adsp=2 starts PAS1 and PMIC GLINK battery/USB-online telemetry; pong\_buttons=1 enables Power/Vol+/Vol-

### Procedure {#power-procedure}

- Merge signed stock adsp.mdt + adsp.bNN into adsp.mbn via scripts/merge-qcom-mdt.py and expose battery/charger status via PongPower.

### Development findings {#power-findings}

- ADSP PAS1 boots cleanly at 0x9fd00000 and reports live USB-online session and battery status over PMIC GLINK.
- Hardware power and volume buttons work reliably.

### Completion criteria {#power-completion}

- Battery percentage, USB charger detection, and hardware buttons work reliably.

### Current limits {#power-limits}

- No deep suspend/resume or custom fast-charging policy yet.

### Next action {#power-next_action}

- Maintain stability and evaluate sleep/wake power management later.

### Evidence {#power-evidence}

- `source`: [Rebuilds unmodified signed adsp.mbn from split stock segments.](https://github.com/document97/UniXNU-liuqin/blob/099f2869e51b17c740c449c9432351bc7aae203a/scripts/merge-qcom-mdt.py)
- `device`: [Verified ADSP PAS1, PMIC GLINK USB session reporting \(source=pmic\), and hardware buttons on device.](https://github.com/document97/UniXNU-liuqin/actions/runs/47274391177)
  Command: <code>fastboot boot liuqin-xnu-initial.img</code>. Revision: `2caeaee1b738864218f6b8a0be17af7e88061773`.

## Diagnostics {#diagnostics}

`device-verified`

Components: `PongPlatform24`.

### Hardware and dependencies {#diagnostics-inputs}

- 2 MiB ramoops console ring at stock 0xA7000000
- SM8475 DWC3 USB-CDC serial console \(PongUsb\) and synchronous panic flush hook

### Configuration {#diagnostics-configuration}

- pong\_usb=1, CONFIG\_XNU\_PONG\_RAMOOPS\_CONSOLE=y at 0xA7000000; pong\_ramoops\_console\_write synchronously invokes pong\_usb\_panic\_flush\(250\) when panic\_active\(\) is non-zero

### Procedure {#diagnostics-procedure}

- Capture live kernel and userspace logs over USB-CDC COM port on Windows with scripts/capture-pong-usb-console-windows.py \(or Win32 serial reader\).

### Development findings {#diagnostics-findings}

- DWC3 USB-CDC streams full kernel + launchd/wifid/WebKit logs reliably over USB without requiring a physical UART.
- Adding synchronous pong\_usb\_panic\_flush\(\) ensures XNU panic backtraces flush to USB-CDC even after DebuggerXCall halts secondary CPUs and freezes the USB worker thread.

### Completion criteria {#diagnostics-completion}

- Full boot logs, live runtime diagnostics, and kernel panic backtraces can be captured over USB.

### Current limits {#diagnostics-limits}

- If USB is not yet enumerated before an early-boot panic, pstore/ramoops inspection remains the fallback.

### Next action {#diagnostics-next_action}

- Keep USB-CDC console and panic-flush path active for ongoing Wi-Fi and GPU debugging.

### Evidence {#diagnostics-evidence}

- `source`: [Hooks pong\_ramoops\_console\_write under panic\_active\(\) to synchronously flush via pong\_usb\_panic\_flush\(\).](https://github.com/document97/UniXNU-liuqin/blob/099f2869e51b17c740c449c9432351bc7aae203a/patches/xnu-ipados18/zzzzzzzzzzzzzzzzzz-liuqin-panic-usb-flush.patch)
- `device`: [Captured 2.2 MB continuous live kernel + Wi-Fi + WebKit console log over USB-CDC on hardware.](https://github.com/document97/UniXNU-liuqin/actions/runs/47274391177)
  Command: <code>fastboot boot liuqin-xnu-initial.img</code>. Revision: `2caeaee1b738864218f6b8a0be17af7e88061773`.

</div>
