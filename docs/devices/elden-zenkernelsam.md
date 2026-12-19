# Lenovo Legion Y700 Gen 4 \(zenkernelsam\)

[zenkernelsam/UniXNU_elden](https://github.com/zenkernelsam/UniXNU_elden)

<div v-pre>

Lenovo Legion Y700 Gen 4 \(TB322FC / SM8750P / Adreno 830\) running iPadOS 17.7.11 \(21H461\) on 13.822 GiB RAM, 8-core SCMI CPU, UFS 4.0 32-slot DMA + 110.00 GiB persistent APFS Data \(118 GB / 116.63 GB available\), DPU-3 120/165 Hz direct scanout, 360 Hz NT36536 touch + DT2W + AP501U stylus \(120 Hz\), pure NativeAdrenoMetalV2 \(W51-S19c, WebGL PASS\), WCN7861 Wi-Fi \(433-496 Mbps SpeedTest, full status-bar RSSI\), and Bluetooth SE-DMA + FreeArc A2DP audio. Internal AW88461 speakers and AW86937 dual LRA haptics remain safety-locked \(0/0\); landscape swipe/wake flash and Iris VPU 3.5 HW decode remain open.

Source record: [porting.toml](https://github.com/zenkernelsam/UniXNU_elden/blob/deae6cba9921e107da832b3ae604c9ab1d20338e/porting.toml), `deae6cba9921e107da832b3ae604c9ab1d20338e`.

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
| [Audio](#audio) | `implemented` |
| [Power](#power) | `device-verified` |
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`host-verified`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- Use the ARM64 and iPadOS 17.7.11 profiles supplied by UniXNU.
- Select the shared platform, CPU and DarwinBoot components.
- Provide an SM8750 profile until an official shared SoC repository exists.

### Configuration {#configuration-configuration}

- board.toml schema\_version = 2; porting.toml schema\_version = 1; pure scalar ARM64 \(-mgeneral-regs-only, 0 FP/SIMD, 0 new \_\_mod\_init\_func\); Prelink 30/30.

### Procedure {#configuration-procedure}

- Follow docs/PLAN.md and retain identity, fresh power, AVB floor 1738713600@footer0 and full SHA admission.

### Development findings {#configuration-findings}

- Pure scalar ARM64 build pipeline verified across all kernel and driver units; 30/30 original Apple executables preserved in prelink.
- All 3 \_native\_owner\_data\_seed\_size kernel guard sites \(kern\_exec.o, EldenKeyEventsGlue.o, ShengUfs.o\) updated to support 512 MiB, 2 GiB and 110 GiB persistent Data.

### Completion criteria {#configuration-completion}

- board.toml resolves four ordered configuration layers.
- All selected components come from the UniXNU catalog and include their dependencies.
- No array field depends accidentally on inheritance.
- The SoC source is a reviewed remote commit and unixnu.lock records it.

### Current limits {#configuration-limits}

- Default board.toml / unixnu.lock still retain the early phase-1 layout; full stage7 packaging uses scripts/ and local firmware/OS inputs.

### Next action {#configuration-next_action}

- Consolidate stage7 clean-build inputs into board.toml once remaining hardware fixes stabilize.

### Evidence {#configuration-evidence}

- `host`: [All required areas, component coverage, 0 FP/SIMD and 30/30 prelink static checks pass.](https://github.com/zenkernelsam/UniXNU_elden/blob/deae6cba9921e107da832b3ae604c9ab1d20338e/docs/REPRODUCIBILITY.md)
  Command: <code>python3 porting-record.py check --device UniXNU_elden</code>. Revision: `d18e7f47c5d35369f9cd37449c9865dca97db0cd`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- mu\_wide\_platforms lenovo-y700g4 UEFI source and immutable UEFI-mem16g-outside-earlywdt.fd \(SHA-256 22f6d1dd69372c45a249e88ad90619fe43819bd6ae1376a7ac42276c6f37ebc5\).
- UniXNU, UniXNUDxe, DarwinBoot and EldenRamDiskDxe firmware modules.
- 84 MiB FAT16 payload containing EFI/BOOT/BOOTAA64.EFI and EFI/UniXNU/unixnu.toml.

### Configuration {#firmware-configuration}

- UEFI-mem16g-outside-earlywdt.fd immutable; 84 MiB ELDENRAM FAT16 volume; EFI/BOOT/BOOTAA64.EFI loader; Android boot v4 header \(header\_size=1584, AVB SHA256\_RSA4096\).

### Procedure {#firmware-procedure}

- Build 84 MiB FAT16 with EFI/BOOT/BOOTAA64.EFI, sign via avbtool with stock props/salt and rollback\_index=1738713600, and flash boot\_a via tools/device/flash\_verified\_boot.py.

### Development findings {#firmware-findings}

- Immutable UEFI-mem16g-outside-earlywdt.fd and 84 MiB FAT16 payload with EFI/BOOT/BOOTAA64.EFI boot stage7 fullstack iPadOS 17.7.11 reliably on HA2A1PT2 with clean Gunyah early-WDT handoff and SDAM fastboot autoreturn.
- UEFI requires the loader at EFI/BOOT/BOOTAA64.EFI \(placing it only at EFI/UniXNU/EldenPayloadLoader.efi drops back to fastboot\).

### Completion criteria {#firmware-completion}

- Firmware contains UniXNU, UniXNUDxe, DarwinBoot and the RAM payload driver.
- The payload config is readable and EFI/BOOT/BOOTAA64.EFI boots XNU reliably.
- Boot-args stay within 1023 B and preserve AVB green-lock rollback floor 1738713600@footer0.

### Current limits {#firmware-limits}

- Stock bootloader remains green-locked; fastboot set\_active is blocked in lock state.

### Next action {#firmware-next_action}

- Retain immutable UEFI FD and keep FAT16 free headroom above 1.5 MiB.

### Evidence {#firmware-evidence}

- `device`: [HA2A1PT2 booted 84 MiB FAT16 + UEFI-mem16g-outside-earlywdt.fd cleanly into iPadOS desktop \(11 min live session, 0 panic, clean fastboot return and Stock green-lock restore\).](https://github.com/zenkernelsam/UniXNU_elden/blob/deae6cba9921e107da832b3ae604c9ab1d20338e/docs/CURRENT-STATUS.md)
  Command: <code>python tools/device/flash_verified_boot.py --write boot-signed-h18d-110g-120hz-pen.img</code>. Revision: `d18e7f47c5d35369f9cd37449c9865dca97db0cd`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- SM8750P MPIDRs 0x0, 0x100, 0x200, 0x300, 0x400, 0x500, 0x10000 and 0x10100 \(2x Oryon-L Prime + 6x Oryon-M Perf\).
- GICv3 distributor 0x16000000, redistributor base 0x16080000 and stride 0x40000.
- 19.2 MHz architectural timer, PSCI SMC conduit and SCMI PERF over CPUCP v2.

### Configuration {#cpu-configuration}

- cpus=8, elden-early-wdt=1, vdog=3, ArmCpu SPI offload to Perf cluster.

### Procedure {#cpu-procedure}

- Boot stage7 fullstack candidate on HA2A1PT2 and inspect ELDEN\_CPU\_GOV, ELDEN\_VDOG and ELDEN\_SMP counters in USB-CDC console logs.

### Development findings {#cpu-findings}

- All 8 SM8750P cores run online with SCMI PERF frequency scaling \(384-2745.6 MHz Perf / 1017.6-3072 MHz Prime\) and zero spurious watchdog resets across 11+ minute interactive sessions.

### Completion criteria {#cpu-completion}

- All 8 CPUs boot online with GICv3 IPIs and timer interrupts.
- SCMI PERF frequency scaling operates cleanly under live UI workload.
- Gunyah early watchdog hands off to XNU without spurious resets.

### Current limits {#cpu-limits}

- Deep PSCI parking / s2idle low-power residency optimization remains in progress.

### Next action {#cpu-next_action}

- Evaluate opt-in elden-uperf SCMI scene profiles and PSCI mode-4 parking.

### Evidence {#cpu-evidence}

- `device`: [8/8 CPUs online, SCMI PERF governor confirmed 800+ sets with 0 errors, 0 watchdog bites, 0 panics across 11-min live session.](https://github.com/zenkernelsam/UniXNU_elden/blob/deae6cba9921e107da832b3ae604c9ab1d20338e/docs/CURRENT-STATUS.md)
  Command: <code>python tools/device/elden_usb_console.py --listen --expect-session 3823dc65bea358ad</code>. Revision: `d18e7f47c5d35369f9cd37449c9865dca97db0cd`.

## Memory and DMA {#memory}

`device-verified`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#memory-inputs}

- Owner-captured live elden FDT and 16 GiB DRAM memory map.
- SM8750P apps SMMU shared context banks for Wi-Fi \(bank 7 / 128 MiB window\), Sensor \(bank 8\), DPU \(bank 2\), UFS \(SID 0x60\) and BT DMA \(slot 17\).

### Configuration {#memory-configuration}

- 13.822 GiB RAM adoption; apps SMMU shared banks \(wifi=bank7/slot8, sensor=bank8/slots9..12, dpu=bank2, bt\_dma=slot17, adsp\_bypass=4/4\).

### Procedure {#memory-procedure}

- Boot stage7 fullstack candidate and verify ELDEN\_SMMU\_SHARED ready=1 and 0 SMMU\_FAULT across sustained Wi-Fi, GPU and storage traffic.

### Development findings {#memory-findings}

- 13.822 GiB RAM is active on live HA2A1PT2 with apps SMMU shared banks serving Wi-Fi \(128 MiB DMA window\), DPU direct scanout, ADSP/Sensor and BT DMA with 0 SMMU faults.

### Completion criteria {#memory-completion}

- XNU adopts 13.822 GiB usable RAM without violating firmware reservations.
- All shared apps SMMU banks translate DMA with zero SMMU faults.

### Current limits {#memory-limits}

- Remaining firmware carveouts keep usable RAM at 13.822 GiB out of 16 GiB physical DRAM.

### Next action {#memory-next_action}

- Evaluate VM compressor tuning and opt-in lockless VM free-run under gaming workloads.

### Evidence {#memory-evidence}

- `device`: [ELDEN\_SMMU\_SHARED ready=1 groups=5 routes=10 fault=0/0; 0 SMMU faults across 11-min live session with &gt;1 GB Wi-Fi traffic and GPU rendering.](https://github.com/zenkernelsam/UniXNU_elden/blob/deae6cba9921e107da832b3ae604c9ab1d20338e/docs/CURRENT-STATUS.md)
  Command: <code>python tools/device/elden_usb_console.py --listen --expect-session 3823dc65bea358ad</code>. Revision: `d18e7f47c5d35369f9cd37449c9865dca97db0cd`.

## Storage and root {#storage}

`device-verified`

Components: `ShengUfs`.

### Hardware and dependencies {#storage-inputs}

- SM8750P UFS 4.0 host at 0x1d84000 \(+0x3000\) and QMP PHY at 0x1d80000 \(+0x2000\), GIC\_SPI 265 \(INTID 297\), apps\_smmu stream 0x60.
- LUN0 ipados partition \(LBA 215,283,456..248,838,138, 128 GiB\) with p.data pool LBA 218,624,000..247,985,024 \(up to 112 GiB PersistOverlay, 0 GPT edits\).

### Configuration {#storage-configuration}

- dsc=2 dswb=1; 32-slot NC direct DMA; 5000 us auto-Hibern8; 110.00 GiB PersistOverlay \(LBA 218,624,000..247,460,720, 28,836,721 4K sectors = 1 SHNGDATA hdr + 880 bitmap blks + 28,835,840 APFS pages\); dual-guard 2 GiB \|\| 110 GiB across kern\_exec.o, EldenKeyEventsGlue.o and ShengUfs.o.

### Procedure {#storage-procedure}

- Back up LUN0 GPT + 2 GiB overlay via EDL \(loader.melf\), zero LBA 218,624,000 block 0, initialize 110 GiB with edi=1 edb=1, then boot normal dsc=2 image and verify Settings -&gt; iPad Storage and 0 ENOSPC.

### Development findings {#storage-findings}

- C3-05 110.00 GiB lossless expansion verified live on HA2A1PT2 with 0 GPT changes: ELDEN\_DATA\_STORE open mode=2 ok=1 first=218624000 blocks=28836721, ELDEN\_RAM\_PERSIST state=2 pages=28835840 errors=0.
- iPadOS Settings reports 118 GB capacity \(116.63 GB available\); AppleKeyStore software key operations passed 32/32 \(result=0\); 0 ENOSPC / 0 lowdisk / 0 crashes across 11-min session \(eliminating 860 ENOSPC stalls seen on 2 GiB\).

### Completion criteria {#storage-completion}

- UFS 4.0 32-slot direct DMA + IRQ completion + auto-Hibern8 operate cleanly.
- OS, SystemOS and 110.00 GiB persistent APFS Data mount read-write with KeyStore active and zero ENOSPC.
- Stock Android userdata and Primary/Backup GPT remain 100% untouched.

### Current limits {#storage-limits}

- WB-IS coherent UFS \(ShengUfs PR \#16\) remains opt-in / untested.

### Next action {#storage-next_action}

- Sideload large iPadOS apps onto the 110 GiB Data volume and verify multi-reboot persistence.

### Evidence {#storage-evidence}

- `device`: [11-min live human test PASS: 118 GB \(116.63 GB available\), KeyStore 32/32 result=0, 0 ENOSPC, 0 APP\_EXIT, 0 crash, Stock Android green-lock untouched.](https://github.com/zenkernelsam/UniXNU_elden/blob/deae6cba9921e107da832b3ae604c9ab1d20338e/docs/CURRENT-STATUS.md)
  Command: <code>python tools/device/flash_verified_boot.py --write boot-signed-h18d-110g-120hz-pen.img</code>. Revision: `d18e7f47c5d35369f9cd37449c9865dca97db0cd`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`, `AppleKeyStoreState`.

### Hardware and dependencies {#display-inputs}

- CSOT PP8807HB1-1 1904x3040 bonded dual-DSI C-PHY panel with 3:1 DSC 1.2.
- SM8750P DPU 12.0 \(INTF 6, fixed 172.992 MHz PCLK across 30/60/90/120/144/165 Hz\) and AW99706 I2C10 backlight \(0x76\).

### Configuration {#display-configuration}

- elden-dpu-direct=1, elden-mm0-vote=1, elden-dpu-hz=120\|165, elden-dpu-panel-off=0u \(mandatory zero-gray-screen redline\), elden-t104-lockless-fence=1, wakeBacklightSettleFrames=2.

### Procedure {#display-procedure}

- Boot stage7 fullstack candidate and verify ELDEN\_DPU\_DIRECT, ELDEN\_DPU\_165HZ underrun=0x0, Night Shift PCC v6 and sleep/wake transitions.

### Development findings {#display-findings}

- 120 Hz and 165 Hz zero-copy DPU direct scanout both verified live with underrun=0x0 \(zero C-PHY PLL relock required; atomic VBlank porch switch + MM0 bandwidth vote\).
- AW99706 backlight slider, Night Shift PCC v6 warm tint, 30 Hz dark-VFP idle and power-button/DT2W wake verified on hardware.

### Completion criteria {#display-completion}

- DPU-3 zero-copy direct scanout runs at 120 Hz and 165 Hz with 0 underruns.
- Backlight slider, Night Shift PCC v6 and LCD sleep/wake work without gray-screen regressions.

### Current limits {#display-limits}

- Brief 90-degree stretched portrait frame during landscape swipe/wake and widget 4-corner color bleed remain open \(reproduce identically on m2v and NativeAdrenoMetalV2\).

### Next action {#display-next_action}

- Root-cause landscape swapchain / Shadow BO rotation flash and widget corner bleed.

### Evidence {#display-evidence}

- `device`: [ELDEN\_DPU\_165HZ switch=1 hz=120-&gt;165 underrun=0x0, 120 Hz and 165 Hz live human sessions PASS with 0 gray screens.](https://github.com/zenkernelsam/UniXNU_elden/blob/deae6cba9921e107da832b3ae604c9ab1d20338e/docs/CURRENT-STATUS.md)
  Command: <code>python tools/device/flash_verified_boot.py --write boot-signed-h18d-fix-165hz-full.img</code>. Revision: `d18e7f47c5d35369f9cd37449c9865dca97db0cd`.

## Input {#input}

`device-verified`

Components: `ShengHidInput`.

### Hardware and dependencies {#input-inputs}

- Novatek NT36536 SPI touch + active stylus digitizer on SPI4 \(GPIO 162 IRQ\) with Lenovo Tab Pen Plus \(AP501U\).
- TDK ICM4x6xa gyro/accel over ADSP SSC for 4-way orientation.
- PMK8550 PON power and volume keys.

### Configuration {#input-configuration}

- epn=1, elden-dt2w-fix=1, elden-pen-eraser=1, 80B single-digitizer pen sink, SensorPageNativeHid 2-bank orientation + wake-edge replay.

### Procedure {#input-procedure}

- Verify multi-touch gestures, DT2W wake, 4-way rotation, hardware volume keys and AP501U stylus drawing/scrolling in live human sessions.

### Development findings {#input-findings}

- 360 Hz SPI-DMA multi-touch, DT2W double-tap wake, 4-way physical auto-rotation and hardware volume keys \(including Bluetooth A2DP volume control\) verified live.
- A/B silicon test on identical H18d kernel proved AP501U stylus works immediately at 120 Hz \(ELDEN\_PEN sent=4815 failures=0\) while 165 Hz has 0 pen frames due to NT36536 active stylus scan window vs 165 Hz VBlank hardware timing coupling.

### Completion criteria {#input-completion}

- 360 Hz multi-touch, DT2W wake and 4-way orientation HID work reliably.
- AP501U stylus works in native Apple Pencil single-digitizer mode.

### Current limits {#input-limits}

- AP501U active stylus requires 120 Hz display mode; 165 Hz mode is finger-touch only.

### Next action {#input-next_action}

- Keep 120 Hz profile as daily stylus driver and 165 Hz profile for touch gaming; integrate MOBA landscape edge guard.

### Evidence {#input-evidence}

- `device`: [120 Hz A/B verified AP501U stylus \(4815 reports, 0 failures\), 360 Hz multi-touch, DT2W wake, 4-way rotation and BT volume keys.](https://github.com/zenkernelsam/UniXNU_elden/blob/deae6cba9921e107da832b3ae604c9ab1d20338e/docs/CURRENT-STATUS.md)
  Command: <code>python tools/device/flash_verified_boot.py --write boot-signed-h18d-110g-120hz-pen.img</code>. Revision: `d18e7f47c5d35369f9cd37449c9865dca97db0cd`.

## GPU {#gpu}

`device-verified`

### Hardware and dependencies {#gpu-inputs}

- Adreno 830 \(0x44050001, Gen8, 3-slice 12 MiB GMEM @ VA 0x04000000\), 14-level 1100 MHz OPP + IFPC P2.
- Pure NativeAdrenoMetalV2 \(W51-S19c, 4K StaticTrustCache CDHash 98872732653c1c453140789001589f9ea68121a4, 0 static IOKit\).

### Configuration {#gpu-configuration}

- elden-metal=v2, elden-gpu-impw-coherent=1, elden-gl-bundle=1 \(AppleMetalGLRenderer\), opt-in elden-a830-gmem=1 \(default 0=SYSMEM\).

### Procedure {#gpu-procedure}

- Boot W51-S19c NativeAdrenoMetalV2 bundle on HA2A1PT2 and verify LockScreen, Settings, Safari, WebGL \(get.webgl.org\), multitasking and 0 wrc=- / 0 SMMU\_FAULT.

### Development findings {#gpu-findings}

- First-in-world Adreno 830 pure NativeAdrenoMetalV2 bring-up verified on live HA2A1PT2 \(zero Vulkan/Turnip/m2v\).
- W51-S19c fixed WebKit/ANGLE MSAA SYSMEM clear \(4x wrc=-3\) and renders get.webgl.org rotating 3D cube cleanly with 0 wrc=-, 0 GPU hangs and 0 SMMU faults across 11-min sessions.
- Opt-in A830 12 MiB GMEM Phase 2A \(elden-a830-gmem=1\) passed unattended 39-frame boot with 0 hangs/faults; Mesa 1df51f3 confirmed A8XX TILE6\_2 gmem\_va=0x0+offset is hardware-correct.

### Completion criteria {#gpu-completion}

- Pure NativeAdrenoMetalV2 renders LockScreen, HomeScreen, Settings, Safari, Spotlight and WebGL with 0 GPU hangs and 0 SMMU faults.
- A830 GMEM Phase 2A boots cleanly when opted in.

### Current limits {#gpu-limits}

- Landscape 90-degree stretched portrait flash and widget 4-corner color bleed remain open; animation FPS under default SYSMEM still has headroom via GMEM Phase 2A and shader cache tuning.

### Next action {#gpu-next_action}

- Root-cause landscape rotation flash / widget corners and benchmark elden-a830-gmem=1 on 110 GiB Data with 3D games.

### Evidence {#gpu-evidence}

- `device`: [W51-S19c live human test PASS: full iPadOS UI + get.webgl.org rotating cube + 0 wrc=- + 0 GPU hangs + 0 SMMU faults.](https://github.com/zenkernelsam/UniXNU_elden/blob/deae6cba9921e107da832b3ae604c9ab1d20338e/docs/GPU-GOAL-STATUS.md)
  Command: <code>python tools/device/flash_verified_boot.py --write boot-signed-h18d-fix-165hz-full.img</code>. Revision: `d18e7f47c5d35369f9cd37449c9865dca97db0cd`.

## Network {#network}

`device-verified`

### Hardware and dependencies {#network-inputs}

- Qualcomm WCN7861 Wi-Fi 7 \(PCIe + 128 MiB SMMU DMA window\) and Bluetooth \(QUP2 UART SE-DMA + IBS\).

### Configuration {#network-configuration}

- elden-wifi-rejoin=1, no-lc=1, elden-wifi-perf=0x3f \(ADDBA/REO ba\_win=64, 2048:2048 RX refill, IOC\_LQM\_SUMMARY 386\), elden-bt-le-fix=1, elden-audiomxd=1 \(with ubc\_subr CS\_TEXT\_FIXUP\_MAX=96 + BTAudioHALPlugin+0x38bec skip\), DiscoverySource/RegistrySource pipeline.

### Procedure {#network-procedure}

- Run SpeedTest on 5 GHz VHT80 AP, check status-bar Wi-Fi bars, pair HUAWEI FreeArc and play A2DP audio with volume keys.

### Development findings {#network-findings}

- Wi-Fi achieved 496.06 Mbps DL / 225.66 Mbps UL on SpeedTest \(log peak 537 Mbps, beating Stock Android 471 Mbps\) on 2 GiB and 433 / 222 Mbps \(RX=887,596 / TX=502,636 zero drops\) on 110 GiB, with full status-bar Wi-Fi bars \(type 386 -&gt; 0\).
- Bluetooth HUAWEI FreeArc A2DP audio playback verified live on H18d \(ELDEN\_BT\_HOST acl=5051/215 out=5581 up=9968 bad=0 fail=0, normal speed, hardware volume control, headset battery icon\) plus AP501U BLE pairing.

### Completion criteria {#network-completion}

- Wi-Fi associates over VHT 80 MHz / WPA3-SAE with high-throughput zero-drop traffic and accurate status-bar RSSI.
- Bluetooth pairs and streams A2DP audio and BLE HID reliably.

### Current limits {#network-limits}

- First clean boot on fresh 110 GiB Data hit a single \[bt\] GUARD why=5 right after opcode 0x2035; needs 2nd-boot verification.

### Next action {#network-next_action}

- Verify BT stability on 2nd boot of 110 GiB Data and inspect 0x2035 guard path if it recurs.

### Evidence {#network-evidence}

- `device`: [Wi-Fi 433-496 Mbps SpeedTest + full status-bar bars + HUAWEI FreeArc A2DP music playback + hardware BT volume control PASS.](https://github.com/zenkernelsam/UniXNU_elden/blob/deae6cba9921e107da832b3ae604c9ab1d20338e/docs/WIFI-STATUS.md)
  Command: <code>python tools/device/flash_verified_boot.py --write boot-signed-h18d-fix-165hz-full.img</code>. Revision: `d18e7f47c5d35369f9cd37449c9865dca97db0cd`.

## cellular {#cellular}

`not-applicable`

### Hardware and dependencies {#cellular-inputs}

- Live elden.fdt and modem\_a.bin hardware inspection.

### Configuration {#cellular-configuration}

- No cellular modem, no SIM slot, no NFC \(i2c@a80000 disabled\), no hardware GNSS.

### Procedure {#cellular-procedure}

- Confirmed via elden.fdt and empty version-baseband on TB322FC.

### Development findings {#cellular-findings}

- TB322FC \(Lenovo Legion Y700 Gen 4\) is a Wi-Fi-only tablet with no cellular baseband, no NFC controller and no hardware GPS/GNSS.

### Completion criteria {#cellular-completion}

- Hardware absence documented so cellular/NFC/GNSS tasks are never scheduled.

### Current limits {#cellular-limits}

- Not applicable to TB322FC hardware; location services rely on Wi-Fi locationd only.

### Next action {#cellular-next_action}

- None; permanently out of scope.

### Evidence {#cellular-evidence}

- `source`: [Hardware definitive profile records TB322FC as Wi-Fi-only \(no modem/NFC/GNSS\).](https://github.com/zenkernelsam/UniXNU_elden/blob/deae6cba9921e107da832b3ae604c9ab1d20338e/README.md)

## Audio {#audio}

`implemented`

### Hardware and dependencies {#audio-inputs}

- Bluetooth A2DP via com.apple.audiomxd \(elden-audiomxd=1\); internal WCD9395 + dual AW88461 speaker amps \(i2c9 0x34/0x37\) and dual AW86937 LRA haptics \(i2c6 0x5A/0x5B\).

### Configuration {#audio-configuration}

- elden-audiomxd=1 \(BT A2DP active\), elden-audio=0 \(internal AW88461/WCD9395 hard-locked\), ELDEN\_HAPTICS\_HAS\_LIMITS=0 / max\_gain=0/0.

### Procedure {#audio-procedure}

- Test Bluetooth A2DP with elden-audiomxd=1 elden-audio=0; keep internal speaker and LRA writes strictly disabled.

### Development findings {#audio-findings}

- Bluetooth A2DP audio verified live on HUAWEI FreeArc with normal playback speed and physical volume-key control while keeping elden-audio=0 \(0 writes to AW88461/AW86937\).

### Completion criteria {#audio-completion}

- Bluetooth A2DP playback works cleanly.
- Internal speakers and haptics remain strictly locked until calibrated attenuation and user sign-off.

### Current limits {#audio-limits}

- Internal speakers \(AW88461\) and dual linear haptics \(AW86937\) remain safety-locked 0/0; USB-C UAC deferred due to single DWC3 device-only mode.

### Next action {#audio-next_action}

- Review W53 4-stage safe attenuation specification with user before any supervised speaker/haptics bring-up.

### Evidence {#audio-evidence}

- `device`: [HUAWEI FreeArc A2DP playback and volume control PASS under elden-audiomxd=1 elden-audio=0 \(0 speaker/motor writes\).](https://github.com/zenkernelsam/UniXNU_elden/blob/deae6cba9921e107da832b3ae604c9ab1d20338e/docs/CURRENT-STATUS.md)
  Command: <code>python tools/device/flash_verified_boot.py --write boot-signed-h18d-fix-165hz-full.img</code>. Revision: `d18e7f47c5d35369f9cd37449c9865dca97db0cd`.

## Power {#power}

`device-verified`

### Hardware and dependencies {#power-inputs}

- PMK8550 / ADSP PMIC GLINK, dual-USB-C connector ADC5 thermistors, UFS auto-Hibern8.

### Configuration {#power-configuration}

- efcc=0 \(default read-only, writes=0; charger SET=0\), ADSP GLINK battery/thermal polling, 5000 us UFS auto-Hibern8.

### Procedure {#power-procedure}

- Verify ELDEN\_BATTERY, ELDEN\_THERMAL, ELDEN\_CHARGER\_EFCC\_GATE writes=0 and iPadOS Battery Health UI on hardware.

### Development findings {#power-findings}

- Battery Health UI \(100% / cycle count\), real-time voltage/current/temperature telemetry, connector thermal policy and UFS auto-Hibern8 verified live with efcc=0 writes=0.

### Completion criteria {#power-completion}

- Battery health UI, telemetry and thermal monitoring match hardware.
- Default dual-USB-C policy stays strictly read-only \(efcc=0 writes=0\).

### Current limits {#power-limits}

- Supervised 9V PD short-port efcc=1 net-charge soak test remains pending user-attended PD cable test.

### Next action {#power-next_action}

- Run user-attended &gt;=10 min 9V PD efcc=1 net-charge soak test, then return default to efcc=0.

### Evidence {#power-evidence}

- `device`: [ELDEN\_CHARGER\_EFCC\_GATE efcc=0 writes=0; ELDEN\_BATTERY and ELDEN\_THERMAL healthy across 11-min live session.](https://github.com/zenkernelsam/UniXNU_elden/blob/deae6cba9921e107da832b3ae604c9ab1d20338e/docs/CURRENT-STATUS.md)
  Command: <code>python tools/device/elden_usb_console.py --listen --expect-session 3823dc65bea358ad</code>. Revision: `d18e7f47c5d35369f9cd37449c9865dca97db0cd`.

## Image assembly {#packaging}

`device-verified`

### Hardware and dependencies {#packaging-inputs}

- iPad7,1 iPadOS 17.7.11 build 21H461 restore inputs, XNU 10063.141.1, 4K StaticTrustCache \(W51-S19c + libEldenInstallPolicy.dylib\).
- Android boot v4 header \(header\_size=1584\), 84 MiB ELDENRAM FAT16 volume \(EFI/BOOT/BOOTAA64.EFI\) and AVB SHA256\_RSA4096 footer at 1738713600@footer0.

### Configuration {#packaging-configuration}

- 100,663,296 B boot\_a, AVB SHA256\_RSA4096, rollback\_index=1738713600, footer0, stock AVB props + salt, 84 MiB FAT16 with &gt;2.5 MiB free.

### Procedure {#packaging-procedure}

- Build kernel/drivers in WSL Ubuntu-22.04, prelink 30/30, package 84 MiB FAT16 with EFI/BOOT/BOOTAA64.EFI + data-110g.packed, sign via avbtool and flash via flash\_verified\_boot.py.

### Development findings {#packaging-findings}

- H18d 2 GiB and H18d-110g 110 GiB AVB-signed images build reproducibly with 30/30 prelink, 0 FP/SIMD, 2.54 MiB FAT16 free and boot directly on green-locked HA2A1PT2.

### Completion criteria {#packaging-completion}

- Prelink preserves 30/30 original Apple executables with 0 FP/SIMD and 0 new \_\_mod\_init\_func.
- Signed 100,663,296 B boot\_a image passes avbtool verify\_image and flash\_verified\_boot.py admission.

### Current limits {#packaging-limits}

- One-command from-scratch packaging still requires local macOS/WSL toolchains and owner-supplied OS/firmware blobs.

### Next action {#packaging-next_action}

- Keep FAT16 loader path pinned to EFI/BOOT/BOOTAA64.EFI and stock AVB props/salt in all packager scripts.

### Evidence {#packaging-evidence}

- `device`: [AVB verify\_image rc=0, 30/30 prelink, 0 FP/SIMD, full-image readback verified on HA2A1PT2.](https://github.com/zenkernelsam/UniXNU_elden/blob/deae6cba9921e107da832b3ae604c9ab1d20338e/docs/REPRODUCIBILITY.md)
  Command: <code>python tools/device/flash_verified_boot.py --write boot-signed-h18d-110g-120hz-pen.img</code>. Revision: `d18e7f47c5d35369f9cd37449c9865dca97db0cd`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- USB-CDC console \(1209:7004 / ELDEN-XNU\), Gunyah early watchdog, SDAM fastboot autoreturn and flash\_verified\_boot.py.

### Configuration {#diagnostics-configuration}

- elden-gop-console, elden-usb-debug, elden-debug-session, elden-return-fastboot, elden-autoreturn=900, elden-panic-delay=180.

### Procedure {#diagnostics-procedure}

- Capture live console via tools/device/elden\_usb\_console.py --listen --expect-session &lt;id&gt;, verify clean fastboot return, restore Stock boot\_signed.img via flash\_verified\_boot.py and run 4 standalone ADB checks.

### Development findings {#diagnostics-findings}

- USB-CDC console logging, session-bound fastboot RPC, 180s panic-wait autoreturn, verified delta/full boot\_a flashing and Stock green-lock recovery verified across dozens of live sessions.
- Documented locked-bootloader LUN4 GPT boot\_a unbootable-bit \(0xf7 -&gt; 0x77\) surgical recovery using pre-flash lun4-main-before.bin via EDL 9008.

### Completion criteria {#diagnostics-completion}

- Session-bound USB-CDC logs, fastboot autoreturn and full-SHA Stock Android green-lock recovery work on every trial.

### Current limits {#diagnostics-limits}

- Pre-CDC early boot messages appear only on GOP screen until USB-CDC enumerates.

### Next action {#diagnostics-next_action}

- Maintain strict post-test Stock green-lock restore and 4-ADB check discipline.

### Evidence {#diagnostics-evidence}

- `device`: [2.27 MB \(32,853 lines\) live USB-CDC capture saved; clean fastboot return and Stock Android green-lock restore verified.](https://github.com/zenkernelsam/UniXNU_elden/blob/deae6cba9921e107da832b3ae604c9ab1d20338e/docs/CURRENT-STATUS.md)
  Command: <code>python tools/device/elden_usb_console.py --listen --expect-session 3823dc65bea358ad</code>. Revision: `d18e7f47c5d35369f9cd37449c9865dca97db0cd`.

</div>
