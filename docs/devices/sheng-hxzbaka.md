# Xiaomi Pad 6S Pro \(hxzbaka\)

[hxzbaka/UniXNU-sheng](https://github.com/hxzbaka/UniXNU-sheng)

<div v-pre>

Xiaomi Pad 6S Pro 12.4 uses shared SM8550 support and board-owned storage, input, firmware and power integration. This record describes implementation coverage and the evidence required for each milestone.

Source record: [porting.toml](https://github.com/hxzbaka/UniXNU-sheng/blob/0e1f6e52638137db15905db8d775ad73757f39fa/porting.toml), `0e1f6e52638137db15905db8d775ad73757f39fa`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `implemented` |
| [Input](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [Network](#network) | `implemented` |
| [Audio](#audio) | `implemented` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |

## Configuration {#configuration}

`implemented`

### Hardware and dependencies {#configuration-inputs}

- SM8550 profile, iPadOS 17.7.11 build 21H461, device defconfig, pinned component sources.

### Configuration {#configuration-configuration}

- board.soc\_source = sm8550; board.os\_profile = ipados-17.7.11-21H461; schema\_version = 2.
- The device owns ShengUfs, ShengHidInput, ShengNovatekTouch and ShengPreflight submodules.

### Procedure {#configuration-procedure}

- Read https://unixnu.com/porting/device-repository and https://unixnu.com/porting/records.
- Run ./unixnu defconfig sheng\_defconfig -D ../UniXNU-sheng from UniXNU.
- Run ./unixnu status --json -D ../UniXNU-sheng and review profiles, components, source pins and patch order.

### Development findings {#configuration-findings}

- Tables merge in ARM64, SoC, OS, device order. Arrays replace inherited selections, so include every required component and fragment.
- The selected defconfig applies after the explicit configuration fragments. Keep OS ABI and IPSW pins in the OS profile.

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.

### Current limits {#configuration-limits}

- Local overrides can select a different source from the published pin; record the effective source in each verification result.

### Next action {#configuration-next_action}

- Compare the effective status output whenever a profile, source or component selection changes.

### Evidence {#configuration-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/hxzbaka/UniXNU-sheng/blob/0e1f6e52638137db15905db8d775ad73757f39fa/board.toml)

## Firmware and boot {#firmware}

`implemented`

Components: `ShengPreflight`.

### Hardware and dependencies {#firmware-inputs}

- uefi-sheng firmware, stock firmware DTB, GOP handoff, PSCI SMC interface and vendor firmware inventory.

### Configuration {#firmware-configuration}

- firmware.dsc = Platforms/Xiaomi/shengPkg/sheng.dsc; firmware.config = sheng.
- proprietary-files.txt records input paths and provenance.
- The firmware DSC and FDF embed UniXNU, UniXNUDxe, DarwinBoot, UniXNURamDiskDxe, DiskIoDxe and FAT support.

### Procedure {#firmware-procedure}

- Run ./unixnu build firmware -D ../UniXNU-sheng --uefi ../uefi-sheng.
- Record the firmware commit, output FD and handoff memory map before a boot attempt.
- Build the payload, then run ./unixnu bootimg with the firmware DTB. Inspect boot.json ramdisk\_bytes and the required firmware modules.

### Development findings {#firmware-findings}

- The firmware DTB is an input to boot-image assembly. XNU consumes the separately generated ADT.
- The sheng preflight component belongs with board integration and its firmware requirements.
- The shared UniXNURamDiskDxe reads the Mu-Silicium entry-argument HOB and FDT initrd range to publish the payload block device. ShengBootMemoryDxe owns memory expansion.
- Configured menu entries require a payload FAT filesystem containing EFI/UniXNU/unixnu.toml. Check the UNIXNURAMDISK initrd block-device status when entries are absent.

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- Boot-image assembly requires the selected firmware DTB and proprietary input files.

### Next action {#firmware-next_action}

- Capture firmware revision and memory reservations with the next image verification.

### Evidence {#firmware-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/hxzbaka/UniXNU-sheng/blob/0e1f6e52638137db15905db8d775ad73757f39fa/proprietary-files.txt)
- `source`: [Shared FDT initrd block-device publication; board memory policy remains in uefi-sheng.](https://github.com/UniXNU/UniXNU/blob/8d157ee18ae9c4d518aba28cb3040a84e860dcd1/package/UniXNUPkg/Driver/UniXNURamDiskDxe/UniXNURamDiskDxe.c)

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmCpu`, `ArmDTPlatform`.

### Hardware and dependencies {#cpu-inputs}

- SM8550 CPU affinities, GIC distributor at 0x17100000, redistributors at 0x17180000, 0x40000 stride and 19.2 MHz timer.
- PSCI uses SMC. The board disables cpu1 and cpu2 in its DTS.

### Configuration {#cpu-configuration}

- dts/sheng.dts includes sm8550.dtsi; shared CPU and interrupt definitions come from the SoC source.
- Kernel arguments select sheng-smp=1 and armcpu-spi-ipi=1.

### Procedure {#cpu-procedure}

- Compile the board DTS and inspect enabled CPUs, GIC ranges and timer properties in the ADT.
- Record per-CPU entry, timer interrupts and inter-processor interrupt delivery.

### Development findings {#cpu-findings}

- CPU affinity values are hardware identifiers. Enabled CPU count and MPIDR affinities must be checked together.
- GIC register ranges must use translated physical addresses from the hardware tree.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- CPU selection and frequency policy are board inputs; SoC topology describes all cores.

### Next action {#cpu-next_action}

- Attach per-CPU and interrupt observations for the selected firmware and image.

### Evidence {#cpu-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/hxzbaka/UniXNU-sheng/blob/0e1f6e52638137db15905db8d775ad73757f39fa/dts/sheng.dts)

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- Handoff DRAM at 0x80000000 with size 0x80000000; splash reservation at 0xb8000000 with size 0x2b00000.
- Payload owned-memory request is 0x130000000. Device DMA requires controller stream IDs, address widths and ownership.

### Configuration {#memory-configuration}

- device\_tree.source = device:dts/sheng.dts; include\_dirs = \[soc:dts\].
- payload.adt.owned\_memory\_size and firmware reservations describe separate allocations.

### Procedure {#memory-procedure}

- Compare firmware RAM ranges, reserved regions, DTS ranges and ADT memory-map entries.
- Check DMA buffers against controller address width, cache policy and SMMU mapping before submitting work.

### Development findings {#memory-findings}

- Physical register translation and CPU virtual mappings have different purposes. Preserve physical resource ranges in hardware descriptions.
- GPU and UFS use different SMMU instances and stream assignments.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- The DTS declares the current handoff window and splash region; memory sizing requires the selected firmware map.

### Next action {#memory-next_action}

- Record the firmware memory map and each DMA consumer when changing reserved memory.

### Evidence {#memory-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/hxzbaka/UniXNU-sheng/blob/0e1f6e52638137db15905db8d775ad73757f39fa/dts/sheng.dts)

## Storage and root {#storage}

`implemented`

Components: `ShengUfs`, `VirtioMmioBlock`, `RamBlock`, `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- UFS host 0x01d84000/0x3000; PHY 0x01d80000/0x2000; GCC base 0x00100000.
- GCC AXI, AHB, UniPro, symbol and PHY auxiliary branches; power domains and firmware link state.
- Apps SMMU at 0x15000000, UFS stream 0x60, context-bank ownership, DMA width and cache maintenance.
- LUN 0 uses 4096-byte blocks; userdata spans LBAs 3094592 through 64007162.

### Configuration {#storage-configuration}

- Select ShengUfs and CONFIG\_XNU\_NATIVE\_UFS=y; native-ufs-root=1 enables the root path.
- userdata defines OS and SystemOS windows. payload.adt.root\_match\_volume\_uuid = 04769D26-2CA0-4825-B443-E2E5F88300F2.

### Procedure {#storage-procedure}

- Read https://unixnu.com/porting/ufs with this storage record.
- Inspect clock enables, power state, HCE/HCS, link state, request-list base and SMMU mappings before changing controller ownership.
- Validate SCSI capacity and GPT reads, then publish root windows and mount the configured root UUID.
- Verify persistent Data writes on the documented Data allocation with a recovery image available.

### Development findings {#storage-findings}

- An idle AHB branch may report CLK\_OFF with hardware gating enabled. Check enable and gating bits together.
- SMMU bypass still has address-width constraints. Validate every DMA range and context-bank assignment.
- ShengUfs contains controller access, GPT/window parsing and sheng Data/log policy. Reuse each layer according to its inputs.

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory.
- Reads: SCSI capacity, GPT and known blocks are correct; OS/SystemOS windows stay within userdata.
- Root: the configured volume mounts and launchd starts. Persistence: writes survive reboot within the allocated Data region.

### Current limits {#storage-limits}

- The SoC DTSI exports host and PHY ranges. GCC and UFS SMMU handling currently use constants and operations in ShengUfs.
- The root transport uses a polled request slot. Its firmware adoption path requires a usable existing request list.

### Next action {#storage-next_action}

- Record clock/PHY/reset initialization ownership and the SMMU stream before adapting this driver to another board.

### Evidence {#storage-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/UniXNU/ShengUfs/blob/e2b32cc429e8cf1501161c1d8c517f8994ceb9b2/NativeUfs.cpp)

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- UEFI GOP framebuffer, stride, pixel format, splash reservation and board panel/backlight controls.

### Configuration {#display-configuration}

- Select GopFramebuffer; CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY=y; artwork-display-gamut = sRGB.
- sheng-vsync=120 requests board display timing.

### Procedure {#display-procedure}

- Verify GOP address, dimensions, stride and pixel layout before enabling presentation.
- Build the late display archive with the selected OS ABI records, then check display publication and frame presentation.

### Development findings {#display-findings}

- The display source and ABI binding are selected independently from the physical panel configuration.
- The board configuration declares sRGB for the current 8-bit framebuffer path.
- scripts/build-gop-legacy-display.py also builds the board driver objects in the display archive, including the ADSP, IPC router, FAT reader and battery manager.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- The late display builder needs qualified prelink candidates and ABI records. A timing request requires a measured presentation result.

### Next action {#display-next_action}

- Record frame timing, pixel format and presentation evidence for each image used to qualify display.

### Evidence {#display-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/hxzbaka/UniXNU-sheng/blob/0e1f6e52638137db15905db8d775ad73757f39fa/package/LegacyDisplayProbe.cpp)

## Input {#input}

`implemented`

Components: `ShengHidInput`, `ShengNovatekTouch`, `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- Novatek NT36532 sensor, GENI SPI controller, pin configuration, reset/interrupt lines, firmware and touch coordinate geometry.

### Configuration {#input-configuration}

- Select ShengHidInput, ShengNovatekTouch and QcomGeniSpi; sheng-touch=4 and sheng-touch-hid=1 select board integration.

### Procedure {#input-procedure}

- Read TouchBoard.h and verify the SPI clock and mode against the controller setup.
- Validate protocol reports, contact tracking and coordinate orientation before publishing HID events.

### Development findings {#input-findings}

- Controller transfer logic, sensor protocol and board sensor geometry are separate inputs.
- Track contact IDs across movement and lift events; a register read alone covers only transport access.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- Sensor firmware and board dimensions remain sheng inputs.

### Next action {#input-next_action}

- Attach contact and orientation observations when firmware or geometry changes.

### Evidence {#input-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/hxzbaka/UniXNU-sheng/blob/0e1f6e52638137db15905db8d775ad73757f39fa/package/TouchBoard.h)

## GPU {#gpu}

`implemented`

Components: `Adreno740`, `AdrenoMetal`, `AirNir`, `Sm8550Platform`, `AdrenoPM4`, `AdrenoFirmware`, `ArmSmmu4K`.

### Hardware and dependencies {#gpu-inputs}

- A740 GPU/GMU registers, GPU SMMU streams 0/1 and GMU stream 5, signed ZAP firmware and board power votes.
- Turnip, metal2vulkan, AIR translation and the selected OS GPU/Metal ABI.

### Configuration {#gpu-configuration}

- Select Adreno740, AdrenoMetal and AirNir; shared SM8550 operations arrive through component dependencies.
- Board scripts combine shared GMU code with package/ShengGmuVotes.c.

### Procedure {#gpu-procedure}

- Qualify power, firmware, SMMU and GMU startup before command submission.
- Check memory mapping, command completion and a known rendered image before staging the Metal plugin.

### Development findings {#gpu-findings}

- GPU generation and the frontend ABI define component scope. Firmware, votes and display integration remain board inputs.
- Shared platform code and board votes require separate include paths during archive assembly.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- A740 coverage depends on the selected firmware and OS ABI; board qualification requires its own memory and power evidence.

### Next action {#gpu-next_action}

- Record the exact firmware, compiler inputs, driver revision and rendered output for the next qualification.

### Evidence {#gpu-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/hxzbaka/UniXNU-sheng/blob/0e1f6e52638137db15905db8d775ad73757f39fa/scripts/build-adreno740-kits.py)

## Network {#network}

`implemented`

Components: `Ath12kWifi`.

### Hardware and dependencies {#network-inputs}

- Ath12k device on PCIe, BAR windows, MSI routing, DMA callbacks, firmware, MHI and QRTR services.

### Configuration {#network-configuration}

- Select Ath12kWifi. build-gop-legacy-display.py compiles its objects through build-ath12k-wifi.py.

### Procedure {#network-procedure}

- Verify PCIe enumeration and MSI delivery before MHI startup.
- Record firmware startup, scan, association, address configuration and bidirectional packet delivery separately.

### Development findings {#network-findings}

- The reusable Wi-Fi stack consumes board callbacks; PCIe and the OS network interface are owned by the device integration.
- MHI startup and network traffic are separate completion points.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### Current limits {#network-limits}

- The source implements the station path through WifiNet.cpp and board PCIe integration. Device evidence must identify the firmware and access point.

### Next action {#network-next_action}

- Attach association and receive/transmit observations for the current firmware and image.

### Evidence {#network-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/hxzbaka/UniXNU-sheng/blob/0e1f6e52638137db15905db8d775ad73757f39fa/package/WifiNet.cpp)

## Audio {#audio}

`implemented`

### Hardware and dependencies {#audio-inputs}

- ADSP firmware, SMEM, SMP2P, GLINK, GPR services, board codec and audio routing.

### Configuration {#audio-configuration}

- The board display archive includes ADSP and audio probe objects.

### Procedure {#audio-procedure}

- Check firmware loading and ADSP service readiness before configuring audio endpoints.
- Record route, format and playback/capture observations for each enabled endpoint.

### Development findings {#audio-findings}

- The ADSP image loads in place from the split adsp and adsp\_dtb files in /image of the modem\_a FAT volume \(modem\_b as fallback\); sheng-adsp-fw=DIR reads adsp.mbn and adsp\_dtb.mbn from DIR instead.
- The DSP reaches GLINK and opens the battery manager and IPCRTR channels. The IPC router answers the DSP's service locator requests.
- Firmware startup, service registration and audible playback require separate evidence.
- The GPR client and firmware loading helpers can be inspected independently from codec routing.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- Current source contains ADSP bring-up and audio framework probes. Endpoint playback qualification needs route-specific evidence.

### Next action {#audio-next_action}

- Document the codec, clocks and endpoint routing before claiming playback completion.

### Evidence {#audio-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/hxzbaka/UniXNU-sheng/blob/0e1f6e52638137db15905db8d775ad73757f39fa/package/AudioProbe.cpp)

## Power {#power}

`implemented`

Components: `AppleKeyStoreState`.

### Hardware and dependencies {#power-inputs}

- Board PMGR integration, clocks/regulators and per-peripheral power requirements.
- ADSP battery manager: PMIC GLINK owner 32778 on PMIC\_RTR\_ADSP\_APPS; board properties use opcode 0x50; fuel gauges 0x8a/0x8b and 0xa6/0xa7.

### Configuration {#power-configuration}

- CONFIG\_XNU\_SHENG\_PMGR=y; sheng-pmgr=2 selects the board integration.
- AppleKeyStoreState is selected with the OS event integration.
- sheng-adsp=2 sheng-battery=1 publish the battery as an IOPMPowerSource.
- sheng-usb-sdp-ma sets the input limit on a standard computer port \(default 900; 0 keeps the firmware limit\).

### Procedure {#power-procedure}

- Document each clock, regulator and firmware-owned state before enabling power transitions.
- Check battery units and update behavior separately from suspend/resume and peripheral power.
- Read the \[battery\], \[battery-raw\] and \[charger\] log lines with scripts/read-sheng-log.py.

### Development findings {#power-findings}

- The ADSP firmware runs charging and PD/PPS negotiation without host requests.
- Battery properties after 11 are shifted by one: charge current 12, temperature 13, charge counter 15, cycles 16, design 17, full 18, time to full 20, time to empty 21.
- Charge is the sum of both fuel gauges' remaining over full capacity. Battery current is reported discharge-positive.
- USB property 6 reads SDP on every port. Property 7 carries the adapter type \(6 PD, 8 PD PPS\).
- A PPS adapter gets a 3 A input limit at about 8.7 V; the battery charges at the 2000 mA charge current with the charge pump off.
- Both cells and the PD adapter read unauthenticated.
- A Mac USB-C port negotiates PD 5 V with a 1.2 A input limit, below the load during boot.
- Power policy belongs to the board even when controller operations are shared.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- Adapter details shown to iOS come from USB property 6, so every adapter reads as a computer port.
- Charge current stays at 2 A without fuel gauge and adapter authentication.
- A low-battery shutdown panics in vnode\_rele\_ext during unmount.
- Per-peripheral controls and battery publication have separate coverage from system suspend.

### Next action {#power-next_action}

- Take adapter details from property 7.
- Authenticate both fuel gauges, then qualify PPS charge pump charging; Xiaomi adapter authentication follows.

### Evidence {#power-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/hxzbaka/UniXNU-sheng/blob/0e1f6e52638137db15905db8d775ad73757f39fa/package/ShengBattery.cpp)
- `host`: [PASS battery manager: 4074 checks](https://github.com/hxzbaka/UniXNU-sheng/blob/0e1f6e52638137db15905db8d775ad73757f39fa/scripts/check-battery-host.py)
  Command: <code>python3 scripts/check-battery-host.py</code>. Revision: `8719a19294bc79eed72366a19070acfd8e131737`.
- `device`: [PPS adapter: 8.72 V at 1.3 A in, battery +1.99 A, 1 to 3 percent in 3 minutes. Mac: PD 5 V, 1.2 A limit, battery -0.9 to -1.2 A. Temperature 31.4 to 32.9 C; full 9353 mAh, design 9800 mAh, 172 cycles.](https://github.com/hxzbaka/UniXNU-sheng/blob/0e1f6e52638137db15905db8d775ad73757f39fa/scripts/read-sheng-log.py)
  Command: <code>fastboot boot boot.img; python3 scripts/read-sheng-log.py --wait 240</code>. Revision: `8719a19294bc79eed72366a19070acfd8e131737`.

## Image assembly {#packaging}

`implemented`

Components: `DarwinBoot`, `XnuPrelink`, `SoftwareAES`.

### Hardware and dependencies {#packaging-inputs}

- Prelinked kernel, hardware DTB, generated ADT, trust cache, Data seed, platform identity and firmware DTB.

### Configuration {#packaging-configuration}

- Payload volume is 208 MiB. kernel.patch\_series selects ARM64, SoC, OS and device series in order.

### Procedure {#packaging-procedure}

- Build kernel and package, then payload with --unique-chip-id and the selected trust-cache/Data inputs.
- Run ./unixnu bootimg -D ../UniXNU-sheng --uefi ../uefi-sheng --dtb &lt;firmware.dtb&gt; and inspect the assembly report.

### Development findings {#packaging-findings}

- The OS boot-progress integration follows the SoC hooks in patch order.
- The payload carries kernel.macho.adt; the boot image carries the firmware FDT. Keep the two inputs named explicitly.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- Image output depends on the selected ABI audits, firmware and volume policy inputs.

### Next action {#packaging-next_action}

- Attach artifact paths and exact source revisions to the next image build record.

### Evidence {#packaging-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/hxzbaka/UniXNU-sheng/blob/0e1f6e52638137db15905db8d775ad73757f39fa/patches/xnu/series)

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- Serial or framebuffer diagnostics, panic region, boot checkpoints and a recovery path.

### Configuration {#diagnostics-configuration}

- boot-progress=2 enables checkpoints; source and image revisions accompany every log.

### Procedure {#diagnostics-procedure}

- Run the existing check for the changed area and keep its command, output and input revision.
- Record the last completed checkpoint and the first failing operation; link the captured output.

### Development findings {#diagnostics-findings}

- A source implementation, a host check and a device observation establish different completion levels.
- Keep an unresolved cause explicit and record the next measurement that can distinguish it.
- The UFS log carries \[adsp\], \[qrtr\], \[battery\], \[battery-raw\] and \[charger\] lines for the DSP, the IPC router and the charger.
- Host checks for the ADSP path: check-adsp-host.py, check-modem-fw-host.py, check-qrtr-host.py and check-battery-host.py.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- Source references in this record describe implemented behavior. Host and device status require their respective evidence entries.

### Next action {#diagnostics-next_action}

- Add captured host or device evidence when repeating a checkpoint on a known image.

### Evidence {#diagnostics-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/hxzbaka/UniXNU-sheng/blob/0e1f6e52638137db15905db8d775ad73757f39fa/scripts/read-sheng-log.py)

</div>
