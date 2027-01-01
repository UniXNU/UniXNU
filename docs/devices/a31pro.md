# ZTE A31 Pro \(A2022H / P875A02\), Qualcomm SM8350 / Lahaina

[guojunc3/UniXNU-zte-a31pro](https://github.com/guojunc3/UniXNU-zte-a31pro)

<div v-pre>

ZTE A31 Pro \(A2022H / P875A02\) SM8350 single-core XNU bring-up. As of 2026-12-29 08:25 vendor\_boot\_a is v18.1 SHA256 031c74f6fe2f57389641359176fd4342d6bee1e7425d0c119d1664648362bb79 \(kernel SHA256 2a779df649aa7cbda4f3e37ac055a0ad745c2375d425967a74209d5e5c165450\). The cause-linked fix \(OSKextLoadKextWithIdentifier for com.apple.iokit.IOMobileGraphicsFamily, replacing the manual a31s294\_ensure\_base\_meta constructor\) eliminated the IMGF null-vtable kernel panic; the trace reaches IOMobileFramebufferLegacy meta lookup size=216 super\_ok=1, mode publish 1080x2400@61Hz, display start result=1, and Early boot complete, but backboardd crash-loops \(Too many corpses being created\) and SpringBoard exits normally \(status=-1\). No desktop proof; device is currently in 9008 EDL mode. See reports/UNX003\_V17\_PREMOD\_AUDIT\_20261228.md and reports/UNX003\_V16\_DISPATCH\_ROOT\_20261228.md.

Source record: [porting.toml](https://github.com/guojunc3/UniXNU-zte-a31pro/blob/ef9e818200dbb637d282338afb37fc470244ef23/porting.toml), `ef9e818200dbb637d282338afb37fc470244ef23`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `planned` |
| [CPU and interrupts](#cpu) | `planned` |
| [Memory and DMA](#memory) | `planned` |
| [Storage and root](#storage) | `planned` |
| [Display](#display) | `planned` |
| [Input](#input) | `planned` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `planned` |
| [Diagnostics](#diagnostics) | `planned` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- SM8350 board inputs and the pinned ipados-17.7.11-21H461 native-only build; see root project hardware and bring-up records.

### Configuration {#configuration-configuration}

- board.toml replaces components and archive tasks to omit SoftwareAES; a31pro\_defconfig unsets XNU\_NATIVE\_AES, XNU\_NATIVE\_UFS and XNU\_NATIVE\_ADRENO.
- Unset directives occupy complete lines because unixnu.config.parse\_config uses re.fullmatch; explanation comments must be separate lines.

### Procedure {#configuration-procedure}

- Parse the device defconfig and actual built .config with the pinned upstream unixnu.config.parse\_config; assert all three settings are false.
- Extract live FAT kernel/ADT/config from the exact vendor\_boot image and hash them; do not infer the kernel from a filename or deleted FAT strings.

### Development findings {#configuration-findings}

- The old SoftwareAES fallback contained 22 external absolute IOAESAccelerator bindings to unmapped original-image addresses; the S119 no-AES kernel has zero external absolute symbols and no NativeAES/IOAESAccelerator symbols.
- S119 kernel SHA256 1245820b531bceeb2019f6f8c3405921525492687e87cedb8911250283172498 matches its build output exactly. The device configuration comment-format correction does not change the three effective values in the already built kernel.
- UNX003 board.toml now force-loads the trimmed ShengUfs fork \(build-a31pro-ufs-root.py + libShengUfsTrimmed-bound.a\) instead of the read-only NativeA31Ufs probe, adds the legacy display archive and Sandbox/AppleMatch plus graphics/HID prelink roots, and enables native-ufs-root=1 plus a full-OS \[userdata\] geometry and root\_match\_volume\_uuid. GopFramebuffer remains deliberately unselected: its sheng object binds absolute addresses from the original prelinked kernelcache that do not exist in a source-rebuilt kernel.
- UNX003 S303 v16 \(vendor\_boot SHA256 65ba232d7e72ec3bfc328776ee2da0861832e050ae0eac8fd5a1e425c16a6923\) reached the user-space trustcache/driverkitd stage before a new Sandbox static-initialization data abort at pc 0xfffffff0057890f8, far=0x68; no desktop success is claimed and the v16 one-shot write budget is consumed.

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.

### Current limits {#configuration-limits}

- This area records the minimal bring-up configuration, not complete component coverage or a successful OS boot. The actual UEFI source-to-FD chain is still incomplete.

### Next action {#configuration-next_action}

- Capture the current clean S119 boot screen/UART and bind the first actual failure or next independent return checkpoint to the exact image SHA.

### Evidence {#configuration-evidence}

- `source`: [Canonical full-line disabled settings; explanations separated from directives.](https://github.com/guojunc3/UniXNU-zte-a31pro/blob/ef9e818200dbb637d282338afb37fc470244ef23/configs/a31pro_defconfig)
- `source`: [Component and archive replacements omit SoftwareAES; root project reports/bringup-20261118-repair/ holds per-image/device logs, without a boot-success claim.](https://github.com/guojunc3/UniXNU-zte-a31pro/blob/ef9e818200dbb637d282338afb37fc470244ef23/board.toml)
- `source`: [UNX003 S303 v13-v16 device-write ledger, current board configuration intent, and the v16 Sandbox static-constructor panic; explicitly records no desktop success.](https://github.com/guojunc3/UniXNU-zte-a31pro/blob/ef9e818200dbb637d282338afb37fc470244ef23/reports/UNX003_PROGRESS_20261228.md)

## Firmware and boot {#firmware}

`planned`

### Hardware and dependencies {#firmware-inputs}

- Identify the firmware and boot hardware, resources and existing component interfaces for this board.

### Configuration {#firmware-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for firmware and boot.

### Procedure {#firmware-procedure}

- Follow the firmware and boot stage in the porting guide and record the actual commands.

### Development findings {#firmware-findings}

- S-045 A31KeyInputDxe is statically packaged in debug FD SHA256 f8ded4b8fc944787206add97af055419992d9c38c9a18f0f74e3c3028f1bdfd0; source supports SPMI v5/v7 and publishes SimpleTextIn. Runtime key input remains unverified.
- User observed EFI\_UNSUPPORTED after STREAM opening small kernel header with S-045 FD probe and again with S-285 boot\_a plus S-289 vendor\_boot. Host S-285/S-289 loader SHA256 1060c49e276737e97e7cf9fe04b037e2a676d3cd0e23d66ad281a9f804b91ae8; both kernel headers are valid ARM64 MH\_EXECUTE. Loader/kernel are in vendor\_boot FAT, not boot\_a FD; runtime path/read bytes remain unknown. See reports/UEFI\_HEADER\_READBACK\_20261217.md.
- At 2026-12-17 12:32, vendor\_boot\_a was restored to S-285 SHA256 e6b9fc11c9ad7b97ac1a87ce7aeacbde4f69f78effbbd0ec8b372afcf902c76a; backup and full-region readback are in \_tmp/one-flash-followup-20261217/. Current boot\_a is S-285-era SHA256 726b6b657f7eaf8851f3f447f8649b65cec169911a926b522c192be680822e1. No reset sent; user will reset.

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- UEFI keys and successful UEFI-to-XNU handoff remain hardware-unverified; no XNU IOHIDEventService provider is present.

### Next action {#firmware-next_action}

- Latest device evidence is S301, not the S-285 header diagnostic. Current device state is unknown; do not change firmware or reboot without new stage evidence and the complete operation gates.

### Evidence {#firmware-evidence}

- `source`: [SPMI key DXE is included in the S-045 debug FD and installs SimpleTextIn; host/static evidence only. Index points to repo-root \`\_tmp/build/uefi-work/Platforms/ZTE/P875A02Pkg/Drivers/A31KeyInputDxe/\`.](https://github.com/guojunc3/UniXNU-zte-a31pro/blob/ef9e818200dbb637d282338afb37fc470244ef23/evidence/a31-key-input-dxe-source.md)
- `device`: [boot\_a readback is S-285-era SHA256 726b6b657f7eaf8851f3f447f8649b65cec169911a926b522c192be680822e1; vendor\_boot\_a restored to S-285 SHA256 e6b9fc11c9ad7b97ac1a87ce7aeacbde4f69f78effbbd0ec8b372afcf902c76a with full readback verified. No reset sent. Revision is the local documentation baseline HEAD; the original 2026-12-17 execution commit is not in HEAD. Historical, superseded by S301 for current device state.](https://github.com/guojunc3/UniXNU-zte-a31pro/blob/ef9e818200dbb637d282338afb37fc470244ef23/evidence/one-flash-followup-20261217.md)
  Command: <code>sha256sum _tmp/one-flash-followup-20261217/vendor_boot_a-readback.img _tmp/one-flash-followup-20261217/raw-4-185271-24576.img</code>. Revision: `f64dcd1db0b262246159d3d5277b59df14a257d3`.
- `device`: [Fresh trace \`\_tmp/edl-user-request-20261217-1923/trace-dump.img\` SHA256 1ece56235ea9e5edb09309dc1cbc4aa9dc9602e17fa3b15c1ee2677f78429ee3, seq117/written118; valid range reaches usermanagerd UMD persona setup and ends mid-UUID. Tail bytes after the written extent are stale; see reports/S285\_TRACE\_S289\_PACKAGE\_AUDIT\_20261217.md. Revision is the local documentation baseline HEAD; the original 2026-12-17 execution commit is not in HEAD. Historical, superseded by S301.](https://github.com/guojunc3/UniXNU-zte-a31pro/blob/ef9e818200dbb637d282338afb37fc470244ef23/evidence/s289-preflight-deploy-20261217.md)
  Command: <code>sha256sum _tmp/s289-preflight-deploy-20261217/vendor_boot_a-readback.img _tmp/s289-preflight-deploy-20261217/raw-4-185271-24576.img</code>. Revision: `f64dcd1db0b262246159d3d5277b59df14a257d3`.

## CPU and interrupts {#cpu}

`planned`

### Hardware and dependencies {#cpu-inputs}

- Identify the cpu and interrupts hardware, resources and existing component interfaces for this board.

### Configuration {#cpu-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for cpu and interrupts.

### Procedure {#cpu-procedure}

- Follow the cpu and interrupts stage in the porting guide and record the actual commands.

### Development findings {#cpu-findings}

- Collect the first cpu and interrupts observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

### Next action {#cpu-next_action}

- Inventory the required cpu and interrupts inputs before implementation.

### Evidence {#cpu-evidence}

Collect evidence using the next action.

## Memory and DMA {#memory}

`planned`

### Hardware and dependencies {#memory-inputs}

- Identify the memory and dma hardware, resources and existing component interfaces for this board.

### Configuration {#memory-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for memory and dma.

### Procedure {#memory-procedure}

- Follow the memory and dma stage in the porting guide and record the actual commands.

### Development findings {#memory-findings}

- Collect the first memory and dma observation, its cause when established, and the resulting implementation decision.
- UNX003 adds package/sheng-ufs-trimmed/SmmuTakeover.h and its host test from the trimmed ShengUfs fork. Host-side source/test coverage only; hardware SMMU handoff and DMA cache policy remain unverified on the device.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

### Next action {#memory-next_action}

- Inventory the required memory and dma inputs before implementation.

### Evidence {#memory-evidence}

Collect evidence using the next action.

## Storage and root {#storage}

`planned`

### Hardware and dependencies {#storage-inputs}

- Identify the storage and root hardware, resources and existing component interfaces for this board.

### Configuration {#storage-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for storage and root.

### Procedure {#storage-procedure}

- Follow the storage and root stage in the porting guide and record the actual commands.

### Development findings {#storage-findings}

- Collect the first storage and root observation, its cause when established, and the resulting implementation decision.
- UNX003 replaces the read-only NativeA31Ufs probe with the trimmed ShengUfs fork: scripts/build-a31pro-ufs-root.py builds NativeUfs.cpp against the source-kernel ABI and scripts/bind-a31pro-storage.py binds its 190-slot IOBlockStorageDevice vtable \(23 overrides, 11 original imports\) as libShengUfsTrimmed-bound.a. board.toml enables native-ufs-root=1 and \[userdata\] first\_lba=1880872, last\_lba=30572538, lba\_bytes=4096 \(117,521,068,032 bytes, matching the device fastboot userdata size\). Root mount is still not device-verified: v16 reached trustcache/driverkitd before a Sandbox static-initialization panic.

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory.
- Reads: SCSI capacity, GPT and known blocks are correct; OS/SystemOS windows stay within userdata.
- Root: the configured volume mounts and launchd starts. Persistence: writes survive reboot within the allocated Data region.

### Current limits {#storage-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

### Next action {#storage-next_action}

- Inventory the required storage and root inputs before implementation.

### Evidence {#storage-evidence}

Collect evidence using the next action.

## Display {#display}

`planned`

### Hardware and dependencies {#display-inputs}

- Identify the display hardware, resources and existing component interfaces for this board.

### Configuration {#display-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for display.

### Procedure {#display-procedure}

- Follow the display stage in the porting guide and record the actual commands.

### Development findings {#display-findings}

- S-285 hardware trace \(seq 382; 2026-12-17\) contains no literal backboardd, WindowServer, IOMobileFramebuffer or IOHIDEventService strings and records SpringBoard crashes for PIDs 111, 141 and 154; trace marker interleaving limits count interpretation and does not prove a unique display root cause.
- S-288 fresh trace \(seq 281; dump SHA256 7b40a6e8d9c62bd93c121fb5c1709fb3bc79e31c0329930c08f1d39a76e6baa5\) records \`NativeLegacyDisplay: not published: stage 8 meta 0 init 1 surface 0/0 probe 0 start 0 dt 0 scale -1\`; display initialization succeeded, but IOSurface root matching returned no service and framebuffer publication/probe/start did not occur.
- Source review found the probe used IONameMatch \(provider registry name\) for service class names. It now calls IOService::serviceMatching\("IOSurfaceRoot"\), matching the target XNU API and UniXNU-zeta precedent. S-289 kernel SHA256 ccff8c79124938766a047843f7ee5511d1cf7a6794f8f68f3c7d116e9727350a and vendor\_boot SHA256 eb8e90271b151aaf86bd17f4ca8e768aecdda4804072ad33921f7ff9cbbcc412 are host-built and readback-verified; runtime root discovery and framebuffer publication await this boot's trace.
- S-289 still contains S-288's b4 daemon policy and seven display gates, so the current trial is not a single-variable hardware A/B. The historical \`\_tmp/edl-S-288/trace-s288.txt\` is stale and must not be used as runtime evidence.
- UNX003 v18 cause-linked fix \(vendor\_boot SHA256 143989a9a2d420dadfeab01548aa14811e80f7803cbcbc747edff315657b12e6\) replaces the manual a31s294\_ensure\_base\_meta constructor with OSKextLoadKextWithIdentifier\("com.apple.iokit.IOMobileGraphicsFamily"\) placed before preModLoad; this eliminated the IMGF null-vtable data abort \(far=0x68\) that v16 hit, and the v18 trace shows meta lookup size=216 super\_ok=1, mode publish 1080x2400, display start result=1, and Early boot complete, but SpringBoard still SIGTRAP crash-looped. v18.1 \(vendor\_boot SHA256 031c74f6fe2f57389641359176fd4342d6bee1e7425d0c119d1664648362bb79, ADRP+LDR high-word fix for the cave helper load address\) then changed SpringBoard to a normal exit \(sig=0 status=-1\) while backboardd crash-loops with 'Too many corpses being created'; its trace also records A31S304 imgf-load=0x7a5e470 base-before=0xfffffff0079ee10c vtable=0 \(the IMGF load returns non-zero and the vtable remains zero\) and repeated IOMobileFramebufferUserClient::s\_map\_display\_type 'display type is 0'. No desktop success is claimed.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

### Next action {#display-next_action}

- Continue exact 21H461 host-side closure of the SpringBoard SIGABRT/display symptom and the producer-to-FBS path; do not conflate the 2026-12-21 assertion artifact with the 00:39 trace or infer a repair from static mode properties. Current device state is unknown.

### Evidence {#display-evidence}

- `device`: [S-285 trace: seq 382 / 383 blocks / 0 failures; Early boot complete once; SpringBoard PIDs 111, 141, 154 crashed; display/input service strings absent; interleaved markers limit interpretation. Command verifies trace text SHA256 0802f6ae51c5798d1f359c847676cf8921bf36cb178b7722b1cd68be896d6cd0; revision is the local documentation baseline HEAD, not the original 2026-12-17 execution commit.](https://github.com/guojunc3/UniXNU-zte-a31pro/blob/ef9e818200dbb637d282338afb37fc470244ef23/evidence/edl-S-285-resume-20261217-trace.md)
  Command: <code>sha256sum _tmp/edl-S-285-resume-20261217/trace.txt</code>. Revision: `f64dcd1db0b262246159d3d5277b59df14a257d3`.
- `device`: [Fresh S-288 trace: seq 281 / 282 blocks / 0 failures; stage 8 init=1 but surface=0/0, no publication/probe/start; b4 policy; SpringBoard PID 108 crash once. Command verifies trace text SHA256 41d11c53b4e933909118d4e4a6717f89ac87d0efb21c109b8e2bebc4169b393e; revision is the local documentation baseline HEAD, not the original execution commit.](https://github.com/guojunc3/UniXNU-zte-a31pro/blob/ef9e818200dbb637d282338afb37fc470244ef23/evidence/edl-S288-current-before-sleep-20261217.md)
  Command: <code>sha256sum _tmp/edl-S288-current-before-sleep-20261217/trace.txt</code>. Revision: `f64dcd1db0b262246159d3d5277b59df14a257d3`.
- `device`: [S-289 vendor\_boot and S-285-based FD probe both written and full readback SHA256 verified; reset exited EDL, but runtime display/key behavior remains pending. Revision is the local documentation baseline HEAD, not the original 2026-12-17 execution commit.](https://github.com/guojunc3/UniXNU-zte-a31pro/blob/ef9e818200dbb637d282338afb37fc470244ef23/evidence/s289-preflight-deploy-20261217.md)
  Command: <code>sha256sum _tmp/s289-preflight-deploy-20261217/vendor_boot_a-readback.img _tmp/s289-preflight-deploy-20261217/raw-4-185271-24576.img</code>. Revision: `f64dcd1db0b262246159d3d5277b59df14a257d3`.

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- Identify the input hardware, resources and existing component interfaces for this board.

### Configuration {#input-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for input.

### Procedure {#input-procedure}

- Follow the input stage in the porting guide and record the actual commands.

### Development findings {#input-findings}

- Collect the first input observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

### Next action {#input-next_action}

- Inventory the required input inputs before implementation.

### Evidence {#input-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Identify the gpu hardware, resources and existing component interfaces for this board.

### Configuration {#gpu-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for gpu.

### Procedure {#gpu-procedure}

- Follow the gpu stage in the porting guide and record the actual commands.

### Development findings {#gpu-findings}

- Collect the first gpu observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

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

- Collect the first network observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### Current limits {#network-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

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

- Collect the first audio observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

### Next action {#audio-next_action}

- Inventory the required audio inputs before implementation.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- Identify the power hardware, resources and existing component interfaces for this board.

### Configuration {#power-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for power.

### Procedure {#power-procedure}

- Follow the power stage in the porting guide and record the actual commands.

### Development findings {#power-findings}

- Collect the first power observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

### Next action {#power-next_action}

- Inventory the required power inputs before implementation.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`planned`

### Hardware and dependencies {#packaging-inputs}

- Identify the image assembly hardware, resources and existing component interfaces for this board.

### Configuration {#packaging-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for image assembly.

### Procedure {#packaging-procedure}

- Follow the image assembly stage in the porting guide and record the actual commands.

### Development findings {#packaging-findings}

- Collect the first image assembly observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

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

- Collect the first diagnostics observation, its cause when established, and the resulting implementation decision.
- UNX003 adds A31KeyStoreProbe.cpp, LegacyDisplayProbe.cpp, RootDiagnostics.h with its host tests, scripts/audit-mobile-graphics-legacy-a31pro.py and scripts/data/a31pro-driver-inputs.toml plus verify-driver-inputs.py. The v15 and v16 screen-log panic analyses are recorded in reports/UNX003\_V15\_PANIC\_ROOT\_CAUSE\_20261228.md and reports/UNX003\_PROGRESS\_20261228.md; these are host/static diagnostics of device logs, not a desktop-success claim.
- UNX003 v17.3/v18/v18.1 diagnostic traces \(reports/UNX003\_V17\_PREMOD\_AUDIT\_20261228.md, UNX003\_V16\_DISPATCH\_ROOT\_20261228.md, UNX003\_GITHUB\_METACLASS\_RESEARCH\_20261228.md\) progressively eliminated the kernel panic and advanced to a user-space backboardd crash loop; the v18.1 trace records A31S304 imgf-load=0x7a5e470 vtable=0, A31S293 meta lookup size=216 super\_ok=1, A31S299 mode publish 1080x2400, and A31S297 SpringBoard exit sig=0 status=-1. These are diagnostic observations, not a desktop-success claim.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

### Next action {#diagnostics-next_action}

- Inventory the required diagnostics inputs before implementation.

### Evidence {#diagnostics-evidence}

Collect evidence using the next action.

</div>
