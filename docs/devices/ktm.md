# OnePlus Ace 6 \(ktm\)

[int57214152/UniXNU-ktm](https://github.com/int57214152/UniXNU-ktm)

<div v-pre>

Boots the original iPadOS 17.7.11 \(21H461\) userland to the lock screen with SpringBoard running. Touch input is not delivered and that work is paused.

Source record: [porting.toml](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/porting.toml), `23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `device-verified` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `host-verified` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `host-verified` |
| [Image assembly](#packaging) | `host-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- Target runtime DT and hashed B-slot firmware inputs; see docs/hardware.md.

### Configuration {#configuration-configuration}

- Guarded board.toml, ktm\_defconfig and candidate dts/ktm.dts; no subsystem is claimed operational.

### Procedure {#configuration-procedure}

- Review the target inputs and required driver interfaces, implement the smallest dependency-complete path, then validate on ktm.

### Development findings {#configuration-findings}

- board.toml uses schema version 2 with name, SoC, OS profile, kit and component selection consistent with porting.toml.
- The board description carries the model name and codename: the catalog displays it as the device title in both languages.
- The shared SM8750 source is pinned in feeds.toml and unixnu.lock records the resolved revisions.
- unixnu status --json resolves the device layers, the ordered patch series and the selected archive inputs without errors.
- The packaging workflow checks out the published board firmware repository int57214152/uefi-ktm and names this board's output paths and platform seed.

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.

### Current limits {#configuration-limits}

- Resolution and the patch series are verified on the host. A clean-checkout image build also needs the board firmware checkout, which is not published yet.

### Next action {#configuration-next_action}

- Publish the board firmware checkout so scripts/package.sh can run a complete clean-checkout build.

### Evidence {#configuration-evidence}

- `source`: [Hardware inputs, memory ranges and firmware ownership for the board candidate.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/hardware.md)

## Firmware and boot {#firmware}

`device-verified`

### Hardware and dependencies {#firmware-inputs}

- Target runtime DT and hashed B-slot firmware inputs; see docs/hardware.md.

### Configuration {#firmware-configuration}

- Guarded board.toml, ktm\_defconfig and candidate dts/ktm.dts; no subsystem is claimed operational.

### Procedure {#firmware-procedure}

- Review the target inputs and required driver interfaces, implement the smallest dependency-complete path, then validate on ktm.

### Development findings {#firmware-findings}

- Booted the UniXNU 0.1.0 menu on ktm; volume selection and power-key confirmation into Tools were observed.
- The board firmware checkout is published as int57214152/uefi-ktm, a fork of Mu-Silicium on branch ktm with baseline 6b3d90b. It carries the ktm platform package, the core entry changes and the diagnostics patches.
- The board DXE and RAW driver set under Binaries/ktm is not redistributed; it must be extracted from this phone's B-slot UEFI firmware, as recorded in proprietary-files.txt.
- Ran the original iPadOS 17.7.11 \(21H461\) userland from a temporary boot image produced with this firmware path.

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- UEFI menu startup, modal input and payload loading are verified. The published firmware checkout still needs the local board binary set and a clean-checkout assembly to produce the firmware volume, so a complete reproducible firmware build is pending.

### Next action {#firmware-next_action}

- Provide the board DXE and RAW set to the packaging environment, assemble the firmware volume from int57214152/uefi-ktm and record its hash.

### Evidence {#firmware-evidence}

- `device`: [Menu/physical input milestone; exact local overlay hashes documented, no XNU launch.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/uefi.md)
  Command: <code>python scripts/test_ktm_fastboot.py boot ktm-uefi-nosd-r10</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.
- `device`: [Reserved-source, envelope/copy CRC, owned FAT BlockIo and external configuration passed; exact image and source-overlay hashes documented.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/payload-header-v3.md)
  Command: <code>python scripts/test_ktm_fastboot.py boot ktm-payload-header-v3-r15</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.
- `device`: [Reached the iPadOS lock screen from a temporary boot image and returned to Android; no partition was written.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/userland.md)
  Command: <code>python scripts/test_ktm_fastboot.py boot &lt;label&gt;; python scripts/receive_usb_log.py --stage xnu --reboot --wait 300</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.

## CPU and interrupts {#cpu}

`device-verified`

### Hardware and dependencies {#cpu-inputs}

- Target runtime DT and hashed B-slot firmware inputs; see docs/hardware.md.

### Configuration {#cpu-configuration}

- Guarded board.toml, ktm\_defconfig and candidate dts/ktm.dts; no subsystem is claimed operational.

### Procedure {#cpu-procedure}

- Review the target inputs and required driver interfaces, implement the smallest dependency-complete path, then validate on ktm.

### Development findings {#cpu-findings}

- Entered early VM/kalloc; advanced to IOKit UUID; reached trust\_cache\_runtime\_init in kernel\_bootstrap\_thread after EARLY\_BOOT.
- Runs the original userland with SpringBoard at 54 threads and backboardd, lockdownd, chronod and liveactivitiesd running concurrently, which requires secondary CPU bring-up, timer delivery and IPI handling on the enabled cores.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- Per-core entry checkpoints are not captured individually; the multi-core result follows from concurrent multi-threaded userland progress. GIC and timer frequencies are documented in docs/hardware.md.

### Next action {#cpu-next_action}

- Capture per-CPU online checkpoints if a regression needs per-core evidence.

### Evidence {#cpu-evidence}

- `device`: [Exact diagnostic kernel entered early XNU VM initialization; photo panic and symbolicated frames recorded with full image/source hashes. Interrupts remain unverified.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/xnu-entry.md)
  Command: <code>python scripts/test_ktm_fastboot.py boot ktm-xnu-entry-r16; manual XNU menu selection</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.
- `device`: [Checkpoint reports SpringBoard pid 27 with 54 threads and four additional userland daemons executing.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/userland.md)
  Command: <code>python scripts/test_ktm_fastboot.py boot &lt;label&gt;; python scripts/receive_usb_log.py --stage xnu --reboot --wait 300</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.

## Memory and DMA {#memory}

`device-verified`

### Hardware and dependencies {#memory-inputs}

- Target runtime DT and hashed B-slot firmware inputs; see docs/hardware.md.

### Configuration {#memory-configuration}

- Guarded board.toml, ktm\_defconfig and candidate dts/ktm.dts; no subsystem is claimed operational.

### Procedure {#memory-procedure}

- Review the target inputs and required driver interfaces, implement the smallest dependency-complete path, then validate on ktm.

### Development findings {#memory-findings}

- Payload discovery and header checks passed on the host.
- dts/ktm.dts describes the observed 5 GiB contiguous RAM tuple together with the reserved regions and the runtime DTB hash used as evidence; it is a host candidate until a custom loader handoff and a ktm Mu-Silicium GetMemoryMap confirm the same range.
- Userland allocates and runs launchd, SpringBoard and several daemons with the Data volume mounted, so the allocator, pmap and DMA paths sustain multi-process load.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- High-DRAM coverage, DMA cache policy and full pmap qualification are not measured separately. Individual POST logs were not captured.

### Next action {#memory-next_action}

- Measure high-DRAM coverage and DMA cache policy if a memory-dependent regression appears.

### Evidence {#memory-evidence}

- `host`: [Seven host tests compile real C bounds/header policy and check transport faults; final board adapter PE/source hashes match. Base plus archived local overlays, runtime ownership still unverified.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/payload-discovery.md)
  Command: <code>python3 scripts/test_ktm_payload.py; python3 scripts/verify_ktm_payload_fv.py</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.
- `device`: [Kernel carried the original userland through launchd and SpringBoard with sustained allocation.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/userland.md)
  Command: <code>python scripts/test_ktm_fastboot.py boot &lt;label&gt;; python scripts/receive_usb_log.py --stage xnu --reboot --wait 300</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.

## Storage and root {#storage}

`device-verified`

### Hardware and dependencies {#storage-inputs}

- Target runtime DT and hashed B-slot firmware inputs; see docs/hardware.md.

### Configuration {#storage-configuration}

- Guarded board.toml, ktm\_defconfig and candidate dts/ktm.dts; no subsystem is claimed operational.

### Procedure {#storage-procedure}

- Review the target inputs and required driver interfaces, implement the smallest dependency-complete path, then validate on ktm.

### Development findings {#storage-findings}

- Android enumerated six 4096-byte UFS LUNs. LUN 0 GPT CRCs and readback hashes were recorded, and the board DT identifies SMMU stream 0x60.
- Executed the PID 1 fixture from md0; verified XNU access to the powered UFSHCI 4.0 controller.
- Mounted the original OS volume and stopped at native root authentication. It verified both signed read-only APFS windows and recorded an EL0 syscall from the original PID 1. It completed launchd early boot with a volatile 512 MiB APFS Data volume and reported Data transactions through xid 202.
- Reported 1571 AppleKeyStore calls across the mounted Data volume while SpringBoard ran.

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory.
- Reads: SCSI capacity, GPT and known blocks are correct; OS/SystemOS windows stay within an explicitly allocated target partition.
- Root: the configured volume mounts and launchd starts. Persistence: writes survive reboot within the allocated Data region.

### Current limits {#storage-limits}

- Data persistence across reboot is unverified; the 512 MiB Data volume used for is volatile. Writes are not qualified on the original signed volumes.

### Next action {#storage-next_action}

- Measure persistence: write a known file in the Data volume, reboot, and verify it survives within the allocated region.

### Evidence {#storage-evidence}

- `device`: [Verified UEFI FAT CRC 95AC43EA and captured XNU UFS handoff registers at the intentional framebuffer stop.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/ufs-handoff.md)
  Command: <code>python scripts/test_ktm_fastboot.py boot ktm-ufs-inspect-r24</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.
- `device`: [Verified UEFI FAT CRC 941D8FE0 and captured single-doorbell queue mode and SID 0x60 routing to context bank 1.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/ufs-handoff.md)
  Command: <code>python scripts/test_ktm_fastboot.py boot ktm-ufs-inspect-r25</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.
- `device`: [Captured bank 1 with stage 1 translation disabled, stage 2 bypassed, VA64 enabled and one route in the scanned group range.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/ufs-handoff.md)
  Command: <code>python scripts/test_ktm_fastboot.py boot ktm-ufs-inspect-r26</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.
- `device`: [Mounted the Data volume and served AppleKeyStore traffic from the original userland.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/userland.md)
  Command: <code>python scripts/test_ktm_fastboot.py boot &lt;label&gt;; python scripts/receive_usb_log.py --stage xnu --reboot --wait 300</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.

## Display {#display}

`device-verified`

### Hardware and dependencies {#display-inputs}

- Target runtime DT and hashed B-slot firmware inputs; see docs/hardware.md.

### Configuration {#display-configuration}

- Guarded board.toml, ktm\_defconfig and candidate dts/ktm.dts; no subsystem is claimed operational.

### Procedure {#display-procedure}

- Review the target inputs and required driver interfaces, implement the smallest dependency-complete path, then validate on ktm.

### Development findings {#display-findings}

- Displayed the UniXNU 0.1.0 menu on the 1272x2800 panel. It reused the firmware framebuffer for the XNU text console. It displayed launchd early boot completion.
- Presents the iPadOS lock screen with 22 retired frames and display sleep disabled, so a userland frame reaches the panel through the inherited framebuffer.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- Native panel initialization, backlight control and GPU composition are not implemented; presentation uses the firmware framebuffer.

### Next action {#display-next_action}

- Implement backlight control and verify a brightness change before adding native panel initialization.

### Evidence {#display-evidence}

- `device`: [PLQ110 exact image reached UniXNU 0.1.0; volume selection and user-confirmed Tools entry passed. Base source plus local hashed overlays; XNU not started.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/uefi.md)
  Command: <code>python scripts/test_ktm_fastboot.py boot ktm-uefi-nosd-r10</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.
- `device`: [Checkpoint reports 22 retired frames and the lock screen visible on the panel.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/userland.md)
  Command: <code>python scripts/test_ktm_fastboot.py boot &lt;label&gt;; python scripts/receive_usb_log.py --stage xnu --reboot --wait 300</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.

## Input {#input}

`host-verified`

### Hardware and dependencies {#input-inputs}

- Target runtime DT and hashed B-slot firmware inputs; see docs/hardware.md.

### Configuration {#input-configuration}

- Guarded board.toml, ktm\_defconfig and candidate dts/ktm.dts; no subsystem is claimed operational.

### Procedure {#input-procedure}

- Review the target inputs and required driver interfaces, implement the smallest dependency-complete path, then validate on ktm.

### Development findings {#input-findings}

- TouchComm v1 exchange works: identify returns S3910VA0A0-15.20, application info reports a 128-byte report configuration and 12719 x 27999 limits, and configuration and dynamic-config commands are acknowledged.
- The stored 128-byte configuration decodes as a 31-byte gesture prefix plus 12-byte contact records, and a compact replacement configuration is accepted and reads back byte for byte.
- On-controller LBP touch reporting never produces a report: the full sequence succeeds and roughly 2700 polling reads over 20 seconds return only empty messages.
- HBP mode streams 1760-byte active frames, which equals a 44 by 40 sensor image; no field tracks finger position, so contacts need the vendor userspace algorithm.
- Configuring the PM8550VE\_I analogue-rail pin needs an SPMI write through the arbiter read/write channel window, and every access to that window from the ported kernel faults, including reads.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- Touch is not delivered. There is no digitizer, no coordinates, no multitouch identifiers and no release events. Work is paused as of 2026-11-30 pending the vendor userspace frame algorithm or a working SPMI write path. Button input was not part of this work.

### Next action {#input-next_action}

- Reopen touch only with the vendor frame algorithm, a working SPMI write path, or a controller configuration that emits LBP reports.

### Evidence {#input-evidence}

- `host`: [Host loader audit and probe builds pass; the probe measures the controller protocol, HBP frame size and LBP silence documented in the note.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/touch.md)
  Command: <code>python3 scripts/audit_ktm_r19_loader.py --ufs-inspect 86</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.
- `device`: [Runs recorded TouchComm command acknowledgements, 20 HBP frames per window with a 1760-byte maximum, and zero LBP reports.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/touch.md)
  Command: <code>python scripts/test_ktm_fastboot.py boot &lt;label&gt;; python scripts/receive_usb_log.py --stage xnu --reboot --wait 300</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Target runtime DT and hashed B-slot firmware inputs; see docs/hardware.md.

### Configuration {#gpu-configuration}

- Guarded board.toml, ktm\_defconfig and candidate dts/ktm.dts; no subsystem is claimed operational.

### Procedure {#gpu-procedure}

- Review the target inputs and required driver interfaces, implement the smallest dependency-complete path, then validate on ktm.

### Development findings {#gpu-findings}

- Adreno830v2 was observed. No A740 implementation is enabled for this hardware.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- UEFI menu is verified separately; XNU boot and this OS subsystem remain unverified, with source and ABI integration incomplete.

### Next action {#gpu-next_action}

- Reconcile the target UEFI resources and selected components before enabling this subsystem.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Target runtime DT and hashed B-slot firmware inputs; see docs/hardware.md.

### Configuration {#network-configuration}

- Guarded board.toml, ktm\_defconfig and candidate dts/ktm.dts; no subsystem is claimed operational.

### Procedure {#network-procedure}

- Review the target inputs and required driver interfaces, implement the smallest dependency-complete path, then validate on ktm.

### Development findings {#network-findings}

- No ktm implementation or custom-system hardware result is available for this subsystem.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### Current limits {#network-limits}

- UEFI menu is verified separately; XNU boot and this OS subsystem remain unverified, with source and ABI integration incomplete.

### Next action {#network-next_action}

- Reconcile the target UEFI resources and selected components before enabling this subsystem.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Target runtime DT and hashed B-slot firmware inputs; see docs/hardware.md.

### Configuration {#audio-configuration}

- Guarded board.toml, ktm\_defconfig and candidate dts/ktm.dts; no subsystem is claimed operational.

### Procedure {#audio-procedure}

- Review the target inputs and required driver interfaces, implement the smallest dependency-complete path, then validate on ktm.

### Development findings {#audio-findings}

- No ktm implementation or custom-system hardware result is available for this subsystem.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- UEFI menu is verified separately; XNU boot and this OS subsystem remain unverified, with source and ABI integration incomplete.

### Next action {#audio-next_action}

- Reconcile the target UEFI resources and selected components before enabling this subsystem.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`host-verified`

### Hardware and dependencies {#power-inputs}

- Target runtime DT and hashed B-slot firmware inputs; see docs/hardware.md.

### Configuration {#power-configuration}

- Guarded board.toml, ktm\_defconfig and candidate dts/ktm.dts; no subsystem is claimed operational.

### Procedure {#power-procedure}

- Review the target inputs and required driver interfaces, implement the smallest dependency-complete path, then validate on ktm.

### Development findings {#power-findings}

- Reached BSD root-device lookup after the original PMGR adapter hook. The AMFI panic did not recur during this boot. Direct registration telemetry and Qualcomm power controls remain unverified.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- UEFI menu is verified separately; XNU boot and this OS subsystem remain unverified, with source and ABI integration incomplete.

### Next action {#power-next_action}

- Retain the original PMGR adapter for the RAM root test. Collect service diagnostics if the AMFI panic recurs.

### Evidence {#power-evidence}

- `host`: [Pinned adapter ABI, registration hook, original code and rebinding checks passed.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/original-pmgr.md)
  Command: <code>python3 scripts/audit_ktm_pmgr_prelink.py</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.

## Image assembly {#packaging}

`host-verified`

### Hardware and dependencies {#packaging-inputs}

- Target runtime DT and hashed B-slot firmware inputs; see docs/hardware.md.

### Configuration {#packaging-configuration}

- Guarded board.toml, ktm\_defconfig and candidate dts/ktm.dts; no subsystem is claimed operational.

### Procedure {#packaging-procedure}

- Review the target inputs and required driver interfaces, implement the smallest dependency-complete path, then validate on ktm.

### Development findings {#packaging-findings}

- Boots to the UniXNU menu with verified FAT CRC 54014FEE and external configuration.
- The template guard was removed, so the packaging commands build this board instead of refusing it as a template.
- scripts/package.sh --check resolves dependencies, applies the ordered patch series and stops before building: 96 patches, ktm\_defconfig and the ipados-17.7.11-21H461 profile all pass.
- Through images were built with the maintainer's local toolchain and each run verifies the image SHA-256 before booting.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- The complete clean-checkout build is not reproduced yet. The packaging workflow checks out the published board firmware repository int57214152/uefi-ktm, but the board DXE and RAW set is extracted from the device and stays local, so the firmware volume cannot be assembled in a public run yet.

### Next action {#packaging-next_action}

- Assemble the firmware volume with the local board binary set, then record the firmware and image hashes in this record.

### Evidence {#packaging-evidence}

- `host`: [Base revision plus local hashed OS/component/board changes: native rebuild, 80-slot OSKext and exact CPU-personality metadata selection pass. 65 regressions pass. ABI/runtime flags remain unqualified/loadable=false; entry config restored, no device action.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/image4-prelink-preparation.md)
  Command: <code>python3 scripts/verify_ktm_dtrace_rebuild.py; python3 scripts/build_ktm_selected_security.py; python3 -m unittest discover -s kits/XnuPrelink -p test_*.py</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- Target runtime DT and hashed B-slot firmware inputs; see docs/hardware.md.

### Configuration {#diagnostics-configuration}

- Guarded board.toml, ktm\_defconfig and candidate dts/ktm.dts; no subsystem is claimed operational.

### Procedure {#diagnostics-procedure}

- Review the target inputs and required driver interfaces, implement the smallest dependency-complete path, then validate on ktm.

### Development findings {#diagnostics-findings}

- UEFI USB snapshots and QR export were verified on device.
- Found DWC3 halted in device mode and USB stream 0x40 routed to bank 2.
- Verified physical USB2 enumeration and a 68-byte XNU snapshot transfer to Windows with CRC f0166967 and a receipt acknowledgement.
- Verified one automated temporary boot, 68-byte XNU snapshot receipt with CRC 460d8917, USB reboot reply and return of the same Android device with a different boot ID. Exact image SHA256 f30d1831f0e883cfb1f141b6fe70d65ff23d94d919eb7e4d09ad10803ccf3b51; evidence and command are linked from docs/usb-log-capture.md.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- XNU USB transport and restart were verified for the diagnostic snapshot. General panic export and direct reset into fastboot remain unverified. Early SEC output is outside the UEFI snapshot. Private test VID/PID is reserved for local testing.

### Next action {#diagnostics-next_action}

- Confirmed the passcode-free iPadOS lock screen: the kernel writes five setup-done and anti-dim preferences after the Data mount and before launchd, Setup stays at pid 0, no passcode prompt appears, and the display no longer sleeps \(photo evidence/ktm/r84-welcome/screen-r84.jpg; 120-second snapshot CRC f5b50e3c, Setup=0, SpringBoard 54 threads, liveactivitiesd exits=0\). Only input is missing: a swipe up or a home event would reach the home screen. Next: bring up the touchscreen IOHIDDevice \(I2C/SPI\) and, if needed, a minimal home-button event path.

### Evidence {#diagnostics-evidence}

- `device`: [PLQ110 exact image reached UniXNU 0.1.0; volume selection and user-confirmed Tools entry passed. Base source plus local hashed overlays; XNU not started.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/uefi.md)
  Command: <code>python scripts/test_ktm_fastboot.py boot ktm-uefi-nosd-r10</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.
- `device`: [PLQ110 physical USB snapshot receipt passed: 20441 bytes, CRC a4704e66, expected acknowledgement, saved SHA256 verified. Mu base with exact hashed local overlays documented in the evidence; XNU not started.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/uefi-usb.md)
  Command: <code>python scripts/test_ktm_fastboot.py boot ktm-usb-log-export-r13; python scripts/receive_usb_log.py --wait 300</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.
- `host`: [Startup-timeline image built and host-audited: image SHA256 4ef076c2cd888981a3540d34dc86c01f1a59f596ec618e700c99ffee5838baf2, FAT CRC 121FA767, prelink input 33bf00be89305af57abf401b3d6b94e9bfc1b21b12ad225a430ba800988baed0, native 678cedfe554658436a2232ab7678581951e90d164f1dca6d08532e9e75fba690. Export matches the sidecars; only kernel.macho and unixnu.toml change; 29 kalloc slots at 248; production ADT/TrustCache/RAMDisk checks pass; timeline strings, posix\_spawn hook and fail-closed receiver fixture verified.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/usb-log-capture.md)
  Command: <code>python3 scripts/build_ktm_prelink_host.py --ufs-inspect 48 --gop-archive out/host-checks/ktm-mobile-framebuffer-abi/cpu-archive/libNativeLegacyDisplay.late.a --lockdownd-open-checkpoint 76; python3 scripts/audit_ktm_gop_breakpoint.py --lockdownd-open-checkpoint 76; python3 scripts/audit_ktm_pmgr_prelink.py --ufs-inspect 76; python3 scripts/analyze_ktm_kalloc_policy.py --ufs-inspect 76; python3 scripts/build_ktm_ram_root.py --ufs-inspect 76; python3 scripts/audit_ktm_r19_loader.py --ufs-inspect 76</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.
- `device`: [Temporary boot delivered a 1101-byte USB snapshot \(CRC32 1025bbee\) with receipt and reboot acknowledgement, and the same Ace 6 returned with a new Android boot ID. The timeline recorded keybagd execs 123,151,207 and 76,288,029 ticks before the first liveactivitiesd breakpoint, plus one clean keybagd exit; the breakpoint is the SessionSyncEngine brk \#1 at unslid 0x1c18f64f8. GUI not reached.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/usb-log-capture.md)
  Command: <code>python scripts/test_ktm_usb_reboot.py --revision 76</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.
- `host`: [ AppleKeyStore image built and host-audited: image SHA256 b206347aced9071edc98296542333b3a994d81e8731206ac7f996cf767b597bb, FAT CRC 05024FEE, prelink input 64b76d20b835c8432ad049b0c9928caa7eba0e69d3964d064ba919256efc58b4, native 6645b23ce43e75ede905018a989ae677f6fa003f907887c3793e5a6648396f86. The stub class/vtable, late constructor, publish call site in load\_init\_program, aks checkpoint field and zero undefined symbols are verified; only the kernel and entry title change from.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/usb-log-capture.md)
  Command: <code>python3 scripts/build_ktm_ufs_inspect_archive.py --ufs-inspect 48 --late-usb-checkpoint --wide-dma --apple-keystore; python3 scripts/build_ktm_prelink_host.py --ufs-inspect 48 --gop-archive out/host-checks/ktm-mobile-framebuffer-abi/cpu-archive/libNativeLegacyDisplay.late.a --lockdownd-open-checkpoint 77; python3 scripts/audit_ktm_gop_breakpoint.py --lockdownd-open-checkpoint 77; python3 scripts/audit_ktm_pmgr_prelink.py --ufs-inspect 77; python3 scripts/analyze_ktm_kalloc_policy.py --ufs-inspect 77; python3 scripts/build_ktm_ram_root.py --ufs-inspect 77; python3 scripts/audit_ktm_r19_loader.py --ufs-inspect 77</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.
- `device`: [Temporary boot reached the iPadOS lock screen 232 s after boot accept \(Enter Passcode / iPad requires your passcode after restarting; photo evidence\). The photographed NETUI checkpoint shows aks=1, liveactivitiesd exits=0 and no breakpoint, SpringBoard 26 threads, 589 retired frames, chronod exits=0. The USB export timed out because the cable was unplugged for photo transfer, so there is no CRC-checked snapshot for this run.](https://github.com/int57214152/UniXNU-ktm/blob/23e6cfef54b63ab0d1eaf2d19ad46ff9aa4483af/docs/usb-log-capture.md)
  Command: <code>python scripts/test_ktm_usb_reboot.py --revision 77</code>. Revision: `e20ae52ccd1d3043921a88cc2b8d1d6f21cd7c4a`.

</div>
