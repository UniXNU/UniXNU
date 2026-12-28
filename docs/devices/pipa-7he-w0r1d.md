# Xiaomi Pad 6 \(pipa, SM8250-AC\) \(7HE-W0R1D\)

[7HE-W0R1D/UniXNU-pipa-macos27](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27)

<div v-pre>

Xiaomi Pad 6 \(pipa, SM8250-AC\): UniXNU board for iPadOS 17.7.11 and macOS 27.3 \(26C5035r\). macOS 27.3 starts from boot\_b and is in daily use with Wi-Fi, Bluetooth, speakers, touch, trackpad and pen; research use \(software PAC\).

Source record: [porting.toml](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/de805df2780dd0924fc9b055582ff31e22623b6a/porting.toml), `de805df2780dd0924fc9b055582ff31e22623b6a`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `implemented` |
| [Input](#input) | `host-verified` |
| [GPU](#gpu) | `host-verified` |
| [Network](#network) | `host-verified` |
| [cellular](#cellular) | `not-applicable` |
| [Audio](#audio) | `host-verified` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- UniXNU core \(../unixnu-deps/UniXNU\), pinned component submodules in .gitmodules and unixnu.lock.
- OS profiles: ipados-17.7.11-21H461 \(default\), ipados-26.5.2-23F84, ipados-27.0.1-24A446, macos-27.3-26C5035r.

### Configuration {#configuration-configuration}

- board.toml \[board\] name=pipa, soc=SM8250, os\_profile=ipados-17.7.11-21H461; configs/pipa\_macos\_defconfig selects the macOS 27.3 profile \(--os macos-27\).

### Procedure {#configuration-procedure}

- ./unixnu defconfig pipa\_macos\_defconfig -D &lt;device&gt; --out &lt;out&gt; --os macos-27
- ./unixnu build kernel -D &lt;device&gt; --out &lt;out&gt; --os macos-27

### Development findings {#configuration-findings}

- CI pins UniXNU and Ath12kWifi: the board structures of the Wi-Fi driver match Ath12kWifi 7a7ea62, later revisions changed them.
- The macOS 27.3 profile starts from boot\_b on a tablet and is in daily use \(2026-12-27\); the porting-record workflow checks this file on every push.
- With Xcode 26 clang, the IOEthernetController binding check must accept &lt;symbol&gt;.ptrauth references whose plain symbol is bound; otherwise the macOS 27 build stops.
- The 26C5035r display bindings need collection slide 0x1f000000000 \(UniXNU scripts/data/ioaccelerator-base-abi-26C5035r.json\); 0xf000000000 makes the final link fail with B/BL out of range.
- build-gop-legacy-display.py looks for the 26C5035r kernelcache at &lt;out&gt;/ipsw/26C5035r/kernelcache.decompressed; when it is missing the macOS 27 display and Ethernet stage is skipped and the link fails on pipa\_eth\_\* symbols.

### Completion criteria {#configuration-completion}

- defconfig resolves every component; ./unixnu build kernel --os macos-27 completes.

### Current limits {#configuration-limits}

- The macOS 27 profile is research work: the A77/A55 cores have no PAC, so it relies on the software PAC stack \(HAS\_SW\_PAC\).

### Next action {#configuration-next_action}

- Record a CI artifact of the macOS 27 kernel build. The package workflow of the UniXNU template does not fit yet: it does not apply patches/submodules.

### Evidence {#configuration-evidence}

- `source`: [ptrauth binding fix and 26C5035r collection slide](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/de805df2780dd0924fc9b055582ff31e22623b6a/scripts/build-gop-legacy-display.py)

## Firmware and boot {#firmware}

`implemented`

### Hardware and dependencies {#firmware-inputs}

- Mu-Silicium uefi-pipa boots UniXNU; vendor firmware \(GMU, SQE, ZAP, touch, Wi-Fi, Bluetooth, amplifier tuning\) comes from the owner's stock ROM and is never committed.

### Configuration {#firmware-configuration}

- Firmware paths are passed at build time \(PIPA\_GMU\_FIRMWARE, PIPA\_SQE\_FIRMWARE, PIPA\_ZAP\_FIRMWARE, PIPA\_TOUCH\_FIRMWARE, PIPA\_AUDIO\_ACF\).

### Procedure {#firmware-procedure}

- python3 scripts/extract-wifi-firmware.py --verify
- python3 scripts/extract-bt-audio-firmware.py --check

### Development findings {#firmware-findings}

- proprietary-files.txt lists every firmware input with its source, SHA-256 and consumer.
- The audio DSP image is read in place from the device's firmware partition at boot \(package/FatVolume.c, read-only, bounds-checked\), so it is not embedded.

### Completion criteria {#firmware-completion}

- Firmware image enters UniXNU and publishes the framebuffer.

### Current limits {#firmware-limits}

- The camera register lists come from the stock ROM and are not committed; package/PipaCamera.cpp builds without them and stays off.

### Next action {#firmware-next_action}

- Attach a boot log of this revision.

### Evidence {#firmware-evidence}

- `source`: [read-only FAT16/32 reader for the firmware partition](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/de805df2780dd0924fc9b055582ff31e22623b6a/package/FatVolume.c)

## CPU and interrupts {#cpu}

`implemented`

### Hardware and dependencies {#cpu-inputs}

- 4x Cortex-A55 + 4x Cortex-A77 \(SM8250-AC\); no FEAT\_PAuth \(ID\_AA64ISAR1\_EL1 PAC fields zero\).

### Configuration {#cpu-configuration}

- arm64e profiles build with CONFIG\_XNU\_SW\_PAC=y.

### Procedure {#cpu-procedure}

- Boot with the selected profile; check all 8 cores reach their entry checkpoint.

### Development findings {#cpu-findings}

- All eight cores run under macOS 27.3 in RAM boots of builds from this code base \(owner's tablet\); not yet recorded for this exact revision.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint; timer and IPI work on each CPU.

### Current limits {#cpu-limits}

- Software PAC weakens pointer authentication; research use only.

### Next action {#cpu-next_action}

- Capture a boot log of this revision showing eight cores.

### Evidence {#cpu-evidence}

- `source`: [CPU and SW-PAC configuration](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/de805df2780dd0924fc9b055582ff31e22623b6a/board.toml)

## Memory and DMA {#memory}

`implemented`

Components: `ArmSmmu4K`.

### Hardware and dependencies {#memory-inputs}

- apps\_smmu \(SM8250\), stream IDs per device; 32-bit DMA limits of the audio DSP.

### Configuration {#memory-configuration}

- ArmSmmu4K kit; per-stream windows \(AprWindow.h gives stream 0x1801 a 256 KB window for the audio sample buffer\).

### Procedure {#memory-procedure}

- Build and boot; check each DMA user maps its window.

### Development findings {#memory-findings}

- No memory below 4 GiB was free for the DSP's 32-bit sample buffer; a dedicated SMMU window at 0x40000000 holding only that buffer solved it.
- The firmware leaves the system cache \(LLCC\) slices of the CPUs, SMMU table walks and write cache off; Linux activates them at start. With them on, random reads over 5-7 MiB take 26-101 ns instead of 92-140 \(package/SysCache.h, kern.pipa\_llcc; device-measured\).

### Completion criteria {#memory-completion}

- Each DMA engine accesses only its allocated range.

### Current limits {#memory-limits}

- The GPU slice of the system cache is not used.

### Next action {#memory-next_action}

- Record a boot log with the SMMU windows.

### Evidence {#memory-evidence}

- `source`: [audio DSP SMMU window](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/de805df2780dd0924fc9b055582ff31e22623b6a/package/AprWindow.h)

## Storage and root {#storage}

`implemented`

Components: `RamBlock`, `VirtioMmioBlock`, `VerifiedRoot`, `AppleKeyStoreState`.

### Hardware and dependencies {#storage-inputs}

- UFS 3.1 \(LUN0 userdata sda34, 106.59 GiB\); OS, SystemOS and App windows inside userdata for macOS 27.3.

### Configuration {#storage-configuration}

- board.toml \[userdata\] windows from the selected OS profile.

### Procedure {#storage-procedure}

- Build the userdata payload; RAM boot; check the root volume mounts and launchd starts.

### Development findings {#storage-findings}

- The macOS 27.3 root mounts from the userdata windows and the desktop starts in RAM boots of builds from this code base.

### Completion criteria {#storage-completion}

- Root mounts, launchd starts, writes persist in the Data region.

### Current limits {#storage-limits}

- Not re-measured for this exact revision.

### Next action {#storage-next_action}

- Record a boot log of this revision.

### Evidence {#storage-evidence}

- `source`: [userdata windows](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/de805df2780dd0924fc9b055582ff31e22623b6a/board.toml)

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- UEFI GOP framebuffer 1800x2880 portrait panel; macOS 27.3 IOMobileFramebufferLegacy ABI from the 26C5035r kernelcache.

### Configuration {#display-configuration}

- GopFramebuffer NativeLegacyDisplay with -DNATIVE\_LEGACY\_MACOS=1.

### Procedure {#display-procedure}

- Build; RAM boot; check WindowServer presents to the panel.

### Development findings {#display-findings}

- macOS rotates the desktop itself when the display is set to 90 or 270 degrees, but sends a second rectangle smaller than the display \(39,116,1722,2755 at 1800x2880\); GopFramebuffer's validateSwap must accept a rectangle inside the display, or every rotated frame is rejected and the picture freezes. That change is in patches/submodules/GopFramebuffer.patch.

### Completion criteria {#display-completion}

- WindowServer frames reach the panel; rotation from macOS works.

### Current limits {#display-limits}

- Rotation needs patches/submodules/GopFramebuffer.patch.

### Next action {#display-next_action}

- Send the validateSwap change to UniXNU GopFramebuffer.

### Evidence {#display-evidence}

- `source`: [macOS 27.3 display bindings](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/de805df2780dd0924fc9b055582ff31e22623b6a/scripts/build-gop-legacy-display.py)

## Input {#input}

`host-verified`

Components: `ShengHidInput`, `QcomGeniSpi`, `ShengNovatekTouch`.

### Hardware and dependencies {#input-inputs}

- Novatek NT36532 on QUPv3 wrap0 SE4, TLMM GPIO 8..11, IRQ GPIO 39; Xiaomi Smart Pen \(WGP packet in the touch frame\).

### Configuration {#input-configuration}

- offline-hid-input=2 native touch screen; =3 touch screen and pen; 1 default.

### Procedure {#input-procedure}

- cc -std=c11 -Wall -Wextra -Werror -Ipackage package/TouchScrollTests.c -o /tmp/pipa-TouchScrollTests &amp;&amp; /tmp/pipa-TouchScrollTests

### Development findings {#input-findings}

- macOS 27's direct-touch processor takes a Digitizer / Touch Screen with ten contacts; the pen is reported as a Stylus inside the same application so it matches the same service. Touch and pen follow a rotated display without driver changes \(owner-observed on the tablet\).
- Trackpad scrolling stopped half way; the change in package/TouchArbiter.h fixed it \(owner-observed, 2026-12-27\).

### Completion criteria {#input-completion}

- Finger touch lands on windows; pen contacts arrive as a stylus.

### Current limits {#input-limits}

- Dragging a window with the pen needs a short hold.
- The pen charger is not tested.

### Next action {#input-next_action}

- Record a device log of this revision.

### Evidence {#input-evidence}

- `host`: [PASS](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/de805df2780dd0924fc9b055582ff31e22623b6a/docs/evidence/host-TouchScrollTests.txt)
  Command: <code>cc -std=c11 -Wall -Wextra -Werror -Ipackage package/TouchScrollTests.c -o /tmp/pipa-TouchScrollTests &amp;&amp; /tmp/pipa-TouchScrollTests</code>. Revision: `b3e1d25e8a2ec475a9654d1077efe977e5af8733`.

## GPU {#gpu}

`host-verified`

Components: `AdrenoPM4`, `AdrenoFirmware`, `AirNir`.

### Hardware and dependencies {#gpu-inputs}

- Adreno 650 \(A6XX\), GMU/SQE/ZAP firmware from the stock ROM.

### Configuration {#gpu-configuration}

- Adreno650 driver, AdrenoMetal userland; NativeMetal with the A650 port \(patches/submodules/NativeMetal.patch on 0389d5f, Mesa.patch on 85fda3b\), selected by pipa-metal-v2=1; AdrenoMetal is the older userland.

### Procedure {#gpu-procedure}

- Build the driver as described in patches/submodules/README.md.
- In the patched NativeMetal checkout: python3 tools/run\_cpp\_tests.py
- Build; RAM boot; check WindowServer composites through the GPU.

### Development findings {#gpu-findings}

- Desktop compositing reaches about 100 fps in a Core Animation test with the NativeMetal A650 port.
- A copy between two private linear images at an offset that is not 64-byte aligned failed the whole command buffer, so Maps showed no text; it now goes through the 64-byte-pitched staging buffer.
- Scripted scrolling: System Settings about 52 frames/s, Maps about 48 \(device-measured, 2026-12-27\).

### Completion criteria {#gpu-completion}

- WindowServer composites through the GPU.

### Current limits {#gpu-limits}

- Maps stays below 60 frames/s.
- The driver is a patch on an older NativeMetal commit, not a branch of UniXNU/NativeMetal.

### Next action {#gpu-next_action}

- Upstream the NativeMetal A650 port to UniXNU/NativeMetal.

### Evidence {#gpu-evidence}

- `host`: [PASS: pm4\_a740\_test and compiler\_shim\_test, with the driver built from the published patches](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/de805df2780dd0924fc9b055582ff31e22623b6a/docs/evidence/host-NativeMetal.txt)
  Command: <code>python3 tools/run_cpp_tests.py</code>. Revision: `8eabd89570ec574946cc2b9454a30c6a9015d801`.
- `source`: [GMU bring-up](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/de805df2780dd0924fc9b055582ff31e22623b6a/package/A650Gmu.c)

## Network {#network}

`host-verified`

### Hardware and dependencies {#network-inputs}

- QCA6390 on PCIe0 \(Wi-Fi, ath11k\) and UART6 QUP0 SE6 \(Bluetooth, H4\); firmware from the stock ROM.

### Configuration {#network-configuration}

- pipa-wifi=&lt;1..5&gt;; Bluetooth daemons started as ordinary launchd jobs \(userland-shims/bluetooth\).

### Procedure {#network-procedure}

- cc -std=c11 -Wall -Wextra -Werror -Ipackage package/WifiPcieTests.c -o /tmp/pipa-WifiPcieTests &amp;&amp; /tmp/pipa-WifiPcieTests
- cc -std=c11 -Wall -Wextra -Werror -Ipackage package/BluetoothTests.c -o /tmp/pipa-BluetoothTests &amp;&amp; /tmp/pipa-BluetoothTests
- python3 drivers/PipaAth11kWifi/tools/build-pipa-ath11k.py --check

### Development findings {#network-findings}

- en1 appears to macOS as Wi-Fi \(PipaAirport, adapted from UniXNU-sheng WifiNet.cpp\); on the tablet it connected at -49 dBm and joined by hand in System Settings. Reliable Wi-Fi also needed MHI cache maintenance and ath11k DMA sync in the Linux sources taken from UniXNU/Ath12kWifi. Our other changes to that repository are in patches/submodules/Ath12kWifi.patch: without pointer authentication the SAE commit takes longer than a scan entry lives, so the join lost its network.
- The QCA6390 sends the in-band sleep wake byte 0xFD every 0.5 s even with sleep disabled; answering 0xFC stops it. With that, the controller comes up, scans and pairs \(owner-observed: iPhone and headset\).

### Completion criteria {#network-completion}

- Wi-Fi joins a network; Bluetooth pairs a device.

### Current limits {#network-limits}

- Automatic join at boot unreliable; headset audio crackles; pairings do not persist across restarts.

### Next action {#network-next_action}

- Send the MHI and ath11k fixes to UniXNU/Ath12kWifi.

### Evidence {#network-evidence}

- `host`: [PASS](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/de805df2780dd0924fc9b055582ff31e22623b6a/docs/evidence/host-WifiPcieTests.txt)
  Command: <code>cc -std=c11 -Wall -Wextra -Werror -Ipackage package/WifiPcieTests.c -o /tmp/pipa-WifiPcieTests &amp;&amp; /tmp/pipa-WifiPcieTests</code>. Revision: `b3e1d25e8a2ec475a9654d1077efe977e5af8733`.
- `host`: [PASS](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/de805df2780dd0924fc9b055582ff31e22623b6a/docs/evidence/host-BluetoothTests.txt)
  Command: <code>cc -std=c11 -Wall -Wextra -Werror -Ipackage package/BluetoothTests.c -o /tmp/pipa-BluetoothTests &amp;&amp; /tmp/pipa-BluetoothTests</code>. Revision: `b3e1d25e8a2ec475a9654d1077efe977e5af8733`.

## cellular {#cellular}

`not-applicable`

### Hardware and dependencies {#cellular-inputs}

- The Xiaomi Pad 6 has no modem.

### Configuration {#cellular-configuration}

- None.

### Procedure {#cellular-procedure}

- None.

### Development findings {#cellular-findings}

- pipa is sold with Wi-Fi only.

### Completion criteria {#cellular-completion}

- None.

### Current limits {#cellular-limits}

- No modem on this board.

### Next action {#cellular-next_action}

- None.

### Evidence {#cellular-evidence}

- `source`: [no modem in use](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/de805df2780dd0924fc9b055582ff31e22623b6a/dts/pipa.dts)

## Audio {#audio}

`host-verified`

### Hardware and dependencies {#audio-inputs}

- Audio DSP \(LPASS ADSP\), APR, four AW88261 amplifiers on i2c1/i2c3, TDM on GPIO137.

### Configuration {#audio-configuration}

- adsp=1 survey only; 2 start the DSP and wait for the sound command; 4 also set the amplifiers up at boot. Off by default.

### Procedure {#audio-procedure}

- cc -std=c11 -Wall -Wextra -Werror -Ipackage package/AudioTests.c -o /tmp/pipa-AudioTests &amp;&amp; /tmp/pipa-AudioTests

### Development findings {#audio-findings}

- The DSP's packets use an 8-word header; ADM routing needs mode 1 and topology 0x10312. On the tablet macOS listed Speaker \(2 ch, 48 kHz\), afplay streamed at exactly 48 kHz with 0 resyncs, and with adsp=4 the alert sound was audible \(owner-observed\).

### Completion criteria {#audio-completion}

- macOS plays through the speakers.

### Current limits {#audio-limits}

- Only one microphone \(of the array\) is used.

### Next action {#audio-next_action}

- Bring up the second microphone.

### Evidence {#audio-evidence}

- `host`: [PASS](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/de805df2780dd0924fc9b055582ff31e22623b6a/docs/evidence/host-AudioTests.txt)
  Command: <code>cc -std=c11 -Wall -Wextra -Werror -Ipackage package/AudioTests.c -o /tmp/pipa-AudioTests &amp;&amp; /tmp/pipa-AudioTests</code>. Revision: `b3e1d25e8a2ec475a9654d1077efe977e5af8733`.

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- Battery and charger \(fuel gauge, USB-C, fast charge\), thermal sensors.

### Configuration {#power-configuration}

- NativeBattery, PipaFastCharge, PipaThermal, PipaUsbC in the display build.

### Procedure {#power-procedure}

- Build; RAM boot; read the battery and charging state.

### Development findings {#power-findings}

- Charging was measured on the tablet in earlier builds \(+1.31 A at 2 min\).
- The balanced CPU heat curve cut the fast cores from 65 C on, several times a second; full speed to 75 C with a ramp to 92 C, together with the system cache slices, opens applications 11-34 % faster \(device-measured, macOS 27.3\).

### Completion criteria {#power-completion}

- macOS reports battery and charging.

### Current limits {#power-limits}

- Not re-measured for this revision.

### Next action {#power-next_action}

- Record a battery log of this revision.

### Evidence {#power-evidence}

- `source`: [battery and charger driver](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/de805df2780dd0924fc9b055582ff31e22623b6a/package/NativeBattery.cpp)

## Image assembly {#packaging}

`implemented`

### Hardware and dependencies {#packaging-inputs}

- UniXNU payload and runtime builders; owner-supplied IPSW.

### Configuration {#packaging-configuration}

- board.toml \[payload\] and \[runtime\] sections.

### Procedure {#packaging-procedure}

- ./unixnu build kernel / runtime / payload with --os macos-27

### Development findings {#packaging-findings}

- patches/submodules holds the changes to other repositories \(GPU, Wi-Fi, storage, display, CPU\), each with its base commit; the Metal driver builds from NativeMetal.patch, Mesa.patch and scripts/nativemetal.
- No Apple binaries are committed; the IPSW is supplied by the owner.

### Completion criteria {#packaging-completion}

- The boot image builds from the owner's inputs.

### Current limits {#packaging-limits}

- Installing needs the image shrunk to the 192 MiB boot partition \(docs/INSTALL-PERSISTENT.md\).

### Next action {#packaging-next_action}

- Publish a CI build artifact.

### Evidence {#packaging-evidence}

- `source`: [payload and runtime configuration](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/de805df2780dd0924fc9b055582ff31e22623b6a/board.toml)

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- Host tests per subsystem; check-pipa.py.

### Configuration {#diagnostics-configuration}

- CI workflow .github/workflows/ci.yml.

### Procedure {#diagnostics-procedure}

- python3 scripts/check-pipa.py --board-only

### Development findings {#diagnostics-findings}

- check-pipa.py --board-only passes on this revision.

### Completion criteria {#diagnostics-completion}

- All host checks pass in CI.

### Current limits {#diagnostics-limits}

- Device logs are not yet attached as artifacts.

### Next action {#diagnostics-next_action}

- Attach device logs to releases.

### Evidence {#diagnostics-evidence}

- `source`: [board checks](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/de805df2780dd0924fc9b055582ff31e22623b6a/scripts/check-pipa.py)

</div>
