# Xiaomi Pad 7S Pro \(O81A, XRING O1\)

[liang1228/UniXNU-violin](https://github.com/liang1228/UniXNU-violin)

<div v-pre>

Xiaomi Pad 7S Pro \(O81A, XRING O1\) Format 2 device port targeting ipados-27.0.1-24A446 \(primary\) and macos-27.3-26C5035r \(os\_overrides\). Verified on hardware through 2026-12-31 \(iter19 + iter20 Bank 2 DRAM\): Dual-Bank UEFI \(uefi-violin 13g-p2: 11.97 GiB Bank 1 + 1,008 MiB Bank 2\) + Bank 2 Dual-WOMA XNU patch unlocking 12.72 GiB \(13,030 MiB, 1,241,808 outside pages adopted, 0 refused\) with kern.maxvnodes=98304, 10-core SMP with Sched V3 and unified PM V10 stock-OPP proportional thermal DVFS \(zero overclock\), 38.4 -&gt; 24.0 MHz virtual Mach timebase, Dual-Boot D1 \(RO SHNGROOT v2 + range-fenced RW SHNGDATA + violin-apfs-grow\), True 120 Hz DPU V20e/V21 triple-buffered display \(Settings 114.23 FPS, App Library 113.47 FPS, backboardd 135.68 MiB\) + dual KTZ8866A backlight, modular NativeMaliMetal V2 \(Geekbench 7 Metal 14,574 / 92.6% stock Android 17, 4x 15/15 pixel gate max\_delta=0, 0 MMU faults\), XringAudio v1.7-s4 + ViolinAudioPlugIn v1.7 \(built-in CS47L92+TDM9 microphone mic=1 + CS35L42 0x0C700000 safety\), XringVcodec v2.7 \(80 MiB persistent contiguous DPB arena\), dual hardware ISP cameras \(camera@2.69 + applecam@1.5 + ISP.mediacapture v12\), NVT-36536 touch + Focus Pen stylus \(stylus@2.12 + violin-pen-pair v9.3\) + Pogo keyboard \(keyboard@3.5\), SensorHub v2.4 IMU, MT6639 Wi-Fi 7 &amp; BT v2.7g, USB Dual-CDC/hotd + Host, Cryptex VFS/shared\_region \(10/10\), FastCharge v2.2 &amp; LowBat guard.

Source record: [porting.toml](https://github.com/liang1228/UniXNU-violin/blob/6e95d7ef65b94eafc73de939658cbe4861f34f36/porting.toml), `6e95d7ef65b94eafc73de939658cbe4861f34f36`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `device-verified` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `device-verified` |
| [GPU](#gpu) | `device-verified` |
| [Network](#network) | `device-verified` |
| [cellular](#cellular) | `not-applicable` |
| [Audio](#audio) | `device-verified` |
| [Power](#power) | `device-verified` |
| [Image assembly](#packaging) | `host-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`host-verified`

### Hardware and dependencies {#configuration-inputs}

- UniXNU Format 2 four-layer profile stack \(arch:arm64 -&gt; soc:xring-o1 -&gt; os:ipados-27.0.1-24A446 -&gt; device:violin\).
- Pinned UniXNU-xring-o1-common \(683a179f1fdbb6051fe1913f0b053af49dad7468\) and standalone NativeMaliMetal \(7445c697949f8f70f412f2cf872188f00cb7413c\) in feeds.toml.
- Vendor DTS/driver reference MiCode/Xiaomi\_Kernel\_OpenSource violin-v-oss \(99a9aff00a2856f065954672660bd0fe0ad0a064\) reconciled with live OS4.0.6.0.XOTCNXM running FDT.

### Configuration {#configuration-configuration}

- board.toml sets schema\_version = 2, example = false, soc = XRING O1, soc\_source = xring-o1, os\_profile = ipados-27.0.1-24A446, and macos-27.3-26C5035r os\_overrides.
- board.toml selects 6 canonical components: ArmDTPlatform, ArmCpu, XnuPrelink, DarwinBoot, GopFramebuffer, AppleKeyStoreState.
- feeds.toml pins UniXNU-xring-o1-common and NativeMaliMetal by exact 40-char commit SHA; local.toml.example documents local development overrides.

### Procedure {#configuration-procedure}

- Run python3 scripts/porting-record.py check --device ../UniXNU-violin and --base origin/main.
- Run ./unixnu defconfig violin\_defconfig -D ../UniXNU-violin and ./unixnu status --json -D ../UniXNU-violin.

### Development findings {#configuration-findings}

- Aligned Format 2 board.toml, feeds.toml \(updated to Wave 3.0i UniXNU-xring-o1-common and NativeMaliMetal SHAs\), .github/workflows/package.yml, BSD-2-Clause-Patent LICENSE, and bilingual docs/ with zero host-path or serial leaks.
- Mounted liang1228/UniXNU-usb-mirror as Git submodule at modules/usb-mirror for reverse-control and screen streaming diagnostics.

### Completion criteria {#configuration-completion}

- Format 2 resolver, porting-record validator \(standalone and --base origin/main\), and CI workflows pass cleanly on published commits.

### Current limits {#configuration-limits}

- macos-27.3-26C5035r live hardware boot remains pending after ipados-27.0.1-24A446 Wave 2 stabilization.

### Next action {#configuration-next_action}

- Publish tagged Format 2 commits, add the unixnu GitHub topic, and verify automated unixnu.com device catalog indexing.

### Evidence {#configuration-evidence}

- `host`: [14/14 structured porting areas valid, feeds.toml aligned to 2026-12-31 UniXNU-xring-o1-common and NativeMaliMetal SHAs, board.toml \(0x2FE000000, maxvnodes=98304\) and dts/violin.dts resolved cleanly with zero hygiene leaks.](https://github.com/liang1228/UniXNU-violin/blob/6e95d7ef65b94eafc73de939658cbe4861f34f36/reports/ITER19-20-VERIFICATION-SUMMARY.md)
  Command: <code>python3 scripts/porting-record.py check --device ../UniXNU-violin --base origin/main &amp;&amp; ./unixnu status --json -D ../UniXNU-violin</code>. Revision: `b172e841c4c3760af0566fe63ef4efa8d894023e`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Unlocked Xiaomi Pad 7S Pro \(O81A\) EDK2-XRING 1.0 bootloader \(omits fastboot boot; inactive boot\_b flashing only, 100,663,296 B Android v4\).
- Standalone uefi-violin \(Mu\_Basecore CLANGPDB, commit b2e61452b6feacdab7f3fc9946ac34a393c25628\) providing 4 KiB BootShim + 4 MiB VIOLIN\_UEFI.fd with 11.97 GiB Bank 1 \(0x2FE000000\) and optional Bank 2 \(+1,008 MiB, -D BANK2\_ENABLE=1\).

### Configuration {#firmware-configuration}

- board.toml \[firmware\] points to Platforms/Xiaomi/ViolinPkg/ViolinPkg.dsc and Build/ViolinPkg/&\#123;target&\#125;\_CLANGPDB/FV/VIOLIN\_UEFI.fd.
- board.toml \[payload\] sets dram\_size = 0x2FE000000 \(11.97 GiB Bank 1; +1,008 MiB Bank 2 optional via -D BANK2\_ENABLE=1\), loader = firmware, volume = VIOLINESP.

### Procedure {#firmware-procedure}

- Run uefi-violin Scripts/run-host-tdd.sh \(114/114 charger checks, AArch64 freestanding stack 240 B\) and build CLANGPDB FD.
- Flash inactive boot\_b only with verified stock boot\_b backup preserved; use ViolinAndroidReturn or reboot.android to return to slot a.

### Development findings {#firmware-findings}

- Verified EL1 handoff \(CurrentEL=0x4, XHEE at EL2\), 5-key PAC non-trapping, 11.75 GiB Bank 1 UEFI window, VNPDISK2 LZ4 + IEEE CRC-32 payload integrity, XHEE Hyplog capture, SPMI Ch1 physical button navigation, and offline charger / low-battery protection.
- proprietary-files.txt records verified SHA-256 hashes for all 5 required OEM firmware blobs and 24A446 IPSW inputs without tracking proprietary binaries in Git.

### Completion criteria {#firmware-completion}

- uefi-violin builds with 0 asserts, passes host TDD and QEMU gates, and hands off 32-kext arm64e XNU cleanly on violin boot\_b.

### Current limits {#firmware-limits}

- EDK2-XRING removes fastboot boot; live testing always requires inactive boot\_b flashing with a verified stock boot\_b backup.

### Next action {#firmware-next_action}

- Keep ViolinPkg aligned with upstream Mu\_Basecore and DarwinBoot updates.

### Evidence {#firmware-evidence}

- `device`: [Live boot\_b runs verified 11.75 GiB Bank 1 handoff, VNPDISK2 IEEE CRC-32, offline charger guard \(114/114 host TDD, 240 B AArch64 stack\), and zero boot\_a drift.](https://github.com/liang1228/UniXNU-violin/blob/6e95d7ef65b94eafc73de939658cbe4861f34f36/reports/WAVE2-VERIFICATION-SUMMARY.md)
  Command: <code>bash ../uefi-violin/Scripts/run-host-tdd.sh &amp;&amp; fastboot flash boot_b &lt;image&gt; &amp;&amp; fastboot set_active b</code>. Revision: `d666c5b2b8ebdb32ed6151b508a4db1f9798bf83`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`, `ArmDTPlatform`.

### Hardware and dependencies {#cpu-inputs}

- XRING O1 10-core arm64e topology: cpu0..1 Cortex-A520 \(0xd80\), cpu2..7 Cortex-A725 \(0xd87\), cpu8..9 Cortex-X925 \(0xd85\); GIC-700 at 0xEBC00000/0xEBC80000; CNTFRQ\_EL0 = 38.4 MHz; PSCI 1.1 SMC.
- UniXNU-xring-o1-common patches 01..10 \(MPIDR mask, MAX\_CPUS=10, 38.4 MHz RT quantum fix, 24 MHz timebase scaling, pmap\_wc\_fix + SH\_INNER\_MEMORY 0x3, xnu-bcm2837-perf 8-object optimizations, and sched\_clutch policy=3 X925 1T priority\).

### Configuration {#cpu-configuration}

- UniXNU-xring-o1-common/dts/xring-o1.dtsi declares cpu0..9, GIC-700, PSCI SMC, and timebase-frequency = &lt;38400000&gt;.
- configs/violin\_defconfig enables CONFIG\_XNU\_ARM\_DT\_PLATFORM and CONFIG\_XNU\_ARMCPU.

### Procedure {#cpu-procedure}

- Compile dts/violin.dts with dtc -I dts -O dtb -i ../UniXNU-xring-o1-common/dts.
- Verify 03-xring-o1-thread-policy-rt-fix.patch and 04-xring-o1-timebase-24mhz.patch apply cleanly with 0 fuzz and boot 10-core QEMU + live violin.

### Development findings {#cpu-findings}

- Wave 3.0g..3.0i added 64-bit FEAT\_CCIDX \(16 MiB DSU LLC\), EL0 PSTATE.SSBS=1, dynamic ID\_AA64ISAR0 crypto flags, core-local idle TLB, idle-pop skip, and sched\_clutch policy=3 X925 1T priority \(\[VIOLIN\_SCHED\_X925\] eff=3 PASS, +78%..+183% 1T memory BW and +24% L1 latency vs wave3.0h\).
- Division-free 5/8 virtual Mach timebase scaling \(38.4 -&gt; 24.0 MHz, fallback timebase-hz=0\) plus RT minimum-quantum promotion eliminated CoreAudio 1200-tick rejection and playback stutter.

### Completion criteria {#cpu-completion}

- All 10 cores online under iPadOS 27.0.1 with stable timer ticks, IPIs, and 24 MHz virtual timebase.

### Current limits {#cpu-limits}

- Asymmetric cluster scheduling policy tuning and sustained thermal throttling curves continue to evolve in XringPerf.

### Next action {#cpu-next_action}

- Validate 10-core sustained thermal telemetry under macOS 27.3 profile.

### Evidence {#cpu-evidence}

- `device`: [10/10 CPU cores online on live violin with 24 MHz timebase, Sched V3 \(35/35 TDD\), unified PM V10 \(104/104 TDD, stock O81A OPPs only\), and live Geekbench 7 CPU 2,092 SC / 6,537 MC \(peak 2,139 / 6,819\).](https://github.com/liang1228/UniXNU-violin/blob/6e95d7ef65b94eafc73de939658cbe4861f34f36/reports/ITER19-20-VERIFICATION-SUMMARY.md)
  Command: <code>bash ../UniXNU-xring-o1-common/scripts/run-host-tdd.sh</code>. Revision: `b172e841c4c3760af0566fe63ef4efa8d894023e`.

## Memory and DMA {#memory}

`device-verified`

### Hardware and dependencies {#memory-inputs}

- 16 GiB LPDDR5X across 3 physical banks; Bank 1 0x100000000..0x3FEFFF000 scanned 6,910/6,910 pages with 0 TrustZone holes.
- ARM SMMUv3 blocks \(media1\_smmu@e7800000, media2\_smmu@e5400000, npu\_smmu@e9400000\).

### Configuration {#memory-configuration}

- dts/violin.dts exposes contiguous 11.97 GiB Bank 1 window reg = &lt;0x1 0x0 0x2 0xFE000000&gt; \(31.99 MiB below border\_prot\_mem1\), paired with optional Bank 2 \[0x800000000..0x83F000000\) \(+1,008 MiB, 16 MiB below border\_prot\_mem2\) via uefi-violin -D BANK2\_ENABLE=1 and 11-xring-o1-bank2-dual-woma.patch.
- board.toml \[payload.adt\] configures owned\_memory\_size = 0x200000000 \(8 GiB XNU base\) and kern.maxvnodes = 98304.

### Procedure {#memory-procedure}

- Verify memory@100000000 matches uefi-violin PcdSystemMemorySize \(0x2FE000000\), run test\_dual\_woma\_bank2 \(40/40 TDD + 0 B freestanding\), and pass 10-core 16G/32G QEMU gates.

### Development findings {#memory-findings}

- Live iter19 adopted 1,021,088 outside pages \(12,171 MiB / 11.9 GB usable\) and iter20 Bank 2 live proof adopted 1,241,808 outside pages \(13,030 MiB / 12.72 GiB usable, 0 refused, 0 TZASC/DMA faults across all 7 masters\) with kern.maxvnodes=98304.
- XringVcodec v2.7 reserves an 80 MiB \(5x16 MiB\) boot-time persistent contiguous DPB arena \(0 B on QEMU\), eliminating long-uptime D5500 err=6 fragmentation collapse while preserving SH\_INNER\_MEMORY \(0x3\) + pmap\_wc\_fix across all 7 non-coherent DMA masters.

### Completion criteria {#memory-completion}

- Dual-bank Bank 1 \(11.97 GiB\) + Bank 2 \(+1,008 MiB\) reclamation operates cleanly on silicon at 12.72 GiB usable RAM with zero carveout collisions.

### Current limits {#memory-limits}

- Bank 0 \(3 GiB, fragmented by TEEOS/XHEE/ADSP/DPU reservations\) remains intentionally untouched.

### Next action {#memory-next_action}

- Monitor long-duration jetsam and Metal BO cache headroom under the expanded 12.72 GiB usable DRAM window.

### Evidence {#memory-evidence}

- `device`: [test\_dual\_woma\_bank2 \(40/40 + live 4-tuple replay 1,241,808\), test\_d5500\_arena\_v27 \(80 MiB DPB\), and SH\_INNER \(108/108\) PASS; live violin verified 12.72 GiB usable RAM \(0 refused, 0 DMA/TZASC faults\) and kern.maxvnodes=98304.](https://github.com/liang1228/UniXNU-violin/blob/6e95d7ef65b94eafc73de939658cbe4861f34f36/reports/ITER19-20-VERIFICATION-SUMMARY.md)
  Command: <code>bash ../UniXNU-xring-o1-common/scripts/run-host-tdd.sh</code>. Revision: `b172e841c4c3760af0566fe63ef4efa8d894023e`.

## Storage and root {#storage}

`device-verified`

Components: `AppleKeyStoreState`.

### Hardware and dependencies {#storage-inputs}

- SAMSUNG KLUFG4NHHB-F0G1 UFS 4.1 \(4096 B blocks, LUN 2 /dev/block/sdc 129,089,536 LBAs\) and dwc\_ufs@0xE1A40000.
- UniXNU-xring-o1-common XringUfs \(XringUfsRoot + ShngRootCore + ShngDataCore\) and AppleKeyStoreState.

### Configuration {#storage-configuration}

- board.toml \[userdata\] pins verified GPT LBAs 3138056..129089527 \(4096 B\) and includes AppleKeyStoreState.
- Dual-Boot Scheme D1 reserves 128 GiB raw tail after shrunk userdata for RO SHNGROOT v2 + 6-layer range-fenced persistent SHNGDATA.

### Procedure {#storage-procedure}

- Run ../UniXNU-xring-o1-common/scripts/run-host-tdd.sh \(test\_shng\_root 6/6, test\_shng\_data 5/5\) and verify APFS root/SystemOS/Data cold and warm boots.

### Development findings {#storage-findings}

- 47-bit user TTBR0 \(T0SZ=17\), Darwin 26 lockdown\_mode\_state\_public sysctl, and 32 KiB kstack AMFI alignment resolved all early launchd/AMFI boot blockers.
- Dual-Boot D1 cold and warm boots verified full RSA-3072/SHA-256 VerifiedRoot reads and persistent SHNGDATA writes with 100% conservation of Android slot a and GPT entries \#1..\#79.

### Completion criteria {#storage-completion}

- Read-only VerifiedRoot SHNGROOT v2, persistent range-fenced SHNGDATA, and AppleKeyStoreState pass host TDD, QEMU, and live cold/warm boots.

### Current limits {#storage-limits}

- XringUfsRoot uses polled single-tag submission; UFS MCQ interrupt mode remains a future throughput optimization.

### Next action {#storage-next_action}

- Benchmark UFS MCQ interrupt submission in isolation while preserving strict Android write-fence invariants.

### Evidence {#storage-evidence}

- `device`: [test\_shng\_root \(6/6\) and test\_shng\_data \(5/5\) PASS; live Dual-Boot D1 + violin-apfs-grow verified with 0 read/integrity errors, 0 writes outside SHNGDATA fence, and kern.maxvnodes=98304.](https://github.com/liang1228/UniXNU-violin/blob/6e95d7ef65b94eafc73de939658cbe4861f34f36/reports/ITER19-20-VERIFICATION-SUMMARY.md)
  Command: <code>bash ../UniXNU-xring-o1-common/scripts/run-host-tdd.sh</code>. Revision: `b172e841c4c3760af0566fe63ef4efa8d894023e`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- 3200x2136 dual-DSI DSC LCD panel \(up to 144/120 Hz\), DPU RCH9 scanout at 0xE7000000, and dual KTZ8866A@0x11 backlights on I2C3/I2C11.
- UniXNU GopFramebuffer \(NativeLegacyDisplay\), ViolinDpuFlipCoreV5.h, ViolinFastFbCoreV4.h, and XringBacklightFixCore.h.

### Configuration {#display-configuration}

- board.toml selects GopFramebuffer and passes vsync=120 vsync-fixed=1 early-retire=1.
- Dual KTZ8866A backlight-fix prevents minimum-brightness boot regression while preserving 0x08 bias bits.

### Procedure {#display-procedure}

- Run ../UniXNU-xring-o1-common/scripts/run-host-tdd.sh \(test\_backlight\_fix + test\_perf120\) and verify 3200x2136 @ 120 Hz scanout on live violin.

### Development findings {#display-findings}

- 32-kext NativeLegacyDisplay + DPU RCH9 double-buffer hardware flip + WC streaming presenter achieved 8-12 ms frame presentation with rdma\_err=0.
- Backlight fix \(XringBacklightFixCore.h, 10/10 O81A curve + 12/12 fix checks\) eliminated automatic boot dimming regression.

### Completion criteria {#display-completion}

- 3200x2136 @ 120 Hz display presentation, DPU double-buffering, and dual KTZ8866A brightness control verified on live hardware.

### Current limits {#display-limits}

- PRJ-067 long-duration interactive tearing and reconnect edge cases remain tracked for continuous regression testing.

### Next action {#display-next_action}

- Continue long-soak 120 Hz frame-pacing and PRJ-067 tear-free regression verification.

### Evidence {#display-evidence}

- `device`: [True 120 Hz DPU V20e/V21 \(m3=3 triple-buffering, rdma\_err=0\) verified live: Settings 114.23 FPS \(0 hitches\), Home Flick 113.59 FPS \(0 hitches\), App Library 113.47 FPS, Home Drag 112.50 FPS, backboardd idle RSS 135.68 MiB.](https://github.com/liang1228/UniXNU-violin/blob/6e95d7ef65b94eafc73de939658cbe4861f34f36/reports/ITER19-20-VERIFICATION-SUMMARY.md)
  Command: <code>bash ../UniXNU-xring-o1-common/scripts/run-host-tdd.sh</code>. Revision: `b172e841c4c3760af0566fe63ef4efa8d894023e`.

## Input {#input}

`device-verified`

### Hardware and dependencies {#input-inputs}

- Novatek NVT-36536 TDDI Cascade touchscreen on SPI9 \(0xE1507000\) powered via ARM FF-A v1.0 xsp1 + EL3 SMC 0xC3002C00; OEM firmware SHA-256 registered in proprietary-files.txt.
- SPMI Ch1 PMIC hardware buttons, SensorHub IMU/ALS \(XringSensors\), Hall switch, and Pogo keyboard bus \(I2C10@0x4C\).

### Configuration {#input-configuration}

- ViolinHidInput.cpp bridges both 10-finger NVT-36536 touch \(PrimaryUsage 0x0D/0x04 + FromEdgeTip 0x800 hook, touch-orient=4\) and SensorHub IMU orientation reports.
- board.toml sets touch-orient=4; com.apple.locationd stays disabled \(IMU rotation does not require locationd\).

### Procedure {#input-procedure}

- Run ../UniXNU-xring-o1-common/scripts/run-host-tdd.sh \(test\_spi9, test\_pmic, test\_sensors, test\_nanosic\) and verify live touch unlock, button presses, and orientation rotation.

### Development findings {#input-findings}

- Verified physical Lock Screen bottom-edge swipe unlock, multi-touch UI interaction, SPMI Ch1 hardware buttons, Hall lid/table telemetry, and SensorHub v2.4 PL320 IMU orientation \(360-degree portrait/landscape + 0.0 Hz screen-off idle pause\) without locationd.
- Wave 3.50-3.54 verified Xiaomi Focus Pen active stylus \(stylus@2.12 240 Hz pressure/hover + SC96231 dock + native launchd violin-pen-pair v9.2 BLE pairing popup\) and original Nanosic 8030 Pogo keyboard cover \(keyboard@3.5 I2C10@0x4C HLDO3/MLDO5 auto-enabled on cold boot\).

### Completion criteria {#input-completion}

- UEFI button navigation and live iPadOS 27.0.1 multi-touch, active stylus, Pogo keyboard cover, hardware buttons, and IMU orientation verified on hardware.

### Current limits {#input-limits}

- Trackpad-equipped keyboard variants remain untested; standard Pogo keyboard cover typing is verified live.

### Next action {#input-next_action}

- Keep active stylus tilt/pressure curves and Pogo keyboard suspend/resume regression-tested across future waves.

### Evidence {#input-evidence}

- `device`: [pen\_pair\_v93\_tdd \(base=26/26, v93=32/32\), test\_spi9, test\_pmic, test\_sensors v2.4, and test\_nanosic PASS; live touch, Focus Pen v9.3 passive BT-off park, Pogo keyboard, and 360-degree IMU verified.](https://github.com/liang1228/UniXNU-violin/blob/6e95d7ef65b94eafc73de939658cbe4861f34f36/reports/ITER19-20-VERIFICATION-SUMMARY.md)
  Command: <code>gcc -std=c11 -O2 -fsanitize=address,undefined -Iuserspace/violin-pen-pair userspace/violin-pen-pair/test_pen_pair_v93.c</code>. Revision: `b172e841c4c3760af0566fe63ef4efa8d894023e`.

## GPU {#gpu}

`device-verified`

### Hardware and dependencies {#gpu-inputs}

- ARM Immortalis-G925 MC16 \(Mali Valhall / CSF PAN\_ARCH=13, GPU\_ID=0xd8300015\) at 0xE9F80000; OEM mali\_csffw.bin SHA-256 recorded in proprietary-files.txt.
- UniXNU-xring-o1-common/drivers/XringPerf \(Mali KMD V28 4-TU\) and standalone modular NativeMaliMetal \(7445c697949f8f70f412f2cf872188f00cb7413c, iter19 Valhall v13 compiler &amp; runtime\).

### Configuration {#gpu-configuration}

- feeds.toml pins standalone NativeMaliMetal \(7445c697949f8f70f412f2cf872188f00cb7413c\); binary pipeline cache enforces .nmvalhall format\_version=7 with dual config-key validation.
- XringMaliCsf enforces LPAE SH=3 Inner Shareable \(PRJ-068\), IOConnectMapMemory64 0x401u WriteCombine \(PRJ-069\), and ZHC-1/2/3 MALI\_COHERENCY\_NONE L2 coherence.

### Procedure {#gpu-procedure}

- Run ../NativeMaliMetal/tools/run\_host\_tdd.py \(11/11 Mesa Asserts-ON + ASan/UBSan + libpandecode-arch-v13 suites\) and ../UniXNU-xring-o1-common/scripts/run-host-tdd.sh.

### Development findings {#gpu-findings}

- Modular NativeMaliMetal V2 \(iter19: Apple7 + HW MMUL, DomStruct + Remat32 v3 + Ord64/Ord32 v2, Valhall Post-RA STORE/LOAD &amp; LEA\_PKA pipelining, S12-5/S17/S18-1/S19-2/3/4 soundness gates, legacy AIR + inttoptr inline sampler fix, ZHC-1/2/3 L2 coherence, 19A-2 scoped async host-sync\) achieved Geekbench 7.1.0 GPU Metal 14,574 \(92.6% of stock Android 17 Vulkan 15,731 on the same device, zero overclock; beating Android on Background Blur 20,044, Video Filter 13,694, Path Tracer 10,994-11,545, and Particle Physics 19,816\).
- Verified 11/11 self-contained Host TDD suites \(75/75 full corpus TDD\), 1,149/1,149 real shaders \(incl. 560/560 streaming-app shaders\), 4x 15/15 violin\_pixel\_regression \(max\_delta=0\), and 0 GPU MMU faults.

### Completion criteria {#gpu-completion}

- Modular NativeMaliMetal V2 passes 11/11 Mesa Asserts-ON + pandecode TDD, 4x 15/15 pixel gate, and live Geekbench 7 Metal \(14,574\) + 120 Hz iPadOS desktop with 0 MMU faults.

### Current limits {#gpu-limits}

- macOS 27.3 Metal bundle contract expansion and Fluid Simulation / Super Resolution further tuning remain ongoing.

### Next action {#gpu-next_action}

- Continue Valhall compiler and tiled texture optimizations toward 15,000+ stock-OPP GPU Metal and macOS 27.3 SPI coverage.

### Evidence {#gpu-evidence}

- `device`: [11/11 NativeMaliMetal host suites PASS \(assert\_fail=True, forb\_ldd=0\); live iter19 achieved Geekbench 7 GPU Metal 14,574 \(92.6% Android 17\), 4x 15/15 pixel regression \(max\_delta=0\), 1,149/1,149 real shaders, and 0 MMU faults.](https://github.com/liang1228/UniXNU-violin/blob/6e95d7ef65b94eafc73de939658cbe4861f34f36/reports/ITER19-20-VERIFICATION-SUMMARY.md)
  Command: <code>python3 -B ../NativeMaliMetal/tools/run_host_tdd.py &amp;&amp; /usr/libexec/violin_pixel_regression --compare-golden</code>. Revision: `b172e841c4c3760af0566fe63ef4efa8d894023e`.

## Network {#network}

`device-verified`

### Hardware and dependencies {#network-inputs}

- MediaTek MT6639 Wi-Fi 7 over PCIe \(pcie@ce400000\) and UART Bluetooth \(connv3\); OEM firmware hashes registered in proprietary-files.txt.
- DWC\_usb31 v2.00a \(0xE1AC0000\) USB2-HS Device + Host \(XringDwc3 / XringUsbHost\) and optional pubkey-only Dropbear SSH \(userspace/ssh-dropbear\).

### Configuration {#network-configuration}

- UniXNU-xring-o1-common provides XringWifi \(PCIe + MT6639 core/STA/crypto/NVRAM + Apple80211\), XringBt, XringDwc3, and XringUsbHost.
- scripts/violin\_launchd\_patch.py registers com.violin.dropbear with PathState on authorized\_keys \(0% idle CPU when unused\).

### Procedure {#network-procedure}

- Run ../UniXNU-xring-o1-common/scripts/run-host-tdd.sh \(PCIe, MT6639 core/crypto/STA, 4 Apple80211 suites, BT 14/14, DWC3, USBHost\) and verify Wi-Fi STA + Dropbear SSH on live violin.

### Development findings {#network-findings}

- MT6639 PCIe Wi-Fi STA association \(Open/WPA2-PSK/WPA3-SAE\) and Dropbear pubkey SSH over Wi-Fi verified live on iPadOS 27.0.1.
- MT6639 UART Bluetooth v2.7a \(Skywalk H4BC + violin-bluetool + NUL-terminated OSData fix + Wi-Fi 7 coexistence barrier + hvg\_sysctl wait\) achieved live READY\(15\) and 10/10 Wi-Fi 7 SSH coexistence with 49/49 host TDD.

### Completion criteria {#network-completion}

- MT6639 Wi-Fi connectivity, USB CDC diagnostics, and pubkey-only Dropbear SSH operational on hardware.

### Current limits {#network-limits}

- 6 GHz Wi-Fi 7 advanced modes and Bluetooth audio profile coexistence continue to be tuned.

### Next action {#network-next_action}

- Validate sustained Wi-Fi + BT coexistence and USB Host peripheral enumeration.

### Evidence {#network-evidence}

- `device`: [All 8 Wi-Fi/PCIe suites, BT v2.7g/v2.7a 49/49, DWC3, and USBHost 15/15 PASS; live MT6639 Wi-Fi 7 STA, BT READY\(15\), and Dropbear SSH verified with updated board.toml/dts on violin.](https://github.com/liang1228/UniXNU-violin/blob/6e95d7ef65b94eafc73de939658cbe4861f34f36/reports/ITER19-20-VERIFICATION-SUMMARY.md)
  Command: <code>bash ../UniXNU-xring-o1-common/scripts/run-host-tdd.sh</code>. Revision: `b172e841c4c3760af0566fe63ef4efa8d894023e`.

## cellular {#cellular}

`not-applicable`

### Hardware and dependencies {#cellular-inputs}

- Xiaomi Pad 7S Pro \(O81A / violin\) is a Wi-Fi-only tablet with no baseband modem or SIM hardware.

### Configuration {#cellular-configuration}

- No cellular or baseband components are selected in board.toml.

### Procedure {#cellular-procedure}

- Confirm modem/baseband nodes remain absent from dts/violin.dts and components.include.

### Development findings {#cellular-findings}

- Confirmed Wi-Fi-only SKU hardware; baseband bring-up remains not applicable after 2026-12-31 board.toml Dual-Bank DRAM \(0x2FE000000\) and kern.maxvnodes \(98304\) updates.

### Completion criteria {#cellular-completion}

- Marked not-applicable with empty components list.

### Current limits {#cellular-limits}

- Hardware lacks cellular baseband.

### Next action {#cellular-next_action}

- None; keep cellular marked not-applicable.

### Evidence {#cellular-evidence}

Collect evidence using the next action.

## Audio {#audio}

`device-verified`

### Hardware and dependencies {#audio-inputs}

- XRING O1 ADSP/I2S + quad CS35L42 speaker amplifiers + CS47L92/TDM9 built-in microphone; UniXNU-xring-o1-common/drivers/XringAudio \(v1.7-s4\) and hal/ViolinAudioPlugIn \(v1.7 lazy StartInput HAL\).

### Configuration {#audio-configuration}

- XringAudio v1.7-s4 enforces 4-woofer safety invariants \(active\_play\_mask=0x2B, AMP\_HPF\_PCM\_EN=1, WD\_MODE=0, CS35L42 0x0C700000 zero-tolerance fatal kill &amp; startup double-W1C\) alongside CS47L92+TDM9 hardware microphone capture \(mic=1\).
- Requires 03-xring-o1-thread-policy-rt-fix.patch and 04-xring-o1-timebase-24mhz.patch for CoreAudio real-time thread scheduling and jitter-free 24 MHz clock timing.

### Procedure {#audio-procedure}

- Run ../UniXNU-xring-o1-common/scripts/run-host-tdd.sh \(test\_audio\_v16 215/215, test\_audio\_mic\_v17, test\_audio\_hw\_v17 51/51 + AArch64 freestanding\) and verify live speaker + mic capture.

### Development findings {#audio-findings}

- XringAudio v1.7-s4 + ViolinAudioPlugIn v1.7 decoupled microphone capture via lazy libdispatch StartInput \(zero RT audio thread blocking\), verifying both quad-speaker playback and built-in CS47L92+TDM9 microphone capture \(mic=1\) on live hardware with 0 CS35L42 faults.

### Completion criteria {#audio-completion}

- Quad-speaker playback and built-in CS47L92+TDM9 microphone capture verified on live hardware with hardware woofer protection active.

### Current limits {#audio-limits}

- Bluetooth HFP/A2DP full routing tuning remains ongoing.

### Next action {#audio-next_action}

- Complete Bluetooth HFP/A2DP audio switching regression tests.

### Evidence {#audio-evidence}

- `device`: [test\_audio\_v16 \(215/215\), test\_audio\_mic\_v17 PASS, and test\_audio\_hw\_v17 \(51/51\) PASS; live quad-speaker playback, built-in mic=1, and 0 CS35L42 faults verified on violin.](https://github.com/liang1228/UniXNU-violin/blob/6e95d7ef65b94eafc73de939658cbe4861f34f36/reports/ITER19-20-VERIFICATION-SUMMARY.md)
  Command: <code>bash ../UniXNU-xring-o1-common/scripts/run-host-tdd.sh</code>. Revision: `b172e841c4c3760af0566fe63ef4efa8d894023e`.

## Power {#power}

`device-verified`

### Hardware and dependencies {#power-inputs}

- Dual bq27z561 fuel gauges \(I2C20/I2C9\), SC6601A charger \(I2C6\), PMIC RTC/SPMI Ch1, DW\_APB\_WDT0 \(0xEC00C000\), and XRING O1 DVFS/thermal domains.

### Configuration {#power-configuration}

- UniXNU-xring-o1-common/drivers/XringPower provides LowBatGuard + FastCharge v2.2 \(VBAT-adaptive VINDPM, passive Type-C Rp=3A/1.5A, PD/MiPPS, JEITA safety\).
- UniXNU-xring-o1-common/drivers/XringPerf provides DVFS v9.2 thermal/frame-deadline policy; board.toml enables xring-wdt-kick=1.

### Procedure {#power-procedure}

- Run ../UniXNU-xring-o1-common/scripts/run-host-tdd.sh \(test\_lowbat 52/52, test\_fc22, test\_perf120 7,099 checks\) and verify IOPMPowerSource + charging + 256s watchdog feeding on live violin.

### Development findings {#power-findings}

- Dual fuel gauge + SC6601A IOPMPowerSource, PMIC RTC wall-clock sync, 256s DW\_APB\_WDT0 feeder \(CRASH=Normal\), FastCharge v2.2 PC USB-C Rp=3A fix, and DVFS v9.2 thermal pacing verified in host TDD and live Wave 2 runs.

### Completion criteria {#power-completion}

- Battery telemetry, safe USB/PD charging, watchdog feeding, low-battery shutdown guard, and DVFS thermal control verified.

### Current limits {#power-limits}

- Deep idle suspend-to-RAM \(S3/sleep\) remains disabled \(sleep-disabled = 1\).

### Next action {#power-next_action}

- Investigate low-power idle states and extended thermal soak profiles.

### Evidence {#power-evidence}

- `device`: [test\_pm\_v10 \(104/104 + 176 B freestanding stack, stock O81A OPPs only, OEM 85/90/95C &amp; batt 38.5/41C unbypassable\), test\_lowbat \(52/52\), and test\_fc22 PASS; live PM V10 eliminated GPU 806 MHz clamping \(cap\_min=100%, th\_gt0=0\).](https://github.com/liang1228/UniXNU-violin/blob/6e95d7ef65b94eafc73de939658cbe4861f34f36/reports/ITER19-20-VERIFICATION-SUMMARY.md)
  Command: <code>bash ../UniXNU-xring-o1-common/scripts/run-host-tdd.sh</code>. Revision: `b172e841c4c3760af0566fe63ef4efa8d894023e`.

## Image assembly {#packaging}

`host-verified`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- Canonical UniXNU templates/package.sh, XnuPrelink 32-kext MH\_FILESET prelinker, plugin\_schema.py \(violin-driver-plugin-v1\), and DRM/proprietary-free violin\_launchd\_patch.py.

### Configuration {#packaging-configuration}

- scripts/package.sh is byte-identical to UniXNU/templates/package.sh.
- board.toml \[package\] pins unixnu = ../UniXNU, boot\_partition\_bytes = 100663296, and defconfig maps for ipados-27.0.1-24A446 and macos-27.3-26C5035r.
- Open-source packaging strictly excludes OEM/Apple proprietary binaries and any DRM/proprietary patching logic.

### Procedure {#packaging-procedure}

- Verify cmp -s scripts/package.sh ../UniXNU/templates/package.sh.
- Run python3 -B scripts/plugin\_schema.py --selftest, python3 -B scripts/violin\_launchd\_patch.py, and gcc ASan/UBSan on userspace/ipawatch/test\_ipawatch\_v2.c.

### Development findings {#packaging-findings}

- Open-source plugin manifest schema, clean launchd cache patcher \(locationd + airplayd disable, bluetoothd/BlueTool enable, dropbear, hotd\), Cryptex VFS/shared\_region probe, vt\_d5500\_probe, and ipawatch core pass standalone host self-tests.
- Wave 3.0i unified pack passed 10-core 16 GiB QEMU Quick \(75/75\) and Full Launchd \(194/194\) offline gates under 96 MiB ANDROID\! v4 image limit; Cryptex bindfs shared\_region probe passed 10/10 on live hardware with 0 shared\_region rejections.

### Completion criteria {#packaging-completion}

- Canonical scripts/package.sh, Format 2 resolver, plugin schema, and open-source userspace packaging scripts pass host verification cleanly.

### Current limits {#packaging-limits}

- End-to-end macOS runner CI execution of .github/workflows/package.yml requires user-supplied IPSW/seed inputs and runner secrets.

### Next action {#packaging-next_action}

- Run end-to-end Format 2 ./unixnu release build against upstream UniXNU main when macOS runner inputs are staged.

### Evidence {#packaging-evidence}

- `host`: [package.sh byte-identical to UniXNU template; plugin\_schema \(6/6\), violin\_launchd\_patch, test\_ipawatch\_v2 \(45/45\), perf-suite \(75/75\), and Dual QEMU Quick 99/99 + Full 237/237 all PASS.](https://github.com/liang1228/UniXNU-violin/blob/6e95d7ef65b94eafc73de939658cbe4861f34f36/reports/ITER19-20-VERIFICATION-SUMMARY.md)
  Command: <code>cmp -s scripts/package.sh ../UniXNU/templates/package.sh &amp;&amp; python3 -B scripts/plugin_schema.py --selftest &amp;&amp; python3 -B scripts/violin_launchd_patch.py</code>. Revision: `b172e841c4c3760af0566fe63ef4efa8d894023e`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- Dual-ring DBGC ramoops \(0xA0040000 / 0xA00C0000\), XHEE EL2 Hyplog, USB Dual-CDC diag.\*/knob.\* channel, userspace/violin-hotd, and modules/usb-mirror submodule.

### Configuration {#diagnostics-configuration}

- board.toml enables serial=3 debug=0x10a violin\_ramoops=1 for non-trapping persistent RAM diagnostics.
- modules/usb-mirror provides host-side screen streaming, serial capture, and remote input control.

### Procedure {#diagnostics-procedure}

- Run ../UniXNU-xring-o1-common/scripts/run-host-tdd.sh \(test\_dwc3\_cdc, test\_usb\_file, test\_usb\_screen, test\_usb\_hotd 16/16\) and collect live ramoops / CDC diagnostics.

### Development findings {#diagnostics-findings}

- Persistent dual-ring ramoops, XHEE Hyplog snapshots, USB Dual-CDC diag.\*/knob.\* live inspection, violin-hotd profiling daemon, and modules/usb-mirror reverse control all verified on hardware.
- Parameterized userspace/perf-suite \(4306/4306 host TDD, 75/75 orchestrator selftest\) verified 15/15 pixel regression \(max\_delta=0\) and 3-way benchmarks against Android 17 on live wave3.0i.

### Completion criteria {#diagnostics-completion}

- Reproducible offline and live diagnostic capture \(ramoops, CDC serial, hotd, usb-mirror\) verified across boot failures and runtime sessions.

### Current limits {#diagnostics-limits}

- Physical dwuart3@0xEC118000 remains TrustZone-firewalled and must never be enabled.

### Next action {#diagnostics-next_action}

- Maintain automated hygiene auditing across all future diagnostics additions.

### Evidence {#diagnostics-evidence}

- `device`: [All SoC host TDD, perf-suite \(75/75\), ipawatch \(45/45\), and live iter19 benchmarks \(Geekbench 7 GPU 14,574, CPU 2,092/6,537, 120 Hz UI 112.5-114.2 FPS, 4x 15/15 pixel gate\) verified on violin.](https://github.com/liang1228/UniXNU-violin/blob/6e95d7ef65b94eafc73de939658cbe4861f34f36/reports/ITER19-20-VERIFICATION-SUMMARY.md)
  Command: <code>bash ../UniXNU-xring-o1-common/scripts/run-host-tdd.sh &amp;&amp; python3 -B userspace/perf-suite/run_violin_benchmark.py --selftest</code>. Revision: `b172e841c4c3760af0566fe63ef4efa8d894023e`.

</div>
