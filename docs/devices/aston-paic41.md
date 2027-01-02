# OnePlus Ace 3 \(PJE110\) / OnePlus 12R - Snapdragon 8 Gen 2, Adreno 740, 12 GiB \(PAIC41\)

[PAIC41/UniXNU-aston](https://github.com/PAIC41/UniXNU-aston)

<div v-pre>

OnePlus Ace 3 \(PJE110\) / OnePlus 12R \(aston, SM8550, Adreno 740, 12 GiB\). Device skeleton created from the live device tree of a rooted PJE110 on ColorOS 17.0.1.200. First Linux-arm64e iPadOS 27.0.1 \(24A446\) v0 build \(FD, kernel, payload, boot.img\) completed on WSL2. Dual-system GPT split done with 64 GiB unixnu partition \(sda15\), Android userdata now 154.086 GiB; UniXNU UFS driver, Data seed and Synaptics/WCN6855 drivers are still missing.

Source record: [porting.toml](https://github.com/PAIC41/UniXNU-aston/blob/1470e8fc6207ea7dd11e46240be0e6047c3de99f/porting.toml), `1470e8fc6207ea7dd11e46240be0e6047c3de99f`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `planned` |
| [Firmware and boot](#firmware) | `planned` |
| [CPU and interrupts](#cpu) | `planned` |
| [Memory and DMA](#memory) | `planned` |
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

`planned`

Components: `SoftwareAES`, `AppleKeyStoreState`.

### Hardware and dependencies {#configuration-inputs}

- SoC SM8550 \(kalama\), model 'Kalama MTP,aston', board-id 0x10008, msm-id 0x207/0x218; target ipados-27.0.1-24A446; dual-system GPT \(2026-12-29\): Android userdata /dev/block/sda14 4096B LBA 4162284..44555007 \(154.086 GiB\), UniXNU unixnu /dev/block/sda15 LBA 44555008..61332223 \(64 GiB\); unlocked bootloader \(cmdline verifiedbootstate=orange\).

### Configuration {#configuration-configuration}

- \[arch\] page\_size = 16384; feeds.toml pins UniXNU-sm8550-common e595ea04228e89752c1081a75bdcdbc513c473d9; defconfig aston\_ipados27\_defconfig; board DTS dts/aston.dts.

### Procedure {#configuration-procedure}

- Pulled /sys/firmware/fdt and /sys/firmware/devicetree/base from the device \(root\), decompiled to phone.dts, copied values into board.toml / dts.

### Development findings {#configuration-findings}

- Live DT is enough for memory map, panel name, touch and Wi-Fi nodes. Device reports verifiedbootstate=orange in /proc/cmdline while getprop shows locked/green \(root hiding\), so fastboot boot is expected to work.
- v0/v1 built on WSL2 Linux: iPadOS 27.0.1 \(24A446\), arm64e / xnu-12377.121.6, 16K CPU + 4K GPU pages; artifacts in artifacts/first-version/ \(v0\) and artifacts/v1-storage/ \(v1 source-storage kernel\). Linux/arm64e workarounds: upstream clang ptrauth 3-arg, v-form SHA crypto macros, ArmCpu weak hook NULLs, profile-runtime stubs, unixnu\_kernel\_stack\_shift symbol, -mcpu=apple-a14, snapshot instead of LTO fileset reference, payload.runtime disabled, prelink regression gate disabled \(479 missing / 2356 stubbed sites in v0/v1\). v1 adds a local Mach-O objcopy helper \(scripts/linux/macho-objcopy.py\) because Ubuntu llvm-objcopy lacks Mach-O --remove-section/--globalize-symbol; build-sheng-source-storage.py patched for Linux host args, weak diag skip and objcopy.
- Dual-system partition completed under Skyward Recovery \(not TWRP\): patched scripts/dual\_sys copy in tools/dual\_sys-skyward, F2FS 57170191 -&gt; 40392463 blocks online shrink, GPT primary/backup rewritten and verified, Android 17 boots with /data 154G \(107G free\).
- master: .github/workflows/package.yml synced with macos-build \(same-owner uefi-aston checkout, pinned UniXNU/UniXNU 8d507ac, CFG\_DIR aston\_ipados27, \[payload.runtime\]/Data mount for the macOS branch, userdata root image artifact\).

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component and dependency has a record; status shows the intended overrides and patch order.

### Current limits {#configuration-limits}

- Firmware archive URL/SHA-256 and firmware preflight/extract scripts are not filled yet; board.example is false but \[firmware.image\] is intentionally absent.

### Next action {#configuration-next_action}

- Proceed to macOS/GitHub Actions full runtime build \(OS/SystemOS root image, Data seed data.dbr, trust cache, GPU addon\) for unixnu; then flash unixnu and fastboot boot artifacts/v1-storage/boot.img on the unlocked PJE110.

### Evidence {#configuration-evidence}

Collect evidence using the next action.

## Firmware and boot {#firmware}

`planned`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Mu-Silicium / uefi-sheng Platforms/OnePlus/astonPkg \(aston.dsc, aston.fdf\), Resources/Configs/aston.toml \(uefi\_fd base 0xA7100000 size 0x300000, header v4\), Resources/DTBs/aston.dtb. DEVICE\_MODEL=0 selects OnePlus Ace 3 SMBIOS \(PJE110, board 23801\).

### Configuration {#firmware-configuration}

- board.toml \[firmware\] config/dsc/fd/packages/defines; \[bootimg\] dtb = build/aston/aston.dtb.

### Procedure {#firmware-procedure}

- Fork uefi-sheng to uefi-aston and add the UniXNU modules to aston.dsc/aston.fdf \(UniXNU.inf, UniXNUDxe.inf, UniXNURamDiskDxe.inf, DarwinBoot.inf, DiskIoDxe, Fat, HobLib, FdtLib\), then ./unixnu build firmware --uefi ../uefi-aston.

### Development findings {#firmware-findings}

- Upstream astonPkg did not include the UniXNU modules \(shengPkg does\); uefi-aston commit 5d5d257 adds UniXNU.inf, UniXNUDxe.inf, UniXNURamDiskDxe.inf, DarwinBoot.inf to aston.dsc/DXE.inc/aston.fdf plus UniXNULib/FdtLib/HobLib, and comments out the missing aston/AcpiTables.inf.
- SILICIUM\_UEFI.fd \(3,145,728 bytes, SHA-256 e87e77bd4245b530a9ab48d663df643cb9b18f71901d4eeb9aca4e92091fa395\) built on WSL2 Ubuntu 24.04 with EDK2 CLANGPDB \(Ubuntu clang/lld 18.1.3, CLANG\_BIN=/usr/lib/llvm-18/bin\); Binaries/aston and Mu submodules initialized under uefi-aston.
- dts/aston.dts is compiled to build/aston/aston.dtb by device:scripts/build-aston-dtb.py during firmware preflight \(single contiguous low-2GiB ADT memory range\).

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU via DarwinBoot, publishes the framebuffer, and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- No firmware preflight/extract scripts yet; the ColorOS 17 full package at G:/1shuaji/ace3 17/images can be used as the vendor source.

### Next action {#firmware-next_action}

- Keep Binaries/aston in the uefi-aston submodules and pass the built FD into bootimg; add firmware log exporter/QR capture for stage-1 debugging on device.

### Evidence {#firmware-evidence}

Collect evidence using the next action.

## CPU and interrupts {#cpu}

`planned`

Components: `ArmDTPlatform`, `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- SM8550: 3x A510 + 2x A715 + 2x A710 + 1x X3, GICv3 at 0x17100000, timebase 19.2 MHz, PSCI smc.

### Configuration {#cpu-configuration}

- dts/aston.dts CPU cluster types; sm8550.dtsi from SoC repo.

### Procedure {#cpu-procedure}

- Follow CPU stage in the porting guide.

### Development findings {#cpu-findings}

- No hardware observation recorded yet.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- Not yet verified on hardware.

### Next action {#cpu-next_action}

- Verify with sheng's ArmCpu stack on hardware.

### Evidence {#cpu-evidence}

Collect evidence using the next action.

## Memory and DMA {#memory}

`planned`

Components: `ArmSmmu4K`.

### Hardware and dependencies {#memory-inputs}

- 12 GiB SKU memory ranges from live DT; reserved splash 0xb8000000+0x2b00000.

### Configuration {#memory-configuration}

- \[arch\] page\_size = 16384, CONFIG\_XNU\_ARM64\_16K\_PAGES=y; multi-range memory node in dts/aston.dts.

### Procedure {#memory-procedure}

- Compare live DT reserved-memory with the ranges DarwinBoot lists at boot.

### Development findings {#memory-findings}

- Memory node uses 7 ranges after bootloader hole removal; needs verification against UniXNU's ArmDTPlatform expectations.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for, 16 KiB CPU + 4 KiB GPU SMMU hybrid translation operates cleanly.

### Current limits {#memory-limits}

- Not yet verified on hardware.

### Next action {#memory-next_action}

- Validate memory ranges once the kernel boots.

### Evidence {#memory-evidence}

Collect evidence using the next action.

## Storage and root {#storage}

`planned`

Components: `ShengUfs`, `VirtioMmioBlock`, `VerifiedRoot`, `RamBlock`.

### Hardware and dependencies {#storage-inputs}

- UFS host 0x1d84000 / PHY 0x1d80000 \(SM8550\); Android userdata = /dev/block/sda14, 4096-byte LBAs 4162284..44555007 \(154.086 GiB\); UniXNU unixnu = /dev/block/sda15, 4096-byte LBAs 44555008..61332223 \(64 GiB, 68,719,476,736 bytes\).

### Configuration {#storage-configuration}

- board.toml \[userdata\] first\_lba/last\_lba/lba\_bytes; &amp;ufs/&amp;ufsphy enabled in dts.

### Procedure {#storage-procedure}

- Reuse ShengUfs from sheng after the basic boot works.

### Development findings {#storage-findings}

- Dual-system partition created 2026-12-29 with UniXNU scripts/dual\_sys under Skyward Recovery: GPT index 15 unixnu \(64 GiB\), GPT primary/backup verified, F2FS shrunk from 57170191 to 40392463 blocks \(partition limit 40392724\), Android boots with /data 154G \(47G used, 107G free\).
- v1 kernel \(2026-12-29\) enables source storage: ShengUfs \(vendored under drivers/ShengUfs with RootLayout GPT partition name changed userdata -&gt; unixnu, dependencies VirtioMmioBlock/VerifiedRoot, RamBlock component\), libShengSourceStorage.a force-loaded via CONFIG\_XNU\_EXTRA\_LD\_ARCHIVES, root policy headers copied from sheng 24A446 policies into device scripts/policies, source-storage-runtime.patch calls native\_source\_storage\_start\(\) after vfsinit. v1 artifacts in artifacts/v1-storage/: boot.img 31,293,440 bytes sha256 969f59cf85aee69fedd3a97cd87610963adbd5f14fec75acfc94e5a24d33708d, kernel.macho sha256 2c95220b3415d22f912e76fa97b11abf9009c38299c9feb5418572c52cef767a, root-policies.bin present. CONFIG\_XNU\_OWNER\_DATA\_MOUNT=n \(no Data seed on Linux\), so Data volume mount and userland are not enabled yet; hardware UFS reads/root mount still untested, unixnu partition still empty.

### Completion criteria {#storage-completion}

- Host register, clock, link and SMMU facts match the board inventory; reads/GPT/known blocks are correct; root mounts.

### Current limits {#storage-limits}

- Not yet verified on hardware.

### Next action {#storage-next_action}

- Flash a root image built on macOS/GitHub Actions \(OS/SystemOS APFS windows + SHNGROOT manifest\) to /dev/block/by-name/unixnu and test v1 boot.img via fastboot boot; capture UFS/SourceStorage/BootLog output on hardware; then produce Data seed \(data.dbr\), trust cache and GPU addon on macOS and re-enable CONFIG\_XNU\_OWNER\_DATA\_MOUNT.

### Evidence {#storage-evidence}

Collect evidence using the next action.

## Display {#display}

`planned`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- Panel qcom,mdss\_dsi\_panel\_AA551\_P\_3\_A0004\_dsc\_cmd \(command mode, DSC\), 1264x2780 from aston.dsc framebuffer PCD; UEFI GOP framebuffer handoff.

### Configuration {#display-configuration}

- GopFramebuffer component; dpu-scanout=2 boot args; panel init sequence must be extracted from the vendor dtbo/boot.img.

### Procedure {#display-procedure}

- Follow display stage; first bring up software rendering, then DPU 9.0 scanout.

### Development findings {#display-findings}

- Live DT panel node dsi\_panel\_AA551\_P\_3\_A0004\_dsc\_cmd is a stub \(only qcom,dsi-display-active\); the init sequence is in the vendor kernel driver techpack/display/msm/dsi \(OnePlus PJE110 source\) or the stock DisplayDxe XML data in Device-Binaries/aston.
- UEFI path can keep the stock vendor display chain \(USE\_CUSTOM\_DISPLAY\_DRIVER=1 in aston.dsc\) with Binaries/aston.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- Not yet verified on hardware.

### Next action {#display-next_action}

- Import Binaries/aston \(DisplayDxe + panel XML\) or port the AA551 panel init from the vendor kernel source.

### Evidence {#display-evidence}

Collect evidence using the next action.

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- Synaptics S3910 \(synaptics-s3910, synaptics\_tcm\) on SPI 0xa90000, irq GPIO 25 \(0x19\), enable2v8 GPIO 10 \(0x0a\), firmware\_name AA551, tx/rx 16x36.

### Configuration {#input-configuration}

- Needs a new Synaptics TCM touch component; ShengNovatekTouch is Novatek-only.

### Procedure {#input-procedure}

- Port a Synaptics TCM SPI driver \(or adapt existing work\) and wire it in board.toml + DTS.

### Development findings {#input-findings}

- No Synaptics component exists in UniXNU components.toml as of 2026-12-29.
- Touch is on QUPv3 SPI 0xa90000 with irq GPIO 25 / reset GPIO 10; sheng's ShengNovatekTouch uses a different controller and bus wiring.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive.

### Current limits {#input-limits}

- Blocked on a touch driver.

### Next action {#input-next_action}

- Write/port the Synaptics S3910 touch component.

### Evidence {#input-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`planned`

Components: `Adreno740`, `NativeMetal`, `AdrenoPM4`, `AdrenoFirmware`, `Sm8550Platform`.

### Hardware and dependencies {#gpu-inputs}

- Adreno 740, GMU gen70200, a740\_zap, a740\_sqe.fw, gmu\_gen70200.bin present in vendor firmware.

### Configuration {#gpu-configuration}

- \[payload.runtime\] gpu\_backend = native; Adreno740 + NativeMetal; 4 KiB GPU SMMU.

### Procedure {#gpu-procedure}

- Reuse sheng's Adreno740/NativeMetal stack; copy GPU firmware from the phone/package.

### Development findings {#gpu-findings}

- Same SoC/GPU as sheng, so this is the least risky subsystem.

### Completion criteria {#gpu-completion}

- GPU submissions complete over 4 KiB SMMU mappings, a known image renders, NativeMetal presents it.

### Current limits {#gpu-limits}

- Not yet verified on hardware.

### Next action {#gpu-next_action}

- Stage a740\_zap / gmu\_gen70200.bin / a740\_sqe.fw via proprietary-files.txt.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Wi-Fi/BT: qcom,cnss-qca-converged + qca6490 \(WCN6855 family, fw wlan/qca\_cld/qca6490, 'kiwi'\), PCIe1, wlan-en GPIO 80, bt-en GPIO 81.

### Configuration {#network-configuration}

- Needs a WCN6855/QCA6490 Wi-Fi component; Ath12kWifi targets WCN7850 only.

### Procedure {#network-procedure}

- Bring up Wi-Fi/BT after display/touch/GPU.

### Development findings {#network-findings}

- Chip is WCN6855/QCA6490 \(cnss-qca-converged, fw wlan/qca\_cld/qca6490, 'kiwi'\), not WCN7850; sheng's Ath12kWifi/QcaBluetooth cannot be reused directly.
- Linux ath11k has WCN6855 support, so a port of that driver \(or of UniXNU's QcaBluetooth pattern\) is the likely path.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained traffic pass.

### Current limits {#network-limits}

- Blocked on a WCN6855 driver component.

### Next action {#network-next_action}

- Evaluate Linux ath11k WCN6855 or existing community work for reuse.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

Components: `NativeIOA2Audio`.

### Hardware and dependencies {#audio-inputs}

- ADSP firmware in vendor package \(dsp.img / adsp.mdt etc.\); audio codec TBD \(speaker amp / wcd\).

### Configuration {#audio-configuration}

- NativeIOA2Audio component; ADSP routing TBD.

### Procedure {#audio-procedure}

- Follow audio stage; bring up after core boot.

### Development findings {#audio-findings}

- No hardware observation recorded yet.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture.

### Current limits {#audio-limits}

- Not yet verified on hardware.

### Next action {#audio-next_action}

- Identify speaker amp / codec from the vendor DT \(cirrus/wcd nodes\).

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- SM8550 PMIC \(PMK8550 + PM8550 family\), SPMI arbiter v7; battery, thermal, buttons TBD.

### Configuration {#power-configuration}

- Power policy TBD.

### Procedure {#power-procedure}

- Follow power stage.

### Development findings {#power-findings}

- No hardware observation recorded yet.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations.

### Current limits {#power-limits}

- Not yet verified on hardware.

### Next action {#power-next_action}

- Inventory PMIC nodes from phone.dts.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`planned`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- UniXNU partition unixnu 64 GiB \(sda15\); Android userdata 154.086 GiB \(sda14\); payload volume ASTONESP 176 MiB; boot image header v4, uefi-chunks ramdisk.

### Configuration {#packaging-configuration}

- \[package\], \[payload\], \[payload.runtime\], \[bootimg\] in board.toml.

### Procedure {#packaging-procedure}

- scripts/package.sh --dry-run --os 27 --page-size 16k --gpu-backend native

### Development findings {#packaging-findings}

- v1 artifacts built 2026-12-29 20:21 \(artifacts/v1-storage/\): boot.img 31,293,440 bytes, payload.img 184,549,376 bytes, kernel.macho 95,305,728 bytes, root-policies.bin 1,216 bytes; CONFIG\_XNU\_OWNER\_DATA\_MOUNT=n, payload.runtime disabled; hardware\_tested=false.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, boot image matches the bootloader format.

### Current limits {#packaging-limits}

- Not yet verified on hardware.

### Next action {#packaging-next_action}

- Build the full runtime payload on a macOS runner \(GitHub Actions\) now that v1 source storage links: init-data/Data seed, trust cache, GPU addon; then flash unixnu and fastboot boot artifacts/v1-storage/boot.img.

### Evidence {#packaging-evidence}

Collect evidence using the next action.

## Diagnostics {#diagnostics}

`planned`

### Hardware and dependencies {#diagnostics-inputs}

- UART14 at 0xac0000 \(cmdline stdout-path qup\_uart@a9c000\); UEFI firmware log exporter + QR capture.

### Configuration {#diagnostics-configuration}

- Enable Advanced Logger / AdvancedLogDxe in the UEFI fork.

### Procedure {#diagnostics-procedure}

- Capture firmware log before kernel handoff.

### Development findings {#diagnostics-findings}

- No hardware observation recorded yet.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command and an accessible result.

### Current limits {#diagnostics-limits}

- Not yet verified on hardware.

### Next action {#diagnostics-next_action}

- Continue with the UniXNU porting guide for this stage.

### Evidence {#diagnostics-evidence}

Collect evidence using the next action.

</div>
