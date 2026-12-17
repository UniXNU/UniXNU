# Samsung Galaxy Tab A 10.1 \(2016\) LTE \(SM-T585\)

[ahmedraafat-official/UniXNU-gtaxllte](https://github.com/ahmedraafat-official/UniXNU-gtaxllte)

<div v-pre>

Samsung Galaxy Tab A 10.1 \(2016\) LTE \(SM-T585\). S-Boot loads the UniXNU UEFI, DarwinBoot hands off to the prelinked XNU, NativeDwMmc reads the eMMC and publishes the USERDATA SHNGROOT windows, and the kernel mounts the APFS OS volume and reaches /sbin/launchd. DECON/DSI display, touch and the T830 GPU are the remaining work.

Source record: [porting.toml](https://github.com/ahmedraafat-official/UniXNU-gtaxllte/blob/ca8a7a19c5bd984f20df6ddba15357ff500bc16f/porting.toml), `ca8a7a19c5bd984f20df6ddba15357ff500bc16f`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `planned` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `planned` |
| [Memory and DMA](#memory) | `planned` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `planned` |
| [GPU](#gpu) | `implemented` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `planned` |
| [Diagnostics](#diagnostics) | `planned` |

## Configuration {#configuration}

`planned`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- Identify the configuration hardware, resources and existing component interfaces for this board.

### Configuration {#configuration-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for configuration.

### Procedure {#configuration-procedure}

- Follow the configuration stage in the porting guide and record the actual commands.

### Development findings {#configuration-findings}

- The prelinked payload is the working architecture: it is written to HIDDEN \(mmcblk0p21, 60 MiB FAT16, label UNIXNU\) and loaded from EFI/UniXNU/Payloads/kernel.macho because the 49 MiB image cannot fit the 14 MiB ramdisk.
- The prelinked AppleARMPlatform ships an AppleARMCPU personality with IONameMatch cpu; IODTPlatformExpert matches by prefix and would claim the Exynos /cpus. The kernel artifact is rewritten byte-for-byte to xpu before it is written to HIDDEN.
- The prelink roots are trimmed to the software, security and storage closure plus AppleARMPlatform and ApplePMGR; the display, GPU and media kexts wait for Apple hardware and are excluded until the Exynos drivers exist.
- The display bring-up starts by restoring IOMobileGraphicsFamily and IOSurface to the prelink closure and uploading the prelink plan JSON, so the legacy display ABI audit can derive its extents from this board's own candidate.
- The board now carries the measured USERDATA geometry \(first 8013824, last 61057023, 512-byte sectors\) with the OS/SystemOS SHNGROOT windows, the OS volume UUID 04769D26-2CA0-4825-B443-E2E5F88300F2, and the same UUID as the ADT root match. The userdata image build and flash are separate from the kernel build.
- The package workflow takes a userdata boolean: when set it builds the OS/SystemOS root image before the kernel package step and uploads userdata-root.img separately, so the kernel artifact is unaffected by the optional image build.
- The ADT generator dropped \#address-cells/\#size-cells from hardware nodes. That was invisible until the first node with an interrupts property \(dwmmc0\) made IODTMapInterruptsSharing call IODTGetICellCounts on the GIC; the missing cell count faulted in IODeviceTreeAlloc. Patch 0006 adds both properties to the generated ADT.
- The GIC phandle was emitted as phandle, but XNU's IODT support indexes interrupt parents by AAPL,phandle. IODTFindInterruptParent returned NULL and IODTGetICellCounts\(NULL\) faulted. Patch 0007 renames the generated hardware phandle to AAPL,phandle; the value is packed from the FDT's phandle before the output key changes, since the FDT has no AAPL,phandle property to read.
- With the phandle fixed the kernel reached bsd\_init and stayed in its root-mount retry loop with no panic: vfs\_mountroot returned an error that the console cannot show. The diagnostic now paints attempts 283-286 and panics on the third failure with the errno and rootdevice, while the MC window reader marks the first APFS read and any failed window read.
- The first root-probe build failed the bootstrap kernel pass on an implicit gtaxllte\_fb\_mark declaration, which then stopped the corecrypto archive with 'No XNU symbol names'. The probe declares the helper before use; device patches that call a kernel helper must carry their own extern.
- The root-mount probe shows no third-attempt panic after several minutes, so vfs\_mountroot is either succeeding or blocking. The boot now paints 290 after a successful mount, 291 after set\_rootvnode and 292 before load\_init\_program, so the next photo distinguishes a mounted root from a wait.

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.

### Current limits {#configuration-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#configuration-next_action}

- Inventory the required configuration inputs before implementation.

### Evidence {#configuration-evidence}

Collect evidence using the next action.

## Firmware and boot {#firmware}

`device-verified`

### Hardware and dependencies {#firmware-inputs}

- Identify the firmware and boot hardware, resources and existing component interfaces for this board.

### Configuration {#firmware-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for firmware and boot.

### Procedure {#firmware-procedure}

- Follow the firmware and boot stage in the porting guide and record the actual commands.

### Development findings {#firmware-findings}

- S-Boot loads the UniXNU UEFI, the menu entries run, and DarwinBoot reports the prelinked kernel virtual address, entry point and boot args before branching to XNU.
- Early kernel progress is visible through direct framebuffer bars at y=400/500/600/700: green after arm\_vm\_init, red after the console init, blue at PE\_init\_iokit, yellow at bsd\_init. Green, red and blue appear; yellow does not yet.

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- The prelinked kernel stops inside IOKit before bsd\_init; storage and display drivers are not built yet.

### Next action {#firmware-next_action}

- Name the IOKit sub-phase that stops the prelinked kernel with the traced framebuffer squares.

### Evidence {#firmware-evidence}

- `device`: [S-Boot loads the UniXNU UEFI, the menu boots, DarwinBoot hands off to the prelinked kernel, and the early framebuffer bars appear on the panel.](https://github.com/ahmedraafat-official/UniXNU-gtaxllte/blob/ca8a7a19c5bd984f20df6ddba15357ff500bc16f/PHASE0.md)
  Command: <code>manual boot of the SM-T585; the photos are recorded in the workspace</code>. Revision: `f45b68897f5f48da0026881847d9204680c9dd24`.

## CPU and interrupts {#cpu}

`planned`

### Hardware and dependencies {#cpu-inputs}

- Identify the cpu and interrupts hardware, resources and existing component interfaces for this board.

### Configuration {#cpu-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for cpu and interrupts.

### Procedure {#cpu-procedure}

- Follow the cpu and interrupts stage in the porting guide and record the actual commands.

### Development findings {#cpu-findings}

- ArmCpu owns /cpus and the architectural timer; the prelinked AppleARMCPU IONameMatch is rewritten to xpu so it cannot claim the Exynos cores.
- The ADT must describe the GIC cell counts the kernel expects; the missing counts were fixed before the prelinked path became primary.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#cpu-next_action}

- Inventory the required cpu and interrupts inputs before implementation.

### Evidence {#cpu-evidence}

Collect evidence using the next action.

## Memory and DMA {#memory}

`planned`

### Hardware and dependencies {#memory-inputs}

- Identify the memory and dma hardware, resources and existing component interfaces for this board.

### Configuration {#memory-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for memory and dma.

### Procedure {#memory-procedure}

- Follow the memory and dma stage in the porting guide and record the actual commands.

### Development findings {#memory-findings}

- The kernel direct-maps the UEFI framebuffer at 0x67000000 \(1200x1920, 32 bpp, 4800-byte rows\) with ml\_io\_map\_wcomb; the green/red/blue stage bars are direct writes there.
- The prelinked kernel cannot use the corecrypto kernel RNG before the kext providers start, so the kmem size-class randomization and the platform UUID are guarded and crypto-free in the prelinked series.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#memory-next_action}

- Inventory the required memory and dma inputs before implementation.

### Evidence {#memory-evidence}

Collect evidence using the next action.

## Storage and root {#storage}

`device-verified`

### Hardware and dependencies {#storage-inputs}

- Identify the storage and root hardware, resources and existing component interfaces for this board.

### Configuration {#storage-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for storage and root.

### Procedure {#storage-procedure}

- Follow the storage and root stage in the porting guide and record the actual commands.

### Development findings {#storage-findings}

- The eMMC is a Samsung MSHC at 0x13540000: VERID 0x6c, RINTSTS 0x44, STATUS 0x48, FIFO 0x100 or 0x200, 32-bit FIFO items, 8-bit bus; Mu-Silicium MshcDxe initializes it and leaves the card selected with 512-byte blocks.
- USERDATA is mmcblk0p23 at LBA 8,013,824 with 53,043,200 sectors; HIDDEN is mmcblk0p21 at LBA 7,880,704 with 122,880 sectors. The read-only bsd\_init probe prints the controller state and reads LBA 0/1 through the PIO FIFO.
- No block driver or root mount exists yet; the first goal is the GPT signature \(EFI PART\) from the probe, then IOBlockStorageDevice publication.
- The same probe is also reachable from arm\_init behind an emmc-probe=1 boot argument, so the eMMC state can be read even while the prelinked kernel still hangs inside IOKit.
- E2 passed on the tablet: with the 64-bit FIFO item width and a DTO check, LBA0 returns mbr=aa55 and LBA1 starts with EFI PART \(20494645 54524150\). The probe is now gated behind bsd-emmc-probe=1 so bsd\_init can continue by default.
- NativeDwMmc is a read-only PIO IOBlockStorageDevice over the USERDATA window. It takes the FIFO item width from HCON, requires DTO, and links through a device build script, a kernel personality in KernelConfigTables.cpp and a build-script archive block. The dwmmc0 node is exported by the SoC DTS.
- The first driver build stopped at -Werror because seven register constants were unused; only the constants the transport actually touches remain. The bootstrap kernel link warning about the mockfs vnodeop descriptor is the expected first-pass link without archives and does not fail the release.
- A source IOBlockStorageDevice cannot link against the native kernel: the class lives in the prelinked IOStorageFamily kext. The device vendors the recorded absolute symbols for the pinned iPadOS 17.7.11 21H461 kernelcache \(f18b4df8..., already -0x1000000 slid\) and re-archives the driver object with them, the same pattern the alioth/marble repositories use.
- NativeDwMmcWindow publishes each SHNGROOT manifest window \(OS, SystemOS\) as its own 512-byte IOBlockStorageDevice, after the parent start returns, so IOStorageFamily can create the IOMedia that APFS probes. The driver checks the manifest SHA-256 and exposes only 512-byte flag-1 windows; framebuffer markers 40-43 report start, first sector, manifest and window service.
- No public prebuilt iPad7,1 17.7.11 Data or Preboot seed was found. A fresh Data volume is generated instead from the OS image's unchanged /private/var template: prepare-owner-data-fixture.py creates the 32 MiB APFS volume, packed\_ramdisk.pack makes the packed seed, and seed-data-grow.py grows it to 8 GiB. The seed keeps the same 611,715 bytes of original template and publishes volume UUID 76BACD4A-80F1-48F0-B5B6-5A3DE1F123A5; the packed 1,040,512-byte image is data/owner-data-8g.dbr.
- Preboot is not needed for this first userland bring-up: the SystemOS cryptex is already a whole-disk SHNGROOT window, so the original owner cache mount can mount it as APFS and union its dyld cache over /. The fresh-seed tooling creates a Data volume only, and the SystemOS volume UUID 8846FE78-2910-4297-AF97-D59BB6F8FC16 is the cache identity the mount asks for.
- The IPSW StaticTrustCache and Cryptex1,SystemTrustCache IM4P payloads are the two unchanged original trust modules, not either file alone. DarwinBoot's ValidTrustCaches accepts them only as a version-2 bundle with a module-offset table; the raw trst IM4P was the earlier Compromised Data failure. data/original-static-system.bundle has the exact static \(da88460e...\) and System \(d121ba89...\) module hashes.

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory.
- Reads: SCSI capacity, GPT and known blocks are correct; OS/SystemOS windows stay within userdata.
- Root: the configured volume mounts and launchd starts. Persistence: writes survive reboot within the allocated Data region.

### Current limits {#storage-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#storage-next_action}

- Boot the prelinked kernel with gtaxllte-allow-unverified=1, the packed Data seed and the original static+System trust bundle; then check launchd, backboardd and the first SpringBoard frame.

### Evidence {#storage-evidence}

- `device`: [NativeDwMmc publishes the USERDATA SHNGROOT OS/SystemOS windows and XNU mounts the OS volume at the root-matching UUID, reaching load\_init\_program \(markers 290-292\).](https://github.com/ahmedraafat-official/UniXNU-gtaxllte/blob/ca8a7a19c5bd984f20df6ddba15357ff500bc16f/PHASE0.md)
  Command: <code>manual boot of the SM-T585; photos IMG_7754-IMG_7762 record the MSHC panic and the root-mount markers</code>. Revision: `c2452fb48cf8b4d78b9a810a32f0dd464580de96`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- The UEFI GOP hands off 1200x1920, 32 bpp, 4800-byte rows at the physical base; DarwinBoot records v\_display=1.
- The original IOMobileGraphicsFamily and IOSurface are in the prelink closure; the display ABI audit identifies the 358-slot IOMobileFramebufferLegacy class and its nine abstract leaves.

### Configuration {#display-configuration}

- board.toml \[kernel.prelink\] roots include com.apple.iokit.IOMobileGraphicsFamily and com.apple.iokit.IOSurface; \[components\] includes GopFramebuffer; \[payload\] kernel\_args enable offline-legacy-phase=4, GOP, validation, CPU transfer, retirement, registration and a 60 Hz vsync tick.
- configs/gtaxllte\_defconfig sets CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY=y.
- The workflow builds one reference kernel with a bootstrap probe archive, then rebuilds scripts/build-gop-legacy-display.py against that prelink plan and relinks the final kernel.

### Procedure {#display-procedure}

- Build the display kernel with scripts/package.sh --os 17 --prelink=true; download the prelinked-kernel artifact.
- Flash the kernel and ADT to HIDDEN and replace EFI/UniXNU/unixnu.toml with host/write-unixnu-config.py so the display boot arguments are active.
- Boot and read the bottom-row markers 295-305, then the first frame in the GOP.

### Development findings {#display-findings}

- The original IOMobileGraphicsFamily \_\_TEXT\_EXEC base is 0xfffffff00576c000 \(slide -0x1000000\) and its text SHA-256 is 2e044ee68c1650397e1435234ca6459206262e4c7ed709cb7131c6f664f9bd9b, matching the sheng/pipa legacy ABI reference without rebasing.
- The audit passes on this profile's prelinked candidate: 358 vtable slots, nine abstract leaves and the exact original surface, vsync and refresh-setter bytes.
- The backend uses the firmware GOP with QuartzCore's CPU renderer: NativeLegacyDisplay copies each validated full-frame BGRA/RGBA16F surface into the scanout mapping and retires it through the original completion body.
- The pinned GopFramebuffer e47c1b8 source is vendored because the workflow's UniXNU submodule is b0d812d, whose ioav/hotplug calls this board does not implement.
- The GPU trace, UFS DPU and Adreno fence symbols are stubbed because the T830 has no driver; the probe markers 295-305 and the full-width stage bars report the display lifecycle on the framebuffer.
- The first sequence registered the native subclass before IOKitBSDInit and stalled bsd\_autoconf after the display object was retained. Registering and starting the display from the late probe \(after IOKitBSDInit\) reached startHardware, start and registerService on hardware.
- The on-device stage bars show prepare/registration/init, late probe, Surface, GOP nub, startHardware and registerService \(silver\) with no failure bar; the first compositor swap \(bright green\) has not occurred because userland presentation is not running yet.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- Only the UEFI GOP is used: DECON/DSI, panel power, backlight and touch are not programmed by XNU. The render server draws with the CPU; the T830 GPU is a separate port.
- The display service registers, but no compositor frame has been submitted: the static trust cache, SystemOS union and Data volume are not configured yet, so backboardd/SpringBoard cannot present the UI.

### Next action {#display-next_action}

- Add the static trust cache and the Data/SystemOS startup to get a compositor frame; then add touch and the T830 GPU.

### Evidence {#display-evidence}

- `host`: [The legacy display ABI audit and every hardcoded family, surface, vsync and refresh byte check pass on this profile's prelinked candidate.](https://github.com/ahmedraafat-official/UniXNU-gtaxllte/blob/ca8a7a19c5bd984f20df6ddba15357ff500bc16f/docs/display-plan.md)
  Command: <code>python3.12 scripts/audit-mobile-graphics-legacy.py in the audit tree; the same checks are run by scripts/build-gop-legacy-display.py</code>. Revision: `006b531f56f2a6abd1691289a5ee0c22595836aa`.
- `device`: [The prelinked display kernel prepares the display, finds the IOSurface root, starts the GOP nub, reaches startHardware/start and publishes the IOMobileFramebuffer service \(full-width bars through the silver registration stage, no dark-red failure, no first-swap bar\).](https://github.com/ahmedraafat-official/UniXNU-gtaxllte/blob/ca8a7a19c5bd984f20df6ddba15357ff500bc16f/PHASE0.md)
  Command: <code>manual boot of the SM-T585 in TWRP-flashed HIDDEN kernel; photos IMG_7776/IMG_7777 show the stage bars</code>. Revision: `3ba51af27445a7c29369b6c2abd7d1ee8412aabb`.

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- Identify the input hardware, resources and existing component interfaces for this board.

### Configuration {#input-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for input.

### Procedure {#input-procedure}

- Follow the input stage in the porting guide and record the actual commands.

### Development findings {#input-findings}

- Collect the first input observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#input-next_action}

- Inventory the required input inputs before implementation.

### Evidence {#input-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`implemented`

### Hardware and dependencies {#gpu-inputs}

- The stock DTS GPU node is mali@11400000, reg 0x11400000+0x5000, compatible arm,mali, power-domain pd-g3d@10484000, interrupts JOB 282, MMU 283, GPU 281.
- The stock kernel reports Mali-T830 0x0830 r0p1. The CMU\_G3D block is at 0x11460000.

### Configuration {#gpu-configuration}

- A read-only Mali-T830 probe \(package/MaliT830Probe.cpp\) runs from the display late probe when gtaxllte-mali-probe=1; it reads the G3D power-domain state, CMU\_G3D and, only while the domain is on, the GPU ID/version/status.
- The probe is compiled into the display archive and panics with the register values; no GPU write is performed.

### Procedure {#gpu-procedure}

- Boot the display kernel with gtaxllte-mali-probe=1; photograph the panic screen.
- Record the G3D/CMU/GPU values; remove the probe argument before normal boots.

### Development findings {#gpu-findings}

- The Mali-T830 is Midgard v5 with a Job Manager; Mesa PanVK has no arch 5 backend, so the GPU needs a new PanVK backend and a NativeMali JM driver.
- M2 read-only probe on the SM-T585: pd=0x0000000f/0x0003000f \(G3D domain on\), CMU\_G3D mux=0x00200000, div=0, gate=0x000001ff/0x0000007f, gpu=0x08300010, L2=0x07100206, core=0. The T830 ID 0x0830 and the powered GPU are readable without any write.
- The G3D domain and CMU\_G3D gates are already on at UniXNU handoff; M3 can start with the soft reset/MMU/WRITE\_VALUE path and keep a rollback power-down sequence.
- The GPU plan and source fork live in UniXNU-mali-t830; the Mesa PanVK arch-5 backend is the M1 host build, the NativeMali JM kernel is the M3 device path.
- M3 first write on the SM-T585: the Panfrost v5 software reset completed \(reset=0, GPU\_INT\_RAWSTAT=0x100\), with pd=0x0000000f/0x0003000f, CMU\_G3D 0x00200000/0/0x1ff/0x7f, gpu=0x08300010 and l2=0x07100206.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- M2 is read-only and panics for the no-UART record. No GPU write, MMU, job, PanVK device or Metal path exists yet; the visible UI also needs the missing iPad Data/Preboot seed.

### Next action {#gpu-next_action}

- M3: port the G52 NativeMali JM base to the T830 v5, keep the confirmed soft reset, then enable the MMU and submit one WRITE\_VALUE job with a software fence.

### Evidence {#gpu-evidence}

- `device`: [The read-only T830 probe read the G3D domain on \(pd=0x0000000f/0x0003000f\), CMU\_G3D mux/div/gates \(0x00200000/0/0x1ff/0x7f\), GPU ID 0x08300010 \(T830 0x0830 r0p1\), L2 features 0x07100206 and core features 0 on the SM-T585.](https://github.com/ahmedraafat-official/UniXNU-gtaxllte/blob/ca8a7a19c5bd984f20df6ddba15357ff500bc16f/PHASE0.md)
  Command: <code>manual boot of the display kernel with gtaxllte-mali-probe=1; panic photo IMG_7780</code>. Revision: `a8ca317267c9c7df7b5ec6515f8b78c49a242309`.
- `device`: [The M3 probe issued the first T830 write: GPU\_INT\_MASK/CLEAR and GPU\_CMD\_SOFT\_RESET completed \(reset=0, GPU\_INT\_RAWSTAT=0x00000100\); GPU\_ID remained 0x08300010.](https://github.com/ahmedraafat-official/UniXNU-gtaxllte/blob/ca8a7a19c5bd984f20df6ddba15357ff500bc16f/PHASE0.md)
  Command: <code>manual boot of the display kernel with gtaxllte-mali-probe=1 gtaxllte-mali-reset=1; panic photo IMG_7784</code>. Revision: `2b5731ab9f99a1e1d4f49f4c303031658075e998`.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Identify the network hardware, resources and existing component interfaces for this board.

### Configuration {#network-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for network.

### Procedure {#network-procedure}

- Follow the network stage in the porting guide and record the actual commands.

### Development findings {#network-findings}

- Collect the first network observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### Current limits {#network-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#network-next_action}

- Inventory the required network inputs before implementation.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Identify the audio hardware, resources and existing component interfaces for this board.

### Configuration {#audio-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for audio.

### Procedure {#audio-procedure}

- Follow the audio stage in the porting guide and record the actual commands.

### Development findings {#audio-findings}

- Collect the first audio observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#audio-next_action}

- Inventory the required audio inputs before implementation.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- Identify the power hardware, resources and existing component interfaces for this board.

### Configuration {#power-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for power.

### Procedure {#power-procedure}

- Follow the power stage in the porting guide and record the actual commands.

### Development findings {#power-findings}

- Collect the first power observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#power-next_action}

- Inventory the required power inputs before implementation.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`planned`

### Hardware and dependencies {#packaging-inputs}

- Identify the image assembly hardware, resources and existing component interfaces for this board.

### Configuration {#packaging-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for image assembly.

### Procedure {#packaging-procedure}

- Follow the image assembly stage in the porting guide and record the actual commands.

### Development findings {#packaging-findings}

- The prelink build overrides the device patch series: native-only workarounds are excluded, while the early framebuffer bars, the NULL-safe kmem wrapper, the crypto-free platform UUID, the read-only eMMC probe and the IOKit trace squares stay in.
- The package step always fails at strip on the 49 MiB prelinked Mach-O; the prelinked-kernel artifact is uploaded with if: always\(\) and is the image written to HIDDEN.
- The payload step patches a copy of the prelinked kernel with the entry bars and the framebuffer panic screen before strip fails; that stage copy is uploaded with the raw kernel and is preferred when staging, because it renders panic arguments on the panel without a serial console.
- The prelink series now also carries the boot-phase trace squares \(startup/bootstrap\) and the boot-argument-gated early eMMC probe, so one image answers both the IOKit hang and the storage question.
- The prelink artifact upload now includes the stage kernel \(panic screen\), the stage ADT, and the driver archive path; the device build script compiles NativeDwMmc against the kernel compile record and the 0004 patch links it with the NativeDwMmc personality.
- The payload builder now generates the ADT sidecar before the strip step, so a failed prelinked package still yields a fresh kernel.macho.adt next to the patched kernel; staging the ADT is opt-in until it is compared with the working one.
- Device XNU patches are generated against the post-arch-series source, not the pristine XNU tree: offline-component-load-probes.patch inserts its probes between the bsd\_init comment and the function, so a context built from the pristine file no longer applies.
- The boot-phase squares showed the prelinked kernel completing PE\_lockdown\_iokit and then stopping before bsd\_init. The only blocking call between them is kperf\_init\_early\(\)-&gt;ml\_wait\_max\_cpus\(\); the native ArmCpu path does not call ml\_set\_max\_cpus\(\) on this board, so the boot now marks the maximum CPU count set explicitly before the VM restrictions and kperf.
- The first eMMC read completed with zero data: HCON\[9:7\]=2 means a 64-bit FIFO, and the probe consumed one 32-bit word per FIFO item. The probes now take the item width from HCON, read both words per item, and require RINTSTS DTO before reporting success.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#packaging-next_action}

- Inventory the required image assembly inputs before implementation.

### Evidence {#packaging-evidence}

Collect evidence using the next action.

## Diagnostics {#diagnostics}

`planned`

### Hardware and dependencies {#diagnostics-inputs}

- Identify the diagnostics hardware, resources and existing component interfaces for this board.

### Configuration {#diagnostics-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for diagnostics.

### Procedure {#diagnostics-procedure}

- Follow the diagnostics stage in the porting guide and record the actual commands.

### Development findings {#diagnostics-findings}

- The direct framebuffer bars are the primary early-boot diagnostic because the Apple console/panic path waits for hardware and can stay dark.
- The prelinked kernel reaches PE\_init\_iokit \(blue\); the IOKit trace squares now mark IOLibInit, OSlibkernInit, IOMachPortInitialize, the root nub and ConfigureIOKit to name the next stop.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#diagnostics-next_action}

- Inventory the required diagnostics inputs before implementation.

### Evidence {#diagnostics-evidence}

Collect evidence using the next action.

</div>
