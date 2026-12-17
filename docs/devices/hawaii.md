# Motorola Moto E32 \(XT2227-1\), Unisoc UMS9230 / Tiger T606

[lu4nn3ry/hawaii-unixnu](https://github.com/lu4nn3ry/hawaii-unixnu)

<div v-pre>

Motorola Moto E32 \(XT2227-1\), Unisoc UMS9230/T606. UEFI firmware builds and boots to SEC \(cyan/magenta stage markers confirmed on hardware\). DXE/PEI hang after SEC C code. No XNU kernel boot yet.

Source record: [porting.toml](https://github.com/lu4nn3ry/hawaii-unixnu/blob/c3500b9d37cd9050a26aded38fb8e0aefa374651/porting.toml), `c3500b9d37cd9050a26aded38fb8e0aefa374651`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `planned` |
| [Display](#display) | `planned` |
| [Input](#input) | `planned` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [kernel](#kernel) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- Vendor partition dumps \(boot\_b, uboot\_b\), motorola-moto-e32-root repo
- board.toml: schema\_version 2, soc=UMS9230, os\_profile=ipados-17.7.11-21H461

### Configuration {#configuration-configuration}

- board.soc = UMS9230
- board.os\_profile = ipados-17.7.11-21H461
- config\_fragments = arch common + soc:configs/ums9230.config

### Procedure {#configuration-procedure}

- 1. ./unixnu defconfig hawaii\_defconfig -D .
- 2. ./unixnu fetch
- 3. ./unixnu status --json

### Development findings {#configuration-findings}

- See AGENTS.md for full technical details.

### Completion criteria {#configuration-completion}

- See next\_action for the next concrete step.

### Current limits {#configuration-limits}

- SoC source selected locally through local.toml until soc/UniXNU-ums9230-common is published

### Next action {#configuration-next_action}

- Publish soc/UniXNU-ums9230-common, pin its commit, re-run defconfig/status

### Evidence {#configuration-evidence}

- `host`: [defconfig resolves 5 components](https://github.com/lu4nn3ry/hawaii-unixnu/blob/c3500b9d37cd9050a26aded38fb8e0aefa374651/board.toml)
  Command: <code>./unixnu defconfig</code>. Revision: `a214152000000000000000000000000000000000`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- FD\_BASE=0x80800000, FD\_SIZE=0x400000 from vendor uboot\_b header
- BootShim ARM64 Image with ARMd magic at 0x38, .ltorg before \_Payload
- UEFI FD: SEC+PEI+DXE with PlatformSecLib \(cyan/magenta stage markers\), MemoryMapLib, SerialPortLib \(RGB565\), BringupDxe

### Configuration {#firmware-configuration}

- Toolchain: CLANGDWARF \(not CLANGPDB\)
- Dependencies: mu\_basecore + mu\_plus + mu\_oem\_sample
- kernel\_compression = none \(raw ARM64 Image\)
- AVB SHA256\_RSA4096 rollback index 2

### Procedure {#firmware-procedure}

- 1. Build: ./unixnu build firmware --uefi uefi-hawaii
- 2. Assemble: python3 scripts/assemble\_bootshim\_fd.py
- 3. Pack: python3 scripts/pack\_unixnu\_boot.py
- 4. Sign: python3 scripts/avb\_sign.py
- 5. Flash: dd to boot\_a via root, fastboot set\_active a

### Development findings {#firmware-findings}

- See AGENTS.md for full technical details.

### Completion criteria {#firmware-completion}

- See next\_action for the next concrete step.

### Current limits {#firmware-limits}

- DXE/PEI hangs after SEC C code \(magenta\) - no EndOfDxe reached
- No UART on device - framebuffer stage markers are the only diagnostic
- Framebuffer half-painted suggests stride/resolution mismatch with DPU scanout

### Next action {#firmware-next_action}

- Fix PEI/DXE hang: check MemoryInitPeiLib against MemoryMapLib, check ArmGicDxe GIC base, check TimerDxe PPI numbers

### Evidence {#firmware-evidence}

- `device`: [cyan \(SEC asm\) then magenta \(SEC C\) confirmed on hardware; device hangs after magenta, does not reset](https://github.com/lu4nn3ry/hawaii-unixnu/blob/c3500b9d37cd9050a26aded38fb8e0aefa374651/BOOT_DEBUG_LOG.md)
  Command: <code>fastboot set_active a + reboot</code>. Revision: `a214152000000000000000000000000000000000`.

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Vendor DTS: 6x Cortex-A55 + 2x Cortex-A75, PSCI, GICv3 0x10000000/0x10040000, timer PPI 13/14/11/10

### Configuration {#cpu-configuration}

- PcdCoreCount=8
- PcdClusterCount=2
- PcdGicDistributorBase=0x10000000
- PcdGicRedistributorsBase=0x10040000
- Timer PPIs: 13/14/11/10

### Procedure {#cpu-procedure}

- 1. Read vendor DTS ums9230.dtsi for CPU topology, GICv3 and timer PPIs
- 2. Set ArmDTPlatform and ArmCpu PCDs in the hawaii platform config
- 3. Run ./unixnu status -D . and ./unixnu tree -D . to confirm components resolve
- 4. Device gate: DXE must load ArmGicDxe without a hang before claiming completion

### Development findings {#cpu-findings}

- See AGENTS.md for full technical details.

### Completion criteria {#cpu-completion}

- See next\_action for the next concrete step.

### Current limits {#cpu-limits}

- ArmGicDxe may hang if GIC base is wrong - not yet verified in DXE

### Next action {#cpu-next_action}

- Verify GIC base in DXE by checking if ArmGicDxe loads without fault

### Evidence {#cpu-evidence}

- `host`: [CPU and GIC nodes match vendor DTS](https://github.com/lu4nn3ry/hawaii-unixnu/blob/c3500b9d37cd9050a26aded38fb8e0aefa374651/dts/hawaii.dts)
  Command: <code>./unixnu status</code>. Revision: `a214152000000000000000000000000000000000`.

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- System RAM: 0x80000000-0x17fffefff \(4 GiB\)
- Framebuffer: 0x9e000000 \(logobuffer\)
- Ramoops: 0xfff80000 \(0x40000\)

### Configuration {#memory-configuration}

- UEFI Stack: 0x80480000 \(2 MB\)
- SEC Heap: 0x80680000 \(1 MB\)
- MMU PT: 0x80780000 \(0x40000\)
- UEFI FD: 0x80800000 \(4 MB\)
- DXE Heap: 0x80C00000 \(19.9 MB\)
- VarStore: 0x81FD0000 \(0x20000\)
- FDT: 0x82000000 \(1 MB\)

### Procedure {#memory-procedure}

- 1. Map RAM from /proc/iomem: 0x80000000-0x853effff and 0x85400000-0x17fffefff
- 2. Reserve stack, SEC heap, MMU PT, FD 0x80800000+0x400000, DXE heap, VarStore and FDT
- 3. Build SEC and PEI with MemoryMapLib and MemoryInitPeiLib
- 4. Validate on device by cyan and magenta framebuffer markers and no overlap fault

### Development findings {#memory-findings}

- See AGENTS.md for full technical details.

### Completion criteria {#memory-completion}

- See next\_action for the next concrete step.

### Current limits {#memory-limits}

- Initrd window size may not match actual ramdisk load address
- Vendor reserved regions \(audio, DSP, modem\) may overlap DXE heap

### Next action {#memory-next_action}

- Verify MemoryMapLib against /proc/iomem after fixing PEI hang
- Check if MemoryInitPeiLib rejects overlapping regions

### Evidence {#memory-evidence}

- `host`: [Memory map compiles and links into SEC](https://github.com/lu4nn3ry/hawaii-unixnu/blob/c3500b9d37cd9050a26aded38fb8e0aefa374651/uefi-hawaii/Platforms/Unisoc/hawaiiPkg/Library/MemoryMapLib/MemoryMapLib.c)
  Command: <code>./unixnu build firmware</code>. Revision: `a214152000000000000000000000000000000000`.

## Storage and root {#storage}

`planned`

Components: `SdhciBlock`.

### Hardware and dependencies {#storage-inputs}

- SDHCI at 0x201a0000 \(not 0x71400000 as in UMS512\)
- UFS at 0x20200000
- Reference: woshimaniubi8/unixnu-eebbk-a2\_x2-ums512 drivers/SdhciBlock

### Configuration {#storage-configuration}

- UFS controller at 0x20200000 is the stock Android storage path
- SDHCI reference base 0x201a0000 from the UMS512 sibling is not yet wired into XNU
- Root volume planned on UFS; no eMMC path on hawaii

### Procedure {#storage-procedure}

- 1. Read /proc/iomem and the vendor DTB for UFS and SDHCI nodes
- 2. Port SdhciBlock from the UMS512 reference with the hawaii base address
- 3. Verify register reads in DXE before enabling XNU storage

### Development findings {#storage-findings}

- See AGENTS.md for full technical details.

### Completion criteria {#storage-completion}

- See next\_action for the next concrete step.

### Current limits {#storage-limits}

- SDHCI register map not verified on hardware
- UFS vs eMMC path not confirmed

### Next action {#storage-next_action}

- Verify SDHCI register map matches UMS512
- Test storage driver on hardware after DXE is working

### Evidence {#storage-evidence}

Collect evidence using the next action.

## Display {#display}

`planned`

### Hardware and dependencies {#display-inputs}

- DPU at 0x31000000, DSI at 0x31100000
- Panel: 1600x720, RGB565, framebuffer at 0x9e000000
- Bootargs: lcd\_name=lcd\_nt36525c\_boe\_mipi\_fhd, lcd\_size=1600x720

### Configuration {#display-configuration}

- PcdFrameBufferWidth=1600
- PcdFrameBufferHeight=720
- PcdFrameBufferColorDepth=16 \(RGB565\)

### Procedure {#display-procedure}

- 1. Confirm framebuffer at 0x9e000000 from the PlatformSecLib paint
- 2. Read DPU/DSI bases and panel timing from the vendor DTB
- 3. Compare the painted area with 1600x720 RGB565 to derive the real stride
- 4. Implement GOP only after the UEFI BDS menu is reached

### Development findings {#display-findings}

- See AGENTS.md for full technical details.

### Completion criteria {#display-completion}

- See next\_action for the next concrete step.

### Current limits {#display-limits}

- SimpleFbDxe assumes cboot leaves DPU scanning out 0x9e000000
- Framebuffer half-painted suggests stride mismatch - DPU may scan at different resolution
- No DPU/DSI init driver - panel may not be initialized

### Next action {#display-next_action}

- Verify framebuffer stride by checking DPU registers at 0x31000000
- Write DPU/DSI GOP driver if SimpleFbDxe does not work

### Evidence {#display-evidence}

- `device`: [Cyan paint covered top half of screen, bottom half shows Motorola logo - DPU is scanning 0x9e000000 but stride/resolution differs from 1600x720](https://github.com/lu4nn3ry/hawaii-unixnu/blob/c3500b9d37cd9050a26aded38fb8e0aefa374651/BOOT_DEBUG_LOG.md)
  Command: <code>screen observation</code>. Revision: `a214152000000000000000000000000000000000`.

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- GPIO keys: power \(gpio 73\), volumedown \(gpio 122\), volumeup \(gpio 73\)
- Touch controller not identified \(cit\_tp=0x00 in bootargs\)
- I2C3: aw9610x, ucp1301, vl53l0

### Configuration {#input-configuration}

- Power key gpio 73 and volume-down gpio 122 to be re-confirmed from vendor DTS
- I2C3 peripherals aw9610x, ucp1301 and vl53l0
- Touch controller unresolved: cit\_tp=0x00 in bootargs

### Procedure {#input-procedure}

- 1. Dump GPIO and IIC nodes from the vendor DTS
- 2. Identify the touch chip from kernel driver compatible strings
- 3. Port GPIO keys first, then touch

### Development findings {#input-findings}

- See AGENTS.md for full technical details.

### Completion criteria {#input-completion}

- See next\_action for the next concrete step.

### Current limits {#input-limits}

- No UniXNU touch driver for Goodix gt9xx or Unisoc touch
- Touch controller chip not identified

### Next action {#input-next_action}

- Identify touch controller from vendor kernel sources
- Implement touch driver

### Evidence {#input-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`planned`

Components: `MaliG57`.

### Hardware and dependencies {#gpu-inputs}

- GPU at 0x23100000 \(sprd,mali-natt\), GIC\_SPI 60 x3 \(JOB/MMU/GPU\)
- Mali-G57 Valhall, r28p0-01eac0 DDK
- DVFS: 150-3300 MHz

### Configuration {#gpu-configuration}

- GPU base 0x23100000, sprd,mali-natt
- Mali-G57 Valhall with DDK r28p0-01eac0
- GIC SPI 60 for JOB/MMU/GPU and DVFS 150-3300 MHz

### Procedure {#gpu-procedure}

- 1. Confirm GPU\_ID from the vendor kbase driver
- 2. Extract DDK r28p0 patches 0014-0017 from the vendor kernel repo
- 3. Replace the skeleton NativeMaliG57 with the ported kbase bindings

### Development findings {#gpu-findings}

- See AGENTS.md for full technical details.

### Completion criteria {#gpu-completion}

- See next\_action for the next concrete step.

### Current limits {#gpu-limits}

- GPU\_ID not confirmed from vendor DTB
- NativeMaliG57.cpp is skeleton, not functional

### Next action {#gpu-next_action}

- Extract Mali kbase DDK r28p0 from CreitinGameplays patches 0014-0017
- Confirm GPU\_ID from vendor kernel
- Complete driver implementation

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

Components: `WcnWifi`.

### Hardware and dependencies {#network-inputs}

- WCN: sprd,ums9230-wcn, SDIO-based combo Wi-Fi/BT
- Reference: linux/drivers/net/wireless/unisoc/ \(SC23xx\)

### Configuration {#network-configuration}

- WCN combo SDIO Wi-Fi and BT, sprd,ums9230-wcn
- Firmware extraction from vendor partitions is pending
- No UniXNU Wi-Fi driver exists yet

### Procedure {#network-procedure}

- 1. Locate wcnmodem.bin and SDIO firmware in the vendor firmware paths
- 2. Port Linux unisoc SC23xx initialization to XNU
- 3. Defer until UEFI and DarwinBoot boot are stable

### Development findings {#network-findings}

- See AGENTS.md for full technical details.

### Completion criteria {#network-completion}

- See next\_action for the next concrete step.

### Current limits {#network-limits}

- No open-source UniXNU Wi-Fi driver for Unisoc WCN
- Firmware not extracted from vendor partitions

### Next action {#network-next_action}

- Extract wcnmodem.bin and firmware from vendor partitions
- Implement Wi-Fi driver based on Linux unisoc reference

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Codec: sprd,vbc-v4-codec-sc2730
- I2S: sprd,i2s-null-codec
- Audio DSP: audio-mem@94100000, audiodsp-mem@89000000

### Configuration {#audio-configuration}

- Codec sprd,vbc-v4-codec-sc2730
- I2S sprd,i2s-null-codec
- DSP regions audio-mem@94100000 and audiodsp-mem@89000000

### Procedure {#audio-procedure}

- 1. Inventory DSP firmware blobs from vendor partitions
- 2. Map I2S and DMA nodes from the vendor DTS
- 3. Implement audio after storage and display

### Development findings {#audio-findings}

- See AGENTS.md for full technical details.

### Completion criteria {#audio-completion}

- See next\_action for the next concrete step.

### Current limits {#audio-limits}

- No audio driver implemented
- DSP firmware not extracted

### Next action {#audio-next_action}

- Inventory audio DSP firmware from vendor partitions
- Implement audio driver

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- PMIC: SC2730 \(sprd,sc2731-regulator, sprd,sc2730-regulator\)
- 32 regulators: vddcpu, vddgpu, vddcore, vddmem, etc.
- PMIC SPI at 0x64200000

### Configuration {#power-configuration}

- PMIC SC2730 with SPI base 0x64200000
- 32 regulators including vddcpu, vddgpu, vddcore and vddmem
- Regulator map sourced from sprd,sc2730.dtsi

### Procedure {#power-procedure}

- 1. Parse regulator nodes from the vendor DTS
- 2. Implement SC2730 SPI access in UEFI and XNU
- 3. Register regulators before CPU and GPU DVFS

### Development findings {#power-findings}

- See AGENTS.md for full technical details.

### Completion criteria {#power-completion}

- See next\_action for the next concrete step.

### Current limits {#power-limits}

- No power driver implemented
- Regulator mapping not verified on hardware

### Next action {#power-next_action}

- Implement SC2730 PMIC driver via SPI
- Register regulators with XNU power management

### Evidence {#power-evidence}

Collect evidence using the next action.

## kernel {#kernel}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`.

### Hardware and dependencies {#kernel-inputs}

- XNU xnu-10063.141.1 \(d8b80295118ef25ac3a784134bcf95cd8e88109f\)
- Toolchain: clang-24, 28 xnu patches applied
- Prelink ABI patches applied

### Configuration {#kernel-configuration}

- ARCH\_CONFIGS=ARM64
- MACHINE\_CONFIGS=BCM2837
- KERNEL\_CONFIGS=DEVELOPMENT

### Procedure {#kernel-procedure}

- 1. Select the profile: baseline ipados-17.7.11-21H461, target ios-16.7.16-20H392
- 2. Apply the arch, soc and device XNU patch series in order
- 3. Build with clang-24 and cctools ld64-956.6
- 4. Verify kernel.macho sha256 a239a3a2 and the Mach-O arm64 layout
- 5. Device gate: require UNIXNU and DARWINBOOT markers before claiming a boot

### Development findings {#kernel-findings}

- See AGENTS.md for full technical details.

### Completion criteria {#kernel-completion}

- See next\_action for the next concrete step.

### Current limits {#kernel-limits}

- BCM2837 machine config used \(not UMS9230-specific\)
- Prelink ABI patches applied manually, not in series

### Next action {#kernel-next_action}

- Create UMS9230-specific machine config
- Commit prelink ABI patches to patches/xnu/ series

### Evidence {#kernel-evidence}

- `host`: [kernel.macho generated: sha256 a239a3a2, \~51MB, Mach-O arm64](https://github.com/lu4nn3ry/hawaii-unixnu/blob/c3500b9d37cd9050a26aded38fb8e0aefa374651/PORTING.md)
  Command: <code>./unixnu kernel</code>. Revision: `a214152000000000000000000000000000000000`.

## Image assembly {#packaging}

`implemented`

Components: `SoftwareAES`, `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- boot\_b header: ANDROID\! v2, pagesize 2048, kernel\_addr 0x8000
- BootShim+UEFI FD as kernel, payload FAT as ramdisk, DTB preserved

### Configuration {#packaging-configuration}

- header\_version=2
- kernel\_compression=none
- AVB SHA256\_RSA4096 rollback index 2

### Procedure {#packaging-procedure}

- 1. Pack BootShim plus FD as kernel and the payload FAT as ramdisk
- 2. Preserve the stock DTB at offset 0x2125800
- 3. Add the AVB footer with SHA256\_RSA4096, rollback index 2 and the stock salt
- 4. Self-test that kernel and ramdisk are byte-identical and the DTB offset is kept
- 5. Write with dd to boot\_a only and verify boot\_b before and after

### Development findings {#packaging-findings}

- See AGENTS.md for full technical details.

### Completion criteria {#packaging-completion}

- See next\_action for the next concrete step.

### Current limits {#packaging-limits}

- Payload FAT has no kernel.macho yet \(needs XNU build\)
- startup.nsh removed from FDF \(file not found in PACKAGES\_PATH\)

### Next action {#packaging-next_action}

- Build XNU kernel.macho for arm64
- Create payload FAT with kernel.macho + .adt + unixnu.toml

### Evidence {#packaging-evidence}

- `host`: [boot.img 64MB, AVB signed, hash verified on device](https://github.com/lu4nn3ry/hawaii-unixnu/blob/c3500b9d37cd9050a26aded38fb8e0aefa374651/scripts/pack_unixnu_boot.py)
  Command: <code>sha256sum</code>. Revision: `a214152000000000000000000000000000000000`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- No UART on device
- Framebuffer stage markers: cyan \(SEC asm\), magenta \(SEC C\)
- BringupDxe resets to Android at EndOfDxe

### Configuration {#diagnostics-configuration}

- No UART on hawaii; framebuffer stage markers are the primary diagnostic
- uboot\_log is circular with sixteen 256 KiB slots; rank by marker richness
- Known markers: cyan SEC assembly, magenta SEC C, UpdateRegionMap BDS

### Procedure {#diagnostics-procedure}

- 1. Capture the uboot\_log after each one-try cycle
- 2. Classify key setup, metadata, AVB, DTB, SEC and BDS with the validated rules
- 3. Require UNIXNU and DARWINBOOT markers before touching kernel or userland

### Development findings {#diagnostics-findings}

- See AGENTS.md for full technical details.

### Completion criteria {#diagnostics-completion}

- See next\_action for the next concrete step.

### Current limits {#diagnostics-limits}

- No UART access - framebuffer is the only diagnostic
- ramoops not yet readable \(device does not reach EndOfDxe to reset\)

### Next action {#diagnostics-next_action}

- Fix PEI/DXE hang so BringupDxe fires and device resets to Android
- Read ramoops from /sys/fs/pstore/ after reset

### Evidence {#diagnostics-evidence}

- `device`: [Cyan and magenta stage markers confirmed on hardware; device hangs after magenta \(PEI/DXE stage\)](https://github.com/lu4nn3ry/hawaii-unixnu/blob/c3500b9d37cd9050a26aded38fb8e0aefa374651/BOOT_DEBUG_LOG.md)
  Command: <code>screen observation</code>. Revision: `a214152000000000000000000000000000000000`.

</div>
