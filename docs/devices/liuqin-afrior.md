# Xiaomi Pad 6 Pro \(liuqin, SM8475\): UniXNU device repository \(AFRIOR\)

[AFRIOR/UniXNU-liuqin](https://github.com/AFRIOR/UniXNU-liuqin)

<div v-pre>

Xiaomi Pad 6 Pro \(SM8475\). Android \(HyperOS 3, slot B\) stays untouched; UniXNU gets its own 128 GiB \`unixnu\` partition and boot slot A. No area is device-verified yet: the partition split is done and measured, the firmware and kernel are not built.

Source record: [porting.toml](https://github.com/AFRIOR/UniXNU-liuqin/blob/3aba6bf7b651dbf9b7fb05baee92e0e0d30d9c16/porting.toml), `3aba6bf7b651dbf9b7fb05baee92e0e0d30d9c16`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `planned` |
| [CPU and interrupts](#cpu) | `planned` |
| [Memory and DMA](#memory) | `host-verified` |
| [Storage and root](#storage) | `planned` |
| [Display](#display) | `planned` |
| [Input](#input) | `planned` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `planned` |
| [Diagnostics](#diagnostics) | `planned` |

## Configuration {#configuration}

`host-verified`

Components: `ArmDTPlatform`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- SoC carrier pinned to a77710178a/UniXNU-sm8475-common at cd36e709789940bb10479dd5e1b7420b54687992: its dtsi already carries GIC 0x17100000/0x17180000, timebase 19.2 MHz and UFS PHY 0x1d80000, which match this board.
- OS profile ipados-17.7.11-21H461; iPadOS 26.5.2/27.0.1 and macOS 27.3 additionally need arm64e and an Adreno 730 ABI.
- UEFI firmware follows the WaipioPkg base \(SM8450 family\) rather than sheng's KailuaPkg, because SM8475's PMIC family and UFS PHY belong to waipio.

### Configuration {#configuration-configuration}

- board.soc = SM8475, board.soc\_source = sm8475, board.os\_profile = ipados-17.7.11-21H461, board.kit = liuqin.
- kernel.defconfig = liuqin\_defconfig; config\_fragments = arch/soc/os; patch\_series keeps all four layers in order.
- components.include is limited to ArmDTPlatform, ArmCpu, SoftwareAES, XnuPrelink and DarwinBoot until board drivers are verified.

### Procedure {#configuration-procedure}

- ./unixnu defconfig liuqin\_defconfig -D ../UniXNU-liuqin
- ./unixnu fetch -D ../UniXNU-liuqin
- ./unixnu status --json -D ../UniXNU-liuqin
- python3 scripts/porting-record.py check --device ../UniXNU-liuqin

### Development findings {#configuration-findings}

- Emilelu/UniXNU-sm8475-common is newer but its dtsi has no UFS or SMMU nodes, so it cannot describe this board's storage.
- document97/UniXNU-soc-seed has an empty component list and an empty patch series; it is a placeholder pinned by the document97 device record, not a carrier to build on.
- Three SM8475 carriers exist, so the schema 2 blocker is carrier selection and re-verification, not a missing upstream repository.

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.
- porting-record.py check reports every structured area as valid.

### Current limits {#configuration-limits}

- The carrier is pinned but its dtsi has not yet been compiled and diffed against this board's vendor DTB.
- No area is host-verified or device-verified: the image has not been built or booted.

### Next action {#configuration-next_action}

- Compile the carrier dtsi together with dts/liuqin.dts and compare every address and interrupt against the vendor DTB extracted from this unit.

### Evidence {#configuration-evidence}

- `host`: [defconfig exits 0 and writes out/liuqin/ipados-17.7.11-21H461/liuqin/.config; status exits 0 and resolves the arch, soc \(sm8475 pinned at cd36e7097899\), os and device layers with 61 patches in order and the five selected components; the record checker reports 13 structured areas.](https://github.com/AFRIOR/UniXNU-liuqin/blob/3aba6bf7b651dbf9b7fb05baee92e0e0d30d9c16/board.toml)
  Command: <code>./unixnu defconfig liuqin_defconfig -D ../UniXNU-liuqin &amp;&amp; ./unixnu status -D ../UniXNU-liuqin &amp;&amp; python3 scripts/porting-record.py check --device ../UniXNU-liuqin</code>. Revision: `0c0a12b9139698874e5bfc3d319cffa59f71f667`.

## Firmware and boot {#firmware}

`planned`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Mu-Silicium fork with a liuqinPkg on the WaipioPkg base; 52 vendor INF files map to Binaries/liuqin/Modules.
- UEFI FD window 0xA7100000 + 0x300000 inside the 4 MiB at 0xA7000000; the vendor uefiplat.cfg also reserves 0xA7400000 + 0x200000.
- GOP framebuffer 0xB8000000, 1800x2880, stride 7200, 32 bpp; ABL keeps the panel lit only while the splash region exists.

### Configuration {#firmware-configuration}

- firmware.dsc = Platforms/Xiaomi/liuqinPkg/liuqin.dsc, firmware.fd = Build/liuqinPkg/&\#123;target&\#125;\_CLANGPDB/FV/SILICIUM\_UEFI.fd.
- bootimg.dtb\_node adds /reserved-memory/splash\_region 0xb8000000 + 0x2b00000; without it ABL calls DisableDisplay\(\).
- MuPatches/Gic-Spurious.patch must be applied: an unhandled IPCC interrupt at INTID 0x105 spins forever.

### Procedure {#firmware-procedure}

- Build the firmware volume, then fastboot boot the complete image \(never flash during bring-up\).
- Photograph the panel for the menu and the DarwinBoot hand-off line.

### Development findings {#firmware-findings}

- The stock boot image is header v4 \(header\_size 1584\) while the board selects header v0; whether ABL accepts v0 is the only item that cannot be settled statically.
- FVMAIN has only about 2.6 KiB free in the document97 build, so any additional UEFI module needs a size budget first.
- The vendor\_boot Cape DTB has an empty memory node and only generic reserved regions: splash and ramoops addresses must come from the dtbo or the mainline DTS.
- SEC must select SP\_ELx before exceptions are enabled, and DisplayDxe depends on two orphan protocol GUIDs that a glue driver has to publish.

### Completion criteria {#firmware-completion}

- The panel shows the UniXNU menu and DarwinBoot reports a successful hand-off to the kernel.
- The firmware build is reproducible from a clean checkout with documented commands.

### Current limits {#firmware-limits}

- liuqinPkg does not exist yet; no firmware has been built for this board.
- Android stays on slot B with its original boot and vendor\_boot images, which are never written.

### Next action {#firmware-next_action}

- Create liuqinPkg from the WaipioPkg base, import the 93 vendor PE32 and 56 raw files, and settle the header v0 question with one fastboot boot.

### Evidence {#firmware-evidence}

Collect evidence using the next action.

## CPU and interrupts {#cpu}

`planned`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- SM8475: one Cortex-X3, three A710 and four A510 cores; MPIDRs are flat 0x000 to 0x700.
- GICv3 at 0x17100000 \(distributor\) and 0x17180000 \(redistributors\), stride 0x40000.
- Architectural timer at 19.2 MHz, taken from the carrier dtsi.

### Configuration {#cpu-configuration}

- payload.kernel\_args starts with cpus=1 and the count is raised after the single-core boot works.
- payload.adt.cpu\_regs covers 0x100 through 0x700.

### Procedure {#cpu-procedure}

- Boot one core to scheduler start and record the panel checkpoints.
- Enable the remaining cores one at a time and watch for GIC or IPI faults.

### Development findings {#cpu-findings}

- The SM8450 family numbers the core in Affinity1 while SM8475 uses flat MPIDRs; the carrier's native-smp-secondary patch masks 16 bits for the 4 KiB machine config.
- No board on this SoC has been device-verified for SMP, cpufreq or deep idle yet.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.
- Frequency scaling is readable and switchable.

### Current limits {#cpu-limits}

- SMP, hotplug and deep idle are untested on this board.

### Next action {#cpu-next_action}

- Build the firmware and kernel far enough to observe a single-core boot before enabling more cores.

### Evidence {#cpu-evidence}

Collect evidence using the next action.

## Memory and DMA {#memory}

`host-verified`

### Hardware and dependencies {#memory-inputs}

- 8 GB variant, five DRAM banks: 0x80000000+0x6a000000, 0xf1400000+0x0ec00000, 0x800000000+0x39700000, 0x839d00000+0x01e00000, 0x840000000+0x140000000.
- 7.81 GiB described, 5 banks, 58 reserved regions, 12 allocatable for 6.33 GiB usable.
- SMMU at 0x15000000; UFS stream SID 0xe0.

### Configuration {#memory-configuration}

- dts memory node lists the five banks; each 64-bit size is written as two cells because dtc truncates a single-cell size.
- payload.adt.owned\_memory\_size is currently 0x20000000 and must be measured on this unit.

### Procedure {#memory-procedure}

- Generate the memory description from the vendor uefiplat.cfg and the mainline DTS, then intersect it with the UEFI memory map.
- Compare the reserved and allocatable sets against the live descriptor table before trusting the ADT.

### Development findings {#memory-findings}

- The vendor uefiplat.cfg lists MaxMemoryRegions 74, DXE heap 0xF8000000 + 0x07c00000 and a kernel reservation at 0xA8000000 + 0x10000000.
- The 12 GB variant has no verified work: the only prior attempt is an unverified physmap padding patch that stopped in October 2026.
- Compiling dts/liuqin.dts against the carrier's sm8475.dtsi first failed because the last memory bank's size 0x140000000 was written as one cell; dtc rejects a 32-bit element and silently truncates otherwise.
- The vendor DTB carries 54 reserved-memory children including xbl\_ramdump\_region@a6b80000 and video\_region@85700000, which confirms that the reference board's 0x85700000 is video on this board.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.
- vm\_page\_bootstrap reports a stable free and wired count across boots.

### Current limits {#memory-limits}

- The 12 GB variant is unsupported and the ADT memory size is still a placeholder.
- Only the first memory bank has been compared against the vendor DTB; the remaining four still need an element-by-element check.

### Next action {#memory-next_action}

- Extend the comparison to all five banks and to the full reserved-memory set, then regenerate the descriptor list from this unit's live FDT.

### Evidence {#memory-evidence}

- `host`: [The vendor DTB from this unit decompiles to 34878 lines and reports the same GIC distributor \(0x17100000 + 0x10000, redistributor 0x17180000 + 0x200000, stride 0x40000\), the same 19.2 MHz timebase, the same UFS PHY at 0x1d80000 + 0x2000 and the same first memory bank 0x80000000 + 0x6a000000 as the carrier; dts/liuqin.dts now compiles to 4187 bytes with no errors after the 64-bit cell, missing tlmm node and bus reg-length fixes.](https://github.com/AFRIOR/UniXNU-liuqin/blob/3aba6bf7b651dbf9b7fb05baee92e0e0d30d9c16/dts/liuqin.dts)
  Command: <code>dtc -I dtb -O dts -o vendor.dts vendor-fdt.dtb &amp;&amp; dtc -I dts -O dtb -o liuqin.dtb -i &lt;carrier&gt;/dts -i &lt;device&gt;/dts &lt;device&gt;/dts/liuqin.dts</code>. Revision: `27ed1f0e744031162e1e342577a753393a535bf7`.

## Storage and root {#storage}

`planned`

### Hardware and dependencies {#storage-inputs}

- UFS 3.1: controller 0x1d84000, PHY 0x1d80000 \(the SM8450 family window, not SM8550's 0x1d87000\), SMMU SID 0xe0, SPI 265.
- SK Hynix HN8T35DZHKX079, 1 TB, 4096-byte logical and physical sectors.
- Dedicated unixnu partition: LBA 28177408 to 61731832, 128.000 GiB, created 2026-11-28 and read back from the device.

### Configuration {#storage-configuration}

- board.toml \[userdata\] points at the unixnu partition with lba\_bytes = 4096.
- Android's own userdata was shrunk to 96.967 GiB \(25,419,001 F2FS blocks\) before the GPT change, so the two never overlap.

### Procedure {#storage-procedure}

- Probe the controller and PHY, then read SCSI capacity and the GPT from the unixnu partition.
- Exercise a write path and verify data survives a reboot.
- Install the OS and SystemOS windows into the partition.

### Development findings {#storage-findings}

- The F2FS shrink had to run as a file ioctl on /data: issuing F2FS\_IOC\_RESIZE\_FS on /dev/block/dm-55 returns ENOTTY, and a block count that is not a multiple of the 512-block section returns EINVAL.
- The whole userdata partition is wrapped by metadata encryption, so only the dm device exposes an F2FS superblock; by-name/userdata shows no valid magic.
- The device's backup GPT entries live at LBA 61731833, one sector past last\_usable, so a six-sector tail dump silently misses the first entries sector.

### Completion criteria {#storage-completion}

- The root volume mounts read-write and survives a reboot with data intact.
- Every selected storage component has a record with device evidence.

### Current limits {#storage-limits}

- No UniXNU storage driver has been built or booted on this board; the partition is empty.

### Next action {#storage-next_action}

- Pick and pin a UFS implementation, then adapt its PHY and SID values to 0x1d80000 and 0xe0.

### Evidence {#storage-evidence}

Collect evidence using the next action.

## Display {#display}

`planned`

### Hardware and dependencies {#display-inputs}

- Novatek NT36532 TDDI, CSOT m81\_42\_02\_0b module, 1800x2880, dual bonded DSI, DSC 1.1 with 450x20 slices, 8 bpc, 120 Hz, video mode.
- Kinetic KTZ8866 backlight on i2c1 \(i2c@984000\) at address 0x11, enable GPIO 6, five current sinks, 11-bit brightness.
- GOP framebuffer 0xB8000000, stride 7200, 32 bpp, outside the DarwinBoot load window.

### Configuration {#display-configuration}

- kernel args carry fb=0xb8000000,1800,2880,7200 and display\_scale = 2 in the ADT.
- The backlight driver uses the fixed bus and GPIO numbers because the ADT has no backlight node.

### Procedure {#display-procedure}

- Keep the boot console path that writes the handed-off framebuffer through an identity mapping, then rebind with ml\_io\_map after pmap\_bootstrap.
- Bring up the graphics client and Surface path, then enable the backlight and 120 Hz.

### Development findings {#display-findings}

- A missing display-scale becomes zero in FBSDisplayMode, the logical size becomes infinite and SpringBoard deliberately traps before creating its main display.
- The framebuffer is BGRA: 0xff00ff00 is green, 0xff0000ff is blue and 0xffff0000 is red on this panel.
- Only the boot console path has ever been verified on this board; there is no graphics client, no Surface and no backlight control.

### Completion criteria {#display-completion}

- The desktop renders at 1800x2880 with correct colours and no tearing, and brightness is adjustable.

### Current limits {#display-limits}

- No display component is selected and no presentation path exists yet.

### Next action {#display-next_action}

- Wire GopFramebuffer for the console hand-off and light the KTZ8866 through the fixed i2c1 address.

### Evidence {#display-evidence}

Collect evidence using the next action.

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- NT36532 touch on spi4 \(spi@990000\) chip select 0 at 9.6 MHz, IRQ GPIO 21 rising edge, software reset register 0x1fb43e, no reset line.
- The controller is flashless: the host downloads the panel module firmware at every boot, and the handshake window is about 18 seconds.
- Buttons: power and volume-down on PON, volume-up on PM8350 GPIO 6 \(PPID 0x18d\).

### Configuration {#input-configuration}

- dts describes the SPI clock, IRQ and swrst address; the panel module firmware is chosen by a kernel argument.
- kernel args start with the single-core set and add the touch enable once the driver is built.

### Procedure {#input-procedure}

- Port the NT36532 driver, dropping the reset line and keeping the GENI duplex opcode 3 and the 0xa5 escape quirk.
- Verify touch IDs and coordinate mapping, then rotation.

### Development findings {#input-findings}

- The mainline board DTS runs this controller at 9.6 MHz, not the 8 MHz recorded in one community note.
- The magnetic keyboard is a Nanosic WN8030 and is out of scope for the first milestone.

### Completion criteria {#input-completion}

- Taps and swipes reach the desktop with correct touch IDs and coordinates after rotation.

### Current limits {#input-limits}

- No touch driver is built for this board; the panel module firmware source is not yet staged.

### Next action {#input-next_action}

- Port the NT36532 driver against this board's wiring and stage the firmware for both panel modules.

### Evidence {#input-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Adreno 730, an a6xx-family part; the tree's Adreno740 provider targets SM8550's a740.
- The ZAP and GMU firmware must be extracted from this unit because signatures are per device.
- GPUCC, SMMU stream and dcvs requests must come from this board's vendor DTB.

### Configuration {#gpu-configuration}

- The first images keep scanout and the GPU memory pool disabled until a device is created.

### Procedure {#gpu-procedure}

- Extract this unit's a730 ZAP and GMU firmware.
- Correct PM4 and register definitions for a6xx, then run the smallest Metal device creation test.
- Enable scanout and the memory pool incrementally.

### Development findings {#gpu-findings}

- No GPU code exists for this board: every community record lists it as planned and the closure contains no GPU component.
- The same SoC's pong stack runs A730 rendering on Nothing Phone \(2\), so the work is board data plus firmware, not a new driver.

### Completion criteria {#gpu-completion}

- A Metal device is created, command queues submit without replays and the desktop is composed by the GPU.

### Current limits {#gpu-limits}

- Nothing has been attempted on this board.

### Next action {#gpu-next_action}

- Extract the a730 ZAP firmware from this unit and compare the GPUCC values with the pong stack.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- WCN6855 / QCA6490 on PCIe0: wlan-en GPIO 80, reset GPIO 94, clkreq GPIO 95, wake GPIO 96, xo-clk GPIO 204.
- Board calibration bd\_m81gf.elf reports qmi-chip-id 18 and qmi-board-id 255 and must be staged as bdwlang.elf for ath11k.
- PCIe0 differs from the reference board at six registers: 0x60/0x64, 0x90/0x94/0x98 and 0xe3c.

### Configuration {#network-configuration}

- No network component is selected; Ath12kWifi targets WCN7850 and does not apply to this board.

### Procedure {#network-procedure}

- Bring up the PCIe link, then MHI, then firmware loading, then scan and connect.

### Development findings {#network-findings}

- Bluetooth is on the same chip \(bt-en GPIO 81, sw-ctrl GPIO 82\) and has no driver in any community record for this board.
- The pong stack already implements QCA6490 over PCIe0 with ath11k, so the board values can be transplanted once they are measured here.

### Completion criteria {#network-completion}

- The tablet associates with an access point and passes traffic, and Bluetooth can be toggled and scanned.

### Current limits {#network-limits}

- No Wi-Fi or Bluetooth code has been built for this board.

### Next action {#network-next_action}

- Verify the PCIe0 link with the board's six register values before attempting firmware load.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- WCD9380 codec with four CS35L41 smart amplifiers; the vendor exposes no AP-visible DMIC.
- ADSP firmware region 0x9fd00000 + 0x03100000; the reference board's 0x85700000 is video memory on this board.

### Configuration {#audio-configuration}

- Audio stays disabled in the first images.

### Procedure {#audio-procedure}

- Start ADSP PAS1 and the PMIC GLINK power service, then add a CS35L41 codec layer and routing.

### Development findings {#audio-findings}

- The reference board drives TFA9873 amplifiers, so its codec layer cannot be reused; this board needs a CS35L41 implementation.

### Completion criteria {#audio-completion}

- The speakers play audio with correct routing and volume.

### Current limits {#audio-limits}

- Nothing has been attempted.

### Next action {#audio-next_action}

- Start ADSP PAS1 and read a battery value through PMIC GLINK before writing any codec code.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- PM8350, PM8350C, PMR735A and PMK8350; this family differs from SM8550's PM8550 set.
- PON handles power and volume-down; volume-up is PM8350 GPIO 6.
- ADSP firmware is rebuilt from the split vendor files with the reference merge script.

### Configuration {#power-configuration}

- The PMGR gate is required before any regulator work; the watchdog daemon is disabled during bring-up.

### Procedure {#power-procedure}

- Enumerate the regulators, then battery units, then charging, then suspend and resume.

### Development findings {#power-findings}

- No charging control and no suspend or resume exists on any community branch for this board.
- Battery and regulator states are untested; only the PMGR gate itself has been observed to pass.

### Completion criteria {#power-completion}

- Battery level is readable, charging is controllable and the device suspends and resumes.

### Current limits {#power-limits}

- No power component is selected and no regulator table exists for this board.

### Next action {#power-next_action}

- Bring up PMIC GLINK and read the battery once the kernel boots.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`planned`

Components: `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#packaging-inputs}

- 21H461 IPSW members: KernelCache, DeviceTree, StaticTrustCache, Cryptex1,SystemTrustCache.
- Boot partition limit 96 MiB; the largest image accepted on this board so far is 69,525,504 bytes.
- CI needs a macOS runner for the kernel and userdata stages and a unique chip id secret for the platform seed.

### Configuration {#packaging-configuration}

- package.defconfig maps ipados-17.7.11-21H461 to liuqin\_defconfig.
- boot\_partition\_bytes = 100663296 matches the boot\_a partition on this unit.

### Procedure {#packaging-procedure}

- Run kernel, package, firmware, payload and bootimg in order, then verify the product manifest.
- Load the image with fastboot boot; only write boot\_a after the first successful boot.

### Development findings {#packaging-findings}

- An image of 68,476,928 bytes means the MBR wrap was skipped and PartitionDxe cannot see the ESP.
- This unit's boot\_a is entirely zero and Android boots from slot B, so the two systems can be selected with fastboot --set-active instead of swapping images.

### Completion criteria {#packaging-completion}

- A clean checkout with documented commands produces the same image size and manifest.
- The image boots from slot A while Android still boots from slot B.

### Current limits {#packaging-limits}

- scripts/package.sh has never run for this board and no image exists.

### Next action {#packaging-next_action}

- Fill the packaging script and workflow for liuqin, then run the first build on a macOS runner.

### Evidence {#packaging-evidence}

Collect evidence using the next action.

## Diagnostics {#diagnostics}

`planned`

### Hardware and dependencies {#diagnostics-inputs}

- ramoops console at 0xA7000000, 4 MiB, split between console and pmsg.
- No usable debug UART on this board; the panel is the only channel, plus an optional in-kernel USB CDC-ACM port.
- A USB debug port needs DTR asserted or the kernel sends nothing.

### Configuration {#diagnostics-configuration}

- Boot progress output and the panic screen stay enabled during bring-up.

### Procedure {#diagnostics-procedure}

- Photograph the panel at every checkpoint and symbolicate the reported pc, lr and far offline.
- Keep the boot log inside the kernel text slot so it survives a reset.

### Development findings {#diagnostics-findings}

- Stage bands are drawn through an identity mapping before pmap\_bootstrap; after the ttb switch that mapping is gone, so the band address must be rebound first.
- The page-table block template must be 0x601: 0x4c1 is read-only and faults on the first framebuffer write.

### Completion criteria {#diagnostics-completion}

- Every boot round yields a decodable pc, lr and far with a matching boot log.

### Current limits {#diagnostics-limits}

- No logging path has been exercised on this board yet.

### Next action {#diagnostics-next_action}

- Add the boot-progress and ramoops plumbing while the firmware is built, so the first kernel boot is observable.

### Evidence {#diagnostics-evidence}

Collect evidence using the next action.

</div>
