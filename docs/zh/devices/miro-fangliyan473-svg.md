# REDMI K80 Pro \(miro, SM8750\): XNU bring-up on iPadOS 17.7.11 \(21H461\). The iOS 26 skeleton is kept separately in board-26.toml. \(fangliyan473-svg\)

[fangliyan473-svg/UniXNU-miro-ios17](https://github.com/fangliyan473-svg/UniXNU-miro-ios17)

<div v-pre>

Redmi K80 Pro \(miro\) iOS 17 bring-up. Desktop and touch are usable on the g1 kernel. Wi-Fi scanning and association are achieved with the ath12k/Peach stack; current blocker is the TX data path, where auth frames are built but no DP ring completion is recorded.

源记录: [porting.toml](https://github.com/fangliyan473-svg/UniXNU-miro-ios17/blob/ff836d801a5d6d9a66ce601702a1c04960a6e487/porting.toml), `ff836d801a5d6d9a66ce601702a1c04960a6e487`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `planned` |
| [固件与启动](#firmware) | `planned` |
| [CPU 与中断](#cpu) | `planned` |
| [内存与 DMA](#memory) | `planned` |
| [存储与根卷](#storage) | `planned` |
| [显示](#display) | `planned` |
| [输入](#input) | `planned` |
| [GPU](#gpu) | `implemented` |
| [网络](#network) | `implemented` |
| [音频](#audio) | `planned` |
| [电源](#power) | `planned` |
| [镜像组装](#packaging) | `planned` |
| [诊断](#diagnostics) | `implemented` |

## 配置 {#configuration}

`planned`

组件: `ArmDTPlatform`, `ArmCpu`, `XnuPrelink`, `DarwinBoot`, `SoftwareAES`.

### 硬件与依赖 {#configuration-inputs}

- Redmi K80 Pro \(miro\) device tree and UFS LUN layout from the owner's device.
- iPadOS 17.7.11 \(21H461\) IPSW identity: iPad7,1 / j120ap.
- Kernel arguments from the bootN278 / g1 boot image, 994 bytes.

### 配置 {#configuration-configuration}

- board.toml schema\_version = 2, board.name = miro, board.soc = SM8750, board.os\_profile = ipados-17.7.11-21H461.
- Board kernel arguments include sheng-fb-geometry=1440x3200, sheng-fb-pitch=5760, pagani-touch=1, miro-gpu=1, pagani-wifi=3.
- BOOT\_LINE\_LENGTH is 1024 bytes; the working command line must stay under 1000 bytes.

### 操作步骤 {#configuration-procedure}

- Read kernel arguments from the boot image: decompress the Android boot header, locate MIROESP in the payload FAT, subtract 71 bytes for the payload start.
- Build with UNIXNU\_DEVICE=\~/miroboard-26 ./unixnu kernel.
- Run fastboot boot, never flash, for experimental images; restore the g1 desktop image at the end of every session.

### 开发经验 {#configuration-findings}

- The boot image layout is ANDROID\! header + gzip\(BootShim + UEFI FD + payload\) + DTB.
- The g1 kernel \(sha256 2e7e0d38...\) with full display/touch arguments has a usable desktop and touch; its Wi-Fi stops at endpoint 307.
- The d1 kernel \(sha256 557128bf...\) has a usable desktop without touch parameters, and earlier reached the MHI stage.
- Removing offline-mobile-graphics-load=1, sheng-aks=1 or sheng-fb-\* arguments causes SpringBoard status=5 and no desktop.

### 完成条件 {#configuration-completion}

- All source pins resolve and every selected component has a record.

### 当前范围 {#configuration-limits}

- No complete build tree, DTS source, defconfig or soc feeds are published in this repository.
- The 25 GB local evidence directory is not published; only the two progress documents are included.

### 下一步 {#configuration-next_action}

- Publish the device DTS, feeds.toml and defconfig from the owner's build tree after review.

### 证据 {#configuration-evidence}

- `source`: [Boot image layout and payload offset documented with measured kernel hashes.](https://github.com/fangliyan473-svg/UniXNU-miro-ios17/blob/ff836d801a5d6d9a66ce601702a1c04960a6e487/docs/wifi-status-2026-11-28.md)
- `source`: [Removing display/encryption arguments causes SpringBoard status=5; working argument budget is under 1000 bytes.](https://github.com/fangliyan473-svg/UniXNU-miro-ios17/blob/ff836d801a5d6d9a66ce601702a1c04960a6e487/docs/wifi-status-2026-11-28.md)

## 固件与启动 {#firmware}

`planned`

组件: `VerifiedRoot`.

### 硬件与依赖 {#firmware-inputs}

- Peach firmware directory /private/var/ngpu/firmware/wlan/ on the device.
- Old seed payload and GPU/Wi-Fi firmware addon used by the g1 desktop image.

### 配置 {#firmware-configuration}

- Wi-Fi chip: WCN7850 Peach v2, PCI id 17cb:110e. Reference implementation uses 17cb:1107 and requires v2 firmware matching.

### 操作步骤 {#firmware-procedure}

- Load firmware through MHI from /private/var/ngpu/firmware/wlan/: amss20.bin, bdwlan.elf, peach/\*.elf, regd.bin, qdss\_trace\_config\_v2.cfg.

### 开发经验 {#firmware-findings}

- On Android the device id 0x110e is enumerated at 3.26s and MHI loads peach/amss20.bin at 6.27s.
- The seed scratch-data.img is 6,521,200 bytes from g10; the Data seed is prepared on macOS with prepare-miro-data.py.

### 完成条件 {#firmware-completion}

- Firmware images build, enter UniXNU and publish the framebuffer with documented memory reservations.

### 当前范围 {#firmware-limits}

- Firmware files are proprietary and are not included in this repository.

### 下一步 {#firmware-next_action}

- Record FW\_READY after MHI download in the next device run.

### 证据 {#firmware-evidence}

- `source`: [Android enumeration at 3.26s and MHI firmware load at 6.27s.](https://github.com/fangliyan473-svg/UniXNU-miro-ios17/blob/ff836d801a5d6d9a66ce601702a1c04960a6e487/docs/wifi-status-2026-11-23.md)

## CPU 与中断 {#cpu}

`planned`

### 硬件与依赖 {#cpu-inputs}

- SM8750 CPU topology from the miro device tree.

### 配置 {#cpu-configuration}

- Kernel arguments sheng-smp=1, sheng-smp-gic=1, armcpu-self-ipi=1, cpus=4.

### 操作步骤 {#cpu-procedure}

- Observe CPU entry checkpoints through serial and BootProgress diagnostics.

### 开发经验 {#cpu-findings}

- The running desktop uses four enabled CPUs with GICv3 and self-IPI.

### 完成条件 {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### 当前范围 {#cpu-limits}

- No per-CPU checkpoint log is published yet.

### 下一步 {#cpu-next_action}

- Record per-CPU entry and IPI observations from the g1 kernel.

### 证据 {#cpu-evidence}

- `source`: [Four CPUs, GICv3 and self-IPI observed in the g1 desktop logs.](https://github.com/fangliyan473-svg/UniXNU-miro-ios17/blob/ff836d801a5d6d9a66ce601702a1c04960a6e487/docs/history/wifi-engineering-log.md)

## 内存与 DMA {#memory}

`planned`

组件: `RamBlock`.

### 硬件与依赖 {#memory-inputs}

- apps-SMMU stream table on SM8750.
- Kernel arguments kt\_fixed\_zones=240.

### 配置 {#memory-configuration}

- Wi-Fi SMMU sid streams 0x1400 and 0x1401.

### 操作步骤 {#memory-procedure}

- Read guard dma and dma window messages in the persistent log.

### 开发经验 {#memory-findings}

- Earlier w2 logs show dma window bus=0xc0000000 bytes=0x3000000 and smmu sid stream=0x1400/0x1401.
- The current g1 kernel stops before these messages and cannot reproduce them.

### 完成条件 {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### 当前范围 {#memory-limits}

- SMMU stream table has not been confirmed on the current kernel.

### 下一步 {#memory-next_action}

- Confirm apps-SMMU sid 0x1400/0x1401 stream table in the M3 stage.

### 证据 {#memory-evidence}

- `source`: [Earlier logs include dma window and SMMU stream values; current kernel stops at guard config.](https://github.com/fangliyan473-svg/UniXNU-miro-ios17/blob/ff836d801a5d6d9a66ce601702a1c04960a6e487/docs/wifi-status-2026-11-28.md)

## 存储与根卷 {#storage}

`planned`

组件: `ShengUfs`, `VirtioMmioBlock`.

### 硬件与依赖 {#storage-inputs}

- UFS userdata GPT geometry on miro.
- unixnu partition with a 32 MiB persistent log window.

### 配置 {#storage-configuration}

- Persistent Wi-Fi log: unixnu partition, first=64033536, blocks=8192, header PWLOG001.
- Clean window: dd seek=8380416 count=8192 with bs=4096 on /dev/block/by-name/unixnu.

### 操作步骤 {#storage-procedure}

- adb shell su -c 'dd if=/dev/zero of=/dev/block/by-name/unixnu bs=4096 seek=8380416 count=8192'
- adb shell su -c 'dd if=/dev/block/by-name/unixnu of=/data/local/tmp/log.bin bs=4096 skip=8380416 count=8192' &amp;&amp; adb pull /data/local/tmp/log.bin

### 开发经验 {#storage-findings}

- Logs persist across reset in the unixnu partition.
- An empty log does not prove the kernel did not run: it can crash before first flush, freeze in a quiet guard, or lack persistent log support.

### 完成条件 {#storage-completion}

- Reads, GPT and known blocks are correct; OS/SystemOS windows stay within userdata.

### 当前范围 {#storage-limits}

- The owner has not published the full GPT geometry here.

### 下一步 {#storage-next_action}

- Publish the verified GPT geometry from the device inventory.

### 证据 {#storage-evidence}

- `source`: [Persistent log offsets, clear command and pull command documented.](https://github.com/fangliyan473-svg/UniXNU-miro-ios17/blob/ff836d801a5d6d9a66ce601702a1c04960a6e487/docs/wifi-status-2026-11-28.md)

## 显示 {#display}

`planned`

### 硬件与依赖 {#display-inputs}

- miro panel 1440x3200, pitch 5760.

### 配置 {#display-configuration}

- sheng-fb-geometry=1440x3200, sheng-fb-pitch=5760, sheng-fb-wide=1, offline-mobile-graphics-load=1.

### 操作步骤 {#display-procedure}

- Boot experimental images and check the BootProgress diagnostic page for a valid desktop.

### 开发经验 {#display-findings}

- The g1 payload has a working desktop and touch; the d1 payload lacks touch arguments and has no touch.
- The w2 payload GPU addon is too old and causes SpringBoard status=5 after past-link changes.

### 完成条件 {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### 当前范围 {#display-limits}

- Panel init sequence and backlight DBV limits are not published here.

### 下一步 {#display-next_action}

- Publish the panel and backlight parameters from the verified g1 configuration.

### 证据 {#display-evidence}

- `source`: [Desktop and touch status recorded for nine boot images.](https://github.com/fangliyan473-svg/UniXNU-miro-ios17/blob/ff836d801a5d6d9a66ce601702a1c04960a6e487/docs/wifi-status-2026-11-28.md)

## 输入 {#input}

`planned`

组件: `QcomGeniSpi`.

### 硬件与依赖 {#input-inputs}

- Focaltech touch controller on miro.

### 配置 {#input-configuration}

- pagani-touch=1, sheng-touch-bb=1, offline-key-events=1, pagani-buttons=1.

### 操作步骤 {#input-procedure}

- Boot the g1 image and verify touch and button input.

### 开发经验 {#input-findings}

- The g1 image has usable touch; the d1 image lacks touch arguments and has no touch.

### 完成条件 {#input-completion}

- Touches map to the display, contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### 当前范围 {#input-limits}

- Focaltech firmware and register map are not published here.

### 下一步 {#input-next_action}

- Record touch controller identity and firmware source from the owner's device.

### 证据 {#input-evidence}

- `source`: [g1 has full display and touch arguments; d1 lacks pagani-touch=1 and has no touch.](https://github.com/fangliyan473-svg/UniXNU-miro-ios17/blob/ff836d801a5d6d9a66ce601702a1c04960a6e487/docs/wifi-status-2026-11-28.md)

## GPU {#gpu}

`implemented`

### 硬件与依赖 {#gpu-inputs}

- Adreno 830 GPU and AdrenoMetal on SM8750.

### 配置 {#gpu-configuration}

- sheng-gpu-addon=1 with gpu-addon-run12.img.
- sheng-fb-gpu=1, sheng-fb-gpu-b3=1 is the decisive switch for ten-digit b3a8 dual-plane frame handoff, sheng-fb-gpu-ms=200.
- sheng-vsync=60; the firmware GOP scans at 60 Hz and this must not be changed to 120.
- miro-gpu=1, pagani-gpu-status=2, pagani-gpu-irq=1, pagani-gpu-pool=1024.

### 操作步骤 {#gpu-procedure}

- Boot bootN245.img and confirm GPU-composited frames are copied into scanout with correct colors.

### 开发经验 {#gpu-findings}

- GPU composition is working: frames are scaled and copied into scanout by the GPU with correct colors.
- Remaining defect is a seam or light flicker while scrolling, caused by the scanout architecture: single buffer and no vblank. Double-buffer flip or TE phase lock is required.
- The w2 payload GPU addon is too old and breaks the desktop after past-link changes; the g1 payload is the stable desktop baseline.

### 完成条件 {#gpu-completion}

- GPU submissions complete, mapping and fence handling is correct, a known image renders and the selected Metal client presents it.

### 当前范围 {#gpu-limits}

- Double-buffer flip and TE phase lock are not implemented.

### 下一步 {#gpu-next_action}

- Implement double-buffer flip or TE phase lock to remove the scrolling seam.

### 证据 {#gpu-evidence}

- `source`: [GPU composition verified working with the listed configuration; bootN245.img is the best visual baseline.](https://github.com/fangliyan473-svg/UniXNU-miro-ios17/blob/ff836d801a5d6d9a66ce601702a1c04960a6e487/docs/gpu-conclusion-2026-11-16.md)

## 网络 {#network}

`implemented`

### 硬件与依赖 {#network-inputs}

- WCN7850 Peach v2, PCI id 17cb:110e.
- Native pagani\_wifi driver in the iOS 17 kernel; 221 symbols observed in bootN278.img.
- Optional Peach native driver port from u0er/Unixnu-WCN7860-WiFiDriver.

### 配置 {#network-configuration}

- Board baseline: pagani-wifi=3, pagani-wifi-delay=15000, pagani-wifi-cesta=2.
- Successful scan configuration: pagani-wifi=6, pagani-wifi-qdss=1, pagani-wifi-legacy=0, pwcd=1, pwwd=20, pwar=240, miro-wdog=300.
- pagani-wifi-qdss=1 is required or the firmware stops at FW\_MEM\_READY without FW\_READY.
- pagani-wifi-legacy=0 is required to use the original ath12k WMI framing; Peach legacy frames trigger a firmware assert.
- Cold boot calibration must not be skipped: cbc=0 causes WMI timeout.
- TX-path experiment: pagani-wifi-scanat=240000 delays the first scan and join; joindelay=240000, pwar/pwrf=600.

### 操作步骤 {#network-procedure}

- Boot an experimental image, read the BootProgress wf/e/lt/v row, then pull the persistent Wi-Fi log from the unixnu partition.
- Restore the g1 desktop image with fastboot boot at the end of every run.

### 开发经验 {#network-findings}

- Earlier g1 state: thread started stage=0x6, rails and clocks enabled, cesta start\_after=1, guard config reached.
- START\_SCAN achieved on 2026-11-29: m3y/m4b/m5b logs show 'run stage 6 scans 2-&gt;11, bss 12-&gt;18, frames 24-&gt;107, err 0, msi 4623' without firmware assert.
- Association achieved on 2026-11-30 with fix N1014: after cold boot calibration, report cal\_done=1 and force MLO host capabilities \(mlo\_capable=1, max\_mlo\_peer=32, 1 chip, 2 links\) in the QMI capability message, matching cnss2 behavior. Kernel bd22def0... produced 'n986: joined' \(NW\_STA\_UP\) with run stage 8 and err 0.
- The max\_mlo\_peer=32 fix matches the documented K90 root cause where a zero value made the firmware compute n-3 as 0xfffffffd and crash with fatal 386.
- Full driver recovery implemented on 2026-11-30: vdev create -11 and scan stuck trigger a workqueue full-core recovery \(N1021/N1022/N1025/N1026\). A later kernel afd0c5d6... used image-only MHI release and direct MHI start with no PANIC or hang in four boots.
- On 2026-12-01 the overall radio was delayed by 240 seconds with pagani-wifi-scanat. Scan succeeded \(41 channels, bss=9, frames=14\) and the auth frame was built and handed to the driver with the real scanned channel: 'n1058 auth out freq 2427 chan 4 bssid e4:4e:12:af:10:0d'.
- The current blocker is the TX data path: 'n1058 tx before/after' and 'rings txc 0/0/0 rel 0 exc 0' stay at zero, so the frame is never completed by firmware or DP rings.
- Join retries alternate 'station setup failed: -17' \(EEXIST, teardown does not clear peer\) and -105.
- Desktop presentation is separately broken when join is enabled: with the same kernel, join configuration produces zero 'system frame copied' events.
- The Peach native driver source is present in drivers/PeachWifi; 17 of 18 objects compile, with PeachWLAN.cpp pending kext-class binding. The platform shim is written but not enabled on device.

### 完成条件 {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### 当前范围 {#network-limits}

- Scan success rate is about 3 of 17 boots; association about 1 of 17.
- DHCP and the data plane have not been attempted; iOS network stack integration is unverified.
- TX completion is zero, so association cannot progress to data traffic.
- The Peach native driver is not device-verified.
- No 40-character kernel revision is available in the supplied documents; image hashes are short prefixes.
- The referenced evidence binaries \(m3y.bin, m4b.bin, m5b.bin, EVIDENCE\_assoc\_ok\_m6h2.bin\) are not present in the local workspace; only their short SHA-256 prefixes are preserved in docs/handover-2026-11-29.md.

### 下一步 {#network-next_action}

- Investigate the ath12k TX path: txq mapping, vdev-link binding and DP ring configuration, rather than WMI credits.
- Fix 'station setup failed: -17' by clearing the peer during teardown.
- Investigate why join configuration produces zero system frame copied events on the same kernel.
- After TX completion, attempt DHCP and Apple80211 service integration.
- Keep the Peach native driver port as a fallback path.

### 证据 {#network-evidence}

- `source`: [START\_SCAN achieved with scans, bss, frames and err 0 in three independent logs.](https://github.com/fangliyan473-svg/UniXNU-miro-ios17/blob/ff836d801a5d6d9a66ce601702a1c04960a6e487/docs/handover-2026-11-29.md)
- `source`: [N1014 cal\_done=1 and max\_mlo\_peer=32 produced n986 joined \(NW\_STA\_UP\).](https://github.com/fangliyan473-svg/UniXNU-miro-ios17/blob/ff836d801a5d6d9a66ce601702a1c04960a6e487/docs/handover-2026-11-29.md)
- `source`: [Auth frame constructed on scanned channel 2427/chan4 but TX completion counters remain zero.](https://github.com/fangliyan473-svg/UniXNU-miro-ios17/blob/ff836d801a5d6d9a66ce601702a1c04960a6e487/docs/history/wifi-engineering-log.md)
- `source`: [17 of 18 objects compile; shim written; device enable pending.](https://github.com/fangliyan473-svg/UniXNU-miro-ios17/blob/ff836d801a5d6d9a66ce601702a1c04960a6e487/docs/wifi-status-2026-11-28.md)

## 音频 {#audio}

`planned`

### 硬件与依赖 {#audio-inputs}

- Audio hardware on miro is not yet inventoried.

### 配置 {#audio-configuration}

- No audio configuration is verified on miro; the area is planned pending device inventory.

### 操作步骤 {#audio-procedure}

- Identify the audio codec, DSP and routing from the owner device tree and notes.
- Record playback and capture observations before selecting components.

### 开发经验 {#audio-findings}

- No audio observation is present in the supplied progress documents.

### 完成条件 {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### 当前范围 {#audio-limits}

- No audio work has been recorded.

### 下一步 {#audio-next_action}

- Inventory audio codec, DSP and routing from the owner's device.

### 证据 {#audio-evidence}

- `source`: [No audio observations are present in the supplied progress documents.](https://github.com/fangliyan473-svg/UniXNU-miro-ios17/blob/ff836d801a5d6d9a66ce601702a1c04960a6e487/docs/history/wifi-engineering-log.md)

## 电源 {#power}

`planned`

### 硬件与依赖 {#power-inputs}

- PMIC and regulator controls on miro.
- Gunyah Hypervisor watchdog SMC 0x86000005/06/07/08.

### 配置 {#power-configuration}

- pwwd=20 arms the watchdog in wifiThread via N975 wdogArm\(\).

### 操作步骤 {#power-procedure}

- Run w5 with past-link and pwwd, wait for the freeze and observe automatic reset.

### 开发经验 {#power-findings}

- The Gunyah watchdog resets the device about 20 seconds after the bring-up loop stops PET; this does not depend on XNU threads surviving.
- The watchdog is armed only at the Wi-Fi thread entry, so it does not cover early Stage7Probe freezes, missing Wi-Fi arguments or a desktop crash before Wi-Fi starts.
- MIRO\_WDOG added in Stage7Probe has not been verified.

### 完成条件 {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### 当前范围 {#power-limits}

- Early-stage watchdog implementation is unverified.

### 下一步 {#power-next_action}

- Implement and verify the M1 earliest-stage watchdog.

### 证据 {#power-evidence}

- `source`: [w5 automatic reset verified; early-stage cases uncovered.](https://github.com/fangliyan473-svg/UniXNU-miro-ios17/blob/ff836d801a5d6d9a66ce601702a1c04960a6e487/docs/wifi-status-2026-11-28.md)

## 镜像组装 {#packaging}

`planned`

### 硬件与依赖 {#packaging-inputs}

- bootN278.img and derived boot images g1, d1, w2, w5, w6, w7, q2, q3, z1, z1b, z3.

### 配置 {#packaging-configuration}

- Android boot header v4, page size 4096, gzip kernel, no AVB footer in bootN278.img.
- Payload FAT volume label MIROESP.

### 操作步骤 {#packaging-procedure}

- ./unixnu kernel and mkpayload.py produce the payload; the final boot image is assembled with the device DTB.
- Use fastboot boot for experiments and restore boot-g1.img at the end of each session.

### 开发经验 {#packaging-findings}

- The g1 kernel is the latest confirmed usable desktop kernel \(sha256 2e7e0d38...\).
- The boot command line limit is 1024 bytes; a working budget is under 1000 bytes.

### 完成条件 {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### 当前范围 {#packaging-limits}

- Build scripts and prelinked artifacts are not published here.

### 下一步 {#packaging-next_action}

- Publish the packaging scripts and verified image hashes from the owner's build tree.

### 证据 {#packaging-evidence}

- `source`: [Nine boot images with kernel hashes, argument features and observed results.](https://github.com/fangliyan473-svg/UniXNU-miro-ios17/blob/ff836d801a5d6d9a66ce601702a1c04960a6e487/docs/wifi-status-2026-11-28.md)

## 诊断 {#diagnostics}

`implemented`

### 硬件与依赖 {#diagnostics-inputs}

- BootProgress diagnostic page.
- Persistent log in the unixnu partition.
- Screen photographs of the diagnostic page.

### 配置 {#diagnostics-configuration}

- BootProgress line 10 reports wf, e, lt and v.

### 操作步骤 {#diagnostics-procedure}

- Read wf/e/lt/v from the BootProgress page.
- Pull the persistent Wi-Fi log from the unixnu partition.
- Check for repeated '\[XNU\] exit pid=xxx SpringBoard status=5 ns=2 code=5' lines to identify a desktop crash loop.

### 开发经验 {#diagnostics-findings}

- wf=307 means endpoint; the historical wf=603 scan stage cannot be reproduced now.
- A SpringBoard status=5 loop means the kernel and userland are alive but the desktop does not appear.
- One variable at a time is mandatory: the session that changed kernel, payload, addon and arguments together lost several rounds to mixed regressions.

### 完成条件 {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source or image revision and an accessible result.

### 当前范围 {#diagnostics-limits}

- No 40-character source revision is available for the recorded images, so host/device evidence cannot claim host-verified or device-verified status.
- The 25 GB evidence directory is not published; only two progress documents are included.

### 下一步 {#diagnostics-next_action}

- Publish the source revision and image hash for the g1 baseline so evidence can be upgraded to device-verified.

### 证据 {#diagnostics-evidence}

- `source`: [wf stage meanings and SpringBoard crash criteria documented.](https://github.com/fangliyan473-svg/UniXNU-miro-ios17/blob/ff836d801a5d6d9a66ce601702a1c04960a6e487/docs/wifi-status-2026-11-28.md)
- `source`: [One-variable-at-a-time rule and payload/addon compatibility rules recorded.](https://github.com/fangliyan473-svg/UniXNU-miro-ios17/blob/ff836d801a5d6d9a66ce601702a1c04960a6e487/docs/wifi-status-2026-11-28.md)

</div>
