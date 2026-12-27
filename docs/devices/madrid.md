# Xiaomi 18 Pro Max, offline hardware survey

[Logic-Studio/UniXNU-madrid](https://github.com/Logic-Studio/UniXNU-madrid)

<div v-pre>

Fresh Art v2 hardware and kernel port for V57AP. Boot and peripheral operation require target evidence.

Source record: [porting.toml](https://github.com/Logic-Studio/UniXNU-madrid/blob/f16845f2cc540dff22e35c11809ffc86f427178e/porting.toml), `f16845f2cc540dff22e35c11809ffc86f427178e`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `implemented` |
| [Input](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `implemented` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |
| [camera](#camera) | `implemented` |
| [sensors](#sensors) | `implemented` |
| [video](#video) | `implemented` |
| [baseband](#baseband) | `implemented` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#configuration-inputs}

- SM8975 SoC feed and the upstream arm64e and iOS 27 profiles.

### Configuration {#configuration-configuration}

- Resolve the device defconfig with a pinned Art common tree and no physical userdata fields.

### Procedure {#configuration-procedure}

- Run python3 tools/check\_board.py and review the resolved patches and archive order.

### Development findings {#configuration-findings}

- EFI and macOS kernel builds have independent workflows. The EFI workflow reuses the pinned UniXNU, SM8975 and QSH sources. QEMU-only test changes no longer rebuild XNU.

### Completion criteria {#configuration-completion}

- Match the locked source graph and the CPU code signing granule.

### Current limits {#configuration-limits}

- The selected OS identity alone cannot establish board compatibility.

### Next action {#configuration-next_action}

- Revalidate the CLI graph whenever upstream pins change.

### Evidence {#configuration-evidence}

- `source`: [The selected board resolves to V57AP with 107 ordered patches and an explicit IOAudio2 ABI provider.](https://github.com/Logic-Studio/UniXNU-madrid/blob/f16845f2cc540dff22e35c11809ffc86f427178e/board.toml)

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Madrid full OTA OS4.0.31.0.XEOCNXM and Apple iPhone18,3 build 24A446.

### Configuration {#firmware-configuration}

- Select the Art v2 base with Qualcomm ID 707 and overlay index zero.

### Procedure {#firmware-procedure}

- Reconstruct only boot, init\_boot, vendor\_boot and dtbo, then compare component hashes against the restore manifest.

### Development findings {#firmware-findings}

- The OTA ledger now covers 55 EROFS files. The four new Art v2 codec profiles yield eight common nonsecure video modes. All 51 existing file entries, PAS segments and SSC records are unchanged.

### Completion criteria {#firmware-completion}

- Match OTA operation and partition digests, restore pins and fileset IDs.

### Current limits {#firmware-limits}

- The UEFI handoff is unobserved. Presence of a firmware file does not identify the fitted part.

### Next action {#firmware-next_action}

- Check a target handoff for the actual silicon revision, memory and device identity.

### Evidence {#firmware-evidence}

- `source`: [Four base FDTs share one overlay. V57AP exposes all twelve selected roots in its 301-entry collection.](https://github.com/Logic-Studio/UniXNU-madrid/blob/f16845f2cc540dff22e35c11809ffc86f427178e/evidence/stock.json)

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Art GICv3, 19.2 MHz timer, eight possible CPU addresses.

### Configuration {#cpu-configuration}

- Expose CPU0, the GIC and the timer. Keep secondary CPUs disabled.

### Procedure {#cpu-procedure}

- Compile the hardware tree and verify the enabled ADT children with a temporary memory fixture.

### Development findings {#cpu-findings}

- The kernel audit requires video format and request checks. The code bounds dimensions before rounding and uses 64-bit integer products for fractional frame-rate and block limits.

### Completion criteria {#cpu-completion}

- Verify delivery of the boot CPU timer interrupt and stable scheduling.

### Current limits {#cpu-limits}

- PSCI secondary entry and power states have no measured handoff.

### Next action {#cpu-next_action}

- Capture timer and GIC state from the exact board before enabling another CPU.

### Evidence {#cpu-evidence}

- `source`: [The ArmCpu weak providers need storage at link time. A board patch defines them without initiating an idle transition.](https://github.com/Logic-Studio/UniXNU-madrid/blob/f16845f2cc540dff22e35c11809ffc86f427178e/patches/xnu/madrid-armcpu.patch)
- `host`: [Both kernels passed segment bounds and stack checks. DEVELOPMENT has the counter, RELEASE does not. Full prelink failed separately.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52127360940/job/161185899101)
  Command: <code>bash tools/build.sh reference</code>. Revision: `5647a5018f40ec169c7a880fb4f01b457fa70dbd`.

## Memory and DMA {#memory}

`implemented`

Components: `ArmSmmu4K`.

### Hardware and dependencies {#memory-inputs}

- Stock Art v2 reserved-memory node and upstream 4 KiB SMMU table builder.

### Configuration {#memory-configuration}

- Keep physical exclusions separate from IOVA pools and reject any invented DRAM bank.

### Procedure {#memory-procedure}

- Regenerate the exclusions with tools/reservations.py and compare with --check.

### Development findings {#memory-findings}

- The extracted map contains 64 fixed and 12 dynamically allocated reservations. The OTA omits populated RAM banks.

### Completion criteria {#memory-completion}

- Compare reservations with the firmware memory map and verify allocator ownership.

### Current limits {#memory-limits}

- The synthetic ADT is a serialization test and must never be packaged.

### Next action {#memory-next_action}

- Obtain real DRAM extents and boot-time exclusions.

### Evidence {#memory-evidence}

- `source`: [The extracted map contains 64 fixed and 12 dynamically allocated reservations. The OTA omits populated RAM banks.](https://github.com/Logic-Studio/UniXNU-madrid/blob/f16845f2cc540dff22e35c11809ffc86f427178e/dts/madrid-reserved.dtsi)

## Storage and root {#storage}

`implemented`

### Hardware and dependencies {#storage-inputs}

- LUN 0 GPT pair for the 16 GB and 1 TB variant and LUN 4 A/B partition tables.

### Configuration {#storage-configuration}

- Keep the sda36 reference isolated from the active board configuration.

### Procedure {#storage-procedure}

- Pass compact primary and backup captures for both LUNs to package/check.py with the explicit variant.

### Development findings {#storage-findings}

- Regenerating the 44-rail map preserves UFS vccq sharing, PHY supplies and the 4 KiB DMA exclusion. All 51 UFS comparisons still pass.

### Completion criteria {#storage-completion}

- Validate the actual GPT pair, UFS link and read-only volume identity.

### Current limits {#storage-limits}

- The current default has no physical write window or active storage controller.

### Next action {#storage-next_action}

- Capture layout metadata from a verified Madrid unit of this capacity.

### Evidence {#storage-evidence}

- `source`: [The reference inclusive bounds give 252954611 sectors. Both CRCs and complete partition arrays must agree.](https://github.com/Logic-Studio/UniXNU-madrid/blob/f16845f2cc540dff22e35c11809ffc86f427178e/package/layout.toml)

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- DSI-1 at 1208 by 2624 and DSI-2 at 596 by 976.

### Configuration {#display-configuration}

- Validate linear BGRA8 frames and independent APPS SMMU mappings for the two DSI connectors.

### Procedure {#display-procedure}

- Exercise both connectors at 24, 30, 60, 90 and 120 Hz and reject swapped surfaces.

### Development findings {#display-findings}

- The new VIDC tests include the 1208 by 2624 and 596 by 976 dimensions. Input orientation can swap only because all four selected codec XMLs declare that capability. No shared SDE or VIDC mappings were installed.

### Completion criteria {#display-completion}

- Confirm mode transitions and concurrent scanout on both panels.

### Current limits {#display-limits}

- The nonsecure checker restricts IOVAs to 32 bits. No SMMU installation, regulator requests, DSI power sequence or panel initialization was performed.

### Next action {#display-next_action}

- Verify handoff panel revision, regulator sequencing and actual link stability.

### Evidence {#display-evidence}

- `source`: [The links share controller references and need independent panel and TE selection.](https://github.com/Logic-Studio/UniXNU-madrid/blob/f16845f2cc540dff22e35c11809ffc86f427178e/drivers/MadridDisplay.cpp)

## Input {#input}

`implemented`

Components: `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- Goodix GT9926 and GT9615 on separate GENI controllers.

### Configuration {#input-configuration}

- Bind each chip to its panel and guard the SPI metadata read on clocks and controller identity.

### Procedure {#input-procedure}

- Exercise both rotation maps across the complete rear sensor grid and test invalid coordinates.

### Development findings {#input-findings}

- The new admission tests do not connect the VIDC client to either touch controller. Both Goodix identities, six files and point fixtures are unchanged.

### Completion criteria {#input-completion}

- Calibrate raw coordinates and verify contact down, move and lift on both panels.

### Current limits {#input-limits}

- No on-device calibration, panel power, IRQ acknowledgement, proprietary extended frame or HID delivery is confirmed. The FIFO entry points require the provider to configure clocks and chip select first.

### Next action {#input-next_action}

- Compare real contact reports with the guarded transforms.

### Evidence {#input-evidence}

- `source`: [The rear controller reports 976 by 596. The same orientation as the front panel would misroute touches.](https://github.com/Logic-Studio/UniXNU-madrid/blob/f16845f2cc540dff22e35c11809ffc86f427178e/drivers/Madrid.c)

## GPU {#gpu}

`implemented`

Components: `ArmSmmu4K`.

### Hardware and dependencies {#gpu-inputs}

- Adreno 850 v2 ID 0x44051401, 16 KiB CPU ownership and 4 KiB GPU translations.

### Configuration {#gpu-configuration}

- Select the native Metal backend and build inactive non-executable, unprivileged tables.

### Procedure {#gpu-procedure}

- Walk every read-only GPU leaf across a 1 GiB transition, fragmented backing and a second surface above 4 GiB. Check guard pages, token identity, producer completion and range rejection.

### Development findings {#gpu-findings}

- Each VIDC data range is local to its SID. Equal IOVAs across the separate bitstream and pixel contexts are valid. The GPU remains separate and requires its own ownership checks.

### Completion criteria {#gpu-completion}

- Validate GPU identity, context ownership, submission, fences and scanout on Art v2.

### Current limits {#gpu-limits}

- There is no active 850 context or accelerated Metal runtime.

### Next action {#gpu-next_action}

- Qualify a native Adreno 850 provider with the measured stream mapping.

### Evidence {#gpu-evidence}

- `source`: [The currently catalogued NativeMetal chain pulls in a different Adreno platform. Madrid does not enable those providers.](https://github.com/Logic-Studio/UniXNU-madrid/blob/f16845f2cc540dff22e35c11809ffc86f427178e/drivers/Madrid.c)

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- CNSS reserved memory request from the stock tree.

### Configuration {#network-configuration}

- Retain the reservation without advertising an active network endpoint.

### Procedure {#network-procedure}

- Compare the generated reservation map with the stock overlay.

### Development findings {#network-findings}

- The allocation request does not specify a working WLAN transport.

### Completion criteria {#network-completion}

- Validate the board bus, firmware, MAC and packet flow.

### Current limits {#network-limits}

- There is no verified wireless transport.

### Next action {#network-next_action}

- Identify the exact CNSS provider and power constraints.

### Evidence {#network-evidence}

- `source`: [The allocation request does not specify a working WLAN transport.](https://github.com/Logic-Studio/UniXNU-madrid/blob/f16845f2cc540dff22e35c11809ffc86f427178e/dts/madrid-reserved.dtsi)

## Audio {#audio}

`implemented`

Components: `NativeIOA2Audio`.

### Hardware and dependencies {#audio-inputs}

- Three TFA98xx devices, an Awinic haptic\_hv and V57AP IOAudio2.

### Configuration {#audio-configuration}

- Select the 24A446 binding and require all three amplifiers before publication.

### Procedure {#audio-procedure}

- Exercise the early rejection cases and publish into an isolated host callback sink.

### Development findings {#audio-findings}

- The XML reader selects video MIME entries only. Existing NativeIOA2Audio, TFA and Awinic checks passed against the updated 55-file inventory.

### Completion criteria {#audio-completion}

- Validate all binding slots, PCM streaming and motor cancellation.

### Current limits {#audio-limits}

- Hardware DSP, routing and actuator providers are not running.

### Next action {#audio-next_action}

- Qualify PCM clocks, reset ordering and Awinic calibration on the board.

### Evidence {#audio-evidence}

- `source`: [The speaker path requires mask 7. The independent actuator needs a complete operations table and never implies firmware readiness.](https://github.com/Logic-Studio/UniXNU-madrid/blob/f16845f2cc540dff22e35c11809ffc86f427178e/drivers/Madrid.c)
- `host`: [The post-build donor check verified all 197 IOAudio2Device vtable slots. The verified assembly matched the kernel build input. The overall job failed separately on signing and prelink.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52124664241/job/161177322879)
  Command: <code>bash tools/build.sh audio</code>. Revision: `c23ee297da5cc966886bfaf3de120ac9d6226582`.
- `host`: [All 197 slots matched. The validated assembly was byte-identical to the compiled input.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52127360940/job/161185899101)
  Command: <code>bash tools/build.sh audio</code>. Revision: `5647a5018f40ec169c7a880fb4f01b457fa70dbd`.

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- Art reset lines, platform callbacks and PSCI SMC conduit.

### Configuration {#power-configuration}

- Keep the unsupported PMGR and secondary CPU paths disabled.

### Procedure {#power-procedure}

- Inspect the resolved XNU environment and release diagnostics guards.

### Development findings {#power-findings}

- The generated graph includes SDE CX, DCX, MX and MXC. Four new edges share one existing regulator and add three providers. OTAs and local graph checks agree on 53 supply links, 16 consumers and 44 regulators.

### Completion criteria {#power-completion}

- Measure suspend, resume and thermal behavior within board limits.

### Current limits {#power-limits}

- No regulator vote or sleep state is qualified.

### Next action {#power-next_action}

- Obtain provider-specific clock, reset and rail sequencing.

### Evidence {#power-evidence}

- `source`: [Board callback storage establishes a static interface without declaring display or GPU activity.](https://github.com/Logic-Studio/UniXNU-madrid/blob/f16845f2cc540dff22e35c11809ffc86f427178e/configs/madrid_defconfig)

## Image assembly {#packaging}

`implemented`

Components: `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#packaging-inputs}

- Android v4 slots, DarwinBoot and the V57AP RELEASE LTO reference.

### Configuration {#packaging-configuration}

- Limit the padded image to 100597760 bytes and independently account for any trailer.

### Procedure {#packaging-procedure}

- Check the actual v4 file and final encoded kernel\_args with package/check.py. Keep strict prelink enabled.

### Development findings {#packaging-findings}

- The kernel now includes only computed VIDC limits. The QEMU fixture uses a 16 GiB plus 2 MiB invalid ADT and separate valid but unavailable controls. Neither the carrier OTA nor its video XMLs are embedded.

### Completion criteria {#packaging-completion}

- Produce a verified EFI driver, native and reference kernels, strict prelink and an in-budget image.

### Current limits {#packaging-limits}

- No accepted physical DRAM map, final boot image or device execution is asserted.

### Next action {#packaging-next_action}

- Check each build stage and retain only source-built products and hashes.

### Evidence {#packaging-evidence}

- `source`: [The 96 MiB partition leaves 65536 bytes beyond the configured maximum. The upstream packaging limit caps ASCII arguments at 999 bytes.](https://github.com/Logic-Studio/UniXNU-madrid/blob/f16845f2cc540dff22e35c11809ffc86f427178e/package/check.py)
- `host`: [The AArch64 EFI boot service driver passed the PE check at 48640 bytes and SHA-256 c051278be36da025f094e1802e1d597462cc072454ccf4dfa11cf10e15bcf343.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52124664241/job/161177323205)
  Command: <code>bash tools/build.sh package</code>. Revision: `c23ee297da5cc966886bfaf3de120ac9d6226582`.
- `host`: [A newly built arm64e fixture passed strict codesign verification with 16384-byte pages.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52127360940/job/161185899101)
  Command: <code>bash tools/build.sh signing</code>. Revision: `5647a5018f40ec169c7a880fb4f01b457fa70dbd`.
- `host`: [The 35-component strict profile on Xcode 26.6 reported six unresolved references across AppleARMPlatform, AppleImage4 and Image4. Candidate publication remained disabled.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52132877822/job/161203617312)
  Command: <code>bash tools/build.sh prelink</code>. Revision: `9b49663af41c8f8493102e0c341c5ac82538ae8a`.
- `host`: [Passed the native kernel FAT and EDK II transport test on macOS. No board memory handoff, Android image or hardware boot was attempted.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52139069457/job/161223484616)
  Command: <code>bash tools/build.sh volume</code>. Revision: `4c6afa0ecb5a041cd83c5bd4072f3ff70430bcfc`.
- `host`: [All 35 dependencies and the independent 9-component framework check linked without missing references. Windows repeated both reports and the 93798400-byte Mach-O hash bfde6c5aa5f5581319a84a4772cc55c29040ae164e31518252b43d6227f4404a. No runtime qualification.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52140270491/job/161227354592)
  Command: <code>bash tools/build.sh prelink &amp;&amp; bash tools/build.sh frameworks</code>. Revision: `3b274ce9e75f3ef35e8d87ef4b304e18569b67ff`.

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- Offline stock reconstruction fixtures, generated DTB and portable drivers.

### Configuration {#diagnostics-configuration}

- Separate host checks from arm64e object audits and from device evidence.

### Procedure {#diagnostics-procedure}

- Run the mandatory Python suite and native driver tests on clean inputs.

### Development findings {#diagnostics-findings}

- The driver tests cover 60000/1001 rates, the exact APV ceiling, portrait geometry, excess macroblocks, wrong SIDs and overflowing data ranges. A separate real-input run rejected 24 malformed codec XMLs. The virtual fixture keeps the original validation driver.

### Completion criteria {#diagnostics-completion}

- Pass the pre-push hardware suite and coverage checker.

### Current limits {#diagnostics-limits}

- The host callbacks never access a real controller.

### Next action {#diagnostics-next_action}

- Add captured hardware traces only after confirming the device identity.

### Evidence {#diagnostics-evidence}

- `source`: [Invalid phandles, mismatched capacities, malformed payloads and unsupported orientations fail closed.](https://github.com/Logic-Studio/UniXNU-madrid/blob/f16845f2cc540dff22e35c11809ffc86f427178e/tools/test_hardware.py)
- `host`: [Nine dependencies of IOStorageFamily, IOAudio2Family and IOSurface linked in memory with no unresolved references. This did not qualify a complete system or produce an image.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52132877822/job/161203617312)
  Command: <code>bash tools/build.sh frameworks</code>. Revision: `9b49663af41c8f8493102e0c341c5ac82538ae8a`.
- `host`: [Both x86\_64 and AArch64 passed AddressSanitizer, UndefinedBehaviorSanitizer, driver fixtures, 34 hardware checks and 54 metal schema/plan tests. Neither job runs XNU.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52145222653)
  Command: <code>python3 tools/test_drivers.py</code>. Revision: `422171f21ce5bfced4f94b7d6b5dc58b4b204a6e`.

## camera {#camera}

`implemented`

### Hardware and dependencies {#camera-inputs}

- Four GENI I2C sensor endpoints, nine module configurations, three flash sources and one PMH0101 emitter.

### Configuration {#camera-configuration}

- Join each bus, 7-bit address, CSI PHY, measured ID register and value with a provider-verified module suffix. Require a matching flash name before arbitration.

### Procedure {#camera-procedure}

- Run tools/test\_camera.py with the verified OTA and EROFS reader, then exercise the portable camera and shared LED tests.

### Development findings {#camera-findings}

- All nine camera identity records remain unchanged in the 55-file inventory. The video check does not infer camera capabilities or LED authorization from codec dimensions.

### Completion criteria {#camera-completion}

- Validate CSI PHY selection, frame capture and paired current limits.

### Current limits {#camera-limits}

- No physical calibration identity, CSI timing, power sequence, temperature cutoff, ISP or exposure control has been verified.

### Next action {#camera-next_action}

- Validate the installed modules and rail ownership against read-only Madrid data before any activation.

### Evidence {#camera-evidence}

- `source`: [Two sensors share address 0x10 on different GENI I2C controllers.](https://github.com/Logic-Studio/UniXNU-madrid/blob/f16845f2cc540dff22e35c11809ffc86f427178e/dts/madrid-cameras.dtsi)
- `host`: [Both native Linux architectures passed 35 hardware tests, all nine camera identities and the exclusive flash lease checks. No physical camera was activated.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52146484162)
  Command: <code>python3 tools/test_hardware.py -v &amp;&amp; python3 tools/test_drivers.py</code>. Revision: `e752ddbefcd80a7f0e1e2d1332c1f12e133dc090`.

## sensors {#sensors}

`implemented`

### Hardware and dependencies {#sensors-inputs}

- Pinned QcomQshSensors core, fixed-point routines and SSC protocol, OTA default sensor selectors and ADSP carveouts.

### Configuration {#sensors-configuration}

- Bind service 400 and five default types. No axis map means discovery only. Require matching client, connection, generation, SUID and timestamp before delivering samples.

### Procedure {#sensors-procedure}

- Exercise the upstream QMI manager with a simulated QRTR peer, then replay the factory sensor inventory through the read-only OTA inspector.

### Development findings {#sensors-findings}

- The video parser reads four vendor XML files separately from the SSC registry. SUID selection and both TCS3760 routes remain unchanged.

### Completion criteria {#sensors-completion}

- Confirm near and far events plus stable three-axis sampling.

### Current limits {#sensors-limits}

- No physical sensor, QRTR connection, HID publication or runtime hub calibration is verified.

### Next action {#sensors-next_action}

- Check the Art ADSP router handoff and the default live SUIDs before configuring device axes.

### Evidence {#sensors-evidence}

- `source`: [Proximity and vector events require service identity in addition to the message number.](https://github.com/Logic-Studio/UniXNU-madrid/blob/f16845f2cc540dff22e35c11809ffc86f427178e/drivers/Madrid.c)

## video {#video}

`implemented`

### Hardware and dependencies {#video-inputs}

- Art VIDC v2 and its video-region reservation.

### Configuration {#video-configuration}

- Validate AVC, HEVC and APV encode/decode plus AV1 and VP9 decode against the intersection of the four ordinary Art v2 profiles, then check three nonsecure data ranges.

### Procedure {#video-procedure}

- Regenerate the ledger from the OTA and run the driver tests for size, block rate, bitrate, alignment and per-context buffer bounds.

### Development findings {#video-findings}

- The common modes bound each frame to 34816 blocks of 16x16 pixels. VP9 tops out at 2211840 blocks per second. Encoder and decoder limits differ. The new host checks use fractional rates without floating point and all 41 VIDC wiring comparisons still pass.

### Completion criteria {#video-completion}

- Validate hardware decode and encode with bounded buffers.

### Current limits {#video-limits}

- These are configuration constraints. No VPU firmware selection, pixel layout, secure media, hardware session or sustained throughput has been validated.

### Next action {#video-next_action}

- Verify IOMMU, clocks and firmware ownership before session setup.

### Evidence {#video-evidence}

- `source`: [The codec depends on its reserved memory and an interrupt route before any session can run.](https://github.com/Logic-Studio/UniXNU-madrid/blob/f16845f2cc540dff22e35c11809ffc86f427178e/dts/madrid.dts)

## baseband {#baseband}

`implemented`

### Hardware and dependencies {#baseband-inputs}

- Art modem PAS and five linked memory regions.

### Configuration {#baseband-configuration}

- Observe private snapshots of the incoming v1 SMP2P domain with distinct provider state per processor. Reject unknown features, ambiguous entries, stale sequences and the wrong local or remote PID.

### Procedure {#baseband-procedure}

- Check stock SMEM IDs and IPCC routes. Exercise boot, edges, stable levels and restart transitions for modem and ADSP without transmitting ACKs.

### Development findings {#baseband-findings}

- Adding nonsecure VIDC limits changed no remote mailbox or image entry. The modem and ADSP checks, 86 PAS segments and read-only SMP2P tests passed.

### Completion criteria {#baseband-completion}

- Validate a supported modem handoff and transport.

### Current limits {#baseband-limits}

- The observer requires a stable provider copy and explicit state reset on link loss. It cannot authorize PAS, acknowledge restart, report a working baseband or activate RF.

### Next action {#baseband-next_action}

- Confirm the authorized modem handoff and IPC provider.

### Evidence {#baseband-evidence}

- `source`: [The modem and ADSP have different PAS regions and cannot share a firmware tuple.](https://github.com/Logic-Studio/UniXNU-madrid/blob/f16845f2cc540dff22e35c11809ffc86f427178e/firmware.toml)
- `host`: [The AArch64 runner passed SMP2P malformed header, route, sample order and restart tests. No hardware messages sent.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52145222653/job/161243179911)
  Command: <code>python3 tools/test_drivers.py</code>. Revision: `422171f21ce5bfced4f94b7d6b5dc58b4b204a6e`.

</div>
