# Xiaomi Pad 6 \(pipa, SM8250-AC\) UniXNU bring-up \(BxiiDN\)

[BxiiDN/UniXNU-pipa](https://github.com/BxiiDN/UniXNU-pipa)

<div v-pre>

Xiaomi Pad 6 \(pipa / SM8250-AC\) porting record for UniXNU iPadOS 17.7.11. The board data comes from the public xVanTuring/UniXNU-pipa and xVanTuring/uefi-pipa ports; this fork's build has not been booted on hardware.

Source record: [porting.toml](https://github.com/BxiiDN/UniXNU-pipa/blob/55fa7da3f9aa1accb43a3959e372b4f641857a1e/porting.toml), `55fa7da3f9aa1accb43a3959e372b4f641857a1e`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `implemented` |
| [Input](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [Network](#network) | `planned` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |
| [Audio](#audio) | `planned` |

## Configuration {#configuration}

`host-verified`

Components: `XnuPrelink`, `DarwinBoot`, `SoftwareAES`, `AppleKeyStoreState`.

### Hardware and dependencies {#configuration-inputs}

- Xiaomi Pad 6 board identity \(SM8250-AC, 16 GB measured unit\), iPadOS 17.7.11 \(21H461 / j120ap\) OS profile, pipa\_defconfig, and device:dts/pipa.dts.

### Configuration {#configuration-configuration}

- board.toml uses schema\_version = 2, name = pipa, kit = pipa, soc = SM8250, soc\_source = sm8250, os\_profile = ipados-17.7.11-21H461, and device:dts/pipa.dts.
- configs/pipa\_defconfig selects ArmDTPlatform, ArmCpu, SoftwareAES, RamBlock, VirtioMmioBlock \(Verified\), VerifiedRoot, ShengUfs, GopFramebuffer, Adreno 650, BootProgress and PMGR.
- The boot image uses the pipa UEFI values: base 0x10000000, kernel\_offset 0x8000, tags\_offset 0x100, pagesize 2048, header\_version 1.

### Procedure {#configuration-procedure}

- Run dtc -I dts -O dtb -i socs/sm8250/dts dts/pipa.dts -o /tmp/pipa.dtb, then python3 scripts/check-pipa.py.

### Development findings {#configuration-findings}

- 2026-11-12 Renamed the CI workflow to xnu-source.yml \(it runs on Ubuntu, not macOS\) and pinned its actions, and package.yml's, by commit SHA.
- 2026-11-11 Replaced the TB-J716F board file, defconfig, DTS, patch names and workflow paths with the pipa equivalents; removed the TB-J716F DTS and backlight sources from the build tree.
- 2026-11-10 Read the pipa DRAM banks, userdata window, boot-image parameters and ADT values from xVanTuring/uefi-pipa \(Resources/Configs/pipa.toml, Resources/DTBs/pipa.dts\) and from Android's /memory on the measured 16 GB unit.

### Completion criteria {#configuration-completion}

- The board identity, source paths, defconfig and patch series resolve, and the fallback DTB compiles.

### Current limits {#configuration-limits}

- Only static and host checks have run; nothing in this fork has been booted on a Xiaomi Pad 6.

### Next action {#configuration-next_action}

- Boot the packaged image and record the first pipa hardware evidence.

### Evidence {#configuration-evidence}

- `host`: [The pipa fallback tree compiles with the shared SM8250 CPU, GICv3, timer and PSCI nodes.](https://github.com/BxiiDN/UniXNU-pipa/blob/55fa7da3f9aa1accb43a3959e372b4f641857a1e/dts/pipa.dts)
  Command: <code>dtc -I dts -O dtb -i socs/sm8250/dts dts/pipa.dts -o /tmp/pipa.dtb</code>. Revision: `421c34bdcaf116bd15b8a895fa81ee483d4d8f31`.
- `host`: [Stages build/pipa/pipa.dtb from uefi-pipa when available \(or compiles dts/pipa.dts\) and writes build/pipa/check.json with hardware\_boot\_demonstrated = false.](https://github.com/BxiiDN/UniXNU-pipa/blob/55fa7da3f9aa1accb43a3959e372b4f641857a1e/scripts/check-pipa.py)
  Command: <code>python3 scripts/check-pipa.py</code>. Revision: `421c34bdcaf116bd15b8a895fa81ee483d4d8f31`.

## Firmware and boot {#firmware}

`implemented`

### Hardware and dependencies {#firmware-inputs}

- Mu-Silicium uefi-pipa platform \(Platforms/Xiaomi/pipaPkg/pipa.dsc, pipa.fdf, Resources/Configs/pipa.toml\) and the pipa UEFI memory map.

### Configuration {#firmware-configuration}

- board.toml \[firmware\] builds Platforms/Xiaomi/pipaPkg/pipa.dsc and expects Build/pipaPkg/&\#123;target&\#125;\_CLANGPDB/FV/SILICIUM\_UEFI.fd.
- check-pipa.py verifies the dsc/fdf/includes, the pipa.toml \[uefi\_fd\] and \[boot\_image\] values, the page alignment and non-overlap of MemoryMapLib descriptors, and the Binaries/pipa inputs.

### Procedure {#firmware-procedure}

- Clone xVanTuring/uefi-pipa branch pipa, then run python3 scripts/check-pipa.py with UNIXNU\_UEFI pointing at it.

### Development findings {#firmware-findings}

- 2026-11-12 check-pipa.py now reports a missing dtc separately instead of blaming a missing or uncompilable dts/pipa.dts.
- 2026-11-10 Replaced the TB-J716F firmware paths with pipaPkg and the pipa memory descriptors \(UEFI FD 0x9fc00000+0x300000, stack 0x9ff90000+0x40000, display reserved 0x9c000000+0x2400000\).

### Completion criteria {#firmware-completion}

- The pipa firmware source builds with UniXNU, the boot memory driver and DarwinBoot added.

### Current limits {#firmware-limits}

- The uefi-pipa checkout and its Binaries submodule are external; the static firmware checks are skipped when the checkout is absent.

### Next action {#firmware-next_action}

- Run check-pipa.py against a full uefi-pipa checkout and build the FD.

### Evidence {#firmware-evidence}

- `host`: [Validates the pipa platform files, the pipa.toml boot-image keys, the UEFI FD/stack descriptors and the Resources/DTBs/pipa.dtb splash region.](https://github.com/BxiiDN/UniXNU-pipa/blob/55fa7da3f9aa1accb43a3959e372b4f641857a1e/scripts/check-pipa.py)
  Command: <code>UNIXNU_UEFI=../uefi-pipa python3 scripts/check-pipa.py</code>. Revision: `421c34bdcaf116bd15b8a895fa81ee483d4d8f31`.

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmCpu`, `ArmDTPlatform`.

### Hardware and dependencies {#cpu-inputs}

- 8-core Kryo 585 topology \(4x Cortex-A55 at MPIDR 0x000..0x300, 4x Cortex-A77 at 0x400..0x700\), GICv3 \(0x17a00000 / 0x17a60000, stride 0x20000\), PSCI SMC and the 19.2 MHz arch timer.

### Configuration {#cpu-configuration}

- socs/sm8250/dts/sm8250.dtsi exports the CPU, GICv3, timer and PSCI nodes; board.toml sets sheng-smp=1, armcpu-self-ipi=1, armcpu-spi-ipi=1, armcpu-diagnostics=1 and pipa-cpufreq=1.

### Procedure {#cpu-procedure}

- Boot with sheng-smp=1 and read the CPU/GIC rows from the ramoops log or the USB CDC-ACM status command.

### Development findings {#cpu-findings}

- 2026-11-10 Kept the shared SM8250 CPU/GIC/timer facts and the pipa cpufreq governor argument \(pipa-cpufreq=1\); the fork's extra governor mode stays dormant.

### Completion criteria {#cpu-completion}

- All 8 cores register with XNU and deliver GICv3 timer/IPI/SPI interrupts.

### Current limits {#cpu-limits}

- The upstream pipa port reports all 8 cores and cpufreq working on hardware; this fork has not reproduced it.

### Next action {#cpu-next_action}

- Verify the secondary-core bring-up and EPSS clock transitions on hardware.

### Evidence {#cpu-evidence}

- `host`: [The tree compiles with 8 CPU nodes and the GICv3 redistributor stride.](https://github.com/BxiiDN/UniXNU-pipa/blob/55fa7da3f9aa1accb43a3959e372b4f641857a1e/socs/sm8250/dts/sm8250.dtsi)
  Command: <code>dtc -I dts -O dtb -i socs/sm8250/dts dts/pipa.dts -o /tmp/pipa.dtb &amp;&amp; fdtget /tmp/pipa.dtb /cpus/cpu@700 compatible</code>. Revision: `421c34bdcaf116bd15b8a895fa81ee483d4d8f31`.

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- Measured 16 GB memory map: 0x80000000+0x37700000, 0xc0000000+0x1c0000000, 0x800000000+0x200000000; owned\_memory\_size 0x170000000; dram\_size 0x980000000.

### Configuration {#memory-configuration}

- dts/pipa.dts declares the three banks; board.toml \[payload\] uses dram\_size 0x980000000 and \[payload.adt\] uses dram\_base 0x80000000, dram\_size 0x980000000 and owned\_memory\_size 0x170000000.
- The boot-log reservation is 0xb0000000+0x400000; BootRamoops maps the first 512 KiB.

### Procedure {#memory-procedure}

- Compare the /memory banks with Android on the target unit before flashing a different DRAM capacity.

### Development findings {#memory-findings}

- 2026-11-12 Annotated the fallback tree with the 8 GB variant \(drop memory@800000000, dram\_size becomes 0x200000000\) and added scripts/check-pipa-board.py, which fails --ddr-gb 8 until the banks are re-measured on the target.
- 2026-11-10 Replaced the 6 GiB TB-J716F span with the measured pipa banks.

### Completion criteria {#memory-completion}

- XNU receives the pipa DRAM range and the Apps/GPU SMMU mappings cover the devices used by the port.

### Current limits {#memory-limits}

- The values describe the measured 16 GB unit; 8 GB units need their own bank list.

### Next action {#memory-next_action}

- Confirm /memory on the actual target unit.

### Evidence {#memory-evidence}

- `source`: [The \[payload\] and \[payload.adt\] DRAM values match the three measured banks \(base 0x80000000, end 0x980000000\).](https://github.com/BxiiDN/UniXNU-pipa/blob/55fa7da3f9aa1accb43a3959e372b4f641857a1e/board.toml)

## Storage and root {#storage}

`implemented`

Components: `ShengUfs`, `RamBlock`, `VerifiedRoot`, `VirtioMmioBlock`.

### Hardware and dependencies {#storage-inputs}

- SM8250 UFS 3.1 host controller at 0x01d84000, Apps SMMU streams 0x0e0 and 0x4e0, and the pipa userdata partition sda34 / LBA 0x293000..0x1d387fa.

### Configuration {#storage-configuration}

- ShengUfs keeps the SM8250/pipa GCC registers and both UFS stream IDs; board.toml \[userdata\] uses the pipa GPT window; pipa\_defconfig enables NativeUfs, the Verified virtio block query, VerifiedRoot and the owner chain.
- native-ufs-root=1 and sheng-data-persist=2 are in the pipa kernel arguments.

### Procedure {#storage-procedure}

- Build libShengUfs.a through scripts/build-arm-driver.py ShengUfs, then boot and mount the APFS OS, SystemOS and Data volumes.

### Development findings {#storage-findings}

- 2026-11-11 Renamed the leftover J716F UFS symbols/files to PipaSmmuTakeover/PipaNativeUfsHost; the stream IDs \(0x0e0, 0x4e0\), host base and userdata window are already pipa's.
- 2026-11-10 Adopted the pipa userdata window \(0x293000..0x1d387fa\) and the pipa root volume UUID.

### Completion criteria {#storage-completion}

- The UFS controller initializes and mounts the iPadOS root, SystemOS and persistent Data volumes.

### Current limits {#storage-limits}

- Flashing the userdata image erases Android's data; no pipa storage run exists for this fork.

### Next action {#storage-next_action}

- Boot with native-ufs-root=1 and check the APFS mount.

### Evidence {#storage-evidence}

- `host`: [The SMMU plan uses the SM8250 UFS streams 0x0e0 and 0x4e0, matching the pipa DT's iommus.](https://github.com/BxiiDN/UniXNU-pipa/blob/55fa7da3f9aa1accb43a3959e372b4f641857a1e/drivers/ShengUfs/PipaSmmuTakeover.h)
  Command: <code>grep -n 'kPipaUfsStreams' drivers/ShengUfs/PipaSmmuTakeover.h</code>. Revision: `421c34bdcaf116bd15b8a895fa81ee483d4d8f31`.

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- 1800x2880 UEFI GOP scanout at 0x9c000000, the pipa display reserved region 0x9c000000+0x2400000, and the upstream pipa GPU scanout path.

### Configuration {#display-configuration}

- board.toml sets CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY, display-scale = 2, display-rotation = 0, sheng-vsync=60 and sheng-fb-gpu=1; the GOP frame buffer and the GPU copy\_rows presenter are built into libNativeLegacyDisplay.late.a.

### Procedure {#display-procedure}

- Boot with the pipa UEFI GOP initialized and check the framebuffer rows and the scanout copy in the log.

### Development findings {#display-findings}

- 2026-11-10 Set the pipa 1800x2880 GOP aperture and UI scale; removed the TB-J716F RM692E6 backlight sources from the archive.
- The KTZ8866 brightness controller \(I2C11 0x11, enable GPIO139\) is not ported, so sheng-backlight stays unset and the panel brightness is whatever the firmware left.

### Completion criteria {#display-completion}

- WindowServer presents the desktop through the GOP framebuffer with GPU scanout copies.

### Current limits {#display-limits}

- No runtime brightness control and no native MDSS mode setting; the bootloader's panel state is used.

### Next action {#display-next_action}

- Port the KTZ8866 backlight driver and then enable sheng-backlight.

### Evidence {#display-evidence}

- `host`: [The builder no longer copies or compiles AppleARMBacklight.cpp / BacklightProbe.cpp; the backlight symbols stay weak in the other objects.](https://github.com/BxiiDN/UniXNU-pipa/blob/55fa7da3f9aa1accb43a3959e372b4f641857a1e/scripts/build-gop-legacy-display.py)
  Command: <code>python3 -m py_compile scripts/build-gop-legacy-display.py</code>. Revision: `421c34bdcaf116bd15b8a895fa81ee483d4d8f31`.

## Input {#input}

`implemented`

Components: `ShengHidInput`, `ShengNovatekTouch`, `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- Novatek NT36532 on QUPv3\_0 SE4 GENI SPI \(0x990000, wrapper 0x9c0000, 9.6 MHz, IRQ GPIO39 rising, CS 11, reset GPIO33, 40x60 matrix, coordinates 0..17999 x 0..28799\) and the PM8150 PON keys \(kpdpwr, resin, GPIO6 volume up\).

### Configuration {#input-configuration}

- board.toml sets pipa-touch=5, pipa-buttons=1, sheng-touch-hid=1, offline-hid-input=1 and offline-hid-home=1.
- The NT36532 point-report firmware \(novatek\_nt36532\_m82\_fw\_tm.bin\) is embedded by the archive builder; Buttons.c is the pipa version without the TB-J716F volume-key swipe injection.

### Procedure {#input-procedure}

- Boot with pipa-touch=5, then test multi-touch, the on-screen keyboard and the Power/Volume keys.

### Development findings {#input-findings}

- 2026-11-10 Replaced the Goodix GT7386 I2C driver with the pipa Novatek NT36532 GENI SPI path \(TouchBoard.h, TouchProbe.cpp, NvtProtocol, NvtTouchCore, GeniSpi\) and the upstream pipa Buttons.c.

### Completion criteria {#input-completion}

- Touch reports reach IOHIDFamily and the PON keys generate power/volume events.

### Current limits {#input-limits}

- The reference port reports touch working on hardware; this fork's integration is untested and the touch firmware is not in the tree.

### Next action {#input-next_action}

- Boot and verify the axes, the 40x60 matrix and the attention-line timing.

### Evidence {#input-evidence}

- `host`: [The GENI SPI register-model test and the Novatek protocol/point-report/touch-core host tests pass; hardware is not involved.](https://github.com/BxiiDN/UniXNU-pipa/blob/55fa7da3f9aa1accb43a3959e372b4f641857a1e/drivers/QcomGeniSpi/Test/geni-spi.c)
  Command: <code>gcc -std=c11 -O2 -Wall -Wextra -Werror drivers/QcomGeniSpi/Test/geni-spi.c drivers/QcomGeniSpi/GeniSpi.c -o /tmp/geni-spi &amp;&amp; /tmp/geni-spi</code>. Revision: `421c34bdcaf116bd15b8a895fa81ee483d4d8f31`.

## GPU {#gpu}

`implemented`

Components: `AdrenoPM4`, `AdrenoFirmware`, `ArmSmmu4K`, `AirNir`.

### Hardware and dependencies {#gpu-inputs}

- Adreno 650 \(chip id 0x06050002\), GMU firmware a650\_gmu.bin, SQE a650\_sqe.fw and the TZ PAS 13 zap shader a650\_zap.elf.

### Configuration {#gpu-configuration}

- board.toml sets pipa-gpu=12, sheng-gpu-addon=1 and sheng-fb-gpu=1; pipa\_defconfig enables CONFIG\_XNU\_NATIVE\_ADRENO with libAdreno650.a.
- GpuProbe keeps the upstream pipa defaults: Turnip "nocb", the upstream sandbox grant list, and no GPU DCVS block.

### Procedure {#gpu-procedure}

- Run pipa-gpu=12 with the GPU addon, then exercise SpringBoard/Settings and read the gpu.status counters.

### Development findings {#gpu-findings}

- 2026-11-10 Adopted the upstream pipa GpuProbe.cpp, NativeBatteryBoard.h, and the pipa GPU addon script name; the pipa GPU defaults replace the TB-J716F DCVS/backlight add-on.

### Completion criteria {#gpu-completion}

- The Adreno 650 KMD, GMU, GPU SMMU and NativeAdrenoMetal/Turnip render the desktop.

### Current limits {#gpu-limits}

- No pipa GPU run in this fork; GMU/SQE/zap firmware files are external.

### Next action {#gpu-next_action}

- Boot pipa-gpu=12 on hardware and capture the GPU log rows.

### Evidence {#gpu-evidence}

- `source`: [Uses the Adreno 650 chip id, GMEM geometry, hwcg and a650\_protect tables from the upstream pipa port; no TB-J716F-only DCVS block is compiled.](https://github.com/BxiiDN/UniXNU-pipa/blob/55fa7da3f9aa1accb43a3959e372b4f641857a1e/package/GpuProbe.cpp)

## Network {#network}

`planned`

Components: `Ath12kWifi`, `QcaBluetooth`.

### Hardware and dependencies {#network-inputs}

- QCA6390 Wi-Fi on PCIe0 and Bluetooth on QUPv3\_0 SE6 GENI UART; BRCM/WCNSS board data and firmware from the pipa vendor partitions.

### Configuration {#network-configuration}

- The Wi-Fi/Bluetooth sources remain in the tree but board.toml does not set sheng-wifi or sheng-bluetooth, so neither driver starts.
- proprietary-files.txt records the expected images and leaves their pipa digests UNMEASURED.

### Procedure {#network-procedure}

- Only after the base port boots: extract the QCA6390 firmware, confirm the pipa rails/pins, then set sheng-wifi=4 / sheng-bluetooth=1.

### Development findings {#network-findings}

- 2026-11-11 Kept the TB-J716F QCA6390 implementation as an unverified carry-over; the pipa DT's pins \(WLAN\_EN GPIO20, BT\_EN GPIO21, PERST GPIO79, PCIe0 CLKREQ GPIO80, BT SW\_CTRL GPIO124\) match the probe's constants, but nothing has been run.

### Completion criteria {#network-completion}

- en0/wifid and BlueTool/bluetoothd start on the QCA6390.

### Current limits {#network-limits}

- Default-off and unverified; the QCA6390 firmware is not in the tree.

### Next action {#network-next_action}

- Extract and hash the QCA6390 firmware, then validate the rail/pin sequence on pipa.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- PM8150B fuel gauge \(SID 2, 0x4000..0x4400\), SMB5 charger and the 8840 mAh pipa pack.

### Configuration {#power-configuration}

- NativeBatteryBoard.h uses BAT\_DESIGN\_MAH 8840; NativeBattery and ShengPlatformPower build into the boot-progress and platform-power archives.

### Procedure {#power-procedure}

- Read IOPMPowerSource or the USB battery.status command and compare with Android.

### Development findings {#power-findings}

- 2026-11-10 Replaced the TB-J716F battery board values with the pipa 8840 mAh profile and renamed the optional diagnostic argument to pipa-battery.

### Completion criteria {#power-completion}

- The status bar and Settings show a live pipa battery percentage and charging state.

### Current limits {#power-limits}

- No pipa hardware reading yet.

### Next action {#power-next_action}

- Compare the gauge with Android over a charge/discharge cycle.

### Evidence {#power-evidence}

- `host`: [The PM8150B gauge/charger decoding \(SOC ramp, voltage, current, temperature, charge stage\) passes against Android's recorded values; no hardware is read.](https://github.com/BxiiDN/UniXNU-pipa/blob/55fa7da3f9aa1accb43a3959e372b4f641857a1e/package/NativeBatteryTests.c)
  Command: <code>gcc -std=c11 -Wall -Wextra -Werror -I package package/NativeBatteryTests.c -o /tmp/pipa-battery &amp;&amp; /tmp/pipa-battery</code>. Revision: `421c34bdcaf116bd15b8a895fa81ee483d4d8f31`.

## Image assembly {#packaging}

`implemented`

Components: `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#packaging-inputs}

- The prelinked iPadOS 17.7.11 kernel, Format 2 ADT, trust caches, the pipa DTB, the NGPUADD2 addon and the UEFI FD.

### Configuration {#packaging-configuration}

- scripts/package.sh drives ./unixnu release with the pipa defconfig and build/pipa/pipa.dtb; the payload volume is PIPAESP and the image uses Android header v1.

### Procedure {#packaging-procedure}

- Run bash scripts/package.sh --no-deps --uefi ../uefi-pipa with UNIXNU\_UNIQUE\_CHIP\_ID set.

### Development findings {#packaging-findings}

- 2026-11-12 Fixed the extractor's adb shell crash, restored the Adreno 650 digest comparison, replaced the recorded adb serial with a truncated SHA-256, and made it record MemTotal plus the userdata geometry so the per-SKU values can be checked against the tablet.
- 2026-11-12 Moved the inline board and manifest assertions out of CI into scripts/check-pipa-board.py, which also cross-checks the DTS memory banks against dram\_size/owned\_memory\_size and can assert a specific DDR or storage SKU.
- 2026-11-11 Added scripts/extract-pipa-firmware.py, which pulls /vendor, modem and Bluetooth firmware from a booted pipa, records the ROM fingerprint as provenance and writes a SHA-256 manifest for proprietary-files.txt; it deliberately leaves the built-in Novatek image UNMEASURED.
- 2026-11-11 Renamed the pipa patch series, updated the GitHub workflows to xVanTuring/uefi-pipa and UniXNU/out/pipa, and added the pipa DTB and driver checks to CI.

### Completion criteria {#packaging-completion}

- One command builds the kernel, archives, firmware, payload and boot.img.

### Current limits {#packaging-limits}

- The build needs the external UniXNU and uefi-pipa checkouts plus the firmware caches.

### Next action {#packaging-next_action}

- Run the package workflow and flash boot.img to slot B.

### Evidence {#packaging-evidence}

- `host`: [Compiles dts/pipa.dts, runs check-pipa.py and check-pipa-board.py \(board, manifest and memory/userdata consistency\), and runs the GopFramebuffer, QcomRpmh, QcomGeniSpi and ShengNovatekTouch host tests.](https://github.com/BxiiDN/UniXNU-pipa/blob/55fa7da3f9aa1accb43a3959e372b4f641857a1e/.github/workflows/xnu-source.yml)
  Command: <code>Run the Pipa XNU source checks workflow</code>. Revision: `421c34bdcaf116bd15b8a895fa81ee483d4d8f31`.
- `host`: [Passes on the reference unit's values and fails with --ddr-gb 8 or --storage-gb 256, which is the intended guard until the target tablet's /memory and GPT are measured.](https://github.com/BxiiDN/UniXNU-pipa/blob/55fa7da3f9aa1accb43a3959e372b4f641857a1e/scripts/check-pipa-board.py)
  Command: <code>python3 scripts/check-pipa-board.py</code>. Revision: `4fcdf64ca97da84d5af2d40a90f9957ec70caac8`.
- `host`: [The extractor parses and exits with a clear error when no adb device is present; it has not run against a tablet, so no firmware digest is claimed yet.](https://github.com/BxiiDN/UniXNU-pipa/blob/55fa7da3f9aa1accb43a3959e372b4f641857a1e/scripts/extract-pipa-firmware.py)
  Command: <code>python3 -m py_compile scripts/extract-pipa-firmware.py</code>. Revision: `efd421170a2b99be7f5146d6b678d696f8f23abd`.

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- SM8250 DWC3 USB0 at 0x0a600000, HS PHY 0x88e3000, EUD 0x88e1000, PS\_HOLD 0xc264000 and the ramoops zone at 0xb0000000.

### Configuration {#diagnostics-configuration}

- USB diagnostics use the PIPA\_ macros, the pipa-usb boot argument and the Xiaomi Pad 6 strings; PS\_HOLD is 0xc264000.
- BootRamoops parses pipa-restart-after, pipa-panic-restart-after, pipa-restart-crashes and pipa-cpufreq.

### Procedure {#diagnostics-procedure}

- Boot with pipa-usb=1 and connect the CDC-ACM interface, or read the ramoops zone with scripts/read-pipa-log.py.

### Development findings {#diagnostics-findings}

- 2026-11-11 Renamed the USB diagnostics from J716F/TB-J716F to PIPA/Xiaomi Pad 6 and pointed the touch diagnostic at native\_touch\_stage\_done.

### Completion criteria {#diagnostics-completion}

- A live USB console and a persistent ramoops log exist for bring-up.

### Current limits {#diagnostics-limits}

- The USB path is default-off and unverified on pipa; the ramoops reader is host-side only.

### Next action {#diagnostics-next_action}

- Enable pipa-usb=1 on the first hardware round and capture the log.

### Evidence {#diagnostics-evidence}

- `source`: [The ramoops writer keeps 512 KiB of the pipa boot-log region at 0xb0000000, parses the pipa-restart-\* arguments, and preserves the zone across the warm reset into fastboot.](https://github.com/BxiiDN/UniXNU-pipa/blob/55fa7da3f9aa1accb43a3959e372b4f641857a1e/package/BootRamoops.c)

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Qualcomm ADSP PAS, SoundWire and the pipa codec/amplifier topology.

### Configuration {#audio-configuration}

- No audio driver or boot argument is enabled.

### Procedure {#audio-procedure}

- Implement ADSP remoteproc/GPR audio or USB audio first.

### Development findings {#audio-findings}

- 2026-11-12 The dts/pipa.dts edit is comment-only \(radio status and the 8 GB variant\); no audio node or manifest entry changed.
- 2026-11-11 Left audio out of the first pipa port; the TB-J716F CS35L41 manifest entries were removed because they do not describe pipa's amplifiers.

### Completion criteria {#audio-completion}

- IOAudio2Family outputs PCM audio to the speakers or headphones.

### Current limits {#audio-limits}

- Not started.

### Next action {#audio-next_action}

- Identify the pipa codec/amplifier parts and their firmware.

### Evidence {#audio-evidence}

Collect evidence using the next action.

</div>
