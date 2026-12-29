# OnePlus 15 \(Infiniti, SM8850 / Canoe\) — hardware source preview

[wanwei1028/UniXNU-infiniti](https://github.com/wanwei1028/UniXNU-infiniti)

<div v-pre>

OnePlus 15 PLK110 community hardware and xMetal source preview. Earlier integrated builds reached SpringBoard. Boot209 runtime tests remain pending.

源记录: [porting.toml](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/porting.toml), `bbd26aba97571fdc8e6295b9b4b3a040cb70e885`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `implemented` |
| [固件与启动](#firmware) | `implemented` |
| [CPU 与中断](#cpu) | `implemented` |
| [内存与 DMA](#memory) | `implemented` |
| [存储与根卷](#storage) | `planned` |
| [显示](#display) | `implemented` |
| [输入](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [video](#video) | `implemented` |
| [sensors](#sensors) | `implemented` |
| [usb](#usb) | `implemented` |
| [网络](#network) | `planned` |
| [cellular](#cellular) | `planned` |
| [音频](#audio) | `implemented` |
| [电源](#power) | `implemented` |
| [镜像组装](#packaging) | `planned` |
| [诊断](#diagnostics) | `implemented` |

## 配置 {#configuration}

`implemented`

组件: `ArmDTPlatform`, `XnuPrelink`, `AppleKeyStoreState`.

### 硬件与依赖 {#configuration-inputs}

- Use the framework revision in the README with Python 3.11 or later and Git.

### 配置 {#configuration-configuration}

- The target is infiniti on SM8850 with the arm64e iPhone17,2 source profile for 24A446.

### 操作步骤 {#configuration-procedure}

- Run fetch, defconfig, status and tree with the full profile name. Compare the resolved paths and revisions with the source lock.

### 开发经验 {#configuration-findings}

- The board provides its own OS metadata. The numeric 27 alias selects iPadOS. The SM8850 dependency is a public Git feed.

### 完成条件 {#configuration-completion}

- Resolve all source layers on a fresh checkout with matching pins.

### 当前范围 {#configuration-limits}

- The profile provides source selection and configuration. Full prelink and runtime inputs are outside this preview.

### 下一步 {#configuration-next_action}

- Repeat the source checks after each framework or feed update.

### 证据 {#configuration-evidence}

- `source`: [The board provides its own OS metadata. The numeric 27 alias selects iPadOS. The SM8850 dependency is a public Git feed.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/board.toml)

## 固件与启动 {#firmware}

`implemented`

组件: `DarwinBoot`.

### 硬件与依赖 {#firmware-inputs}

- Use the pinned Mu-Silicium hardware reference and a separately verified loader.

### 配置 {#firmware-configuration}

- The reference DSC is infinitiPkg. The observed phone used a direct Canoe boot entry.

### 操作步骤 {#firmware-procedure}

- Compare the DSC and display reservation with the board DTS and check local firmware hashes before separate integration.

### 开发经验 {#firmware-findings}

- Earlier direct Canoe boots reached SpringBoard. The four Adreno files are identified by digest and size.

### 完成条件 {#firmware-completion}

- Verify the exact loader build, console, display handoff and recovery path.

### 当前范围 {#firmware-limits}

- The vendor OTA build and source partitions of the four files still need confirmation.

### 下一步 {#firmware-next_action}

- Identify the source OTA and repeat handoff testing for a newly built loader.

### 证据 {#firmware-evidence}

- `source`: [Earlier direct Canoe boots reached SpringBoard. The four Adreno files are identified by digest and size.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/proprietary-files.txt)

## CPU 与中断 {#cpu}

`implemented`

组件: `ArmCpu`.

### 硬件与依赖 {#cpu-inputs}

- Use the 19.2 MHz counter and verify the six plus two CPU topology.

### 配置 {#cpu-configuration}

- The common layer supplies CPU nodes and the board supplies frequency, bandwidth and residency policy.

### 操作步骤 {#cpu-procedure}

- Run the frequency selection and counter tests, then compare per-core state and interrupt delivery on a target.

### 开发经验 {#cpu-findings}

- An earlier diagnostic observed eight CPUs and exchanged interrupts with seven secondaries. Host cases cover local policy decisions.

### 完成条件 {#cpu-completion}

- Repeat cold start, idle and wake with every CPU registered once.

### 当前范围 {#cpu-limits}

- Public upstream components differ from the experimental startup changes used on the phone.

### 下一步 {#cpu-next_action}

- Recheck full CPU affinities and per-core wake interrupts after integration.

### 证据 {#cpu-evidence}

- `source`: [An earlier diagnostic observed eight CPUs and exchanged interrupts with seven secondaries. Host cases cover local policy decisions.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/package/InfinitiCpuDvfs.h)

## 内存与 DMA {#memory}

`implemented`

### 硬件与依赖 {#memory-inputs}

- Use the SM8850 DTSI, measured DRAM map and reserved ranges.

### 配置 {#memory-configuration}

- The initial board DTS uses a 2 GiB test window and describes the display and GPU reservations.

### 操作步骤 {#memory-procedure}

- Compile the DTS with the pinned SoC include path and inspect the memory ranges.

### 开发经验 {#memory-findings}

- The display reservation matches the pinned Mu-Silicium reference. A separate earlier loader diagnostic exercised high memory.

### 完成条件 {#memory-completion}

- Reconcile every region with the loader map and verify DMA ownership.

### 当前范围 {#memory-limits}

- The initial DTS window and the integrated loader memory allocation are different test configurations.

### 下一步 {#memory-next_action}

- Record the final boot map and validate each DMA master independently.

### 证据 {#memory-evidence}

- `source`: [The display reservation matches the pinned Mu-Silicium reference. A separate earlier loader diagnostic exercised high memory.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/dts/infiniti.dts)

## 存储与根卷 {#storage}

`planned`

组件: `VerifiedRoot`, `RamBlock`.

### 硬件与依赖 {#storage-inputs}

- Check the actual device partition map and retain recovery media.

### 配置 {#storage-configuration}

- The layout describes the dedicated unixnu partition on the original test unit.

### 操作步骤 {#storage-procedure}

- Compare partition names, sector size and bounds without writing.

### 开发经验 {#storage-findings}

- Earlier integrated boot files were checked after unmount. The public configuration contains no device volume identity.

### 完成条件 {#storage-completion}

- Verify storage startup, data persistence and clean shutdown with a separate installation.

### 当前范围 {#storage-limits}

- A different partition layout may use different bounds. Private storage integration is excluded.

### 下一步 {#storage-next_action}

- Repeat read-only geometry and mount checks before any installation work.

### 证据 {#storage-evidence}

- `source`: [Earlier integrated boot files were checked after unmount. The public configuration contains no device volume identity.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/board.toml)

## 显示 {#display}

`implemented`

组件: `GopFramebuffer`.

### 硬件与依赖 {#display-inputs}

- Use PLK110 panel timings, DPU and the firmware framebuffer.

### 配置 {#display-configuration}

- Keep DCS, backlight and direct scanout policy board-local.

### 操作步骤 {#display-procedure}

- Run the panel recovery and scanout tests, then compare panel interrupts, latches and content changes.

### 开发经验 {#display-findings}

- Boot206 scrolling showed 120.45 panel interrupts per second and 74.45 latches per second. The sampled region changed 66.82 times per second.

### 完成条件 {#display-completion}

- Sustain 120 distinct frames per second during scrolling and app transitions with no ghosting.

### 当前范围 {#display-limits}

- A region digest is a partial observation. Panel refresh alone cannot establish content rate.

### 下一步 {#display-next_action}

- Measure full-frame presentation intervals and visible response after wake.

### 证据 {#display-evidence}

- `source`: [Boot206 scrolling showed 120.45 panel interrupts per second and 74.45 latches per second. The sampled region changed 66.82 times per second.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/package/InfinitiDpuDirect.cpp)

## 输入 {#input}

`implemented`

### 硬件与依赖 {#input-inputs}

- Use the board touch transport and known contact sequences.

### 配置 {#input-configuration}

- Board code translates touch contacts into reports.

### 操作步骤 {#input-procedure}

- Replay synthetic contact sequences and check releases and slot reuse.

### 开发经验 {#input-findings}

- Synthetic input tests exercise contact state without recording user gestures.

### 完成条件 {#input-completion}

- Verify multi-touch, rotation and gesture cancellation on the panel.

### 当前范围 {#input-limits}

- The source check uses simulated contact input.

### 下一步 {#input-next_action}

- Correlate touch events with visible frame changes on a running build.

### 证据 {#input-evidence}

- `source`: [Synthetic input tests exercise contact state without recording user gestures.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/package/InfinitiTouchProbe.cpp)

## GPU {#gpu}

`implemented`

### 硬件与依赖 {#gpu-inputs}

- Use the pinned Adreno 840 common layer, the framework client and an Xcode 27 toolchain.

### 配置 {#gpu-configuration}

- Board tables supply the GMU operating points. The Metal client consumes the shared compiler and GPU command helpers.

### 操作步骤 {#gpu-procedure}

- Run the transport and SDK checks in the driver README. Test compiler fixtures and actual GPU work separately.

### 开发经验 {#gpu-findings}

- The public client declares two surface mapping requirements. The host transport and six-class entry audit ran against the public framework.

### 完成条件 {#gpu-completion}

- Execute graphics and compute workloads on A840 with correct readback and a complete GPU benchmark.

### 当前范围 {#gpu-limits}

- A successful SDK audit does not measure full Metal support. The boot209 GPU run is outstanding.

### 下一步 {#gpu-next_action}

- Check device capability negotiation, texture import and MPS workloads.

### 证据 {#gpu-evidence}

- `source`: [The public client declares two surface mapping requirements. The host transport and six-class entry audit ran against the public framework.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/drivers/xMetal/README.md)

## video {#video}

`implemented`

### 硬件与依赖 {#video-inputs}

- Use the GPL Iris core, pinned Linux dependencies and ArmSmmu4K.

### 配置 {#video-configuration}

- This snapshot contains the HFI, buffer, VPU and mapping code.

### 操作步骤 {#video-procedure}

- Run the nine host decoder tests, then compare decoded and presented frames on a complete integration.

### 开发经验 {#video-findings}

- On boot208 the Safari and Douyin sessions decoded frames without reported drops while texture allocation errors persisted.

### 完成条件 {#video-completion}

- Show continuous visible playback in both apps with correct colors and timing.

### 当前范围 {#video-limits}

- The platform video service bridge and vendor firmware are outside this snapshot.

### 下一步 {#video-next_action}

- Verify IOSurface reuse and presentation on the installed candidate.

### 证据 {#video-evidence}

- `source`: [On boot208 the Safari and Douyin sessions decoded frames without reported drops while texture allocation errors persisted.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/drivers/QcomIris/README.md)

## sensors {#sensors}

`implemented`

### 硬件与依赖 {#sensors-inputs}

- Use SSC packets, ambient-light events and the board HID report layouts.

### 配置 {#sensors-configuration}

- Transport parsing is common and reporting policy is board-specific.

### 操作步骤 {#sensors-procedure}

- Run synthetic samples, then repeat cover, uncover and lift tests on the device.

### 开发经验 {#sensors-findings}

- Boot206 recorded a raise event and changing lux while the visible brightness stayed unchanged.

### 完成条件 {#sensors-completion}

- Observe consistent wake and visible brightness adjustment without a flash.

### 当前范围 {#sensors-limits}

- The local calibration registry and sensor firmware are excluded.

### 下一步 {#sensors-next_action}

- Correlate sensor events, display requests and measured luminance.

### 证据 {#sensors-evidence}

- `source`: [Boot206 recorded a raise event and changing lux while the visible brightness stayed unchanged.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/package/InfinitiHidAccelReport.h)

## usb {#usb}

`implemented`

### 硬件与依赖 {#usb-inputs}

- Check connector role and power negotiation.

### 配置 {#usb-configuration}

- USB policy lives in the board kit and register definitions in the common layer.

### 操作步骤 {#usb-procedure}

- Run the power-policy tests and record reconnect behavior after boot.

### 开发经验 {#usb-findings}

- An earlier integrated boot restored USB access. The source tests exercise power state transitions.

### 完成条件 {#usb-completion}

- Validate attach, detach, role change and resume.

### 当前范围 {#usb-limits}

- Physical transport qualification requires the complete runtime.

### 下一步 {#usb-next_action}

- Repeat with controlled cables and power sources.

### 证据 {#usb-evidence}

- `source`: [An earlier integrated boot restored USB access. The source tests exercise power state transitions.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/package/UsbPowerPolicy.h)

## 网络 {#network}

`planned`

### 硬件与依赖 {#network-inputs}

- Identify each radio, board power sequence and applicable firmware.

### 配置 {#network-configuration}

- Wireless integration remains separate from this source preview.

### 操作步骤 {#network-procedure}

- Verify power-up, interface registration and reconnect after suspend.

### 开发经验 {#network-findings}

- No complete wireless driver is selected by the public profile.

### 完成条件 {#network-completion}

- Test association and Bluetooth connections after suspend.

### 当前范围 {#network-limits}

- Board firmware and provisioning are outside the public tests.

### 下一步 {#network-next_action}

- Qualify the radio dependencies before enabling components.

### 证据 {#network-evidence}

- `source`: [No complete wireless driver is selected by the public profile.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/board.toml)

## cellular {#cellular}

`planned`

### 硬件与依赖 {#cellular-inputs}

- Use the board modem topology and common message transport.

### 配置 {#cellular-configuration}

- Only shared protocol helpers are published.

### 操作步骤 {#cellular-procedure}

- Test message parsing with synthetic inputs.

### 开发经验 {#cellular-findings}

- A working transport is insufficient evidence of network registration.

### 完成条件 {#cellular-completion}

- Verify registration and data service on the actual modem.

### 当前范围 {#cellular-limits}

- No board modem or carrier provisioning is included.

### 下一步 {#cellular-next_action}

- Validate modem power and transport independently.

### 证据 {#cellular-evidence}

- `source`: [A working transport is insufficient evidence of network registration.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/docs/HARDWARE.md)

## 音频 {#audio}

`implemented`

### 硬件与依赖 {#audio-inputs}

- Use board pin descriptions and the shared AudioReach GPR transport.

### 配置 {#audio-configuration}

- Keep routing defaults in the device repository.

### 操作步骤 {#audio-procedure}

- Inspect the route configuration and run the common GPR host test.

### 开发经验 {#audio-findings}

- The public board adapters separate pin and route choices from the transport.

### 完成条件 {#audio-completion}

- Verify playback and capture on actual endpoints.

### 当前范围 {#audio-limits}

- Factory amplifier tuning and integrated audio services are excluded.

### 下一步 {#audio-next_action}

- Confirm route selection on the target before enabling endpoints.

### 证据 {#audio-evidence}

- `source`: [The public board adapters separate pin and route choices from the transport.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/package/board-support/InfinitiAudioReach.c)

## 电源 {#power}

`implemented`

### 硬件与依赖 {#power-inputs}

- Use board thermistors, SoC sensors and validated thermal policy.

### 配置 {#power-configuration}

- Portable tests use a synthetic policy fixture.

### 操作步骤 {#power-procedure}

- Run battery guard, thermal and SPMI tests without changing the device.

### 开发经验 {#power-findings}

- Host tests cover sensor limits and state transitions.

### 完成条件 {#power-completion}

- Compare heating and cooling transitions with a controlled device baseline.

### 当前范围 {#power-limits}

- The host fixture carries no production thermal calibration.

### 下一步 {#power-next_action}

- Verify real sensor scaling and thermal response before deployment.

### 证据 {#power-evidence}

- `source`: [Host tests cover sensor limits and state transitions.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/package/README.md)

## 镜像组装 {#packaging}

`planned`

### 硬件与依赖 {#packaging-inputs}

- Use the locked sources and original device package entry point.

### 配置 {#packaging-configuration}

- The public workflow runs configuration and patch planning.

### 操作步骤 {#packaging-procedure}

- Run the documented release check in the same framework checkout.

### 开发经验 {#packaging-findings}

- The integrated boot209 package had seven matching file readbacks. The public workflow publishes no images.

### 完成条件 {#packaging-completion}

- Reproduce a bootable build from a separately qualified integration and verify recovery.

### 当前范围 {#packaging-limits}

- Complete runtime and vendor inputs are not part of this preview.

### 下一步 {#packaging-next_action}

- Verify all deployment dependencies with explicit version pins before image qualification.

### 证据 {#packaging-evidence}

- `source`: [The integrated boot209 package had seven matching file readbacks. The public workflow publishes no images.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/scripts/package.sh)

## 诊断 {#diagnostics}

`implemented`

### 硬件与依赖 {#diagnostics-inputs}

- Use the host toolchain and synthetic fixtures.

### 配置 {#diagnostics-configuration}

- The hardware runner groups board-only checks and cross-repository tests.

### 操作步骤 {#diagnostics-procedure}

- Pass the pinned SM8850 checkout to the hardware script.

### 开发经验 {#diagnostics-findings}

- The complete board runner exercised 34 checks including five cross-repository cases.

### 完成条件 {#diagnostics-completion}

- Retain reproducible commands and distinguish host, installation and device results.

### 当前范围 {#diagnostics-limits}

- Raw diagnostics and phone identifiers stay outside the repository.

### 下一步 {#diagnostics-next_action}

- Update the relevant area when a source change affects the evidence.

### 证据 {#diagnostics-evidence}

- `source`: [The complete board runner exercised 34 checks including five cross-repository cases.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/scripts/hardware/check.sh)

</div>
