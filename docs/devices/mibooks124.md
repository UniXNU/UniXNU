# Xiaomi Book S 12.4 \(Snapdragon 8cx Gen 2 / SC8180XP, ARMv8.2-A\) native ARM64 UEFI USB-only macOS 27.3 bring-up

[GKMQS/UniXNU-mibooks124](https://github.com/GKMQS/UniXNU-mibooks124)

<div v-pre>

Xiaomi Book S 12.4 \(Snapdragon 8cx Gen 2 / SC8180XP, ARMv8.2-A, stock ARM64 UEFI\) USB-only single-OS macOS 27.3 bring-up repository.

Source record: [porting.toml](https://github.com/GKMQS/UniXNU-mibooks124/blob/b15d3b24183355c106bce0f4e57b8d565da8f055/porting.toml), `b15d3b24183355c106bce0f4e57b8d565da8f055`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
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

`implemented`

Components: `SoftwareAES`, `AppleKeyStoreState`.

### Hardware and dependencies {#configuration-inputs}

- Qualcomm SC8180XP \(Snapdragon 8cx Gen 2, ARMv8.2-A without hardware PAC, 8 GiB LPDDR4X\).
- Target OS profile macos-27.3-26C5035r \(Mac17,11 identity, chip\_id = 6050\) with 4 KiB CPU page tables.
- Hardware baseline extracted from bigsaltyfishes/linux-mibooks12.4 \(sc8180x-xiaomi-book-12.4.dts &amp; sc8180x.dtsi\).

### Configuration {#configuration-configuration}

- board.toml \(schema\_version = 2\) targets macos-27.3-26C5035r with \[arch\] page\_size = 4096 and configs/mibooks124\_macos\_4k\_defconfig.
- kernel\_args enable -v, vc-text=1, timebase-hz=24000000, timebase-user=1, -no\_slto\_panic, aks=1, aks-sls=3, aks-data-identity=2, acm\_fastsim=1.

### Procedure {#configuration-procedure}

- Run ./unixnu defconfig mibooks124\_macos\_4k\_defconfig -D ../UniXNU-mibooks124 --os macos-27 in Linux/macOS/WSL2.
- Run ./unixnu fetch --os macos-27, ./unixnu status --json --os macos-27, and ./unixnu tree --os macos-27.

### Development findings {#configuration-findings}

- SC8180X lacks ARMv8.3 hardware PAC, LRCPC2, FJCVTZS, FRINTTS, and SHA512 \(per poipu device-verified record\); 4 KiB pages and offline arm64e-to-arm64 lowering / EL0 emulation are required for macOS 27.3.
- Upstream UniXNU has no shared UniXNU-sc8180x-common repo yet; SC8180X nodes are staged in dts/mibooks124.dts.
- Set \[payload.runtime\] gpu\_addon = false for M1/M2 early boot because SC8180X uses Adreno 680 \(NativeMetal-A680 in M4\), not Adreno 740; updated .github/workflows/package.yml accordingly.
- Switched CI framework to poipu's device-verified SC8180X fork lhf1a/UniXNU \(dd88a442a79e53af0d7c37a8d3e757ba637365fa\) and lhf1a/NativeMetal-A680 \(6096ca901bd31a13b0809d507dd0636273c97fc8\), using 00-zzz-boot-progress-no-pmgr.patch to remove the SM8550 XNU\_SHENG\_PMGR hunk.
- Added CONFIG\_XNU\_OWNER\_DATA\_VOLUME\_UUID placeholder in configs/mibooks124\_macos\_4k\_defconfig for runtime.bind\_seed\(\).
- Aligned configs/mibooks124\_macos\_4k\_defconfig and board.toml \[kernel\] archives with poipu's SC8180X corecrypto/pthread/owner-root link recipe and Stage M0/M1/M2 libMibooks124Glue.a weak stubs.
- Enabled CONFIG\_XNU\_SOURCE\_STORAGE=y required by CONFIG\_XNU\_OWNER\_ROOT\_AUDIT=y in build-xnu-4k-baseline.sh.

### Completion criteria {#configuration-completion}

- unixnu defconfig, fetch, status --json, and porting-record check pass cleanly.
- SC8180X ARMv8.2-A PAC-lowering and SMP patch series are integrated and verified.

### Current limits {#configuration-limits}

- Host validation of ./unixnu CLI requires Python 3 + Linux/macOS/WSL2 \(macOS 27.3 full build requires macOS + Xcode or GitHub Actions macos-26 runner\).

### Next action {#configuration-next_action}

- Install Python 3 / WSL2 or run GitHub Actions CI to validate ./unixnu status --json and porting-record.py check.

### Evidence {#configuration-evidence}

- `source`: [Format 2 board configuration targeting macos-27.3-26C5035r with local soc\_source sc8180x and 4 KiB page size.](https://github.com/GKMQS/UniXNU-mibooks124/blob/b15d3b24183355c106bce0f4e57b8d565da8f055/board.toml)

## Firmware and boot {#firmware}

`planned`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Stock Xiaomi Book S 12.4 ARM64 UEFI firmware \(Secure Boot disabled; do not flash stock BIOS/UEFI\).
- USB FAT32 ESP hosting EFI/BOOT/BOOTAA64.EFI and EFI/UniXNU/ \(DarwinBoot + QR/FAT log exporter\).
- Stock firmware blobs from drivers.7z and real-device C:\\Windows\\System32\\DriverStore.

### Configuration {#firmware-configuration}

- payload.loader = payload for direct stock UEFI ESP loading without Mu-Silicium UEFI replacement.
- payload.adt.owned\_memory\_excluded\_ranges = 128 to preserve SC8180X TZ/PIL/MPSS/ADSP/CDSP/GOP carveouts.

### Procedure {#firmware-procedure}

- In M1 before wiping Windows: capture acpidump and back up diff firmware from DriverStore to USB.
- Disable Secure Boot in UEFI setup, boot USB FAT32 ESP, verify UniXNU menu and QR/FAT log export.

### Development findings {#firmware-findings}

- Populated 11 core Qualcomm firmware SHA-256 hashes in proprietary-files.txt from SunsetMkt/xiaomi-book-s-12-4-drivers-china \(qcdxkmsuc8180.mbn, qcvss8180.mbn, qcadsp8180.mbn, qccdsp8180.mbn, qcmpss8180\_nm.mbn, qcslpi8180.mbn, qcwdsp8180.mbn, wlanmdsp.mbn, bdwlan.bin, crbtfw21.tlv, crnv21.bin\).

### Completion criteria {#firmware-completion}

- Stock UEFI boots UniXNU menu from USB, exports QR or FAT logs, and hands off GOP + ADT cleanly to XNU.

### Current limits {#firmware-limits}

- Real-device acpidump and DriverStore diff verification are pending physical access to Xiaomi Book S 12.4.

### Next action {#firmware-next_action}

- Capture real-device acpidump and verify DriverStore diff before wiping Windows \(M1\).

### Evidence {#firmware-evidence}

Collect evidence using the next action.

## CPU and interrupts {#cpu}

`planned`

Components: `ArmDTPlatform`, `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- 8-core SC8180X Kryo 495 \(4x E-core 0x0..0x300 + 4x P-core 0x400..0x700\), PSCI SMC.
- GICv3 GICD 0x17a00000 \(0x10000\), GICR 0x17a60000 \(0x100000, stride 0x20000\).
- ARMv8 generic timer at 19.2 MHz \(scaled via timebase-hz=24000000, timebase-user=1\).

### Configuration {#cpu-configuration}

- dts/mibooks124.dts defines all 8 Kryo cores, PSCI SMC, GICv3 \(unixnu,adt-name = intc\), and armv8-timer.

### Procedure {#cpu-procedure}

- Verify single-core boot first \(M2\), then enable SMP with SC8180X MPIDR masking and secondary EL2-to-EL1 drop patches.

### Development findings {#cpu-findings}

- Register addresses verified against bigsaltyfishes/linux-mibooks12.4 sc8180x.dtsi.
- Added poipu's 00-zzz-boot-progress-no-pmgr.patch under soc/sc8180x/patches/xnu/ to build without SM8550 XNU\_SHENG\_PMGR.

### Completion criteria {#cpu-completion}

- All 8 CPU cores online with GICv3 interrupts, IPIs, and stable 24 MHz scaled Mach timebase.

### Current limits {#cpu-limits}

- SC8180X ARMv8.2-A ISA emulation / PAC-lowering patches not yet imported.

### Next action {#cpu-next_action}

- Verify live CurrentEL and MADT/GTDT tables from M1 acpidump and import SC8180X SMP/ISA patches.

### Evidence {#cpu-evidence}

Collect evidence using the next action.

## Memory and DMA {#memory}

`planned`

Components: `ArmSmmu4K`.

### Hardware and dependencies {#memory-inputs}

- 8 GiB LPDDR4X DRAM starting at 0x80000000.
- Reserved carveouts from linux-mibooks12.4: GOP 0x80600000, RMTFS 0x85500000/0x85d00000, CAMERA 0x8b700000, WLAN 0x8bc00000, MPSS 0x8d800000, ADSP 0x90800000, CDSP 0x92400000, SPSS 0x92c00000, GPU 0x94000000, QSM 0x9a500000.
- MMU-500 apps\_smmu at 0x15000000 \(0x100000\) and adreno\_smmu at 0x02ca0000 \(0x10000\).

### Configuration {#memory-configuration}

- 4 KiB XNU page tables with 128 excluded memory slots and ArmSmmu4K.

### Procedure {#memory-procedure}

- Cross-check UEFI GetMemoryMap\(\) against dts/mibooks124.dts reserved-memory in M1/M2.

### Development findings {#memory-findings}

- All 10 reserved-memory regions extracted from linux-mibooks12.4 Windows Memory Map notes.

### Completion criteria {#memory-completion}

- All firmware carveouts excluded from XNU DRAM ownership; zero SMMU faults during storage/USB/GPU DMA.

### Current limits {#memory-limits}

- Exact live UEFI memory map pending M1 dump.

### Next action {#memory-next_action}

- Compare M1 UEFI memory map with dts/mibooks124.dts and adjust reserved-memory spans if needed.

### Evidence {#memory-evidence}

Collect evidence using the next action.

## Storage and root {#storage}

`planned`

Components: `RamBlock`, `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- Internal storage \(PCIe2/PCIe3 detected in linux-mibooks12.4 DTS; verify exact internal SSD/UFS controller in M1\).
- Target single-OS GPT layout: 1-2 GB FAT32 ESP + remaining APFS macOS root/Data volume.

### Configuration {#storage-configuration}

- RamBlock and VerifiedRoot selected for M1/M2 USB boot; internal storage + USB xHCI enabled in M3.

### Procedure {#storage-procedure}

- Boot from USB in M1/M2; after storage driver bring-up in M3, wipe Windows and flash GPT ESP + APFS root/Data.

### Development findings {#storage-findings}

- linux-mibooks12.4 enables pcie2 \(2-lane, PERST GPIO 102, WAKE GPIO 104, CLKREQ GPIO 176\) and notes pcie3.
- board.toml \[kernel\] archives include RamBlock alongside CONFIG\_XNU\_SOURCE\_STORAGE=y for M0/M1/M2 builds.

### Completion criteria {#storage-completion}

- Cold-boots macOS 27.3 directly from internal storage without USB drive attached.

### Current limits {#storage-limits}

- Exact internal storage controller and SMMU stream IDs pending M1 acpidump.

### Next action {#storage-next_action}

- Confirm internal storage controller \(NVMe vs UFS\) and USB xHCI topology from M1 acpidump.

### Evidence {#storage-evidence}

Collect evidence using the next action.

## Display {#display}

`planned`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- CSOT PNC357DB1-4 MIPI DSI0 panel \(1600x2560 portrait native, 4 lanes, no eDP; reset GPIO 190\).
- UEFI GOP framebuffer at 0x80600000 size 0x02400000 \(1600x2560, stride 6400, a8r8g8b8\).
- PMIC WLED backlight \(pmc8180c\_wled, 2 strings, 1920 kHz\).

### Configuration {#display-configuration}

- GopFramebuffer with -v and vc-text=1 for early M2 kernel console output.

### Procedure {#display-procedure}

- Verify live GOP framebuffer geometry and kernel text output on screen in M2.

### Development findings {#display-findings}

- Panel is native portrait 1600x2560 over DSI0 \(edp\_phy disabled\); check rotation/stride in M2.

### Completion criteria {#display-completion}

- Clean kernel console and macOS desktop scanout with working backlight control.

### Current limits {#display-limits}

- Direct DPU scanout and PMIC WLED backlight control deferred to M4.

### Next action {#display-next_action}

- Verify live UEFI GOP base/stride in M1/M2 boot log.

### Evidence {#display-evidence}

Collect evidence using the next action.

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- I2C1 HID touchscreen at 0x4f \(hid-over-i2c, descr 0x1, IRQ GPIO 122, reset GPIO 54\).
- Hall lid switch on GPIO 121; magnetic keyboard cover / external USB HID.

### Configuration {#input-configuration}

- Planned for M4 after USB xHCI and I2C1 HID bring-up.

### Procedure {#input-procedure}

- Bring up USB HID first in M3, then I2C1 touchscreen and magnetic keyboard cover in M4.

### Development findings {#input-findings}

- Touchscreen is standard hid-over-i2c on QUPv3 I2C1 \(0x4f\).

### Completion criteria {#input-completion}

- Magnetic keyboard cover, touchscreen, and USB HID work in macOS desktop.

### Current limits {#input-limits}

- Deferred to M3/M4.

### Next action {#input-next_action}

- Verify keyboard cover bus \(USB vs I2C/UART\) from M1 Windows Device Manager / acpidump.

### Evidence {#input-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Adreno 680 GPU \(SC8180X, adreno\_smmu at 0x02ca0000\) with ZAP shader qcdxkmsuc8180.mbn.

### Configuration {#gpu-configuration}

- Disabled during M1/M2; planned for M4 using SC8180X Adreno 680 / NativeMetal-A680 path.

### Procedure {#gpu-procedure}

- Enable adreno\_smmu and stage ZAP shader after M3 internal storage boot is stable.

### Development findings {#gpu-findings}

- poipu demonstrates device-verified NativeMetal-A680 acceleration on SC8180X.

### Completion criteria {#gpu-completion}

- Hardware-accelerated Metal desktop presentation on Adreno 680.

### Current limits {#gpu-limits}

- Deferred to M4.

### Next action {#gpu-next_action}

- Stage qcdxkmsuc8180.mbn hash from drivers.7z.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Onboard Qualcomm WCN3990 SNOC Wi-Fi \(wlan\_mem 0x8bc00000\) and WCN3998 Bluetooth on UART13 \(3.2 Mbps\).

### Configuration {#network-configuration}

- Planned for M4 \(same WCN3990/WCN3998 chipset family as poipu\).

### Procedure {#network-procedure}

- Adapt SNOC WCN3990 Wi-Fi and UART13 WCN3998 BT after M3.

### Development findings {#network-findings}

- Matches poipu onboard WCN3990 Wi-Fi + WCN3998 Bluetooth stack.

### Completion criteria {#network-completion}

- Wi-Fi association and Bluetooth discovery working on macOS 27.3.

### Current limits {#network-limits}

- Deferred to M4.

### Next action {#network-next_action}

- Collect WLAN/BT firmware files from drivers.7z and DriverStore.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- ADSP remoteproc \(qcadsp8180.mbn\) and onboard audio codec \(to be confirmed in M1 acpidump\).

### Configuration {#audio-configuration}

- Deferred to M4.

### Procedure {#audio-procedure}

- Identify audio codec and ADSP topology from M1 acpidump.

### Development findings {#audio-findings}

- Core ADSP firmware \(qcadsp8180.mbn\) and WDSP firmware \(qcwdsp8180.mbn\) hashes have been extracted from drivers.7z.

### Completion criteria {#audio-completion}

- Built-in speaker output working on macOS 27.3.

### Current limits {#audio-limits}

- Deferred to M4.

### Next action {#audio-next_action}

- Inspect audio devices in M1 Windows Device Manager / acpidump.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- PMC8180 / PMC8180C RPMh regulators, PMIC GLINK dual USB-C connectors, Wingtech TXRA9530 charger on I2C7 \(0x3b\).

### Configuration {#power-configuration}

- sleep-disabled=1 set during M1-M3 bring-up.

### Procedure {#power-procedure}

- Verify battery telemetry and thermal sensors in M4.

### Development findings {#power-findings}

- linux-mibooks12.4 identifies dual USB-C with Pericom PI3USB102 SBU muxes and I2C7 charger txra9530@3b.

### Completion criteria {#power-completion}

- Accurate battery readout, USB-C PD charging, and thermal management.

### Current limits {#power-limits}

- Deferred to M4.

### Next action {#power-next_action}

- Verify battery/PMIC ACPI nodes in M1 acpidump.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`planned`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- macOS 27.3 \(26C5035r\) IPSW, Xcode macOS SDK, Data seed, and USB FAT32 ESP layout.

### Configuration {#packaging-configuration}

- Single-OS internal GPT layout \(1-2 GB FAT32 ESP + APFS macOS\) staged via USB maintenance environment.

### Procedure {#packaging-procedure}

- Build UEFI/DarwinBoot + kernel + payload on macOS / GitHub Actions macos-26 runner, copy to FAT32 USB.

### Development findings {#packaging-findings}

- macOS 27.3 kernel build and hdiutil-based Data seed/skip-setup require macOS + Xcode \(local Mac or GitHub Actions macos-26 runner\).
- Marked scripts/package.sh and scripts/wsl-m0-check.sh executable \(+x\) for POSIX runners.
- Stock ARM64 UEFI skips Mu-Silicium firmware/boot.img: .github/workflows/package.yml runs unixnu build kernel payload directly.
- Added scripts/m1-backup-windows.ps1 for pre-wipe ACPI, DriverStore firmware SHA-256, PnP, and UEFI boot-entry backup.
- Added package/Mibooks124PlatformGlue.c and scripts/build-mibooks124-glue.py to supply weak Stage M0/M1/M2 link stubs.

### Completion criteria {#packaging-completion}

- Reproducible FAT32 USB debug bundle and internal-disk deployment image.

### Current limits {#packaging-limits}

- macOS 27.3 kernel/payload build requires macOS + Xcode \(local Mac or GitHub Actions macos-26\).

### Next action {#packaging-next_action}

- Set up GitHub Actions workflow or macOS/WSL2 host to run ./unixnu status --json and first M1/M2 build.

### Evidence {#packaging-evidence}

Collect evidence using the next action.

## Diagnostics {#diagnostics}

`planned`

### Hardware and dependencies {#diagnostics-inputs}

- USB-only workflow \(no UART cable, no iPXE\): UEFI QR log exporter + FAT32 persistent log + GopFramebuffer -v vc-text=1.

### Configuration {#diagnostics-configuration}

- Verbose framebuffer console enabled by default for photo/QR-based debugging.

### Procedure {#diagnostics-procedure}

- Verify UEFI QR/FAT log export in M1 and framebuffer kernel log in M2.

### Development findings {#diagnostics-findings}

- No UART header or iPXE dependency planned; rely on UEFI QR/FAT log exporter and GopFramebuffer verbose output.
- board.toml keeps -v vc-text=1 verbose console enabled while disabling Adreno740 gpu\_addon for M1/M2 bring-up.
- board.toml \[kernel\] archives now build corecrypto, libpthread, owner-root helpers, and libMibooks124Glue.a.

### Completion criteria {#diagnostics-completion}

- Every boot failure produces a readable QR code, FAT log file, or framebuffer panic trace.

### Current limits {#diagnostics-limits}

- Pending M1 real-device test.

### Next action {#diagnostics-next_action}

- Integrate UniXNU firmware log exporter when building the first M1 USB ESP bundle.

### Evidence {#diagnostics-evidence}

Collect evidence using the next action.

</div>
