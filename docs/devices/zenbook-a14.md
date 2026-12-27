# ASUS Zenbook A14 UX3407QA \(Snapdragon X Plus X1P42100, Adreno X1-45\)

[Ozymadias878/UniXNU-Zenbook](https://github.com/Ozymadias878/UniXNU-Zenbook)

<div v-pre>

ASUS Zenbook A14 UX3407QA \(Snapdragon X Plus X1P42100, Adreno X1-45, 16 GB\). macOS 27.3 starts from an external USB drive through the stock UEFI and runs the desktop on the GPU with keyboard, touchpad, Wi-Fi, speakers, headphones, microphones, HDMI, brightness, battery level, fan control and sleep. A mouse works in the USB-A port and behind a hub in the second USB-C port.

Source record: [porting.toml](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/porting.toml), `d72540d7e9bc065636b1746a27d5e9fc47dd3a2b`.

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
| [usb-ports](#usb-ports) | `implemented` |
| [hdmi](#hdmi) | `device-verified` |
| [internal-drive](#internal-drive) | `implemented` |
| [bluetooth](#bluetooth) | `implemented` |
| [camera](#camera) | `planned` |
| [Power](#power) | `device-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |
| [Image assembly](#packaging) | `device-verified` |

## Configuration {#configuration}

`device-verified`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- Hardware read from the running Windows of a UX3407QA \(UEFI UX3407QA.315\): X1P42100, 8 cores, 16 GB, 1920x1200 OLED.
- Linux device trees hamoa.dtsi, purwa.dtsi and x1-asus-zenbook-a14.dtsi.
- UniXNU at commit 6f346bb4616a5e04e97f7d8fbc5d6a301fb2e7f4 \(ccmd16/UniXNU\), which contains the arm64e macOS 27.3 profile this board selects.

### Configuration {#configuration-configuration}

- board.toml: schema\_version 2, soc\_source sm8750 for the shared Oryon support, os\_profile macos-27.3-26C5035r, defconfig zenbook\_a14\_macos\_defconfig.
- CPU and GPU use 4 KiB pages. The Oryon cores of this chip have no 16 KiB granule.
- feeds.toml pins the SoC and the Sm8550Platform kit. unixnu.lock pins the twelve Git sources that unixnu fetch resolves.
- patches/xnu/purwa-series is applied before the macOS series, patches/xnu/series after it.

### Procedure {#configuration-procedure}

- Run ./unixnu defconfig zenbook\_a14\_macos\_defconfig -D ../UniXNU-zenbook-a14 from the UniXNU checkout.
- Run ./unixnu fetch and ./unixnu status --json. Expected: the commits of unixnu.lock.
- Run scripts/package.sh --check --no-deps in this repository. Expected: "check done: 180 patches".
- Read https://unixnu.com/porting/device-repository before changing board.toml or feeds.toml.

### Development findings {#configuration-findings}

- The components are those of UniXNU-yoga-slim7x, the X1E-78-100 port this repository started from. Results recorded there are not results for this board.
- Setup Assistant asks AppleKeyStore for the volume identity status \(selector 84, command 0x1a\). Every error except "unsupported mode" makes it show "Manually Reformatted Disk Detected", so the software key store returns that error.
- Setup Assistant does not finish without a Secure Enclave. tools/make-account-addon.py therefore writes a local account, the setup marker and automatic login into the runtime addon. The kernel writes these files to the Data volume at the first start.
- The UniXNU device index uses board.description as the title of the device page, so it holds the model and the chips only.
- UI scale is 1. A scale of 2 gives 960x600 points on this 1920x1200 panel.

### Completion criteria {#configuration-completion}

- unixnu status shows the profiles, sources and patch order above.
- The resulting image starts macOS on the laptop.

### Current limits {#configuration-limits}

- One laptop has run this configuration.
- Touch ID and other functions that need the Secure Enclave are not available.

### Next action {#configuration-next_action}

- Move to the current UniXNU main branch and compare unixnu status --json before and after.

### Evidence {#configuration-evidence}

- `device`: [The image with 180 patches starts all 8 cores and the desktop.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [macOS starts with this configuration, runs for 8.5 minutes and shuts down.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `device`: [macOS 27.3 \(26C5035r\) starts with this configuration, runs for 20.5 minutes and shuts down.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.
- `source`: [Source pins written by unixnu fetch at UniXNU 6f346bb4616a5e04e97f7d8fbc5d6a301fb2e7f4.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/unixnu.lock)

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- The laptop's own ARM64 UEFI, version UX3407QA.315. No firmware volume is built or flashed.
- An external USB drive with a GPT, a FAT32 EFI partition and an exFAT data partition.
- Firmware files listed in proprietary-files.txt.

### Configuration {#firmware-configuration}

- board.toml \[payload\]: loader "payload", volume ZENA14, 200 MiB.
- UniXNU.efi reads unixnu.toml from the EFI partition and starts DarwinBoot, which tools/patch-darwinboot-el2.py changes to accept entry at EL2.
- Secure Boot is off.

### Procedure {#firmware-procedure}

- Turn Secure Boot off in the UEFI settings.
- Choose the USB drive in the one-time boot menu. Expected: loader text, then a progress bar.
- When the loader stops, photograph the last line. The log on the drive does not exist yet at that point.

### Development findings {#firmware-findings}

- Secure Boot is enabled as shipped. The loader is not signed, so UEFI refuses it until Secure Boot is off.
- UEFI enters the loader at EL2 and XNU runs at EL1. The patched DarwinBoot makes this transition.
- The APSS watchdog at 0x17410000 belongs to the part of hamoa.dtsi that Purwa keeps.
- A wrong CPU subtype on the kernel entry of the prelinked file makes the loader stop with "Load Error". patches/linux-host/unixnu-linux-arm64e.patch sets the right one for Linux builds.
- The device tree has a bluetooth node for the UART at 0xa98000. The loader passes it on; the driver checks that it is there.

### Completion criteria {#firmware-completion}

- UEFI starts the loader from USB.
- DarwinBoot starts XNU at EL1 with the framebuffer and the memory map.

### Current limits {#firmware-limits}

- One UEFI version \(315\) is tested.
- macOS starts from external USB only. The internal NVMe is not used.

### Next action {#firmware-next_action}

- Record the UEFI version and the result when another UX3407QA starts the drive.

### Evidence {#firmware-evidence}

- `device`: [UEFI UX3407QA.315 starts the loader and the kernel from the USB drive.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`, `ArmDTPlatform`.

### Hardware and dependencies {#cpu-inputs}

- Linux device trees hamoa.dtsi, purwa.dtsi and x1-asus-zenbook-a14.dtsi.
- MPIDR affinities 0x0 to 0x300 and 0x10000 to 0x10300.
- Generic timer at 24 MHz, GICv3, PSCI.

### Configuration {#cpu-configuration}

- dts/zenbook\_a14.dts lists 8 CPUs in 2 clusters.
- patches/armcpu/purwa-8-cpu.patch sets 8 slots and the online mask 0xff.
- Boot arguments: smp=1, armcpu-self-ipi=1, timebase-hz=24000000.

### Procedure {#cpu-procedure}

- From the UniXNU checkout, build and pack as in docs/linux-build.md \(Linux\) or run tools/build-on-mac.sh esp \(Mac\).
- Write the drive with tools/make-usb.ps1 and start from it as in docs/first-boot.md. Expected: the desktop.
- Decode kernel-boot-log.bin with tools/read-yoga-boot-log.py and search for "Yoga SMP". Expected: up=0xff timer=0xff ipi=0xff.

### Development findings {#cpu-findings}

- The development kernel panics when a device register takes more than 500 us to answer. A release kernel does not. a14-slow-registers.patch removes this panic.
- Purwa has two of the three CPU clusters of Hamoa. purwa.dtsi deletes cluster 2.
- XNU keeps the UniXNU limits of 8 CPUs and 2 clusters, so no larger CPU mask is needed.
- All 8 cores report timer interrupts and IPIs 11.7 s after the kernel starts. PSCI starts them at 0.35 s.
- During a sleep 7 cores are off \(PSCI CPU\_OFF\). All 8 run again after it.
- The Bluetooth driver runs on one thread that is bound to no core. Its UART interrupt is SPI 806.

### Completion criteria {#cpu-completion}

- All 8 cores are online with working timers and IPIs, also after a sleep.

### Current limits {#cpu-limits}

- CPU frequency is the one the firmware selects. The port does not change it.

### Next action {#cpu-next_action}

- Read the CPU performance domains and record which frequency each cluster runs at under load.

### Evidence {#cpu-evidence}

- `device`: [up=0xff timer=0xff ipi=0xff; no core failure after two sleeps.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `device`: [up=0xff timer=0xff ipi=0xff; no core failure after a sleep.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## Memory and DMA {#memory}

`device-verified`

### Hardware and dependencies {#memory-inputs}

- 14 GiB of DRAM at 0x880000000 to 0xbffffffff.
- Fragmented low DRAM between 0x815a0000 and 0xfacfffff.
- Linux device trees hamoa.dtsi, purwa.dtsi and x1-asus-zenbook-a14.dtsi.

### Configuration {#memory-configuration}

- board.toml \[payload.adt\]: owned\_memory\_size 0x380000000, owned\_memory\_excluded\_ranges 512, owned\_memory\_outside\_ranges 64.
- patches/xnu/a14-aperture-below-kernel.patch, a14-installed-memory.patch, a14-gpu-carveout.patch and a14-wifi-memory.patch.

### Procedure {#memory-procedure}

- Run the memory test of docs/linux-build.md in QEMU with 18 GB. Expected: "Yoga pool test: pages=786432 bad=0".
- Write the drive with tools/make-usb.ps1 and start from it as in docs/first-boot.md. Expected: the desktop.
- Decode kernel-boot-log.bin with tools/read-yoga-boot-log.py and search for "memory outside the span". Expected: 0 refused.

### Development findings {#memory-findings}

- The kernel owns the 14 GiB bank directly. The physical aperture is placed below the kernel image to make room for it. The bootstrap tables map the first 6 GiB only.
- Free low memory is adopted page by page: 323328 pages, 0 refused. The kernel can therefore not allocate a large contiguous block there. 64 MiB at 0x91800000 are reserved before the VM starts, because the Wi-Fi chip needs contiguous memory below 4 GiB.
- hw.memsize is rounded up to 16 GB, the installed size.
- A 4 KiB process has 512 GiB of address space. XNU reserves 64 to 448 GiB of it for the Apple GPU, so the WebKit web page process finds no 64 GiB block aligned to 64 GiB and stops. a14-gpu-carveout.patch releases the range. The Adreno driver does not use it.
- The Bluetooth driver asks for no contiguous memory and none below 4 GB, because its UART moves bytes through the FIFOs.

### Completion criteria {#memory-completion}

- XNU owns the high bank and adopts the free memory outside it.
- Free memory stays stable during use.

### Current limits {#memory-limits}

- The size and the ranges are those of the 16 GB model.

### Next action {#memory-next_action}

- Record the Yoga memory lines of a run of several hours.

### Evidence {#memory-evidence}

- `device`: [306960 pages adopted, 0 refused, 64 MiB reserved for Wi-Fi and 64 MiB for HDMI.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `device`: [323328 pages adopted, 0 refused, 64 MiB reserved for Wi-Fi. 5551 MB free after 20 minutes.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## Storage and root {#storage}

`device-verified`

Components: `ShengUfs`, `RamBlock`, `VerifiedRoot`, `VirtioMmioBlock`.

### Hardware and dependencies {#storage-inputs}

- USB-C controllers at 0x0a600000 \(port 0, nearest the hinge\) and 0x0a800000 \(port 1\).
- A USB drive of at least 32 GB.
- Mac-made seeds: an empty ISC container and an empty Data volume \(tools/mac-seeds\).

### Configuration {#storage-configuration}

- Boot argument a14-usb-port=0 or 1 selects the controller. make-usb.ps1 -UsbPort sets it.
- mac-data.bin on the drive holds the saved blocks of the Data volume.
- a14-usb-tune=0 disables the transfer tuning. a14-ephemeral=1 reports the storage as ephemeral.

### Procedure {#storage-procedure}

- Build the host tests and run them: g++ -std=c++20 -pthread -O1 -I package/yoga-usb tests/yoga-data-store.cpp -o /tmp/store &amp;&amp; /tmp/store. Expected: "Data store power loss PASS".
- In an administrator PowerShell run .\\make-usb.ps1 -DiskNumber N. Expected: the script ends with the first 12 digits of the manifest hash.
- Decode kernel-boot-log.bin with tools/read-yoga-boot-log.py and search for "Yoga Data". Expected: failed 0, read errors 0.
- Run check-mac-data.ps1 in Windows to check the saved volume. It only reads the drive.

### Development findings {#storage-findings}

- The signed System, SystemOS and App volumes are read from a raw image on the exFAT partition. Their signatures and the root hash are checked.
- The Data volume is a seed image plus the changed pages. YogaDataStore.h writes changed pages to free blocks of mac-data.bin and activates them with a new superblock. After a power loss the previous complete state is used.
- A page that was written while a save was in progress could keep its old block. Two pages then owned one block. The map is now marked again for the next save, and damaged files are repaired at the start.
- Saves start at 16 MiB of changed pages and writers wait at 32 MiB. With larger limits one save took 11 s, and Control Center stopped responding while the audio server waited for it.
- Dropping the controller's receive threshold \(GRXTHRCFG\) raises 64 KiB reads from 93 to 184 MB/s. package/yoga-usb/A14UsbTune.h measures each setting at the start and keeps those that help.
- With hw.ephemeral\_storage=1 usermanagerd aborts at every request and the login takes 20 s longer. a14-kept-data.patch reports 0 when mac-data.bin is present.
- The Yoga Slim 7x starts from the controller at 0x0a000000. On the A14 that controller feeds the HDMI bridge.
- The Bluetooth firmware is read from the Data volume, below /private/var/ngpu/firmware/qca, once that volume is there. Nothing is written.
- The Bluetooth connection lines go to the same boot log on the USB drive, at most 600 in a start, and one more for each pause of the searches.

### Completion criteria {#storage-completion}

- The signed volumes mount from USB.
- Files and settings are present after a restart.

### Current limits {#storage-limits}

- The internal NVMe is not used.
- The USB-A port cannot hold the boot drive.
- Free space for macOS is the free space of the USB drive, at most 64 GB.

### Next action {#storage-next_action}

- Measure the save time on a USB SSD.

### Evidence {#storage-evidence}

- `device`: [2674 saves to the USB drive with 0 failures and 0 read errors.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-44.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `2c9a69cbd6f72aa1bfc4a72f8a59a92ffdf41aed`.
- `device`: [1342 saves to the USB drive with 0 failures and 0 read errors.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [1208 saves to the USB drive with 0 failures and 0 read errors.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [2194 saves in 8.5 minutes, 0 failed, 24 ms on average, 2.7 s at most.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `device`: [Volumes mounted from USB. 3496 saves, 0 failed, 43 ms on average, 2.8 s at most.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- UEFI GOP framebuffer, 1920x1200.
- Panel Samsung ATNA40CT06, 14.0 inch, on DisplayPort controller 3 \(0x0aea0200\).
- Linux device trees hamoa.dtsi, purwa.dtsi and x1-asus-zenbook-a14.dtsi.

### Configuration {#display-configuration}

- GopFramebuffer, built by scripts/build-yoga-display.py.
- board.toml \[adt.product.u32\]: partially-occluded-display, has-round-cornered-mac-display and artwork-device-subtype are 0.
- a14-backlight=1 enables brightness, 2 only reads the panel, 0 disables it.

### Procedure {#display-procedure}

- Run the display test of docs/linux-build.md in QEMU. Expected: "Yoga swap test: pictures PASS".
- Run python3 tests/yoga-picture.py SCREEN.ppm on the QEMU screenshot. Expected: 0 wrong pixels.
- Write the drive with tools/make-usb.ps1 and start from it as in docs/first-boot.md. Expected: the desktop.
- Decode kernel-boot-log.bin with tools/read-yoga-boot-log.py and search for "Yoga FB rate".

### Development findings {#display-findings}

- The built-in panel and the HDMI screen are two separate displays for WindowServer. YogaDisplay.cpp starts the HDMI driver after the panel \(see the hdmi area\).
- Scanout uses the framebuffer that UEFI set up. YogaPresenter.h copies each WindowServer picture to it with four threads after the GPU has finished. A copy takes 3 ms.
- Copies start in step with the panel refresh, so moving windows show no tearing.
- WindowServer renders in Metal format 550. The Metal bundle stores it as BGRA8, because BGR10A2 has 2 bits of alpha and shows steps in shadows.
- A scaled display mode makes WindowServer render at another size and expects the hardware to scale. A14Scale.h scales in the copy threads with bilinear filtering.
- The OS profile describes a MacBook Pro with a camera housing. All three product values above must be 0 to remove the housing and the area reserved for it.
- The account addon has a display override for vendor 610, product 756e6b6e, which offers 1280x798, 1440x898 and 1600x998 points at two pixels per point.
- Brightness is set in the panel's DPCD registers over the AUX channel. A14Backlight.cpp publishes an AppleARMBacklight. The nits values are the panel specification.
- The Bluetooth driver starts from the display driver, after Wi-Fi. The display test passes in QEMU with it on.

### Completion criteria {#display-completion}

- Kernel text and the desktop show with the right colors.
- Brightness changes with the slider and the keys.
- All text sizes fill the panel.

### Current limits {#display-limits}

- The panel runs at the refresh rate and resolution of UEFI.
- Each picture is copied. Direct scanout is not implemented.

### Next action {#display-next_action}

- Program the display controller so that it reads WindowServer's surface directly.

### Evidence {#display-evidence}

- `device`: [macOS starts to the desktop on the built-in panel, and the brightness changes without errors.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-44.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `2c9a69cbd6f72aa1bfc4a72f8a59a92ffdf41aed`.
- `device`: [macOS starts to the desktop on the built-in panel and on an HDMI screen.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [macOS starts to the desktop on the built-in panel and on an HDMI screen.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [Desktop on the panel, brightness level set without a fault, up to 55 pictures per second.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## Input {#input}

`device-verified`

### Hardware and dependencies {#input-inputs}

- Keyboard: HID over I2C on i2c8, address 0x15, GPIO 67.
- Touchpad: PixArt 093A:3011, HID over I2C on i2c0, address 0x15, GPIO 3.
- Lid switch: GPIO 92.
- Keyboard light: feature report 0x5a of the keyboard, d0 8f 01 to start and ba c5 c4 with a level of 0 to 3, measured under Linux on a UX3407QA by brittosaji19/asus-zenbook-a14-linux \(fixes/fnkeys\).

### Configuration {#input-configuration}

- a14-input=1 enables the driver, 2 runs the simulated devices for QEMU, 0 disables it.
- a14-keyboard-light=0 leaves the keyboard's light alone, and F4 is F4. Without the argument it is on.
- Both buses run at 400 kHz in FIFO mode. A report is read while the interrupt pin is low.

### Procedure {#input-procedure}

- g++ -std=c++20 -I package/yoga-usb tests/a14-input.cpp -o /tmp/a14-input &amp;&amp; /tmp/a14-input. Expected: "A14 touchpad PASS".
- g++ -std=c++20 -I package/yoga-usb tests/a14-key-light.cpp -o /tmp/a14-key-light &amp;&amp; /tmp/a14-key-light. Expected: "A14 key light PASS".
- Run the input test of docs/linux-build.md in QEMU. Expected: "A14 input test: clicks PASS".
- Write the drive with tools/make-usb.ps1 and start from it as in docs/first-boot.md. Expected: the desktop.
- If the pointer does not follow, press Ctrl+Alt+T. The touchpad then works as a mouse.

### Development findings {#input-findings}

- The touchpad reports five contacts, 3912 by 2383 units over 124 by 76 mm. Feature report 3 selects the touchpad mode.
- macOS 27.3 has no kernel personality for generic keyboards and mice, because DriverKit serves them. The driver adds a personality that matches IOHIDEventDriver to its two devices.
- The touchpad is published as a Magic Trackpad 2 \(05AC:0281\) with a button. AppleMultitouchTrackpadHIDEventDriver takes it. Its settings are read at run time from the ones Apple has for an external trackpad.
- With HSTouchHIDService set, that driver posts pointer events only from reports with ID 2, while the frames have ID 0x31. A mouse device next to the trackpad therefore sends the button and the motion while it is pressed.
- A press must not look like a tap. The touch continues through the press and lasts at least 0.5 s.
- The driver changes to mouse mode when macOS does not request trackpad frames, or when the pointer does not follow three strokes.
- The top row sends report 0x5a on usage page 0xff31. A14TopRow.h translates it to volume and brightness keys.
- macOS 27.3 takes a HID device with Apple's vendor ID, Built-In and the usage ff00:0f for its keyboard light \(corebrightnessd, CoreBrightness\). A14KeyLight.h publishes one with the levels 1 to 3. macOS then has the slider and the dimming, without a change to macOS. This was read from its code. In a14-usb-44 macOS has the slider and shows its display for F4, and 28 levels are sent without an error, but the light stays off. The cause is not established.
- macOS has a brighter and a dimmer key for that light, usages ff:08 and ff:09, and no key that goes from level to level. F4 therefore presses them until macOS has set the next level, and sets the level itself when macOS does not answer. fn and F4 is F4. On the laptop F4 moves one step for each time that the display appears.
- The light would stay on in a sleep, because the keyboard keeps its power. A14Sleep.cpp has it turned off before and on again after a wake by the lid, a key or a touch.
- Key reports are never logged.
- Bluetooth mice and keyboards do not pass through the built-in input driver. The input test passes in QEMU with the Bluetooth driver on.

### Completion criteria {#input-completion}

- The keyboard, the top row, the pointer, clicks, dragging and two-finger scrolling work.

### Current limits {#input-limits}

- Gestures with three and four fingers are not tested.
- The keyboard light does not turn on.
- Other touchpad models of this laptop \(Linux names an ELAN one\) are not supported.

### Next action {#input-next_action}

- Find out which report turns the keyboard light on: the keyboard accepts ba c5 c4 with a level, and the light stays off.
- Test three-finger and four-finger gestures and record the result.

### Evidence {#input-evidence}

- `device`: [The keyboard and the touchpad start at the first try. 28 levels for the keyboard light are sent with failed=0. The light stays off.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-44.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `2c9a69cbd6f72aa1bfc4a72f8a59a92ffdf41aed`.
- `device`: [The keyboard and the touchpad start at the first try. A key wakes the laptop.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [The keyboard and the touchpad start at the first try. After 41 s the driver changed the touchpad to its mouse mode, because the pointer did not follow. The cause is not established.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [Touchpad runs as a trackpad with 0 refused frames, 115 strokes followed and 24 presses.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## GPU {#gpu}

`device-verified`

Components: `Adreno740`, `AdrenoMetal`, `ArmSmmu4K`, `AdrenoPM4`, `AdrenoFirmware`, `Sm8550Platform`.

### Hardware and dependencies {#gpu-inputs}

- Adreno X1-45, chip ID 0x43030c00, GMEM 1.5 MiB.
- gen71500\_gmu.bin and gen71500\_sqe.fw from linux-firmware, ZAP shader qcdxkmsucpurwa.mbn from the laptop's Windows \(proprietary-files.txt\).
- Linux a6xx\_catalog.c, a6xx\_gmu.c, gpucc-x1p42100.c and purwa.dtsi. Mesa for the shader compiler.

### Configuration {#gpu-configuration}

- board.toml \[adt.chosen.yoga-gpu.u32\] has the register ranges, interrupts and stream IDs.
- yoga-gpu-live=1, gpu-metal=1 and gpu-addon=1 start the GPU and publish it. a14-gpu-mhz=N limits the clock.
- NativeMetal is the Metal driver, built by tools/build-gpu-addon.py. The AdrenoMetal component supplies the kernel interface.

### Procedure {#gpu-procedure}

- Build the Metal bundle as in docs/linux-build.md\#the-metal-bundle-gpu-addon.
- Write the drive with tools/make-usb.ps1 and start from it as in docs/first-boot.md. Expected: the desktop.
- Decode kernel-boot-log.bin with tools/read-yoga-boot-log.py and search for "A14 GPU check". Expected: wrong=0 for each format.
- Decode kernel-boot-log.bin with tools/read-yoga-boot-log.py and search for "A14 GPU clock". Expected: failed=0.
- Read https://unixnu.com/porting/gpu and https://github.com/UniXNU/LLM-Docs before changing GPU code.

### Development findings {#gpu-findings}

- X1-45 uses the A7xx gen 2 tables of X1-85 \(a740\_hwcg, a730\_protect\). It differs in firmware, gmu\_chipid 0x70f0000, gmu\_cgc\_mode 0x20222 and GMEM size.
- gpucc-x1p42100.c has no clock at 0x7000 and keeps 0x93a4 and 0x900c always on. The start sequence enables those two first.
- Bandwidth votes must include the BCM port width from the command DB and vote average and peak, as Linux does in a6xx\_gmu\_rpmh\_bw\_votes\_init. With the votes of the base port the GPU was busy in every sample at 20 jobs per second. With the right ones it was busy 14 percent of the time.
- The clock limit is read from the speed bin at 0x221c8119, bits 7 to 15. The driver changes between 550, 825 and 1107 MHz by load and temperature. Adaptive clock distribution is off.
- The GPU temperature sensor is on tsens2. tsens3 is off on this chip.
- Safari's GPU process may map GPU drivers from /System/Library/Extensions only. a14-safari-gpu.patch lets it and replayd map the bundle in /Library/GPUBundles.
- Depth and stencil textures with mip levels are one TILE6\_3 surface per level. The Weather app needs them.
- For OpenGL the viewport must map depths once. The base bundle did it twice, and Chess then read a wrong depth for each click.

### Completion criteria {#gpu-completion}

- GMU, SMMU, ZAP and SQE start without a fault.
- WindowServer, Safari and Metal applications render on the GPU.

### Current limits {#gpu-limits}

- UBWC compression is off, although tools/gpu-check passes with it.
- tools/gpu-check stops in Apple's shader compiler before it reaches the depth levels, so these are not checked pixel by pixel.
- Heaps refuse depth textures with mip levels.
- Hardware video decoding is not implemented.

### Next action {#gpu-next_action}

- Enable UBWC and compare the pictures per second and tools/gpu-check with the current result.

### Evidence {#gpu-evidence}

- `device`: [WindowServer renders on the GPU at up to 1107 MHz with 0 failed clock changes. The temperature comes from the shared sensor code.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [WindowServer renders on the GPU at up to 1107 MHz with 0 failed clock changes in 8 minutes.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-41.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `cdf3ec143052988ecfeb82ae4ee5450ffe2a63f3`.
- `device`: [WindowServer renders on the GPU at 550, 825 and 1107 MHz with 0 failed clock changes. gpu-check finds 0 wrong pixels in 4 formats and Core Image.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## Network {#network}

`device-verified`

### Hardware and dependencies {#network-inputs}

- WCN6855 hw2.1 \(17cb:1103\) on PCIe4.
- amss.bin, m3.bin, board-2.bin and regdb.bin of ath11k/WCN6855/hw2.0 from linux-firmware \(proprietary-files.txt\).
- ath11k of Linux 7.0.14 on UniXNU/Ath12kWifi.

### Configuration {#network-configuration}

- wifi=0 disables the driver, 1 only reads the hardware state, 3 runs the QEMU self-test. log-wifi=1 logs the start of the chip.
- The addon installs the firmware, wpa\_supplicant and unixnu-absentd.

### Procedure {#network-procedure}

- Build the module and the addon as in docs/linux-build.md\#wi-fi.
- Start QEMU with wifi=3. Expected: "A14 wifi: self-test" and a running system.
- Write the drive with tools/make-usb.ps1 and start from it as in docs/first-boot.md. Expected: the desktop.
- Choose a network in the menu bar. Expected: an address within a few seconds.
- Decode kernel-boot-log.bin with tools/read-yoga-boot-log.py and search for "A14 wifi".

### Development findings {#network-findings}

- board-2.bin has the calibration of this laptop under the variant UX3407Q. Linux reads the variant from the device tree. This driver sets it itself.
- The chip needs 64 MiB of contiguous memory below 4 GiB \(see the memory area\).
- Pin 214 switches the 3.3 V supply. The bit that keeps the pin from the sensor processor must stay set, or the PCIe link stays down.
- Firmware 3.6510.45 did not reach mission mode when interrupts were set up after the start. Firmware 3.6510.41 with interrupts set up before the start does. Which change is required was not tested separately.
- en0 and the chip must use one MAC address. With two, the router does not answer DHCP.
- A scan inside a join blocked the only worker thread of ath11k for up to 20 s. The driver now repeats the request later.
- The kernel does not start wifip2pd \(deny-exec\). airportd waits for it, so unixnu-absentd answers in its place and refuses each client.
- The Wi-Fi driver tells the Bluetooth driver when it runs or has given up. The order of its own power steps is unchanged.

### Completion criteria {#network-completion}

- Wi-Fi scans, joins a network and gets an address.
- Safari and the App Store load data.

### Current limits {#network-limits}

- Speed, range and roaming are not measured.

### Next action {#network-next_action}

- Measure the throughput with iperf3 at a fixed distance.

### Evidence {#network-evidence}

- `device`: [Wi-Fi reaches mission mode and joins a network.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-44.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `2c9a69cbd6f72aa1bfc4a72f8a59a92ffdf41aed`.
- `device`: [Wi-Fi reaches mission mode and joins a network with Bluetooth running.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [Wi-Fi reaches mission mode and joins a network with the camera, fan and USB changes in the image.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [Wi-Fi associates and transfers packets with the HDMI screen connected.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `device`: [PCIe link gen 3 x1, firmware in mission mode, 18 networks found, association and packet transfer.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## cellular {#cellular}

`not-applicable`

### Hardware and dependencies {#cellular-inputs}

- Linux device trees hamoa.dtsi, purwa.dtsi and x1-asus-zenbook-a14.dtsi.

### Configuration {#cellular-configuration}

- None.

### Procedure {#cellular-procedure}

- None.

### Development findings {#cellular-findings}

- The board device tree has no modem.

### Completion criteria {#cellular-completion}

- Not applicable.

### Current limits {#cellular-limits}

- The UX3407QA has no modem.

### Next action {#cellular-next_action}

- None.

### Evidence {#cellular-evidence}

- `source`: [The board device tree has no modem node.](https://github.com/torvalds/linux/blob/v7.0/arch/arm64/boot/dts/qcom/x1-asus-zenbook-a14.dtsi)

## Audio {#audio}

`device-verified`

### Hardware and dependencies {#audio-inputs}

- Audio processor firmware qcadsp8380.mbn and adsp\_dtbs.elf from the laptop's Windows \(proprietary-files.txt\).
- Two speaker amplifiers on SoundWire swr0.
- WCD9385 headphone codec on swr1 and swr2, reset by GPIO 191.
- Two digital microphones on LPASS pins 6 and 7.

### Configuration {#audio-configuration}

- a14-audio=1 enables sound, 0 disables it.
- tools/silent-output is the AudioServerPlugIn. It passes samples to A14SoundService.cpp.

### Procedure {#audio-procedure}

- Build the plug-in as in docs/linux-build.md\#sound-output.
- for t in speakers headphones sound-player sound-recorder; do g++ -std=c++20 -pthread -I package/yoga-usb -I tests tests/a14-$t.cpp -o /tmp/$t &amp;&amp; /tmp/$t; done. Expected: PASS for each.
- Write the drive with tools/make-usb.ps1 and start from it as in docs/first-boot.md. Expected: the desktop.
- Decode kernel-boot-log.bin with tools/read-yoga-boot-log.py and search for "A14 audio".

### Development findings {#audio-findings}

- The firmware that UEFI leaves running is a small image. The driver stops it, loads the full one and connects over GLINK. The connection is ready 1.6 s after the kernel starts.
- Without a sound output Safari plays no video, because CMAudioDeviceClockCreate fails with -101.
- The plug-in amplifies by up to 9 dB for the speakers and limits the peaks to the level that Linux allows.
- The driver switches between speakers and headphones when the jack reports a change.
- The microphones recorded digital silence in a14-usb-38. The device tree feeds them from MIC BIAS1 of the headphone codec, which that image left off. With MIC BIAS1 on, a14-usb-39 records.
- The addon can carry macOS's changed bluetoothd, which Bluetooth sound needs. It does not touch the sound output of the speakers.

### Completion criteria {#audio-completion}

- Speakers and headphones play, also after a sleep.
- Built-in and headset microphones record.

### Current limits {#audio-limits}

- The headset microphone is detected. Its recording is not tested.
- Sound over HDMI is not implemented. Sound over Bluetooth is not tested.

### Next action {#audio-next_action}

- Record with a headset microphone and compare it with the built-in ones.

### Evidence {#audio-evidence}

- `device`: [The link to the audio processor comes up with the USB-C port messages on it, and macOS gets the speakers.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [The built-in microphones record, loudest 7209 of 32768 without a gap. Headphones and speakers play, also after two sleeps.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `device`: [Speakers and headphones play with at most 3 gaps and 0 dropped pieces per run. The jack is detected. The microphone test records silence.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## usb-ports {#usb-ports}

`implemented`

### Hardware and dependencies {#usb-ports-inputs}

- USB-A: controller 0x0a400000 with two USB 2 and two USB 3 ports.
- Second USB-C port: controller 0x0a800000.
- Linux dwc3-qcom.c, phy-snps-eusb2.c, phy-qcom-qmp-usb.c and gcc-x1e80100.c.
- package/a14-ports/usb-xhci-26C5035r.json from UniXNU-sheng, the class layout of Apple's driver.

### Configuration {#usb-ports-configuration}

- a14-ports=0 disables both ports, 2 runs the QEMU test. They start about 20 s after the boot drive.
- a14-usb-power-tree=0 puts USB devices below the root power domain again, as before a14-usb-42.

### Procedure {#usb-ports-procedure}

- g++ -std=c++20 -I package/a14-ports tests/a14-ports.cpp -o /tmp/a14-ports &amp;&amp; /tmp/a14-ports. Expected: "a14-ports: PASS".
- Run the ports test of docs/linux-build.md in QEMU. Expected: "emulator devices=3", each device with "power=2 of port's 3 below AppleUSB20XHCIPort" \(AppleUSB30XHCIPort for the stick\), ports 3, 5 and 6 at e001203, e000e03 and e000e03, and no line with "suspended port".
- Write the drive with tools/make-usb.ps1 and start from it as in docs/first-boot.md. Expected: the desktop.
- Connect a device, then decode kernel-boot-log.bin with tools/read-yoga-boot-log.py and search for "A14 ports". Search for "createDevice" as well.

### Development findings {#usb-ports-findings}

- AppleUSB20XHCI runs on both controllers. It expects three interrupts and the device tree has one, so a timer serves the other two.
- This compiler returns one code address for every class when the address of a virtual function is taken. XNU's comparisons for an overridden function therefore never detect one. IOServicePM then does not call the driver at a power change, and Apple's driver creates no ports. a14-power-interest.patch corrects this place. The same comparison for systemWillShutdown in IOPMrootDomain is not corrected.
- On the laptop both controllers start \(status 0x18\). In a14-usb-38 and a14-usb-39 a wired and a wireless mouse in USB-A were detected and reset, but every Address Device command ended with a transaction error \(completion code 4\), so neither worked.
- The cause found for that: the divider of the USB 2 PHY was set for a reference of 19.2 MHz. RPMH\_CXO\_CLK of the X1 is 38.4 MHz \(clk-rpmh.c, hamoa.dtsi\). A connection and its speed are seen without the PHY's PLL, packets are not. With the corrected divider, which equals the firmware's values 4b, c8 and 0, Address Device succeeds \(a14-usb-40\).
- After that, reading the device descriptor fails: it is invalid on USB-A and times out after 5 s on the second USB-C port \(a14-usb-40\). In that log each port is in U3 \(PORTSC e000663, e000e63\) within 200 ms of the address and stays there.
- The cause found for that: IOPlatformExpert::PMRegisterDevice makes every driver a child of the root power domain. AppleUSBHostPort lets its power level float once its device is on and relies on the device, as its power child, to hold it on. Without that child the port goes from kPowerStateOn to kPowerStateSuspended while the descriptors are read. QEMU's controller transfers through a suspended port, so the QEMU test did not show the fault. The DWC3 controller transfers nothing and does not complete the Stop Endpoint command either. a14-usb-power-tree.patch makes the port the power parent of its IOUSBHostDevice. In QEMU the ports with a device then stay on \(PORTSC e000e03\). On the laptop the USB-A port then stays in U0 \(e000603\), and a wireless mouse works \(a14-usb-42\). It also works after a sleep, when the port is reset and set up again \(a14-usb-43\).
- If a port is suspended below a device that is on all the same, A14Ports.cpp asks for the port within 200 ms and writes a line with "suspended port".
- Bit 4 of the log settings of ports \(offset 0xb0\) and devices \(0x140\) gives a line for each change of power state. The controller's bit 4 gives two lines for each control transfer and stays off.
- A byte in the header of a14-adsp.bin counts starts that did not complete with the ports on. After two such starts the ports stay off.
- The Bluetooth driver uses none of the USB controllers, PHYs or clocks of the ports.

### Completion criteria {#usb-ports-completion}

- A storage device, a mouse and a keyboard work in both ports.

### Current limits {#usb-ports-limits}

- Only a mouse has been confirmed, in USB-A and behind a hub in the second USB-C port. The storage driver attaches to a drive behind that hub. Reading it is not tested.
- The second USB-C port has USB 2 only.
- A mouse does not wake the laptop from sleep.

### Next action {#usb-ports-next_action}

- Test a keyboard and a storage device in both ports.

### Evidence {#usb-ports-evidence}

- `device`: [The receiver of a wireless mouse in USB-A is recognised and the port stays at PORTSC e000603.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-44.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `2c9a69cbd6f72aa1bfc4a72f8a59a92ffdf41aed`.
- `device`: [A hub in the second USB-C port with a mouse and a drive behind it is recognised \(PORTSC e000e03\), and the mouse works. The mouse in USB-A works again after a sleep.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [A wireless mouse works in USB-A. Its receiver has three HID interfaces and the port stays at PORTSC e000603.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [Address Device completes with code 1 on USB-A. Reading the device descriptor fails on USB-A and on the second USB-C port.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-40.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `624fcd2cfdcfbbbc92c731685cd3846d38eb80fb`.
- `device`: [A mouse in USB-A is detected and reset, but Address Device ends with completion code 4.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `source`: [Controllers, PHYs, repeaters and supplies of both ports.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/package/a14-ports/A14Ports.cpp)
- `device`: [Both controllers start and Apple's driver attaches. Address assignment of a USB-A device fails with 0xe00002bc.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## hdmi {#hdmi}

`device-verified`

### Hardware and dependencies {#hdmi-inputs}

- DisplayPort controller 2 \(0x0ae9a000\), PHY 0x00fdf000 and a PS185 converter. GPIO 126 reports a connected cable.
- Linux phy-qcom-qmp-combo.c, dispcc-x1e80100.c, gcc-x1e80100.c, dpu\_9\_2\_x1e80100.h and drivers/gpu/drm/msm/dp.
- package/a14-hdmi/ShengDpCore.h from UniXNU-sheng, unchanged.

### Configuration {#hdmi-configuration}

- a14-hdmi=0 disables the port, 2 runs the QEMU test.

### Procedure {#hdmi-procedure}

- g++ -std=c++20 -I package/a14-hdmi tests/a14-hdmi.cpp -o /tmp/a14-hdmi &amp;&amp; /tmp/a14-hdmi. Expected: "a14-hdmi: PASS".
- Run the HDMI test of docs/linux-build.md in QEMU. Expected: "A14 HDMI test: PASS".
- Write the drive with tools/make-usb.ps1 and start from it as in docs/first-boot.md. Expected: the desktop.
- Connect a screen, then decode the log and search for "A14 HDMI".

### Development findings {#hdmi-findings}

- The display controller reads physical addresses below 4 GiB, because its SMMU bank is off. WindowServer's pictures are copied into two buffers there. The VM has no contiguous low memory after the start, so patches/xnu/a14-hdmi-memory.patch keeps 64 MB back.
- WindowServer offers other sizes only for a screen whose IOMFBScalingLimits allow scaling. The copy scales the picture.
- A byte in the header of a14-adsp.bin counts starts that did not complete with HDMI on. After two such starts the next one leaves the port off.
- The Bluetooth driver starts after HDMI and shares no pin or clock with it.

### Completion criteria {#hdmi-completion}

- A screen shows the desktop, can be disconnected and connected again, and changes its resolution in Settings.

### Current limits {#hdmi-limits}

- Tested with one screen, 2560x1440 at 60 Hz. Settings offers smaller sizes since a14-usb-40. These have not been tested.
- The pixel clock is limited to 300 MHz: 1920x1080 at 120 Hz, 2560x1440 at 60 Hz or 3840x2160 at 30 Hz.
- No sound and no HDR.

### Next action {#hdmi-next_action}

- Change the size of a connected screen in Settings and record the "A14 HDMI" and "Display:Mode" lines.

### Evidence {#hdmi-evidence}

- `device`: [The driver starts. The log has no connected screen in this run.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-44.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `2c9a69cbd6f72aa1bfc4a72f8a59a92ffdf41aed`.
- `device`: [2560x1440 at 60 Hz starts at the first try with errors=0. macOS sees the screen go away 29 s later.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [2560x1440 at 60 Hz with 5397 pictures, 0 underruns and 0 lost links.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [2560x1440 at 60 Hz with 7917 pictures, 0 underruns and 0 lost links. Settings offers other sizes.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-40.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `624fcd2cfdcfbbbc92c731685cd3846d38eb80fb`.
- `device`: [A 2560x1440 screen at 60 Hz shows a second desktop: 13534 pictures, 0 underruns, 0 lost links, also after two sleeps.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `source`: [Display controller, PHY, link and the second display for WindowServer.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/package/a14-hdmi/A14Hdmi.cpp)

## internal-drive {#internal-drive}

`implemented`

### Hardware and dependencies {#internal-drive-inputs}

- Linux 7.0 pcie-qcom.c, pcie-designware\*.c, phy-qcom-qmp-pcie.c, gcc-x1e80100.c, tcsrcc-x1e80100.c, hamoa.dtsi, purwa.dtsi, x1-asus-zenbook-a14.dtsi and drivers/nvme/host/pci.c.
- NVM Express base specification 1.4.
- Apple's DiskArbitration sources, for what macOS does with a disk it cannot read.

### Configuration {#internal-drive-configuration}

- The driver starts 45 s after the display. a14-nvme=0 disables it, 2 runs the QEMU test.

### Procedure {#internal-drive-procedure}

- Build as in docs/linux-build.md, run the internal drive test there, then boot from external USB, wait two minutes and read the lines with A14 NVMe in kernel-boot-log.bin.

### Development findings {#internal-drive-findings}

- The driver cannot write: the read is the only command its data queue takes, the admin queue takes Identify and the two that make the data queues, and one function in NvmeReadOnly.h checks every command. macOS sees write-protected media.
- The drive is on PCIe6a, four lanes. Linux keeps the PHY settings of the firmware for this chip, and this driver does the same. Without them it stops with link step=3.
- The disk carries autodiskmount=false. DiskArbitration then mounts nothing by itself and never offers to initialise the disk.
- Finder lists mounted volumes only, so this disk shows in Disk Utility with View, Show All Devices. 30 s after it appears the log names each partition, its size, its type and what its first sector says it holds \(BitLocker, NTFS, FAT\).
- A byte \(26\) in the header of a14-adsp.bin counts starts that did not complete with this driver on. After two such starts the next one skips the driver.
- The Bluetooth driver uses its own mark \(byte 28\) in the header of a14-adsp.bin, so a failed Bluetooth start does not switch the drive off.

### Completion criteria {#internal-drive-completion}

- The drive and its partitions show in Disk Utility on the A14, a long read gives the same data as Windows, and Windows starts as before.

### Current limits {#internal-drive-limits}

- Disk Utility lists the drive. Reading of files and a comparison with Windows are not tested.
- This kernel collection has no NTFS driver, so Windows' files may not open even when the disk shows. BitLocker volumes cannot be opened.
- 2.5 or 8 GT/s and no power saving on the link.

### Next action {#internal-drive-next_action}

- Read a large part of the drive in macOS and in Windows and compare the checksums.

### Evidence {#internal-drive-evidence}

- `device`: [The controller starts and macOS gets the write-protected disk with the changed start marks.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [Disk Utility lists the drive. The log names its 512 GB disk and 16 partitions, all with writable=0. The largest one holds BitLocker.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-41.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `cdf3ec143052988ecfeb82ae4ee5450ffe2a63f3`.
- `device`: [The link runs at speed 3 with 4 lanes, the controller starts, and macOS gets a disk of 512 GB. 28 reads, 0 failures.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-40.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `624fcd2cfdcfbbbc92c731685cd3846d38eb80fb`.
- `source`: [PCIe link, controller start and a write-protected disk for macOS.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/package/a14-nvme/A14Nvme.cpp)

## bluetooth {#bluetooth}

`implemented`

### Hardware and dependencies {#bluetooth-inputs}

- The Bluetooth half of the WCN6855, on UART 14 \(serial engine 6 of QUP 1, 0xa98000, SPI 806\), GPIO 56 to 59, enable pin GPIO 116.
- Linux 7.0 hamoa.dtsi, purwa.dtsi, x1-asus-zenbook-a14.dtsi, gcc-x1e80100.c, pinctrl-x1e80100.c, qcom\_geni\_serial.c and hci\_qca.c.
- UniXNU/QcaBluetooth 2e10ce0 with Linux's btqca.c.
- hpbtfw21.tlv, hpnv21\*, wcnhpbtfw21.tlv and wcnhpnv21\* from linux-firmware \(proprietary-files.txt\).
- /usr/sbin/bluetoothd of macOS 27.3 \(26C5035r\), arm64e, SHA-256 82e244d5dcafbc150e820416ac7037debc9def106eae043ee51ed4e2c84e7721.

### Configuration {#bluetooth-configuration}

- The driver starts after Wi-Fi runs or has given up. a14-bluetooth=0 disables it, 2 runs the QEMU test, 3 logs more.
- The addon installs the firmware, the changed bluetoothd, its library and the replacement for BlueTool.

### Procedure {#bluetooth-procedure}

- Build the module and the addon as in docs/linux-build.md\#bluetooth and run the four host tests and the test of bluetoothd there.
- Start QEMU with a14-bluetooth=2. Expected: "A14 bluetooth: self-test ended" and a running system.
- Boot from external USB, open Bluetooth in System Settings and pair a mouse. Read the lines with A14 bluetooth in kernel-boot-log.bin.

### Development findings {#bluetooth-findings}

- The UART runs from the engine's FIFOs, with 48 MHz for 3 Mbaud. It needs no DMA, no SMMU stream and no contiguous memory.
- Received bytes lie one in each FIFO word, so that a burst never ends in a half-filled word.
- Wi-Fi's failed starts switch the supply off that both halves of the chip share, so Bluetooth waits until Wi-Fi runs or has given up. After that only GPIO 116 changes.
- The four clocks of QUP 1 also feed the keyboard's engine. The driver enables them and never disables them.
- A byte \(28\) in the header of a14-adsp.bin counts starts that did not complete with Bluetooth on. After two such starts the next one skips Bluetooth, and the one after it tries again.
- On the laptop the chip starts at the first try with wcnhpbtfw21.tlv and wcnhpnv21g.b111 at 3 Mbaud, without line errors or timeouts. macOS lists nearby devices.
- Connecting a keyboard \(Logitech G915 TKL, LE\) failed in a14-usb-41. According to macOS's log each of 50 connections ended about 170 ms after it was made, with reason 0x3E and before any data. The cause is not established.
- All 50 fell into a classic search, which macOS repeats without a break while its Bluetooth settings are open. Two remote name requests during a search ended with a page timeout.
- A14BtPause.h stops the classic search and the LE scan for 30 seconds when an LE link comes up, and answers macOS in the chip's place. That the searches break the links was an inference from the log above. a14-usb-43 does not support it: the first links after the pause ended in the same way.
- bluetoothd of a14-usb-41 calls an LE link ready only after an event about the packet length or the radio mode, if both sides have longer packets or 2M. It never asks the chip for that change. link-ready.patch makes the link ready after the features reply. Shown with the program's own handlers in Unicorn; whether this chip leaves the event out is not known. It is not what broke the links of a14-usb-41, which ended earlier.
- A14BtTrace.h logs each step of a connection from the HCI, SMP, ATT and L2CAP headers that pass. It leaves out addresses, keys, passkeys and values. In a14-usb-43 it has 52 LE links to the keyboard. The chip ended each one with reason 0x3E after about 170 ms.

### Completion criteria {#bluetooth-completion}

- A Bluetooth mouse and a keyboard pair, work, and come back after a restart and after a sleep.
- Bluetooth headphones play sound while Wi-Fi is in use.

### Current limits {#bluetooth-limits}

- No device has connected yet. Bluetooth sound is not tested.
- The UART's clock stays on. No pin wakes a stopped UART on this board.
- Bluetooth does not wake the laptop from sleep.
- Handoff, AirDrop and other functions of Apple's own chips are not available.

### Next action {#bluetooth-next_action}

- Find out why the chip ends each LE link with reason 0x3E \(connection failed to be established\) before any data.

### Evidence {#bluetooth-evidence}

- `device`: [The chip connects to a keyboard 30 times and ends each link with reason 0x3E, also with Wi-Fi turned off in macOS.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-44.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `2c9a69cbd6f72aa1bfc4a72f8a59a92ffdf41aed`.
- `device`: [The chip starts and connects to a keyboard 52 times, also with the searches paused. Each link ends with reason 0x3E.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [The chip starts with firmware BTFW.HSP.2.1.0-00660 and macOS finds devices, with 0 line errors and 0 timeouts in 8 minutes. A keyboard did not connect.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-41.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `cdf3ec143052988ecfeb82ae4ee5450ffe2a63f3`.
- `source`: [Power, UART, firmware and the serial device for macOS's bluetoothd.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/package/a14-bluetooth/A14Bluetooth.cpp)

## camera {#camera}

`planned`

### Hardware and dependencies {#camera-inputs}

- The colour camera, an OmniVision OV02C10: control bus CCI 1 \(0xac16000\), bus 1, address 0x36; two CSI-2 lanes on CSIPHY 4; clock CAM\_CC\_MCLK4 at 19.2 MHz on GPIO 100; reset GPIO 237, active low; supplies L3M \(1.8 V\) and L7B \(2.8 V\).
- The white light next to the lens: GPIO 110, active high, moved by software only.
- x1-asus-zenbook-a14.dtsi, hamoa.dtsi and purwa.dtsi of github.com/sppidy/linux, branch a14/jg-qcom-7.1-rc-6, whose README reports both cameras working. Mainline Linux 7.0 has only the light for this board.
- Linux camcc-x1e80100.c, gcc-x1e80100.c, gdsc.c, clk-rcg2.c, pinctrl-x1e80100.c, i2c-qcom-cci.c and ov02c10.c.

### Configuration {#camera-configuration}

- Stage 1 runs once, 60 s after the display driver starts. a14-camera=0 disables it, 2 runs the QEMU test.

### Procedure {#camera-procedure}

- Run the host test: g++ -std=c++20 -fsanitize=address,undefined -I package/a14-camera tests/a14-camera.cpp -o /tmp/a14-camera &amp;&amp; /tmp/a14-camera. Expected: a14-camera PASS.
- Start QEMU with a14-camera=2. Expected: "A14 camera: self-test ended, answered=0" and a running system.
- Boot from external USB and watch the light next to the lens about a minute after the desktop appears. Read the lines with A14 camera in kernel-boot-log.bin.

### Development findings {#camera-findings}

- The camera is not a USB device. The sensor delivers raw Bayer pictures to the chip's CSI-2 receiver. Linux uses no hardware image processor for it.
- Nothing in the hardware ties the light to the sensor. package/a14-camera/A14CamPower.h is the only place that gives the sensor its clock, supplies or reset line. It switches the light on first, reads the pin back, and switches the light off last.
- The control bus and the sensor's clock run from the crystal \(19.2 MHz\). No PLL of the camera clock controller is started. PLL 8 does not lock on this chip \(Linux purwa.dtsi\).
- The control bus is asked for its results. Its interrupt \(SPI 271\) is not used.
- In a14-usb-42 the clock controller answers, but the camera's power domain does not come up without a voltage vote: neither of its "complete" flags is set 300 ms after the request \(0x13a6c = 6822f800, 0x13a70 = 050e0000\). Linux votes for the voltages MXC and MMCX first. The driver asks for MXC low, then MXC nominal, and drops that vote afterwards. In a14-usb-43 the domain comes up with MXC low \(level 64\). The driver leaves MMCX alone: the display runs on it, and a vote would replace the firmware's own.
- A byte \(29\) in the header of a14-adsp.bin counts starts that did not complete with the camera driver on. After two such starts the next one skips it.
- macOS 27.3 serves USB cameras from UVCAssistant.systemextension, a CoreMediaIO camera extension that launchd starts through com.apple.cmio.registerassistantservice. The system volume has no DAL plug-in folder.

### Completion criteria {#camera-completion}

- Stage 1: the log has "sensor id=5602" and "answered=1", and the light is on for about three seconds.
- Stage 2: raw pictures of the sensor arrive in memory \(CSIPHY 4, CSID, the RDI path of the VFE\).
- Stage 3: colour pictures with white balance and exposure control.
- Stage 4: FaceTime and Photo Booth show the camera's picture, and the light is on for exactly as long as an app uses the camera.

### Current limits {#camera-limits}

- The host test has models of the clock controller, the control bus and the sensor, written from Linux's sources.
- No pictures. The sensor is never told to make any.
- The infrared camera \(Himax HM1092, for Windows Hello\) is not used.
- Whether macOS accepts a camera extension that Apple did not sign is not known.

### Next action {#camera-next_action}

- Implement stage 2: CSIPHY 4, CSID and the RDI path of the VFE.

### Evidence {#camera-evidence}

- `device`: [Stage 1 is complete a second time: the sensor answers with id=5602.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-44.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `2c9a69cbd6f72aa1bfc4a72f8a59a92ffdf41aed`.
- `device`: [Stage 1 is complete: the power domain comes up, the sensor answers with id=5602 and the light is on for 3 s.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [Stage 1 stops at the power domain \(clocks failed at=2, answered=0\). The light does not turn on and the system keeps running.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `source`: [Stage 1: clocks, power domain, control bus, the sensor's power with its light, and a read of the sensor's identity.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/package/a14-camera/A14Camera.cpp)

## Power {#power}

`device-verified`

### Hardware and dependencies {#power-inputs}

- PSCI CPU\_OFF, SYSTEM\_OFF and SYSTEM\_RESET of the firmware.
- GPIO 92 \(lid\), 67 \(keyboard\) and 3 \(touchpad\).
- Temperature sensors TM0 and TM1 for the CPU, tsens2 for the GPU.
- The laptop's controller \(EC\) at I2C address 0x5b on 0x00b94000, GPIO 20 and 21. Its registers are in the ACPI tables, DSDT of BIOS UX3407QA.305 in aarch64-laptops/build, and were measured under Linux on a UX3407QA by brittosaji19/asus-zenbook-a14-linux \(fixes/ec\).
- The battery manager in the audio processor's full image, GLINK channel PMIC\_RTR\_ADSP\_APPS.

### Configuration {#power-configuration}

- IOKit power management is on. active-event-sources=0 disables it and sleep with it.
- The addon sets the display to 10 minutes and the system to 1 minute more, once.
- a14-battery=0 leaves the battery out, 3 leaves only the USB-C ports' part out, 2 runs the QEMU test. Without the argument it is on. It needs a14-audio=1.
- a14-heat=0 disables the temperature control, 2 and 3 run QEMU tests. Without the argument it is on. It needs a14-input=1 for the fan.

### Procedure {#power-procedure}

- g++ -std=c++20 tests/a14-sleep.cpp -o /tmp/a14-sleep &amp;&amp; /tmp/a14-sleep. Expected: "a14-sleep: PASS".
- Run the sleep test of docs/linux-build.md in QEMU. Expected: "unarmed=0 core failures=0".
- Write the drive with tools/make-usb.ps1 and start from it as in docs/first-boot.md. Expected: the desktop.
- Choose Sleep in the Apple menu, press a key, then decode kernel-boot-log.bin with tools/read-yoga-boot-log.py and search for "A14 sleep".

### Development findings {#power-findings}

- In sleep 7 cores are off and core 0 waits in WFI. It reads the lid, keyboard and touchpad pins ten times per second. All devices keep their power, so the USB drive stays connected. Changed data is saved before.
- The keyboard light is turned off before the files are saved for a sleep, see the area input.
- WindowServer turns the display off with an empty picture. The driver fills the framebuffer with black, which is dark on an OLED panel.
- The battery's level, charging state, voltage, power, temperature and size come from the audio processor in the messages of Linux's qcom\_battmgr for x1e80100. A14BatteryService.cpp passes them to powerd as an IOPMPowerSource, after UniXNU-sheng. The driver only asks. It does not change how the battery is charged. At 3 percent without a charger it puts macOS to sleep, which is not tested. In a14-usb-41 the messages had Linux's layout and the level was right. The firmware does not say the design voltage, and the rate is below 0 while the battery is used.
- In a14-usb-41 the laptop did not charge: with a charger in the second USB-C port the firmware said "discharging, no charger" for the whole run, from 2.3 s on, before the USB ports' code started. A14PortTalk.h now registers for the ports' messages and answers them, as Linux's pmic\_glink\_altmode.c and ucsi\_glink.c do. In a14-usb-43 the ports' messages arrive: port 2 reported a partner for 6 s, but the firmware still reported no charger \(external=0\). In a14-usb-44 the firmware reported a charger \(external=1 charging=1\) until 53 s and none after that. The cause is not established.
- The log has the energy left and the rate once a minute, and before and after each sleep, to work out how much power the laptop uses awake and asleep.
- The EC runs the fan, from a CPU temperature that the system has to write to its register c6:00. Windows does so through ACPI. Without that the EC keeps the value of the start, 75 C on the Linux user's laptop, so the fan runs all the time and does not follow the real heat. A14Heat.cpp writes the hottest CPU or GPU sensor every two seconds, also in sleep, and nothing else. When the sensors say nothing it writes 90 C, also after a panic. a14-usb-42 did so for 240 s without a failure: the EC had 75 C and 3286 rpm before, then 3836 rpm at 55 C and about 4400 rpm at 63 to 67 C, with 52 to 57 C on the board. So the speed does not depend on the told temperature alone. a14-usb-43 also wrote it in sleep \(told=3 missed=0\).
- The CPU clock limit comes down in steps of 10 percent to 50 from 98 C, or when the EC's board sensor has 62 C as in Windows, and from 85 C while the fan is not known to follow. It needs a CPU clock driver with a14\_cpu\_limit\_khz, which does not exist yet. The GPU goes to 825 MHz at 90 C and to its low clock at 98 C.
- The hottest CPU sensor in the logs of a14-usb-25 to 40 is 74.2 C, in a14-usb-42 74.6 C, and no busy core was below its usual clock.
- The firmware leaves the critical limits of the CPU and GPU sensors open \(0x7ff, no interrupt on\). When a sensor has 115 C for two seconds, as in Linux and Windows the limit for turning off, A14Heat.cpp shuts the system down, and cuts the power 30 s later if it is still as hot. This has only run in QEMU. The hottest sensor in a14-usb-44 is 76.1 C.
- XNU does not finish the power notifications at shutdown in this port. a14-power-down.patch calls PSCI SYSTEM\_OFF or SYSTEM\_RESET after the file systems are unmounted.
- The touch that selects Sleep in the menu can wake the laptop again. a14-usb-38 did so after 2.9 s. A touch now counts only after the touchpad was quiet for one second.

### Completion criteria {#power-completion}

- Sleep from the menu, by the lid and by the idle timer, and wake by the lid, a key and a touch.
- Shut Down turns the laptop off.

### Current limits {#power-limits}

- Sleep by the idle timer is not confirmed on the laptop.
- Sleep does not work each time. In a14-usb-44 the laptop stayed awake after a request from the menu. The cause is not established.
- Wi-Fi, GPU and USB stay powered in sleep, so the battery drains faster than in Windows.
- The power button does not wake the laptop.
- The laptop does not keep charging in macOS. In a14-usb-44 it charged from 3 s to 53 s after the start of the kernel and then ran on the battery. It did not charge in a14-usb-41 and a14-usb-43.
- The fan's speed cannot be chosen, the EC decides it. The fan has not been seen to stop. The limits for a hot CPU or GPU have not been reached on the laptop.

### Next action {#power-next_action}

- Leave the laptop unused for 12 minutes and check the log for "asked to sleep".
- Find out why the firmware loses the charger about 53 s after the start of the kernel.
- Find out why the laptop stayed awake in a14-usb-44 after "saved, going to sleep".

### Evidence {#power-evidence}

- `device`: [The battery charges until 53 s and then falls from 97 to 93 percent. A sleep from the menu is requested and does not happen. The fan controller gets 57 to 75 C with 0 failed transfers.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-44.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `2c9a69cbd6f72aa1bfc4a72f8a59a92ffdf41aed`.
- `device`: [One sleep of 5.2 s from the menu, ended by a key with 0 core failures. The fan controller gets the temperature in sleep as well \(told=3 missed=0\). external=0 throughout.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [The EC accepts the measured temperature, 55 to 67 C, with 0 failed transfers. The fan runs at 3836 to 4418 rpm in the four readings.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [macOS shows the battery level, which falls from 99 to 96 percent in 6 minutes. The log has external=0 and charging=0 throughout.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-41.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `cdf3ec143052988ecfeb82ae4ee5450ffe2a63f3`.
- `device`: [Two sleeps from the menu, 9.8 s and 31.9 s, each ended by a key with 0 core failures.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `device`: [One sleep from the menu, wake by the touchpad with 0 core failures, Shut Down turns the laptop off.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.
- `source`: [Sleep and wake by the lid worked in the development build 7242301.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/results.md)

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- kernel-boot-log.bin, a preallocated file of about 4 MiB on the USB drive.
- Python 3 in Windows for the decoder.

### Configuration {#diagnostics-configuration}

- vc-text=1 shows kernel text on the panel. exec-log=1 logs started processes.
- yoga-usb-cdc=1 with yoga-early-usb-debug=1 enables a console over the USB-C port nearest the user. It requires a14-usb-port=0, so that the console and the boot drive use different controllers.

### Procedure {#diagnostics-procedure}

- Run python tools\\read-yoga-boot-log.py E:\\UniXNU\\macos-27.3-26C5035r\\kernel-boot-log.bin &gt; boot.txt. Expected: the log up to the last save.
- When no log is committed, photograph the panel. The kernel then stopped before USB storage started.
- Read https://unixnu.com/porting/log-capture for the common methods.

### Development findings {#diagnostics-findings}

- Drawing one line of text on the panel takes about 10 ms, so the text console is off by default.
- The log continued only until the first picture turned the text console off. a14-log-without-console.patch removes that dependency.
- The file date in Windows does not change when the kernel writes the log. Check the boot-args line to identify the image.

### Completion criteria {#diagnostics-completion}

- A completed run and a panic both leave a readable log on the drive.

### Current limits {#diagnostics-limits}

- There is no log before USB storage starts.
- A full log can contain network names and addresses. Do not publish it.

### Next action {#diagnostics-next_action}

- Record the last console lines of a start that fails before USB storage, in a photo with vc-text=1.

### Evidence {#diagnostics-evidence}

- `device`: [The decoded log covers the run from the first kernel line to power off.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-44.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `2c9a69cbd6f72aa1bfc4a72f8a59a92ffdf41aed`.
- `device`: [The decoded log covers the run from the first kernel line to power off.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [The decoded log covers the run from the first kernel line to power off.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [The decoded log covers the run from the first kernel line to power off.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-41.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `cdf3ec143052988ecfeb82ae4ee5450ffe2a63f3`.
- `device`: [The decoded log covers the run from the first kernel line to power off.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-40.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `624fcd2cfdcfbbbc92c731685cd3846d38eb80fb`.
- `device`: [The decoded log covers the run from the first kernel line to power off.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `device`: [The decoded log covers the run from the first kernel line to power off.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## Image assembly {#packaging}

`device-verified`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- macOS 27.3 \(26C5035r\), downloaded from Apple by tools/usb-root.
- Mac-made seeds \(tools/pack-mac-seeds.py\).
- UniXNU.efi, DarwinBoot.efi and the prelinked kernel.

### Configuration {#packaging-configuration}

- board.toml \[payload\], \[payload.adt\] and \[payload.runtime\].
- tools/pack-stage1-esp.py writes the EFI partition contents and manifest.json with a SHA-256 for each file. This board has no boot.img, because UEFI starts the loader from a file.
- scripts/package.sh is used with --check only.

### Procedure {#packaging-procedure}

- From the UniXNU checkout, build and pack as in docs/linux-build.md \(Linux\) or run tools/build-on-mac.sh esp \(Mac\).
- Start the result in QEMU. Expected: stage 10 and "Yoga USB root extent missing".
- Run .\\make-usb.ps1 -DiskNumber N -Update. Expected: the first 12 digits of the manifest hash.

### Development findings {#packaging-findings}

- make-usb.ps1 refuses a disk that is not USB, or that Windows starts from. It reads the written files back and compares their hashes.
- Kernel \_\_TEXT must fit a gap of 0x1db750 bytes between Apple's kernel extensions. Constant tables and strings are placed in \_\_DATA\_CONST when the prelinker reports "No room".
- Two faults of Linux builds are invisible to hash checks: the CPU subtype of the kernel entry, and C++ member function pointers that iig signs wrongly. Starting each image in QEMU detects both.
- tools/gpu-addon-linux/codesign keeps the identifier and entitlements of a program that it signs again. bluetoothd needs its own.

### Completion criteria {#packaging-completion}

- The written files match the manifest.
- The image starts on the laptop.

### Current limits {#packaging-limits}

- Built images contain Apple's kernel extensions and must not be distributed.
- The workflow stage1-kernel.yml uploads images in private repositories only.

### Next action {#packaging-next_action}

- Run tools/pack-mac-seeds.py and tools/mac-seeds/make-seeds.sh from the current source on a Mac.

### Evidence {#packaging-evidence}

- `device`: [The image a14-usb-39, manifest 496a8d0394a3, was written with make-usb.ps1 and starts.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `device`: [The image a14-usb-38, manifest b72aad034160, was written with make-usb.ps1 and starts.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/d72540d7e9bc065636b1746a27d5e9fc47dd3a2b/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

</div>
