# OPPO A5 \(PBAM00 / Qualcomm SDM450, 8x Cortex-A53, 4 GiB RAM\)

[peiyuesheng666/OPPOA5-UniXNU](https://github.com/peiyuesheng666/OPPOA5-UniXNU)

<div v-pre>

OPPO A5 \(PBAM00 / SDM450\) v369 reached iOS 16.3 \(20D47\) SpringBoard Lock Screen with 8 cores and USB CDC-ACM. Injected input and IPC counters were observed; physical gestures, visible response, VSync and full watchdog-window stability remain unverified. v370 passed offline audit only.

Source record: [porting.toml](https://github.com/peiyuesheng666/OPPOA5-UniXNU/blob/25859cab9d11fd7ff722a467f9d3b45f12ca182b/porting.toml), `25859cab9d11fd7ff722a467f9d3b45f12ca182b`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `device-verified` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `device-verified` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `implemented` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`device-verified`

Components: `SoftwareAES`, `AppleKeyStoreState`.

### Hardware and dependencies {#configuration-inputs}

- Qualcomm SDM450 \(soc\_id=338\), OPPO A5 PBAM00, 4 GiB RAM, 4 KiB CPU page tables
- Apple XNU 8792.81.2 \(19c3b8c28c31cb8130e034cfb5df6bf9ba342d90\) and iOS 16.3 \(20D47\) userland

### Configuration {#configuration-configuration}

- board.toml schema\_version=2, \[arch\] page\_size=4096, \[board\] os\_profile=ios-16.3-20D47
- configs/pbam00\_defconfig and MASTER.arm64.pbam00 \(DEVELOPMENT\_ARM64\_PBAM00\)

### Procedure {#configuration-procedure}

- Restore XNU 8792.81.2 with scripts/restore\_xnu\_v369.sh and verify zero diff against live v369 tree
- Run scripts/package.sh --dry-run to validate metadata, patch/ADT hashes, and Python scripts

### Development findings {#configuration-findings}

- SoftwareAES and AppleKeyStoreState compatibility shims \(PbamSoftwareAES.cpp, PbamKeyStore.cpp, NativeKeyStore\*.h/.cpp\) enable iOS 16.3 \(20D47\) SpringBoard Lock Screen boot on hardware.
- Clean base XNU 8792.81.2 + patches/xnu/0001-pbam00-xnu-8792-v369.patch restores the live v369 source tree byte-for-byte with zero diff.

### Completion criteria {#configuration-completion}

- Patch applies cleanly with zero diff vs live v369 tree and board boots into iOS 16.3 Lock Screen without panic.

### Current limits {#configuration-limits}

- iOS 16.3 profile is maintained directly in this board repo because upstream UniXNU currently ships profiles for iPadOS 17/26/27 and macOS 27.

### Next action {#configuration-next_action}

- Keep board.toml and patches/xnu/series synchronized when landing v370 fixes.

### Evidence {#configuration-evidence}

- `device`: [v369 booted on b658f72c \(post\_boot\_id=833963a7-dc3e-4d38-b670-99d0c8ed09c8, elapsed=303.89s to Recovery, no panic observed, COM29 RX 16777B\).](https://github.com/peiyuesheng666/OPPOA5-UniXNU/blob/25859cab9d11fd7ff722a467f9d3b45f12ca182b/UniXNU-pbam00/reports/evidence/v369-hardware-summary.json)
  Command: <code>python3 scripts/pbam00/single_boot_v369_win.py out/test-logs/phone-stream-probe-candidate-*/sec-uefi-boot.img v369</code>. Revision: `c3a43652e6ffe1b8e0de57688f6d450244c7eda0`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- OPPO A5 PBAM00 A35 stock boot chain and Mu-Silicium-style uefi-pbam00 firmware

### Configuration {#firmware-configuration}

- UEFI arena 64 MiB DEBUG candidate, sparse-packed UNXNFAT1 carrier, Android boot v0 container

### Procedure {#firmware-procedure}

- Build carrier image chain via scripts/pbam00/build\_pkg\_v10.sh and verify layout audit with scripts/pbam00/sync\_audit\_package.py

### Development findings {#firmware-findings}

- Carrier boots XNU 8792.81.2 reliably on PBAM00 hardware and returns cleanly to Recovery via APSS WDT0 reset.
- Early test splash \('U' + RGB color blocks\) in the UEFI carrier is still visible before framebuffer takeover.

### Completion criteria {#firmware-completion}

- Boot image passes offline byte-identity audit and enters XNU/iOS 16.3 on b658f72c without modifying stock trust chain.

### Current limits {#firmware-limits}

- Test 'U' + RGB blocks splash cleanup \(Req 113\) is not yet implemented.

### Next action {#firmware-next_action}

- Replace early UEFI 'U' + RGB splash with clean black transition screen in uefi-pbam00.

### Evidence {#firmware-evidence}

- `device`: [Verified live handoff on b658f72c in v369. Only slot 0 was present before and after. Slots 1..6 match between v357-after and v358-before host archives.](https://github.com/peiyuesheng666/OPPOA5-UniXNU/blob/25859cab9d11fd7ff722a467f9d3b45f12ca182b/UniXNU-pbam00/reports/evidence/v369-hardware-summary.json)
  Command: <code>bash scripts/package.sh --dry-run</code>. Revision: `c3a43652e6ffe1b8e0de57688f6d450244c7eda0`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmDTPlatform`, `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- SDM450 8x Cortex-A53 \(Cluster 0 cpu0..3, Cluster 1 cpu4..7\), GICv2 \(0x0b000000/0x0b002000\), ARM generic timer

### Configuration {#cpu-configuration}

- 4 KiB pages, SMP max 8 cores, Cortex-A53 erratum 843419 ADRP veneer patching \(leftover=0\)

### Procedure {#cpu-procedure}

- Apply patches/xnu/0001-pbam00-xnu-8792-v369.patch and run scripts/pbam00/patch\_a53\_843419.py during prelink

### Development findings {#cpu-findings}

- All 8 Cortex-A53 cores \(cpu0..cpu7\) online; \~600s APSS window configured, full duration not demonstrated by v369.
- Cortex-A53 erratum 843419 requires ADRP@0xff8/0xffc veneer patching across \_\_TEXT\_EXEC and \_\_PLK\_TEXT\_EXEC.

### Completion criteria {#cpu-completion}

- 8/8 cores online with zero panics and working timer/IPI delivery on b658f72c.

### Current limits {#cpu-limits}

- Frequency scaling \(DVFS/CPR\) and deep idle power states are not yet tuned.

### Next action {#cpu-next_action}

- Evaluate big/little-style cluster scheduling and thermal limits after Lock Screen unlock is verified.

### Evidence {#cpu-evidence}

- `device`: [v369: explicit COM29 REBOOT, last serial uptime 279947ms, fresh Recovery detected 303.89s after initial reboot request.](https://github.com/peiyuesheng666/OPPOA5-UniXNU/blob/25859cab9d11fd7ff722a467f9d3b45f12ca182b/UniXNU-pbam00/reports/evidence/v369-hardware-summary.json)
  Command: <code>python3 scripts/pbam00/v369_step1_all.py</code>. Revision: `c3a43652e6ffe1b8e0de57688f6d450244c7eda0`.

## Memory and DMA {#memory}

`device-verified`

### Hardware and dependencies {#memory-inputs}

- 4 GiB LPDDR3 DRAM map and PBAM00 reserved regions from A35 stock boot and runtime FDT

### Configuration {#memory-configuration}

- \[arch\] page\_size = 4096; bootstrap TTBR0 pstore mapping retained for crash diagnostics

### Procedure {#memory-procedure}

- Audit RAM banks and reservations via UniXNU-pbam00/scripts/memory.py and sync\_audit\_package.py

### Development findings {#memory-findings}

- v369 runs full iOS 16.3 SpringBoard, backboardd, and core daemons stably on 4 KiB page tables without memory corruption.

### Completion criteria {#memory-completion}

- Kernel boots with verified DRAM reservations and zero memory faults across 300s+ runs.

### Current limits {#memory-limits}

- Full 4 GiB DRAM exposure and IOMMU/SMMU context tables for Adreno 506 DMA are not yet finalized.

### Next action {#memory-next_action}

- Audit available DRAM ceiling reported to iOS userland and prepare SMMU policy if needed for Adreno 506.

### Evidence {#memory-evidence}

- `device`: [65 resident spans verified; no panic observed in v369. No protected slots present for live comparison.](https://github.com/peiyuesheng666/OPPOA5-UniXNU/blob/25859cab9d11fd7ff722a467f9d3b45f12ca182b/UniXNU-pbam00/reports/evidence/v369-hardware-summary.json)
  Command: <code>python3 scripts/pbam00/sync_audit_package.py v369</code>. Revision: `c3a43652e6ffe1b8e0de57688f6d450244c7eda0`.

## Storage and root {#storage}

`device-verified`

### Hardware and dependencies {#storage-inputs}

- SDM450 eMMC controller \(sdhci@7824900\) and PBAM00 userdata partition hosting iOS 16.3 OS/SystemOS images

### Configuration {#storage-configuration}

- 190-slot PbamEmmcBlockDevice vtable verified against iOS 16.3 \(20D47\) IOStorageFamily

### Procedure {#storage-procedure}

- Verify 190 EMMC vtable slots during scripts/pbam00/v369\_step1\_all.py

### Development findings {#storage-findings}

- PbamEmmcBlockDevice mounts iOS 16.3 root and launches launchd, backboardd, and SpringBoard reliably on b658f72c.

### Completion criteria {#storage-completion}

- All 190 vtable slots match 20D47 ABI and live device boots iOS 16.3 userland from eMMC.

### Current limits {#storage-limits}

- Performance tuning \(HS400/DMA throughput\) has not been prioritized during bring-up.

### Next action {#storage-next_action}

- Measure persistent Data write reliability across reboots after touch unlock works.

### Evidence {#storage-evidence}

- `device`: [ALL\_190\_EMMC\_VTABLE\_SLOTS\_MATCH\_20D47\_OK; live SpringBoard booted from eMMC in v369.](https://github.com/peiyuesheng666/OPPOA5-UniXNU/blob/25859cab9d11fd7ff722a467f9d3b45f12ca182b/UniXNU-pbam00/reports/evidence/v369-hardware-summary.json)
  Command: <code>python3 scripts/pbam00/v369_step1_all.py</code>. Revision: `c3a43652e6ffe1b8e0de57688f6d450244c7eda0`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- MDSS/GOP 720x1520 framebuffer handoff and iOS 16.3 QuartzCore / IOMobileFramebufferLegacy ABI

### Configuration {#display-configuration}

- PbamMobileFramebuffer publishes IOMFBDisplayRefresh dictionary and logs \[MFBCALL\] selectors + \[VBL\] state

### Procedure {#display-procedure}

- Use counter-only fb on the audited v370 candidate; do not issue fb on v369 \(pixel readback\).

### Development findings {#display-findings}

- iOS 16.3 Lock Screen renders and ticks the clock \(swaps=18-&gt;19, blits=16-&gt;17\).
- v369 \[MFBCALL\] + stock.arm64 disassembly found two concrete bugs blocking QuartzCore VSync setup: \(1\) sel 28 \(dot-pitch\) returns 0 causing IOMobileFramebufferLegacy to return kIOReturnNotReady instead of 326 PPI; \(2\) sel 78/79/57 return kIOReturnSuccess with zeroed buffers instead of kIOReturnUnsupported \(0xe00002c7; sel 57 should set \*mode=6 then return 0xe00002c7\).

### Completion criteria {#display-completion}

- QuartzCore registers notification port and calls sel 72, driving smooth VSync updates and Lock Screen swipe response.

### Current limits {#display-limits}

- v369: \[VBL\] reg=0x0 en=0x0 s72=0 sent=0. Swap counts alone cannot demonstrate a gesture response.

### Next action {#display-next_action}

- v370 implements sel 28=326 and Unsupported for 78/79/57 \(57 also writes mode 6\). Check registration, VBL delivery, swaps and user-observed response on hardware.

### Evidence {#display-evidence}

- `device`: [swaps=18-&gt;19 \(clock tick\), \[VBL\] reg=0x0 en=0x0 s72=0 sent=0, \[MFBCALL\] captured 16 calls exposing sel 28/57/74/78/79 sequence.](https://github.com/peiyuesheng666/OPPOA5-UniXNU/blob/25859cab9d11fd7ff722a467f9d3b45f12ca182b/UniXNU-pbam00/reports/evidence/v369-hardware-summary.json)
  Command: <code>python3 scripts/pbam00/usb_cmd_win.py v369 fb</code>. Revision: `c3a43652e6ffe1b8e0de57688f6d450244c7eda0`.

## Input {#input}

`implemented`

### Hardware and dependencies {#input-inputs}

- BLSP1 QUP3 I2C controller \(i2c@78b7000\), sec-s6d7at0@48 touchscreen, iOS 16.3 IOHIDFamily + IOHIDEventDriver + IOHIDEventDriverSafeBoot

### Configuration {#input-configuration}

- 207-slot PbamTouchHidDevice vtable verified against 20D47; iPhone X ADT \(dts/pbam\_iphonex.adt\) with home-button-type=2

### Procedure {#input-procedure}

- Record physical taps and upward swipes first. Compare I2C coordinates, HID children and visible response. Keep optional injected controls separate.

### Development findings {#input-findings}

- v369 injected swipe: 21 reports, bb2sb 293-&gt;338; injected tap: 5 reports, bb2sb 350-&gt;361. TPD ev stayed 0. IPC deltas do not establish UI response.
- Frame 0 showed a second child \[CH1\] idx=0 id=0 tch=0 rng=0 sharing index 0 with CH0. Cause not confirmed.

### Completion criteria {#input-completion}

- Single/multi-touch swipes and taps unlock Lock Screen and physical buttons \(vol+/vol-/power\) emit expected HID events.

### Current limits {#input-limits}

- Physical gesture response unverified. Physical buttons are not yet wired.

### Next action {#input-next_action}

- v370 shares a 61-byte report with IDs 1..10 and a trailing Contact Count. Verify actual IOHID count ownership, down/move/lift transitions, indices and coordinates on hardware.

### Evidence {#input-evidence}

- `device`: [rpt:0-&gt;21 disp:0-&gt;21 edge:0-&gt;22 err:0x0 bb2sb:293-&gt;338 bbu:5044-&gt;5113; phantom \[CH1\] idx=0 id=0 noted on frame 0.](https://github.com/peiyuesheng666/OPPOA5-UniXNU/blob/25859cab9d11fd7ff722a467f9d3b45f12ca182b/UniXNU-pbam00/reports/evidence/v369-hardware-summary.json)
  Command: <code>python3 scripts/pbam00/usb_cmd_win.py v369 "swipe 360 1500 360 400"</code>. Revision: `c3a43652e6ffe1b8e0de57688f6d450244c7eda0`.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Qualcomm Adreno 506 \(A5xx family\) MMIO/firmware/SMMU and Apple Metal AGX userland ABI boundary

### Configuration {#gpu-configuration}

- Currently using software composition via PbamMobileFramebuffer \(no Adreno 506 3D acceleration\)

### Procedure {#gpu-procedure}

- Defer Adreno 506 bring-up until Lock Screen touch unlock is verified

### Development findings {#gpu-findings}

- Software composition renders iOS 16.3 Lock Screen; hardware 3D/Metal acceleration for Adreno 506 is a separate multi-stage engineering effort \(A5xx PM4/firmware/SMMU + shader compiler/Metal frontend\).

### Completion criteria {#gpu-completion}

- Phase 1: Adreno 506 power/clock/MMIO probe and command processor heartbeat; later phases: rendering and Metal frontend.

### Current limits {#gpu-limits}

- No Adreno 506 kernel driver or Metal frontend exists yet.

### Next action {#gpu-next_action}

- Start Adreno 506 Phase 1 register/clock probe only after v370 touch unlock, buttons, and splash cleanup.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Qualcomm WCN36xx/Pronto Wi-Fi subsystem and/or short-term USB CDC-ECM/NCM networking

### Configuration {#network-configuration}

- USB DWC3 currently runs CDC-ACM serial \(VID\_0525&amp;PID\_A4A7\) only

### Procedure {#network-procedure}

- Evaluate USB virtual Ethernet first if fast networking is needed; plan WCN36xx firmware loader and IO80211 bridge separately

### Development findings {#network-findings}

- USB DWC3 PHY/controller already enumerates reliably on Windows \(COM29\), making USB networking a lower-risk near-term option than WCN36xx Wi-Fi.

### Completion criteria {#network-completion}

- Network interface associates and passes sustained IP traffic.

### Current limits {#network-limits}

- No Wi-Fi or USB Ethernet interface is implemented yet.

### Next action {#network-next_action}

- Keep USB CDC-ACM active for bring-up; plan networking after UI unlock.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- SDM450 ADSP/codec hardware routing and iOS 16.3 audio interface

### Configuration {#audio-configuration}

- No audio driver configured

### Procedure {#audio-procedure}

- Defer until core UI, input, buttons, and display/GPU Phase 1 are complete

### Development findings {#audio-findings}

- Audio bring-up has not started yet.

### Completion criteria {#audio-completion}

- Playback/capture route passes sustained PCM audio without panic.

### Current limits {#audio-limits}

- Not yet implemented.

### Next action {#audio-next_action}

- Inventory SDM450 codec/ADSP clocks and routes after UI and connectivity milestones.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- PM8953 / PMI8950 PMIC, APSS watchdog, battery fuel gauge, thermal sensors

### Configuration {#power-configuration}

- APSS WDT0 provides \~10 minute safety window and clean COM29 REBOOT trigger

### Procedure {#power-procedure}

- Monitor uptime and clean WDT0 reset across runs via COM29

### Development findings {#power-findings}

- v369 returned to Recovery after explicit REBOOT; this does not verify unattended timeout or preservation of absent slots.

### Completion criteria {#power-completion}

- Battery/thermal telemetry and safe sleep/wake transitions work on device.

### Current limits {#power-limits}

- Only watchdog window and clean reset are used today; no battery, charging, or sleep driver exists.

### Next action {#power-next_action}

- Wire PM8953 power/volume button input first, then evaluate battery gauge readout.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`device-verified`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- XnuPrelink \(c9082c97af3e5445dbce5e1739d24dfa225c0042\), TianoCompress, stock.arm64 \(20D47, external\)

### Configuration {#packaging-configuration}

- Prelink slide 0x4000000 with 12 Apple kext roots \(incl. IOHIDFamily, IOHIDEventDriver, IOHIDEventDriverSafeBoot\); 64 MiB FAT32 sparse UNXNFAT1 carrier

### Procedure {#packaging-procedure}

- Run bash scripts/reproduce\_v369.sh \(or bash scripts/package.sh --dry-run\) to rebuild, prelink, audit 190 EMMC + 207 HID vtable slots, package, and verify byte identity

### Development findings {#packaging-findings}

- Prelink strips AMFI dependency from IOHIDFamily in a temp copy without modifying stock.arm64, preserving exact file size and offsets.
- scripts/restore\_xnu\_v369.sh restores the live v369 tree from clean XNU 8792.81.2 with zero diff.

### Completion criteria {#packaging-completion}

- Offline build, prelink, vtable audit, chunk budget \(&lt;=65\), and final candidate byte-identity audit all pass.

### Current limits {#packaging-limits}

- External copyrighted inputs \(stock.arm64, iOS 16.3 IPSW, iPhoneOS16.5.xnu.sdk\) must be supplied locally.

### Next action {#packaging-next_action}

- Extend scripts/package.sh when introducing v370 patch increments.

### Evidence {#packaging-evidence}

- `host`: [ZERO\_DIFF\_100PCT\_BYTE\_IDENTICAL\_PASS across 102 modified and 32 added files.](https://github.com/peiyuesheng666/OPPOA5-UniXNU/blob/25859cab9d11fd7ff722a467f9d3b45f12ca182b/patches/xnu/README.md)
  Command: <code>bash scripts/restore_xnu_v369.sh /root/pbam00-build/.tmp/verify-restore-v369 &amp;&amp; diff -rq --exclude=BUILD --exclude=.git --exclude=kalloc.c.orig /root/pbam00-build/.tmp/verify-restore-v369 /root/pbam00-build/ios16-board-live-v1</code>. Revision: `c3a43652e6ffe1b8e0de57688f6d450244c7eda0`.
- `device`: [Packaged v369 boot image \(boot\_sha256=12e164febb5d3c08a8facbe93708efe22a9d031f785d898dbe757c8253229b9b\) booted cleanly on b658f72c.](https://github.com/peiyuesheng666/OPPOA5-UniXNU/blob/25859cab9d11fd7ff722a467f9d3b45f12ca182b/UniXNU-pbam00/reports/evidence/v369-hardware-summary.json)
  Command: <code>python3 scripts/pbam00/single_boot_v369_win.py out/test-logs/phone-stream-probe-candidate-*/sec-uefi-boot.img v369</code>. Revision: `c3a43652e6ffe1b8e0de57688f6d450244c7eda0`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- DWC3 \(ssusb@7000000\) + QUSB \(qusb@79000\) USB CDC-ACM \(VID\_0525&amp;PID\_A4A7, COM29\), pstore ramoops slots 0..6

### Configuration {#diagnostics-configuration}

- Identify the live b658f72c USB instance, not a fixed COM number. Check historical archives separately from live pstore inventories.

### Procedure {#diagnostics-procedure}

- Use the attended boot runner with a single USB watcher. Reconnect in receive-only mode.

### Development findings {#diagnostics-findings}

- v369: 16777 COM29 RX bytes + 190 bytes of host command markers = 16967 log bytes.

### Completion criteria {#diagnostics-completion}

- Verify live console, Recovery return and protection of all present slots. List absent slots explicitly.

### Current limits {#diagnostics-limits}

- USB CDC-ACM requires host COM port driver enumeration \(\~60s into boot\).

### Next action {#diagnostics-next_action}

- Keep USB telemetry enabled during v370 IOMFB VSync and touch verification.

### Evidence {#diagnostics-evidence}

- `device`: [COM29 RX 16777 bytes; ReadFile ended with 995 after REBOOT, post\_boot\_id=833963a7-dc3e-4d38-b670-99d0c8ed09c8.](https://github.com/peiyuesheng666/OPPOA5-UniXNU/blob/25859cab9d11fd7ff722a467f9d3b45f12ca182b/UniXNU-pbam00/reports/evidence/v369-hardware-summary.json)
  Command: <code>python3 scripts/pbam00/single_boot_v369_win.py out/test-logs/phone-stream-probe-candidate-*/sec-uefi-boot.img v369</code>. Revision: `c3a43652e6ffe1b8e0de57688f6d450244c7eda0`.

</div>
