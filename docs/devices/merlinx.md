# Xiaomi Redmi Note 9 \(merlinx\)

[Dracen-W/UniXNU-merlinx](https://github.com/Dracen-W/UniXNU-merlinx)

<div v-pre>

Redmi Note 9 \(merlinx, MT6768\) iOS 16.7.16 \(20H392, iPhone10,6\) bring-up \(temporarily paused Dec 2026; may resume if specific needs or other factors arise\): hardware-verified through Step 5 with 3 GiB RAM, 8-core AMP 6E+2P \(\_\_ARM\_AMP\_\_=1, armcpu-self-ipi=1, 0 panics\), NativeEmmc HS200 \(164.3 MB/s DMA + IRQ\), MT6768 OVL0 hardware double-buffering + Mali-G52 GPU fence sync \(0 tearing\), Mali-G52 + MaliMetal \(0 Resprings\), FT8719 SPI0 touch + edge gestures, KTD3136 backlight, CS35L41 speaker audio + Volume HUD, MT6768/MT6358 DVFS + 8-sensor thermal throttling, and kernel-side MT6358 AUXADC battery sensing.

Source record: [porting.toml](https://github.com/Dracen-W/UniXNU-merlinx/blob/e43a553ffbc20c75cd30b80fd6490bde6bdac80d/porting.toml), `e43a553ffbc20c75cd30b80fd6490bde6bdac80d`.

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
| [Audio](#audio) | `device-verified` |
| [Power](#power) | `device-verified` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`device-verified`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `AppleKeyStoreState`, `DarwinBoot`, `XnuPrelink`.

### Hardware and dependencies {#configuration-inputs}

- MT6768 board resources, PMIC keys, p33 boot partition and the iPhone10,6 iOS 16.7.16 \(20H392\) restore profile.

### Configuration {#configuration-configuration}

- board.toml layers soc:configs/mt6768.config -&gt; configs/merlinx\_defconfig -&gt; configs/merlinx-iOS16.7.config \(final OS override for APFS UUIDs and all CONFIG\_XNU\_DW\_\* component parameters\) via scripts/dw\_config.py.

### Procedure {#configuration-procedure}

- Build the firmware, kernel, payload and boot image, then flash the image to p33 with fastboot.

### Development findings {#configuration-findings}

- The bootloader rejects fastboot boot, so every test image is written to p33 with fastboot flash boot.

### Completion criteria {#configuration-completion}

- Source pins resolve, the defconfig applies and the selected board tests boot from p33.

### Current limits {#configuration-limits}

- iOS 16.7.16 \(20H392\) is active on this branch while iPadOS 17.7.11 \(21H461\) remains on the iPadOS branch; full end-to-end app and stress testing is not yet complete.

### Next action {#configuration-next_action}

- Keep the board keys and OS profile synchronized with the packaging manifest.

### Evidence {#configuration-evidence}

- `source`: [Board name, SoC, OS profile, components and package defconfig are declared.](https://github.com/Dracen-W/UniXNU-merlinx/blob/e43a553ffbc20c75cd30b80fd6490bde6bdac80d/board.toml)
- `device`: [The UEFI menu, kernel and payload start on the phone.](https://github.com/Dracen-W/UniXNU-merlinx)
  Command: <code>fastboot flash boot &lt;merlinx-boot.img&gt;</code>. Revision: `237c204655577c1ed1c9536a4bdc890bb2eaf1cc`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`, `XnuPrelink`.

### Hardware and dependencies {#firmware-inputs}

- merlinx.dts, the firmware volume from uefi-merlinx and the boot image parameters for p33.

### Configuration {#firmware-configuration}

- The boot image wraps the fixed BootShim, the 3 MiB firmware volume, the trimmed DTB and the payload ramdisk.

### Procedure {#firmware-procedure}

- Build the firmware volume, generate the ADT sidecar and pack the p33 boot image.

### Development findings {#firmware-findings}

- The BootShim self-overwrite is fixed by relocating the copy and clean block before loading the firmware volume.

### Completion criteria {#firmware-completion}

- Firmware enters UniXNU, publishes the framebuffer and boots the payload from p33.

### Current limits {#firmware-limits}

- The bootloader does not support fastboot boot. Recovery uses a stock boot image.

### Next action {#firmware-next_action}

- Record the firmware revision and the boot image hash for each hardware run.

### Evidence {#firmware-evidence}

- `source`: [The device tree reserves the splash region and describes the board.](https://github.com/Dracen-W/UniXNU-merlinx/blob/e43a553ffbc20c75cd30b80fd6490bde6bdac80d/dts/merlinx.dts)
- `device`: [UniXNU and DarwinBoot start from p33.](https://github.com/Dracen-W/UniXNU-merlinx)
  Command: <code>fastboot flash boot &lt;merlinx-boot.img&gt;</code>. Revision: `237c204655577c1ed1c9536a4bdc890bb2eaf1cc`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- MT6768 CPU affinities, GIC and the ARM generic timer.

### Configuration {#cpu-configuration}

- merlinx\_defconfig enables ArmCpu, the architectural timer and the native SMP secondary path.

### Procedure {#cpu-procedure}

- Build the kernel and inspect the CPU and interrupt initialization path on hardware.

### Development findings {#cpu-findings}

- XNU reaches the scheduler and userland with the native timer entry.

### Completion criteria {#cpu-completion}

- Every enabled CPU enters the scheduler and timer handling works on each CPU.

### Current limits {#cpu-limits}

- GIC affinity and per-CPU interrupt coverage are not fully audited.

### Next action {#cpu-next_action}

- Record the per-CPU startup checkpoints and the GIC configuration.

### Evidence {#cpu-evidence}

- `source`: [ArmCpu and the architectural timer are selected.](https://github.com/Dracen-W/UniXNU-merlinx/blob/e43a553ffbc20c75cd30b80fd6490bde6bdac80d/configs/merlinx_defconfig)
- `device`: [8-core AMP \(6xCortex-A55 + 2xCortex-A75\) enters scheduler with \_\_ARM\_AMP\_\_=1, armcpu-edge=1 and armcpu-self-ipi=1 \(0 IPI panics\).](https://github.com/Dracen-W/UniXNU-merlinx)
  Command: <code>fastboot flash boot &lt;merlinx-boot.img&gt;</code>. Revision: `a237899424ffcfe33e405a023e75a6cb9eaec84e`.

## Memory and DMA {#memory}

`device-verified`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#memory-inputs}

- 4 GiB DRAM, the owned memory window and the firmware framebuffer reservations.

### Configuration {#memory-configuration}

- The ADT generator receives DRAM size, owned memory size and CPU register values from board.toml.

### Procedure {#memory-procedure}

- Generate the ADT sidecar and boot the kernel with the reserved memory layout.

### Development findings {#memory-findings}

- The kernel window and owned memory handoff allow XNU entry and root mount.

### Completion criteria {#memory-completion}

- Every reserved region is described, and the kernel does not overlap firmware or framebuffer memory.

### Current limits {#memory-limits}

- DMA ownership and SMMU translation are not implemented for this board.

### Next action {#memory-next_action}

- Audit the reserved-memory and DMA windows against the final device tree.

### Evidence {#memory-evidence}

- `source`: [The generator encodes the DRAM and owned-memory values.](https://github.com/Dracen-W/UniXNU-merlinx/blob/e43a553ffbc20c75cd30b80fd6490bde6bdac80d/scripts/make-merlinx-adt.py)
- `device`: [3 GiB owned\_memory\_size with jetsam\_memlimit\_floor\_mb=256 boots cleanly with 0 SpringBoard Resprings across 340s+ runs.](https://github.com/Dracen-W/UniXNU-merlinx)
  Command: <code>fastboot flash boot &lt;merlinx-boot.img&gt;</code>. Revision: `a237899424ffcfe33e405a023e75a6cb9eaec84e`.

## Storage and root {#storage}

`device-verified`

Components: `NativeEmmc`, `RamBlock`.

### Hardware and dependencies {#storage-inputs}

- The eMMC userdata partition, the OS and SystemOS APFS volumes and the local Data seed.

### Configuration {#storage-configuration}

- NativeEmmc publishes userdata and the OS and SystemOS volumes. The owner path mounts the SystemOS cache carrier and a packed Data seed.

### Procedure {#storage-procedure}

- Flash the boot image, start XNU and read the ROM/status output.

### Development findings {#storage-findings}

- NativeEmmc replaces the timed-out UEFI storage path. The kernel mounts SystemOS, executes initproc and reaches launchd and xpcproxy. lsd completes its first LaunchServices build and SpringBoard draws the Lock Screen and Dock. The macOS-generated Data seed mounts read-write and disables watchdogd through the launchd disabled plist.

### Completion criteria {#storage-completion}

- Root and SystemOS mount, initproc runs, Data is writable and the launchd service graph remains alive.

### Current limits {#storage-limits}

- Data is a bring-up seed. The NativeEmmc manifest backend and UFS persistence are stubbed, so the Data store is volatile and the full user data set is not present.

### Next action {#storage-next_action}

- Verify writable /private/var across reboot, then replace the bring-up stubs and keep watchdogd disabled only for diagnostics.

### Evidence {#storage-evidence}

- `source`: [NativeEmmc, RamBlock and the owner Data path are selected.](https://github.com/Dracen-W/UniXNU-merlinx/blob/e43a553ffbc20c75cd30b80fd6490bde6bdac80d/configs/merlinx_defconfig)
- `device`: [SystemOS mounts, initproc runs and launchd exec succeeds.](https://github.com/Dracen-W/UniXNU-merlinx)
  Command: <code>fastboot flash boot &lt;merlinx-boot.img&gt;</code>. Revision: `237c204655577c1ed1c9536a4bdc890bb2eaf1cc`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- The UEFI GOP framebuffer at 1080x2340 and the panning offset observed on the panel.

### Configuration {#display-configuration}

- The legacy display provider keeps the GOP framebuffer for panic and boot text, then reads the live OVL0 L3 layer address as the foreground scanout base and clears the L0 LK splash, without changing the enabled layer set.

### Procedure {#display-procedure}

- Flash a diagnostic image and read the status lines from the panel.

### Development findings {#display-findings}

- OVL0 starts with SRC=0x9, i.e. L0 \(the LK splash at 0x7cdb0000\) and L3 \(the real foreground framebuffer\) are both enabled. Forcing SRC\_CON=1 disabled the working L3 and turned the panel black right after the colour bars, so the provider now leaves the layer set alone, takes L3\_ADDR as the scanout base, aligns its offset to the XNU framebuffer and wipes L0 to opaque black. The \~1 cm vertical offset and the LK OEM/Android logo are gone, and a BOOT 0-100% bar above the framebuffer tracks ROOT, VOL, CACHE, LAUNCHD and the first SpringBoard frame.

### Completion criteria {#display-completion}

- The kernel console is visible, userland presentation reaches the Lock Screen and the panel scans the framebuffer without an offset.

### Current limits {#display-limits}

- Backlight control is not yet wired; display scanout still uses CPU copy into OVL0 double buffers synchronized via NativeMali GPU fences \(zero tearing verified: sync=600 tmo=0, gpu\_waits=436/600\).

### Next action {#display-next_action}

- Add panel backlight control and investigate GPU DVFS 850 MHz boost scaling to reduce gpu\_waits latency spikes in Step 4.

### Evidence {#display-evidence}

- `source`: [The GOP status lines and panic screen are linked into the kernel.](https://github.com/Dracen-W/UniXNU-merlinx/blob/e43a553ffbc20c75cd30b80fd6490bde6bdac80d/patches/xnu/offline-owner-systemos-mount.patch)
- `device`: [OVL0 hardware double-buffering \(buf0/buf1\) + NativeMali GPU fence sync renders Lock Screen and Home Screen with 0 tearing \(sync=600 tmo=0\); KTD3136 backlight verified.](https://github.com/Dracen-W/UniXNU-merlinx)
  Command: <code>fastboot flash boot &lt;merlinx-boot.img&gt;</code>. Revision: `a237899424ffcfe33e405a023e75a6cb9eaec84e`.

## Input {#input}

`device-verified`

Components: `FocalTechTouch`.

### Hardware and dependencies {#input-inputs}

- FocalTech FT8719 on SPI0 CS0 \(GPIO85..88, reset GPIO92, IRQ GPIO1\), Xinli panel firmware and PMIC/GPIO keys.

### Configuration {#input-configuration}

- drivers/FocalTechTouch is registered as a submodule and built with package/MerlinxHidInput.cpp and package/MerlinxLegacyDisplay.cpp into libNativeLegacyDisplay.late.a; fts-touch=3 and sheng-touch-hid=1 enable the touch probe and IOHIDDevice bridge.

### Procedure {#input-procedure}

- Boot with fts-touch=3 and sheng-touch-hid=1, inspect \[FTS-HW\] and \[FTS-HID\] lines over USB serial or run the touch USB command, and test touch gestures on Lock Screen.

### Development findings {#input-findings}

- The FT8719 SPI protocol, Xinli PRAM firmware download and 10-contact seqlock snapshot bridge into IOHIDDevice \(NativeHidInput\) for backboardd.

### Completion criteria {#input-completion}

- Touch or buttons produce stable HID events in userland.

### Current limits {#input-limits}

- Touch reporting currently polls the FT8719 snapshot; pure IRQ-pushed delivery via GPIO1 EINT is scheduled for Step 4.

### Next action {#input-next_action}

- Switch FocalTechTouch to IRQ-pushed delivery via fts\_board\_irq\_wait to reduce touch-to-display latency.

### Evidence {#input-evidence}

- `source`: [Staged FT8719 SPI probe, firmware loader and HID contact snapshot are wired to the board SPI0 and NativeHidInput bridge.](https://github.com/Dracen-W/FocalTechTouch-FT8719/blob/main/FtsProbe.cpp)
- `device`: [FT8719 SPI0 firmware load \(id8719 ver10\), live multi-touch, iPhone X bottom-edge gestures and PMIC hardware buttons verified on device.](https://github.com/Dracen-W/UniXNU-merlinx)
  Command: <code>fastboot flash boot &lt;merlinx-boot.img&gt;</code>. Revision: `a237899424ffcfe33e405a023e75a6cb9eaec84e`.

## GPU {#gpu}

`device-verified`

Components: `MaliG52`, `MaliMetal`.

### Hardware and dependencies {#gpu-inputs}

- Mali-G52 r1p0 at 0x13040000, MT6358 VGPU/VSRAM via pwrap WACS2, and the SPM, INFRACFG, topckgen and mfgcfg clock and power windows.
- NativeMali fixed external-method ABI and the MaliMetal MM3 pan\_kmod seam.

### Configuration {#gpu-configuration}

- MaliG52 is selected by board.toml and components.toml. The kernel personality matches mediatek,mali. build-mali-g52.py is invoked with --m2-writes --m3-writes --m4-writes --m6-writes so power, reset, MMU and job-write stages are compiled in. The IOKit glue, archive layout and build integration follow the official Adreno740 driver as the reference implementation; the Mali register, power and clock facts remain from MediaTek and panfrost sources. MaliMetal is the userland Metal/PanVK frontend and is not yet selected by the kernel build.

### Procedure {#gpu-procedure}

- Build the kernel, build a payload with the Mali diagnostic image, flash it to p33 and read the MALI status lines through the GOP framebuffer.
- For the userland path, build PanVK with the MaliMetal patch series and open the NativeMali service from the MaliMetal bundle.

### Development findings {#gpu-findings}

- Mali-G52 kernel service \(849 MHz, M2/M3/M4/M6 writes\) and MaliMetal are confirmed working on iPadOS 17.7.11 \(not yet fully stress-tested\).
- On iOS 16.7.16 \(20H392\), Mali-G52 boots cleanly \(GPU\_ID 0x74021000, MALI M1 QUERY OK, MALI M2 INFO OK\) for mediaserverd and backboardd.
- Root-caused iOS 16 ERR0\_null in MaliMetal NativeBridgeMetalFrontend.mm \(hardcoded 536-byte iPadOS 17 \_MTLDevice size assert\) and parameterized it via CONFIG\_XNU\_DW\_MALIMETAL\_MTLDEVICE\_SIZE=0.

### Completion criteria {#gpu-completion}

- M2 completes, GPU\_ID reads 0x70021000 with the expected feature and present masks, and a bounded GPU submission returns a completed fence.

### Current limits {#gpu-limits}

- GPU DVFS currently caps at 586 MHz under touch boost instead of ramping to 850 MHz; post-GPU invalidateForCpu audit and on-demand/purgeable BO backing remain for Step 4.

### Next action {#gpu-next_action}

- Fix GPU DVFS 850 MHz boost scaling in Step 4a, audit non-coherent GPU-to-CPU cache invalidation, and evaluate AdrenoMetal upstream migration.

### Evidence {#gpu-evidence}

- `source`: [The IOKit service matches the ADT Mali node, maps the GPU and power windows and exposes the diagnostic stages.](https://github.com/Dracen-W/Mali-G52/blob/main/xnu/NativeMaliGpuService.cpp)
- `source`: [The MaliG52 component pins revision be5ed4437fed98def5b9e392f9fa4da790b341e1 and the M2/M3/M4/M6 build recipe.](https://github.com/Dracen-W/UniXNU-merlinx/blob/e43a553ffbc20c75cd30b80fd6490bde6bdac80d/components.toml)
- `device`: [MALI RC 0; GPU\_ID 0x74021000; M3 reset, M4 MMU and M6 job-write stages enabled.](https://github.com/Dracen-W/UniXNU-merlinx)
  Command: <code>fastboot flash boot out/merlinx-uefi-emmc-mali-m4m6.img</code>. Revision: `22f479e03dcdf22006415cb22300f509faa75bbf`.
- `host`: [All five jobs passed, including the full mesa-panvk compile of the 0001-0006 patch series.](https://github.com/Dracen-W/MaliMetal/actions/runs/41444900463)
  Command: <code>tests/run.sh; meson setup build-vk ...; ninja -C build-vk src/panfrost/vulkan/libvulkan_panfrost.so</code>. Revision: `df45b652c8d321c4a98d4195c8eb47896c62072d`.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Wi-Fi and Bluetooth controllers and their firmware.

### Configuration {#network-configuration}

- No network driver is selected.

### Procedure {#network-procedure}

- Inventory the wireless hardware and firmware before implementing a driver.

### Development findings {#network-findings}

- No network path exists in the current image.

### Completion criteria {#network-completion}

- Scanning, association and sustained traffic pass with the selected firmware.

### Current limits {#network-limits}

- Network support is outside the current bring-up scope.

### Next action {#network-next_action}

- Inventory the wireless hardware when userland services are stable.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`device-verified`

### Hardware and dependencies {#audio-inputs}

- MT6768 AFE DL1 + I2S3 \(48 kHz 16-bit\), Cirrus Logic CS35L41 B2 SmartPA \(SPI3\) and CoreAudio AudioServerPlugIn.

### Configuration {#audio-configuration}

- MerlinxAudio bridges CoreAudio AudioServerPlugIn to UniXNU-MT6768-common AFE DL1/I2S3 and CS35L41 speaker amplification.

### Procedure {#audio-procedure}

- Flash the boot image, trigger audio playback and adjust volume via hardware buttons or Control Center.

### Development findings {#audio-findings}

- End-to-end speaker playback, Volume HUD, hardware volume keys and Control Center slider work on device.

### Completion criteria {#audio-completion}

- A declared route carries audio through playback or capture.

### Current limits {#audio-limits}

- 3.5 mm headphone jack and microphone capture are not yet implemented while development is paused.

### Next action {#audio-next_action}

- Temporarily paused; may add jack and microphone routing if development resumes.

### Evidence {#audio-evidence}

- `source`: [MerlinxAudioService and CS35L41/AFE playback bridge are linked into the kernel.](https://github.com/Dracen-W/UniXNU-merlinx/blob/e43a553ffbc20c75cd30b80fd6490bde6bdac80d/package/MerlinxAudio.cpp)
- `device`: [CS35L41 \(devid=0x00035a40 revid=0xb2\) and MT6768 AFE DL1/I2S3 play 48 kHz speaker audio with working Volume HUD.](https://github.com/Dracen-W/UniXNU-merlinx)
  Command: <code>fastboot flash boot &lt;merlinx-boot.img&gt;</code>. Revision: `a8b08d4f56e4d8c1b9c42d20523d6058f675a83e`.

## Power {#power}

`device-verified`

### Hardware and dependencies {#power-inputs}

- MT6768 PLL/DVFS, MT6358 PMIC VSRAM/VPROC/VGPU rails, MT6768 8-sensor thermal bank and MT6358 AUXADC.

### Configuration {#power-configuration}

- MerlinxDvfsBridge runs CPU/GPU/CCI DVFS with 4-level 8-sensor thermal hysteresis throttling; MerlinxBattery publishes an IOPMPowerSource from MT6358 AUXADC.

### Procedure {#power-procedure}

- Flash the boot image and observe \[DVFS\], \[THERM\] and \[BATT\] telemetry over the MUSB log channel.

### Development findings {#power-findings}

- CPU/GPU/CCI DVFS \(400-850 MHz stepless GPU DDS\), 8-sensor thermal throttling \(L1 at 70C -&gt; L0 at 64.5C\) and kernel AUXADC battery telemetry \(90-99%, 4.30-4.40V, 36.6-38.2C\) work on hardware.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match the board and sleep/resume restores peripherals.

### Current limits {#power-limits}

- iOS 16 powerlogHelperd / status-bar battery UI integration and suspend/resume remain incomplete while development is paused.

### Next action {#power-next_action}

- Temporarily paused; DVFS, thermal throttling and MT6358 AUXADC drivers remain maintained in UniXNU-MT6768-common.

### Evidence {#power-evidence}

- `source`: [The platform power archive is built for the kernel.](https://github.com/Dracen-W/UniXNU-merlinx/blob/e43a553ffbc20c75cd30b80fd6490bde6bdac80d/scripts/build-merlinx-platform-power.py)
- `device`: [Dynamic CPU/GPU/CCI DVFS, 8-sensor thermal throttling \(L1/L0 hysteresis\) and MT6358 AUXADC battery telemetry verified on hardware.](https://github.com/Dracen-W/UniXNU-merlinx)
  Command: <code>fastboot flash boot &lt;merlinx-boot.img&gt;</code>. Revision: `a8b08d4f56e4d8c1b9c42d20523d6058f675a83e`.

## Image assembly {#packaging}

`implemented`

Components: `DarwinBoot`, `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- Kernel, firmware volume, DTB, payload and the packed Data seed.

### Configuration {#packaging-configuration}

- board.toml declares the p33 boot size, package defconfig and payload inputs. scripts/package.sh is the fixed release entry point.

### Procedure {#packaging-procedure}

- Run scripts/package.sh with the selected OS profile and local inputs, then flash the boot image to p33.

### Development findings {#packaging-findings}

- Kernel and payload builds succeed with the packed Data seed. The validation image carries the seed and boot stages.

### Completion criteria {#packaging-completion}

- The release command writes boot.img, payload.img and kernel.macho with a manifest that verifies.

### Current limits {#packaging-limits}

- The current Data seed uses bring-up stubs and is not a production image. The package release has not replaced the manual build loop.

### Next action {#packaging-next_action}

- Run scripts/package.sh --check and record its manifest in this area.

### Evidence {#packaging-evidence}

- `source`: [The fixed packaging entry point is present.](https://github.com/Dracen-W/UniXNU-merlinx/blob/e43a553ffbc20c75cd30b80fd6490bde6bdac80d/scripts/package.sh)

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- Panel output, panic screen and the GOP status lines.

### Configuration {#diagnostics-configuration}

- The kernel draws ROOT, VOL, CACHE, EXEC and LAUNCHD through the GOP framebuffer and exposes a Mode A MUSB EP0 log/command channel \(VID 0x05AC, PID 0x12A8\). The panic screen renders kernel panics on the panel.

### Procedure {#diagnostics-procedure}

- Flash a diagnostic image to p33, read the panel, and stream the ring with scripts/merlinx\_usb\_log.py watch.

### Development findings {#diagnostics-findings}

- The status lines identified the cache and launchd checkpoints without a UART. The Mali diagnostics add MATCH, START, RC, M2W, M2P, PMIC, GIC and staged M2 voltage markers. The MUSB channel now carries the kernel ring, ps, fault records and display/touch/tap/swipe/home/cpufreq commands to a host.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a panel checkpoint, a USB log line or a reproducible panic result.

### Current limits {#diagnostics-limits}

- There is no UART; the MUSB channel needs the host-side pyusb client and depends on the EP0 PIO driver. The Mali image omits the panic screen unless the local UEFI font input is available.

### Next action {#diagnostics-next_action}

- Keep the USB command set and the panel markers in sync with new drivers.

### Evidence {#diagnostics-evidence}

- `source`: [The device page records the panel checkpoints and their limits.](https://github.com/Dracen-W/UniXNU-merlinx/blob/e43a553ffbc20c75cd30b80fd6490bde6bdac80d/docs/devices/merlinx.md)
- `device`: [The panel shows ROOT, VOL, CACHE, EXEC and LAUNCHD.](https://github.com/Dracen-W/UniXNU-merlinx)
  Command: <code>fastboot flash boot &lt;merlinx-boot.img&gt;</code>. Revision: `237c204655577c1ed1c9536a4bdc890bb2eaf1cc`.

</div>
