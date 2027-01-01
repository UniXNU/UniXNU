# OnePlus 15 \(Infiniti, SM8850 / Canoe\) — hardware source preview

[wanwei1028/UniXNU-infiniti](https://github.com/wanwei1028/UniXNU-infiniti)

<div v-pre>

OnePlus 15 PLK110 community hardware and xMetal source preview. Earlier integrated builds reached SpringBoard. Boot209 runtime tests remain pending.

Source record: [porting.toml](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/porting.toml), `bbd26aba97571fdc8e6295b9b4b3a040cb70e885`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `planned` |
| [Display](#display) | `implemented` |
| [Input](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [video](#video) | `implemented` |
| [sensors](#sensors) | `implemented` |
| [usb](#usb) | `implemented` |
| [Network](#network) | `planned` |
| [cellular](#cellular) | `planned` |
| [Audio](#audio) | `implemented` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `planned` |
| [Diagnostics](#diagnostics) | `implemented` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `XnuPrelink`, `AppleKeyStoreState`.

### Hardware and dependencies {#configuration-inputs}

- Use the framework revision in the README with Python 3.11 or later and Git.

### Configuration {#configuration-configuration}

- The target is infiniti on SM8850 with the arm64e iPhone17,2 source profile for 24A446.

### Procedure {#configuration-procedure}

- Run fetch, defconfig, status and tree with the full profile name. Compare the resolved paths and revisions with the source lock.

### Development findings {#configuration-findings}

- The board provides its own OS metadata. The numeric 27 alias selects iPadOS. The SM8850 dependency is a public Git feed.

### Completion criteria {#configuration-completion}

- Resolve all source layers on a fresh checkout with matching pins.

### Current limits {#configuration-limits}

- The profile provides source selection and configuration. Full prelink and runtime inputs are outside this preview.

### Next action {#configuration-next_action}

- Repeat the source checks after each framework or feed update.

### Evidence {#configuration-evidence}

- `source`: [The board provides its own OS metadata. The numeric 27 alias selects iPadOS. The SM8850 dependency is a public Git feed.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/board.toml)

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Use the pinned Mu-Silicium hardware reference and a separately verified loader.

### Configuration {#firmware-configuration}

- The reference DSC is infinitiPkg. The observed phone used a direct Canoe boot entry.

### Procedure {#firmware-procedure}

- Compare the DSC and display reservation with the board DTS and check local firmware hashes before separate integration.

### Development findings {#firmware-findings}

- Earlier direct Canoe boots reached SpringBoard. The four Adreno files are identified by digest and size.

### Completion criteria {#firmware-completion}

- Verify the exact loader build, console, display handoff and recovery path.

### Current limits {#firmware-limits}

- The vendor OTA build and source partitions of the four files still need confirmation.

### Next action {#firmware-next_action}

- Identify the source OTA and repeat handoff testing for a newly built loader.

### Evidence {#firmware-evidence}

- `source`: [Earlier direct Canoe boots reached SpringBoard. The four Adreno files are identified by digest and size.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/proprietary-files.txt)

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Use the 19.2 MHz counter and verify the six plus two CPU topology.

### Configuration {#cpu-configuration}

- The common layer supplies CPU nodes and the board supplies frequency, bandwidth and residency policy.

### Procedure {#cpu-procedure}

- Run the frequency selection and counter tests, then compare per-core state and interrupt delivery on a target.

### Development findings {#cpu-findings}

- An earlier diagnostic observed eight CPUs and exchanged interrupts with seven secondaries. Host cases cover local policy decisions.

### Completion criteria {#cpu-completion}

- Repeat cold start, idle and wake with every CPU registered once.

### Current limits {#cpu-limits}

- Public upstream components differ from the experimental startup changes used on the phone.

### Next action {#cpu-next_action}

- Recheck full CPU affinities and per-core wake interrupts after integration.

### Evidence {#cpu-evidence}

- `source`: [An earlier diagnostic observed eight CPUs and exchanged interrupts with seven secondaries. Host cases cover local policy decisions.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/package/InfinitiCpuDvfs.h)

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- Use the SM8850 DTSI, measured DRAM map and reserved ranges.

### Configuration {#memory-configuration}

- The initial board DTS uses a 2 GiB test window and describes the display and GPU reservations.

### Procedure {#memory-procedure}

- Compile the DTS with the pinned SoC include path and inspect the memory ranges.

### Development findings {#memory-findings}

- The display reservation matches the pinned Mu-Silicium reference. A separate earlier loader diagnostic exercised high memory.

### Completion criteria {#memory-completion}

- Reconcile every region with the loader map and verify DMA ownership.

### Current limits {#memory-limits}

- The initial DTS window and the integrated loader memory allocation are different test configurations.

### Next action {#memory-next_action}

- Record the final boot map and validate each DMA master independently.

### Evidence {#memory-evidence}

- `source`: [The display reservation matches the pinned Mu-Silicium reference. A separate earlier loader diagnostic exercised high memory.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/dts/infiniti.dts)

## Storage and root {#storage}

`planned`

Components: `VerifiedRoot`, `RamBlock`.

### Hardware and dependencies {#storage-inputs}

- Check the actual device partition map and retain recovery media.

### Configuration {#storage-configuration}

- The layout describes the dedicated unixnu partition on the original test unit.

### Procedure {#storage-procedure}

- Compare partition names, sector size and bounds without writing.

### Development findings {#storage-findings}

- Earlier integrated boot files were checked after unmount. The public configuration contains no device volume identity.

### Completion criteria {#storage-completion}

- Verify storage startup, data persistence and clean shutdown with a separate installation.

### Current limits {#storage-limits}

- A different partition layout may use different bounds. Private storage integration is excluded.

### Next action {#storage-next_action}

- Repeat read-only geometry and mount checks before any installation work.

### Evidence {#storage-evidence}

- `source`: [Earlier integrated boot files were checked after unmount. The public configuration contains no device volume identity.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/board.toml)

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- Use PLK110 panel timings, DPU and the firmware framebuffer.

### Configuration {#display-configuration}

- Keep DCS, backlight and direct scanout policy board-local.

### Procedure {#display-procedure}

- Run the panel recovery and scanout tests, then compare panel interrupts, latches and content changes.

### Development findings {#display-findings}

- Boot206 scrolling showed 120.45 panel interrupts per second and 74.45 latches per second. The sampled region changed 66.82 times per second.

### Completion criteria {#display-completion}

- Sustain 120 distinct frames per second during scrolling and app transitions with no ghosting.

### Current limits {#display-limits}

- A region digest is a partial observation. Panel refresh alone cannot establish content rate.

### Next action {#display-next_action}

- Measure full-frame presentation intervals and visible response after wake.

### Evidence {#display-evidence}

- `source`: [Boot206 scrolling showed 120.45 panel interrupts per second and 74.45 latches per second. The sampled region changed 66.82 times per second.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/package/InfinitiDpuDirect.cpp)

## Input {#input}

`implemented`

### Hardware and dependencies {#input-inputs}

- Use the board touch transport and known contact sequences.

### Configuration {#input-configuration}

- Board code translates touch contacts into reports.

### Procedure {#input-procedure}

- Replay synthetic contact sequences and check releases and slot reuse.

### Development findings {#input-findings}

- Synthetic input tests exercise contact state without recording user gestures.

### Completion criteria {#input-completion}

- Verify multi-touch, rotation and gesture cancellation on the panel.

### Current limits {#input-limits}

- The source check uses simulated contact input.

### Next action {#input-next_action}

- Correlate touch events with visible frame changes on a running build.

### Evidence {#input-evidence}

- `source`: [Synthetic input tests exercise contact state without recording user gestures.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/package/InfinitiTouchProbe.cpp)

## GPU {#gpu}

`implemented`

### Hardware and dependencies {#gpu-inputs}

- Use the pinned Adreno 840 common layer, the framework client and an Xcode 27 toolchain.

### Configuration {#gpu-configuration}

- Board tables supply the GMU operating points. The Metal client consumes the shared compiler and GPU command helpers.

### Procedure {#gpu-procedure}

- Run the transport and SDK checks in the driver README. Test compiler fixtures and actual GPU work separately.

### Development findings {#gpu-findings}

- The public client declares two surface mapping requirements. The host transport and six-class entry audit ran against the public framework.

### Completion criteria {#gpu-completion}

- Execute graphics and compute workloads on A840 with correct readback and a complete GPU benchmark.

### Current limits {#gpu-limits}

- A successful SDK audit does not measure full Metal support. The boot209 GPU run is outstanding.

### Next action {#gpu-next_action}

- Check device capability negotiation, texture import and MPS workloads.

### Evidence {#gpu-evidence}

- `source`: [The public client declares two surface mapping requirements. The host transport and six-class entry audit ran against the public framework.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/drivers/xMetal/README.md)

## video {#video}

`implemented`

### Hardware and dependencies {#video-inputs}

- Use the GPL Iris core, pinned Linux dependencies and ArmSmmu4K.

### Configuration {#video-configuration}

- This snapshot contains the HFI, buffer, VPU and mapping code.

### Procedure {#video-procedure}

- Run the nine host decoder tests, then compare decoded and presented frames on a complete integration.

### Development findings {#video-findings}

- On boot208 the Safari and Douyin sessions decoded frames without reported drops while texture allocation errors persisted.

### Completion criteria {#video-completion}

- Show continuous visible playback in both apps with correct colors and timing.

### Current limits {#video-limits}

- The platform video service bridge and vendor firmware are outside this snapshot.

### Next action {#video-next_action}

- Verify IOSurface reuse and presentation on the installed candidate.

### Evidence {#video-evidence}

- `source`: [On boot208 the Safari and Douyin sessions decoded frames without reported drops while texture allocation errors persisted.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/drivers/QcomIris/README.md)

## sensors {#sensors}

`implemented`

### Hardware and dependencies {#sensors-inputs}

- Use SSC packets, ambient-light events and the board HID report layouts.

### Configuration {#sensors-configuration}

- Transport parsing is common and reporting policy is board-specific.

### Procedure {#sensors-procedure}

- Run synthetic samples, then repeat cover, uncover and lift tests on the device.

### Development findings {#sensors-findings}

- Boot206 recorded a raise event and changing lux while the visible brightness stayed unchanged.

### Completion criteria {#sensors-completion}

- Observe consistent wake and visible brightness adjustment without a flash.

### Current limits {#sensors-limits}

- The local calibration registry and sensor firmware are excluded.

### Next action {#sensors-next_action}

- Correlate sensor events, display requests and measured luminance.

### Evidence {#sensors-evidence}

- `source`: [Boot206 recorded a raise event and changing lux while the visible brightness stayed unchanged.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/package/InfinitiHidAccelReport.h)

## usb {#usb}

`implemented`

### Hardware and dependencies {#usb-inputs}

- Check connector role and power negotiation.

### Configuration {#usb-configuration}

- USB policy lives in the board kit and register definitions in the common layer.

### Procedure {#usb-procedure}

- Run the power-policy tests and record reconnect behavior after boot.

### Development findings {#usb-findings}

- An earlier integrated boot restored USB access. The source tests exercise power state transitions.

### Completion criteria {#usb-completion}

- Validate attach, detach, role change and resume.

### Current limits {#usb-limits}

- Physical transport qualification requires the complete runtime.

### Next action {#usb-next_action}

- Repeat with controlled cables and power sources.

### Evidence {#usb-evidence}

- `source`: [An earlier integrated boot restored USB access. The source tests exercise power state transitions.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/package/UsbPowerPolicy.h)

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Identify each radio, board power sequence and applicable firmware.

### Configuration {#network-configuration}

- Wireless integration remains separate from this source preview.

### Procedure {#network-procedure}

- Verify power-up, interface registration and reconnect after suspend.

### Development findings {#network-findings}

- No complete wireless driver is selected by the public profile.

### Completion criteria {#network-completion}

- Test association and Bluetooth connections after suspend.

### Current limits {#network-limits}

- Board firmware and provisioning are outside the public tests.

### Next action {#network-next_action}

- Qualify the radio dependencies before enabling components.

### Evidence {#network-evidence}

- `source`: [No complete wireless driver is selected by the public profile.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/board.toml)

## cellular {#cellular}

`planned`

### Hardware and dependencies {#cellular-inputs}

- Use the board modem topology and common message transport.

### Configuration {#cellular-configuration}

- Only shared protocol helpers are published.

### Procedure {#cellular-procedure}

- Test message parsing with synthetic inputs.

### Development findings {#cellular-findings}

- A working transport is insufficient evidence of network registration.

### Completion criteria {#cellular-completion}

- Verify registration and data service on the actual modem.

### Current limits {#cellular-limits}

- No board modem or carrier provisioning is included.

### Next action {#cellular-next_action}

- Validate modem power and transport independently.

### Evidence {#cellular-evidence}

- `source`: [A working transport is insufficient evidence of network registration.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/docs/HARDWARE.md)

## Audio {#audio}

`implemented`

### Hardware and dependencies {#audio-inputs}

- Use board pin descriptions and the shared AudioReach GPR transport.

### Configuration {#audio-configuration}

- Keep routing defaults in the device repository.

### Procedure {#audio-procedure}

- Inspect the route configuration and run the common GPR host test.

### Development findings {#audio-findings}

- The public board adapters separate pin and route choices from the transport.

### Completion criteria {#audio-completion}

- Verify playback and capture on actual endpoints.

### Current limits {#audio-limits}

- Factory amplifier tuning and integrated audio services are excluded.

### Next action {#audio-next_action}

- Confirm route selection on the target before enabling endpoints.

### Evidence {#audio-evidence}

- `source`: [The public board adapters separate pin and route choices from the transport.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/package/board-support/InfinitiAudioReach.c)

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- Use board thermistors, SoC sensors and validated thermal policy.

### Configuration {#power-configuration}

- Portable tests use a synthetic policy fixture.

### Procedure {#power-procedure}

- Run battery guard, thermal and SPMI tests without changing the device.

### Development findings {#power-findings}

- Host tests cover sensor limits and state transitions.

### Completion criteria {#power-completion}

- Compare heating and cooling transitions with a controlled device baseline.

### Current limits {#power-limits}

- The host fixture carries no production thermal calibration.

### Next action {#power-next_action}

- Verify real sensor scaling and thermal response before deployment.

### Evidence {#power-evidence}

- `source`: [Host tests cover sensor limits and state transitions.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/package/README.md)

## Image assembly {#packaging}

`planned`

### Hardware and dependencies {#packaging-inputs}

- Use the locked sources and original device package entry point.

### Configuration {#packaging-configuration}

- The public workflow runs configuration and patch planning.

### Procedure {#packaging-procedure}

- Run the documented release check in the same framework checkout.

### Development findings {#packaging-findings}

- The integrated boot209 package had seven matching file readbacks. The public workflow publishes no images.

### Completion criteria {#packaging-completion}

- Reproduce a bootable build from a separately qualified integration and verify recovery.

### Current limits {#packaging-limits}

- Complete runtime and vendor inputs are not part of this preview.

### Next action {#packaging-next_action}

- Verify all deployment dependencies with explicit version pins before image qualification.

### Evidence {#packaging-evidence}

- `source`: [The integrated boot209 package had seven matching file readbacks. The public workflow publishes no images.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/scripts/package.sh)

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- Use the host toolchain and synthetic fixtures.

### Configuration {#diagnostics-configuration}

- The hardware runner groups board-only checks and cross-repository tests.

### Procedure {#diagnostics-procedure}

- Pass the pinned SM8850 checkout to the hardware script.

### Development findings {#diagnostics-findings}

- The complete board runner exercised 34 checks including five cross-repository cases.

### Completion criteria {#diagnostics-completion}

- Retain reproducible commands and distinguish host, installation and device results.

### Current limits {#diagnostics-limits}

- Raw diagnostics and phone identifiers stay outside the repository.

### Next action {#diagnostics-next_action}

- Update the relevant area when a source change affects the evidence.

### Evidence {#diagnostics-evidence}

- `source`: [The complete board runner exercised 34 checks including five cross-repository cases.](https://github.com/wanwei1028/UniXNU-infiniti/blob/bbd26aba97571fdc8e6295b9b4b3a040cb70e885/scripts/hardware/check.sh)

</div>
