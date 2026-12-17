# Motorola Moto E32 \(XT2227-1\), Unisoc UMS9230 / Tiger T606

[lu4nn3ry/hawaii-unixnu](https://github.com/lu4nn3ry/hawaii-unixnu)

<div v-pre>

Motorola Moto E32 \(XT2227-1\), Unisoc UMS9230/T606. UEFI firmware builds and boots to SEC \(cyan/magenta stage markers confirmed on hardware\). DXE/PEI hang after SEC C code. No XNU kernel boot yet.

源记录: [porting.toml](https://github.com/lu4nn3ry/hawaii-unixnu/blob/c3500b9d37cd9050a26aded38fb8e0aefa374651/porting.toml), `c3500b9d37cd9050a26aded38fb8e0aefa374651`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `implemented` |
| [固件与启动](#firmware) | `device-verified` |
| [CPU 与中断](#cpu) | `implemented` |
| [内存与 DMA](#memory) | `implemented` |
| [存储与根卷](#storage) | `planned` |
| [显示](#display) | `planned` |
| [输入](#input) | `planned` |
| [GPU](#gpu) | `planned` |
| [网络](#network) | `planned` |
| [音频](#audio) | `planned` |
| [电源](#power) | `planned` |
| [kernel](#kernel) | `implemented` |
| [镜像组装](#packaging) | `implemented` |
| [诊断](#diagnostics) | `device-verified` |

## 配置 {#configuration}

`implemented`

组件: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### 硬件与依赖 {#configuration-inputs}

- Vendor partition dumps \(boot\_b, uboot\_b\), motorola-moto-e32-root repo
- board.toml: schema\_version 2, soc=UMS9230, os\_profile=ipados-17.7.11-21H461

### 配置 {#configuration-configuration}

- board.soc = UMS9230
- board.os\_profile = ipados-17.7.11-21H461
- config\_fragments = arch common + soc:configs/ums9230.config

### 操作步骤 {#configuration-procedure}

- 1. ./unixnu defconfig hawaii\_defconfig -D .
- 2. ./unixnu fetch
- 3. ./unixnu status --json

### 开发经验 {#configuration-findings}

- See AGENTS.md for full technical details.

### 完成条件 {#configuration-completion}

- See next\_action for the next concrete step.

### 当前范围 {#configuration-limits}

- SoC source selected locally through local.toml until soc/UniXNU-ums9230-common is published

### 下一步 {#configuration-next_action}

- Publish soc/UniXNU-ums9230-common, pin its commit, re-run defconfig/status

### 证据 {#configuration-evidence}

- `host`: [defconfig resolves 5 components](https://github.com/lu4nn3ry/hawaii-unixnu/blob/c3500b9d37cd9050a26aded38fb8e0aefa374651/board.toml)
  Command: <code>./unixnu defconfig</code>. Revision: `a214152000000000000000000000000000000000`.

## 固件与启动 {#firmware}

`device-verified`

组件: `DarwinBoot`.

### 硬件与依赖 {#firmware-inputs}

- FD\_BASE=0x80800000, FD\_SIZE=0x400000 from vendor uboot\_b header
- BootShim ARM64 Image with ARMd magic at 0x38, .ltorg before \_Payload
- UEFI FD: SEC+PEI+DXE with PlatformSecLib \(cyan/magenta stage markers\), MemoryMapLib, SerialPortLib \(RGB565\), BringupDxe

### 配置 {#firmware-configuration}

- Toolchain: CLANGDWARF \(not CLANGPDB\)
- Dependencies: mu\_basecore + mu\_plus + mu\_oem\_sample
- kernel\_compression = none \(raw ARM64 Image\)
- AVB SHA256\_RSA4096 rollback index 2

### 操作步骤 {#firmware-procedure}

- 1. Build: ./unixnu build firmware --uefi uefi-hawaii
- 2. Assemble: python3 scripts/assemble\_bootshim\_fd.py
- 3. Pack: python3 scripts/pack\_unixnu\_boot.py
- 4. Sign: python3 scripts/avb\_sign.py
- 5. Flash: dd to boot\_a via root, fastboot set\_active a

### 开发经验 {#firmware-findings}

- See AGENTS.md for full technical details.

### 完成条件 {#firmware-completion}

- See next\_action for the next concrete step.

### 当前范围 {#firmware-limits}

- DXE/PEI hangs after SEC C code \(magenta\) - no EndOfDxe reached
- No UART on device - framebuffer stage markers are the only diagnostic
- Framebuffer half-painted suggests stride/resolution mismatch with DPU scanout

### 下一步 {#firmware-next_action}

- Fix PEI/DXE hang: check MemoryInitPeiLib against MemoryMapLib, check ArmGicDxe GIC base, check TimerDxe PPI numbers

### 证据 {#firmware-evidence}

- `device`: [cyan \(SEC asm\) then magenta \(SEC C\) confirmed on hardware; device hangs after magenta, does not reset](https://github.com/lu4nn3ry/hawaii-unixnu/blob/c3500b9d37cd9050a26aded38fb8e0aefa374651/BOOT_DEBUG_LOG.md)
  Command: <code>fastboot set_active a + reboot</code>. Revision: `a214152000000000000000000000000000000000`.

## CPU 与中断 {#cpu}

`implemented`

组件: `ArmDTPlatform`, `ArmCpu`.

### 硬件与依赖 {#cpu-inputs}

- Vendor DTS: 6x Cortex-A55 + 2x Cortex-A75, PSCI, GICv3 0x10000000/0x10040000, timer PPI 13/14/11/10

### 配置 {#cpu-configuration}

- PcdCoreCount=8
- PcdClusterCount=2
- PcdGicDistributorBase=0x10000000
- PcdGicRedistributorsBase=0x10040000
- Timer PPIs: 13/14/11/10

### 操作步骤 {#cpu-procedure}

- 1. Read vendor DTS ums9230.dtsi for CPU topology, GICv3 and timer PPIs
- 2. Set ArmDTPlatform and ArmCpu PCDs in the hawaii platform config
- 3. Run ./unixnu status -D . and ./unixnu tree -D . to confirm components resolve
- 4. Device gate: DXE must load ArmGicDxe without a hang before claiming completion

### 开发经验 {#cpu-findings}

- See AGENTS.md for full technical details.

### 完成条件 {#cpu-completion}

- See next\_action for the next concrete step.

### 当前范围 {#cpu-limits}

- ArmGicDxe may hang if GIC base is wrong - not yet verified in DXE

### 下一步 {#cpu-next_action}

- Verify GIC base in DXE by checking if ArmGicDxe loads without fault

### 证据 {#cpu-evidence}

- `host`: [CPU and GIC nodes match vendor DTS](https://github.com/lu4nn3ry/hawaii-unixnu/blob/c3500b9d37cd9050a26aded38fb8e0aefa374651/dts/hawaii.dts)
  Command: <code>./unixnu status</code>. Revision: `a214152000000000000000000000000000000000`.

## 内存与 DMA {#memory}

`implemented`

### 硬件与依赖 {#memory-inputs}

- System RAM: 0x80000000-0x17fffefff \(4 GiB\)
- Framebuffer: 0x9e000000 \(logobuffer\)
- Ramoops: 0xfff80000 \(0x40000\)

### 配置 {#memory-configuration}

- UEFI Stack: 0x80480000 \(2 MB\)
- SEC Heap: 0x80680000 \(1 MB\)
- MMU PT: 0x80780000 \(0x40000\)
- UEFI FD: 0x80800000 \(4 MB\)
- DXE Heap: 0x80C00000 \(19.9 MB\)
- VarStore: 0x81FD0000 \(0x20000\)
- FDT: 0x82000000 \(1 MB\)

### 操作步骤 {#memory-procedure}

- 1. Map RAM from /proc/iomem: 0x80000000-0x853effff and 0x85400000-0x17fffefff
- 2. Reserve stack, SEC heap, MMU PT, FD 0x80800000+0x400000, DXE heap, VarStore and FDT
- 3. Build SEC and PEI with MemoryMapLib and MemoryInitPeiLib
- 4. Validate on device by cyan and magenta framebuffer markers and no overlap fault

### 开发经验 {#memory-findings}

- See AGENTS.md for full technical details.

### 完成条件 {#memory-completion}

- See next\_action for the next concrete step.

### 当前范围 {#memory-limits}

- Initrd window size may not match actual ramdisk load address
- Vendor reserved regions \(audio, DSP, modem\) may overlap DXE heap

### 下一步 {#memory-next_action}

- Verify MemoryMapLib against /proc/iomem after fixing PEI hang
- Check if MemoryInitPeiLib rejects overlapping regions

### 证据 {#memory-evidence}

- `host`: [Memory map compiles and links into SEC](https://github.com/lu4nn3ry/hawaii-unixnu/blob/c3500b9d37cd9050a26aded38fb8e0aefa374651/uefi-hawaii/Platforms/Unisoc/hawaiiPkg/Library/MemoryMapLib/MemoryMapLib.c)
  Command: <code>./unixnu build firmware</code>. Revision: `a214152000000000000000000000000000000000`.

## 存储与根卷 {#storage}

`planned`

组件: `SdhciBlock`.

### 硬件与依赖 {#storage-inputs}

- SDHCI at 0x201a0000 \(not 0x71400000 as in UMS512\)
- UFS at 0x20200000
- Reference: woshimaniubi8/unixnu-eebbk-a2\_x2-ums512 drivers/SdhciBlock

### 配置 {#storage-configuration}

- UFS controller at 0x20200000 is the stock Android storage path
- SDHCI reference base 0x201a0000 from the UMS512 sibling is not yet wired into XNU
- Root volume planned on UFS; no eMMC path on hawaii

### 操作步骤 {#storage-procedure}

- 1. Read /proc/iomem and the vendor DTB for UFS and SDHCI nodes
- 2. Port SdhciBlock from the UMS512 reference with the hawaii base address
- 3. Verify register reads in DXE before enabling XNU storage

### 开发经验 {#storage-findings}

- See AGENTS.md for full technical details.

### 完成条件 {#storage-completion}

- See next\_action for the next concrete step.

### 当前范围 {#storage-limits}

- SDHCI register map not verified on hardware
- UFS vs eMMC path not confirmed

### 下一步 {#storage-next_action}

- Verify SDHCI register map matches UMS512
- Test storage driver on hardware after DXE is working

### 证据 {#storage-evidence}

按下一步操作收集证据。

## 显示 {#display}

`planned`

### 硬件与依赖 {#display-inputs}

- DPU at 0x31000000, DSI at 0x31100000
- Panel: 1600x720, RGB565, framebuffer at 0x9e000000
- Bootargs: lcd\_name=lcd\_nt36525c\_boe\_mipi\_fhd, lcd\_size=1600x720

### 配置 {#display-configuration}

- PcdFrameBufferWidth=1600
- PcdFrameBufferHeight=720
- PcdFrameBufferColorDepth=16 \(RGB565\)

### 操作步骤 {#display-procedure}

- 1. Confirm framebuffer at 0x9e000000 from the PlatformSecLib paint
- 2. Read DPU/DSI bases and panel timing from the vendor DTB
- 3. Compare the painted area with 1600x720 RGB565 to derive the real stride
- 4. Implement GOP only after the UEFI BDS menu is reached

### 开发经验 {#display-findings}

- See AGENTS.md for full technical details.

### 完成条件 {#display-completion}

- See next\_action for the next concrete step.

### 当前范围 {#display-limits}

- SimpleFbDxe assumes cboot leaves DPU scanning out 0x9e000000
- Framebuffer half-painted suggests stride mismatch - DPU may scan at different resolution
- No DPU/DSI init driver - panel may not be initialized

### 下一步 {#display-next_action}

- Verify framebuffer stride by checking DPU registers at 0x31000000
- Write DPU/DSI GOP driver if SimpleFbDxe does not work

### 证据 {#display-evidence}

- `device`: [Cyan paint covered top half of screen, bottom half shows Motorola logo - DPU is scanning 0x9e000000 but stride/resolution differs from 1600x720](https://github.com/lu4nn3ry/hawaii-unixnu/blob/c3500b9d37cd9050a26aded38fb8e0aefa374651/BOOT_DEBUG_LOG.md)
  Command: <code>screen observation</code>. Revision: `a214152000000000000000000000000000000000`.

## 输入 {#input}

`planned`

### 硬件与依赖 {#input-inputs}

- GPIO keys: power \(gpio 73\), volumedown \(gpio 122\), volumeup \(gpio 73\)
- Touch controller not identified \(cit\_tp=0x00 in bootargs\)
- I2C3: aw9610x, ucp1301, vl53l0

### 配置 {#input-configuration}

- Power key gpio 73 and volume-down gpio 122 to be re-confirmed from vendor DTS
- I2C3 peripherals aw9610x, ucp1301 and vl53l0
- Touch controller unresolved: cit\_tp=0x00 in bootargs

### 操作步骤 {#input-procedure}

- 1. Dump GPIO and IIC nodes from the vendor DTS
- 2. Identify the touch chip from kernel driver compatible strings
- 3. Port GPIO keys first, then touch

### 开发经验 {#input-findings}

- See AGENTS.md for full technical details.

### 完成条件 {#input-completion}

- See next\_action for the next concrete step.

### 当前范围 {#input-limits}

- No UniXNU touch driver for Goodix gt9xx or Unisoc touch
- Touch controller chip not identified

### 下一步 {#input-next_action}

- Identify touch controller from vendor kernel sources
- Implement touch driver

### 证据 {#input-evidence}

按下一步操作收集证据。

## GPU {#gpu}

`planned`

组件: `MaliG57`.

### 硬件与依赖 {#gpu-inputs}

- GPU at 0x23100000 \(sprd,mali-natt\), GIC\_SPI 60 x3 \(JOB/MMU/GPU\)
- Mali-G57 Valhall, r28p0-01eac0 DDK
- DVFS: 150-3300 MHz

### 配置 {#gpu-configuration}

- GPU base 0x23100000, sprd,mali-natt
- Mali-G57 Valhall with DDK r28p0-01eac0
- GIC SPI 60 for JOB/MMU/GPU and DVFS 150-3300 MHz

### 操作步骤 {#gpu-procedure}

- 1. Confirm GPU\_ID from the vendor kbase driver
- 2. Extract DDK r28p0 patches 0014-0017 from the vendor kernel repo
- 3. Replace the skeleton NativeMaliG57 with the ported kbase bindings

### 开发经验 {#gpu-findings}

- See AGENTS.md for full technical details.

### 完成条件 {#gpu-completion}

- See next\_action for the next concrete step.

### 当前范围 {#gpu-limits}

- GPU\_ID not confirmed from vendor DTB
- NativeMaliG57.cpp is skeleton, not functional

### 下一步 {#gpu-next_action}

- Extract Mali kbase DDK r28p0 from CreitinGameplays patches 0014-0017
- Confirm GPU\_ID from vendor kernel
- Complete driver implementation

### 证据 {#gpu-evidence}

按下一步操作收集证据。

## 网络 {#network}

`planned`

组件: `WcnWifi`.

### 硬件与依赖 {#network-inputs}

- WCN: sprd,ums9230-wcn, SDIO-based combo Wi-Fi/BT
- Reference: linux/drivers/net/wireless/unisoc/ \(SC23xx\)

### 配置 {#network-configuration}

- WCN combo SDIO Wi-Fi and BT, sprd,ums9230-wcn
- Firmware extraction from vendor partitions is pending
- No UniXNU Wi-Fi driver exists yet

### 操作步骤 {#network-procedure}

- 1. Locate wcnmodem.bin and SDIO firmware in the vendor firmware paths
- 2. Port Linux unisoc SC23xx initialization to XNU
- 3. Defer until UEFI and DarwinBoot boot are stable

### 开发经验 {#network-findings}

- See AGENTS.md for full technical details.

### 完成条件 {#network-completion}

- See next\_action for the next concrete step.

### 当前范围 {#network-limits}

- No open-source UniXNU Wi-Fi driver for Unisoc WCN
- Firmware not extracted from vendor partitions

### 下一步 {#network-next_action}

- Extract wcnmodem.bin and firmware from vendor partitions
- Implement Wi-Fi driver based on Linux unisoc reference

### 证据 {#network-evidence}

按下一步操作收集证据。

## 音频 {#audio}

`planned`

### 硬件与依赖 {#audio-inputs}

- Codec: sprd,vbc-v4-codec-sc2730
- I2S: sprd,i2s-null-codec
- Audio DSP: audio-mem@94100000, audiodsp-mem@89000000

### 配置 {#audio-configuration}

- Codec sprd,vbc-v4-codec-sc2730
- I2S sprd,i2s-null-codec
- DSP regions audio-mem@94100000 and audiodsp-mem@89000000

### 操作步骤 {#audio-procedure}

- 1. Inventory DSP firmware blobs from vendor partitions
- 2. Map I2S and DMA nodes from the vendor DTS
- 3. Implement audio after storage and display

### 开发经验 {#audio-findings}

- See AGENTS.md for full technical details.

### 完成条件 {#audio-completion}

- See next\_action for the next concrete step.

### 当前范围 {#audio-limits}

- No audio driver implemented
- DSP firmware not extracted

### 下一步 {#audio-next_action}

- Inventory audio DSP firmware from vendor partitions
- Implement audio driver

### 证据 {#audio-evidence}

按下一步操作收集证据。

## 电源 {#power}

`planned`

### 硬件与依赖 {#power-inputs}

- PMIC: SC2730 \(sprd,sc2731-regulator, sprd,sc2730-regulator\)
- 32 regulators: vddcpu, vddgpu, vddcore, vddmem, etc.
- PMIC SPI at 0x64200000

### 配置 {#power-configuration}

- PMIC SC2730 with SPI base 0x64200000
- 32 regulators including vddcpu, vddgpu, vddcore and vddmem
- Regulator map sourced from sprd,sc2730.dtsi

### 操作步骤 {#power-procedure}

- 1. Parse regulator nodes from the vendor DTS
- 2. Implement SC2730 SPI access in UEFI and XNU
- 3. Register regulators before CPU and GPU DVFS

### 开发经验 {#power-findings}

- See AGENTS.md for full technical details.

### 完成条件 {#power-completion}

- See next\_action for the next concrete step.

### 当前范围 {#power-limits}

- No power driver implemented
- Regulator mapping not verified on hardware

### 下一步 {#power-next_action}

- Implement SC2730 PMIC driver via SPI
- Register regulators with XNU power management

### 证据 {#power-evidence}

按下一步操作收集证据。

## kernel {#kernel}

`implemented`

组件: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`.

### 硬件与依赖 {#kernel-inputs}

- XNU xnu-10063.141.1 \(d8b80295118ef25ac3a784134bcf95cd8e88109f\)
- Toolchain: clang-24, 28 xnu patches applied
- Prelink ABI patches applied

### 配置 {#kernel-configuration}

- ARCH\_CONFIGS=ARM64
- MACHINE\_CONFIGS=BCM2837
- KERNEL\_CONFIGS=DEVELOPMENT

### 操作步骤 {#kernel-procedure}

- 1. Select the profile: baseline ipados-17.7.11-21H461, target ios-16.7.16-20H392
- 2. Apply the arch, soc and device XNU patch series in order
- 3. Build with clang-24 and cctools ld64-956.6
- 4. Verify kernel.macho sha256 a239a3a2 and the Mach-O arm64 layout
- 5. Device gate: require UNIXNU and DARWINBOOT markers before claiming a boot

### 开发经验 {#kernel-findings}

- See AGENTS.md for full technical details.

### 完成条件 {#kernel-completion}

- See next\_action for the next concrete step.

### 当前范围 {#kernel-limits}

- BCM2837 machine config used \(not UMS9230-specific\)
- Prelink ABI patches applied manually, not in series

### 下一步 {#kernel-next_action}

- Create UMS9230-specific machine config
- Commit prelink ABI patches to patches/xnu/ series

### 证据 {#kernel-evidence}

- `host`: [kernel.macho generated: sha256 a239a3a2, \~51MB, Mach-O arm64](https://github.com/lu4nn3ry/hawaii-unixnu/blob/c3500b9d37cd9050a26aded38fb8e0aefa374651/PORTING.md)
  Command: <code>./unixnu kernel</code>. Revision: `a214152000000000000000000000000000000000`.

## 镜像组装 {#packaging}

`implemented`

组件: `SoftwareAES`, `XnuPrelink`.

### 硬件与依赖 {#packaging-inputs}

- boot\_b header: ANDROID\! v2, pagesize 2048, kernel\_addr 0x8000
- BootShim+UEFI FD as kernel, payload FAT as ramdisk, DTB preserved

### 配置 {#packaging-configuration}

- header\_version=2
- kernel\_compression=none
- AVB SHA256\_RSA4096 rollback index 2

### 操作步骤 {#packaging-procedure}

- 1. Pack BootShim plus FD as kernel and the payload FAT as ramdisk
- 2. Preserve the stock DTB at offset 0x2125800
- 3. Add the AVB footer with SHA256\_RSA4096, rollback index 2 and the stock salt
- 4. Self-test that kernel and ramdisk are byte-identical and the DTB offset is kept
- 5. Write with dd to boot\_a only and verify boot\_b before and after

### 开发经验 {#packaging-findings}

- See AGENTS.md for full technical details.

### 完成条件 {#packaging-completion}

- See next\_action for the next concrete step.

### 当前范围 {#packaging-limits}

- Payload FAT has no kernel.macho yet \(needs XNU build\)
- startup.nsh removed from FDF \(file not found in PACKAGES\_PATH\)

### 下一步 {#packaging-next_action}

- Build XNU kernel.macho for arm64
- Create payload FAT with kernel.macho + .adt + unixnu.toml

### 证据 {#packaging-evidence}

- `host`: [boot.img 64MB, AVB signed, hash verified on device](https://github.com/lu4nn3ry/hawaii-unixnu/blob/c3500b9d37cd9050a26aded38fb8e0aefa374651/scripts/pack_unixnu_boot.py)
  Command: <code>sha256sum</code>. Revision: `a214152000000000000000000000000000000000`.

## 诊断 {#diagnostics}

`device-verified`

### 硬件与依赖 {#diagnostics-inputs}

- No UART on device
- Framebuffer stage markers: cyan \(SEC asm\), magenta \(SEC C\)
- BringupDxe resets to Android at EndOfDxe

### 配置 {#diagnostics-configuration}

- No UART on hawaii; framebuffer stage markers are the primary diagnostic
- uboot\_log is circular with sixteen 256 KiB slots; rank by marker richness
- Known markers: cyan SEC assembly, magenta SEC C, UpdateRegionMap BDS

### 操作步骤 {#diagnostics-procedure}

- 1. Capture the uboot\_log after each one-try cycle
- 2. Classify key setup, metadata, AVB, DTB, SEC and BDS with the validated rules
- 3. Require UNIXNU and DARWINBOOT markers before touching kernel or userland

### 开发经验 {#diagnostics-findings}

- See AGENTS.md for full technical details.

### 完成条件 {#diagnostics-completion}

- See next\_action for the next concrete step.

### 当前范围 {#diagnostics-limits}

- No UART access - framebuffer is the only diagnostic
- ramoops not yet readable \(device does not reach EndOfDxe to reset\)

### 下一步 {#diagnostics-next_action}

- Fix PEI/DXE hang so BringupDxe fires and device resets to Android
- Read ramoops from /sys/fs/pstore/ after reset

### 证据 {#diagnostics-evidence}

- `device`: [Cyan and magenta stage markers confirmed on hardware; device hangs after magenta \(PEI/DXE stage\)](https://github.com/lu4nn3ry/hawaii-unixnu/blob/c3500b9d37cd9050a26aded38fb8e0aefa374651/BOOT_DEBUG_LOG.md)
  Command: <code>screen observation</code>. Revision: `a214152000000000000000000000000000000000`.

</div>
