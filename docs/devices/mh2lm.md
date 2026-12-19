# LG G8X ThinQ \(LM-G850, mh2lm\)

[shenli99/UniXNU-mh2lm](https://github.com/shenli99/UniXNU-mh2lm)

<div v-pre>

LG G8X ThinQ \(LM-G850, mh2lm\) on Qualcomm SM8150 running stock iPhone X \(D22AP\) iOS 16.7.16 \(build 20H392, Darwin 22.6.0\) on a 16 KiB monolithic xnu-8796.141.3 kernel. Hardware-verified through baseline 0408 \(4.75 GiB RAM, 8-core Kryo 485 sched\_amp + PSCI-2b C4/D1+C4, OSM DVFS, single-writer clocks/RPMh, SMMU-500, UFS 3.0, DWC3 USB, R66456 OLED VIG0 QSEED3 + 60 Hz zero-copy IOSurface, Synaptics TCM HID, Adreno 640 + HakiosMetal.bundle, WCN3990 802.11ac/WPA3-SAE Wi-Fi, IPA v4.1/GSI v2.0 + stock CommCenter 4G LTE/VoLTE/IMS, and V0-V1 DW7800 PCM-FIFO haptics\). Active full-source development lives at https://github.com/shenli99/ios-mh2lm.

Source record: [porting.toml](https://github.com/shenli99/UniXNU-mh2lm/blob/bd3ee7e04512827ff7da3980a5f0923db47832f4/porting.toml), `bd3ee7e04512827ff7da3980a5f0923db47832f4`.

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
| [baseband](#baseband) | `device-verified` |
| [haptics](#haptics) | `implemented` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `device-verified` |
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`host-verified`

### Hardware and dependencies {#configuration-inputs}

- Apple Open Source xnu-8796.141.3 \(commit 1b191cb58250d0705d8a51287127505aa4bc0789\).
- Pinned external OSS feeds in feeds.toml: libpthread-514.100.2, hfs-627.100.6, IOHIDFamily-1915.140.3, bearssl-mh2lm-mirror, hakios-metal, and darwin-xnu-build.
- Local OS profile os-profiles/ios-16.7.16-20H392/profile.toml targeting iPhone X \(iPhone10,3 / D22AP\) iOS 16.7.16 \(20H392\).

### Configuration {#configuration-configuration}

- board.toml uses schema\_version = 2 with board.name = mh2lm, board.soc = SM8150, board.os\_profile = ios-16.7.16-20H392, arch.page\_size = 16384.
- kernel.patch\_series = \[device:patches/xnu/series\] decomposes the full MH2LM kernel delta into 27 layered patches \(L0-L7\) without copying third-party OSS trees into this repository.
- components.include selects DarwinBoot from the UniXNU catalog; all SM8150 hardware drivers are built monolithically in-tree as native C++ ADT IOService classes.

### Procedure {#configuration-procedure}

- Run python3 scripts/stage-oss-sources.py --output /tmp/mh2lm-xnu --apply to fetch pinned OSS feeds and replay all 27 patches in patches/xnu/series.
- Run python3 scripts/porting-record.py check --device ../UniXNU-mh2lm from UniXNU to validate Format 2 metadata and area coverage.

### Development findings {#configuration-findings}

- Apple never released source for iOS 16's xnu-8796.142.1 kernelcache, so stock-kernelcache prelink cannot pair with open-source xnu-8796.141.3. A 16 KiB monolithic kernel embedding libpthread, HFS+, IOHIDFamily, BearSSL, and native SM8150 drivers runs stock iPhone X iOS 16.7.16 userspace cleanly.
- Third-party upstream sources \(libpthread-514.100.2, hfs-627.100.6, IOHIDFamily-1915.140.3, BearSSL, hakios-metal\) are pinned by immutable commit SHA in feeds.toml and staged by scripts/stage-oss-sources.py rather than vendored directly into this repository.
- All 27 layered patches replay onto staged xnu-8796.141.3 with 5441/5441 non-SDK files byte-identical to shenli99/ios-mh2lm full-source commit 47a6e6b1c8130890ddfdc3aad4b88422af288571.
- .github/workflows/build-linux.yml verifies dts/mh2lm.dts, replays all 27 XNU patches + hakios-metal patch, installs UniXNU's open-source Linux Mach-O toolchain, rebuilds adaptive iig with patches/toolchain/0001-iig-port-auto-iorpc.patch \(so xnu-8796 compiles without IORPC.kernelContent\), and compiles DEVELOPMENT ARM64 MH2LM on ubuntu-latest with a 100% open-source fakeroot.

### Completion criteria {#configuration-completion}

- feeds.toml, board.toml, os-profiles/ios-16.7.16-20H392/profile.toml, and patches/xnu/series resolve cleanly and pass porting-record validation.

### Current limits {#configuration-limits}

- UniXNU upstream does not provide UniXNU-sm8150-common or an iOS 16 OS profile; the profile and monolithic build scripts live in this device repository.
- Bring-up AMFI and AppleKeyStore policies \(patch 0105\) do not provide stock iOS hardware security or data protection.

### Next action {#configuration-next_action}

- Keep patches/xnu/series synchronized with shenli99/ios-mh2lm as the Audio &amp; Haptics track \(A0-A6\) progresses.

### Evidence {#configuration-evidence}

- `source`: [Format 2 board configuration pinning SM8150, ios-16.7.16-20H392, 16 KiB page size, DarwinBoot, and device:patches/xnu/series.](https://github.com/shenli99/UniXNU-mh2lm/blob/bd3ee7e04512827ff7da3980a5f0923db47832f4/board.toml)
- `source`: [Immutable 40-character commit pins for xnu-8796.141.3, libpthread-514.100.2, hfs-627.100.6, IOHIDFamily-1915.140.3, bearssl-mh2lm-mirror, hakios-metal, and darwin-xnu-build.](https://github.com/shenli99/UniXNU-mh2lm/blob/bd3ee7e04512827ff7da3980a5f0923db47832f4/feeds.toml)
- `host`: [Replayed all 27 layered patches cleanly onto staged xnu-8796.141.3; verified 5441/5441 files 100% byte-identical to ios-mh2lm full-source.](https://github.com/shenli99/UniXNU-mh2lm/blob/bd3ee7e04512827ff7da3980a5f0923db47832f4/patches/xnu/series)
  Command: <code>python3 scripts/stage-oss-sources.py --output /tmp/mh2lm-xnu --apply</code>. Revision: `47a6e6b1c8130890ddfdc3aad4b88422af288571`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Project-Aloha mu\_aloha\_platforms \(lg-mh2lm / SurfaceDuo1Pkg\) UEFI tree with 80 stock LG/Qualcomm DXE drivers and patched ButtonsDxe.efi \(fingerprinted in proprietary-files.txt, never committed\).
- Stock LG G8X boot\_a.bin concatenated FDT \(android-mh2lm.dtb\) and UniXNU DarwinBoot with boot-support panel-selection and xnu-8796 boot-args patches.

### Configuration {#firmware-configuration}

- LG ABL -&gt; Mu-Silicium/Aloha UEFI -&gt; UniXNU menu + DarwinBoot -&gt; 16 KiB XNU kernel via fastboot boot \(zero flash writes to stock boot/system partitions\).
- boot-support/0001-mh2lm-darwinboot-panel-selection.patch probes panel ID \(R66456 PV\) before XNU handoff; boot-support/0002-mh2lm-darwinboot-xnu8796-bootargs.patch passes xnu-8796 boot\_args layout.

### Procedure {#firmware-procedure}

- Extract stock UEFI DXE drivers and android-mh2lm.dtb locally per proprietary-files.txt.
- Apply boot-support patches to DarwinBoot and assemble the FV payload using scripts/build-mh2lm-panel-uefi.py.
- Boot non-destructively via fastboot boot \(never fastboot flash\).

### Development findings {#firmware-findings}

- LG G8X UEFI firmware with UniXNU menu, AdvancedLogDxe, and patched DarwinBoot hands off a 4.75 GiB \(0x130000000\) single-image RAM map and panel identity cleanly to xnu-8796.141.3.
- Keeping payload in the firmware volume \(B1 FAT12 / FV layout\) avoids the stock 6 MiB Kernel memory-map ceiling in SurfaceDuo1Pkg.

### Completion criteria {#firmware-completion}

- ABL fastboot boot enters UEFI, selects the XNU entry via DarwinBoot, and transfers control to XNU with verified panel handoff and DRAM map.

### Current limits {#firmware-limits}

- Vendor Qualcomm UEFI DXE drivers and stock DTB are proprietary and must be extracted locally by the user.

### Next action {#firmware-next_action}

- Maintain DarwinBoot handoff compatibility as audio/haptics ADT nodes are added.

### Evidence {#firmware-evidence}

- `source`: [DarwinBoot panel identity selection and handoff patch for R66456 \(PV\) OLED.](https://github.com/shenli99/UniXNU-mh2lm/blob/bd3ee7e04512827ff7da3980a5f0923db47832f4/boot-support/0001-mh2lm-darwinboot-panel-selection.patch)
- `device`: [LG G8X hardware boots through Aloha UEFI and DarwinBoot into iOS 16.7.16 SpringBoard with 4.75 GiB DRAM and panel handoff verified.](https://github.com/shenli99/ios-mh2lm/commit/47a6e6b1c8130890ddfdc3aad4b88422af288571)
  Command: <code>fastboot boot out-bs/boot-mh2lm-0408.img</code>. Revision: `47a6e6b1c8130890ddfdc3aad4b88422af288571`.

## CPU and interrupts {#cpu}

`device-verified`

### Hardware and dependencies {#cpu-inputs}

- Qualcomm SM8150 8-core Kryo 485 topology: cpu0-3 Silver \(4E, MPIDR 0x000..0x300\) + cpu4-7 Gold/Prime \(4P, MPIDR 0x400..0x700\).
- ARM GICv3 distributor 0x17a00000, redistributors 0x17a60000, QTimer Frame 0 always-on broadcast timer 0x17c21000 \(INTID 40\), PSCI 1.0 SMC.
- SM8150 OSM CPU/L3 hardware frequency tables.

### Configuration {#cpu-configuration}

- Patches 0101, 0102, and 0301 implement 16 KiB ARM64 boot, native iOS sched\_amp \(4E+4P\), GenericInterruptController \(little-core SPI affinity distribution\), SweetCPU, IOQcomCpuOsm \(zero-polling sched\_perfcontrol DVFS\), TLMMGPIOController \(175-pin + AGPIO\), and IOQcomPDC \(72-GPIO/USB3 wake\).
- PSCI-2b enables true power-down C4 rail-pc \(0x40000004\) and cluster D1+C4 \(0x41000014\) across all 8/8 cores including cpu0 with QTimer Frame 0 wake.

### Procedure {#cpu-procedure}

- Boot with cpus=8 and inspect sched\_amp cluster placement, OSM frequency transitions, and screen-off C4 residency via scripts/sweet-power-check.py.

### Development findings {#cpu-findings}

- All 8 Kryo 485 cores boot cleanly into sched\_amp \(4E+4P\) with zero-polling OSM CPU/L3 DVFS.
- PSCI-2b achieves 92.7%-98.9% screen-off C4 residency even with 4G LTE and Wi-Fi active, keeping battery temperature around 21.0 C.

### Completion criteria {#cpu-completion}

- All 8 CPUs online, sched\_amp active, OSM DVFS operational, and all-core C4/D1+C4 idle wake verified on silicon.

### Current limits {#cpu-limits}

- Uses in-tree SweetCPU / GenericInterruptController / IOQcomCpuOsm rather than UniXNU's ArmCpu component.

### Next action {#cpu-next_action}

- Monitor idle wake counts when ADSP APR audio and DW7800 haptics streams are active.

### Evidence {#cpu-evidence}

- `source`: [Native SweetPlatformExpert, SweetCPU, IOQcomCpuOsm, GenericInterruptController, TLMMGPIOController, IOQcomPDC, and SweetWatchdog drivers.](https://github.com/shenli99/UniXNU-mh2lm/blob/bd3ee7e04512827ff7da3980a5f0923db47832f4/patches/xnu/0301-platform-cpu-osm-and-interrupts.patch)
- `device`: [Verified 8/8 Kryo 485 cores online under sched\_amp \(4E+4P\), OSM CPU/L3 scaling active, and 97.9%-98.9% C4 residency during screen-off with 4G LTE + Wi-Fi online.](https://github.com/shenli99/ios-mh2lm/commit/47a6e6b1c8130890ddfdc3aad4b88422af288571)
  Command: <code>python3 scripts/sweet-power-check.py --sample 30</code>. Revision: `47a6e6b1c8130890ddfdc3aad4b88422af288571`.

## Memory and DMA {#memory}

`device-verified`

### Hardware and dependencies {#memory-inputs}

- 4.75 GiB \(0x130000000\) single-image DRAM layout starting at 0x80000000 with SM8150 TZ/MPSS/ADSP/splash carve-outs preserved.
- SM8150 apps-smmu \(0x15000000\) and gpu-smmu \(0x05060000\) ARM SMMU-500 instances.

### Configuration {#memory-configuration}

- 16 KiB CPU page tables in osfmk/arm64 \(patch 0101\) paired with multi-instance IOQcomSMMU + IOQcomIommuDomain \(patch 0303\) for APPS peripherals \(IPA, ICNSS/Wi-Fi, UFS\) and Adreno 640 GPU.

### Procedure {#memory-procedure}

- Verify 4.75 GiB available memory in userspace, SMMU context-bank bindings for GPU/Wi-Fi/IPA, and zero IOMMU faults under load.

### Development findings {#memory-findings}

- Multi-instance IOQcomSMMU cleanly isolates apps-smmu and gpu-smmu stream IDs and IOVA domains.
- Pre-allocating reusable &lt;4 GiB MDT DMA buffers eliminates MPSS SSR OOM failures.

### Completion criteria {#memory-completion}

- 4.75 GiB DRAM and both SMMU-500 instances run with zero faults across GPU, UFS, Wi-Fi, and IPA DMA traffic.

### Current limits {#memory-limits}

- Remaining 1.25 GiB of physical 6 GiB DRAM sits behind stock carve-outs and upper aperture constraints.

### Next action {#memory-next_action}

- Keep SMMU SID mappings audited as audio DSP DMA streams are brought up.

### Evidence {#memory-evidence}

- `source`: [Multi-instance IOQcomSMMU and IOQcomIommuDomain implementation for SM8150 apps-smmu and gpu-smmu.](https://github.com/shenli99/UniXNU-mh2lm/blob/bd3ee7e04512827ff7da3980a5f0923db47832f4/patches/xnu/0303-iommu-smmu500.patch)
- `device`: [4.75 GiB DRAM active with zero apps-smmu or gpu-smmu faults across 128 MiB Wi-Fi stress, 57.79 Mbps LTE IPA traffic, and 60 Hz Adreno 640 rendering.](https://github.com/shenli99/ios-mh2lm/commit/47a6e6b1c8130890ddfdc3aad4b88422af288571)
  Command: <code>python3 scripts/sweet-ctl.py dmesg | grep -E 'IOQcomSMMU|memory'</code>. Revision: `47a6e6b1c8130890ddfdc3aad4b88422af288571`.

## Storage and root {#storage}

`device-verified`

### Hardware and dependencies {#storage-inputs}

- SM8150 UFS 3.0 host controller \(0x01d84000, SPI 265\), dual-lane HS-G3B PHY, LUN 0 \(userdata HFS+ root\), LUN 4 \(modem\_a read-only\), LUN 5.
- SM8150 DWC3 USB controller \(0x0a600000\) and Apple OSS hfs-627.100.6 \(pinned in feeds.toml\).

### Configuration {#storage-configuration}

- Patch 0203 glues staged hfs-627.100.6 for writable HFS+ root volume on userdata \(rd=ufsroot0\).
- Patch 0401 implements unified IOQcomUFS \(U0-U4: HS-G3B 11.6 Gbps, SPI 265 IRQ, WCOMB, QD=32, 98.5% zero-copy SG-PRDT, hardware UTRLDBR write-protect on LUN 4/5, AHIT=150 ms\) and IOQcomExt4 read-only firmware helper.
- Patch 0402 implements IOQcomDWC3 + IOQcomDWC3Gadget with dual-PHY SUSPHY and PHY-awake DCTL soft-reset on hot-replug.

### Procedure {#storage-procedure}

- Boot with rd=ufsroot0, verify writable HFS+ root mount, read-only LUN 4 modem\_a PIL access with disk-writes=0, and 3/3 USB hot-replug cycles.

### Development findings {#storage-findings}

- Hardware UTRLDBR write-guard guarantees zero writes to stock LUN 4/5 partitions during modem\_a/vendor firmware reads.
- PHY-awake DCTL soft-reset closes BUG-001 USB replug ep1 EndTransfer wedges \(3/3 consecutive replugs with 0 errors\).

### Completion criteria {#storage-completion}

- Writable HFS+ iOS 16.7.16 root mounts on UFS 3.0 HS-G3B with QD=32, LUN 4/5 remain write-protected, and USB hot-replug recovers cleanly.

### Current limits {#storage-limits}

- Root filesystem uses HFS+ on userdata rather than APFS; users must prepare their own iOS 16.7.16 root image locally.

### Next action {#storage-next_action}

- Preserve LUN 4/5 read-only guarantees when loading additional ADSP/audio vendor firmware blobs.

### Evidence {#storage-evidence}

- `source`: [Unified IOQcomUFS \(U0-U4\), sweet\_ufs.c BSD block bridge, and read-only IOQcomExt4 helper.](https://github.com/shenli99/UniXNU-mh2lm/blob/bd3ee7e04512827ff7da3980a5f0923db47832f4/patches/xnu/0401-storage-ufs-and-ext4.patch)
- `device`: [UFS 3.0 dual-lane HS-G3B QD=32 mounts HFS+ userdata root with LUN 4/5 disk-writes=0; DWC3 USB hot-replug verified 3/3 clean.](https://github.com/shenli99/ios-mh2lm/commit/47a6e6b1c8130890ddfdc3aad4b88422af288571)
  Command: <code>python3 scripts/sweet-ctl.py dmesg | grep -E 'IOQcomUFS|IOQcomDWC3'</code>. Revision: `47a6e6b1c8130890ddfdc3aad4b88422af288571`.

## Display {#display}

`device-verified`

### Hardware and dependencies {#display-inputs}

- LG G8X R66456 \(PV\) 1080x2340 OLED DSI command-mode panel and SM8150 MDSS/DPU \(0x0ae00000\).
- Single-writer IOQcomDispCC, Display RSC SLEEP/WAKE TCS, and SweetPanelPins.

### Configuration {#display-configuration}

- Patch 0404 implements SweetMDSS \(D1-D4\), AppleCLCD \(SweetFramebuffer\), IOCoreSurfaceRoot \(SweetSurface\), and SweetPanelPins.
- VIG0 QSEED3 bilinear hardware scaling maps 1125x2436 iPhone X logical canvas onto 1080x2340 OLED with zero cropping and sRGB gamut.

### Procedure {#display-procedure}

- Generate MDSS ADT with scripts/mk-mh2lm-mdss-adt.py, boot into SpringBoard, and verify 60 Hz PP0\_TX\_DONE zero-copy IOSurface scanout, Auto-Lock sleep/wake, and black-clear wake.

### Development findings {#display-findings}

- Full MDSS cold rebuild with MDSS Core GDSC collapse and Display RSC SLEEP/WAKE TCS eliminates screen-off display power leak.
- Clearing scanout Buffer A to black on DisplayOff closes BUG-007 stale boot-log flash on wake; early 12s takeover with pre-takeover wake deferral prevents sleep races.

### Completion criteria {#display-completion}

- 60 Hz zero-copy IOSurface scanout, VIG0 QSEED3 full-screen scaling, vblank-aligned DCS brightness, and clean sleep/wake cycles verified on silicon.

### Current limits {#display-limits}

- Tuned for the PV R66456 OLED panel variant.

### Next action {#display-next_action}

- Maintain display sleep/wake stability as audio/haptics subsystems integrate.

### Evidence {#display-evidence}

- `source`: [Complete D1-D4 SweetMDSS, VIG0 QSEED3 scaling, SweetPanelPins, SweetFramebuffer, and zero-copy SweetSurface drivers.](https://github.com/shenli99/UniXNU-mh2lm/blob/bd3ee7e04512827ff7da3980a5f0923db47832f4/patches/xnu/0404-display-mdss-framebuffer-surface.patch)
- `device`: [Verified 60 Hz PP0\_TX\_DONE zero-copy IOSurface scanout, 1125x2436-&gt;1080x2340 VIG0 QSEED3 scaling, 40s dim -&gt; 60s Auto-Lock, and artifact-free black fade wake.](https://github.com/shenli99/ios-mh2lm/commit/47a6e6b1c8130890ddfdc3aad4b88422af288571)
  Command: <code>python3 scripts/sweet-ctl.py dmesg | grep -E 'SweetMDSS|SweetFB'</code>. Revision: `47a6e6b1c8130890ddfdc3aad4b88422af288571`.

## Input {#input}

`device-verified`

### Hardware and dependencies {#input-inputs}

- QUPv3\_2 GENI SE \(0x008c0000\) + GPI DMA I2C \(400 kHz\), Synaptics TCM touch controller on direct AGPIO gpio122.
- PM8150 physical power/volume keys \(qcom,pm8150-keys\) and Apple OSS IOHIDFamily-1915.140.3 \(pinned in feeds.toml\).

### Configuration {#input-configuration}

- Patch 0204 adapts staged upstream IOHIDFamily-1915.140.3 headers/event queues; patch 0403 adds IOQcomQupClock, IOQcomGPIDMA, IOQcomQUPv3, IOQcomGeniI2C \(GPI DMA + FIFO\), SweetTouchPanel, SweetSynapticsTCM, and SweetHIDTouch/SweetHIDButtons.

### Procedure {#input-procedure}

- Verify multi-touch gesture coordinates aligned with 1125x2436 VIG0 QSEED3 canvas, screen-off touch deep-sleep parking, and volume/power key wake.

### Development findings {#input-findings}

- Direct AGPIO gpio122 interrupt plus 400 kHz GPI DMA I2C delivers responsive multi-touch with deep-sleep parking on display off.
- Adding GENI FIFO I2C mode \(SPI 605\) in IOQcomGeniI2C allows QUPv3\_0 se4\_i2c to share the same driver cleanly for DW7800 haptics and CS35L41 amps.

### Completion criteria {#input-completion}

- Full-screen multi-touch, edge gestures, hardware buttons, and sleep/wake parking verified in iOS 16.7.16.

### Current limits {#input-limits}

- Secondary dual-screen cover accessory is not supported.

### Next action {#input-next_action}

- Use shared QUPv3\_0 GENI FIFO I2C bus for CS35L41 speaker amplifiers in the Audio track.

### Evidence {#input-evidence}

- `source`: [QUPv3 GENI SE, GPI DMA + FIFO I2C, Synaptics TCM touch, and SweetHID bridge.](https://github.com/shenli99/UniXNU-mh2lm/blob/bd3ee7e04512827ff7da3980a5f0923db47832f4/patches/xnu/0403-qupv3-geni-i2c-touch-hid.patch)
- `device`: [Full-screen Synaptics TCM multi-touch aligned to VIG0 QSEED3 scaling and PM8150 keys verified across lock screen, SpringBoard, and Safari.](https://github.com/shenli99/ios-mh2lm/commit/47a6e6b1c8130890ddfdc3aad4b88422af288571)
  Command: <code>python3 scripts/sweet-ctl.py dmesg | grep -E 'SweetSynapticsTCM|IOQcomGeniI2C|SweetHID'</code>. Revision: `47a6e6b1c8130890ddfdc3aad4b88422af288571`.

## GPU {#gpu}

`device-verified`

### Hardware and dependencies {#gpu-inputs}

- Qualcomm Adreno 640 GPU \(chip ID 0x06040001, 1 MiB GMEM, SPI 300\), GMU HFI v2, SM8150 V2 PDC/RSCC, ZAP shader \(PAS 13 @ 0x99915000\).
- Upstream oosexgang/hakios-metal \(pinned in feeds.toml\) + stripped Mesa 25.0.7 ir3 compiler.

### Configuration {#gpu-configuration}

- Patch 0601 implements IOQcomAdreno640, IOQcomAdrenoGmu, IOQcomAdrenoCp, and IOQcomAdrenoUserClient \(4096 BO quota, GMU Slumber, 257-585 MHz OPP + DDR BW\).
- patches/hakios-metal/0001-mh2lm-adreno640-and-ios16-bundle.patch builds native HakiosMetal.bundle \(AIR -&gt; NIR -&gt; ir3 -&gt; direct PM4, 256-bucket atomic disk cache, 64 MiB BO pool\).

### Procedure {#gpu-procedure}

- Apply patches/hakios-metal/ to pinned oosexgang/hakios-metal, build stripped Mesa ir3 via scripts/build-mh2lm-mesa.sh, boot with sweetgpu=3, and profile frames with scripts/metal-prof.py.

### Development findings {#gpu-findings}

- 100% native Adreno 640 + HakiosMetal.bundle runs backboardd, SpringBoard, Settings, Control Center, and MobileSafari \(WebKit.GPU\) at 60 Hz with zero LinuxKPI and zero Vulkan translation.
- Padding single-plane IOSurfaces to 4-row GMEM granules and CA cross-family shader stand-ins eliminate visual corruption and ENOMEM handle exhaustion.

### Completion criteria {#gpu-completion}

- Hardware probe 282/282 green and full iOS 16.7.16 UI + MobileSafari rendering at 60 Hz with GMU Slumber on display off.

### Current limits {#gpu-limits}

- Vendor a640\_zap / GMU firmware blobs are read from stock device partitions and are not redistributed.

### Next action {#gpu-next_action}

- Keep HakiosMetal.bundle patch synchronized with upstream hakios-metal and ios-mh2lm refinements.

### Evidence {#gpu-evidence}

- `source`: [Native Adreno 640 kernel driver, GMU HFI v2, ZAP PAS 13, PM4/SPI 300 fence, and IOUserClient.](https://github.com/shenli99/UniXNU-mh2lm/blob/bd3ee7e04512827ff7da3980a5f0923db47832f4/patches/xnu/0601-gpu-adreno640-gmu-userclient.patch)
- `source`: [MH2LM Adreno 640 \(0x06040001\) and iOS 16.7.16 HakiosMetal.bundle patch on top of oosexgang/hakios-metal.](https://github.com/shenli99/UniXNU-mh2lm/blob/bd3ee7e04512827ff7da3980a5f0923db47832f4/patches/hakios-metal/0001-mh2lm-adreno640-and-ios16-bundle.patch)
- `device`: [Native Adreno 640 + HakiosMetal.bundle passes 282/282 compiler/GPU probes and drives backboardd/SpringBoard/MobileSafari at 60 Hz with GMU Slumber verified.](https://github.com/shenli99/ios-mh2lm/commit/47a6e6b1c8130890ddfdc3aad4b88422af288571)
  Command: <code>python3 scripts/metal-prof.py --frames 120</code>. Revision: `47a6e6b1c8130890ddfdc3aad4b88422af288571`.

## Network {#network}

`device-verified`

### Hardware and dependencies {#network-inputs}

- SM8150 heterogeneous IPC fabric \(SCM SMC64, TCSR mutex, SMEM v12, APCS, QMP SPI 389, 4-edge SMP2P/GLINK, QRTR, QMI\) and PIL \(ADSP PAS 1 + MPSS PAS 4 from RO LUN 4 modem\_a\).
- Qualcomm WCN3990 integrated WLAN \(ICNSS @ 0x18800000, CE64/HTC/HTT64/WMI-TLV\).

### Configuration {#network-configuration}

- Patches 0501-0503 implement H0-H5 IPC and P0-P4 + 0360a SSR-hardened PIL + PD-Mapper/RMTFS/TFTP.
- Patch 0602 implements W0-W8 native C++ WCN3990 Wi-Fi \(IOQcomICNSS, IOQcomWcn3990, IOQcomSaeCrypto, IOQcomWpaCrypto, IOQcomWlanInterface, sweet\_apple80211.c, sweet\_wifi\_net.c\) registering IO80211 en0 via net\_init\_add\(\).

### Procedure {#network-procedure}

- Connect to 2.4 GHz HT40 and 5 GHz 802.11ac VHT80 WPA2/WPA3-SAE+PMF APs via iOS Settings/wifid, run 128 MiB bidirectional transfer stress, verify Keychain auto-reconnect, and verify WLAN\_MODE=OFF power-down.

### Development findings {#network-findings}

- Self-contained native XNU C++ WCN3990 stack sustains 82.3 Mbps down / 64.5 Mbps up across 128 MiB stress with 0 errors and supports 866 Mbps VHT80 + WPA3-SAE/802.11w PMF.
- 0408 STA PS/DTIM and early-boot EBUSY/radio-ready gating prevent wifid bounce loops and keep screen-off C4 residency above 97.9%.

### Completion criteria {#network-completion}

- en0 IO80211 Wi-Fi works end-to-end with wifid/configd DHCP, WPA3-SAE/PMF, Keychain auto-reconnect, SSR recovery, and low-power STA PS.

### Current limits {#network-limits}

- WCN3990 Bluetooth over UART/QUPv3 is not yet implemented.

### Next action {#network-next_action}

- Plan WCN3990 Bluetooth bring-up after Audio &amp; Haptics track closes.

### Evidence {#network-evidence}

- `source`: [Self-contained W0-W8 native WCN3990 Wi-Fi, WPA3-SAE/PMF crypto, and IO80211 en0 implementation.](https://github.com/shenli99/UniXNU-mh2lm/blob/bd3ee7e04512827ff7da3980a5f0923db47832f4/patches/xnu/0602-wifi-icnss-wcn3990-io80211.patch)
- `device`: [Verified 5 GHz 802.11ac VHT80 \(866 Mbps link\), WPA3-SAE + PMF, 128 MiB bidirectional stress at 82.3/64.5 Mbps with 0 errors, and true WLAN\_MODE=OFF.](https://github.com/shenli99/ios-mh2lm/commit/47a6e6b1c8130890ddfdc3aad4b88422af288571)
  Command: <code>python3 scripts/sweet-ctl.py dmesg | grep -E 'IOQcomWcn3990|IOQcomICNSS'</code>. Revision: `47a6e6b1c8130890ddfdc3aad4b88422af288571`.

## baseband {#baseband}

`device-verified`

### Hardware and dependencies {#baseband-inputs}

- SM8150 MPSS \(PAS 4 @ 0x8E000000 / 160 MiB\), IPA v4.1 \(0x01e40000, ipa\_fws PAS 15, 11 RPMh BCMs, 10 KiB SRAM, GSI v2.0 SPI 432\), and stock iOS 16.7.16 CommCenter.

### Configuration {#baseband-configuration}

- Patch 0603 implements B0-B7 native cellular stack: IOQcomIPA \(IOWorkLoop + IOFilterInterruptEventSource GSI v2.0 TX/RX rings, QMAP v1, QMI IPA/DPM/WDA, 2-state IOKit PM\), IOQcomBaseband \(ADT baseband,n41 managing 22 AppleBaseband\* child services, Fake BHI/Sahara, QMUX&lt;-&gt;QRTR, LG QMI\_VSS\_COMMON USIM unlock, single-source IOQcomBasebandPolicy.h, 3GPP IPsec-AKA VoLTE/IMS\), and dual-stack BSD pdp\_ip0..3 via net\_init\_add\(\).

### Procedure {#baseband-procedure}

- Boot with --baseband --ipa --wlan ADT, insert USIM, verify stock CommCenter 4G LTE registration, Safari throughput over pdp\_ip0, VoLTE/IMS SIP/2.0 200 OK active \(sms,voice\), bidirectional call signaling, and bidirectional SMS.

### Development findings {#baseband-findings}

- China Telecom 460-11 4G LTE data achieves 57.79 Mbps in MobileSafari with 0 errors and 0 IOMMU faults over native IOQcomIPA + pdp\_ip0..3.
- 3GPP IPsec-AKA VoLTE/IMS reaches SIP/2.0 200 OK active \(sms,voice\) with bidirectional call signaling, bidirectional SMS-over-IP, 3 solid signal bars, and LUN 4/5 disk-writes=0.
- corecrypto\_rand.c SWEET read\_random\(\) fallback \(patch 0202\) fixes IPsec SPI/IV entropy for VoLTE registration.

### Completion criteria {#baseband-completion}

- Stock iOS 16.7.16 CommCenter registers 4G LTE + VoLTE/IMS with live data plane, call signaling, SMS, and clean 2-state PM.

### Current limits {#baseband-limits}

- VoLTE voice audio media path requires the in-progress Audio subsystem \(ADSP APR + CS35L41 + WCD934x\).

### Next action {#baseband-next_action}

- Connect VoLTE voice media path once ADSP APR and CS35L41/WCD934x audio drivers complete.

### Evidence {#baseband-evidence}

- `source`: [Native B0-B7 IOQcomIPA \(IPA v4.1/GSI v2.0/QMAP v1\), IOQcomBaseband \(22 child services + VoLTE/IMS\), and BSD pdp\_ip0..3.](https://github.com/shenli99/UniXNU-mh2lm/blob/bd3ee7e04512827ff7da3980a5f0923db47832f4/patches/xnu/0603-baseband-ipa-gsi-volte-pdp.patch)
- `device`: [Verified China Telecom 460-11 4G LTE \(57.79 Mbps Safari download, 0 errors\), VoLTE/IMS SIP/2.0 200 OK active \(sms,voice\), bidirectional call signaling &amp; SMS, 3 bars, 97.9%-98.9% screen-off C4.](https://github.com/shenli99/ios-mh2lm/commit/47a6e6b1c8130890ddfdc3aad4b88422af288571)
  Command: <code>python3 scripts/sweet-ctl.py dmesg | grep -E 'IOQcomIPA|IOQcomBaseband|pdp_ip'</code>. Revision: `47a6e6b1c8130890ddfdc3aad4b88422af288571`.

## haptics {#haptics}

`implemented`

### Hardware and dependencies {#haptics-inputs}

- Dongwoon DW7800 LRA haptic driver IC at 0x59 on shared QUPv3\_0 se4\_i2c \(SPI 605\).

### Configuration {#haptics-configuration}

- Patch 0604 implements IOQcomDW7800 PCM-FIFO haptics driver publishing vibrator and AppleSPUHapticsAudioDriver interfaces on top of QUPv3\_0 GENI FIFO I2C \(patch 0403\).

### Procedure {#haptics-procedure}

- Boot with qupv3 ADT node enabled, probe DW7800 \(0x59\) and CS35L41 \(0x40/0x41\) over QUPv3\_0 GENI FIFO I2C, and trigger PCM-FIFO haptic waveforms.

### Development findings {#haptics-findings}

- V0 QUPv3\_0 GENI FIFO I2C \(SPI 605\) cleanly probes DW7800 \(0x59\) and dual CS35L41 \(0x40/0x41\); V1 adds native DW7800 PCM-FIFO waveform playback and AppleSPUHapticsAudioDriver.

### Completion criteria {#haptics-completion}

- DW7800 PCM-FIFO haptics and iOS 16 CoreHaptics/vibrator feedback verified on silicon.

### Current limits {#haptics-limits}

- D22AP closed-loop Actuator calibration and full Audio &amp; Haptics track verification remain in active development on shenli99/ios-mh2lm.

### Next action {#haptics-next_action}

- Complete V2 hardware haptic verification and integrate with ADSP/audio track.

### Evidence {#haptics-evidence}

- `source`: [Native IOQcomDW7800 PCM-FIFO LRA haptics driver and AppleSPUHapticsAudioDriver bridge.](https://github.com/shenli99/UniXNU-mh2lm/blob/bd3ee7e04512827ff7da3980a5f0923db47832f4/patches/xnu/0604-haptics-dw7800-pcm-fifo.patch)

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- ADSP APR \(apr\_audio\_svc over GLINK\), dual Cirrus Logic CS35L41 \(0x40/0x41, SEC\_MI2S\_RX\), WCD934x \(Tavil\) SLIMbus codec, optional ES9218P \(0x48\) Hi-Fi Quad DAC.
- Shared QUPv3\_0 se4\_i2c bus \(SPI 605, already operational in patch 0403\).

### Configuration {#audio-configuration}

- Active development track A0-A6 tracked in shenli99/ios-mh2lm \(docs/AUDIO-HAPTICS-PLAN.md\); CS35L41 read-only I2C probe \(V0\) is present in patch 0403.

### Procedure {#audio-procedure}

- Bring up ADSP APR messaging over existing GLINK/PIL \(ADSP PAS 1\), configure dual CS35L41 amps over QUPv3\_0 I2C + SEC\_MI2S\_RX, expose VirtualAudio.plugin/mediaserverd output, and wire WCD934x mic + VoLTE voice media.

### Development findings {#audio-findings}

- ADSP \(PAS 1\) is already booted and healthy via IOQcomPIL/GLINK; QUPv3\_0 GENI FIFO I2C \(SPI 605\) read-only probe reaches both CS35L41 chips \(0x40/0x41\).

### Completion criteria {#audio-completion}

- Speaker/earpiece playback, microphone capture, and VoLTE voice media path verified in iOS 16.7.16.

### Current limits {#audio-limits}

- No audio playback, recording, or VoLTE voice media path yet; active track on shenli99/ios-mh2lm.

### Next action {#audio-next_action}

- Implement ADSP APR transport and CS35L41 speaker/earpiece bring-up \(A0-A3\) on ios-mh2lm and sync patches here.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`device-verified`

### Hardware and dependencies {#power-inputs}

- SM8150 GCC/DispCC/GpuCC/RPMhCC clock controllers, dual APPS + Display RSC channels with SLEEP/WAKE TCS, VRM/ARC/BCM RPMh executors.
- PM8150 / PM8150B SPMI bus, shared SPMI interrupt mux, ADC5 telemetry, RTC, and SMB5 battery/charger.

### Configuration {#power-configuration}

- Patch 0302 implements the C0-C9 single-writer clock/GDSC/PLL/RCG tree and dual-RSC RPMh subsystem.
- Patch 0304 implements IOQcomSPMI, SweetSpmiInterruptMux, SweetPmicAdc5, SweetPmicPower, SweetPmicKeys, IOQcomRTC, and AppleSmartBatteryManager \(SweetBattery\).

### Procedure {#power-procedure}

- Measure PC 500 mA USB suspend charging, wall adapter HW\_AUTO fast-charging, battery temperature, and screen-off C4 residency with scripts/sweet-power-check.py.

### Development findings {#power-findings}

- PM8150B SMB5 holds stable 500 mA PC USB charging \(+358 to +368 mA net charge during 4G LTE + Wi-Fi screen-off\) and releases HW\_AUTO on wall chargers for +1,991 mA fast-charging.
- With 4G LTE + Wi-Fi dual-online screen-off, battery temperature settles at 21.0 C with 97.9%-98.9% C4 residency.

### Completion criteria {#power-completion}

- Clocks, RPMh SLEEP/WAKE TCS, SPMI/PMIC, RTC, battery telemetry, and USB/wall charging all verified on silicon.

### Current limits {#power-limits}

- Wireless charging and reverse OTG power delivery are not implemented.

### Next action {#power-next_action}

- Re-measure screen-off power floor with scripts/sweet-power-check.py after audio/haptics bring-up.

### Evidence {#power-evidence}

- `source`: [Single-writer SM8150 clock/GDSC/PLL/RCG tree and dual APPS/Display RSC RPMh stack.](https://github.com/shenli99/UniXNU-mh2lm/blob/bd3ee7e04512827ff7da3980a5f0923db47832f4/patches/xnu/0302-clocks-rpmh-rsc-subsystem.patch)
- `source`: [Native SPMI, IRQ mux, ADC5, RTC, PMIC power/keys, and PM8150B SMB5 battery/charger drivers.](https://github.com/shenli99/UniXNU-mh2lm/blob/bd3ee7e04512827ff7da3980a5f0923db47832f4/patches/xnu/0304-pmic-spmi-adc5-rtc-battery.patch)
- `device`: [Verified +1,991 mA wall fast-charge, +358..+368 mA net PC USB charge, 21.0 C battery temp, and 97.9%-98.9% C4 residency with 4G LTE + Wi-Fi online.](https://github.com/shenli99/ios-mh2lm/commit/47a6e6b1c8130890ddfdc3aad4b88422af288571)
  Command: <code>python3 scripts/sweet-power-check.py --sample 60</code>. Revision: `47a6e6b1c8130890ddfdc3aad4b88422af288571`.

## Image assembly {#packaging}

`device-verified`

### Hardware and dependencies {#packaging-inputs}

- Pinned upstream OSS feeds in feeds.toml \(xnu-8796.141.3, libpthread-514.100.2, hfs-627.100.6, IOHIDFamily-1915.140.3, bearssl-mh2lm-mirror, darwin-xnu-build\).
- User-supplied iOS 16.7.16 IPSW \(DeviceTree.d22ap.im4p unwrapped locally to git-ignored scripts/base-d22ap.adt\).

### Configuration {#packaging-configuration}

- scripts/stage-oss-sources.py reconstructs the full MH2LM XNU source tree from pure xnu-8796.141.3 + pinned feeds + patches/xnu/series.
- scripts/build-local-linux.sh supports 4-15 s local Linux incremental ARM64 Mach-O builds; CircleCI builds on macOS with machine\_config=MH2LM / kernel\_config=DEVELOPMENT.
- ADT assembly uses scripts/mkadt.py, scripts/mk-mh2lm-mdss-adt.py, and scripts/patch-mh2lm-amp-adt.py with --baseband --ipa --wlan flags.

### Procedure {#packaging-procedure}

- Stage and patch XNU with scripts/stage-oss-sources.py --output &lt;work&gt; --apply.
- Build kernel.development.mh2lm locally via scripts/build-local-linux.sh or on macOS via darwin-xnu-build.
- Unwrap DeviceTree.d22ap.im4p locally to scripts/base-d22ap.adt, generate mh2lm ADT, assemble FV payload, and boot via fastboot boot.

### Development findings {#packaging-findings}

- Local Linux cross-compile turnaround is 4-15 seconds incremental while reproducing the full 16 KiB monolithic MH2LM Mach-O kernel.
- scripts/build-linux-kernel.py builds DEVELOPMENT ARM64 MH2LM completely from open-source feeds \(AvailabilityVersions, libplatform, libdispatch, Libc, compiler-rt, UniXNU TargetConditionals.h\) on Linux without any macOS SDK, producing a 17,880,760-byte ARMv8.2-A kernel in 54.1s clean with NO\_KEXTD=1 and zero PAUTH/RCPC/RCPC2 instructions in \_\_TEXT\_EXEC.
- scripts/patch-linux-iig.py + patches/toolchain/0001-iig-port-auto-iorpc.patch rebuilds Nyktis/iig-port on top of UniXNU's setup-toolchain.py so one adaptive iig binary auto-detects struct IORPC.kernelContent for xnu-8796 vs xnu-10063+.
- Apple IPSW, kernelcache, DeviceTree, and base-d22ap.adt remain excluded from git and are verified by SHA-256 on the host.

### Completion criteria {#packaging-completion}

- Staged patch replay, kernel link, ADT generation, and non-destructive fastboot boot image assembly succeed end-to-end.

### Current limits {#packaging-limits}

- Requires user-supplied Apple iOS 16.7.16 IPSW for D22AP /product ADT node and userspace root image.

### Next action {#packaging-next_action}

- Keep scripts/stage-oss-sources.py and ADT scripts aligned with ios-mh2lm.

### Evidence {#packaging-evidence}

- `source`: [Deterministic stager and patch replayer pinning xnu-8796.141.3, libpthread, hfs, IOHIDFamily, and bearssl-mh2lm-mirror with SHA-256 verification.](https://github.com/shenli99/UniXNU-mh2lm/blob/bd3ee7e04512827ff7da3980a5f0923db47832f4/scripts/stage-oss-sources.py)
- `host`: [Verified exact commit pins, BearSSL SHA-256 fingerprint acb7defd7dffba7db5516894c58bf7371f3e95d63bb20eddf27c000cd55ceb49, and clean 27/27 patch replay.](https://github.com/shenli99/UniXNU-mh2lm/blob/bd3ee7e04512827ff7da3980a5f0923db47832f4/scripts/stage-oss-sources.py)
  Command: <code>python3 scripts/stage-oss-sources.py --output /tmp/mh2lm-xnu --apply</code>. Revision: `47a6e6b1c8130890ddfdc3aad4b88422af288571`.
- `host`: [Clean Linux build from 100% open-source fakeroot + 27 layered patches succeeded in 54.1s: kernel.development.mh2lm \(17,880,760 B, sha256=d524bb8c7e34e308cc68ceaa1fa6249459df4ae08f13f645fa118405b3098d83\), NO\_KEXTD=1, \_\_TEXT\_EXEC=9,781,248 B \(pauth=0 rcpc=0 rcpc2=0\).](https://github.com/shenli99/UniXNU-mh2lm/blob/bd3ee7e04512827ff7da3980a5f0923db47832f4/scripts/build-linux-kernel.py)
  Command: <code>python3 scripts/build-linux-kernel.py --toolchain /opt/unixnu-linux --build-root /tmp/mh2lm-build --target-conditionals UniXNU/scripts/linux/TargetConditionals.h --clean -j12</code>. Revision: `47a6e6b1c8130890ddfdc3aad4b88422af288571`.
- `device`: [Assembled MH2LM 16 KiB kernel, qupv3 + --baseband --ipa --wlan ADT, and FV payload boot stock iOS 16.7.16 on LG G8X hardware.](https://github.com/shenli99/ios-mh2lm/commit/47a6e6b1c8130890ddfdc3aad4b88422af288571)
  Command: <code>fastboot boot out-bs/boot-mh2lm-0408.img</code>. Revision: `47a6e6b1c8130890ddfdc3aad4b88422af288571`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- On-device sweet-deployd LAN/USB control daemon, kernel ring-buffer/dmesg telemetry, and UEFI AdvancedLogDxe QR exporter.

### Configuration {#diagnostics-configuration}

- scripts/sweet-ctl.py pulls live kernel logs, deploys updated kernels/bundles, and triggers fastboot reboot without physical button combos.
- scripts/sweet-power-check.py collects real-time power, battery temperature, and PSCI C4 residency metrics; scripts/sweet-crash.py decodes crash/panic traces.

### Procedure {#diagnostics-procedure}

- Use scripts/sweet-ctl.py to pull dmesg/syslog and reboot to fastboot; use scripts/sweet-power-check.py for thermal/C4 regression checks.

### Development findings {#diagnostics-findings}

- LAN/USB sweet-ctl.py workflow enables rapid non-destructive test cycles without touching stock flash partitions.
- Lockless panic recovery in SweetMDSS and kernel exception traces in patch 0102 preserve on-screen and serial/ring diagnostics.

### Completion criteria {#diagnostics-completion}

- Live kernel log retrieval, crash decoding, power/C4 telemetry, and remote fastboot reboot verified on hardware.

### Current limits {#diagnostics-limits}

- Early pre-UEFI ABL serial output is not exposed externally on retail LG G8X units; UEFI AdvancedLogDxe and kernel ring logs cover post-ABL bring-up.

### Next action {#diagnostics-next_action}

- Extend telemetry checks to cover ADSP APR and DW7800/CS35L41 audio/haptics diagnostics.

### Evidence {#diagnostics-evidence}

- `source`: [Remote log pull, deployment, and fastboot reboot CLI for LG G8X mh2lm.](https://github.com/shenli99/UniXNU-mh2lm/blob/bd3ee7e04512827ff7da3980a5f0923db47832f4/scripts/sweet-ctl.py)
- `device`: [Verified live dmesg capture, power/C4 sampling, and hands-free reboot to fastboot on LG G8X.](https://github.com/shenli99/ios-mh2lm/commit/47a6e6b1c8130890ddfdc3aad4b88422af288571)
  Command: <code>python3 scripts/sweet-ctl.py status</code>. Revision: `47a6e6b1c8130890ddfdc3aad4b88422af288571`.

</div>
