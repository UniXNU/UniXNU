# Xiaomi Pad 5 Pro 5G \(enuma\)

[wh1stl3/UniXNU-enuma](https://github.com/wh1stl3/UniXNU-enuma)

<div v-pre>

Xiaomi Pad 5 Pro 5G \(enuma, SM8250-AC / Snapdragon 870\) running iPadOS 17.7.11 \(21H461, arm64, 4 KiB page\) with persistent UFS 3.1 root, 120 Hz DPU+UBWC4, NativeMetal Adreno 650, QCA6390 Wi-Fi/BT, 8x CS35L41 audio, NT36523 touch, SLPI sensors, Venus HW decode, App Store/iCloud, and Camera Phase 1/2 capture.

Source record: [porting.toml](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/porting.toml), `a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf`.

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
| [cellular](#cellular) | `device-verified` |

## Configuration {#configuration}

`device-verified`

Components: `XnuPrelink`.

### Hardware and dependencies {#configuration-inputs}

- board.toml
- configs/enuma\_ufs\_boot.toml
- dts/enuma.dts
- UniXNU-sm8250-common@166235ec

### Configuration {#configuration-configuration}

- schema\_version = 2
- os\_profile = ipados-17.7.11-21H461
- size\_mib = 172
- enuma-camera=2
- vt-direct=1

### Procedure {#configuration-procedure}

- Validate format-2 board metadata, DTB inputs, and component dependency coverage via porting-record.py and bk check inputs.

### Development findings {#configuration-findings}

- Board configuration, SM8250-AC DTS overlays, and iPad7,1 \(21H461\) identity parameters boot stably to persistent desktop.

### Completion criteria {#configuration-completion}

- Board boots reproducibly to SpringBoard with full hardware identity and zero prelink errors.

### Current limits {#configuration-limits}

- Some legacy ramdisk fields remain in board.toml for compatibility with the upstream template; active UFS builds use configs/enuma\_ufs\_boot.toml and profiles/enuma/profile.json.

### Next action {#configuration-next_action}

- Align board.toml relative unixnu path and consolidate legacy ramdisk defaults once Layer 2 CI packaging is wired.

### Evidence {#configuration-evidence}

- `device`: [Current 21H461 UFS boot image \(174.09 MiB\) verified end-to-end on enuma hardware.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/goal-bili-4k-camera-20261228-observation.md)
  Command: <code>python3 scripts/porting-record.py check --device /mnt/d/Code/PortingiOS/enuma/UniXNU-enuma</code>. Revision: `c65cbf475d64a500cfbbf7db89c17fe5e486da11`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- wh1stl3/uefi-enuma
- proprietary-files.txt

### Configuration {#firmware-configuration}

- Platforms/Xiaomi/enumaPkg/enuma.dsc
- SILICIUM\_UEFI.fd
- RamoopsLogLib 0xB03F0000 ULOG v2

### Procedure {#firmware-procedure}

- Build Mu-Silicium enumaPkg UEFI firmware and chainload XNU payload via DarwinBoot using fastboot boot.

### Development findings {#firmware-findings}

- UEFI boots consistently into DarwinBoot, exposes GOP framebuffer, and preserves ULOG v2 crash snapshots.

### Completion criteria {#firmware-completion}

- UEFI initializes SM8250-AC, passes device tree and memory map to XNU, and boots cleanly via fastboot boot.

### Current limits {#firmware-limits}

- Formal boot\_a flashing is deferred pending explicit authorization; daily testing uses fastboot boot.

### Next action {#firmware-next_action}

- Recompile SILICIUM\_UEFI.fd with RamoopsLogLib ULOG snapshot support for rare early-boot fastboot fallback forensics.

### Evidence {#firmware-evidence}

- `device`: [Booted cleanly via DarwinBoot into iPadOS 17.7.11 desktop with zero firmware faults.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/goal-120hz-ufs-bt-prox-20261228-observation.md)
  Command: <code>fastboot -s &lt;serial&gt; boot out/current/bootimg-0.bin</code>. Revision: `c65cbf475d64a500cfbbf7db89c17fe5e486da11`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`, `ArmDTPlatform`.

### Hardware and dependencies {#cpu-inputs}

- UniXNU-sm8250-common@166235ec
- docs/sm8250-ac-opp-thermal-diff.md

### Configuration {#cpu-configuration}

- 8-core Kryo 585 SMP
- GICv3
- PSCI idle/sleep
- 52/1 mach\_timebase\_info compatibility

### Procedure {#cpu-procedure}

- Bring up all 8 CPU cores with GICv3 interrupts, dynamic CPUfreq governor, and PSCI idle states.

### Development findings {#cpu-findings}

- All 8 cores online with responsive DVFS ramp and screen-off power floor reduction; 2-strike BG CPUMON curbs runaway background daemons.

### Completion criteria {#cpu-completion}

- 8-core SMP boots stably, handles interrupts, scales frequencies, and wakes reliably from screen-off sleep.

### Current limits {#cpu-limits}

- Full SoC-level deep CX/MX collapse below PSCI standby remains future optimization.

### Next action {#cpu-next_action}

- Continue profiling screen-off idle current against OEM Android baseline.

### Evidence {#cpu-evidence}

- `device`: [Stable 8-core execution over 34-minute run \(7,724 flips, 2 expected boot crashes, 0 runtime crashes\).](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/goal-120hz-ufs-bt-prox-20261228-observation.md)
  Command: <code>python scripts/enuma_autotest.py</code>. Revision: `c65cbf475d64a500cfbbf7db89c17fe5e486da11`.

## Memory and DMA {#memory}

`device-verified`

Components: `ArmDTPlatform`, `SoftwareAES`.

### Hardware and dependencies {#memory-inputs}

- 8 GiB LPDDR5
- 4 KiB XNU page configuration
- docs/goal-bili-4k-camera-20261228-observation.md

### Configuration {#memory-configuration}

- dram\_size = 0x200000000
- vm\_compressor = 2
- validation\_disables = 0x11060
- 4K compressor pool tuning

### Procedure {#memory-procedure}

- Adopt full 8 GiB LPDDR5 map, enable VM compressor with 4 KiB page thresholds, and protect core daemons \(amfid\) from Jetsam.

### Development findings {#memory-findings}

- COM4 vm reports pg=4096, comp\_pool=7511998464, thr=200/80, free\_tgt=8000; sustained Bilibili HD + Douyin runs stay at avail=5.04-5.12 GiB, wire=0.87-0.88 GiB.

### Completion criteria {#memory-completion}

- 4 KiB kernel memory watermarks and compressor pool operate cleanly under multi-app video workloads.

### Current limits {#memory-limits}

- Isolated historical wire spike was not reproduced; COM4 gpu keeps live BO\_OWN/BO\_MEM/IMP\_MEM diagnostics.

### Next action {#memory-next_action}

- Monitor memory watermarks during Camera Phase 3 streaming.

### Evidence {#memory-evidence}

- `device`: [pg=4096 comp\_pool=7511998464 thr=200/80 free\_tgt=8000; avail=5.04-5.12 GiB during video stress.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/goal-bili-4k-camera-20261228-observation.md)
  Command: <code>COM4 vm</code>. Revision: `c65cbf475d64a500cfbbf7db89c17fe5e486da11`.

## Storage and root {#storage}

`device-verified`

Components: `ShengUfs`, `RamBlock`, `VirtioMmioBlock`, `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- SM8250-AC UFS 3.1
- docs/persistent-boot-slot-plan.md

### Configuration {#storage-configuration}

- 31-slot zero-copy concurrent queue
- 768 KiB bounce cap
- persistent userdata APFS root

### Procedure {#storage-procedure}

- Mount verified persistent OS root and writable Data overlay directly on internal UFS 3.1 with 31-slot zero-copy transfers.

### Development findings {#storage-findings}

- Verified zero-copy UFS operation \(zc=1383/31, pk=8, sense=0x0\) across cold boots, app launches, and video playback.
- Wave 2 \(\#39\) upgraded to cross-thread 31-slot async pool + GICv3 SPI 297 level-high IRQ completion + concurrent write path \(zero-copy 54,172 ops, 51,845 IRQs, 13,783 ZC writes, pkb=7, slp=5,820, bnc=1, sense=0x0\).
- Wave 2 \(\#46\) fixed enumaUfsDmeGet HCS \(0x30\) polling \(UFS\_LINK mask=0x1f txG=3 rxG=3 lanes=2 hs=2 wb=0 ia=0x0\) and shipped true non-blocking async read/write callbacks on both NativeUfsBlock and NativeRamBlock disk1 userdata \(2/2 cold boots: r=341560/293084 w=33749/8188 err=0 pk=31 sense=0x0 irq/op=0.946/0.920&lt;=1.0x; UFS\_BENCH seq1=601.1MB/s +15.6%\).

### Completion criteria {#storage-completion}

- Persistent UFS root, writable Data overlay, DME\_GET link telemetry, and non-blocking 31-slot async read/write callbacks verified across 2/2 consecutive cold boots with zero SCSI sense errors.

### Current limits {#storage-limits}

- Cross-boot LaunchServices .csstore persistence over /Applications bindfs remains open under ISSUES.md \#7.

### Next action {#storage-next_action}

- Keep ls\_opt=1 safe default until lsd recognizes /Applications bindfs volume across boots.

### Evidence {#storage-evidence}

- `device`: [UFS\_LINK mask=0x1f txG=3 rxG=3 lanes=2 hs=2 wb=0 ia=0x0; UFS\_ASYNC en=1 r=341560/293084 w=33749/8188 err=0 pk=31 sense=0x0 irq/op=0.946/0.920; seq1=601.1MB/s.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/wave2-3-ufs-pso-boot-cam-20261229-observation.md)
  Command: <code>COM4 ufs &amp;&amp; COM4 ufs-bench</code>. Revision: `31e6c1734e4cb02ebfd89fc57374657b7270a516`.
- `device`: [UFS zc=1383/31 sense=0x0 with zero I/O errors across multi-app playback.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/goal-bili-4k-camera-20261228-observation.md)
  Command: <code>COM4 ufs</code>. Revision: `c65cbf475d64a500cfbbf7db89c17fe5e486da11`.
- `device`: [UFS hci=0x300 hw=0x40020000 fua=0 s35=389/0 sense=0x0 rv=1180/550 zc=54172/31 pk=4 irq=1/51845 slp=5820 pkb=7 wzc=13783 bnc=1.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/wave2-ufs-async-20261228-observation.md)
  Command: <code>COM4 status</code>. Revision: `b26a3189c84889f71f940f800835900fa0c064a5`.

## Display {#display}

`device-verified`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#display-inputs}

- MDSS DPU 6.0
- KTZ8866 backlight
- Venus 5.x HW decode
- PM8008 + OV8856/OV50C40

### Configuration {#display-configuration}

- 1600x2560 @ 120 Hz
- UBWC 4.0 direct scan
- adaptive 60/30 Hz idle drop
- vt-direct=1
- enuma-camera=2

### Procedure {#display-procedure}

- Drive DPU 6.0 zero-copy direct scan with UBWC 4.0, KTZ8866 PWM/I2C backlight, Venus WC/NC HFI queues with broadcast dc civac, and Camera Phase 1/2 RAW10 capture.

### Development findings {#display-findings}

- Zero DPU misses \(mfail=0, fmt0/fmt1=0xfa0000\); cold-start Bilibili HD plays 900/900 frames at 30 fps with zero green frames; Camera Phase 2 captures real OV8856 RAW10 frames \(pkts=1234, ecc=0, crc=0, bytes=2467008, fsr=0x0\); Camera C5 EnumaCamera IOUserClient and C6 enuma-camerad CMIOExtension are connected by mediaserverd on device \(r0=0x1f\).
- Wave 3 C7 enuma\_cam\_hook.dylib verified on unlocked device: CAM\_C5 svc=1 ops=0x01020002 st=0 seq=0 r0..3=0x1f,0x0,0x0,0x0 r4..7=0x23,0x0,0x0,0x1 \(IOServiceOpen rc=0, BWFigCaptureDeviceVendor loaded, \_handleCMIOExtensionDevicesChangedNotification: hooked\).
- Wave 1 \(\#52\) fixed lock/unlock 120 Hz Apple Logo flicker via idempotent enumaUbwcStore, native\_adreno\_ensure\_ubwc\_companion, slot eviction cleanup, and clearBootFramebufferOnce \(25/25 host C tests ASan+UBSan PASS; 5x lock/unlock + 12 home swipes keep map=6, boot=2, all 3 slots +0x14000 UBWC offset, mfail=0, GPU\_REC n=0, CRASH=2\).
- Wave 3 \(\#34, \#31\) hardened DFPS concurrency \(atomic init\_state + faulted fail-closed -5\) and wired enuma\_dfps\_auto\_tick\(\) with 10 Hz heartbeat filtering \(auto to60=47/to120=46, rb=0, exact 60.00/120.02 Hz, video hold 120 Hz, static -84 vs -119 mA &amp; -11 mA steady\); Venus defaults to OPP3 \(444 MHz MVS0\) with 4 MiB output buffer, passing real 3840x2160@60fps H.264 High@5.2 playback \(dpb=10/12591104, opb=8/12533760, smmu=0, err=0x0, VT\_DIRECT 2170/2175=99.77%, 113.1 fps, CRC32 0xe5e1e667 zero green frames\).

### Completion criteria {#display-completion}

- 120 Hz display, backlight sleep/wake, H.264/HEVC HW decode, Camera Phase 1/2 capture, and C5/C6 CMIOExtension registration all verified on device.

### Current limits {#display-limits}

- C7 Camera.app built-in device binding/photo save and 60fps/4K60 user video acceptance remain open in ISSUES.md.

### Next action {#display-next_action}

- Investigate \_updateCMIOExtensionDevices and cs\_getBackingsForBuiltInAndExternalCameras on 21H461 for Camera.app built-in front camera binding \(\#22\).

### Evidence {#display-evidence}

- `device`: [Wave 3 \(174.08 MiB\): DFPS auto to60=47/to120=46 rb=0 \(60.00/120.02 Hz, -84 vs -119 mA\); 4K60 H.264 High@5.2 OPP3 444 MHz opb=8/12533760 smmu=0 err=0x0 VT\_DIRECT 2170/2175=99.77% 113.1fps CRC32=0xe5e1e667.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/2026-12-31-4k-wave3-dfps-auto-coldstart-4k60-observation.md)
  Command: <code>COM4 dfps &amp;&amp; COM4 venus &amp;&amp; COM4 snap</code>. Revision: `cd97381d3f05a73ebce63a6dda6eedf137607ec2`.
- `device`: [flips 411-&gt;1457, map=6, boot=2, slots 0xca014000/0xcc014000/0xce014000 \(+0x14000 UBWC\), fmt0/fmt1=0xfa0000, mfail=0, GPU\_REC n=0, CRASH=2.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/wave1-display-flicker-landscape-20261229-observation.md)
  Command: <code>COM4 dpu (5x lock/unlock + 12 home swipes)</code>. Revision: `62fd2a6652eda42ac10b6b94d1cf05dcadecb417`.
- `device`: [CAM st=6 front=0x885a rear=0x565043 bytes=2465856 fsr=0x0; CAM\_C5 svc=1 r0..3=0x1f,0x0,0x0,0x0 r4..7=0x23,0x0,0x0,0x1.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/wave3-thermal-sched-cam-c7-20261228-observation.md)
  Command: <code>COM4 cam</code>. Revision: `c774355d81bf920243c8b6de24cc5e3618cd81b1`.
- `device`: [Zero green frames \(900/900\), DISP\_SWAP dir9=2034 sw=2035, CAM\_CAP st=7 pkts=1234 ecc=0 crc=0 bytes=2466624 fsr=0x0.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/goal-bili-4k-camera-20261228-observation.md)
  Command: <code>COM4 cam &amp;&amp; COM4 dpu</code>. Revision: `c65cbf475d64a500cfbbf7db89c17fe5e486da11`.

## Input {#input}

`device-verified`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#input-inputs}

- Novatek NT36523
- SPMI v5 PIC buttons
- SLPI/SSC
- AMS TCS3701
- docs/nt36523-touch-survey.md

### Configuration {#input-configuration}

- PDC pin 73 INTID 585
- SPMI v5 INTID 513
- SLPI IPCC INTID 261
- ashd orientation client

### Procedure {#input-procedure}

- Deliver interrupt-driven multi-touch, hardware power/volume keys, SLPI accel/gyro orientation, and TCS3701 proximity/ALS to iPadOS HID.

### Development findings {#input-findings}

- SENSOR st=11 PROX hid=1/0 mode=0, accurate 4-way orientation via ashd seqlock cache, and zero polling during screen-off sleep.

### Completion criteria {#input-completion}

- Touch, physical buttons, auto-rotation, ALS, and proximity sensor are all interrupt-driven and device-verified.

### Current limits {#input-limits}

- Portrait 800pt 4-row standard iPad keyboard is device-verified; landscape 1280pt and .?123/Emoji switching re-check remain noted in ISSUES.md \#38.

### Next action {#input-next_action}

- Confirm landscape 1280pt and .?123/Emoji switching on device, then close ISSUES.md \#38.

### Evidence {#input-evidence}

- `device`: [SENSOR st=11 PROX hid=1/0 mode=0; ORIENT\_OK 1/3/auto rc=0.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/goal-120hz-ufs-bt-prox-20261228-observation.md)
  Command: <code>COM4 sensor &amp;&amp; COM4 orient 1</code>. Revision: `c65cbf475d64a500cfbbf7db89c17fe5e486da11`.

## GPU {#gpu}

`device-verified`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#gpu-inputs}

- Adreno 650
- wh1stl3/NativeMetal feat/enuma-a650 @ edba70a
- 7,642 precompiled air-cache.nmpack entries \(fmt\_ver=13, cabi\_ver=6, chip\_id=0x06050002\)

### Configuration {#gpu-configuration}

- GPU LLCC mode=2
- GPU IFPC en=0 fto=0
- gpu-owned-coherent=1
- gpu-bo-contig=64
- UBWC 4.0 rotated logical twin
- pso-v2 disk cache enabled
- BO\_MEM ledger

### Procedure {#gpu-procedure}

- Initialize Adreno 650 via ZAP/GMU, run zero-Vulkan NativeMetal frontend with UBWC 4.0 scanout twins, pso-v2 disk cache, and precompiled shader cache.

### Development findings {#gpu-findings}

- Unlocked 2560x1600 home/CC hits 119.9 fps \(p50=8.33 ms, j16=0, j33=0\) landscape and 118.3 fps portrait; GPU\_REC=0, fsr=0x400, idle drops to lvl=1, BO\_MEM live=38M.
- NativeMetal 6fef6f2 restores TPL1 &\#123;Z,X,Y,ONE&\#125; swizzle for 2-plane YCbCr 420v/420f/P010 \(MTLPixelFormat 540/543\), eliminating App Store screenshot magenta/green cast \(user-confirmed\).
- Wave 1 \(\#53\) restored useRotPhys in \_packA740Descriptor, gated rotWritable UBWC4 strip/evict, guarded RO self-copy in nm\_v2\_init\_gpu\_rot\_logical\_from\_phys, and relaxed needRotFlush in wh1stl3/NativeMetal 4f24e00 \(test\_pso\_sds\_roundtrip ASan+UBSan PASS, orient 3 VIG0=0xca014000 map=6 mfail=0 GPU\_REC n=0 CRASH=2; visual pixel check pending human eye check\).
- Wave 2 \(\#47\) fixed A650 CP\_LOAD\_STATE6\_GEOM/FRAG indirect shader VA relocation in NativeMetalPsoCache.hpp \(kFormatVersion=2, fail-closed checks\) and re-enabled pso-v2 disk cache by default on A650 in wh1stl3/NativeMetal edba70a \(CDHash=4edfe7df3b2a71ff998025b5e49daca8bbd81775, 2/2 consecutive cold boots PASS: GPU\_REC n=0, rbbm=0x1, zero SpringBoard/backboardd crash\).

### Completion criteria {#gpu-completion}

- Full 120 Hz Metal UI acceleration and A650 pso-v2 disk cache verified across portrait/landscape and 2/2 consecutive cold boots with zero GPU recovery faults.

### Current limits {#gpu-limits}

- NativeMetal is maintained in wh1stl3/NativeMetal \(feat/enuma-a650\) and staged locally as an addon bundle.

### Next action {#gpu-next_action}

- Verify 4K/60fps video playback color/perf and continue monitoring GPU BO ledger during Camera Phase 3.

### Evidence {#gpu-evidence}

- `device`: [NativeMetal edba70a \(pso-v2 enabled\): Boot \#1 GPU\_REC n=0 GPU\_JOB n=1096 long=0 max=5678; Boot \#2 GPU\_REC n=0 rbbm=0x1 GPU\_JOB n=230 long=0 max=6794 flips=205 mfail=0.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/wave2-3-ufs-pso-boot-cam-20261229-observation.md)
  Command: <code>COM4 gpu (2/2 consecutive cold boots)</code>. Revision: `31e6c1734e4cb02ebfd89fc57374657b7270a516`.
- `device`: [NativeMetal 4f24e00 \(CDHash=6eae9ecacfeb0e45a5fed55197031e5d86e0a2a8, bootimg 174.09 MiB\): orient 3 VIG0=0xca014000, map=6, mfail=0, fmt0/fmt1=0xfa0000, GPU\_REC n=0, CRASH=2 \(visual pixel check pending human eye\).](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/wave1-display-flicker-landscape-20261229-observation.md)
  Command: <code>COM4 orient 3 &amp;&amp; COM4 dpu</code>. Revision: `62fd2a6652eda42ac10b6b94d1cf05dcadecb417`.
- `device`: [L1\_1st 119.9 fps p50=8.33ms j16=0 j33=0; GPU\_REC=0 fsr=0x400 GPU\_MEM credit\_ok=2156 err=0.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/goal-120hz-ufs-bt-prox-20261228-observation.md)
  Command: <code>python scripts/enuma_autotest.py</code>. Revision: `c65cbf475d64a500cfbbf7db89c17fe5e486da11`.
- `device`: [enuma-ufs-ia=0 irq/op=0.94 \(zc=30589/irq=28870\); UFS\_BENCH ok=1 seq1=520.1MB/s seq8=678.0MB/s r4k1=12380IOPS\(80us\) r4k16=70495IOPS\(275.3MB/s\); boot COM4\_READY=22.6-29.8s FLIP\_4=72.9s.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/wave1-3-20261228-observation.md)
  Command: <code>COM4 ufs-bench &amp;&amp; COM4 boot-timing</code>. Revision: `1326afaa8b95544e80293d94dbf4f7ecebad520b`.
- `device`: [NativeMetal 6fef6f2 pm4\_a650\_test PASS; App Store static screenshot colors restored \(user-confirmed\); GPU err=0 rc=0.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/wave1-ycbcr-swizzle-20261228-observation.md)
  Command: <code>fastboot boot out/current/bootimg-0.bin</code>. Revision: `53b3d64fdd64e035920cda2949bf5ed437bef645`.

## Network {#network}

`device-verified`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#network-inputs}

- QCA6390 Wi-Fi/BT
- 40 MiB COH\_WB O\(1\) slab
- proprietary-files.txt

### Configuration {#network-configuration}

- QCA6390 PCIe0
- 40 MiB slab pool
- BT UART + AirPods audio support

### Procedure {#network-procedure}

- Bring up QCA6390 Wi-Fi over PCIe with O\(1\) slab DMA buffers and QCA6390 Bluetooth HCI stack for audio/AirPods.

### Development findings {#network-findings}

- Wi-Fi delivers \~350-410 Mbps TCP throughput with zero txdrop/cb6\_fsr faults; BT st=2 lext=501 drop=0 verified with audio routing.

### Completion criteria {#network-completion}

- Wi-Fi association, sustained TCP throughput, App Store/iCloud networking, and Bluetooth audio all verified on device.

### Current limits {#network-limits}

- AirDrop/AWDL remain future ecosystem enhancements \(ISSUES.md \#34\).

### Next action {#network-next_action}

- Maintain zero-regression monitoring during ongoing Wave 2/3 testing.

### Evidence {#network-evidence}

- `device`: [BT st=2 drop=0; Wi-Fi active with cb6\_fsr=0x400 and zero packet drops.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/goal-bili-4k-camera-20261228-observation.md)
  Command: <code>COM4 bt &amp;&amp; COM4 wifi</code>. Revision: `c65cbf475d64a500cfbbf7db89c17fe5e486da11`.

## Audio {#audio}

`device-verified`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#audio-inputs}

- 8x Cirrus Logic CS35L41
- Halo DSP
- Bolero TX Macro DMIC

### Configuration {#audio-configuration}

- Q30/Q12 120/200 Hz HPF
- -6 dBFS soft limiter
- TDM 4-way audio\_spin rotation

### Procedure {#audio-procedure}

- Drive 8x CS35L41 smart amps with Halo DSP firmware, HPF/DRC excursion guard, 4-way channel rotation, and DMIC capture.

### Development findings {#audio-findings}

- AUDIO 8/8 HALO active on device; EnumaAudioGuard and EnumaAudioSpin pass 18/18 ASan+UBSan host tests and follow orientation commands accurately.

### Completion criteria {#audio-completion}

- 8-speaker output and DMIC input operate reliably on device with zero DSP faults.

### Current limits {#audio-limits}

- Final subjective ear verification for resonant distortion \(\#4\) and stereo rotation direction \(\#17\) remain open in ISSUES.md.

### Next action {#audio-next_action}

- Collect user ear-check feedback on HPF cutoff and audio\_spin polarity.

### Evidence {#audio-evidence}

- `device`: [AUDIO 8/8 HALO active with zero amp faults during multi-app video playback.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/goal-bili-4k-camera-20261228-observation.md)
  Command: <code>COM4 audio</code>. Revision: `c65cbf475d64a500cfbbf7db89c17fe5e486da11`.

## Power {#power}

`device-verified`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#power-inputs}

- PM8150B PD PHY
- BQ25970 charge pump
- AppleSmartBattery
- PerfPowerServices

### Configuration {#power-configuration}

- Battery safety cutoff 25%
- SPMI v5 INTID 513
- Auto-lock/wake
- PD PHY INT\_EN\_SET

### Procedure {#power-procedure}

- Expose native AppleSmartBattery telemetry, handle PM8150B USB-C/PD interrupts, auto-lock screen timeout, and power-button wake.

### Development findings {#power-findings}

- Device reports accurate SOC/voltage/current/temperature \(BATT 100% 4463 mV\), charges steadily while sleeping \(+280 mA avg\), and wakes reliably.
- Wave 3 \(\#40\) adds 6-tier smooth thermal with 500ms +/-1 OPP GPU glider, EnumaSchedPolicy.h, and EnumaCpuFreq heavy\_framing; idle Prime drops from 3187 MHz to 844..960 MHz \(CPU \~12C cooler, GPU \~8C cooler, 25/25 TSENS valid\).
- Wave 3 \(\#66\) tuned Thermal L1/L2 \(78/73C, 82/77C\), launch\_boost renewal \(u2\_pm&gt;=850\), launch\_boost compute\_burst hold, and enuma-ap-seq=1 \(VM\_BEHAVIOR\_SEQUENTIAL\) + enuma\_fp\_cs\_us timing, reverting negative-gain 64K FairPlay prefill to 32K; Douyin BOOT2 cold start dropped 13.53s -&gt; 11.79s \(-12.9%\), 8-swipe reached 106.9 fps \(jank33=1\), and r3 BOOT1/BOOT2 ran th=0 isolating fault\_us=3.41-4.41s, cs\_us=0.20s, dec\_us=0.14s, non-FairPlay=8.81-8.87s.
- \#20 PD 3.0 9V OVP &amp; fast-replug fix: decoupled PMIC\_USBIN\_ADAPTER\_ALLOW \(0x60=0x03 5V\_TO\_9V, never 12V\) from HVDCP\_AUTO with write+readback enforcement before any &gt;5V Fixed/PPS RDO \(safe 5V fallback on failure\), added enuma\_pd\_replug\_fsm \(1-tick reset on wall adapters for &lt;3s replug, 2-tick debounce on PC USB\), cleared RX\_ACKNOWLEDGE on disable, and exposed read-only allow/il/opt1/settled/ov/uv/susp diagnostics on COM4 BATT\_SMB5 \(verified live on PC USB: allow=0x03 il=0x00 opt1=0x18 ov=0 uv=0 susp=0, BATT\_PD tx=0 rx=0 irq=0x00\).

### Completion criteria {#power-completion}

- Battery telemetry, auto-lock/wake, charging safety gates, and thermal monitoring are verified on device.

### Current limits {#power-limits}

- Physical PPS/Xiaomi proprietary fast-charge adapter verification remains open in ISSUES.md \#20.

### Next action {#power-next_action}

- Collect user AnTuTu/Geekbench/3DMark baseline and wire tg-iso/sched-prim leaf objects if needed.

### Evidence {#power-evidence}

- `device`: [BOOT2 Douyin cold start best 11.79s \(-12.9% vs 13.53s\), 8-swipe 106.9fps jank33=1; r3 BOOT1/BOOT2 th=0: fault\_us=3.41-4.41s, cs\_us=0.20s, dec\_us=0.14s, non-FP=8.81-8.87s, VT\_DIRECT 100%.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/2026-12-31-4k-wave3-dfps-auto-coldstart-4k60-observation.md)
  Command: <code>COM4 prof &amp;&amp; COM4 dfps &amp;&amp; COM4 batt</code>. Revision: `fd5e5e0c3941444a9b88d0bbb182c3bc51255a2d`.
- `device`: [Wave 1 \(174.08 MiB\): 32K kernel stack, gpu-binding diag=0, stripped -v/serial=3, Venus 192B probe dc civac, DDR 960ms hold \(votes=4 active=0\), Wi-Fi 564+throttle=2, idle GPU lvl=1 m\_ma=0.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/4k-perf-proving-ground-wave1-20261230-observation.md)
  Command: <code>COM4 prof &amp;&amp; COM4 status &amp;&amp; COM4 batt</code>. Revision: `7f0a14f6653d342c57292241f87533f838df07ab`.
- `device`: [TEMP active=1 th=0 v0=0xffff v1=0x1ff; idle CPU=1075/710..1056/844..960 L3=1017 T=36/32/26; BATT 100% 0 mA.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/wave3-thermal-sched-cam-c7-20261228-observation.md)
  Command: <code>COM4 temp</code>. Revision: `3b3f0fb957020e7591bc7f657067292f7247a879`.

## Image assembly {#packaging}

`device-verified`

Components: `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#packaging-inputs}

- profiles/enuma/profile.json
- profiles/enuma/overlay-manifest.json
- scripts/assemble\_rootfs\_overlay.py

### Configuration {#packaging-configuration}

- payload size\_mib = 172
- bootimg-0.bin &lt;= 176 MiB
- 4 KiB Mach-O signing
- owner-trust-nativemetal.bundle

### Procedure {#packaging-procedure}

- Assemble kernel, NGPUADD2 userland addon, 7,645-entry shader cache, and owner trustcache via buildkit into out/current/bootimg-0.bin.

### Development findings {#packaging-findings}

- Clean repeatable image is 174.09 MiB &lt;= 176 MiB soft cap with 14.01 MiB free inside the FAT32 payload volume.

### Completion criteria {#packaging-completion}

- Reproducible buildkit pipeline outputs verified bootimg-0.bin with Layer 1 zero-proprietary CI gate.

### Current limits {#packaging-limits}

- Layer 2 GitHub Actions package.yml still needs alignment with buildkit and external IPSW/OTA inputs \(tracked in D14\).

### Next action {#packaging-next_action}

- Verify zero-growth packaging when adding Camera Phase 3 C5/C6/C7 binaries.

### Evidence {#packaging-evidence}

- `device`: [out/current/bootimg-0.bin = 174.09 MiB \(&lt;= 176 MiB\) booted cleanly to desktop.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/goal-bili-4k-camera-20261228-observation.md)
  Command: <code>ls -lh out/current/bootimg-0.bin</code>. Revision: `c65cbf475d64a500cfbbf7db89c17fe5e486da11`.
- `host`: [28/28 host C11 ASan+UBSan unit tests pass with -Wall -Wextra -Werror \(incl. test\_cs4k\_cache, test\_ubwc\_slots, test\_ufs\_queue, test\_camera, test\_baseband, test\_gnss\_loc\).](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/scripts/run_host_c_tests.sh)
  Command: <code>bash scripts/run_host_c_tests.sh</code>. Revision: `7f0a14f6653d342c57292241f87533f838df07ab`.

## Diagnostics {#diagnostics}

`device-verified`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#diagnostics-inputs}

- USB CDC COM4
- RamoopsLogLib 0xB03F0000
- EnumaFrameTrace

### Configuration {#diagnostics-configuration}

- COM4 autotest + BIN1 CRC32
- COM4 cam/gpu/vm/ufs/batt/orient/snap/uefi-log

### Procedure {#diagnostics-procedure}

- Expose non-blocking USB CDC control plane for telemetry, screenshots, orientation overrides, automated swipe benchmarks, and crash recovery snapshots.

### Development findings {#diagnostics-findings}

- All telemetry, screenshot capture, orientation switches, and 4-track frame tracing work reliably across long soak runs.

### Completion criteria {#diagnostics-completion}

- Full headless on-device verification and regression tracking operate over COM4.

### Current limits {#diagnostics-limits}

- COM4 uefi-log requires updated SILICIUM\_UEFI.fd to populate live early-boot snapshots \(ISSUES.md \#21\).

### Next action {#diagnostics-next_action}

- Extend COM4 cam telemetry to report C5 stream seq, AE exposure/gain, and C6 daemon status in Wave 3.

### Evidence {#diagnostics-evidence}

- `device`: [All read-only diagnostic commands responsive with zero crashes.](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/goal-bili-4k-camera-20261228-observation.md)
  Command: <code>COM4 gpu &amp;&amp; COM4 vm &amp;&amp; COM4 cam</code>. Revision: `c65cbf475d64a500cfbbf7db89c17fe5e486da11`.

## cellular {#cellular}

`device-verified`

### Hardware and dependencies {#cellular-inputs}

- SDX55M PCIe2
- Sdx55Mhi.c
- Sdx55Rmtfs.c
- Sdx55QmiLoc.c
- Sdx55QmiWms.c
- EnumaBbPdp.cpp
- EnumaCommCenterBridge.cpp
- EnumaCommCenterPdp.cpp

### Configuration {#cellular-configuration}

- enuma-baseband=1 enuma-bb-cc=1 \(active baseband verification baseline; Mav20 removed\)

### Procedure {#cellular-procedure}

- Bring up SDX55M via PMX55 HARD\_RESET + Sahara/MHI/AMSS M0 + TFTP + QRTR v2, run CommCenter Mav16 baseline with OEM IPv4v6 dual-stack fallback and dynamic 5G/4G status bar hook driven by hw.enuma\_bb\_rat.

### Development findings {#cellular-findings}

- Stage 1 closed live \(DMS 5-&gt;0 ONLINE, 5G NR SA nas\_reg=1/1/12 &amp; LTE nas\_reg=1/1/8, 46 QMI services, GNSS zero regression\). Stage 2 closed live on both standalone pdp\_ip0 and CommCenter OEM IPv4v6 dual-stack \(user speedtest: IPv6 318.67 Mbps DL / 25.72 Mbps UL at 55.0 ms / 5.77 ms jitter; IPv4 203.48 Mbps DL / 22.02 Mbps UL at 32.0 ms / 7.70 ms jitter; Safari and Bilibili HD working\). Stage 3A CommCenter integration closed live on Mav16 \(J121AP / iPad7,2\) with dynamic 5G/4G status bar icon via libenuma\_bb\_sb\_hook.dylib + read-only sysctl hw.enuma\_bb\_rat \(rat=12/478, p=10, zero disk I/O, zero SpringBoard crashes; user confirmed 5G icon\). Stage 4 WMS initialization verified \(COM4 wms: 0x38/0x5c/0x5d/0x43 all e0, product/sms=1 enabled with zero crashes\).

### Completion criteria {#cellular-completion}

- 5G NR SA registration, OEM IPv4v6 dual-stack high-speed data plane \(Safari + Bilibili HD\), dynamic kernel-RAT-driven 5G/4G status bar icon, COM4 wms diagnostic command, and host ASan+UBSan suites \(PASS=39 FAIL=0\) verified.

### Current limits {#cellular-limits}

- 5G SA SMS requires secondary QMAP mux pdp\_ip1 \(ims APN\) + IPsec ESP + SIP IMS registration for SMS \(COM4 wms=9/14 unchanged on incoming MT test SMS\). Personal Hotspot requires CarrierBundle entitlement unlock plus QCA6390 ath11k ap1 SoftAP \(WMI\_VDEV\_TYPE\_AP\) and pdp\_ip0&lt;-&gt;ap1 NAT forwarding \(not yet implemented\).

### Next action {#cellular-next_action}

- Implement secondary QMAP mux pdp\_ip1 IMS registration for 5G SA SMS and QCA6390 ap1 SoftAP + NAT forwarding for Personal Hotspot; restore enuma-baseband=0 once full baseband verification completes.

### Evidence {#cellular-evidence}

- `device`: [Live on enuma \(&lt;serial&gt;, zero PII\): 5G NR SA nas=1/12, IPv6 318.67/25.72 Mbps &amp; IPv4 203.48/22.02 Mbps \(Safari+Bilibili HD OK\), dynamic 5G status bar hook rat=12/478 p=10 \(user confirmed 5G, SpringBoard 0 crash, GPU lvl=1\), COM4 wms 0x38/0x5c/0x5d/0x43 all e0 \(wms=9/14\).](https://github.com/wh1stl3/UniXNU-enuma/blob/a74908d6133e19cf89f5bb66f710b8fc6b1ea5bf/docs/2027-01-02-4k-baseband-5g-dualstack-statusbar-observation.md)
  Command: <code>COM4 bb &amp;&amp; COM4 wms &amp;&amp; COM4 status &amp;&amp; COM4 batt</code>. Revision: `a81be1ef97f0c40d770d2184e846fe913609540e`.

</div>
