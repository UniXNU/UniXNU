# Xiaomi Pad 6 Pro \(liuqin, SM8475, 12GB/512GB\) \(menglilongxia\)

[menglilongxia/UniXNU-liuqin-ipados27](https://github.com/menglilongxia/UniXNU-liuqin-ipados27)

<div v-pre>

Xiaomi Pad 6 Pro \(liuqin, Qualcomm SM8475, 12GB/512GB\) running standalone iPadOS 27.0.1 \(24A446, arm64e\) under UniXNU Format 2 with Adreno 730 Metal, 440 GiB persistent APFS, QCA6490 Wi-Fi, 4xCS35L41 quad speakers, and NT36532 full-screen touch.

Source record: [porting.toml](https://github.com/menglilongxia/UniXNU-liuqin-ipados27/blob/86d5aee951693fc8a873a618b8d608875b4d9bf0/porting.toml), `86d5aee951693fc8a873a618b8d608875b4d9bf0`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `device-verified` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `device-verified` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `device-verified` |
| [GPU](#gpu) | `device-verified` |
| [Network](#network) | `device-verified` |
| [cellular](#cellular) | `not-applicable` |
| [Audio](#audio) | `device-verified` |
| [Power](#power) | `device-verified` |
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`device-verified`

Components: `ArmDTPlatform`, `ArmCpu`, `XnuPrelink`, `DarwinBoot`, `AppleKeyStoreState`.

### Hardware and dependencies {#configuration-inputs}

- Xiaomi Pad 6 Pro \(liuqin\), Qualcomm SM8475 \(Cape\), 12GB LPDDR5 + 512GB UFS 3.1
- fastboot getvar all \(2026-11-24\): product=liuqin, socid=531 \(0x213\), unlocked=yes, current-slot=a
- Official UniXNU Format 2 schema and UniXNU-sheng reference configuration targeting ipados-27.0.1-24A446

### Configuration {#configuration-configuration}

- board.toml selects os\_profile=ipados-27.0.1-24A446 \(arm64e\), soc\_source=sm8475, kit=sheng, and official UniXNU components.
- payload.size\_mib=160 keeps the assembled v4 boot.img at 161 MiB so it fits inside the 192 MiB boot\_a partition.
- payload.runtime.launchd\_job\_environment sets CI\_ENABLE\_METAL\_GPU=0 for iconservicesagent.

### Procedure {#configuration-procedure}

- Run ./unixnu defconfig liuqin\_ipados27\_defconfig -D ../UniXNU-liuqin &amp;&amp; ./unixnu status --json.
- Run python3 scripts/porting-record.py check --device ../UniXNU-liuqin.

### Development findings {#configuration-findings}

- Following official UniXNU-sheng Format 2 with ipados-27.0.1-24A446 keeps compatibility with upstream drivers and HyperOS without vendor DXE blobs.
- Registering SoftwareAES \(IOAESAccelerator\) for 24A446 unblocks AppleImage4 on /defaults so IOKit reaches busy=0 at 50 s instead of stalling boot for the 240 s quiet timeout.

### Completion criteria {#configuration-completion}

- Configuration resolves cleanly, porting-record.py passes, and standalone boot\_a boots directly into iPadOS 27.0.1.

### Current limits {#configuration-limits}

- board.toml \[userdata\] targets the 512GB SKU \(last\_lba=124212218\); 128GB/256GB SKUs require adjusting last\_lba and data\_gib.

### Next action {#configuration-next_action}

- Pin UniXNU-sm8475-common to a public remote repository commit in feeds.toml if split out from soc/sm8475.

### Evidence {#configuration-evidence}

- `device`: [Standalone PC-free boot into iPadOS 27.0.1 \(24A446\) verified on Xiaomi Pad 6 Pro \(e9f3d809\); IOKit busy 0 at 50 s.](https://github.com/menglilongxia/UniXNU-liuqin-ipados27/blob/86d5aee951693fc8a873a618b8d608875b4d9bf0/reports/build73-daily-driver.md)
  Command: <code>fastboot flash boot_a boot-final-160m.img &amp;&amp; fastboot reboot</code>. Revision: `9ac08a50a0b3f953d1938344d9f751cc77947046`.

## Firmware and boot {#firmware}

`device-verified`

### Hardware and dependencies {#firmware-inputs}

- UniXNU/uefi-sheng \(Mu-Silicium with Silicon/Qualcomm/WaipioPkg\)
- Stock HyperOS OS3.0.7.0.VMYCNXM uefiplat.cfg \(Stack 0xA760D000, Display Reserved 0xB8000000+0x2B00000\)
- fastboot getvar all: socid=531 \(0x213\), uefi\_a=0x500000, boot\_a=0xC000000 \(192 MiB\)

### Configuration {#firmware-configuration}

- Platforms/Xiaomi/liuqinPkg uses WaipioPkg with LIUQIN\_VENDOR\_HW=0 and SimpleFbDxe \(1800x2880, 32-bit\).
- Resources/Configs/liuqin.toml sets FD 0xA7100000 + 0x300000 \(0xA7000000..0xA7100000 kept as FD Reserved\), BootShim ARM64 header, gzip+dtb, boot image header v4.
- payload.timeout=1 boots iPadOS 27 automatically after a 1-second UEFI menu.

### Procedure {#firmware-procedure}

- Run ./unixnu build package &amp;&amp; ./unixnu build firmware &amp;&amp; ./unixnu bootimg, then fastboot boot boot.img \(or flash to boot\_a after backing up stock boot\_a\).

### Development findings {#firmware-findings}

- FD\_BASE=0xA7000000 failed FV LZMA decompression because 0xA7000000..0xA7100000 is FD Reserved/ramoops on SM8475; moving FD\_BASE to 0xA7100000 \(+0x300000\) boots cleanly on HyperOS without vendor DXE blobs.
- Android boot image v4 prepends Xiaomi's LZ4 vendor\_ramdisk ahead of boot.img's FAT32 payload in /chosen/linux,initrd-start; patches/unixnu/0001-ramdisk-find-fat-in-initrd.patch scans past vendor\_ramdisk to mount LIUQINESP.
- Stock boot\_a is strictly 192 MiB \(201,326,592 bytes\); keeping payload.size\_mib=160 produces a 161 MiB boot.img that flashes cleanly to boot\_a.

### Completion criteria {#firmware-completion}

- SILICIUM\_UEFI.fd and boot.img build cleanly, mount LIUQINESP, and boot iPadOS 27 both via fastboot boot and standalone from boot\_a.

### Current limits {#firmware-limits}

- UEFI relies on ABL-initialized display splash \(SimpleFbDxe\) and does not re-initialize DSI panels from cold power-off.

### Next action {#firmware-next_action}

- No blocking firmware work; optionally add dual-boot menu entry for stock HyperOS.

### Evidence {#firmware-evidence}

- `device`: [161.00 MiB v4 boot.img flashed cleanly to 192 MiB boot\_a in 4.393 s and booted standalone into iPadOS 27.0.1.](https://github.com/menglilongxia/UniXNU-liuqin-ipados27/blob/86d5aee951693fc8a873a618b8d608875b4d9bf0/reports/build73-daily-driver.md)
  Command: <code>fastboot -s e9f3d809 flash boot_a boot-final-160m.img &amp;&amp; fastboot reboot</code>. Revision: `9ac08a50a0b3f953d1938344d9f751cc77947046`.

## CPU and interrupts {#cpu}

`device-verified`

### Hardware and dependencies {#cpu-inputs}

- SM8475: 4x Cortex-A510 \(E\) + 3x Cortex-A710 \(P\) + 1x Cortex-X2 \(P\), MPIDR Affinity1 0x000..0x700
- GICv3 GICD 0x17100000, GICR 0x17180000 \(stride 0x40000\), arch timer 19.2 MHz, PSCI SMC, OSM CPUFreq + L3

### Configuration {#cpu-configuration}

- soc/sm8475 patches provide SMP Affinity1 bring-up and Gunyah virtual-timer handling.
- kernel\_args enable smp=1, cpufreq=4, cpufreq-l3=1, armcpu-idle-latency-us=100000, armcpu-edge=1 \(with zzzzzzzzzzz-sheng-edge-matrix.patch\). armcpu-spi-ipi=1 must remain disabled on liuqin.

### Procedure {#cpu-procedure}

- Boot Build 73 and inspect \[hw\] smp=7 and \[cpu\] CPUFREQ/L3/IPI counters in SHLOG.

### Development findings {#cpu-findings}

- Gunyah traps CNTP\_\* physical timer writes and physical counter reads; CNTVCT\_EL0 virtual timer works cleanly.
- All 7 secondary cores come online \(smp=7\), scaling to 1.92 GHz E / 2.75 GHz Gold / 3.19 GHz Prime / 1.80 GHz L3 with 1.97M IPIs delivered.
- Enabling armcpu-edge=1 with zzzzzzzzzzz-sheng-edge-matrix.patch allows idle P cores to steal waiting E-cluster work.

### Completion criteria {#cpu-completion}

- All 8 CPU cores online with OSM frequency scaling, L3 scaling, and Edge cross-cluster scheduling verified on hardware.

### Current limits {#cpu-limits}

- TSENS thermal throttling is not yet enabled.

### Next action {#cpu-next_action}

- Port ThermalProbe for SM8475 TSENS throttling.

### Evidence {#cpu-evidence}

- `device`: [smp=7, d0:e1 c1228..1920, d1:e1 c2745, d2:e1 v20@3187, L3:e1 v15@1804, ipi=1973794/1972524, 0 panics.](https://github.com/menglilongxia/UniXNU-liuqin-ipados27/blob/86d5aee951693fc8a873a618b8d608875b4d9bf0/reports/build73-daily-driver.md)
  Command: <code>fastboot boot boot.img (Build 73); read SHLOG liuqin-b73-00000008ea16a815</code>. Revision: `9ac08a50a0b3f953d1938344d9f751cc77947046`.

## Memory and DMA {#memory}

`device-verified`

### Hardware and dependencies {#memory-inputs}

- 12GB LPDDR5 Xiaomi Pad 6 Pro; stock HyperOS uefiplat.cfg reservations and HYP Reserved 0x830000000+0x10000000

### Configuration {#memory-configuration}

- UEFI declares full 10 GiB high DRAM \(0x800000000..0xA80000000\) split into DRAM High Low \(768 MiB\), HYP Reserved \(256 MiB\), DRAM High Outside \(2,686 MiB\), Window Split Guard \(2 MiB\), and DRAM High Main \(6 GiB managed + 384 MiB UEFI headroom\).
- board.toml sets owned\_memory\_size=0x180000000, owned\_memory\_excluded\_ranges=64, owned\_memory\_outside\_ranges=64, owned\_memory\_outside\_reserved=\['0x80000000:0x80000000'\].
- dts/liuqin.dts declares nominal memory@80000000, splash\_region 0xb8000000, ramoops 0xa7000000, and adsp\_region 0x9fd00000.

### Procedure {#memory-procedure}

- Boot with darwinboot-memory-outside enabled \(Build 78 / Build 91\) and verify /chosen outside ranges and stable desktop operation across all SMMU clients.

### Development findings {#memory-findings}

- Porting the 5 upstream xnu-12377 outside-memory adoption patches and reserving 384 MiB UEFI top-down headroom in DRAM High Main lets XNU adopt 768 MiB + 2,686 MiB below gPhysBase for \~9.37 GiB \(\~10.06 GB\) total usable RAM on 12 GB LPDDR5.

### Completion criteria {#memory-completion}

- \~9.37 GiB \(\~10.06 GB\) of the 12 GB LPDDR5 and all peripheral SMMU windows operate stably under iPadOS 27.

### Current limits {#memory-limits}

- Low 32-bit DDR \(0x80000000..0x100000000\) and HYP Reserved \(256 MiB\) remain reserved for Qualcomm firmware/TrustZone/splash carveouts.

### Next action {#memory-next_action}

- None; all usable high DRAM on the 12 GB SKU is adopted.

### Evidence {#memory-evidence}

- `device`: [Full 10 GiB high DRAM split adopted cleanly \(\~9.37 GiB usable RAM, 0 SMMU/memory faults\).](https://github.com/menglilongxia/UniXNU-liuqin-ipados27/blob/86d5aee951693fc8a873a618b8d608875b4d9bf0/reports/build73-daily-driver.md)
  Command: <code>fastboot boot boot.img (Build 78 / Build 91); inspect /chosen darwinboot-memory-outside and SHLOG liuqin-b91-0000000343198e28</code>. Revision: `ca38b00696aa01c4ba4ae9cd3a0c8ac3a3b8c42c`.

## Storage and root {#storage}

`device-verified`

Components: `ShengUfs`, `RamBlock`, `VerifiedRoot`, `VirtioMmioBlock`.

### Hardware and dependencies {#storage-inputs}

- UFS 3.1 host 0x1d84000 \(SPI 265\), SM8475 QMP v6 PHY 0x1d80000
- fastboot getvar all \(2026-11-24\): logical-block-size=4096, partition-size:userdata=0x73D3DFB000 \(463.31 GiB\)

### Configuration {#storage-configuration}

- board.toml \[userdata\] records first\_lba=2758144 \(0x2A1600\), last\_lba=124212218 \(0x76753FA\), lba\_bytes=4096.
- board.toml \[payload.runtime\] sets data\_gib=440 with kernel\_args native-source-storage=1 native-ufs-root=1 data-persist=2.

### Procedure {#storage-procedure}

- Initialize the 440 GiB persistent APFS Data volume once with data-reset=1, then boot normally with data-persist=2 and verify persistence across reboots.

### Development findings {#storage-findings}

- ShengUfs enumerates LUN 0 cleanly on SM8475 and mounts verified OS, SystemOS, App Cryptex, and 440 GiB persistent APFS Data volumes.
- User-confirmed 440 GiB available space in Settings -&gt; General -&gt; iPad Storage, persisting installed apps and Wi-Fi credentials across reboots.

### Completion criteria {#storage-completion}

- ShengUfs mounts verified root and 440 GiB persistent APFS Data volume with 0 write errors.

### Current limits {#storage-limits}

- Userdata partition bounds in board.toml are specific to the 512 GB SKU.

### Next action {#storage-next_action}

- Document 128 GB and 256 GB userdata LBA tables for other Pad 6 Pro SKUs.

### Evidence {#storage-evidence}

- `device`: [440 GiB persistent APFS Data mounted cleanly on LUN 0 with 0 errors across multiple reboots.](https://github.com/menglilongxia/UniXNU-liuqin-ipados27/blob/86d5aee951693fc8a873a618b8d608875b4d9bf0/reports/build73-daily-driver.md)
  Command: <code>fastboot boot boot.img (Build 73) with data-persist=2; verify Settings storage and SHLOG</code>. Revision: `9ac08a50a0b3f953d1938344d9f751cc77947046`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- 1800x2880 dual-DSI DSC video mode LCD \(CSOT m81\_42\_02\_0b or Tianma m81\_36\_02\_0a\), ABL splash 0xb8000000 + 0x2b00000 \(stride 7200 bytes\)
- KTZ8866 backlight controller on QUP0 SE1 \(i2c@984000, addr 0x11\)

### Configuration {#display-configuration}

- GopFramebuffer + NativeLegacyDisplay with fb-gpu=1 fb-bgra=1 dpu-scanout=0 vsync=120 vsync-fixed=1 backlight=1.
- SoftwareAES \(drivers/SoftwareAES + package/SoftwareAesProbe.cpp + scripts/software-aes-24A446.json\) compiled into libNativeLegacyDisplay.late.a.

### Procedure {#display-procedure}

- Boot Build 73, test Home/Today-View page transitions and Control Center brightness slider, and inspect \[display\] and \[hw\] bl= in SHLOG.

### Development findings {#display-findings}

- Experimental dpu-scanout=2 worked on DPU 8.1 \(flips=6926, max=8.8ms\) but caused visible flicker during heavy blur page transitions \(e.g. Today View\); setting dpu-scanout=0 \(GPU presentation via fb-gpu=1\) eliminated all flicker with 4,475 GPU frames and 0 rejections.
- KTZ8866 brightness control works cleanly with AppSync BacklightMode.dylib \(bl=4/1009/req=43/wr=2047/err=0\); AppleARMBacklight watches shownFrames while level==0 to restore lastLitLevel within 50 ms when power-button wake resumes rendering.
- SoftwareAES registers IOAESAccelerator for 24A446, resolving AppleImage4's 240 s IOKit busy stall on /defaults.

### Completion criteria {#display-completion}

- Flicker-free 1800x2880 SpringBoard presentation and smooth KTZ8866 brightness control verified on hardware.

### Current limits {#display-limits}

- Zero-copy DPU 8.1 direct scanout \(dpu-scanout=2\) is disabled by default due to Today-View transition flicker.

### Next action {#display-next_action}

- Investigate DPU 8.1 dual-pipe active-CTL VSYNC alignment to re-enable flicker-free zero-copy dpu-scanout=2.

### Evidence {#display-evidence}

- `device`: [\[display\] st=10 ok=4481 rej=0/0 gpu=4475/0 cpu=5/0, \[hw\] bl=4/1009/req=43/wr=2047/err=0; user confirmed zero flicker.](https://github.com/menglilongxia/UniXNU-liuqin-ipados27/blob/86d5aee951693fc8a873a618b8d608875b4d9bf0/reports/build73-daily-driver.md)
  Command: <code>fastboot boot boot.img (Build 73); test page/Today-View transitions and brightness slider</code>. Revision: `9ac08a50a0b3f953d1938344d9f751cc77947046`.

## Input {#input}

`device-verified`

Components: `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- Novatek NT36532 dual-chip cascade TDDI touch on QUP0 SE4 \(spi@990000, CS0, IRQ GPIO21\); CSOT \(pid=0x5973\) and Tianma \(pid=0x5974\) panel variants
- PMIC PON power/vol-down and PM8350 GPIO6 vol-up buttons; USB-C DWC3 OTG \(usb=1\)

### Configuration {#input-configuration}

- kernel\_args enable offline-hid-input=1 offline-hid-home=1 touch=4 touch-hid=1 touch-fw=1 buttons=1 usb=1.
- touch-fw=0 selects CSOT firmware \(novatek\_nt36532\_m81\_fw\_csot.bin\); touch-fw=1 selects Tianma firmware \(novatek\_nt36532\_m81\_fw\_tm.bin\).

### Procedure {#input-procedure}

- Boot with matching touch-fw for the panel vendor and verify full-screen 16-bit multi-touch, volume/power buttons, and USB OTG enumeration.

### Development findings {#input-findings}

- Both CSOT and Tianma NT36532 firmwares load without SPI errors, but mismatched vendor firmware causes left/right dual-cascade half-screen inversion.
- With touch-fw=1 on Tianma panel, hardware reports ver=0x19 pid=0x5974 abs=18000x28800 bit16=1 with full-screen accurate multi-touch.
- Physical power/volume buttons \(btn=3/407/434/0\) and USB OTG \(usb=12/id=0x33313130/pwr=1\) work cleanly.

### Completion criteria {#input-completion}

- Full-screen 16-bit multi-touch, physical buttons, and USB OTG verified on hardware.

### Current limits {#input-limits}

- Panel vendor selection currently uses the touch-fw boot-arg rather than auto-probing panel ID from DTB/cmdline.

### Next action {#input-next_action}

- Auto-select CSOT vs Tianma touch firmware from ABL panel command line or NT36532 PID.

### Evidence {#input-evidence}

- `device`: [\[touch\] ver=0x19 pid=0x5974 abs=18000x28800 bit16=1, touch=4/1253, btn=3/407/434/0, usb=12/pwr=1; user confirmed accurate full-screen touch.](https://github.com/menglilongxia/UniXNU-liuqin-ipados27/blob/86d5aee951693fc8a873a618b8d608875b4d9bf0/reports/build73-daily-driver.md)
  Command: <code>fastboot boot boot.img (Build 73, touch-fw=1); test full-screen touch and buttons</code>. Revision: `9ac08a50a0b3f953d1938344d9f751cc77947046`.

## GPU {#gpu}

`device-verified`

Components: `Adreno740`, `AdrenoMetal`, `AirNir`, `AdrenoFirmware`, `AdrenoPM4`, `ArmSmmu4K`, `Sm8550Platform`.

### Hardware and dependencies {#gpu-inputs}

- Adreno 730 \(0x3d00000\), GMU 730.1 \(0x3d68000, pdc 0xb290000\), GPU SMMU \(0x3da0000, QSMMU V500 ACTLR 0x32b\), Xiaomi liuqin-signed a730\_zap firmware

### Configuration {#gpu-configuration}

- CONFIG\_XNU\_NATIVE\_ADRENO=y links UniXNU NativeAdreno + AGXAccelerator with SM8475 Adreno 730 hardware bring-up \(drivers/LiuqinAdreno\) and SHA-256-pinned firmware.
- board.toml \[payload.runtime\] builds Mesa Turnip \(FD730\), metal2vulkan, NativeAdrenoMetal.bundle, and AppSync/BacklightMode.dylib into gpuaddon.bin.
- kernel\_args enable gpu-power=9 gpu-metal=1 fb-gpu=1 fb-bgra=1 no-lc=1 gpu-addon=1 appsync=1 ci-mps=0.

### Procedure {#gpu-procedure}

- Boot Build 73 and verify GMU/HFI/ZAP/CP/IRQ332/AGXAccelerator and Metal rendering in SpringBoard and apps.

### Development findings {#gpu-findings}

- SM8475 Adreno 730 requires Cape GPUCC LUCID\_OLE PLL init, 17-header HFI, QSMMU V500 ACTLR 0x32b, unfenced CP\_ME\_INIT prior to PAS13 ZAP auth, and RBBM\_INT\_0\_MASK without A740 bit 29.
- 13-level Adreno 730 GPU DCVS \(gpu-dcvs=1, HFI msg 30, 220-900 MHz with 220 MHz screen-off floor and 1200 ms touch boost\) scales dynamically across OPPs and cuts idle battery draw from -2,680 mA to -457 mA.
- Removing armcpu-idle-latency-us=100000 eliminated all 40 kernel fixed-priority spin fail-safes and raised flicker-free presentation from 36 FPS to 62 FPS.

### Completion criteria {#gpu-completion}

- Hardware-accelerated Adreno 730 Metal rendering with 13-level GPU DCVS drives iPadOS 27 desktop and apps cleanly.

### Current limits {#gpu-limits}

- VideoToolbox SM8475 VPU2 \(Iris HFI Gen1\) hardware video decode is not yet ported.

### Next action {#gpu-next_action}

- Port SM8475 VPU2 hardware video decode and investigate flicker-free DPU 8.1 direct scanout.

### Evidence {#gpu-evidence}

- `device`: [\[gpu\] st=9 rc=0 mhz=220..900, 0 GPU faults, 0 kernel fail-safes, up to 62 FPS flicker-free presentation.](https://github.com/menglilongxia/UniXNU-liuqin-ipados27/blob/86d5aee951693fc8a873a618b8d608875b4d9bf0/reports/build73-daily-driver.md)
  Command: <code>fastboot boot boot.img (Build 80 / Build 91); inspect [gpu], [metal], and [display] in SHLOG</code>. Revision: `ca38b00696aa01c4ba4ae9cd3a0c8ac3a3b8c42c`.

## Network {#network}

`device-verified`

Components: `QcaBluetooth`.

### Hardware and dependencies {#network-inputs}

- Qualcomm QCA6490 Wi-Fi/BT over PCIe0 \(wlan-enable gpio80, reset gpio94, clkreq gpio95, wake gpio96, xo-clk gpio204; amss20.bin, m3.bin, bdwlang.elf, regdb.bin\)

### Configuration {#network-configuration}

- scripts/build-liuqin-ath11k.py compiles Linux v7.0.14 ath11k/MHI/QMI with UniXNU Ath12kWifi shared station ABI and links into libNativeLegacyDisplay.late.a.
- patches/xnu-12377/sheng-wifi-association-event.patch allows 540-byte KEV\_IEEE80211\_CLASS events; kernel\_args enable wifi=1.

### Procedure {#network-procedure}

- Open Settings -&gt; Wi-Fi, scan 2.4 GHz / 5 GHz networks, join a WPA2 network, verify DHCP lease and Safari browsing.

### Development findings {#network-findings}

- ath11k omits mac80211 link\_info\_changed and vif\_cfg\_changed callbacks; routing both to bss\_info\_changed prevents a NULL jump on WPA2 association.
- Removing the 1 ms busy-loop sleep in LiuqinWifiPlatform and reporting 802.11ac \(kPhyMode 0x80, 866 Mbps\) enables full Wi-Fi 5 80 MHz 2x2 VHT throughput with 0 drops.
- QCA6490 UART20 Bluetooth \(QUP2 SE5 @ 0x894000, SPI 587/INTID 619, SID 0x483, GPIOs 76-79 + BT\_EN 81 + SW\_CTRL 82, hpbtfw21.tlv + hpnv21g.bin\) boots to 3.2 Mbps with IBS sleep, union-mounted bluetoothd/BlueTool, and verified BLE Extended Scan + Classic Inquiry discovery + Remote Name resolution.

### Completion criteria {#network-completion}

- QCA6490 Wi-Fi 5 \(802.11ac 80 MHz\) and QCA6490 UART20 Bluetooth \(BLE/Classic discovery and iPadOS Settings integration\) verified on hardware.

### Current limits {#network-limits}

- Bluetooth A2DP/SCO audio routing requires further end-to-end headset testing.

### Next action {#network-next_action}

- Verify Bluetooth A2DP headset audio playback and HID keyboard/mouse pairing.

### Evidence {#network-evidence}

- `device`: [Wi-Fi 5 80 MHz 2x2 VHT \(en0=192.168.6.226, 0 drops\); BT st=2 err=0 chip=13/400c1211, inq=6/6/0 ext-e=81/81/0 rep=1/0/355, remote name resolved and shown in Settings -&gt; Bluetooth.](https://github.com/menglilongxia/UniXNU-liuqin-ipados27/blob/86d5aee951693fc8a873a618b8d608875b4d9bf0/reports/build73-daily-driver.md)
  Command: <code>Test Wi-Fi 5 80 MHz and Bluetooth discovery on Build 86/87/91; inspect [wifi] and [bluetooth scan] in SHLOG</code>. Revision: `ca38b00696aa01c4ba4ae9cd3a0c8ac3a3b8c42c`.

## cellular {#cellular}

`not-applicable`

### Hardware and dependencies {#cellular-inputs}

- Xiaomi Pad 6 Pro \(liuqin\) is a Wi-Fi-only tablet with no cellular modem or SIM slot.

### Configuration {#cellular-configuration}

- No baseband or cellular components selected.

### Procedure {#cellular-procedure}

- Not applicable.

### Development findings {#cellular-findings}

- Hardware has no cellular baseband.

### Completion criteria {#cellular-completion}

- Not applicable.

### Current limits {#cellular-limits}

- Xiaomi Pad 6 Pro \(liuqin\) has no cellular modem hardware.

### Next action {#cellular-next_action}

- None.

### Evidence {#cellular-evidence}

- `source`: [Wi-Fi-only tablet hardware configuration with no modem node.](https://github.com/menglilongxia/UniXNU-liuqin-ipados27/blob/86d5aee951693fc8a873a618b8d608875b4d9bf0/dts/liuqin.dts)

## Audio {#audio}

`device-verified`

### Hardware and dependencies {#audio-inputs}

- 4x Cirrus Logic CS35L41 smart amplifiers + WCD938x onboard codec \(TLMM GPIO 43 reset, SoundWire v1.7.0 swr2 @ 0x33b0000, smpb10 + bobc1\) + ADSP AudioReach \(adsp\_region 0x9fd00000+0x3100000\)

### Configuration {#audio-configuration}

- kernel\_args enable adsp=2 audio=5 \(quad speakers + WCD938x microphone\); payload.runtime builds ShengAudio.driver HAL via scripts/build-sheng-audio-hal.py.

### Procedure {#audio-procedure}

- Play audio and record voice in Voice Memos on Build 89/91, and inspect \[audio\], \[audio-hal\], \[mic\], and \[mic cap\] in SHLOG.

### Development findings {#audio-findings}

- All four CS35L41 amplifiers \(0x35a40 rev 0xb2\) lock cleanly to tertiary TDM \(48 kHz, 24-bit, 4x32-bit slots, SD1\) via ADSP AudioReach.
- SM8475 TX SoundWire v1.7.0 \(0x01070000\) requires SWRM\_MCP\_BUS\_CTRL = BIT\(1\) &lt;&lt; ee \(0x4\) and Master Port 1 \(0x1124\) per liuqin tx-port-mapping; WCD9380 enumerates as dev 1 \(scp=0x223\) and captures live audio \(peak=5372, nonzero=95384\) verified in iPadOS Voice Memos.

### Completion criteria {#audio-completion}

- Quad-speaker playback, volume HUD, and onboard WCD938x microphone recording verified on hardware.

### Current limits {#audio-limits}

- Only primary onboard mic \(AMIC3\) is routed; multi-mic beamforming is not yet enabled.

### Next action {#audio-next_action}

- Tune mic gain and test Bluetooth A2DP/HFP audio.

### Evidence {#audio-evidence}

- `device`: [\[audio\] st=60 amps=0xf/lock=0xf/err=0x0; \[mic\] st=9 swr=1070000 link=100001 slaves=4 scp=223 ms=67; \[mic cap\] st=7 status=0 peak=5372 mean=309 nonzero=95384; user confirmed live Voice Memos recording.](https://github.com/menglilongxia/UniXNU-liuqin-ipados27/blob/86d5aee951693fc8a873a618b8d608875b4d9bf0/reports/build73-daily-driver.md)
  Command: <code>Play audio and record Voice Memos on Build 89/91; inspect [audio], [mic], and [mic cap] in SHLOG</code>. Revision: `ca38b00696aa01c4ba4ae9cd3a0c8ac3a3b8c42c`.

## Power {#power}

`device-verified`

### Hardware and dependencies {#power-inputs}

- PM8350/PM8350B/PM8350C/PM8450/PMK8350/PMR735A PMIC family; ADSP PMIC GLINK battery telemetry

### Configuration {#power-configuration}

- kernel\_args enable battery=1 adsp=2 thermal=1 thermal-level=1 gpu-dcvs=1; ADT sets sleep-disabled=1 and vmm-present=1.

### Procedure {#power-procedure}

- Boot Build 80 / Build 91 and verify iPadOS battery telemetry, AppleSMCSensorDispatcher thermal pressure, and screen-off CPU/GPU standby power.

### Development findings {#power-findings}

- ADSP PMIC GLINK reports accurate battery percentage, voltage, current, and temperature; with GPU DCVS + screen-off floor enabled, idle battery draw dropped from -2,680 mA to -457 mA.
- SM8475 dual TSENS controllers \(tsens0 @ 0xc263000/0xc222000, tsens1 @ 0xc265000/0xc223000\) publish AppleSMCSensorDispatcher and drive iPadOS thermal pressure levels.

### Completion criteria {#power-completion}

- Battery telemetry, TSENS thermal pressure, and screen-off CPU/GPU standby power saving verified on hardware.

### Current limits {#power-limits}

- sleep-disabled=1 keeps the SoC awake while the screen is off; deep platform sleep is not yet ported.

### Next action {#power-next_action}

- Port ShengSleep \(platform-sleep=1\) for deep standby.

### Evidence {#power-evidence}

- `device`: [Idle draw reduced to -457 mA; AppleSMCSensorDispatcher registered cleanly.](https://github.com/menglilongxia/UniXNU-liuqin-ipados27/blob/86d5aee951693fc8a873a618b8d608875b4d9bf0/reports/build73-daily-driver.md)
  Command: <code>Boot Build 80 / Build 91; inspect [io] bat= and AppleSMCSensorDispatcher</code>. Revision: `ca38b00696aa01c4ba4ae9cd3a0c8ac3a3b8c42c`.

## Image assembly {#packaging}

`device-verified`

### Hardware and dependencies {#packaging-inputs}

- UniXNU build driver \(./unixnu\) and GitHub Actions macos-26 runner

### Configuration {#packaging-configuration}

- scripts/package.sh follows the UniXNU Format 2 packaging contract.
- .github/workflows/macos-build.yml builds the arm64e iPadOS 27.0.1 kernel, MH\_FILESET prelink, UEFI firmware, Turnip/Metal/AppSync runtime, and 161 MiB boot.img.

### Procedure {#packaging-procedure}

- Dispatch .github/workflows/macos-build.yml on GitHub Actions macos-26 and download the liuqin-ipados27-bootimg artifact.

### Development findings {#packaging-findings}

- GitHub Actions macos-26 reproducibly builds the complete arm64e iPadOS 27.0.1 boot.img end-to-end.
- Setting payload.size\_mib=160 keeps the output boot.img at 161 MiB so it can be flashed directly to boot\_a \(192 MiB\) without repacking.

### Completion criteria {#packaging-completion}

- Reproducible CI builds produce a boot.img verified both via fastboot boot and standalone boot\_a flash.

### Current limits {#packaging-limits}

- Requires GitHub Actions macos-26 \(or Apple Silicon macOS with Xcode 26\) for arm64e XNU + MH\_FILESET prelinking.

### Next action {#packaging-next_action}

- Keep CI caches and board.toml size\_mib=160 in sync with upstream UniXNU.

### Evidence {#packaging-evidence}

- `device`: [CI Build \#73 succeeded and its boot.img \(and log=0 160 MiB repack\) booted cleanly on hardware.](https://github.com/menglilongxia/UniXNU-liuqin-ipados27/actions/runs/46781317288)
  Command: <code>Run macos-build.yml (Build #73) and boot/flash resulting boot.img on Xiaomi Pad 6 Pro</code>. Revision: `9ac08a50a0b3f953d1938344d9f751cc77947046`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- UEFI SimpleFbDxe console, XNU panic\_screen=true, BootLog.c reserved UFS log window, and read-only Linux USB NCM log reader

### Configuration {#diagnostics-configuration}

- panic\_screen=true in board.toml \[payload\]; BootLog.c writes structured telemetry slots and msgbuf ring when log=1 is passed.

### Procedure {#diagnostics-procedure}

- Boot with log=1, return to fastboot, boot liuqin-linux-log.img, and run python3 scripts/read-liuqin-log.py --http --out logs.

### Development findings {#diagnostics-findings}

- Read-only Linux USB NCM log puller extracts full SHLOG snapshots and 128 KiB kernel msgbuf without a hardware UART and safely reboots back to fastboot.
- Default daily-driver board.toml sets log=0 to avoid periodic UFS writes; add log=1 when capturing diagnostics.

### Completion criteria {#diagnostics-completion}

- Structured hardware telemetry and kernel message capture verified across 73 builds without hardware UART.

### Current limits {#diagnostics-limits}

- Requires temporarily enabling log=1 in kernel\_args to capture SHLOG.

### Next action {#diagnostics-next_action}

- Maintain read-liuqin-log.py compatibility with upstream UniXNU SHLOG v5.

### Evidence {#diagnostics-evidence}

- `device`: [Captured and decoded liuqin-b73-00000008ea16a815 \(155 slots, 128 KiB msgbuf, 0 errors\).](https://github.com/menglilongxia/UniXNU-liuqin-ipados27/blob/86d5aee951693fc8a873a618b8d608875b4d9bf0/reports/build73-daily-driver.md)
  Command: <code>fastboot boot liuqin-linux-log.img &amp;&amp; python3 scripts/read-liuqin-log.py --http --out logs</code>. Revision: `9ac08a50a0b3f953d1938344d9f751cc77947046`.

</div>
