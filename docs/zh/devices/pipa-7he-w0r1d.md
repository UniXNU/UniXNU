# Xiaomi Pad 6 \(pipa, SM8250-AC\) \(7HE-W0R1D\)

[7HE-W0R1D/UniXNU-pipa-macos27](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27)

<div v-pre>

Xiaomi Pad 6 \(pipa, SM8250-AC\): UniXNU board for iPadOS 17.7.11 and macOS 27.3 \(26C5035r\). macOS 27.3 RAM-boots to the desktop with Wi-Fi, Bluetooth, speakers, touch and pen; research use \(software PAC\).

源记录: [porting.toml](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/a46c08e43b042ccc7841f643ca3b9522c71855ef/porting.toml), `a46c08e43b042ccc7841f643ca3b9522c71855ef`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `implemented` |
| [固件与启动](#firmware) | `implemented` |
| [CPU 与中断](#cpu) | `implemented` |
| [内存与 DMA](#memory) | `implemented` |
| [存储与根卷](#storage) | `implemented` |
| [显示](#display) | `implemented` |
| [输入](#input) | `host-verified` |
| [GPU](#gpu) | `implemented` |
| [网络](#network) | `host-verified` |
| [音频](#audio) | `host-verified` |
| [电源](#power) | `implemented` |
| [镜像组装](#packaging) | `implemented` |
| [诊断](#diagnostics) | `implemented` |

## 配置 {#configuration}

`implemented`

组件: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### 硬件与依赖 {#configuration-inputs}

- UniXNU core \(../unixnu-deps/UniXNU\), pinned component submodules in .gitmodules and unixnu.lock.
- OS profiles: ipados-17.7.11-21H461 \(default\), ipados-26.5.2-23F84, ipados-27.0.1-24A446, macos-27.3-26C5035r.

### 配置 {#configuration-configuration}

- board.toml \[board\] name=pipa, soc=SM8250, os\_profile=ipados-17.7.11-21H461; configs/pipa\_macos\_defconfig selects the macOS 27.3 profile \(--os macos-27\).

### 操作步骤 {#configuration-procedure}

- ./unixnu defconfig pipa\_macos\_defconfig -D &lt;device&gt; --out &lt;out&gt; --os macos-27
- ./unixnu build kernel -D &lt;device&gt; --out &lt;out&gt; --os macos-27

### 开发经验 {#configuration-findings}

- With Xcode 26 clang, the IOEthernetController binding check must accept &lt;symbol&gt;.ptrauth references whose plain symbol is bound; otherwise the macOS 27 build stops.
- The 26C5035r display bindings need collection slide 0x1f000000000 \(UniXNU scripts/data/ioaccelerator-base-abi-26C5035r.json\); 0xf000000000 makes the final link fail with B/BL out of range.
- build-gop-legacy-display.py looks for the 26C5035r kernelcache at &lt;out&gt;/ipsw/26C5035r/kernelcache.decompressed; when it is missing the macOS 27 display and Ethernet stage is skipped and the link fails on pipa\_eth\_\* symbols.

### 完成条件 {#configuration-completion}

- defconfig resolves every component; ./unixnu build kernel --os macos-27 completes.

### 当前范围 {#configuration-limits}

- The macOS 27 profile is research work: the A77/A55 cores have no PAC, so it relies on the software PAC stack \(HAS\_SW\_PAC\).

### 下一步 {#configuration-next_action}

- Record a CI artifact of the macOS 27 kernel build for this revision.

### 证据 {#configuration-evidence}

- `source`: [ptrauth binding fix and 26C5035r collection slide](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/a46c08e43b042ccc7841f643ca3b9522c71855ef/scripts/build-gop-legacy-display.py)

## 固件与启动 {#firmware}

`implemented`

### 硬件与依赖 {#firmware-inputs}

- Mu-Silicium uefi-pipa boots UniXNU; vendor firmware \(GMU, SQE, ZAP, touch, Wi-Fi, Bluetooth, amplifier tuning\) comes from the owner's stock ROM and is never committed.

### 配置 {#firmware-configuration}

- Firmware paths are passed at build time \(PIPA\_GMU\_FIRMWARE, PIPA\_SQE\_FIRMWARE, PIPA\_ZAP\_FIRMWARE, PIPA\_TOUCH\_FIRMWARE, PIPA\_AUDIO\_ACF\).

### 操作步骤 {#firmware-procedure}

- python3 scripts/extract-wifi-firmware.py --verify
- python3 scripts/extract-bt-audio-firmware.py --check

### 开发经验 {#firmware-findings}

- The audio DSP image is read in place from the device's firmware partition at boot \(package/FatVolume.c, read-only, bounds-checked\), so it is not embedded.

### 完成条件 {#firmware-completion}

- Firmware image enters UniXNU and publishes the framebuffer.

### 当前范围 {#firmware-limits}

- The camera register lists come from the stock ROM and are not committed; package/PipaCamera.cpp builds without them and stays off.

### 下一步 {#firmware-next_action}

- Attach a boot log of this revision.

### 证据 {#firmware-evidence}

- `source`: [read-only FAT16/32 reader for the firmware partition](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/a46c08e43b042ccc7841f643ca3b9522c71855ef/package/FatVolume.c)

## CPU 与中断 {#cpu}

`implemented`

### 硬件与依赖 {#cpu-inputs}

- 4x Cortex-A55 + 4x Cortex-A77 \(SM8250-AC\); no FEAT\_PAuth \(ID\_AA64ISAR1\_EL1 PAC fields zero\).

### 配置 {#cpu-configuration}

- arm64e profiles build with CONFIG\_XNU\_SW\_PAC=y.

### 操作步骤 {#cpu-procedure}

- Boot with the selected profile; check all 8 cores reach their entry checkpoint.

### 开发经验 {#cpu-findings}

- All eight cores run under macOS 27.3 in RAM boots of builds from this code base \(owner's tablet\); not yet recorded for this exact revision.

### 完成条件 {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint; timer and IPI work on each CPU.

### 当前范围 {#cpu-limits}

- Software PAC weakens pointer authentication; research use only.

### 下一步 {#cpu-next_action}

- Capture a boot log of this revision showing eight cores.

### 证据 {#cpu-evidence}

- `source`: [CPU and SW-PAC configuration](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/a46c08e43b042ccc7841f643ca3b9522c71855ef/board.toml)

## 内存与 DMA {#memory}

`implemented`

组件: `ArmSmmu4K`.

### 硬件与依赖 {#memory-inputs}

- apps\_smmu \(SM8250\), stream IDs per device; 32-bit DMA limits of the audio DSP.

### 配置 {#memory-configuration}

- ArmSmmu4K kit; per-stream windows \(AprWindow.h gives stream 0x1801 a 256 KB window for the audio sample buffer\).

### 操作步骤 {#memory-procedure}

- Build and boot; check each DMA user maps its window.

### 开发经验 {#memory-findings}

- No memory below 4 GiB was free for the DSP's 32-bit sample buffer; a dedicated SMMU window at 0x40000000 holding only that buffer solved it.
- The firmware leaves the system cache \(LLCC\) slices of the CPUs, SMMU table walks and write cache off; Linux activates them at start. With them on, random reads over 5-7 MiB take 26-101 ns instead of 92-140 \(package/SysCache.h, kern.pipa\_llcc; device-measured\).

### 完成条件 {#memory-completion}

- Each DMA engine accesses only its allocated range.

### 当前范围 {#memory-limits}

- The GPU slice of the system cache is not used.

### 下一步 {#memory-next_action}

- Record a boot log with the SMMU windows.

### 证据 {#memory-evidence}

- `source`: [audio DSP SMMU window](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/a46c08e43b042ccc7841f643ca3b9522c71855ef/package/AprWindow.h)

## 存储与根卷 {#storage}

`implemented`

组件: `RamBlock`, `VirtioMmioBlock`, `VerifiedRoot`, `AppleKeyStoreState`.

### 硬件与依赖 {#storage-inputs}

- UFS 3.1 \(LUN0 userdata sda34, 106.59 GiB\); OS, SystemOS and App windows inside userdata for macOS 27.3.

### 配置 {#storage-configuration}

- board.toml \[userdata\] windows from the selected OS profile.

### 操作步骤 {#storage-procedure}

- Build the userdata payload; RAM boot; check the root volume mounts and launchd starts.

### 开发经验 {#storage-findings}

- The macOS 27.3 root mounts from the userdata windows and the desktop starts in RAM boots of builds from this code base.

### 完成条件 {#storage-completion}

- Root mounts, launchd starts, writes persist in the Data region.

### 当前范围 {#storage-limits}

- Not re-measured for this exact revision.

### 下一步 {#storage-next_action}

- Record a boot log of this revision.

### 证据 {#storage-evidence}

- `source`: [userdata windows](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/a46c08e43b042ccc7841f643ca3b9522c71855ef/board.toml)

## 显示 {#display}

`implemented`

组件: `GopFramebuffer`.

### 硬件与依赖 {#display-inputs}

- UEFI GOP framebuffer 1800x2880 portrait panel; macOS 27.3 IOMobileFramebufferLegacy ABI from the 26C5035r kernelcache.

### 配置 {#display-configuration}

- GopFramebuffer NativeLegacyDisplay with -DNATIVE\_LEGACY\_MACOS=1.

### 操作步骤 {#display-procedure}

- Build; RAM boot; check WindowServer presents to the panel.

### 开发经验 {#display-findings}

- macOS rotates the desktop itself when the display is set to 90 or 270 degrees, but sends a second rectangle smaller than the display \(39,116,1722,2755 at 1800x2880\); GopFramebuffer's validateSwap must accept a rectangle inside the display, or every rotated frame is rejected and the picture freezes. That change belongs in UniXNU's GopFramebuffer and is not in this repository yet.

### 完成条件 {#display-completion}

- WindowServer frames reach the panel; rotation from macOS works.

### 当前范围 {#display-limits}

- Rotation needs the GopFramebuffer change above.

### 下一步 {#display-next_action}

- Send the validateSwap change to UniXNU GopFramebuffer.

### 证据 {#display-evidence}

- `source`: [macOS 27.3 display bindings](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/a46c08e43b042ccc7841f643ca3b9522c71855ef/scripts/build-gop-legacy-display.py)

## 输入 {#input}

`host-verified`

组件: `ShengHidInput`, `QcomGeniSpi`, `ShengNovatekTouch`.

### 硬件与依赖 {#input-inputs}

- Novatek NT36532 on QUPv3 wrap0 SE4, TLMM GPIO 8..11, IRQ GPIO 39; Xiaomi Smart Pen \(WGP packet in the touch frame\).

### 配置 {#input-configuration}

- offline-hid-input=2 native touch screen; =3 touch screen and pen; 1 default.

### 操作步骤 {#input-procedure}

- cc -std=c11 -Wall -Wextra -Werror -Ipackage package/TouchScrollTests.c -o /tmp/pipa-TouchScrollTests &amp;&amp; /tmp/pipa-TouchScrollTests

### 开发经验 {#input-findings}

- macOS 27's direct-touch processor takes a Digitizer / Touch Screen with ten contacts; the pen is reported as a Stylus inside the same application so it matches the same service. Touch and pen follow a rotated display without driver changes \(owner-observed on the tablet\).

### 完成条件 {#input-completion}

- Finger touch lands on windows; pen contacts arrive as a stylus.

### 当前范围 {#input-limits}

- Dragging a window with the pen needs a short hold.
- Trackpad scrolling could stop half way; the change for it is not yet judged by a person.

### 下一步 {#input-next_action}

- Record a device log of this revision.

### 证据 {#input-evidence}

- `host`: [PASS](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/a46c08e43b042ccc7841f643ca3b9522c71855ef/docs/evidence/host-TouchScrollTests.txt)
  Command: <code>cc -std=c11 -Wall -Wextra -Werror -Ipackage package/TouchScrollTests.c -o /tmp/pipa-TouchScrollTests &amp;&amp; /tmp/pipa-TouchScrollTests</code>. Revision: `b3e1d25e8a2ec475a9654d1077efe977e5af8733`.

## GPU {#gpu}

`implemented`

组件: `AdrenoPM4`, `AdrenoFirmware`, `AirNir`.

### 硬件与依赖 {#gpu-inputs}

- Adreno 650 \(A6XX\), GMU/SQE/ZAP firmware from the stock ROM.

### 配置 {#gpu-configuration}

- Adreno650 driver, AdrenoMetal userland; NativeMetal A650 port kept separately \(UniXNU/NativeMetal\).

### 操作步骤 {#gpu-procedure}

- Build; RAM boot; check WindowServer composites through the GPU.

### 开发经验 {#gpu-findings}

- Desktop compositing reaches about 100 fps in a Core Animation test with the NativeMetal A650 port \(separate repository\).

### 完成条件 {#gpu-completion}

- WindowServer composites through the GPU.

### 当前范围 {#gpu-limits}

- The NativeMetal A650 port is not in this repository.

### 下一步 {#gpu-next_action}

- Upstream the NativeMetal A650 port to UniXNU/NativeMetal.

### 证据 {#gpu-evidence}

- `source`: [GMU bring-up](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/a46c08e43b042ccc7841f643ca3b9522c71855ef/package/A650Gmu.c)

## 网络 {#network}

`host-verified`

### 硬件与依赖 {#network-inputs}

- QCA6390 on PCIe0 \(Wi-Fi, ath11k\) and UART6 QUP0 SE6 \(Bluetooth, H4\); firmware from the stock ROM.

### 配置 {#network-configuration}

- pipa-wifi=&lt;1..5&gt;; Bluetooth daemons started as ordinary launchd jobs \(userland-shims/bluetooth\).

### 操作步骤 {#network-procedure}

- cc -std=c11 -Wall -Wextra -Werror -Ipackage package/WifiPcieTests.c -o /tmp/pipa-WifiPcieTests &amp;&amp; /tmp/pipa-WifiPcieTests
- cc -std=c11 -Wall -Wextra -Werror -Ipackage package/BluetoothTests.c -o /tmp/pipa-BluetoothTests &amp;&amp; /tmp/pipa-BluetoothTests
- python3 drivers/PipaAth11kWifi/tools/build-pipa-ath11k.py --check

### 开发经验 {#network-findings}

- en1 appears to macOS as Wi-Fi \(PipaAirport, adapted from UniXNU-sheng WifiNet.cpp\); on the tablet it connected at -49 dBm and joined by hand in System Settings. Reliable Wi-Fi also needed MHI cache maintenance and ath11k DMA sync in the Linux sources taken from UniXNU/Ath12kWifi, which are not in this repository.
- The QCA6390 sends the in-band sleep wake byte 0xFD every 0.5 s even with sleep disabled; answering 0xFC stops it. With that, the controller comes up, scans and pairs \(owner-observed: iPhone and headset\).

### 完成条件 {#network-completion}

- Wi-Fi joins a network; Bluetooth pairs a device.

### 当前范围 {#network-limits}

- Automatic join at boot unreliable; headset audio crackles; pairings do not persist across restarts.

### 下一步 {#network-next_action}

- Send the MHI and ath11k fixes to UniXNU/Ath12kWifi.

### 证据 {#network-evidence}

- `host`: [PASS](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/a46c08e43b042ccc7841f643ca3b9522c71855ef/docs/evidence/host-WifiPcieTests.txt)
  Command: <code>cc -std=c11 -Wall -Wextra -Werror -Ipackage package/WifiPcieTests.c -o /tmp/pipa-WifiPcieTests &amp;&amp; /tmp/pipa-WifiPcieTests</code>. Revision: `b3e1d25e8a2ec475a9654d1077efe977e5af8733`.
- `host`: [PASS](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/a46c08e43b042ccc7841f643ca3b9522c71855ef/docs/evidence/host-BluetoothTests.txt)
  Command: <code>cc -std=c11 -Wall -Wextra -Werror -Ipackage package/BluetoothTests.c -o /tmp/pipa-BluetoothTests &amp;&amp; /tmp/pipa-BluetoothTests</code>. Revision: `b3e1d25e8a2ec475a9654d1077efe977e5af8733`.

## 音频 {#audio}

`host-verified`

### 硬件与依赖 {#audio-inputs}

- Audio DSP \(LPASS ADSP\), APR, four AW88261 amplifiers on i2c1/i2c3, TDM on GPIO137.

### 配置 {#audio-configuration}

- adsp=1 survey only; 2 start the DSP and wait for the sound command; 4 also set the amplifiers up at boot. Off by default.

### 操作步骤 {#audio-procedure}

- cc -std=c11 -Wall -Wextra -Werror -Ipackage package/AudioTests.c -o /tmp/pipa-AudioTests &amp;&amp; /tmp/pipa-AudioTests

### 开发经验 {#audio-findings}

- The DSP's packets use an 8-word header; ADM routing needs mode 1 and topology 0x10312. On the tablet macOS listed Speaker \(2 ch, 48 kHz\), afplay streamed at exactly 48 kHz with 0 resyncs, and with adsp=4 the alert sound was audible \(owner-observed\).

### 完成条件 {#audio-completion}

- macOS plays through the speakers.

### 当前范围 {#audio-limits}

- Only one microphone \(of the array\) is used.

### 下一步 {#audio-next_action}

- Bring up the second microphone.

### 证据 {#audio-evidence}

- `host`: [PASS](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/a46c08e43b042ccc7841f643ca3b9522c71855ef/docs/evidence/host-AudioTests.txt)
  Command: <code>cc -std=c11 -Wall -Wextra -Werror -Ipackage package/AudioTests.c -o /tmp/pipa-AudioTests &amp;&amp; /tmp/pipa-AudioTests</code>. Revision: `b3e1d25e8a2ec475a9654d1077efe977e5af8733`.

## 电源 {#power}

`implemented`

### 硬件与依赖 {#power-inputs}

- Battery and charger \(fuel gauge, USB-C, fast charge\), thermal sensors.

### 配置 {#power-configuration}

- NativeBattery, PipaFastCharge, PipaThermal, PipaUsbC in the display build.

### 操作步骤 {#power-procedure}

- Build; RAM boot; read the battery and charging state.

### 开发经验 {#power-findings}

- Charging was measured on the tablet in earlier builds \(+1.31 A at 2 min\).
- The balanced CPU heat curve cut the fast cores from 65 C on, several times a second; full speed to 75 C with a ramp to 92 C, together with the system cache slices, opens applications 11-34 % faster \(device-measured, macOS 27.3\).

### 完成条件 {#power-completion}

- macOS reports battery and charging.

### 当前范围 {#power-limits}

- Not re-measured for this revision.

### 下一步 {#power-next_action}

- Record a battery log of this revision.

### 证据 {#power-evidence}

- `source`: [battery and charger driver](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/a46c08e43b042ccc7841f643ca3b9522c71855ef/package/NativeBattery.cpp)

## 镜像组装 {#packaging}

`implemented`

### 硬件与依赖 {#packaging-inputs}

- UniXNU payload and runtime builders; owner-supplied IPSW.

### 配置 {#packaging-configuration}

- board.toml \[payload\] and \[runtime\] sections.

### 操作步骤 {#packaging-procedure}

- ./unixnu build kernel / runtime / payload with --os macos-27

### 开发经验 {#packaging-findings}

- No Apple binaries are committed; the IPSW is supplied by the owner.

### 完成条件 {#packaging-completion}

- The boot image builds from the owner's inputs.

### 当前范围 {#packaging-limits}

- Installing needs the image shrunk to the 192 MiB boot partition \(docs/INSTALL-PERSISTENT.md\).

### 下一步 {#packaging-next_action}

- Publish a CI build artifact.

### 证据 {#packaging-evidence}

- `source`: [payload and runtime configuration](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/a46c08e43b042ccc7841f643ca3b9522c71855ef/board.toml)

## 诊断 {#diagnostics}

`implemented`

### 硬件与依赖 {#diagnostics-inputs}

- Host tests per subsystem; check-pipa.py.

### 配置 {#diagnostics-configuration}

- CI workflow .github/workflows/ci.yml.

### 操作步骤 {#diagnostics-procedure}

- python3 scripts/check-pipa.py --board-only

### 开发经验 {#diagnostics-findings}

- check-pipa.py --board-only passes on this revision.

### 完成条件 {#diagnostics-completion}

- All host checks pass in CI.

### 当前范围 {#diagnostics-limits}

- Device logs are not yet attached as artifacts.

### 下一步 {#diagnostics-next_action}

- Attach device logs to releases.

### 证据 {#diagnostics-evidence}

- `source`: [board checks](https://github.com/7HE-W0R1D/UniXNU-pipa-macos27/blob/a46c08e43b042ccc7841f643ca3b9522c71855ef/scripts/check-pipa.py)

</div>
