# Xiaomi 18 Pro Max \(JohnsonGee\)

[JohnsonGee/UniXNU-madrid](https://github.com/JohnsonGee/UniXNU-madrid)

<div v-pre>

Xiaomi 18 Pro Max with the iOS 27.0.1 of the iPhone 17. Board code for supplies, touch, storage, USB, PCIe, cameras and charging passes its tests on simulated hardware. There is no boot image and nothing has run on a phone.

Source record: [porting.toml](https://github.com/JohnsonGee/UniXNU-madrid/blob/4b34b24f9082d3b585f14369a14abd1a99fbe4d4/porting.toml), `4b34b24f9082d3b585f14369a14abd1a99fbe4d4`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `host-verified` |
| [Storage and root](#storage) | `host-verified` |
| [Display](#display) | `planned` |
| [Input](#input) | `host-verified` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `implemented` |
| [baseband](#baseband) | `planned` |
| [Audio](#audio) | `implemented` |
| [Power](#power) | `host-verified` |
| [charging](#charging) | `host-verified` |
| [usb](#usb) | `implemented` |
| [camera](#camera) | `host-verified` |
| [Image assembly](#packaging) | `planned` |
| [Diagnostics](#diagnostics) | `planned` |

## Configuration {#configuration}

`host-verified`

Components: `SoftwareAES`, `AppleKeyStoreState`.

### Hardware and dependencies {#configuration-inputs}

- UniXNU 1fdfbc52d9d3aa72e29ac7ff686a02887d22c1eb, the SoC kits at the commit in feeds.toml, clang and LLVM 19 or later, dtc and Python 3.11.

### Configuration {#configuration-configuration}

- board.toml selects SM8975, pages of 16 KiB and the profile in os-profiles/ios-27.0.1-24A446-v57ap. configs/madrid\_defconfig leaves the UFS and GPU drivers of other boards off. tools/setup.py checks out the pinned sources.

### Procedure {#configuration-procedure}

- Run python3 tools/setup.py, then python3 tools/check.py. Run ./unixnu status -D ../UniXNU-madrid in the UniXNU checkout to see the resolved layers.

### Development findings {#configuration-findings}

- The portable code builds into two archives. The runtime of the vendor's charging modules needs -fno-ptrauth-calls because Linux code does not sign function pointers, so it cannot share the flags of the board code.
- UniXNU has the iPadOS profile of build 24A446 only. The profile here adds the identity and the archive of V57AP.
- The archive build excludes IOKit. Peripherals.cpp calls five functions declared in Digitizer.h, so the kernel link requires the digitizer implementation even while the touch nodes are disabled. The roadmap test checks that prerequisites precede their dependents and that suggested tasks are ready.

### Completion criteria {#configuration-completion}

- tools/check.py passes on a clean checkout, and ./unixnu status resolves every layer and component.

### Current limits {#configuration-limits}

- No kernel was built from this repository yet. SoftwareAES and AppleKeyStoreState are selected but not linked.

### Next action {#configuration-next_action}

- Compile the IOKit objects on macOS \(K2.1\) and implement the digitizer \(K3.2\), then use ./unixnu to link the kernel with libmdr.a and libmdr-charging.a \(K2\).

### Evidence {#configuration-evidence}

- `host`: [All checks passed on Linux with clang 19.1.7 and Python 3.13. The 20 tests of the charging emulator, the seven of the firmware and the comparison with mkbootimg were skipped without their inputs.](https://github.com/JohnsonGee/UniXNU-madrid/blob/4b34b24f9082d3b585f14369a14abd1a99fbe4d4/docs/testing.md)
  Command: <code>python3 tools/check.py</code>. Revision: `b92a69bedc519fdee829ef66fb6eb7bb04ba49d7`.
- `host`: [All checks passed on Windows with clang 19.1.5. The 20 tests of the charging emulator are part of them and need the vendor modules, which were present.](https://github.com/JohnsonGee/UniXNU-madrid/blob/4b34b24f9082d3b585f14369a14abd1a99fbe4d4/docs/testing.md)
  Command: <code>python3 tools/check.py</code>. Revision: `9c6316e5d2933686c5f87cfa28cf4a84efc39e10`.
- `host`: [All checks passed on Linux with clang 19.1.7 and Python 3.13. The 20 tests of the charging emulator were skipped without the vendor modules. mkbootimg was installed, as it is in the workflow.](https://github.com/JohnsonGee/UniXNU-madrid/blob/4b34b24f9082d3b585f14369a14abd1a99fbe4d4/.github/workflows/check.yml)
  Command: <code>python3 tools/check.py</code>. Revision: `0fac2abe2a48b74685e33ab7c63dc0cd303d76fc`.

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- The framebuffer and memory map that the boot loader of OS4.0.37.0.XEOCNXM leaves, and a UEFI platform for SM8975.
- For QEMU: EDK II at the commit in tools/firmware.py, clang, lld and LLVM 19, mtools and qemu-system-aarch64.

### Configuration {#firmware-configuration}

- DarwinBoot is selected in board.toml. There is no \[firmware\] table yet.
- package/uefi/MadridPkg/MadridQemu.dsc is the platform for QEMU. It is started like the phone: a Linux image header, the device tree in x0 and a FAT volume as the initrd.

### Procedure {#firmware-procedure}

- Run python3 tools/firmware.py --setup --twice, then python3 tools/check.py firmware with MDR\_FIRMWARE set to the image. See docs/testing.md.
- Follow tasks B1 to B3 in docs/roadmap.md.

### Development findings {#firmware-findings}

- The Mu\_Basecore that UniXNU pins has no platform for QEMU, so this one uses EDK II of the same release. UniXNU and DarwinBoot are unchanged.
- UniXNURamDiskDxe reads a fixed mailbox at 0xa70ff000 before it looks at /chosen and does not check that the address is memory. A virtual machine with 1 GiB stops there with an exception, so it gets 2 GiB. A memory map for the phone has to keep that page readable.
- UniXNURamDiskDxe takes the range of the initrd as it is. HandoffLib checks and reserves it first and hides the device tree from that driver if the range is not in free memory.
- If the default entry does not exist, UniXNU counts down and starts the first entry. The first entry of a payload has to be harmless.
- An image is the same from any folder once \_\_FILE\_\_, the names of the .pdb files and their identifiers are fixed and SOURCE\_DATE\_EPOCH is the commit time of UniXNU.
- A test on a phone starts from a record that tools/preflight.py accepts. It has to name the phone, the release, the slot, a tried backup, tried keys for fastboot and for a restart, the stock firmware and the one fastboot boot command that the owner allowed.

### Completion criteria {#firmware-completion}

- The firmware builds, shows its menu in QEMU and hands the kernel a memory map that keeps every reserved region.

### Current limits {#firmware-limits}

- The firmware runs in QEMU only. It has no driver for SM8975, keeps no framebuffer of a boot loader and did not start a kernel. The check of the record cannot tell whether an answer is true. Whether the boot loader of the phone accepts fastboot boot is not known.

### Next action {#firmware-next_action}

- Hand the memory map and the framebuffer to a test program for ARM64 in QEMU \(B1\).
- Describe the reserved memory in the device tree and build a UEFI that keeps the framebuffer of the boot loader.

### Evidence {#firmware-evidence}

- `host`: [QEMU showed the menu of UniXNU on a screen of 1208 x 2624 and in a plain framebuffer, and took keys. Without a kernel or with a damaged one DarwinBoot refused and the menu came back without a countdown. Without a valid payload the firmware switched the machine off. An initrd outside of free memory was not used. All 17 deliberate faults in the platform were found.](https://github.com/JohnsonGee/UniXNU-madrid/blob/4b34b24f9082d3b585f14369a14abd1a99fbe4d4/tests/test_firmware.py)
  Command: <code>python3 tools/check.py firmware</code>. Revision: `b92a69bedc519fdee829ef66fb6eb7bb04ba49d7`.
- `host`: [Builds in folders of different length gave the same image with Debian clang 19.1.7, SHA-256 a301fc44c858c5a8a5bcd9c6110ffc325aa1a6a04405949a2a3676bafcdb238b. No module names a folder of the build machine.](https://github.com/JohnsonGee/UniXNU-madrid/blob/4b34b24f9082d3b585f14369a14abd1a99fbe4d4/.github/workflows/firmware.yml)
  Command: <code>python3 tools/firmware.py --twice</code>. Revision: `b92a69bedc519fdee829ef66fb6eb7bb04ba49d7`.
- `host`: [A complete made-up record passes. It is refused without any single one of its 22 fields, with a wrong answer, a wrong file or any other command.](https://github.com/JohnsonGee/UniXNU-madrid/blob/4b34b24f9082d3b585f14369a14abd1a99fbe4d4/tests/test_preflight.py)
  Command: <code>python3 tools/check.py preflight</code>. Revision: `0fac2abe2a48b74685e33ab7c63dc0cd303d76fc`.

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Eight CPUs, GICv3 and the 19.2 MHz timer, described in dts/sm8975.dtsi of the SoC repository.

### Configuration {#cpu-configuration}

- dts/madrid.dts includes the shared description. CONFIG\_XNU\_ARM\_DT\_PLATFORM and CONFIG\_XNU\_ARMCPU are set.

### Procedure {#cpu-procedure}

- Run python3 tools/check.py in the SoC repository, which compiles the description and checks CPUs, interrupt controller and timer.

### Development findings {#cpu-findings}

- IPCC signals arrive on an extended SPI, which ArmCpu does not support. The links to other processors poll.
- The pinned ArmCpu 3c8744f and its main branch at eac4e92 of 2026-12-28 dispatch INTID 32 to 1023 only. Task H5 waits for a version with the extended range from 4096.

### Completion criteria {#cpu-completion}

- Every CPU starts, and timer and IPI work on each of them.

### Current limits {#cpu-limits}

- Only the description exists. No CPU was started.

### Next action {#cpu-next_action}

- Boot the kernel of task K2 in QEMU with the description of this board.

### Evidence {#cpu-evidence}

- `source`: [The board uses the CPU, interrupt and timer description of the SoC repository.](https://github.com/JohnsonGee/UniXNU-madrid/blob/4b34b24f9082d3b585f14369a14abd1a99fbe4d4/dts/madrid.dts)

## Memory and DMA {#memory}

`host-verified`

Components: `ArmSmmu4K`.

### Hardware and dependencies {#memory-inputs}

- APPS SMMU at 0x2e00000 and the stream numbers of UFS, display, touch, PCIe, cameras and USB from the stock device tree.

### Configuration {#memory-configuration}

- package/power/SmmuOwner.c owns the APPS SMMU. Touch, PCIe and cameras get tables of their own. UFS and display keep the route of the boot firmware.

### Procedure {#memory-procedure}

- Run python3 tools/check.py smmu.

### Development findings {#memory-findings}

- The route that the firmware left for UFS must not be replaced. Another SM8975 phone lost its storage after such a change, so the code only reads and checks that route.
- The USB driver of V57AP hands over physical addresses, so its table maps all of DRAM to itself and nothing else.

### Completion criteria {#memory-completion}

- Each engine reaches its own buffers and nothing else, and faults are reported.

### Current limits {#memory-limits}

- Tested on a model of the SMMU. Its state after the boot firmware is not known. The DRAM map for a boot image is not described yet.

### Next action {#memory-next_action}

- Add the reserved regions and the DRAM map for task B2, and read the state of the SMMU on a phone.

### Evidence {#memory-evidence}

- `host`: [Routes are kept, created and removed in order on the simulated SMMU, with every access damaged once.](https://github.com/JohnsonGee/UniXNU-madrid/blob/4b34b24f9082d3b585f14369a14abd1a99fbe4d4/tests/smmu.cpp)
  Command: <code>python3 tools/check.py smmu</code>. Revision: `9c6316e5d2933686c5f87cfa28cf4a84efc39e10`.

## Storage and root {#storage}

`host-verified`

### Hardware and dependencies {#storage-inputs}

- UFS host at 0x1d84000, its PHY at 0x1d80000, stream 0x60 and two pages of 16 KiB.

### Configuration {#storage-configuration}

- The node stays disabled and nothing calls the port yet. board.toml has no \[userdata\] table because the partition differs between models.

### Procedure {#storage-procedure}

- Run python3 tools/check.py storage\_queue links.

### Development findings {#storage-findings}

- The first start takes over the link of the boot firmware and only wakes the device. After a failure the host and the device are reset and linked again from the highest gear down.
- Each logical unit answers its first command after a reset with a unit attention. Requests are repeated for that reason and for no other error.
- There is no request that writes to the media.

### Completion criteria {#storage-completion}

- Capacity and GPT of a phone match the values that Android reports, the system volume mounts, and writes are tested on disposable media first.

### Current limits {#storage-limits}

- Tested on simulated hardware. There is no block device for iOS, no mounted volume and no write support.

### Next action {#storage-next_action}

- Publish a read-only block device for iOS \(task S2\).

### Evidence {#storage-evidence}

- `host`: [Requests match the formats of UFS and SCSI byte by byte, and no damaged answer passes as data.](https://github.com/JohnsonGee/UniXNU-madrid/blob/4b34b24f9082d3b585f14369a14abd1a99fbe4d4/tests/storage_queue.cpp)
  Command: <code>python3 tools/check.py storage_queue</code>. Revision: `9c6316e5d2933686c5f87cfa28cf4a84efc39e10`.
- `host`: [Takeover, cold start, gear selection and stop recover from a fault at every step.](https://github.com/JohnsonGee/UniXNU-madrid/blob/4b34b24f9082d3b585f14369a14abd1a99fbe4d4/tests/links.cpp)
  Command: <code>python3 tools/check.py links</code>. Revision: `9c6316e5d2933686c5f87cfa28cf4a84efc39e10`.

## Display {#display}

`planned`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- A main screen with 1208 by 2624 pixels and a rear screen with 596 by 976 pixels, both on DSI, and the framebuffer of the boot loader.

### Configuration {#display-configuration}

- GopFramebuffer is selected. The supplies of both panels are blocks of package/power/Supply.c.

### Procedure {#display-procedure}

- Follow tasks D1 to D4 in docs/roadmap.md.

### Development findings {#display-findings}

- The supply table ends with both panels in reset. Their start sequence and DSI are missing.
- The vendor's display driver also sets GPIO 9 of PMIC 3, which supplies the rear touch controller. Both must not change it against each other.

### Completion criteria {#display-completion}

- The framebuffer of the boot loader shows the kernel log, then both panels start without it at every refresh rate.

### Current limits {#display-limits}

- Only the supplies exist.

### Next action {#display-next_action}

- Keep the framebuffer of the boot loader for the first boot, then write the DSI host in the SoC repository.

### Evidence {#display-evidence}

Collect evidence using the next action.

## Input {#input}

`host-verified`

Components: `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- Goodix GT9926 on the main screen and GT9615 on the rear screen, each on a serial engine with SPI firmware.

### Configuration {#input-configuration}

- The peripherals node is disabled. Each touch node also needs xiaomi,confirmed-capture with the mailbox address, the rotation and the sensor number read on a phone.

### Procedure {#input-procedure}

- Run python3 tools/check.py touch touch\_protocol touch\_replay touch\_capture hid\_bindings.

### Development findings {#input-findings}

- The hypervisor of the stock release does not allow FIFO on both SPI engines. The driver then uses the DMA of the serial engine with a table that maps four pages.
- SPI has to be ready before the reset is released, so that chip select stays idle while the controller starts.

### Completion criteria {#input-completion}

- Ten fingers on both screens reach iOS with the right position, and a restart of a controller goes unnoticed.

### Current limits {#input-limits}

- Tested on a simulated board. The class for IOHIDFamily is planned, and its table of 51 addresses is valid for 24A446 of V57AP only. Contacts are polled.

### Next action {#input-next_action}

- Write the digitizer class \(task K3\).

### Evidence {#input-evidence}

- `host`: [Start, reports and stop of both screens hold their order with every register access damaged once.](https://github.com/JohnsonGee/UniXNU-madrid/blob/4b34b24f9082d3b585f14369a14abd1a99fbe4d4/tests/touch_power.cpp)
  Command: <code>python3 tools/check.py touch</code>. Revision: `9c6316e5d2933686c5f87cfa28cf4a84efc39e10`.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Adreno 850 v2. The SoC repository has the start of its power processor, its setup and command submission.

### Configuration {#gpu-configuration}

- No GPU component is selected. The supply table has the block that starts the GMU.

### Procedure {#gpu-procedure}

- Follow task G1 in docs/roadmap.md.

### Development findings {#gpu-findings}

- The GPU drivers in the component catalog support other generations. Adreno 850 needs its own backend below NativeMetal.

### Completion criteria {#gpu-completion}

- Command buffers of Metal finish and appear on the screen.

### Current limits {#gpu-limits}

- The kit for the GPU is not used here yet.

### Next action {#gpu-next_action}

- Connect kits/ArtGpu to the supply table and to NativeMetal.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`implemented`

### Hardware and dependencies {#network-inputs}

- The radio chip 17cb:1111 behind PCIe root port 0, streams 0x1000 and 0x1001.

### Configuration {#network-configuration}

- The node stays disabled and nothing calls the port yet.

### Procedure {#network-procedure}

- Run python3 tools/check.py links.

### Development findings {#network-findings}

- The chip may use memory only after mdr\_radio\_dma, which comes after its route in the SMMU was checked.

### Completion criteria {#network-completion}

- Firmware starts, a network is found and packets pass.

### Current limits {#network-limits}

- Supplies, PCIe link and register window only. There is no firmware loader, no Wi-Fi and no Bluetooth.

### Next action {#network-next_action}

- Load the firmware of the chip \(task N1\).

### Evidence {#network-evidence}

- `source`: [Powers the chip, trains the link, checks its identity and maps its registers.](https://github.com/JohnsonGee/UniXNU-madrid/blob/4b34b24f9082d3b585f14369a14abd1a99fbe4d4/package/links/RadioPort.c)

## baseband {#baseband}

`planned`

### Hardware and dependencies {#baseband-inputs}

- The modem processor, its firmware partitions, and QRTR over GLINK.

### Configuration {#baseband-configuration}

- The supply table has the votes that the modem needs before its firmware runs.

### Procedure {#baseband-procedure}

- Follow tasks A1 and R1 in docs/roadmap.md.

### Development findings {#baseband-findings}

- The SoC repository starts the ADSP and opens GLINK channels. QRTR and the memory assignment for the modem are missing.

### Completion criteria {#baseband-completion}

- Registration, messages, calls and data each have a record of their own.

### Current limits {#baseband-limits}

- Nothing is implemented here. The EFS partitions of the phone must never be written.

### Next action {#baseband-next_action}

- Write QRTR in the SoC repository.

### Evidence {#baseband-evidence}

Collect evidence using the next action.

## Audio {#audio}

`implemented`

### Hardware and dependencies {#audio-inputs}

- Three amplifiers on one I2C bus and the driver of the haptic motor on another.

### Configuration {#audio-configuration}

- The nodes stay disabled and nothing calls the bus yet.

### Procedure {#audio-procedure}

- Run python3 tools/check.py chip\_bus.

### Development findings {#audio-findings}

- The supply of the amplifiers also feeds the USB repeater. Their pins are pulled down before the supply goes off, because it may stay on for USB.

### Completion criteria {#audio-completion}

- Speakers, microphones and the motor work with the protection of the vendor.

### Current limits {#audio-limits}

- The chips are powered and identified on simulated hardware. Their setup and the path through the ADSP are missing.

### Next action {#audio-next_action}

- Write QRTR and the AudioReach client in the SoC repository.

### Evidence {#audio-evidence}

- `host`: [All orders of both buses and both touch screens keep the shared supplies right, with every access damaged once.](https://github.com/JohnsonGee/UniXNU-madrid/blob/4b34b24f9082d3b585f14369a14abd1a99fbe4d4/tests/chip_bus.cpp)
  Command: <code>python3 tools/check.py chip_bus</code>. Revision: `9c6316e5d2933686c5f87cfa28cf4a84efc39e10`.

## Power {#power}

`host-verified`

### Hardware and dependencies {#power-inputs}

- The regulators, clocks, power domains, resets and pins of the stock device tree of OS4.0.37.0.XEOCNXM.

### Configuration {#power-configuration}

- package/power/Supply.c holds the steps of 39 blocks. package/board/BoardData.inc is generated from dts/madrid.dts and limits every voltage.

### Procedure {#power-procedure}

- Run python3 tools/board.py and python3 tools/check.py supply board.

### Development findings {#power-findings}

- The hardware keeps only the last vote of the kernel for a resource, so one owner sends all votes.
- Until mdr\_supply\_release shared levels stay at their highest vote, because nobody here knows what the firmware and the CPU depend on.
- Every supply, clock, reset, domain, path and pin of a used node has a step or a written reason.

### Completion criteria {#power-completion}

- Each block turns on and off on a phone, and sleep lowers the votes.

### Current limits {#power-limits}

- No vote has been sent to hardware. Peripherals.cpp needs the headers of XNU and is not compiled here. Sleep and frequency changes are missing.

### Next action {#power-next_action}

- Link the owner into the kernel \(tasks K2 and K5\).

### Evidence {#power-evidence}

- `host`: [The steps agree with the device tree, and every order and every fault ends with the recorded state.](https://github.com/JohnsonGee/UniXNU-madrid/blob/4b34b24f9082d3b585f14369a14abd1a99fbe4d4/tests/test_supply.py)
  Command: <code>python3 tools/check.py supply board</code>. Revision: `9c6316e5d2933686c5f87cfa28cf4a84efc39e10`.

## charging {#charging}

`host-verified`

### Hardware and dependencies {#charging-inputs}

- The gauge BQ27Z561, the charge pump SC8585, eight temperature sensors, the SoCCP firmware, and optionally the 40 charging modules from the user's own phone.

### Configuration {#charging-configuration}

- The charger node is disabled. The charge pump also needs xiaomi,allow-charge-pump.

### Procedure {#charging-procedure}

- Run python3 tools/check.py battery charger charging\_service soccp. With MDR\_MODULES and MDR\_TREE also run python3 tools/check.py charging.

### Development findings {#charging-findings}

- The fast charging policy of the vendor runs unchanged on a small Linux runtime. Its writes pass a list of allowed registers.
- The thermal service of Android is not part of the modules and was written anew. The guard reads the gauge by itself and stops the pump.
- The watchdog of the pump, which the vendor mostly leaves off, is started and read back before the pump.

### Completion criteria {#charging-completion}

- Gauge and temperatures agree with Android, then normal charging, then the watchdog at low power, and only then full power, all with a log.

### Current limits {#charging-limits}

- Emulator and stand-ins only. Battery.cpp was not compiled with XNU in this repository. The private protocol of the vendor and wireless charging are not supported.

### Next action {#charging-next_action}

- Link Battery.cpp and the runtime into the kernel and read the gauge on a phone \(task P1\).

### Evidence {#charging-evidence}

- `host`: [Limits, guard and restart of the charging services hold for failing sensors, gauges and pumps.](https://github.com/JohnsonGee/UniXNU-madrid/blob/4b34b24f9082d3b585f14369a14abd1a99fbe4d4/tests/test_charging_service.py)
  Command: <code>python3 tools/check.py battery charger charging_service soccp</code>. Revision: `9c6316e5d2933686c5f87cfa28cf4a84efc39e10`.

## usb {#usb}

`implemented`

### Hardware and dependencies {#usb-inputs}

- The controller at 0xa600000, its two PHYs and the repeater in the PMIC, stream 0x40.

### Configuration {#usb-configuration}

- The node stays disabled and nothing calls the port yet.

### Procedure {#usb-procedure}

- Run python3 tools/check.py links.

### Development findings {#usb-findings}

- The embedded debugger can own the high speed PHY. The port then leaves it and its supply alone and refuses to start.

### Completion criteria {#usb-completion}

- A computer recognizes the phone, and the plug works on both sides.

### Current limits {#usb-limits}

- The device role is prepared on simulated hardware. Endpoints and the driver of iOS are missing.

### Next action {#usb-next_action}

- Find out whether the USB driver of V57AP can take over the controller \(task U1\).

### Evidence {#usb-evidence}

- `source`: [Starts and stops the controller and both PHYs in the order of the vendor.](https://github.com/JohnsonGee/UniXNU-madrid/blob/4b34b24f9082d3b585f14369a14abd1a99fbe4d4/package/links/UsbPort.c)

## camera {#camera}

`host-verified`

### Hardware and dependencies {#camera-inputs}

- Four cameras, the vendor's sensor module files for their power sequences, CSID-lite 0, IFE-lite 0 and stream 0x1800.

### Configuration {#camera-configuration}

- The nodes stay disabled and nothing calls the capture yet.

### Procedure {#camera-procedure}

- Run python3 tools/check.py camera\_power links.

### Development findings {#camera-findings}

- The tele camera releases its reset before its clock, the other three the other way round.
- The test generator uses the same path to memory, so supplies, SMMU and capture can be checked before any sensor runs.

### Completion criteria {#camera-completion}

- The test pattern, then RAW images of each camera arrive in memory.

### Current limits {#camera-limits}

- Simulated hardware only. Sensor settings are data of the vendor and not included. There is no image processing.

### Next action {#camera-next_action}

- Capture the test pattern on a phone \(task C1\).

### Evidence {#camera-evidence}

- `host`: [The power steps of all four cameras agree with the sequences read from the vendor's files.](https://github.com/JohnsonGee/UniXNU-madrid/blob/4b34b24f9082d3b585f14369a14abd1a99fbe4d4/data/camera-power.json)
  Command: <code>python3 tools/check.py camera_power supply links</code>. Revision: `9c6316e5d2933686c5f87cfa28cf4a84efc39e10`.

## Image assembly {#packaging}

`planned`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- The kernelcache of 24A446 for V57AP, which every user downloads from Apple, and the limits of the boot partitions.

### Configuration {#packaging-configuration}

- The archive and its hashes are in os-profiles/ios-27.0.1-24A446-v57ap/profile.toml. There is no \[payload\] and no \[bootimg\] table yet.

### Procedure {#packaging-procedure}

- Follow tasks K4 and B3 in docs/roadmap.md.

### Development findings {#packaging-findings}

- No image was assembled from this repository.
- The size in the ARM64 header of BootShim has to cover BootShim and the whole firmware, and the address in the same header is the base of the firmware. An image without a device tree does not say which phone it is for and is refused.

### Completion criteria {#packaging-completion}

- An image that fits the boot partition is built from a clean checkout and can be started without writing to the phone.

### Current limits {#packaging-limits}

- Only the check of a finished image is implemented. It was used on made-up images. Which header version and which size the boot loader of the phone accepts is not known.

### Next action {#packaging-next_action}

- Link the kernel first \(task K2\), then collect the components for the prelink step.

### Evidence {#packaging-evidence}

- `host`: [Made-up images with the headers 0 to 4 are read back. Cut images, repeated fields, sizes that disagree, overlapping addresses, damaged firmware and other phones are refused. The images are the same, byte for byte, as those of mkbootimg 34.0.5 from Debian and 34.0.4 from Ubuntu.](https://github.com/JohnsonGee/UniXNU-madrid/blob/4b34b24f9082d3b585f14369a14abd1a99fbe4d4/tests/test_boot_image.py)
  Command: <code>python3 tools/check.py boot_image</code>. Revision: `0fac2abe2a48b74685e33ab7c63dc0cd303d76fc`.

## Diagnostics {#diagnostics}

`planned`

### Hardware and dependencies {#diagnostics-inputs}

- The screen of the boot loader and the reserved memory for logs.

### Configuration {#diagnostics-configuration}

- CONFIG\_XNU\_DT\_PANIC\_REGION is set. The region is not described in the device tree yet.

### Procedure {#diagnostics-procedure}

- Follow task B5 in docs/roadmap.md.

### Development findings {#diagnostics-findings}

- The drivers report the result of each step to their caller, and the supply table can tell which block may still be on.
- Firmware cannot print after it was left, so an earlier stage after the handoff starts a new boot in a log. Before the handoff DarwinBoot can return to the menu of the same boot.

### Completion criteria {#diagnostics-completion}

- A failed boot leaves a log that can be read after the restart.

### Current limits {#diagnostics-limits}

- No log of a real boot exists. The stages are found in made-up logs with the lines of the pinned UniXNU and DarwinBoot sources. Nothing writes a log that survives a restart.

### Next action {#diagnostics-next_action}

- Reserve memory for the panic log together with the memory map \(task B2\).

### Evidence {#diagnostics-evidence}

- `host`: [Boots that stop at each stage, repeat or are damaged are kept apart. Made-up identifiers in 17 forms do not reach the exported log or the summary.](https://github.com/JohnsonGee/UniXNU-madrid/blob/4b34b24f9082d3b585f14369a14abd1a99fbe4d4/tests/test_boot_log.py)
  Command: <code>python3 tools/check.py boot_log</code>. Revision: `0fac2abe2a48b74685e33ab7c63dc0cd303d76fc`.

</div>
