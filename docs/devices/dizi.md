# Xiaomi Redmi Pad Pro \(dizi\); ruan unverified

[vildangil/UniXNU-Dizi-Ruan](https://github.com/vildangil/UniXNU-Dizi-Ruan)

<div v-pre>

Xiaomi Redmi Pad Pro \(dizi\), SM7435 \(Parrot\). Bring-up stage: CPU, interrupts, timer and GOP framebuffer through Mu-Silicium diziPkg. No hardware boot evidence yet.

Source record: [porting.toml](https://github.com/vildangil/UniXNU-Dizi-Ruan/blob/a7a5c282b6bd721411626bb0bf02b52f2162d7b7/porting.toml), `a7a5c282b6bd721411626bb0bf02b52f2162d7b7`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `device-verified` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `implemented` |
| [Input](#input) | `device-verified` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `planned` |
| [Diagnostics](#diagnostics) | `planned` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- Identify the configuration hardware, resources and existing component interfaces for this board.

### Configuration {#configuration-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for configuration.

### Procedure {#configuration-procedure}

- Follow the configuration stage in the porting guide and record the actual commands.

### Development findings {#configuration-findings}

- feeds.toml previously pinned an SM8550 commit, so status resolved the sm8550 SoC profile; it now pins sm7435-common and status reports soc sm7435.
- board.toml carries the bring-up component set, config fragments, patch series, device tree, Mu-Silicium firmware paths and a 56 MiB payload that fits the 100 MiB boot partition.
- The ADT declares vmm-present = 1: dizi firmware publishes no Apple PMGR and AMFI otherwise panics with 'AMFI: No PMGR?' at ConfigurationSettings.cpp:235.
- 2026-11-15: kernel\_args default to cpus=8 smp=1; \[kernel\] archives add ShengUfs, its KDK-free bindings \(candidate kernel without ShengUfs\), the PMGR bridge and the boot-progress page; \[userdata\] holds the GPT range 0x35a228-0x1d13ffa; ruan's 2.75 GiB window does not fit dizi's UEFI map, and the 1952 MiB window above 4 GiB stops at setconf, so the default window stays.
- 2026-11-17: board.toml adds the RamBlock component and its archives \(component:RamBlock, NativeRamBlock bindings\), packed\_data\_ramdisk = true, \[userdata\] partition = 'unixnu' with the unixnu range, native-ufs-partition=unixnu in kernel\_args, and records the failed memory windows; dizi\_defconfig links build/ram-block/libRamBlock.a.
- 2026-11-18: board.toml adds owned\_memory\_outside\_ranges = 16, owned\_memory\_outside\_reserved \(low bank, HYP Reserved, iomem holes 0x8bab00000+6M and 0x8bcf00000+49M\) and memory-outside=3 in kernel\_args.
- 2026-11-18: board.toml adds GopFramebuffer and AppleKeyStoreState, the keystore and display archive steps, the display and key store boot args \(no -v\) and \[adt.chosen.u32\] display-scale = 2; dizi\_defconfig sets CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY=y and links libKeyStoreProbe.a.
- 2026-11-19: board.toml adds ruan\_touch=1, garnet\_buttons=1, ruan-cpufreq=2, ruan-usbdbg=1, offline-hid-input=1, sheng-touch-hid=1 and sheng-touch-split=1.
- 2026-11-19: board.toml adds ruan=1 and ruan-usbdbg-arena=1 to kernel\_args.
- 2026-11-19: board.toml adds offline-hid-home=1 and drops sheng-touch-split=1.
- 2026-11-19: board.toml adds the ruan port's 13 \[payload\] text\_fixups \(agy-15-11-26: the OS profile's 4, the 21H461 8-bit BGRA display policy and the CoreUI no-GPU fix that stops iconservicesagent crashing through a zeroed GL table\) and \[adt.product.string\] artwork-display-gamut = sRGB; exits fell from about one per 2 s \(iconservicesagent sig11 loop\) to 519 in 628 s.
- 2026-11-19: board.toml adds fb-lowres=1 and data-persist=2 to kernel\_args and sets \[adt.chosen.u32\] display-scale = 1 \(half-resolution drawing, Data in the UFS store\).
- 2026-11-24: board.toml sets ruan-cpufreq=3 \(the ruan port's load governor: busy-share clocks every 16 ms, L3 vote, touch boost, 90 C cap\). Booted: Settings works, copies 11 ms, a little faster; backboardd still crashes \(sig10\) on closing an app.

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.

### Current limits {#configuration-limits}

- Payload memory is the single 2 GiB DDR region0 at 0x80000000 that UniXNU's ADT generator requires; other RAM sizes are not checked.

### Next action {#configuration-next_action}

- Add the root filesystem inputs \(storage driver, userdata root image\).

### Evidence {#configuration-evidence}

- `source`: [unixnu status resolves soc sm7435, profile ipados-17.7.11-21H461 and the dizi patch order](https://github.com/vildangil/UniXNU-Dizi-Ruan/blob/a7a5c282b6bd721411626bb0bf02b52f2162d7b7/board.toml)

## Firmware and boot {#firmware}

`implemented`

### Hardware and dependencies {#firmware-inputs}

- Identify the firmware and boot hardware, resources and existing component interfaces for this board.

### Configuration {#firmware-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for firmware and boot.

### Procedure {#firmware-procedure}

- Follow the firmware and boot stage in the porting guide and record the actual commands.

### Development findings {#firmware-findings}

- Mu-Silicium diziPkg embeds UniXNU, UniXNUDxe, UniXNURamDiskDxe and DarwinBoot; Silicium SEC saves the bootloader x0 \(FDT\) in the entry-argument HOB.
- On dizi the initrd starts with the vendor\_boot LZ4 legacy ramdisk \(0x184C2102\) followed by the FAT32 payload; UniXNURamDiskDxe now skips the LZ4 frames and publishes the payload, so the menu loads \\EFI\\UniXNU\\unixnu.toml.
- The Windows KEP ExitBootServices hook is left out with DISABLE\_KEP; BootShim's image size covers the shim plus the FD.
- Volume and power keys use the PMIC/SPMI reader from the old-ChatGPT branch in diziPkg/Library/UniXNULibDizi; Volume Down timing was shortened and is not yet re-tested.

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- The UEFI vendor binaries in Mu-Silicium Binaries/dizi are documented as Redmi Note 13 Pro 5G firmware.

### Next action {#firmware-next_action}

- Test Volume Down in the menu with the shortened guard.

### Evidence {#firmware-evidence}

- `source`: [DarwinBoot handoff with the green bar observed on dizi on 2026-11-14](https://github.com/vildangil/Mu-Silicium/tree/dizi-bringup)

## CPU and interrupts {#cpu}

`device-verified`

### Hardware and dependencies {#cpu-inputs}

- Identify the cpu and interrupts hardware, resources and existing component interfaces for this board.

### Configuration {#cpu-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for cpu and interrupts.

### Procedure {#cpu-procedure}

- Follow the cpu and interrupts stage in the porting guide and record the actual commands.

### Development findings {#cpu-findings}

- 2026-11-14 on dizi with cpus=1: entry probe showed the blue \(kernel entry\) and magenta \(pre-MMU\) bands, and a reset after MMU-on.
- XNU then panicked at fiq\_context\_init writing CNTP\_CTL\_EL0: the hypervisor traps EL1 physical-timer access. sm7435-virtual-timer-only.patch removes that write.
- With the patch XNU passes arm\_init, IOKit and AMFI and stops at 'Failed to mount root device' \(IOKitBSDInit.cpp:984\), which is expected without a root filesystem.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- Secondary CPUs \(SMP\) are not started or tested; cpus=1 stays the default.

### Next action {#cpu-next_action}

- Test SMP with an explicit cpus=2 run after root mount works.

### Evidence {#cpu-evidence}

- `device`: [XNU reaches 'Failed to mount root device' at IOKitBSDInit.cpp:984 on the panic screen](https://github.com/vildangil/UniXNU-sm7435-common/commit/1765d1bc3601d288f00fa6f7be9b7634b4e10e18)
  Command: <code>fastboot boot out/dizi/ipados-17.7.11-21H461/dizi/boot/boot.img</code>. Revision: `1765d1bc3601d288f00fa6f7be9b7634b4e10e18`.

## Memory and DMA {#memory}

`device-verified`

### Hardware and dependencies {#memory-inputs}

- Identify the memory and dma hardware, resources and existing component interfaces for this board.

### Configuration {#memory-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for memory and dma.

### Procedure {#memory-procedure}

- Follow the memory and dma stage in the porting guide and record the actual commands.

### Development findings {#memory-findings}

- dizi's low DRAM bank has almost no free memory \(diziPkg MemoryMapLib\), so DarwinBoot's window starts in the 0x840000000 run \(UEFI: 0x7AB00000 bytes\).
- 2026-11-17: windows of 0x7A000000, 0x78000000 and 0x40000000 all froze the tablet about one second into BSD \(clock stopped, irq=0\), with or without the Data seed and with ShengUfs DMA kept below 0x850000000. The default 256 MiB window works; launchd's daemons then get jetsam-killed.
- Linux \(OrangeFox, /proc/iomem\) has 0x840000000-0x8baafffff, 0x8bb100000-0x8bcefffff and 0x8c0000000-0x8ffffffff as System RAM, so the larger windows lay in RAM given to HLOS; the 6 MB hole 0x8bab00000-0x8bb0fffff explains only the 0x7A000000 window. The cause of the freeze is open.
- 2026-11-18: dizi-memory-outside.patch \(ruan-memory-outside.patch, unchanged\) with memory-outside=3 adopts the DRAM above the 256 MiB window; board.toml lists 16 outside ranges and keeps out the low bank, HYP Reserved and the two iomem holes. The boot-progress page shows mem=3784M+352xM, about 104 processes run with no jetsam kills, and SpringBoard now crashes with SIGTRAP \(ns 2 code 5\) instead.
- 2026-11-19: package/SmmuBypass.h is the ruan port's current SMMU stream helper, used by the USB debug link \(replacing the sheng-era copy\); dizi's UFS keeps the firmware's mapping \(native-ufs-smmu-reuse=1\).

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- The window itself stays at 256 MiB; windows above it froze the tablet one second into BSD, cause unknown.

### Next action {#memory-next_action}

- Display and key store for SpringBoard; later find why larger DarwinBoot windows freeze.

### Evidence {#memory-evidence}

- `source`: [ruan-memory-outside.patch, unchanged; owned\_memory\_outside\_\* in board.toml](https://github.com/vildangil/UniXNU-Dizi-Ruan/blob/a7a5c282b6bd721411626bb0bf02b52f2162d7b7/patches/xnu/dizi-memory-outside.patch)
- `device`: [2026-11-18: mem=3784M+352xM on the boot-progress page, about 104 processes, no jetsam kills](https://github.com/vildangil/UniXNU-Dizi-Ruan/commit/f4c4e343845807456e71953d062e0d5d32d94ba1)
  Command: <code>fastboot boot boot.img</code>. Revision: `f4c4e343845807456e71953d062e0d5d32d94ba1`.

## Storage and root {#storage}

`implemented`

Components: `ShengUfs`, `VerifiedRoot`, `VirtioMmioBlock`, `RamBlock`, `AppleKeyStoreState`.

### Hardware and dependencies {#storage-inputs}

- Identify the storage and root hardware, resources and existing component interfaces for this board.

### Configuration {#storage-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for storage and root.

### Procedure {#storage-procedure}

- Follow the storage and root stage in the porting guide and record the actual commands.

### Development findings {#storage-findings}

- ShengUfs drives dizi's UFS host \(0x1d84000, SPI 265\) with SMMU stream 0x20 \(native-ufs-stream\). Gunyah blocks the SMMU's GR1 and context banks \(external abort\), so native-ufs-smmu-reuse=1 keeps the firmware's stream-to-bank-2 mapping.
- The GPT read gives userdata at 0x35a228-0x1d13ffa on LUN 0, matching fastboot's partition size.
- DMA straight into caller pages powered the tablet off; native-ufs-zero-copy=0 keeps all DMA in the host buffer.
- With native-ufs-allow-unverified=1 and dizi-ufs-unverified-root.patch the iPadOS 17.7.11 OS volume \(04769D26\) mounts read-only from userdata and launchd starts.
- Without SystemOS launchd stopped at dyld: libSystem.B.dylib is only in the dyld shared cache of the SystemOS cryptex. A DarwinBoot window above 4 GiB \(0x7A000000 at 0x840000000\) stops at setconf with no interrupts.
- 2026-11-16: dizi-systemos-union.patch turns on UniXNU's owner SystemOS union \(XNU\_OWNER\_CACHE\_MOUNT, CACHE\_STARTUP, UNION\_SYSTEMOS\) and boot manifest; ShengUfs answers native\_verified\_block\_volume\_device, root\_authorized and manifest\_sha384 for UFS window volumes only with native-ufs-allow-unverified=1. The SystemOS volume \(8846FE78\) mounts as a read-only union over / and launchd loads.
- mount\(8\) exited 66 on a missing boot-manifest-hash; /chosen now gets one built from placeholder per-volume digests \(SHA-384 of a tag and the UUID\). launchd then runs 17 processes \(fsck, mount, keybagd, usermanagerd, apfs\_boot\_util, seputil and others\) and stops at the critical tzinit: /private/var is read-only \(errno 30\), so there is no Data volume.
- 2026-11-17: writable Data on /private/var. dizi-data-volume.patch turns on the owner Data mount with XNU\_NATIVE\_RAM\_BLOCK; NativeRamBlock \(component RamBlock, KDK-free bindings\) serves the payload's packed Data seed \(make-data-seed.py\), whose APFS volume UUID comes from data-uuid=&lt;UUID&gt;. Without a persistent store a seed above 2 GiB refuses writes \(device is not ready\), and a seed of 512 MB or more hashes every page at start and resets the tablet at setconf; a 128 MB seed works.
- 2026-11-17: dual boot. GPT entry 21 \(userdata, 0x35a228-0x1d13ffa\) was split with sgdisk from an unofficial OrangeFox \(fox\_dizi\) started with fastboot boot: entry 22 unixnu \(0x35a228-0xb5a227, 32 GiB\) keeps the iPadOS root in place, entry 21 userdata \(0xb5a228-0x1d13ffa, 70.9 GiB, original GUIDs\) is Android's. ShengUfs finds the root by name with native-ufs-partition=unixnu. HyperOS 3 boots on the new userdata after fastboot erase userdata and metadata.
- ShengUfs reports each driver stage on the boot-progress page \(ufs: ...\); native-ufs-dma-max=&lt;address&gt; limits the host DMA memory \(off by default\).
- 2026-11-18: AppleKeyStore stand-in \(UniXNU AppleKeyStoreState + package/KeyStoreProbe.cpp from the ruan port, scripts/build-keystore-probe.py\) started before launchd by dizi-keystore-probe.patch with aks=1 offline-key-events=1, for keybagd, init\_data\_protection and usermanagerd. With it and the display, SpringBoard reaches the lock screen.
- 2026-11-19: data-persist=2 with a 16 GiB Data seed \(seed-data-grow.py --gib 16 from data-128m-ruan.dbr\) and data-reset=1 on the first boot: the RamBlock store window at the end of the unixnu partition was accepted and Settings shows 17 GB capacity, 16.88 GB available \(the 128 MB RAM seed had filled to 3.7 MB and daemons crashed\). Later boots keep the store without data-reset.

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory.
- Reads: SCSI capacity, GPT and known blocks are correct; OS/SystemOS windows stay within userdata.
- Root: the configured volume mounts and launchd starts. Persistence: writes survive reboot within the allocated Data region.

### Current limits {#storage-limits}

- The OS and SystemOS volumes are not authenticated, and the boot-manifest-hash is a placeholder, not an Apple manifest digest. Data lives in RAM: 128 MB, lost on reboot.

### Next action {#storage-next_action}

- Keep Data changes in a UFS store inside unixnu \(data-persist\), and hash only nonzero seed pages so a larger Data volume starts.

### Evidence {#storage-evidence}

- `source`: [dizi changes to ShengUfs: stream, SMMU reuse, zero-copy switch, unverified root, unverified volume queries](https://github.com/vildangil/UniXNU-Dizi-Ruan/blob/a7a5c282b6bd721411626bb0bf02b52f2162d7b7/patches/drivers/ShengUfs-dizi.patch)
- `device`: [2026-11-16: SystemOS mount returned; launchd ran 17 processes and stopped at tzinit \(read-only /private/var\)](https://github.com/vildangil/UniXNU-Dizi-Ruan/commit/0d560de946ba7ce41b4687677d3baabca165a677)
  Command: <code>fastboot boot boot.img</code>. Revision: `0d560de946ba7ce41b4687677d3baabca165a677`.
- `device`: [2026-11-17: root from unixnu, Data mount returned, about 85 processes, SpringBoard started; Android boots from the new userdata](https://github.com/vildangil/UniXNU-Dizi-Ruan/commit/357c534a38b3f527fb7736a5d326f81129211a0e)
  Command: <code>fastboot boot boot.img</code>. Revision: `357c534a38b3f527fb7736a5d326f81129211a0e`.

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- The firmware GOP framebuffer: 1600x2560 32-bit at 0xB8000000 \(diziPkg Display Reserved\), the same as ruan's.

### Configuration {#display-configuration}

- CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY=y; \[kernel\] archives build-gop-legacy-display.py; components GopFramebuffer.

### Procedure {#display-procedure}

- Follow the display stage in the porting guide and record the actual commands.

### Development findings {#display-findings}

- 2026-11-18: GopFramebuffer NativeLegacyDisplay is bound to the original IOMobileFramebufferLegacy \(21H461\) by scripts/build-gop-legacy-display.py and package/LegacyDisplayProbe.cpp, both from the ruan port \(commit 5ce47b1, display path only\), with ruan's gopfb-vsync-poll, gopfb-fb-wc and gopfb-retire-transfer fixes. Every pinned address and instruction matched dizi's kernel.
- Boot args offline-mobile-graphics-load, offline-legacy-register/phase=4/gop/pm/validate/transfer/cpu-present, vsync=60 and fb-wc=1; no -v, which makes the console text mode so backboardd never presents. /chosen display-scale 2.
- 2026-11-18 on the tablet: backboardd drew the Apple logo, then the lock screen; 5765 frames copied, all accepted \(sw a5765 r0\), 12-30 ms per copy. SpringBoard then restarted \(spinner\).
- 2026-11-19: with the full ruan sync the lock screen shows the date, time and battery, SpringBoard stays up \(SB x1\); PosterBoard crashes \(NSInternalInconsistencyException\), so the background is black.
- 2026-11-19: the ruan port's SY7758 backlight driver \(RuanBacklight.cpp, GENI I2C\) is built and started by the display probe; its effect on dizi is not observed yet.
- 2026-11-19: every frame waited 5 s in IOMobileGraphicsFamily swap\_wait\_gated \('CommandWake didn't happen even after 5 seconds ... cancelling swaps'\), which then calls slot 345. build-gop-legacy-display.py now declares slot 345 as cancelSwapsAfterTimeout and builds GopFramebuffer with NATIVE\_LEGACY\_CANCEL\_SWAPS=1 \(it was a guarded leaf\), and scripts/patch-iomfb-swap-wait.py turns the 5000 ms deadline \(the one mov w8,\#5000 followed by its verified 21H461 sequence, file offset 0x27f40c8\) into 33 ms in a copy of kernel.macho for unixnu build payload --kernel. On the tablet copies take 13 ms \(28 ms at most\), every accepted swap retires and Settings opens; the earlier image drew 1115 frames in 6131 s.
- 2026-11-19: fb-lowres=1 \(package/gopfb-zz-lowres.patch\) reports 800x1280 to the family and copies each frame pixel-doubled to the 1600x2560 GOP; display-scale is 1, so the layout stays 800x1280 points. On the tablet the UI is faster and smoother; direct scanout, the GPU offer and half-float frames are off in this mode.
- 2026-11-24: package/RuanBacklightSvc.cpp \(ruan 2026-11-21\) is built as a late object with GeniI2c.c: the AppleARMBacklight-conforming service libEDR needs \(ruan's cause of the 5 s per-frame stall\). On dizi it starts, but the brightness slider does not change the panel yet.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- CPU copy only \(no GPU\); the swap still ends by its \(now 33 ms\) timeout because the GOP display has no swap-complete interrupt.

### Next action {#display-next_action}

- Port the Adreno 710 GPU \(ruan agy-15-11-26\): firmware from /vendor/firmware, then Metal through Turnip.

### Evidence {#display-evidence}

- `source`: [binds NativeLegacyDisplay to the original IOMobileFramebufferLegacy; 50 pinned checks pass at build](https://github.com/vildangil/UniXNU-Dizi-Ruan/blob/a7a5c282b6bd721411626bb0bf02b52f2162d7b7/scripts/build-gop-legacy-display.py)

## Input {#input}

`device-verified`

### Hardware and dependencies {#input-inputs}

- Identify the input hardware, resources and existing component interfaces for this board.

### Configuration {#input-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for input.

### Procedure {#input-procedure}

- Follow the input stage in the porting guide and record the actual commands.

### Development findings {#input-findings}

- UniXNU menu: Volume Up, Volume Down and Power work through the PMIC/SPMI key reader in Mu-Silicium diziPkg/Library/UniXNULibDizi \(from the old-ChatGPT build\). Each press must be held about one second \(2026-11-15\).
- No touch or button input in XNU yet.
- 2026-11-19: the ruan port's HakiOS NT36532 touch driver \(RuanTouch.c, hakios.novatek\_ruan.h\) runs with ruan\_touch=1 and dizi's BOE firmware \(novatek\_ts\_fw\_boe.bin, the same panel as ruan: xiaomi n83 35 02 0a cphy nt36532 boe; scripts/make-touch-fw-header.py, kept out of git\). The controller reports \(tp305, raw coordinates\), but without offline-hid-input=1 the HID publisher stays at stage 0 \(hid0\), so iPadOS gets no touches; the args are added.
- garnet\_buttons=1 \(RuanButtons.c, PMIC power and volume keys\) works in iPadOS: the bottom banner counts presses.
- 2026-11-19: Android names dizi's keys: pmic\_pwrkey \(power\), pmic\_resin \(KEY\_VOLUMEDOWN, PMK8350 PON RESIN, register 0x1310 bit 6\) and gpio-keys \(KEY\_VOLUMEUP\); the same as ruan's driver reads. Volume Down stays silent in iPadOS: RESIN may read as held at start, which RuanButtons.c ignores until it sees a release.
- 2026-11-19: ruan=1 is required: without it RuanButtons.c switches PM6150L GPIO3 for garnet's touch supply, which on this tablet \(as on ruan\) is the display panel's external VDD. With offline-hid-input=1 the HID publisher starts \(hs3\) but no touch reaches it \(hid0, result -1\).
- 2026-11-19: touch works in iPadOS. Two switches were missing: offline-hid-home=1 \(HidInputProbe.cpp only allocates the HID device with it; without it hs3 but no device\) and dropping sheng-touch-split=1 \(the opt-in separate digitizer device: touches never reached iPadOS, hid0, as NativeHidInput only sends once Apple's IOHIDEventDriver has attached\). One device with keyboard and digitizer collections \(sheng-touch-hid=1\) is the arrangement NativeHidInput.cpp calls proven on hardware.
- 2026-11-24: RuanInput.c, RuanInputShim.h, RuanTouch.c, RuanButtons.c and hakios.novatek\_ruan.h updated to the ruan port's agy-15-11-26 versions \(interrupt-driven touch, screen power state for the governor and backlight\); touch and buttons still work on dizi.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- Volume Down in iPadOS not confirmed yet; UEFI menu keys need a long hold.

### Next action {#input-next_action}

- Check Volume Down and the volume overlay in iPadOS; shorten the UEFI menu key filter.

### Evidence {#input-evidence}

- `source`: [Menu keys confirmed on dizi 2026-11-15](https://github.com/vildangil/Mu-Silicium/tree/main/Platforms/Xiaomi/diziPkg/Library/UniXNULibDizi)
- `device`: [2026-11-19: touch works in iPadOS on the lock screen](https://github.com/vildangil/UniXNU-Dizi-Ruan/commit/af3de3d5944af69e219cc2fc54fbf2f5edbe1c68)
  Command: <code>fastboot boot boot.img</code>. Revision: `af3de3d5944af69e219cc2fc54fbf2f5edbe1c68`.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Identify the gpu hardware, resources and existing component interfaces for this board.

### Configuration {#gpu-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for gpu.

### Procedure {#gpu-procedure}

- Follow the gpu stage in the porting guide and record the actual commands.

### Development findings {#gpu-findings}

- 2026-11-19: the ruan port's Adreno 710 headers \(AdrenoHfi.h, RuanA710\*.h, RuanGmu\*.h, RuanGpuPowerBoard.h, UsbDebugGpu.h\) are copied because the USB debug link and display probe include them; the GPU code itself \(RuanGpuPower.c, AdrenoHfi.c\) is not built on dizi, needs Qualcomm's GPU firmware and is experimental on ruan. BootProgressRuanStubs.c answers its entry points with 'not ready'.
- 2026-11-19: tools/gpu-prep.sh checks the host tools for the Mesa/Turnip and metal2vulkan builds \(MacPorts\) and copies the Adreno 710 firmware named in the ruan port \(a710\_sqe.fw, gmu\_gen70000.bin, a710\_zap.mdt/.bNN\) from Android into .cache/gpu-fw. On this Mac rust, glslang, py312-mako and py312-yaml are missing.
- 2026-11-24: gpu-prep.sh reads /vendor/firmware without root \(world-readable on dizi\) and copied all 7 files: a710\_sqe.fw 36308 bytes, gmu\_gen70000.bin 57272, a710\_zap.mdt 4044, .b00 148, .b01 1948, .b02 3896, .mbn 12088.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- Hardware inputs and implementation are pending for dizi.

### Next action {#gpu-next_action}

- Inventory the required gpu inputs before implementation.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Identify the network hardware, resources and existing component interfaces for this board.

### Configuration {#network-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for network.

### Procedure {#network-procedure}

- Follow the network stage in the porting guide and record the actual commands.

### Development findings {#network-findings}

- 2026-11-19: package/RuanWifiProbe.h is the ruan port's Wi-Fi status header, included by its boot-progress page; dizi does not build the probe \(ruan's review: a status stub\). Wi-Fi is not started.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### Current limits {#network-limits}

- Hardware inputs and implementation are pending for dizi.

### Next action {#network-next_action}

- Inventory the required network inputs before implementation.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Identify the audio hardware, resources and existing component interfaces for this board.

### Configuration {#audio-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for audio.

### Procedure {#audio-procedure}

- Follow the audio stage in the porting guide and record the actual commands.

### Development findings {#audio-findings}

- 2026-11-19: package/RuanAudioProbe.h is the ruan port's audio status header, included by its boot-progress page; dizi does not build the probe \(ruan's review: a status stub that touches no hardware\). Audio is not started.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- Hardware inputs and implementation are pending for dizi.

### Next action {#audio-next_action}

- Inventory the required audio inputs before implementation.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- Identify the power hardware, resources and existing component interfaces for this board.

### Configuration {#power-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for power.

### Procedure {#power-procedure}

- Follow the power stage in the porting guide and record the actual commands.

### Development findings {#power-findings}

- 2026-11-19: the ruan port's fuel-gauge battery \(RuanBattery.c, HakiosBattery.cpp, PM7250B\) publishes an IOPMPowerSource; the lock screen shows the battery level \(81 %\). ruan-cpufreq=2 \(RuanCpuFreq.c\) votes 1958/2400 MHz.
- When iPadOS went to sleep, XNU panicked restarting a core \(cpu 1 failed to start @processor.c:774\). scripts/seed-data-ruan-prefs.py writes ruan's no-dim, no-lock-on-AC and no-idle-sleep preferences and 18 disabled launchd jobs into the Data seed; with it the screen stays on.
- 2026-11-24: RuanCpuFreq.c, RuanInput.c, RuanTouch.c, RuanButtons.c, hakios.novatek\_ruan.h and GeniI2c.c taken from ruan agy-15-11-26 \(no dizi edits in them\); ruan\_idle\_wfi\_sleep\_us is a stub, dizi has no ruan-idle-wfi.patch.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- CPU cores cannot be restarted after sleep, so sleep is turned off in the Data seed.

### Next action {#power-next_action}

- Find why a core does not come back after sleep \(PSCI CPU\_ON under Gunyah\).

### Evidence {#power-evidence}

- `source`: [ruan fuel gauge; battery level on the lock screen 2026-11-19](https://github.com/vildangil/UniXNU-Dizi-Ruan/blob/a7a5c282b6bd721411626bb0bf02b52f2162d7b7/package/RuanBattery.c)

## Image assembly {#packaging}

`planned`

### Hardware and dependencies {#packaging-inputs}

- Identify the image assembly hardware, resources and existing component interfaces for this board.

### Configuration {#packaging-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for image assembly.

### Procedure {#packaging-procedure}

- Follow the image assembly stage in the porting guide and record the actual commands.

### Development findings {#packaging-findings}

- The kernel links ShengUfs with patches/drivers/ShengUfs-dizi.patch applied in drivers/ShengUfs; the patch now also carries the unverified volume queries for the SystemOS union \(2026-11-16\).
- The boot image is a 60.5 MB boot.img with the 56 MiB FAT payload after the LZ4 vendor ramdisk; it fits the 100 MiB boot partition and is only started with fastboot boot.
- 2026-11-17: the ShengUfs patch adds stage markers, native-ufs-dma-max and native-ufs-partition; package/BootProgressRuanStubs.c adds ml\_static\_mfree\_prepare for NativeRamBlock's weak import.
- 2026-11-18: dual boot from slot b. All slot-b firmware equals slot a \(sha256 per partition, OrangeFox\); boot\_b holds the UniXNU image and vbmeta\_b has verification off. fastboot set\_active b boots UniXNU. With boot\_b at one retry and not successful the bootloader boots it once and falls back to slot a \(Android\) on the next reboot.
- 2026-11-18: recovery\_a cannot start UniXNU: the bootloader drops to fastboot for a recovery image with its own kernel, also with stock os\_version \(stock recovery has no kernel\).
- dualboot/ksu-module is a KernelSU module whose Action runs the one-shot switch: bootctl \(AOSP, HIDL boot@1.2, bundled because HyperOS has none\) makes slot b active, sgdisk sets boot\_b to one retry, it checks the flags read 000F and otherwise switches back to slot a. Tested on HyperOS 3 with the Caramel v2 kernel \(KernelSU 3.3.0\): iPadOS once, then Android.
- 2026-11-18: patches/xnu/series adds dizi-memory-outside.patch \(ruan-memory-outside.patch from the ruan port, unchanged; it applies cleanly after the dizi patches\).
- 2026-11-18: patches/xnu/series adds dizi-keystore-probe.patch \(regenerated against dizi's tree; the ruan patch's context is its RAM-root code\).
- 2026-11-19: scripts/seed-data-ruan-prefs.py \(run as root\) adds ruan's Data preferences and disabled jobs to a packed seed; scripts/make-touch-fw-header.py builds the touch firmware header in .cache/hakios-fw.
- 2026-11-24: seed-data-ruan-prefs.py disables 61 launchd jobs \(ruan's 59 of 2026-11-23 plus ours\); data-16g-ruan2.dbr booted with data-reset=1.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- Hardware inputs and implementation are pending for dizi.

### Next action {#packaging-next_action}

- Inventory the required image assembly inputs before implementation.

### Evidence {#packaging-evidence}

Collect evidence using the next action.

## Diagnostics {#diagnostics}

`planned`

### Hardware and dependencies {#diagnostics-inputs}

- Identify the diagnostics hardware, resources and existing component interfaces for this board.

### Configuration {#diagnostics-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for diagnostics.

### Procedure {#diagnostics-procedure}

- Follow the diagnostics stage in the porting guide and record the actual commands.

### Development findings {#diagnostics-findings}

- 2026-11-17: package/BootProgressRuanStubs.c gains ml\_static\_mfree\_prepare \(returns false: the loader keeps the Data seed pages\), which NativeRamBlock weak-imports and the static kernel link needs.
- 2026-11-18: BootProgressRuanStubs.c drops its arm\_vm\_outside\_\* and ml\_outside\_memory\_\* stand-ins; dizi-memory-outside.patch defines them, so the page shows the adopted outside memory \(mem=...+...M\).
- 2026-11-18: the native\_legacy\_\* stand-ins leave BootProgressRuanStubs.c; LegacyDisplayProbe.cpp and NativeLegacyDisplay define them, and the bottom banner shows copies, swaps and vsync.
- 2026-11-19: the ruan port's board code is synced \(scripts/build-boot-progress-ruan.py\): its current boot-progress page, crash banner \(BootFaultProbe.c\), boot reset \(BootReset.c\), touch, buttons, battery, backlight, CPU frequency, HID publisher and USB debug link. Left out: its RAM root, the Adreno 710 bring-up \(needs Qualcomm firmware\) and the Wi-Fi/audio status stubs; BootProgressRuanStubs.c stands in for them. The USB debug link runs \(usb e2829 r1110\) but the Mac never configures it \(c0\).
- 2026-11-19: the USB debug link works with ruan-usbdbg-arena=1 \(dizi switch in UsbDebugCdc.cpp\): DMA from the low-bank arena 0x80D00000 instead of an allocation in high memory. Without it the Mac reset the port about 1,400 times and never configured it \(usb r1424 c0\), as if the firmware's mapping of the USB stream covered only the low bank \(as on ruan, where the allocation failed and the arena was used\). The tablet enumerates as /dev/cu.usbmodemRUANDBG011 and answers tools/ruan-usbdbg.py; the link then dropped after the first command \(usbA c0\). dizi's ramoops is also 0x80D00000+2M \(Android's mtdoops\), so the first output replays Android's last log.
- 2026-11-19: over USB the kernel log arrives \(tools/ruan-usbdbg.py dmesg, CRC checked\) after a fastboot boot, but the link drops within minutes. Booted from slot b the controller sees no bus at all \(usbA e0 r0 c0\), even with the UEFI starting Qualcomm's USB function controller \(Mu-Silicium diziPkg UniXNULibDizi DiziUsbStart\): Xiaomi's fastboot leaves more set up than StartController.
- 2026-11-24: BootProgressRuanStubs.c adds ruan\_idle\_wfi\_sleep\_us, which the updated RuanInput.c writes for ruan's opt-in idle-WFI patch that dizi does not carry.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- Hardware inputs and implementation are pending for dizi.

### Next action {#diagnostics-next_action}

- Inventory the required diagnostics inputs before implementation.

### Evidence {#diagnostics-evidence}

Collect evidence using the next action.

</div>
