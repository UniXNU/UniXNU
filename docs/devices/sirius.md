# Xiaomi Mi 8 SE \(sirius\)

[57UU/UniXNU-sirius](https://github.com/57UU/UniXNU-sirius)

<div v-pre>

Xiaomi Mi 8 SE boots XNU 23.6.0 and iPadOS 17.7.11 through U-Boot UEFI with persistent eMMC Data. All eight cores use 16 KiB pages. Adreno 616 uses 4 KiB GPU pages and NativeMetal ABI 2 for the phone UI. Networking, audio and suspend remain unfinished.

Source record: [porting.toml](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/porting.toml), `15300949db418c6512724b5c5e06ed7395011dfc`.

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
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `device-verified` |
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |
| [boot-chain](#boot-chain) | `device-verified` |

## Configuration {#configuration}

`device-verified`

Components: `ArmDTPlatform`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- Xiaomi Mi 8 SE with SDM710, 6 GiB of DRAM and eMMC. The SoC feed owns GIC-500, the 19.2 MHz counter and PSCI over SMC.
- The iPad7,1 21H461 profile supplies the IPSW identity, prelink roots, slide, early initializer and original trust modules.

### Configuration {#configuration-configuration}

- Format 2 resolves ARM64, SDM710, iPadOS and the device in that order. Keep patches/xnu/series last. The default CPU page size is 16384.
- The presentation identity is iPhone13,2 with a D53g phone layout. The system volumes and prelink remain on the iPad7,1 profile.

### Procedure {#configuration-procedure}

- Run scripts/prepare-unixnu.sh to clone or check the sibling 57UU/UniXNU checkout. Select sirius\_defconfig, fetch sources and inspect ./unixnu status --json and ./unixnu tree.

### Development findings {#configuration-findings}

- Kernel, Data seed and porting checks use 57UU/UniXNU at 3d137320318c3076cc20d27df4c1a98587b519f0. The fork already includes the component catalog and packager changes.
- Profile lists replace inherited values. A selected component must reach the archive list or have a named embedding recipe. The Adreno6xx build is embedded in build-sirius-gpu.py.
- The launchd mount phases require a boot-set identity under /chosen. Preserve the Data UUID and both read-only SHNGROOT windows on updates.

### Completion criteria {#configuration-completion}

- The selected layers resolve to the expected pins and the finished image starts the eight-core system, applications and graphics service.

### Current limits {#configuration-limits}

- These partition bounds, PMIC configuration and volume identities are specific to the reference phone.

### Next action {#configuration-next_action}

- After changing a source pin, inspect the patch order, archive list, ADT, trust modules and Data UUID before deploying.

### Evidence {#configuration-evidence}

- `device`: [The 21H461 image reached launchd, SpringBoard and backboardd with eight CPUs, 28 read-only application views and the selected phone canvas.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Board overrides, geometry, resources and component ownership.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/board.toml)

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- The pinned U-Boot provides GOP, eMMC, EFI services and a FAT volume on vendor. The framework supplies UniXNU.efi.

### Configuration {#firmware-configuration}

- The payload loader selects Payloads/DarwinBoot.efi through EFI/UniXNU/unixnu.toml. Boot files and the automatic boot marker live on the same volume.

### Procedure {#firmware-procedure}

- Verify the completed FAT image, reboot with the normal boot environment and inspect the XNU memory window and first GPU copy.

### Development findings {#firmware-findings}

- The build verifies the GMU, SQE and ZAP files against their pinned digests before embedding them. See proprietary-files.txt for firmware provenance.
- DarwinBoot prepares only the SGIs before ExitBootServices. ArmCpu unmasks INTID 19 after it has a handler.
- The firmware reports free runs and the merged UEFI map under /chosen. Physical placement can change across builds.

### Completion criteria {#firmware-completion}

- The marker selects the EFI entry, DarwinBoot loads the kernel and sidecars, and XNU publishes its memory and display geometry.

### Current limits {#firmware-limits}

- This device uses the U-Boot finalizer. The standard UEFI firmware builders for other devices do not generate its boot partition.

### Next action {#firmware-next_action}

- Check the GIC mask, GOP stride and final memory map after changing either EFI binary.

### Evidence {#firmware-evidence}

- `device`: [An unattended reboot reached XNU, reported the 0xaa000000-byte window and presented the 1170 by 2532 surface through GOP.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Firmware URLs, SHA-256 digests and the source of each system module.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/proprietary-files.txt)
- `source`: [Firmware memory and interrupt handoff.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/drivers/DarwinBoot/DarwinBootPkg/Driver/DarwinBoot.c)

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Six Kryo 360 efficiency cores and two performance cores use Affinity1 0 through 7. GICD is at 0x17a00000 and GICR at 0x17a60000.

### Configuration {#cpu-configuration}

- ArmCpu claims the eight CPU nodes with sheng-smp=1, cpus=8, armcpu-self-ipi=1 and armcpu-timer-intid=19. Enable the native architectural timer and PAN.

### Procedure {#cpu-procedure}

- Capture SIRIUS core for each MPIDR. Check CurrentEL, ID\_AA64MMFR0\_EL1 and TG0/TG1 on all eight cores against the active 16 KiB configuration.

### Development findings {#cpu-findings}

- The virtual timer is PPI 3, INTID 19. The BCM local interrupt route is absent. The board keeps GIC affinity routing enabled.
- The six little cores report MMFR0 0x101122 and the other two report 0x101124. All advertise TGran16=1. EL1 uses TG0/TG1 2/1 for 16 KiB pages.
- The native PAN configuration is required for copyin and copyout across exception entry and context switches.

### Completion criteria {#cpu-completion}

- All eight CPUs report matching page settings and the kernel reaches a working user space with the board timer.

### Current limits {#cpu-limits}

- The records confirm active cores and granules. Timer and IPI latency per core remain unmeasured.

### Next action {#cpu-next_action}

- Collect independent interrupt counts on each cluster when changing interrupt or idle handling.

### Evidence {#cpu-evidence}

- `device`: [Cores 0 through 7 reported EL1, TGran16=1, TCR 0x226519a519 and TG0/TG1 2/1. The launchd checkpoint confirmed 16384-byte pages.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.

## Memory and DMA {#memory}

`device-verified`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#memory-inputs}

- The DTS describes 0x17d6c0000 bytes starting at 0x80000000. The panel lives at 0x9c000000. DarwinBoot chooses one available contiguous window.
- SDCC1 ADMA2 needs 32-bit DMA buffers. The GPU uses 4 KiB pages in its own SMMU.

### Configuration {#memory-configuration}

- The 16 KiB XNU 10063 configuration uses 39-bit virtual addresses and 32 MiB bootstrap blocks. The active package and image checks require this CPU page size.
- Keep the kernel page size separate from GPU descriptors. Check DWC3 DMA alignment and width. Leave the application SMMU stream registers as configured by firmware.

### Procedure {#memory-procedure}

- Check NEMMC window and SIRIUS startup against kernel.json. Exercise the cross-page client command test, eMMC and USB transfers before interactive rendering.

### Development findings {#memory-findings}

- Before reusing an intermediate user page table, invalidate the full range covered by its descriptor. Keep ordinary leaf invalidations local to the affected pages.
- The 0xaa000000-byte allocation crosses 4 GiB, so the eMMC transport explicitly bounds its bounce buffer. The GPU subdivides each CPU page into four SMMU pages.

### Completion criteria {#memory-completion}

- The native kernel executes applications, performs DMA and switches GPU address spaces without translation stalls.

### Current limits {#memory-limits}

- XNU owns about 2.66 GiB. The upper physical ranges and firmware allocations need a separate memory-handoff study.

### Next action {#memory-next_action}

- Recheck free UEFI runs and reserved ranges before increasing the owned window. Stress page-table reuse after XNU upgrades.

### Evidence {#memory-evidence}

- `device`: [XNU reported 16384-byte pages, DWC3 allocated 0x4000 bytes, the GPU reported 4096-byte descriptors and the two-page client command verified successfully.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.

## Storage and root {#storage}

`device-verified`

### Hardware and dependencies {#storage-inputs}

- SDCC1 controls the eMMC. The GPT places vendor at LBA 11010048 and userdata at 17301504 through 122142686, in 512-byte sectors.
- The original 21H461 kernelcache supplies IOStorageFamily imports. SHNGROOT describes the two read-only OS images.

### Configuration {#storage-configuration}

- NativeEmmc uses a 256-block ADMA2 transfer limit. Preserve tuned HS200 at 100 MHz and 8-bit width only after checking the handoff, GPT and multiblock reads.
- The Data container begins at LBA 35627008 for this image. sirius-data-write=1 enables its 16777216 sectors. The transport checks the request against that window and the outer partition.

### Procedure {#storage-procedure}

- Check storage bindings against the selected OS prelink. Verify the eMMC handoff, window lengths, clean mount flags, fsck result and orderly unmount in a timed test.

### Development findings {#storage-findings}

- Keep the transport lock through the final copy to prevent concurrent reads from swapping blocks. Poll card status after writes and flush the card cache.
- OS is 17303552+11870275 sectors and SystemOS is 29175808+6451200. The APFS device number varies with enumeration. Use volume identity to match Data.
- The 16 KiB kernel validates original code-signature slots. In the normal boot, the eMMC read counter advanced by 31084544 bytes between launchd and fsck.

### Completion criteria {#storage-completion}

- The existing Data volume mounts read-write, both system windows remain read-only and fsck exits successfully.

### Current limits {#storage-limits}

- The geometry is image-specific. A fresh seed changes the APFS UUID and cannot serve as a routine update. The development SystemOS mount uses the existing owner-root policy.

### Next action {#storage-next_action}

- Confirm clean unmount and matching volume identity before recovery tests. Re-derive IOStorageFamily imports on an OS change.

### Evidence {#storage-evidence}

- `device`: [The normal image retained tuned 100 MHz HS200, validated the GPT, mounted the existing clean Data container and completed fsck with status 0.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [The timed build unmounted Data and completed the system unmount sequence.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-long-run.log)

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- The handoff GOP is 1080 by 2240 with a 4320-byte row stride. UIKit uses the phone identity and the original CollectionsPoster resources.

### Configuration {#display-configuration}

- Use 390 by 844 points at 3x, with a 15-point corner radius and a split status bar. Keep panel coordinates native. The A616 scales the 1170 by 2532 canvas.
- GopFramebuffer coordinates the producing IOSurface fence and its own presentation fence. A work-loop timer checks pending producers and supplies the 60 Hz compositor tick.

### Procedure {#display-procedure}

- Compare the full panel self-test to the source, preview the physical cutout and check frame grids while entering App Library and leaving Settings. Compare fb copies to GPU frames.

### Development findings {#display-findings}

- Use the device corner radius independently of the iPhone point geometry. The phone wallpaper collection needs an index and decoded assets from the pinned 21H461 image.
- The display queue acquires a read only after outstanding producers finish and retires the swap after copying. The scheduler gives a waiting display priority at the next submission boundary.

### Completion criteria {#display-completion}

- The status bar fits around the panel cutout, App Library retains its background and sampled frames match the hardware output within the scaling tolerance.

### Current limits {#display-limits}

- The driver can fall back to CPU copies. Compositor ticks do not measure physical vblank. App Library and large blur transitions still have long frame intervals.

### Next action {#display-next_action}

- Measure the physical panel timing and correlate producer waits with slow frames before changing render policy.

### Evidence {#display-evidence}

- `device`: [The normal build scaled the phone canvas to 1080 by 2240 and recorded 5199 GPU frames for 5199 copies at the final capture checkpoint.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Enter and leave App Library with no out-of-tolerance samples.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-panels.log)
- `source`: [Full-screen scale and Settings exit samples.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-bringup.log)

## Input {#input}

`device-verified`

Components: `ShengHidInput`, `ShengNovatekTouch`, `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- The ST FTS521 is at I2C address 0x49 on QUP1 SE1 at 0x0a84000. The interrupt uses GPIO125 and reset uses GPIO99.

### Configuration {#input-configuration}

- Use sirius-touch=1, sirius-touch-hid=1, touch-hid=1 and dk=0. ShengHidInput brings catalog dependencies on ShengNovatekTouch and QcomGeniSpi. The physical transport here is the board I2C driver.

### Procedure {#input-procedure}

- Check the chip ID, combined HID publication and IOHIDEventDriver match. Perform physical swipes and compare down and up counts with the continuing presentation counter.

### Development findings {#input-findings}

- The combined keyboard and touch collection is handled by the kernel event driver. The controller uses native coordinates across the full panel.
- The installed image accepts physical touch input and has no gesture generator.

### Completion criteria {#input-completion}

- The physical panel reports contact and release and drives scrolling, page changes and application transitions.

### Current limits {#input-limits}

- The ADT describes power and volume buttons. Physical button handling, multi-touch edge cases and wake gestures require additional testing.

### Next action {#input-next_action}

- Check contact continuity during simultaneous touches near every edge and after display power transitions.

### Evidence {#input-evidence}

- `device`: [FTS521 identification and IOHIDEventDriver publication succeeded. The normal startup trace recorded 77 physical down and 77 up events in 260 seconds.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.

## GPU {#gpu}

`device-verified`

Components: `Adreno6xx`, `AdrenoPM4`, `AdrenoFirmware`, `ArmSmmu4K`.

### Hardware and dependencies {#gpu-inputs}

- The A616 reports chip ID 0x06010500. Its dedicated SMMU is at 0x05040000. Power CX before accessing it. Use board firmware for the GMU, SQE and authenticated A615-family ZAP.
- NativeMetal and the Gen6 patches are pinned by scripts/metal/native-inputs.toml. Mesa provides the static compiler libraries. The kernel consumes the pinned Adreno6xx source with an SDM710 patch.

### Configuration {#gpu-configuration}

- sirius-gpu=4 with sirius-metal=2 selects the native driver and ABI 2. Mode 3 selects the A2D display path. NativeMetal ABI 2 is the only supported Metal package.
- Use HFI v1, gfx.lvl at 0x30050 and a 430 MHz request. SID 5 uses CB1 for the GMU. SID 0 uses CB0 for GPU address spaces. GPU mappings and access manifests use 4096-byte units.

### Procedure {#gpu-procedure}

- Run scripts/test-sirius-native-metal.sh. Check graphics.json and the two pinned hashes. Run a pre-mount test, then use a timed build for GPU primary, NativeMetal and presentation counters.
- Measure completed swaps with time requests and inspect separate grid requests. Wait for the queue to drain before comparing submitted and retired.

### Development findings {#gpu-findings}

- CPU pages can cover multiple GPU mappings. Maintain the imported IOSurface cache before submission and after a completed write. Release references only after completion. Incomplete manifests take the conservative path.
- A616 uses 32 VSC pipes, 512 KiB GMEM with a 16 KiB reserve and 32 by 32 alignment. The instrumented GMEM run reached 29944 nested buffers. System-memory rendering gave lower median Settings scroll and exit times.
- The native module directly emits PM4. Its ten dynamic imports are system libraries. It has no runtime dependency on metal2vulkan, the Vulkan loader or Turnip.

### Completion criteria {#gpu-completion}

- The CP writes its fence, the client crosses a page boundary and actual Metal draws retire with matching hardware frame counts and no faults.

### Current limits {#gpu-limits}

- This is a tested compositor and application subset. Some sandboxed processes receive an access denial. Measure can trap after requesting its device. Camera and AR remain unavailable.

### Next action {#gpu-next_action}

- Profile long frames and validate more shader, synchronization and application workloads while preserving client access checks.

### Evidence {#gpu-evidence}

- `device`: [The installation verified ABI 2, the two-page client command, the separate mount and 5593 completed render submissions out of 5593 at the final checkpoint.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Same-kernel comparison including PM4 draw, nested execution, ranges, retries, presentation and frame intervals.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-metal.log)
- `source`: [Hardware fences, full-panel test, application exit and the Measure failure.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-bringup.log)
- `source`: [Content-pinned user-space sources and Gen6 patch set.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/scripts/metal/native-inputs.toml)

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- The reference radio and board firmware still need an inventory.

### Configuration {#network-configuration}

- The current profile selects no network device.

### Procedure {#network-procedure}

- Match the vendor hardware tree and firmware inventory before probing a transport.

### Development findings {#network-findings}

- The development service selection also limits networking daemons. Maps has no live network content.

### Completion criteria {#network-completion}

- Verify association, traffic and recovery on each enabled interface.

### Current limits {#network-limits}

- Neither working wireless networking nor cellular service is claimed.

### Next action {#network-next_action}

- Identify the WCN device and transport from the vendor tree.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- The codec, DSP, routing and firmware on this unit still need an inventory.

### Configuration {#audio-configuration}

- The current profile selects no audio component.

### Procedure {#audio-procedure}

- Trace the vendor routes and power dependencies before testing playback.

### Development findings {#audio-findings}

- The current display and Metal changes do not provide a sound path.

### Completion criteria {#audio-completion}

- Exercise playback and capture for each implemented route.

### Current limits {#audio-limits}

- No route has been verified.

### Next action {#audio-next_action}

- Identify the codec and DSP dependencies.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`device-verified`

Components: `AppleKeyStoreState`.

### Hardware and dependencies {#power-inputs}

- PSCI supports reset and CPU start. PM660 exposes the fuel gauge, USB power and RTC through SPMI. The clusters use Qualcomm cpufreq-hw.

### Configuration {#power-configuration}

- Keep sleep-disabled=1. Use sirius-power=2 for the power source and sirius-cpufreq=1 for the highest non-boost requests. Set rtc0 only after checking the individual unit.

### Procedure {#power-procedure}

- Verify IOPMPowerSource registration and observe voltage, temperature and USB state across the boot. Test a normal shutdown separately from suspend.

### Development findings {#power-findings}

- The clock driver checks both cluster domains again after secondary startup. A clock vote and an effective rate are different measurements.
- The development AppleKeyStoreState service answers state queries. It stores no keys and offers no hardware-backed protection.

### Completion criteria {#power-completion}

- The power source registers, reports changing readings and survives an orderly reset.

### Current limits {#power-limits}

- Suspend, button behavior, charge calibration and dynamic clock policy remain open. This development device cannot provide secure key storage.

### Next action {#power-next_action}

- Compare gauge readings with independent measurements before introducing power policy or suspend.

### Evidence {#power-evidence}

- `device`: [PM660 published IOPMPowerSource with a 100 unit maximum and reported USB present and battery measurements during the normal boot.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Thermal and load samples with an orderly APFS close and reset.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-long-run.log)

## Image assembly {#packaging}

`device-verified`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- UniXNU Format 2 supplies the 21H461 OS profile, XnuPrelink, the shared scripts/package.sh template and EFI build inputs. The release uses the Sirius U-Boot packager.
- The original IPSW supplies StaticTrustCache and Cryptex1,SystemTrustCache. The selected graphics plugin must be signed and paired with its exact trust bundle and addon.

### Configuration {#packaging-configuration}

- Use scripts/xnu-container.sh release --os 17 and select --gpu-backend native with the matching arguments and assets in docs/build.zh-CN.md.
- The package fixes arch.page\_size at 16384 and selects the native backend. Preserve the kernel, boot, payload and manifest as one set.

### Procedure {#packaging-procedure}

- Verify the template against UniXNU, run the host tests and use scripts/flash-sirius.py --work W without --apply for offline checks. Compare page\_size, command line, kernel and payload hashes with the intended release.

### Development findings {#packaging-findings}

- Framework integration lives in 57UU/UniXNU. The device preparation step checks existing copies without applying patches or switching branches.
- The release container mounts both checkouts at their host paths. The packager installs the EFI binaries, ADT, signed resources and boot marker. Verify the CPU page size in kernel.json.
- The prelink recipe can derive storage bindings from the OS profile before the first kernel output exists. The final verifier rejects mixed driver and trust files and test-only arguments in normal images.

### Completion criteria {#packaging-completion}

- The manifest validates offline and the selected kernel, boot image and payload pass the on-device startup checkpoints.

### Current limits {#packaging-limits}

- The build requires an owner-provided IPSW, SDK and matching toolchain. Boot image and FAT metadata can change across builds. Compare the signed inputs and recorded outputs individually.

### Next action {#packaging-next_action}

- Check the dry run and validate the complete 16 KiB package after any toolchain or profile change.

### Evidence {#packaging-evidence}

- `device`: [The 52068352-byte prelinked kernel booted with 16 KiB CPU pages and the paired native graphics assets. The manifest and release evidence identify all three images.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Tested preparation, packaging, validation and deployment commands.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/build.zh-CN.md)

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- DWC3 exports a CDC-ACM stream. The kernel adds process exec and exit events, eMMC read counters, page size, per-core translations and independent render and presentation counters.

### Configuration {#diagnostics-configuration}

- Use sirius\_usb=2 and sirius-spawn-log=1. Pixel and interval requests require a separate timed test with sirius-shot=1. Keep input fixtures and temporary performance probes out of normal builds.

### Procedure {#diagnostics-procedure}

- Use distinct log files for each USB interval of at most 280 seconds. Check continuity with the kernel timestamps. The ring may replay earlier output when the host reconnects.
- Correlate a process exit with the shutdown marker and the last completed GPU work. For startup use differences of the 19.2 MHz counter and the eMMC byte counter.

### Development findings {#diagnostics-findings}

- The first host column records arrival time and restarts with each capture. Use the 19.2 MHz kernel counter for launchd to fsck measurements. The normal boot took 0.856 seconds over this interval.
- The normal build reports render totals. Timed builds add command types and access ranges. Timing requests read only completion timestamps. Separate grid requests sample the source and output with a channel tolerance of four for scaled frames.
- The first-boot migration remains skipped. Read-only views and verified file-ID lookup expose the staged system bundles. The development watchdog and stackshot limitations remain in force.

### Completion criteria {#diagnostics-completion}

- Trace a normal deployment to user-space graphics and distinguish failures from clean exits and test shutdown.

### Current limits {#diagnostics-limits}

- Some launch services and widgets still fail or consume substantial CPU. The USB log can drop bytes. A capture is evidence only for its observation window.

### Next action {#diagnostics-next_action}

- Compare widget startup against the process timeline and repeat transition measurements on the same image before revising scheduling.

### Evidence {#diagnostics-evidence}

- `device`: [Two 260-second captures after reboot showed normal exits of Settings and Magnifier, a subsequent Settings launch and no panic, GPU error or exit of SpringBoard or backboardd.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Timed shutdown and background CPU warnings.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-long-run.log)
- `source`: [Sample counts and pixel checks in both directions of the App Library transition.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-panels.log)

## boot-chain {#boot-chain}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#boot-chain-inputs}

- ABL starts the pinned 57UU U-Boot on boot. U-Boot provides the UEFI interface to the 256 MiB FAT payload on vendor p80. The EFI loader then invokes DarwinBoot.

### Configuration {#boot-chain-configuration}

- The normal environment honors explicit BCB requests, checks /EFI/UniXNU/BOOTUNIXNU on mmc 0:50, then uses the existing fallback path. The development environment waits for USB.

### Procedure {#boot-chain-procedure}

- Build the development and normal loaders from the pinned submodule. Verify the DTB and intended mode offline. Confirm the serial, product, loader, SHNGROOT and GPT layout.
- Use direct flash. The development loader checks the vendor data in four 64 MiB reads and checks the complete normal boot image before rebooting. Do not download and launch a temporary boot image.

### Development findings {#boot-chain-findings}

- The assembled tree selects UniXNU/package for BOOTAA64.EFI and the board driver for DarwinBoot.efi. The payload report records the hashes of both programs.
- mmc 0:50 is p80 in hexadecimal. The USB gadget maps boot\_a and vendor\_a to the unslotted partitions. A failed optional super probe does not describe the subsequent flash or CRC result.
- The regular environment leaves no pending BCB request when starting XNU. A development payload can resume from installed media after verification.

### Completion criteria {#boot-chain-completion}

- A full reset through the normal U-Boot starts the installed XNU image without host intervention. CRCs match every written extent.

### Current limits {#boot-chain-limits}

- These checks require the Sirius development gadget. A copy of boot and vendor cannot restore the user data partition.

### Next action {#boot-chain-next_action}

- Recheck both environments and recovery access after each change to U-Boot or the partition layout.

### Evidence {#boot-chain-evidence}

- `device`: [Four vendor readbacks and one boot readback matched the host. Reboot succeeded and the first GOP copy arrived at 64.0 seconds of the normal capture.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Boot selection, partition aliases and read-only layout probes.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/uboot/unixnu-sirius.env)

</div>
