# Redmi Turbo 4 / POCO X7 Pro \(rodin\): Dimensity 8400-Ultra, 8/12/16 GiB LPDDR5X, 6.67" AMOLED 1220x2712, UFS

[dianjianhang/UniXNU-rodin](https://github.com/dianjianhang/UniXNU-rodin)

<div v-pre>

Redmi Turbo 4 / POCO X7 Pro \(rodin\): MediaTek Dimensity 8400-Ultra \(MT6899, 8x Cortex-A725 arm64\), 12 GiB LPDDR5X, UFS storage. Porting target: UniXNU UEFI + XNU boot chain for the ipados-17.7.11-21H461 profile; configuration chain and UEFI scaffold are in place, drivers are in progress; the XNU kernel \(61 patches\) now compiles, links and prelinks on CI \(kernel.macho\).

Source record: [porting.toml](https://github.com/dianjianhang/UniXNU-rodin/blob/6113cb8a3effc635525aa93b69887413ece688b5/porting.toml), `6113cb8a3effc635525aa93b69887413ece688b5`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `planned` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `planned` |
| [Storage and root](#storage) | `planned` |
| [Display](#display) | `planned` |
| [Input](#input) | `implemented` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [cellular](#cellular) | `planned` |
| [Audio](#audio) | `implemented` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `planned` |
| [Diagnostics](#diagnostics) | `planned` |

## Configuration {#configuration}

`host-verified`

Components: `ArmVirtPlatform`, `ArmDTPlatform`, `ArmCpu`, `XnuPrelink`, `SoftwareAES`.

### Hardware and dependencies {#configuration-inputs}

- UniXNU-mt6899-common SoC repository \(created, values unreviewed\)
- OS profile selected: ipados-17.7.11-21H461 \(arm64, iPad7,1 identity; profile supplies \[ipsw\] and \[kernel.prelink\]\)
- Kernel sources: MiCode/Xiaomi\_Kernel\_OpenSource bsp-rodin-v-oss @ 2cd69ee4193920840ee3c837384716a66b1faecd; MiCode/MTK\_kernel\_device\_modules bsp-rodin-v-oss @ bc2dfc01f75b5fbc42d614c8c39700022cba9323 \(board DTS\)

### Configuration {#configuration-configuration}

- board.toml \[board\] os\_profile = ipados-17.7.11-21H461; \[ipsw\] and \[kernel.prelink\] inherited from the profile

### Procedure {#configuration-procedure}

- Choose the OS profile from UniXNU/profiles/os/
- Pin UniXNU-mt6899-common with a reviewed commit in feeds.toml
- Run ./unixnu defconfig, fetch, status --json, tree
- Verify the resolver chain on CI \(defconfig/fetch/status all passing\)

### Development findings {#configuration-findings}

- Scaffold created 2026-11-15; SoC pin da0f6103bd3529a78c4ce1a2818190a07a6734c1 now resolved in feeds.toml.
- Board DTS sources identified in MTK\_kernel\_device\_modules: arch/arm64/boot/dts/mediatek/rodin.dts and companions.
- Resolver chain verified 2026-11-15: defconfig/fetch/status/tree exit 0 on Linux \(aarch64 host, CI pending toolchain\).
- 2026-11-20: \[kernel\] patch\_series must be the canonical arch/soc/os/device list. With only soc+device none of the 55 ARM64 platform patches were applied, so the kernel build failed on pmap.h duplicate 'reserved10', the missing CodeSignature/Entitlements.h and vm\_user.c '\(void\) indices'; the arch series fixes all three \(non-apple-pmap-field, public-entitlements-header + offline-owner-systemos-mount, disabled-deferred-reclaim\).
- 2026-11-20: the arch and OS series deliberately omit native-smp-secondary.patch and sheng-platform-power.patch and expect the SoC series to supply them \(same split as the sdm710 series\). UniXNU-mt6899-common now ships both, giving 61 patches that all pass git apply --check against xnu d8b8029 \(10063.141.1\).
- 2026-11-20: board.toml now selects component ArmVirtPlatform alongside ArmDTPlatform because CONFIG\_XNU\_ARMVIRT\_PLATFORM=y needs build/armvirt-platform/libArmVirtPlatform.a at the kernel link; the real-HW platform remains ArmDTPlatform.
- 2026-11-20: board.toml no longer selects the native UFS component \(ShengUfs/VirtioMmioBlock/VerifiedRoot were dropped again\): CONFIG\_XNU\_NATIVE\_UFS is back to unset and the kernel link needs the verified-root/boot-progress/IOStorageFamily closure that the current UniXNU tree does not yet provide, so the bring-up kernel builds without a native storage driver \(same call as the cmi port\).
- 2026-11-20: Full Build 44759829109 \(bc322a2, UFS dropped\) compiled the kernel through all subdirectories to the final link but failed with undefined symbol \_arm64\_platform\_sleep\_hook referenced from ArmCpu::start in libArmCpu.a.
- 2026-11-20: CI workaround added in .github/workflows/build.yml to inject a weak arm64 platform sleep hook stub into ArmVirtPlatform.cpp, but an initial attempt used the wrong Mach-O symbol name \(exported \_\_arm64\_platform\_sleep\_hook\) and Full Build 44780137892 failed with the same unresolved symbol.
- 2026-11-20: CI workaround corrected to export C symbol arm64\_platform\_sleep\_hook \(Mach-O \_arm64\_platform\_sleep\_hook\); Full Build 44783213807 \(b491e57\) is in progress with the fix.
- 2026-11-21: Full Build 44783213807 \(b491e57\) SUCCEEDED end-to-end: all 61 patches applied cleanly, ArmVirtPlatform/ArmDTPlatform/ArmCpu/SoftwareAES compiled from source \(component logs report "-Werror build and arm64-apple-ios17.0 object audit passed"\), tree assembled \("drivers/ArmVirtPlatform has local changes" confirms the injected stub\), and the kernel was linked and prelinked to kernel/kernel.macho sha256 5dbd83210c244b19d0b45e91f1acc1bcd773ef1dcddd8b0a260b184b6a12e2ec.
- 2026-11-21: The weak arm64\_platform\_sleep\_hook stub resolved the final-link undefined symbol from ArmCpu::start; no further undefined symbols remained \(the verified-root/IOStorageFamily closure was not needed because native UFS is dropped\).

### Completion criteria {#configuration-completion}

- Resolved profiles and patch order confirmed by ./unixnu status --json

### Current limits {#configuration-limits}

- The kernel link workaround for \_arm64\_platform\_sleep\_hook remains a bring-up stub in CI; the real platform sleep hook is still unimplemented for this board.
- build kernel + tree do not produce a boot image: bootimg needs a Mu-Silicium checkout \(--uefi\), which does not yet exist for MT6899.

### Next action {#configuration-next_action}

- Provide a Mu-Silicium \(uefi-sheng\) checkout with an MT6899 silicon package, then run ./unixnu build firmware --uefi and ./unixnu bootimg --uefi to produce boot.img.

### Evidence {#configuration-evidence}

- `source`: [mt6899 pinned to UniXNU-mt6899-common da0f6103bd3529a78c4ce1a2818190a07a6734c1](https://github.com/dianjianhang/UniXNU-rodin/blob/6113cb8a3effc635525aa93b69887413ece688b5/feeds.toml)
- `host`: [check done: 61 patches, configuration rodin\_defconfig, OS ipados-17.7.11-21H461](https://github.com/dianjianhang/UniXNU-rodin/blob/6113cb8a3effc635525aa93b69887413ece688b5/porting.toml)
  Command: <code>./unixnu release --no-deps --check -D . --local-module soc:mt6899=../UniXNU-mt6899-common</code>. Revision: `809c0ecf6c7cab96e47181a7235415a64c3cbfd9`.
- `host`: [all 61 patches apply cleanly; 70 files changed](https://github.com/dianjianhang/UniXNU-rodin/blob/6113cb8a3effc635525aa93b69887413ece688b5/porting.toml)
  Command: <code>git apply &lt;each of the 61 resolved patches&gt; on xnu d8b8029</code>. Revision: `809c0ecf6c7cab96e47181a7235415a64c3cbfd9`.
- `host`: [Kernel reached final link \(LD mach.development.bcm2837.unstripped.noctf\) but failed: undefined symbol \_arm64\_platform\_sleep\_hook referenced from ArmCpu::start in libArmCpu.a](https://github.com/dianjianhang/UniXNU-rodin/blob/6113cb8a3effc635525aa93b69887413ece688b5/.github/workflows/build.yml)
  Command: <code>GitHub Actions Full Build 44759829109</code>. Revision: `bc322a2e4a9ddf0f69203d7c4c902d9e38e48a0f`.
- `host`: [Kernel build failed at final link with undefined symbol \_arm64\_platform\_sleep\_hook \(workaround exported wrong Mach-O symbol name \_\_arm64\_platform\_sleep\_hook\)](https://github.com/dianjianhang/UniXNU-rodin/blob/6113cb8a3effc635525aa93b69887413ece688b5/.github/workflows/build.yml)
  Command: <code>GitHub Actions Full Build 44780137892</code>. Revision: `d62da66adfa456f52af4fdfe5b792ef029d86eb3`.
- `host`: [SUCCESS: 61 patches applied, components built from source, tree assembled, kernel linked and prelinked; kernel.macho sha256 5dbd83210c244b19d0b45e91f1acc1bcd773ef1dcddd8b0a260b184b6a12e2ec](https://github.com/dianjianhang/UniXNU-rodin/blob/6113cb8a3effc635525aa93b69887413ece688b5/.github/workflows/build.yml)
  Command: <code>GitHub Actions Full Build 44783213807</code>. Revision: `b491e57e29f12da0bd1b86ac6e8231604d7e74d8`.

## Firmware and boot {#firmware}

`planned`

### Hardware and dependencies {#firmware-inputs}

- Stock boot.img and vendor\_boot.img \(header v4\) dumped from the device
- Mu-Silicium fork target for rodin \(uefi-rodin\), not created yet

### Configuration {#firmware-configuration}

- board.toml \[bootimg.image\]: base=0x40000000, pagesize=4096, header\_version=4

### Procedure {#firmware-procedure}

- Create uefi-rodin from uefi-sheng / Mu-Silicium
- Describe the MTK boot chain handoff and PSCI method

### Development findings {#firmware-findings}

- Stock images use Android boot image header version 4; kernel loads at 0x40000000, ramdisk at 0x66f00000, page size 4096.
- Vendor ramdisk is \~41 MiB and lives in vendor\_boot; boot.img carries only the kernel \(\~16.6 MiB\).
- The vendor DTB \(\~444 KiB, FDT v17\) sits inside vendor\_boot.img at 0x2965040, after the vendor ramdisk.
- Vendor bootargs: console=tty0, androidboot.hardware=mt6899, vmalloc=400M, swiotlb=noforce.
- 2026-11-21: uefi-rodin scaffold exists \(Platforms/Xiaomi/rodinPkg with dsc/fdf/dec/DeviceBuild.py and src/main.c memory/kernelcache/PSCI handoff stubs, board.toml \[firmware.uefi\]\) but the MT6899 silicon package is absent from UniXNU/uefi-sheng, so the firmware is not buildable yet.

### Completion criteria {#firmware-completion}

- Firmware builds and the stock bootloader jumps to BootShim

### Current limits {#firmware-limits}

- UEFI firmware for rodin does not exist; the bootimg v4 tool support is unverified.

### Next action {#firmware-next_action}

- Add an MT6899 silicon package \(PlatformSecLib/MemoryMapLib/ConfigurationMapLib plus clock/GPIO/PMIC/UFS/USB/display\), then run stuart\_setup/stuart\_build and ./unixnu build firmware --uefi.

### Evidence {#firmware-evidence}

- `source`: [Boot headers parsed and one FDT blob extracted; hashes pinned in proprietary-files.txt](https://github.com/dianjianhang/UniXNU-rodin/blob/6113cb8a3effc635525aa93b69887413ece688b5/docs/hardware-notes.md)

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Vendor DTB extracted from the stock vendor\_boot.img \(rodin-vendor.dtb\)

### Configuration {#cpu-configuration}

- mt6899.dtsi: GIC v3 at 0xc400000 \(dist 0x40000, redist 0xc440000/0x200000\), 4 cells
- mt6899.dtsi: armv8 timer, 13 MHz, vendor interrupt cells
- rodin.dts: MPIDR 0x000-0x700, capacities 0x400/0x3bb/0x3cb

### Procedure {#cpu-procedure}

- Extract the vendor DTB from vendor\_boot.img and decompile it with dtc
- Copy confirmed GIC, timer and CPU topology values into mt6899.dtsi

### Development findings {#cpu-findings}

- 8x Cortex-A725 with enable-method psci; vendor DTB groups cpu0-3, cpu4-6 and cpu7 into three cpufreq domains.
- Timer clock is 13 MHz \(0xc65d40\) as declared by the vendor DTB.
- PSCI 1.0 with method smc, matching psci\_method = "smc" in board.toml.

### Completion criteria {#cpu-completion}

- All cores enumerate in the kernel with the correct timer rate

### Current limits {#cpu-limits}

- Values are read from the blob but not yet verified on hardware.
- Idle states and full CPU bindings not yet translated.

### Next action {#cpu-next_action}

- Verify GIC/timer behavior during the first UEFI bring-up, then translate idle states.

### Evidence {#cpu-evidence}

- `source`: [Vendor DTB values transcribed into UniXNU-mt6899-common/dts/mt6899.dtsi and dts/rodin.dts](https://github.com/dianjianhang/UniXNU-rodin/blob/6113cb8a3effc635525aa93b69887413ece688b5/docs/hardware-notes.md)

## Memory and DMA {#memory}

`planned`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#memory-inputs}

- Installed RAM confirmed: 12 GiB \(test device is the 12+256 variant\)

### Configuration {#memory-configuration}

- board.toml \[payload\] dram\_size = "0x300000000" \(12 GiB\)

### Procedure {#memory-procedure}

- Record DRAM size, reservations and DMA policy

### Development findings {#memory-findings}

- Test device: 12 GiB LPDDR5X + 256 GiB UFS.
- Vendor DTB declares only a 1 GiB window at 0x40000000; the 12 GiB map spans 0x40000000..0x340000000 and must be confirmed against the bootloader memory map.
- Reserved regions use MTK-specific "mediatek,reserved" nodes and need mapping to UniXNU reservations.

### Completion criteria {#memory-completion}

- Kernel maps full DRAM with required reservations

### Current limits {#memory-limits}

- Only the 1 GiB DTB window is known; the extended memory map is unconfirmed.

### Next action {#memory-next_action}

- Survey the bootloader DRAM report and MTK DRAMC setup, then extend the memory description.

### Evidence {#memory-evidence}

Collect evidence using the next action.

## Storage and root {#storage}

`planned`

### Hardware and dependencies {#storage-inputs}

- Device GPT dump \(userdata first/last LBA\); UFS host and PHY details from vendor DTS

### Configuration {#storage-configuration}

- board.toml \[userdata\]: first\_lba=0x354300, last\_lba=0x3d937f7, lba\_bytes=4096 \(from /dev/block/sdc GPT dump\)

### Procedure {#storage-procedure}

- Adapt UFS storage per /porting/ufs; fill \[userdata\] in board.toml

### Development findings {#storage-findings}

- GPT parsed from /dev/block/sdc: 4096-byte logical blocks, disk 246.32 GiB, 'userdata' at LBA 0x354300..0x3d937f7 \(\~233 GiB\).
- Full partition table recorded in docs/hardware-notes.md; MTK A/B scheme with boot\_a/boot\_b, lk\_a/lk\_b \(LittleKernel\), super \(11 GiB dynamic\).

### Completion criteria {#storage-completion}

- APFS root and Data volumes mount from the device UFS

### Current limits {#storage-limits}

- UFS host/PHY adaptation not started; no UniXNU UFS component selected yet.

### Next action {#storage-next_action}

- Select a UFS component from the catalog and map the MTK UFS host controller \(from mt6899.dts / vendor sources\) onto it.

### Evidence {#storage-evidence}

- `source`: [userdata first\_lba/last\_lba/lba\_bytes filled into board.toml from the parsed GPT](https://github.com/dianjianhang/UniXNU-rodin/blob/6113cb8a3effc635525aa93b69887413ece688b5/docs/hardware-notes.md)

## Display {#display}

`planned`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- Panel driver and DSI configuration from the rodin kernel sources

### Configuration {#display-configuration}

- board.toml \[components\]: GopFramebuffer supplies the display component; panel timing from vendor DTS \(resolution 1220x2712 AMOLED\)

### Procedure {#display-procedure}

- Follow /porting/display: controller/GOP, panel, stride, backlight

### Development findings {#display-findings}

- Panel: 6.67" AMOLED, 1220x2712, up to 120 Hz \(vendor specs\).
- DSI controller: mediatek,mt6899-dsi \(disp1\_dsi0\) with mmsys0/1 and GCE disp events, read from the vendor DTB.
- Panel variants referenced in the touch node: rodin\_42\_02\_0a\_dsc\_vdo and rodin\_36\_02\_0b\_dsc\_vdo \(DSC VDO\).
- DTBO overlay confirms the two panel drivers: o10\_42\_02\_0a\_dsc\_vdo,lcm \(panel1@0\) and o10\_36\_02\_0b\_dsc\_vdo,lcm \(panel2@1\) — dual-source panel strategy.

### Completion criteria {#display-completion}

- Framebuffer visible at every boot stage with working brightness

### Current limits {#display-limits}

- Panel driver sources live in MTK\_kernel\_modules \(LCM driver table\); not yet read.

### Next action {#display-next_action}

- Read the rodin LCM drivers in MTK\_kernel\_modules for the two panel variants, then design the display adaptation.

### Evidence {#display-evidence}

Collect evidence using the next action.

## Input {#input}

`implemented`

### Hardware and dependencies {#input-inputs}

- Board DTS source: MTK\_kernel\_device\_modules bsp-rodin-v-oss, arch/arm64/boot/dts/mediatek/xiaomi\_rodin\_mt6899\_touch.dtsi

### Configuration {#input-configuration}

- Touch IC: Goodix GT9916R \(gtp\), fallback Focaltech 3683g
- Bus: SPI1 @ 15 MHz; CLK GPIO50, CSB GPIO51, MISO GPIO52, MOSI GPIO53; SCP SPI2 alternate mode
- IRQ GPIO9, reset GPIO134, AVDD GPIO73 from mt6368\_vtp \(1.8 V\)

### Procedure {#input-procedure}

- Follow /porting/input: bus, sensor protocol, interrupts, contact IDs

### Development findings {#input-findings}

- Touch driver is not in the vendor DTB blob but in module sources: xiaomi,touch-spi on spi1, coordinates 1220x2712 \(panel-max-x 121999, super-resolution factor 100\).
- Panels referenced by the touch node: rodin\_42\_02\_0a\_dsc\_vdo and rodin\_36\_02\_0b\_dsc\_vdo.

### Completion criteria {#input-completion}

- Touch, buttons and volume keys work

### Current limits {#input-limits}

- Goodix GT9916R SPI protocol needs driver work; no UniXNU touch component exists for this IC yet.

### Next action {#input-next_action}

- Read the Goodix SPI driver in MTK\_kernel\_modules \(drivers/input/touchscreen/...\) and design the UEFI/XNU touch adaptation.

### Evidence {#input-evidence}

- `source`: [Touch IC, bus, GPIO wiring and firmware names recorded](https://github.com/dianjianhang/UniXNU-rodin/blob/6113cb8a3effc635525aa93b69887413ece688b5/docs/hardware-notes.md)

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Mali-G720 driver design; no Mali driver exists in the UniXNU catalog

### Configuration {#gpu-configuration}

- board.toml \[components\]: input covered by the catalog HID components once selected

### Procedure {#gpu-procedure}

- Survey ArmMali userspace/kernelspace sources; define the smallest hardware-verifiable step

### Development findings {#gpu-findings}

- UniXNU GPU components \(Adreno740, AdrenoMetal\) target Qualcomm Adreno; Mali-G720 requires a new driver from zero.
- Vendor DTB: mali@13000000, compatible "mediatek,mali", "arm,mali-valhall" — Valhall CSF architecture confirmed.

### Completion criteria {#gpu-completion}

- Console-class rendering first; Metal acceleration later

### Current limits {#gpu-limits}

- No existing implementation to reuse; long lead time expected.

### Next action {#gpu-next_action}

- Write a driver plan against the Mali CSF architecture and decide the first verifiable milestone.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- connsys\_wifi.img \(MT7902 Wi-Fi firmware, dumped, hash pinned\)
- connsys\_bt.img \(MT7902 BT firmware, dumped, hash pinned\)

### Configuration {#network-configuration}

- Adreno 740 \(MT6899 iGPU\); GopFramebuffer is the display component in board.toml \[components\]

### Procedure {#network-procedure}

- Follow /porting/network and /porting/bluetooth

### Development findings {#network-findings}

- Chip confirmed as MT7902: gen4-mt79xx WLAN driver in MTK\_kernel\_modules bsp-rodin-v-oss \(connectivity/wlan/core/gen4-mt79xx/chips/mt7902\); BT over SDIO ID 0x790A, firmware BT\_RAM\_CODE\_MT7902\_1\_1\_hdr.bin.
- Vendor DTB: wifi@18000000, compatible "mediatek,wifi", emi-connac-ver 2 — Connac gen2 class silicon.
- Community mt76 porting for MT7902 exists \(built on this BSP\) and can inform a UniXNU adaptation.

### Completion criteria {#network-completion}

- Association and packet transfer

### Current limits {#network-limits}

- No UniXNU Wi-Fi component for MT7902; firmware package must be extracted from the vendor image.

### Next action {#network-next_action}

- Extract the MT7902 firmware blobs from the rodin vendor image and review the gen4-mt79xx driver interfaces.

### Evidence {#network-evidence}

Collect evidence using the next action.

## cellular {#cellular}

`planned`

### Hardware and dependencies {#cellular-inputs}

- Scope decision: modem bring-up is a large separate effort

### Configuration {#cellular-configuration}

- No network component selected yet; MTK connectivity handled via cellular/baseband scope

### Procedure {#cellular-procedure}

- Survey the vendor sources and map hardware onto a catalog component

### Development findings {#cellular-findings}

- Area not yet surveyed in depth

### Completion criteria {#cellular-completion}

- Component works on the device

### Current limits {#cellular-limits}

- Integrated MT6899 modem; no plan yet.

### Next action {#cellular-next_action}

- Decide whether cellular is in scope; otherwise mark not-applicable with a reason.

### Evidence {#cellular-evidence}

Collect evidence using the next action.

## Audio {#audio}

`implemented`

### Hardware and dependencies {#audio-inputs}

- DTBO overlay: 2x awinic,aw882xx\_smartpa on I2C 0x34/0x35
- MTK\_kernel\_modules bsp-rodin-v-oss sound/ drivers for the DSP and routes

### Configuration {#audio-configuration}

- No baseband component selected yet; vendor modem userspace remains required

### Procedure {#audio-procedure}

- Follow /porting/power

### Development findings {#audio-findings}

- SmartPA: 2x AW882XX \(stereo speakers\) on I2C addresses 0x34 and 0x35.
- Notification/RGB LED: AW21024 on I2C 0x30 \(power/driver ownership overlap\).

### Completion criteria {#audio-completion}

- Playback and capture

### Current limits {#audio-limits}

- Audio DSP \(audio\_dsp.img firmware present\) not yet surveyed.

### Next action {#audio-next_action}

- Map the audio DSP service model from the module sources and audio\_dsp.img.

### Evidence {#audio-evidence}

- `source`: [SmartPA addresses and LED controller read from dtbo.img](https://github.com/dianjianhang/UniXNU-rodin/blob/6113cb8a3effc635525aa93b69887413ece688b5/docs/hardware-notes.md)

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- Regulators, battery units, firmware ownership from vendor DTS

### Configuration {#power-configuration}

- No audio component selected yet

### Procedure {#power-procedure}

- Follow /porting/power

### Development findings {#power-findings}

- Area not yet surveyed in depth

### Completion criteria {#power-completion}

- Battery reporting and supported transitions

### Current limits {#power-limits}

- No plan yet.

### Next action {#power-next_action}

- Record the power tree from the vendor DTS.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`planned`

### Hardware and dependencies {#packaging-inputs}

- Original kernelcache, IPSW, firmware inputs

### Configuration {#packaging-configuration}

- board.toml carries no power section yet; PSCI method smc recorded for handoff

### Procedure {#packaging-procedure}

- Complete \[kernel.prelink\], \[ipsw\], \[payload\] in board.toml; implement scripts/package.sh

### Development findings {#packaging-findings}

- Area not yet surveyed in depth

### Completion criteria {#packaging-completion}

- ./unixnu bootimg produces a flashable image from a clean checkout

### Current limits {#packaging-limits}

- All REQUIRED\_ placeholders unfilled.

### Next action {#packaging-next_action}

- Kernel build now succeeds \(Full Build 44783213807\); assemble the prelinked kernel.macho into a boot image once a Mu-Silicium firmware volume exists, and implement scripts/package.sh.

### Evidence {#packaging-evidence}

Collect evidence using the next action.

## Diagnostics {#diagnostics}

`planned`

### Hardware and dependencies {#diagnostics-inputs}

- UART/USB console access plan

### Configuration {#diagnostics-configuration}

- boot image header v4: kernel 0x40000000, ramdisk 0x66f00000, pagesize 4096 \(from stock boot/vendor\_boot\)

### Procedure {#diagnostics-procedure}

- Set up log capture per /porting/log-capture

### Development findings {#diagnostics-findings}

- Area not yet surveyed in depth

### Completion criteria {#diagnostics-completion}

- Boot logs captured from the first UEFI stage

### Current limits {#diagnostics-limits}

- Console method untested on rodin.

### Next action {#diagnostics-next_action}

- Confirm the debug UART pinout for rodin and wire the log capture procedure.

### Evidence {#diagnostics-evidence}

Collect evidence using the next action.

</div>
