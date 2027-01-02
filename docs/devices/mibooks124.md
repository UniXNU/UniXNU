# Xiaomi Book S 12.4 \(Snapdragon 8cx Gen 2 / SC8180XP, ARMv8.2-A\) native ARM64 UEFI USB-only macOS 27.3 bring-up

[GKMQS/UniXNU-mibooks124](https://github.com/GKMQS/UniXNU-mibooks124)

<div v-pre>

Xiaomi Book S 12.4 \(Snapdragon 8cx Gen 2 / SC8180XP, ARMv8.2-A, stock ARM64 UEFI\) USB-only single-OS macOS 27.3 bring-up repository.

Source record: [porting.toml](https://github.com/GKMQS/UniXNU-mibooks124/blob/7b3e30fef1f70ba182ee65551f8920c7d0307471/porting.toml), `7b3e30fef1f70ba182ee65551f8920c7d0307471`.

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
- Added LC\_DYLD\_CHAINED\_FIXUPS import inspector on CI failure to diagnose XnuPrelink 'Chained fixup imports are not supported'.
- Added CONFIG\_XNU\_OWNER\_DATA\_VOLUME\_UUID placeholder in configs/mibooks124\_macos\_4k\_defconfig for runtime.bind\_seed\(\).
- Aligned configs/mibooks124\_macos\_4k\_defconfig and board.toml \[kernel\] archives with poipu's SC8180X corecrypto/pthread/owner-root link recipe and Stage M0/M1/M2 libMibooks124Glue.a weak stubs.
- Enabled CONFIG\_XNU\_SOURCE\_STORAGE=y required by CONFIG\_XNU\_OWNER\_ROOT\_AUDIT=y in build-xnu-4k-baseline.sh.
- Set CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY=n for M0/M1/M2 link pass \(avoids missing libNativeLegacyDisplay.late.a\) and expanded Mibooks124PlatformGlue.c weak stubs to match poipu.
- Switched CI kernel target to plain arm64 \(-DSPX\_NO\_HW\_PAC=1\) with poipu XnuPrelink-arm64-raw-fixups.patch, moved soc:patches/xnu/series after os:patches/xnu/series, and removed the temporary LC\_DYLD\_CHAINED\_FIXUPS diagnostic.
- Updated CI Mach-O assertion to verify native XNU kernel is plain arm64 \(cpusubtype=0\); prelinked kernel.macho keeps reference KC subtype until pauth/lower\_kc27\_arm64.py runs.
- Added CI steps to lower prelinked kernel.macho via poipu pauth/ + UniXNU-zeta \(eb489285\), build SC8180X-safe UniXNU.efi and dual-EL DarwinBoot.efi against Mu\_Basecore v2026080000.0.17, and pack usb-esp-macos-4k.img.
- Native XNU cpusubtype=0 assertion passed in run 53278405120; added isolated venv installing capstone for pauth/prove\_kc27\_code.py and lower\_kc27\_arm64.py.
- Run 53279545394 proved chained\_code\_pointer\_roots=52329 and needed Homebrew llvm-mc on PATH in the pauth step only.
- Run 53281384062 succeeded end-to-end \(13m49s\): lowered 261,861 PAC ops \(83/83 fileset entries cpusubtype=0, 2 FIPS HMACs resealed\), built UniXNU.efi and dual-EL DarwinBoot.efi, and packed usb-esp-macos-4k.img.
- Added packed\_data\_ramdisk = true and use\_contiguous\_hint=0 to board.toml after real-device M1/M2 boot testing.
- Updated .github/workflows/package.yml for M3.1: patch-armcpu-vtimer.py \(PPI=19\), BaseTools cache, ADT invariant check, and 3-entry UP/SMP unixnu.toml menu.
- Added M3.2 SC8180XP DWC3 xHCI host bring-up \(package/Mibooks124UsbXhci.cpp, scripts/build-mibooks124-usb.py, scripts/usb-xhci-26C5035r.json\) gated behind usb=1 with smp-usb menu entry.
- Updated .github/workflows/package.yml menu order for portrait 3-row GOP visibility \(smp-usb-nosmmu default, smp-usb, smp fallback\) plus p0/p1 diagnostic entries.
- Updated .github/workflows/package.yml M3.2c menu to focus on Xiaomi Book S 12.4's single physical Type-C port \(usb\_prim 0x0a600000\) with SMMU+pre-reset, no-SMMU+pre-reset, and no-IRQ entries.

### Completion criteria {#configuration-completion}

- unixnu defconfig, fetch, status --json, and porting-record check pass cleanly.
- SC8180X ARMv8.2-A PAC-lowering and SMP patch series are integrated and verified.

### Current limits {#configuration-limits}

- Host validation of ./unixnu CLI requires Python 3 + Linux/macOS/WSL2 \(macOS 27.3 full build requires macOS + Xcode or GitHub Actions macos-26 runner\).

### Next action {#configuration-next_action}

- Install Python 3 / WSL2 or run GitHub Actions CI to validate ./unixnu status --json and porting-record.py check.

### Evidence {#configuration-evidence}

- `source`: [Format 2 board configuration targeting macos-27.3-26C5035r with local soc\_source sc8180x and 4 KiB page size.](https://github.com/GKMQS/UniXNU-mibooks124/blob/7b3e30fef1f70ba182ee65551f8920c7d0307471/board.toml)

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
- Added poipu-derived scripts/build-spx-native-unixnu.py \(no blocking SerialIo, skip ConnectAll in app mode\) and scripts/build-spx-native-darwinboot.py \(512 MiB window, dual EL1/EL2 handoff, EFI\\UniXNU\\spx-boot.log telemetry; updated Entry.S anchors and x16/x17 registers\).
- Real-device M1 backup \(2027-01-02\) confirmed all 11/11 proprietary-files.txt Qualcomm firmware SHA-256 hashes match C:\\Windows\\System32\\DriverStore bit-for-bit; fixed PowerShell 5.1 empty $PSScriptRoot default parameter in scripts/m1-backup-windows.ps1.
- Real-device stock ARM64 UEFI booted UniXNU.efi and DarwinBoot.efi from FAT32 USB cleanly at el=1 \(19.2 MHz\) with zero SerialIo/ConnectAll hang.
- Added scripts/build-mibooks124-usb.py and scripts/usb-xhci-26C5035r.json for plain-arm64 SC8180XP xHCI host bring-up.
- Switched usb-bindings.S function symbols in scripts/build-mibooks124-usb.py to position-independent movz/movk/br x16 stubs after XnuPrelink shifted N\_ABS bl/b targets by +0x4768000.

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
- Staged poipu SC8180X bare-metal plain-arm64 patch series \(01..05, 07-spx-v83-sb, 08-spx-union-fileids, 07-spx-armv82-no-hw-pac, 14-spx-secondary-el2-drop, 15-spx-smp-cache-and-sr-race, 17-spx-smp-tlbi-errata\) and XnuPrelink-arm64-raw-fixups.patch under soc/sc8180x/patches/.
- Deferred 08-spx-union-fileids.patch in series \(requires native\_union\_pack\_top from an older macos-union-one-volume.patch\) until M3 union root mount.
- Trimmed duplicate Layer A/B and 02/03/v83-sb hunks from 07-spx-armv82-no-hw-pac.patch so it applies incrementally on top of lhf1a/UniXNU.
- Fixed MakeInc.def hunk header line count \(-5,+7\) in 07-spx-armv82-no-hw-pac.patch.
- Updated MakeInc.def SFLAGS\_GEN context \(after arm64-bcm2837-16k-option.patch\) and dropped already-applied sleh.c:550 hunk from 07-spx-armv82-no-hw-pac.patch.
- Dropped 8 remaining Layer A/B duplicate sleh.c hunks \(boot\_progress, arm\_vm\_outside\_va, timebase traps, ml\_memory\_probe\) from 07-spx-armv82-no-hw-pac.patch.
- Fixed sleh.c hunk splitter regex in 07-spx-armv82-no-hw-pac.patch \(kept 10 SPX\_NO\_HW\_PAC hunks, dropped 8 full duplicate hunks; all hunk counts validated\).
- 07-spx-armv82-no-hw-pac.patch applied cleanly on CI run 53270356866; trimmed 14-spx-secondary-el2-drop.patch to its 2 incremental start.s hunks \(EL2 drop + Aff1 MPIDR mask\).
- All SC8180X patches applied cleanly on CI run 53270958527 and compiled plain-arm64 XNU except missing osfmk/arm64/spx\_v83\_emu.h; added the 19-line header to 07-spx-armv82-no-hw-pac.patch.
- Real-device spx-boot.log confirmed midr=0x51DF805E \(Kryo 495 Silver\), mpidr=0x81000000, isar0=0x100010211120, isar1=0x100001 \(no PAC/FJCVTZS/LRCPC2/FRINTTS\), mmfr0=0x101122 \(40-bit PA\), pfr0=0x11112222 \(GICv3, no RAS/SVE\), and live EL1 EOR3 software emulation.
- All 8/8 CPU cores initialized in XNU with 16/16 corecrypto FIPS POST tests passing \(69 ms\); Boot \#4 reached Waiting on IOMedia root device with zero panic after adding use\_contiguous\_hint=0 and /chosen/kernel-ctrr-to-be-enabled=0.
- Added scripts/patch-armcpu-vtimer.py \(reads virtual-timer-ppi from DT; SC8180X uses GIC PPI 19 per sc8180x.dtsi\) and AAPL,phandle=&lt;1&gt; on intc in dts/mibooks124.dts for M3.1 8-core SMP bring-up.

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
- Real-device DarwinBoot window-auto probed high DRAM 0x100000000..0x27BA00000 \(win=0x17C000000, usable=0x17A9FC000 / 5.92 GiB, excl=1 range 0x27ba00000..0x27c000000\); pmap\_startup\(\) initialized 1,491,036 pages.
- M3.2b real-device test logged SMMU geometry rejected idr0=4c017a4f; expanded kSmmuSpan from 0xd0000 to SC8180X's full 0x100000 span \(sc8180x.dtsi:3569\).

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
- board.toml now applies soc:patches/xnu/series after os:patches/xnu/series, including 01-source-storage-runtime.patch and 08-spx-union-fileids.patch.
- Real-device M1 Windows backup confirmed internal SSD is NVMe \(SAMSUNG MZVLQ256HBJD-00B00, 256 GB, PCI\\VEN\_144D&amp;DEV\_A809, logical 512 / physical 16384, root complexes PNP0A08\\2 and \\3\), not UFS, and dual Synopsys DWC3 USB 3.0 controllers \(ACPI\\QCOM0497\\0 and \\1\).
- Boot \#4 loaded APFS v3208.60.7 and ASP cleanly and stopped at Waiting on IOMedia UUID 84581E99-85BE-4957-AC53-2947E887B3E4.
- M3.1 real-device test confirmed ArmCpu: GICv3 vtimer PPI=19 stride=0x20000 and live Mach timer timeout progression under smp=1 \(nvram boot-picker-bringup-reason write/sync\).
- Added SC8180XP xHCI host-only AppleUSBXHCI subclass \(usb\_prim 0x0a600000 SPI 133 SID 0x140, usb\_sec 0x0a800000 SPI 138 SID 0x160\) with apps\_smmu coherent Stage-1 identity mapping.
- M3.2 Boot \#1 hit Kernel instruction fetch abort at 0xfffffff00fbbc978 \(+0x4768000 shift on N\_ABS AppleUSBXHCI ctor/dtor\); hot-patched 8 bl/b sites caused immediate white-screen hard reset \~0.5s after Waiting on IOMedia.
- M3.2b real-device verified usb-host1 \(usb\_sec 0x0a800000, sts=0x1\) AppleUSBXHCI::start=1 with GICv3 SPI 138 IRQs \(0-&gt;971-&gt;1942\); Xiaomi Book S 12.4 has a single physical Type-C port wired to usb\_prim \(0x0a600000, sts=0x1019 HCE=1, p1=0xe03 HS hub connected\). Added kSmmuSpan=0x100000, ERSTBA hi-first write64, usb-pre-reset=1, usb-no-irq=1, and usb-trace=1.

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
- Real-device spx-boot.log and initialize\_screen confirmed GOP 0x80600000:1600x2560:row=6400:bpp=32; verbose XNU console renders cleanly.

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
- Real-device M1 PnP dump identified Himax I2C HID touchscreen + stylus as ACPI\\VEN\_HIMX&amp;DEV\_1234&amp;SUBSYS\_CLS08180&amp;REV\_0001.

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
- Real-device M1 PnP dump reports Qualcomm Adreno 685 GPU \(ACPI\\VEN\_QCOM&amp;DEV\_043A&amp;SUBSYS\_CLS08180&amp;REV\_0910\) with matching qcdxkmsuc8180.mbn plus newer qcdx8180-vk package in DriverStore.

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
- Added weak stubs for verified-block, gpu-addon, and UFS-store symbols in Mibooks124PlatformGlue.c.
- Added the 7 ArmCpu weak\_import power/display hook definitions to Mibooks124PlatformGlue.c to complete the XNU final link.
- Added exported unixnu\_kernel\_stack\_shift = 15 for XnuPrelink fileset-26C5035r-symbols.json after full XNU link succeeded.
- Made native\_exit\_trace, native\_ram\_block\_gpu\_addon, and sheng\_sched\_has\_active\_gpu\_render strong definitions in Mibooks124PlatformGlue.c to eliminate the 3 LC\_DYLD\_CHAINED\_FIXUPS imports.
- Updated board.toml patch\_series ordering to apply soc:patches/xnu/series after os:patches/xnu/series for plain-arm64 SC8180XP builds.
- Added native\_source\_storage\_start and sheng\_boot\_watchdog\_policy no-op definitions to Mibooks124PlatformGlue.c to satisfy the final plain-arm64 XNU link \(run 53273256194\).
- Removed duplicate unixnu\_kernel\_stack\_shift from Mibooks124PlatformGlue.c \(now defined by stack.o via 02-spx-virt-darwin26-4k-bringup.patch; zero undefined symbols in run 53274603103\).
- Added scripts/pauth/&\#123;audit\_armv82\_isa,pauth\_lr,prove\_kc27\_code,lower\_kc27\_arm64&\#125;.py from poipu plus UEFI builders to produce lowered plain-arm64 kernel.macho \(cpusubtype=0\) and usb-esp-macos-4k.img.
- Updated board.toml with packed\_data\_ramdisk = true, use\_contiguous\_hint=0, and \[adt.chosen.u32\] kernel-ctrr-to-be-enabled=0 after real-device Boot \#1-\#4 verification \(commit 488a1da\).
- Added M3.1 CI patch-armcpu-vtimer.py step, Mu\_Basecore BaseTools cache, ADT invariant verification \(PackedRAMDisk, CTRR=0, PPI=19, AAPL,phandle=1\), and 3-entry UP/SMP unixnu.toml menu.
- Wired build-mibooks124-usb.py into board.toml \[kernel\] archives and libMibooks124Usb.a into mibooks124\_macos\_4k\_defconfig for M3.2 USB Host bring-up.
- Updated libMibooks124Usb.a \(M3.2b/M3.2c\): PIC movz/movk/br x16 stubs, IOLog breadcrumbs, kSmmuSpan=0x100000, ERSTBA hi-first write64, usb-pre-reset=1, usb-no-irq=1, and usb-trace=1 for single Type-C port usb\_prim \(0x0a600000\).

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
- First green CI run 53264202897 produced arm64e kernel.macho \(142.7 MB\) and payload.img \(256 MB\); transitioning CI to plain arm64 \(subtype=0\) for real SC8180XP boot.
- Real-device Boot \#1 wrote spx-boot.log \(refused el=1 0x8000000000000009, HEAD 0x2d0a9d4000 due to RAMDisk instead of PackedRAMDisk\); Boot \#2 with PackedRAMDisk wrote full handoff telemetry and hit arm\_vm\_init.c:1370 ARM\_PTE\_HINT; Boot \#3 with use\_contiguous\_hint=0 hit machine\_routines.c:3606 missing /chosen/kernel-ctrr-to-be-enabled; Boot \#4 with /chosen/kernel-ctrr-to-be-enabled=0 reached Waiting on IOMedia with zero panic.
- M3.1 confirmed ArmCpu: GICv3 vtimer PPI=19 stride=0x20000; M3.2 adds MIBOOKS-USB console diagnostics \(live HCSPARAMS1, USBCMD, USBSTS, PORTSC, SMMU slot/bank, enumerated VID:PID\).
- Switched Mibooks124UsbXhci.cpp breadcrumbs to IOLog + kprintf with usb-step=N and 300ms stage pacing so live register and SMMU diagnostics appear on the GOP console before any hardware reset.
- Added usb-trace=1 MMIO/IRQ logging and post-reset status output in Mibooks124UsbXhci.cpp to capture the exact trigger on usb\_prim \(0x0a600000\).

### Completion criteria {#diagnostics-completion}

- Every boot failure produces a readable QR code, FAT log file, or framebuffer panic trace.

### Current limits {#diagnostics-limits}

- Pending M1 real-device test.

### Next action {#diagnostics-next_action}

- Integrate UniXNU firmware log exporter when building the first M1 USB ESP bundle.

### Evidence {#diagnostics-evidence}

Collect evidence using the next action.

</div>
