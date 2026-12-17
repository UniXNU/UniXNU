# OnePlus 13T PKX110 with the native Adreno 830 GPU \(Shad0w23333\)

[Shad0w23333/UniXNU-Pagani_SM8750](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750)

<div v-pre>

OnePlus 13T PKX110: the native Adreno830 driver runs the iPadOS 17.7.11 desktop through Metal on hardware \(system apps, widgets, Control Center\); Wi-Fi, Bluetooth, audio, sensors and camera are implemented and host-tested but not yet booted; Data is a RAM disk.

Source record: [porting.toml](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/porting.toml), `25b110978fec628cc29bf5bd1b5b5ce830156bfd`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `device-verified` |
| [Storage and root](#storage) | `host-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `device-verified` |
| [GPU](#gpu) | `device-verified` |
| [Network](#network) | `implemented` |
| [Audio](#audio) | `implemented` |
| [Power](#power) | `host-verified` |
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |
| [sensors](#sensors) | `implemented` |
| [camera](#camera) | `implemented` |

## Configuration {#configuration}

`host-verified`

Components: `PaganiArmDTPlatform`, `NativeAES`, `NativeKeyStoreEvents`.

### Hardware and dependencies {#configuration-inputs}

- Four layers: ARM64, pinned sm8750, ipados-17.7.11-21H461, OnePlus 13T. Arrays are complete replacements.

### Configuration {#configuration-configuration}

- schema\_version=2; soc\_source=sm8750; complete component/fragment/archive arrays; configs/oneplus13t\_defconfig.

### Procedure {#configuration-procedure}

- From UniXNU: defconfig oneplus13t\_defconfig -D ../UniXNU-Pagani\_SM8750; fetch; status --json; tree; run scripts/test-format2.py with the main scripts on PYTHONPATH.

### Development findings {#configuration-findings}

- Four profiles select 18 components. PaganiInput and PaganiPanel are embedded in the ABI-qualified display archive and depend on QcomGeniSpi plus Sm8750Platform. Build 48 passed the complete configuration checks, driver compilation, final kernel link and prelink. Its source pins are device e6435b2bda6e91431f3bc0c442d1ff9c47be1451, main 42ffa07e9b82f7ffc37499392b2751e146647a6a, drivers 143e958bea8ae8ad7f47723cd105a589084f913d and SoC 9e90b16861612c0251c453ccbf6cf10592ea87e2.
- The documentation workflow checks out pinned driver submodules so repository-relative evidence links resolve during validation. Current pins include the UFS completion recheck. Build 49 passed cloud regressions, full kernel link and prelink; its matching boot image passed local assembly and readback. Build-49 hardware feedback is recorded below.
- Official UniXNU ae68700 is merged with the maintained 13T catalog. The J120AP/product-id identity and all selected XNU patches pass the updated format-2 contract. Build 49 was temporarily booted; the user reported no repeat panic during the observed test. Build 50 includes Setup completion preferences, upstream HID collection ordering and retained peripheral diagnostics. Cloud compilation, original/compiled ABI checks, full link/prelink and matching image readback passed; fastboot accepted the temporary boot, with runtime feedback pending.
- Build-50 hardware feedback confirms the lock screen after skipping Setup and working short/long power-key actions. Touch failed during TouchComm startup. Build 51 corrects SPI read bytes, detects v1/v2 and retains detailed protocol diagnostics below the camera cutout. Portable and cloud regressions, full compilation/link/prelink and matching image readback passed; fastboot accepted the temporary boot, with touch behavior awaiting observation.
- Build-51 hardware feedback reports first-transfer SPI timeout \(T0 00 header, r=ffffff92, v=0, n=0\). The next candidate exposes the existing pre-cancel GENI snapshot; its adapter and overlay regressions pass. Full compilation of this diagnostic update is pending.
- Build 52 reached input object compilation but the early-console dependency check rejected a compiler-generated bzero from the five-row stack snapshot. The renderer now copies one 80-byte row at a time. ARM64 automatic-initialization reproduction and host display/panic checks pass; build 53 subsequently passed the full production object and final kernel build.
- Build-53 feedback confirms GENI FIFO\_IF\_DISABLE=1 and a first-read timeout. The next candidate selects existing SE DMA for FIFO-disabled engines and supplies the board SMMU extent. Local transport, overlay and both SMMU build variants pass; full compilation and hardware DMA remain pending.
- Build 54 passed all component contracts, regressions, full compilation/link/prelink and image readback. Source pins: device fba1472, main 1397e2d, drivers 26a32f5, SoC b6706a5. Fastboot accepted the temporary boot; hardware DMA/touch feedback is pending.
- Build-54 hardware feedback reports T0 00 header r=ffffffb9 v=0 n=0 with no SPI error rows. The next candidate retains the first successful RX/header, GPIO levels and DMA counts. Local actual-adapter and overlay regressions pass; its full kernel build is pending.
- Build 55 passed all 18 component contracts, regressions, original/compiled ABI checks, full compilation/link/prelink and matching image readback. Source pins: device 664530f, main b689e9a, drivers 339d4df, SoC b6706a5. Fastboot accepted the temporary boot; first-read diagnostic values and touch behavior await observation.
- Build-55 hardware feedback confirms a completed four-byte SE DMA read with TX/RX length-in 4 and idle GENI state, but all RX bytes are zero. Touch still fails with -71 before HID startup. The next investigation compares stock Android power and SPI state.
- A read-only Android 16 baseline on the local 6.6.118 kernel confirms enabled 1.8 V/3.1 V touch rails and retained SPI logs with valid a5 frames. The OnePlus driver uses cs\_clk\_delay=50 and inter\_words\_delay=0; this port does not explicitly program SE\_SPI\_DELAY\_COUNTERS. No runtime code or build-55 image changed.
- The next touch candidate adds board-owned RPMh resource names/voltages and SPI delays, with shared checked controller operations. Actual-adapter, power fault, transport and overlay regressions pass. Build 56 passed full cloud compilation and downloaded-artifact checks; this round ended without a device boot.
- Build 56 passed all 18 component contracts, regressions, original/compiled ABI checks and full kernel link/prelink in 20m13s. Source pins: device 3a12121, main ca164eb, drivers cab2d4d, SoC a06a072. The kernel and paired inputs are downloaded and locally verified; no image assembly or device boot was performed.
- After the user connected fastboot, the matching build-56 image passed local assembly and readback. Sending and Booting returned OKAY for fastboot boot, with no partition flash. Runtime touch/power feedback is pending.
- Build-56 hardware feedback confirms a valid S3910 identification header and successful kernel HID submissions \(r=0, observed n=430\), with a nonzero contact mask on press and zero on release. Lock-screen swipes and tapping Cancel in the power menu remain unresponsive. UI touch is not qualified.
- The next candidate pins drivers 6038f39 and main 5ae8fe4, with a standalone 13/4 touch descriptor, product-scoped event-driver matching and qualified 21H461 event dispatch. Host regressions and original ABI checks pass; full compilation and download are pending.
- Build 57 passed all 18 component contracts, host regressions, original/compiled ABI checks and full kernel link/prelink in 17m11s. Source pins are device ad6ed2d, main 5ae8fe4, drivers 6038f39 and SoC a06a072. The kernel and paired inputs are downloaded and locally verified.
- After the user connected fastboot, the matching build-57 image passed assembly and readback. Fastboot Sending and Booting returned OKAY in 2.706s without flashing. System startup and touch behavior await hardware feedback.
- After the build-57 temporary boot, the user confirmed that touch is working. Basic touch response is now device-observed for source ad6ed2d and the recorded build-57 image; detailed gesture and stability qualification remains incomplete.
- The next candidate selects eight SM8750 CPU affinities and the platform status overlay, disables the touch overlay and retains the 4 GiB owned window. The full patch chain, 18 component contracts, actual XNU topology lookup, 21 ARM64 assembly blocks, eight kernel-source checks and console/peripheral regressions pass locally. Cloud compilation and device validation are pending.
- Build 58 failed during bootstrap start.s assembly because HAS\_CLUSTER exposed Apple-only CPU\_OVRD accesses. The corrected SoC profile sets NO\_CPU\_OVRD=1. A regression compiling actual reset/resume assembly with the selected board header reproduces the old failure and passes after the fix; the full patch chain and 18 component/ADT contracts pass. Full recompilation and eight-core hardware validation remain pending.
- Build 59 passed all host contracts, actual reset/resume assembly checks, production object/ABI checks and full kernel link/prelink in 21m38s. Source pins are device 859dbce, main 13cc99b, drivers 3ba7f19 and SoC 76fb502. The kernel and paired inputs are downloaded and locally verified; no new boot image or device boot was performed.
- The matching build-59 boot image passed local assembly/readback, including eight actual ADT CPU affinities and all SMP arguments. Fastboot accepted the user-authorized temporary launch in 2.680s without flashing. System startup and CPU/RAM observations await feedback.
- Build-59 user feedback confirms a scheduler ticket-lock panic on MPIDR affinity 0x200 after the accepted temporary boot. The next device-only diagnostic patch retains the eight-core policy and adds lock identity plus a bounded call trace; full compilation is pending.
- Build 60 passed all cloud contracts, nine source-kernel regressions, production object/ABI checks and full kernel link/prelink in 11m49s. The exact device faa6aa2, main 13cc99b, drivers 3ba7f19 and SoC 76fb502 inputs are downloaded and verified. No build-60 image or device boot was performed.
- The build-60 image passed local assembly/readback and fastboot accepted the user-authorized temporary launch in 2.659s without flashing. Runtime behavior and the new CPU panic trace await observation.
- The candidate pins SoC 37ccfbe and main d967069 for the Clutch single-pset policy. All eight CPU affinities, two hardware clusters and the 4 GiB owned window are retained. The selected-source regression reproduces the old double lock and passes the correction. The full patch chain, 18 component contracts, eight-core ADT, actual reset/resume assembly and nine kernel-source checks pass; full compilation is pending.
- Build 61 stopped before kernel compilation because the new host fixture redefined the macOS SDK \_\_unused macro under -Werror. The test now keeps an existing system definition with \#ifndef; the actual single-pset kernel correction is unchanged. A fresh full build is required.
- Build 62 passed all cloud contracts, original/compiled ABI checks and full kernel link/prelink in 21m29s. Device c87bced, main d967069, drivers 3ba7f19 and SoC 37ccfbe match the downloaded inputs. The macOS fixture correction passes; no new device boot was performed.
- The matching build-62 image passed assembly/readback and fastboot accepted the user-authorized temporary launch in 2.671s without flashing. System startup and CPU/RAM observations await feedback.
- The display-timeout candidate pins drivers 14f50fc and main 52560be. The full patch chain, 18 component contracts, eight-affinity ADT, actual reset/resume assembly and Clutch single-pset regression pass locally. The touch implementation and 4 GiB window are retained. Full compilation is pending.
- Build 63 passed all cloud contracts, original/compiled ABI checks and full kernel link/prelink in 17m00s. Device 3c39baf, main 52560be, drivers 14f50fc and SoC 37ccfbe match the downloaded inputs. No new device boot was performed.
- The matching build-63 image passed assembly/readback and fastboot accepted the user-authorized temporary launch in 2.791s without flashing. System startup and CPU/RAM observations await feedback.
- Build-63 user feedback confirms system startup and normal touch with CPU reg=8 online=8 T=ff I=ff and RAM MiB=4096. This is tied to the recorded image and exact build-source pins; no runtime code or configuration changed after the test.

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.

### Current limits {#configuration-limits}

- The main fork carries community catalog entries; stock upstream alone cannot resolve this selection.

### Next action {#configuration-next_action}

- Keep build 63 as the verified eight-core baseline and validate further platform changes independently.

### Evidence {#configuration-evidence}

- `host`: [The device feed and lock pin SoC b79d675, and upstream.rev pins main b962645 with the matching Sm8750Platform catalog revision. Local profile resolution found 18 selected components; a clean remote fetch remains for cloud CI.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/feeds.toml)
  Command: <code>./unixnu status -D ../UniXNU-Pagani_SM8750 --local-module soc:sm8750=../UniXNU-sm8750-common</code>. Revision: `830e21446dd45a1b8c0c7b350221ce60e87c2379`.
- `device`: [Build-63 user feedback confirms system startup and normal touch with CPU reg=8 online=8 T=ff I=ff and RAM MiB=4096. This is tied to the recorded image and exact build-source pins; no runtime code or configuration changed after the test.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot boot stage7-run-63/boot.img; user-observed system, touch and CPU/RAM overlay</code>. Revision: `3c39bafed673ce1233f533e5b8193a1436d894a3`.
- `host`: [The matching build-63 image passed assembly/readback and fastboot accepted the user-authorized temporary launch in 2.791s without flashing. System startup and CPU/RAM observations await feedback.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `3c39bafed673ce1233f533e5b8193a1436d894a3`.
- `host`: [Build 63 passed all cloud contracts, original/compiled ABI checks and full kernel link/prelink in 17m00s. Device 3c39baf, main 52560be, drivers 14f50fc and SoC 37ccfbe match the downloaded inputs. No new device boot was performed.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40520726310)
  Command: <code>Actions build 63; download; actual display-vtable, Clutch-policy and paired Data checks</code>. Revision: `3c39bafed673ce1233f533e5b8193a1436d894a3`.
- `source`: [The display-timeout candidate pins drivers 14f50fc and main 52560be. The full patch chain, 18 component contracts, eight-affinity ADT, actual reset/resume assembly and Clutch single-pset regression pass locally. The touch implementation and 4 GiB window are retained. Full compilation is pending.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `host`: [The matching build-62 image passed assembly/readback and fastboot accepted the user-authorized temporary launch in 2.671s without flashing. System startup and CPU/RAM observations await feedback.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `c87bced3d8fba74f11c9f91ed6494fb741f29f90`.
- `host`: [Build 62 passed all cloud contracts, original/compiled ABI checks and full kernel link/prelink in 21m29s. Device c87bced, main d967069, drivers 3ba7f19 and SoC 37ccfbe match the downloaded inputs. The macOS fixture correction passes; no new device boot was performed.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40505777459)
  Command: <code>Actions build 62; download; source-pin, linked Clutch policy and paired Data verification</code>. Revision: `c87bced3d8fba74f11c9f91ed6494fb741f29f90`.
- `host`: [Build 61 stopped before kernel compilation because the new host fixture redefined the macOS SDK \_\_unused macro under -Werror. The test now keeps an existing system definition with \#ifndef; the actual single-pset kernel correction is unchanged. A fresh full build is required.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40505475023)
  Command: <code>Actions build 61 configuration contracts; inspect failed log</code>. Revision: `0922d28d807f5c4f2cba2d361136c482240cfd50`.
- `source`: [The candidate pins SoC 37ccfbe and main d967069 for the Clutch single-pset policy. All eight CPU affinities, two hardware clusters and the 4 GiB owned window are retained. The selected-source regression reproduces the old double lock and passes the correction. The full patch chain, 18 component contracts, eight-core ADT, actual reset/resume assembly and nine kernel-source checks pass; full compilation is pending.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `host`: [The build-60 image passed local assembly/readback and fastboot accepted the user-authorized temporary launch in 2.659s without flashing. Runtime behavior and the new CPU panic trace await observation.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `faa6aa2cbd8d0a005f85cb2ad6749c769df6e586`.
- `host`: [Build 60 passed all cloud contracts, nine source-kernel regressions, production object/ABI checks and full kernel link/prelink in 11m49s. The exact device faa6aa2, main 13cc99b, drivers 3ba7f19 and SoC 76fb502 inputs are downloaded and verified. No build-60 image or device boot was performed.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40499765573)
  Command: <code>Actions build 60; download; source-pin, panic-format and paired Data verification</code>. Revision: `faa6aa2cbd8d0a005f85cb2ad6749c769df6e586`.
- `source`: [Build-59 user feedback confirms a scheduler ticket-lock panic on MPIDR affinity 0x200 after the accepted temporary boot. The next device-only diagnostic patch retains the eight-core policy and adds lock identity plus a bounded call trace; full compilation is pending.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `host`: [The matching build-59 boot image passed local assembly/readback, including eight actual ADT CPU affinities and all SMP arguments. Fastboot accepted the user-authorized temporary launch in 2.680s without flashing. System startup and CPU/RAM observations await feedback.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `859dbce9a793d194f48399633353073df1dc880f`.
- `host`: [Build 59 passed all host contracts, actual reset/resume assembly checks, production object/ABI checks and full kernel link/prelink in 21m38s. Source pins are device 859dbce, main 13cc99b, drivers 3ba7f19 and SoC 76fb502. The kernel and paired inputs are downloaded and locally verified; no new boot image or device boot was performed.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40483050380)
  Command: <code>Actions build 59; download; source-pin and paired Data verification</code>. Revision: `859dbce9a793d194f48399633353073df1dc880f`.
- `host`: [Build 58 failed during bootstrap start.s assembly because HAS\_CLUSTER exposed Apple-only CPU\_OVRD accesses. The corrected SoC profile sets NO\_CPU\_OVRD=1. A regression compiling actual reset/resume assembly with the selected board header reproduces the old failure and passes after the fix; the full patch chain and 18 component/ADT contracts pass. Full recompilation and eight-core hardware validation remain pending.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>test-format2.py with actual ARM64 reset/resume assembly</code>. Revision: `19e9b8114df32c45b0b36fc32c187db24bf521c6`.
- `source`: [The next candidate selects eight SM8750 CPU affinities and the platform status overlay, disables the touch overlay and retains the 4 GiB owned window. The full patch chain, 18 component contracts, actual XNU topology lookup, 21 ARM64 assembly blocks, eight kernel-source checks and console/peripheral regressions pass locally. Cloud compilation and device validation are pending.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `device`: [After the build-57 temporary boot, the user confirmed that touch is working. Basic touch response is now device-observed for source ad6ed2d and the recorded build-57 image; detailed gesture and stability qualification remains incomplete.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-57 fastboot boot; user confirmed touch is working</code>. Revision: `ad6ed2d5dcb0a12e7d0b24108440b265df33a477`.
- `host`: [After the user connected fastboot, the matching build-57 image passed assembly and readback. Fastboot Sending and Booting returned OKAY in 2.706s without flashing. System startup and touch behavior await hardware feedback.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT readback; fastboot boot</code>. Revision: `ad6ed2d5dcb0a12e7d0b24108440b265df33a477`.
- `host`: [Build 57 passed all 18 component contracts, host regressions, original/compiled ABI checks and full kernel link/prelink in 17m11s. Source pins are device ad6ed2d, main 5ae8fe4, drivers 6038f39 and SoC a06a072. The kernel and paired inputs are downloaded and locally verified.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40461298553)
  Command: <code>Actions build 57; gh run download; kernel/source-pin and packed/raw Data verification</code>. Revision: `ad6ed2d5dcb0a12e7d0b24108440b265df33a477`.
- `source`: [The next candidate pins drivers 6038f39 and main 5ae8fe4, with a standalone 13/4 touch descriptor, product-scoped event-driver matching and qualified 21H461 event dispatch. Host regressions and original ABI checks pass; full compilation and download are pending.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `device`: [Build-56 hardware feedback confirms a valid S3910 identification header and successful kernel HID submissions \(r=0, observed n=430\), with a nonzero contact mask on press and zero on release. Lock-screen swipes and tapping Cancel in the power menu remain unresponsive. UI touch is not qualified.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-56 temporary boot; user transcribed TOUCH/SPI rows and tested press/release, both edge swipes and power-menu Cancel</code>. Revision: `3a12121d3ef9fdee1636500665c5cbb4baf5b83c`.
- `host`: [After the user connected fastboot, the matching build-56 image passed local assembly and readback. Sending and Booting returned OKAY for fastboot boot, with no partition flash. Runtime touch/power feedback is pending.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT readback; fastboot boot</code>. Revision: `3a12121d3ef9fdee1636500665c5cbb4baf5b83c`.
- `host`: [Build 56 passed all 18 component contracts, regressions, original/compiled ABI checks and full kernel link/prelink in 20m13s. Source pins: device 3a12121, main ca164eb, drivers cab2d4d, SoC a06a072. The kernel and paired inputs are downloaded and locally verified; no image assembly or device boot was performed.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40448445357)
  Command: <code>Actions build 56; gh run download; local kernel/source-pin and packed/raw Data verification</code>. Revision: `3a12121d3ef9fdee1636500665c5cbb4baf5b83c`.
- `source`: [The next touch candidate adds board-owned RPMh resource names/voltages and SPI delays, with shared checked controller operations. Actual-adapter, power fault, transport and overlay regressions pass. Build 56 passed full cloud compilation and downloaded-artifact checks; this round ended without a device boot.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `device`: [A read-only Android 16 baseline on the local 6.6.118 kernel confirms enabled 1.8 V/3.1 V touch rails and retained SPI logs with valid a5 frames. The OnePlus driver uses cs\_clk\_delay=50 and inter\_words\_delay=0; this port does not explicitly program SE\_SPI\_DELAY\_COUNTERS. No runtime code or build-55 image changed.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Read-only ADB root capture of Android regulator, GPIO, clock and existing SPI IPC logs; compare OnePlus touch and GENI source</code>. Revision: `bdeec6693f1b8488a3286446f0b93c13c02d6785`.
- `device`: [Build-55 hardware feedback confirms a completed four-byte SE DMA read with TX/RX length-in 4 and idle GENI state, but all RX bytes are zero. Touch still fails with -71 before HID startup. The next investigation compares stock Android power and SPI state.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-55 temporary boot; user transcribed TOUCH and both SPI rows, then confirmed return code b9</code>. Revision: `664530f8de814569c8255d07b67c7e2f6d6db3bd`.
- `host`: [Build 55 passed all 18 component contracts, regressions, original/compiled ABI checks, full compilation/link/prelink and matching image readback. Source pins: device 664530f, main b689e9a, drivers 339d4df, SoC b6706a5. Fastboot accepted the temporary boot; first-read diagnostic values and touch behavior await observation.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40437346840)
  Command: <code>Actions build 55; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback; fastboot boot</code>. Revision: `664530f8de814569c8255d07b67c7e2f6d6db3bd`.
- `host`: [Build 54 passed all component contracts, regressions, full compilation/link/prelink and image readback. Source pins: device fba1472, main 1397e2d, drivers 26a32f5, SoC b6706a5. Fastboot accepted the temporary boot; hardware DMA/touch feedback is pending.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40369222494)
  Command: <code>Actions build 54; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback; fastboot boot</code>. Revision: `fba147283bead8e3e9f7c3ce9edc36f012bb1ec9`.
- `host`: [Build 53 passed all 18 component contracts, full C/C++ compilation, early-console runtime checks, kernel link/prelink and matching image readback. Sending and Booting returned OKAY; SPI snapshot observations are pending.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Actions build 53; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback</code>. Revision: `c5edbf3617dd5effd63b74f915218539adca1476`.
- `host`: [Build 51 passed all 18 component contracts, full C/C++ compilation, kernel link/prelink and matching image readback. Sending and Booting returned OKAY; touch behavior awaits observation.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Actions build 51; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback</code>. Revision: `9d9726f53038aa5d090dd13502064de9b4c94128`.
- `host`: [Build 50 passed all 18 component contracts, full kernel compilation/link/prelink, matching image assembly and actual payload readback. Sending and Booting returned OKAY; system UI and peripheral behavior await observation.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Actions build 50; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback</code>. Revision: `1e98cc4c10c86904d7cafc6cb98dc4a29538628d`.
- `device`: [Sending and Booting returned OKAY. The user reported no repeat panic during the test, while touch, volume/power keys and brightness remained unusable. Test duration was not specified; this does not qualify long-term stability or input.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot -s 3B15BB01BAT00000 boot stage7-run-49/boot.img; user observation</code>. Revision: `be18db0025fbde66ffd0a55302f9c1bc0fe3c122`.
- `host`: [Build 49 passed configuration, UFS regressions, complete kernel link/prelink and matching boot-image assembly/readback. The UFS completion recheck is included; hardware retest remains pending.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>test-format2.py; test-stage6.py; ./unixnu kernel -j 3; ./unixnu payload; ./unixnu bootimg; FAT readback</code>. Revision: `be18db0025fbde66ffd0a55302f9c1bc0fe3c122`.
- `host`: [All 18 selected components resolved at their pinned revisions; archive ordering, ADT checks, full kernel link and prelink passed. Downloaded kernel and report agree at 127778816 bytes; hardware remains untested.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40183635568)
  Command: <code>test-format2.py; ./unixnu status --json; ./unixnu kernel -j 3</code>. Revision: `e6435b2bda6e91431f3bc0c442d1ff9c47be1451`.
- `host`: [Four layers, 15 pinned components, complete archive order and matching required ADT properties passed.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40174199304)
  Command: <code>test-format2.py; ./unixnu status --json</code>. Revision: `af2ba2975a5f0f6dcedfdcc719a1c646876f5804`.
- `source`: [Current format-2 selection and board policy.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/board.toml)
- `source`: [Historical PKX110 observations through build 39; no claim of migrated-image hardware verification.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)

## Firmware and boot {#firmware}

`device-verified`

Components: `PaganiDarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- PKX110 ABL uses init\_boot ramdisk during fastboot boot; embedded payload plus the BootPayload HOB remains necessary.
- Private firmware checkout: IssacL04/UEFI-Pagani\_SM8750 at 50b7313f40684aa25481cd109d7f48b9a50663fa.

### Configuration {#firmware-configuration}

- firmware.config=oneplus13t; firmware.packages points to PaganiDarwinBoot; bootimg.embed\_payload=true.

### Procedure {#firmware-procedure}

- From UniXNU after kernel inputs pass: build package; firmware; payload; bootimg using ignored local input paths.

### Development findings {#firmware-findings}

- PKX110 ABL uses init\_boot ramdisk during fastboot boot; embedded payload plus the BootPayload HOB remains necessary.
- UniXNURamDiskDxe, DiskIoDxe and FAT support the standard FDT handoff; the rebuilt FD contains both paths.
- Build 54 reused the unchanged UEFI and passed complete embedded-payload readback. The same-build kernel, trust cache and RAM Data were temporarily booted without flashing.
- Build 55 reused the unchanged UEFI and passed Android v4, empty ramdisk and embedded FD/FAT checks. Actual kernel, trust cache and volatile Data match this build. Sending and Booting returned OKAY without flashing a partition.
- Android regulator state reports pm\_humu\_l4 enabled at 1.8 V for spi0.0-vdd and pm\_humu\_l16 enabled at 3.1 V for spi0.0-vcc. This is a software power-state baseline, not a physical voltage measurement or evidence that the rails remain enabled under XNU. The read-only capture used the existing debugfs mount and changed no firmware or device configuration.
- Android command DB confirms ldob4 at 0x40800 and ldob16 at 0x41900. The candidate now explicitly enables those touch rails through apps DRV-2 before reset, while retaining GENI microcode. The firmware image is unchanged; no flash or temporary boot is authorized in this build round.
- Build 56 is downloaded with its matching inputs. Firmware and the build-55 boot image remain unchanged; no build-56 boot image, temporary boot or flash was performed.
- The build-56 Android v4 image embeds the unchanged UEFI and a 160 MiB payload containing the matching kernel, trust cache and RAM Data. Local readback passed; fastboot accepted the user-authorized temporary boot without flashing a partition.
- Build 56 reaches valid TouchComm v1 identification and parsed touch reports through retained GENI microcode and SE DMA. The first header is a5 10 1c 00 and the captured SPI delay register is 0xc800; no firmware image or partition was flashed.
- The HID candidate retains build-56 GENI firmware, SE DMA, touch power and SPI timing. No firmware change, image assembly or device boot is part of this build round.
- Build 57 is downloaded with matching inputs; no boot image was assembled, no firmware changed and no device boot or flash was performed. The existing build-56 boot configuration is preserved.
- The build-57 Android v4 image embeds the unchanged 3 MiB UEFI and a 160 MiB FAT with the matching kernel, trust cache and RAM Data. Local readback passed and fastboot accepted the temporary boot; no partition was flashed.
- The build-59 Android v4 image embeds the unchanged 3 MiB UEFI and a 160 MiB payload with the matching kernel, trust cache and RAM Data. Local readback passed and fastboot accepted temporary launch; no firmware or partition was flashed.
- The build-60 Android v4 image embeds the unchanged 3 MiB UEFI plus 160 MiB payload containing the matching kernel, trust cache and RAM Data. Local readback passed and fastboot accepted temporary launch; no firmware or partition was flashed.
- The build-62 Android v4 image embeds the unchanged 3 MiB UEFI plus a 160 MiB FAT with the matching kernel, trust cache and RAM Data. Readback passed and fastboot accepted temporary launch; no firmware or partition was flashed.
- The build-63 Android v4 image embeds the unchanged 3 MiB UEFI and a 160 MiB FAT containing the matching kernel, trust cache and RAM Data. Readback passed and fastboot accepted temporary launch; no firmware or partition was flashed.
- The user-confirmed build-63 system startup verifies the existing embedded-payload boot route with the recorded unchanged 3 MiB UEFI and matching payload. The standard initrd route was not separately exercised and no partition was flashed.

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- Build 48 reached the UI through the existing embedded-payload path. The standard initrd driver was not separately exercised.

### Next action {#firmware-next_action}

- Retain this verified embedded-payload baseline; collect UEFI allocation evidence before enlarging the XNU memory window.

### Evidence {#firmware-evidence}

- `device`: [The user-confirmed build-63 system startup verifies the existing embedded-payload boot route with the recorded unchanged 3 MiB UEFI and matching payload. The standard initrd route was not separately exercised and no partition was flashed.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot boot stage7-run-63/boot.img; user-observed system, touch and CPU/RAM overlay</code>. Revision: `3c39bafed673ce1233f533e5b8193a1436d894a3`.
- `host`: [The build-63 Android v4 image embeds the unchanged 3 MiB UEFI and a 160 MiB FAT containing the matching kernel, trust cache and RAM Data. Readback passed and fastboot accepted temporary launch; no firmware or partition was flashed.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `3c39bafed673ce1233f533e5b8193a1436d894a3`.
- `host`: [The build-62 Android v4 image embeds the unchanged 3 MiB UEFI plus a 160 MiB FAT with the matching kernel, trust cache and RAM Data. Readback passed and fastboot accepted temporary launch; no firmware or partition was flashed.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `c87bced3d8fba74f11c9f91ed6494fb741f29f90`.
- `host`: [The build-60 Android v4 image embeds the unchanged 3 MiB UEFI plus 160 MiB payload containing the matching kernel, trust cache and RAM Data. Local readback passed and fastboot accepted temporary launch; no firmware or partition was flashed.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `faa6aa2cbd8d0a005f85cb2ad6749c769df6e586`.
- `host`: [The build-59 Android v4 image embeds the unchanged 3 MiB UEFI and a 160 MiB payload with the matching kernel, trust cache and RAM Data. Local readback passed and fastboot accepted temporary launch; no firmware or partition was flashed.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `859dbce9a793d194f48399633353073df1dc880f`.
- `host`: [The build-57 Android v4 image embeds the unchanged 3 MiB UEFI and a 160 MiB FAT with the matching kernel, trust cache and RAM Data. Local readback passed and fastboot accepted the temporary boot; no partition was flashed.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT readback; fastboot boot</code>. Revision: `ad6ed2d5dcb0a12e7d0b24108440b265df33a477`.
- `host`: [Build 57 is downloaded with matching inputs; no boot image was assembled, no firmware changed and no device boot or flash was performed. The existing build-56 boot configuration is preserved.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40461298553)
  Command: <code>Actions build 57; gh run download; kernel/source-pin and packed/raw Data verification</code>. Revision: `ad6ed2d5dcb0a12e7d0b24108440b265df33a477`.
- `source`: [The HID candidate retains build-56 GENI firmware, SE DMA, touch power and SPI timing. No firmware change, image assembly or device boot is part of this build round.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `device`: [Build 56 reaches valid TouchComm v1 identification and parsed touch reports through retained GENI microcode and SE DMA. The first header is a5 10 1c 00 and the captured SPI delay register is 0xc800; no firmware image or partition was flashed.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-56 temporary boot; user transcribed TOUCH/SPI rows and tested press/release, both edge swipes and power-menu Cancel</code>. Revision: `3a12121d3ef9fdee1636500665c5cbb4baf5b83c`.
- `host`: [The build-56 Android v4 image embeds the unchanged UEFI and a 160 MiB payload containing the matching kernel, trust cache and RAM Data. Local readback passed; fastboot accepted the user-authorized temporary boot without flashing a partition.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT readback; fastboot boot</code>. Revision: `3a12121d3ef9fdee1636500665c5cbb4baf5b83c`.
- `host`: [Build 56 is downloaded with its matching inputs. Firmware and the build-55 boot image remain unchanged; no build-56 boot image, temporary boot or flash was performed.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40448445357)
  Command: <code>Actions build 56; gh run download; local kernel/source-pin and packed/raw Data verification</code>. Revision: `3a12121d3ef9fdee1636500665c5cbb4baf5b83c`.
- `source`: [Android command DB confirms ldob4 at 0x40800 and ldob16 at 0x41900. The candidate now explicitly enables those touch rails through apps DRV-2 before reset, while retaining GENI microcode. The firmware image is unchanged; no flash or temporary boot is authorized in this build round.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `device`: [Android regulator state reports pm\_humu\_l4 enabled at 1.8 V for spi0.0-vdd and pm\_humu\_l16 enabled at 3.1 V for spi0.0-vcc. This is a software power-state baseline, not a physical voltage measurement or evidence that the rails remain enabled under XNU. The read-only capture used the existing debugfs mount and changed no firmware or device configuration.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Read-only ADB root capture of Android regulator, GPIO, clock and existing SPI IPC logs; compare OnePlus touch and GENI source</code>. Revision: `bdeec6693f1b8488a3286446f0b93c13c02d6785`.
- `host`: [Build 55 reused the unchanged UEFI and passed Android v4, empty ramdisk and embedded FD/FAT checks. Actual kernel, trust cache and volatile Data match this build. Sending and Booting returned OKAY without flashing a partition.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40437346840)
  Command: <code>Actions build 55; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback; fastboot boot</code>. Revision: `664530f8de814569c8255d07b67c7e2f6d6db3bd`.
- `host`: [Build 54 reused the unchanged UEFI and passed complete embedded-payload readback. The same-build kernel, trust cache and RAM Data were temporarily booted without flashing.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40369222494)
  Command: <code>Actions build 54; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback; fastboot boot</code>. Revision: `fba147283bead8e3e9f7c3ce9edc36f012bb1ec9`.
- `host`: [Build 53 reused the unchanged UEFI and passed Android v4, empty ramdisk and embedded FD/FAT checks. The verified image was temporarily booted without flashing a partition.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Actions build 53; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback</code>. Revision: `c5edbf3617dd5effd63b74f915218539adca1476`.
- `host`: [Build 51 reused the unchanged UEFI and passed Android v4, empty ramdisk and embedded FD/FAT checks. The verified image was temporarily booted without flashing a partition.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Actions build 51; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback</code>. Revision: `9d9726f53038aa5d090dd13502064de9b4c94128`.
- `host`: [Build 50 reused the unchanged UEFI and passed Android v4, empty ramdisk, embedded FD/FAT and stock DTB packaging checks. fastboot boot returned OKAY without flashing a partition; this is not a runtime qualification.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Actions build 50; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback</code>. Revision: `1e98cc4c10c86904d7cafc6cb98dc4a29538628d`.
- `host`: [AARCH64 DEBUG package and 3145728-byte FD built locally, including UniXNURamDiskDxe and the retained embedded payload path; hardware boot remains untested.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/MIGRATION.md)
  Command: <code>./unixnu build package; ./unixnu firmware</code>. Revision: `af2ba2975a5f0f6dcedfdcc719a1c646876f5804`.
- `source`: [Current format-2 selection and board policy.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/board.toml)
- `source`: [Historical PKX110 observations through build 39; no claim of migrated-image hardware verification.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)

## CPU and interrupts {#cpu}

`device-verified`

Components: `PaganiArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Captured MPIDR affinities: 0, 0x100, 0x200, 0x300, 0x400, 0x500, 0x10000, 0x10100; PSCI SMC. GICD=0x16000000, GICR=0x16080000, stride=0x40000, CNTFRQ=19200000.

### Configuration {#cpu-configuration}

- Eight board CPU nodes enabled; cpus=8, sheng-smp=1, sheng-smp-gic=1, armcpu-self-ipi=1; XNU\_NATIVE\_ARCH\_TIMER and XNU\_NATIVE\_PAN enabled.

### Procedure {#cpu-procedure}

- Run test-format2.py against the selected patched XNU source, test-kernel-source.py and production assembly/console checks; build the exact pinned kernel before a separately authorized temporary boot.

### Development findings {#cpu-findings}

- The build-57 baseline enabled only MPIDR affinity 0. GICD=0x16000000/0x10000, GICR=0x16080000/0x200000, stride=0x40000, CNTFRQ=19200000.
- The counter conversion uses the firmware CNTFRQ; the shared ARM64 patch preserves the Stage-6 timer correction. The source-kernel suite also executes the real RAMBlock link section with an alternate archive directory.
- The candidate enables all eight captured affinities with PSCI SMC, Aff1 core/Aff2 cluster mapping, eight CPU/two cluster capacity and full-affinity reset/lookup checks. Secondary CPUs install normal XNU exception vectors after MMU setup. Shared counters are atomic; remote redistributor preparation and self IPI are enabled. Host topology and console tests are required; eight-core timer/IPI operation remains unverified.
- Build 58 failed during bootstrap start.s assembly because HAS\_CLUSTER exposed Apple-only CPU\_OVRD accesses. The corrected SoC profile sets NO\_CPU\_OVRD=1. A regression compiling actual reset/resume assembly with the selected board header reproduces the old failure and passes after the fix; the full patch chain and 18 component/ADT contracts pass. Full recompilation and eight-core hardware validation remain pending.
- Build 59 compiles and links all eight-affinity support with NO\_CPU\_OVRD=1 and the secondary-vector correction. Downloaded boot policy, source pins and CPU status strings match. Eight online CPUs, per-core timer/IPI coverage and sustained UI use remain unverified on hardware.
- The actual build-59 image contains all eight captured affinities, PSCI SMC and the requested SMP/GIC/self-IPI arguments. Fastboot Sending and Booting succeeded; processor counts and timer/IPI masks have not yet been observed.
- The build-59 photograph reports a ticket ownership assertion at lock\_ticket.c:143 on MPIDR 0x80000200. The matching kernel resolves the lock to pset0+0x100 \(sched\_lock\). The root cause is unresolved; eight online CPUs and sustained timer/IPI operation are not qualified. The next panic records compact IDs, ticket state and up to eight return addresses without changing lock checks.
- Build 60 compiles the preserved ticket ownership assertion with logical CPU, compact current/owner IDs, ticket state and eight bounded return addresses. It retains the build-59 eight-core startup policy. The scheduler panic remains unresolved until a new hardware trace identifies the caller.
- The actual build-60 image retains all eight affinities, PSCI SMC, remote GICR and self-IPI policy and includes the new ticket-lock call trace. Fastboot accepted the temporary launch; no new CPU counts, interrupt coverage or panic backtrace have been observed yet.
- Build-60 hardware trace has CPU 2, ctid=owner=f1d34, tickets=b0ae0144 and thread\_select+0x84c reacquiring pset0 after Clutch steal. The selected callback returns without unlocking; two hardware clusters had enabled two psets and exposed that stub. The SoC correction disables Clutch multiple\_psets\_enabled, using the existing pset\_create gate to share pset0 across all eight CPUs while preserving real hardware cluster IDs. The selected-source regression reproduces the old failure and passes this policy; hardware validation is pending.
- The actual build-62 Clutch dispatch table has multiple\_psets\_enabled=0, compared with 1 in build 60, with both steal callbacks still matching their symbols. The existing pset\_create gate shares the boot pset across all eight CPUs while retaining both hardware clusters. Selected-source regression and full compilation pass; eight-core online counts, interrupt coverage and runtime stability remain unqualified.
- The actual build-62 image retains all eight CPU affinities, two hardware clusters, PSCI SMC and SMP/GIC/self-IPI arguments, with the verified Clutch single-pset kernel. Fastboot Sending and Booting succeeded; registered/online counts and timer/IPI masks remain unobserved.
- Build-62 user feedback reports a display slot-345 panic, not the preceding scheduler ticket-lock trace. No registered/online or timer/IPI values were supplied, so all-eight-core operation and scheduler stability remain unqualified. The single-pset policy is retained.
- The actual build-63 Clutch table retains multiple\_psets\_enabled=0 and the expected steal callbacks. All eight affinities and SMP arguments remain selected. Online counts and runtime stability are still unqualified.
- The actual build-63 image retains eight CPU affinities, both hardware clusters, PSCI SMC and SMP/GIC/self-IPI arguments, with the binary-verified Clutch single-pset kernel. Fastboot Sending and Booting succeeded; registered/online counts and timer/IPI masks remain unobserved.
- The user reported CPU reg=8 online=8 T=ff I=ff after the build-63 temporary boot. All eight CPUs are registered and online, and every per-core timer and SGI/IPI counter is nonzero. IPI coverage may include the enabled self-test; cross-core stress, sustained interrupt progress, CPU frequency control and long-term stability remain unqualified. Clutch still uses one pset.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- Build 63 confirms eight-core registration/online state and historical timer/IPI coverage. IPI self-test is enabled; directed cross-core stress, long-term stability, CPU frequency control and cluster-aware scheduling remain unqualified.

### Next action {#cpu-next_action}

- Measure per-core counter progress and directed cross-core IPIs under sustained load; separately qualify idle/sleep behavior, CPU frequency control and cluster-aware scheduling.

### Evidence {#cpu-evidence}

- `host`: [The resource-only DTS candidate retains all eight CPU affinities in ADT and the verified build-63 kernel. This boot confirmed system UI and touch, but supplied no new CPU counters or directed cross-core stress result.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Android/FAT/ADT readback of stage7-gpu-resources/boot.img</code>. Revision: `830e21446dd45a1b8c0c7b350221ce60e87c2379`.
- `device`: [The user reported CPU reg=8 online=8 T=ff I=ff after the build-63 temporary boot. All eight CPUs are registered and online, and every per-core timer and SGI/IPI counter is nonzero. IPI coverage may include the enabled self-test; cross-core stress, sustained interrupt progress, CPU frequency control and long-term stability remain unqualified. Clutch still uses one pset.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot boot stage7-run-63/boot.img; user-observed system, touch and CPU/RAM overlay</code>. Revision: `3c39bafed673ce1233f533e5b8193a1436d894a3`.
- `host`: [The actual build-63 image retains eight CPU affinities, both hardware clusters, PSCI SMC and SMP/GIC/self-IPI arguments, with the binary-verified Clutch single-pset kernel. Fastboot Sending and Booting succeeded; registered/online counts and timer/IPI masks remain unobserved.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `3c39bafed673ce1233f533e5b8193a1436d894a3`.
- `host`: [The actual build-63 Clutch table retains multiple\_psets\_enabled=0 and the expected steal callbacks. All eight affinities and SMP arguments remain selected. Online counts and runtime stability are still unqualified.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40520726310)
  Command: <code>Actions build 63; download; actual display-vtable, Clutch-policy and paired Data checks</code>. Revision: `3c39bafed673ce1233f533e5b8193a1436d894a3`.
- `device`: [Build-62 user feedback reports a display slot-345 panic, not the preceding scheduler ticket-lock trace. No registered/online or timer/IPI values were supplied, so all-eight-core operation and scheduler stability remain unqualified. The single-pset policy is retained.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>User-reported build-62 panic photograph and confirmed slot/caller</code>. Revision: `c87bced3d8fba74f11c9f91ed6494fb741f29f90`.
- `host`: [The actual build-62 image retains all eight CPU affinities, two hardware clusters, PSCI SMC and SMP/GIC/self-IPI arguments, with the verified Clutch single-pset kernel. Fastboot Sending and Booting succeeded; registered/online counts and timer/IPI masks remain unobserved.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `c87bced3d8fba74f11c9f91ed6494fb741f29f90`.
- `host`: [The actual build-62 Clutch dispatch table has multiple\_psets\_enabled=0, compared with 1 in build 60, with both steal callbacks still matching their symbols. The existing pset\_create gate shares the boot pset across all eight CPUs while retaining both hardware clusters. Selected-source regression and full compilation pass; eight-core online counts, interrupt coverage and runtime stability remain unqualified.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40505777459)
  Command: <code>Actions build 62; download; source-pin, linked Clutch policy and paired Data verification</code>. Revision: `c87bced3d8fba74f11c9f91ed6494fb741f29f90`.
- `source`: [Build-60 hardware trace has CPU 2, ctid=owner=f1d34, tickets=b0ae0144 and thread\_select+0x84c reacquiring pset0 after Clutch steal. The selected callback returns without unlocking; two hardware clusters had enabled two psets and exposed that stub. The SoC correction disables Clutch multiple\_psets\_enabled, using the existing pset\_create gate to share pset0 across all eight CPUs while preserving real hardware cluster IDs. The selected-source regression reproduces the old failure and passes this policy; hardware validation is pending.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `host`: [The actual build-60 image retains all eight affinities, PSCI SMC, remote GICR and self-IPI policy and includes the new ticket-lock call trace. Fastboot accepted the temporary launch; no new CPU counts, interrupt coverage or panic backtrace have been observed yet.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `faa6aa2cbd8d0a005f85cb2ad6749c769df6e586`.
- `host`: [Build 60 compiles the preserved ticket ownership assertion with logical CPU, compact current/owner IDs, ticket state and eight bounded return addresses. It retains the build-59 eight-core startup policy. The scheduler panic remains unresolved until a new hardware trace identifies the caller.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40499765573)
  Command: <code>Actions build 60; download; source-pin, panic-format and paired Data verification</code>. Revision: `faa6aa2cbd8d0a005f85cb2ad6749c769df6e586`.
- `device`: [The build-59 photograph reports a ticket ownership assertion at lock\_ticket.c:143 on MPIDR 0x80000200. The matching kernel resolves the lock to pset0+0x100 \(sched\_lock\). The root cause is unresolved; eight online CPUs and sustained timer/IPI operation are not qualified. The next panic records compact IDs, ticket state and up to eight return addresses without changing lock checks.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-59 temporary boot; user panic photograph and matching-kernel symbol lookup</code>. Revision: `859dbce9a793d194f48399633353073df1dc880f`.
- `host`: [The actual build-59 image contains all eight captured affinities, PSCI SMC and the requested SMP/GIC/self-IPI arguments. Fastboot Sending and Booting succeeded; processor counts and timer/IPI masks have not yet been observed.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `859dbce9a793d194f48399633353073df1dc880f`.
- `host`: [Build 59 compiles and links all eight-affinity support with NO\_CPU\_OVRD=1 and the secondary-vector correction. Downloaded boot policy, source pins and CPU status strings match. Eight online CPUs, per-core timer/IPI coverage and sustained UI use remain unverified on hardware.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40483050380)
  Command: <code>Actions build 59; download; source-pin and paired Data verification</code>. Revision: `859dbce9a793d194f48399633353073df1dc880f`.
- `host`: [Build 58 failed during bootstrap start.s assembly because HAS\_CLUSTER exposed Apple-only CPU\_OVRD accesses. The corrected SoC profile sets NO\_CPU\_OVRD=1. A regression compiling actual reset/resume assembly with the selected board header reproduces the old failure and passes after the fix; the full patch chain and 18 component/ADT contracts pass. Full recompilation and eight-core hardware validation remain pending.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>test-format2.py with actual ARM64 reset/resume assembly</code>. Revision: `19e9b8114df32c45b0b36fc32c187db24bf521c6`.
- `source`: [The candidate enables all eight captured affinities with PSCI SMC, Aff1 core/Aff2 cluster mapping, eight CPU/two cluster capacity and full-affinity reset/lookup checks. Secondary CPUs install normal XNU exception vectors after MMU setup. Shared counters are atomic; remote redistributor preparation and self IPI are enabled. Host topology and console tests are required; eight-core timer/IPI operation remains unverified.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `host`: [Eight source-kernel regressions and production ARM64 assembly checks passed; the enabled CPU0 code linked successfully. IRQ/IPI behavior was not tested on hardware.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40174199304)
  Command: <code>test-kernel-source.py; test-stage6.py; ./unixnu kernel -j 3</code>. Revision: `af2ba2975a5f0f6dcedfdcc719a1c646876f5804`.
- `source`: [Current format-2 selection and board policy.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/board.toml)
- `source`: [Historical PKX110 observations through build 39; no claim of migrated-image hardware verification.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)

## Memory and DMA {#memory}

`device-verified`

Components: `Sm8750Platform`.

### Hardware and dependencies {#memory-inputs}

- The captured live DT has contiguous RAM at 0x980000000 of size 0x180000000. DarwinBoot requests 0x100000000 and rewrites chosen dram-base/size to its actual allocation.

### Configuration {#memory-configuration}

- payload.dram\_size=0x180000000; payload.adt.owned\_memory\_size=0x100000000.

### Procedure {#memory-procedure}

- Run check-memory-map.py against the captured live.dtb and current UEFI map; inspect actual DarwinBoot allocation before allowing more RAM or DMA.

### Development findings {#memory-findings}

- The captured live DT has contiguous RAM at 0x980000000 of size 0x180000000. DarwinBoot requests 0x100000000 and rewrites chosen dram-base/size to its actual allocation.
- GIC register offsets remain unchanged; the common ADT converter rounds the arm-io window to 16 MiB. UFS uses the extracted SM8750 SMMU operations.
- The captured DDR regions total 12 GiB as 2+4+6 GiB. The high 4 GiB and 6 GiB regions are adjacent; merged Android memory/reg entries describe 9 GiB at 0x8c0000000-0xb00000000. That snapshot does not establish current UEFI free memory. The current kernel manages a single 4 GiB contiguous owned window. The loader accepts a separate 5 GiB trial \(owned\_memory\_size=0x140000000\) only if actual UEFI ConventionalMemory can satisfy it. This CPU candidate retains 4 GiB; no fresh UEFI free map or larger allocation has been observed. RAM Data has sparse 1 GiB logical capacity, not a fixed 1 GiB physical reservation.
- Build 59 retains the 4 GiB owned window. The downloaded sparse RAM Data and embedded UUID match; no larger UEFI allocation was attempted. The Android snapshot contains the documented contiguous 9 GiB interval, which does not prove current UEFI availability.
- The actual build-59 ADT requests 4 GiB. Packed RAM Data matches the build-59 UUID and payload checks. The temporary launch was accepted, but live RAM/free/available counters and any larger allocation remain unobserved.
- Build 59 panicked before live RAM/free/available readings were obtained. The owned window remains 4 GiB while CPU diagnosis continues; no larger window has been tested.
- Build 60 retains the 4 GiB owned window and matching volatile RAM Data. No larger allocation or live memory measurement was performed.
- The actual build-60 ADT requests 4 GiB and its packed RAM Data matches UUID E81D6D67-C2F6-4CAC-9FF9-100EDFF76900. Temporary launch was accepted; live memory readings and larger allocations remain unobserved.
- Build 62 retains the 4 GiB owned window and a verified matching volatile RAM Data image. No larger UEFI allocation or live memory measurement was performed.
- The actual build-62 ADT requests 4 GiB. Its packed RAM Data matches UUID 9E72E6D9-AC74-428E-A275-E8A25FD3264C and all same-build payload checks. The temporary launch was accepted; live RAM/free/available counters and any larger allocation remain unobserved.
- The actual build-63 ADT requests 4 GiB and its packed RAM Data matches UUID 1726EAC0-2168-4118-AFD6-19E12FE306E7. Same-build payload checks pass. Temporary launch was accepted; live RAM counters and larger allocations remain unobserved.
- The user reported RAM MiB=4096 free=24 avail=2368; free and available values change dynamically. This confirms the current 4 GiB XNU window, not full use of the reported 12 GB physical RAM or any larger UEFI allocation. The free-page snapshot alone does not establish memory pressure.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- Build 63 reports a 4096 MiB XNU window. Larger allocations, full physical RAM exposure and each DMA engine still need their own allocation/reservation evidence and targeted validation.

### Next action {#memory-next_action}

- Eight-core startup is confirmed. For a later 5 GiB trial, first collect the actual UEFI free/allocation map and align the owned-window and DRAM declarations; this observation does not change memory policy.

### Evidence {#memory-evidence}

- `host`: [The GPU resource DTS nodes remain disabled and are omitted from ADT. The image retains the eight CPU affinities, 4 GiB owned window, root volume and matching RAM Data; no larger allocation or new DMA mapping was tested.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Android/FAT/ADT readback of stage7-gpu-resources/boot.img</code>. Revision: `830e21446dd45a1b8c0c7b350221ce60e87c2379`.
- `device`: [The user reported RAM MiB=4096 free=24 avail=2368; free and available values change dynamically. This confirms the current 4 GiB XNU window, not full use of the reported 12 GB physical RAM or any larger UEFI allocation. The free-page snapshot alone does not establish memory pressure.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot boot stage7-run-63/boot.img; user-observed system, touch and CPU/RAM overlay</code>. Revision: `3c39bafed673ce1233f533e5b8193a1436d894a3`.
- `host`: [The actual build-63 ADT requests 4 GiB and its packed RAM Data matches UUID 1726EAC0-2168-4118-AFD6-19E12FE306E7. Same-build payload checks pass. Temporary launch was accepted; live RAM counters and larger allocations remain unobserved.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `3c39bafed673ce1233f533e5b8193a1436d894a3`.
- `host`: [The actual build-62 ADT requests 4 GiB. Its packed RAM Data matches UUID 9E72E6D9-AC74-428E-A275-E8A25FD3264C and all same-build payload checks. The temporary launch was accepted; live RAM/free/available counters and any larger allocation remain unobserved.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `c87bced3d8fba74f11c9f91ed6494fb741f29f90`.
- `host`: [Build 62 retains the 4 GiB owned window and a verified matching volatile RAM Data image. No larger UEFI allocation or live memory measurement was performed.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40505777459)
  Command: <code>Actions build 62; download; source-pin, linked Clutch policy and paired Data verification</code>. Revision: `c87bced3d8fba74f11c9f91ed6494fb741f29f90`.
- `host`: [The actual build-60 ADT requests 4 GiB and its packed RAM Data matches UUID E81D6D67-C2F6-4CAC-9FF9-100EDFF76900. Temporary launch was accepted; live memory readings and larger allocations remain unobserved.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `faa6aa2cbd8d0a005f85cb2ad6749c769df6e586`.
- `host`: [Build 60 retains the 4 GiB owned window and matching volatile RAM Data. No larger allocation or live memory measurement was performed.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40499765573)
  Command: <code>Actions build 60; download; source-pin, panic-format and paired Data verification</code>. Revision: `faa6aa2cbd8d0a005f85cb2ad6749c769df6e586`.
- `device`: [Build 59 panicked before live RAM/free/available readings were obtained. The owned window remains 4 GiB while CPU diagnosis continues; no larger window has been tested.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-59 temporary boot; user panic photograph and matching-kernel symbol lookup</code>. Revision: `859dbce9a793d194f48399633353073df1dc880f`.
- `host`: [The actual build-59 ADT requests 4 GiB. Packed RAM Data matches the build-59 UUID and payload checks. The temporary launch was accepted, but live RAM/free/available counters and any larger allocation remain unobserved.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `859dbce9a793d194f48399633353073df1dc880f`.
- `host`: [Build 59 retains the 4 GiB owned window. The downloaded sparse RAM Data and embedded UUID match; no larger UEFI allocation was attempted. The Android snapshot contains the documented contiguous 9 GiB interval, which does not prove current UEFI availability.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40483050380)
  Command: <code>Actions build 59; download; source-pin and paired Data verification</code>. Revision: `859dbce9a793d194f48399633353073df1dc880f`.
- `source`: [The captured DDR regions total 12 GiB as 2+4+6 GiB. The high 4 GiB and 6 GiB regions are adjacent; merged Android memory/reg entries describe 9 GiB at 0x8c0000000-0xb00000000. That snapshot does not establish current UEFI free memory. The current kernel manages a single 4 GiB contiguous owned window. The loader accepts a separate 5 GiB trial \(owned\_memory\_size=0x140000000\) only if actual UEFI ConventionalMemory can satisfy it. This CPU candidate retains 4 GiB; no fresh UEFI free map or larger allocation has been observed. RAM Data has sparse 1 GiB logical capacity, not a fixed 1 GiB physical reservation.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `host`: [DTS/ADT memory and GIC contracts and RAMBlock handoff address bounds passed on the host. DMA behavior was not tested on hardware.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40174199304)
  Command: <code>test-format2.py; test-stage6.py</code>. Revision: `af2ba2975a5f0f6dcedfdcc719a1c646876f5804`.
- `source`: [Current format-2 selection and board policy.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/board.toml)
- `source`: [Historical PKX110 observations through build 39; no claim of migrated-image hardware verification.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)

## Storage and root {#storage}

`host-verified`

Components: `NativeUfs`, `NativeVirtioBlock`, `NativeRamBlock`, `PaganiVerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- The physical root is unixnu on LUN 0, 4096-byte LBAs 44928768..61705983; runtime UFS writes are disabled.

### Configuration {#storage-configuration}

- userdata.partition=unixnu; XNU\_NATIVE\_UFS, OWNER\_ROOT\_AUDIT, TRUST\_CACHE\_RUNTIME, OWNER\_UNION\_SYSTEMOS, NATIVE\_RAM\_BLOCK enabled.

### Procedure {#storage-procedure}

- Prepare UFS policy archives and original trust; prepare RAM Data on macOS; run test-stage6.py and test-root-audit.py; build the kernel.

### Development findings {#storage-findings}

- The physical root is unixnu on LUN 0, 4096-byte LBAs 44928768..61705983; runtime UFS writes are disabled.
- Read-only OS/SystemOS windows use the original APFS/AMFI path. Data is a 1 GiB RAM seed and loses changes on reboot. Virtio is an ABI dependency, not tested 13T hardware. The RAMBlock addon query is synchronized with upstream RamBlock 25c57e0e9b68bf452dd1986914525edc9d2320bc for the shared kernel ABI; missing and invalid handoff ranges are checked on the host. No GPU addon is packaged. Build 48 reached the UI before a read timeout: one busy sample consumed about 1.54 seconds against a 1-second deadline; the subsequent snapshot had DB=0, OCS=0 and a response UPIU. The poller now samples completion once more after expiry. Regression tests reproduce the old false timeout and pass with the fix; Build-49 hardware feedback is recorded below.
- Build 49 was temporarily booted and the user reported no recurring panic during this observation; duration and sustained-load coverage were not supplied. Build 50 merges the five upstream skip-Setup preference groups while mounted. Independent APFS readback confirmed their values, mobile ownership and 0600 modes, and the packed image logical hash passed. seed.json records setup\_skipped=true; the original OS/SystemOS inputs remain read-only.
- The build-50 photo confirms lock-screen entry with the pre-seeded Setup preferences. Data remains volatile; this observation does not qualify persistent writes or long-term UFS stability.
- The shared SMMU planner accepts an explicit mapped extent for the QUP caller. UFS defaults and takeover policy are unchanged. Portable checks cover both build variants and preserve the UFS stream/context while allocating a separate QUP bypass bank.
- Build 54 passed UFS and SMMU regressions with the shared explicit-extent API, then compiled and linked the existing storage driver. No new hardware storage qualification is claimed.

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory.
- Reads: SCSI capacity, GPT and known blocks are correct; OS/SystemOS windows stay within the allocated unixnu partition.
- Root: the configured volume mounts and launchd starts. Persistence: writes survive reboot within the allocated Data region.

### Current limits {#storage-limits}

- Physical writes and persistent Data are unsupported. Never deploy the historical userdata-root.img filename to Android userdata.

### Next action {#storage-next_action}

- Keep the verified skip-Setup seed preparation and observe continued root reads during the touch retest.

### Evidence {#storage-evidence}

- `host`: [Build 54 passed UFS and SMMU regressions with the shared explicit-extent API, then compiled and linked the existing storage driver. No new hardware storage qualification is claimed.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40369222494)
  Command: <code>Actions build 54; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback; fastboot boot</code>. Revision: `fba147283bead8e3e9f7c3ce9edc36f012bb1ec9`.
- `host`: [Build 53 passed storage regressions. Independent APFS readback confirmed five skip-Setup preference groups, migration, UID/GID 501 and 0600 modes. Packed Data logical hash, kernel Data UUID and embedded seed matched; physical writes remain disabled.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Actions build 53; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback</code>. Revision: `c5edbf3617dd5effd63b74f915218539adca1476`.
- `host`: [Build 51 passed UFS regressions; APFS readback confirmed the five skip-Setup preference groups, migration, UID/GID 501 and 0600 modes. Packed Data logical hash, kernel Data UUID and embedded seed matched; no persistent writes were enabled.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Actions build 51; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback</code>. Revision: `9d9726f53038aa5d090dd13502064de9b4c94128`.
- `host`: [Build 50 passed UFS regressions and full kernel compilation. Independent APFS readback confirmed all five skip-Setup preference groups, migration, UID/GID 501 and 0600 modes; packed Data logical hash, kernel UUID and embedded seed matched.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Actions build 50; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback</code>. Revision: `1e98cc4c10c86904d7cafc6cb98dc4a29538628d`.
- `device`: [Sending and Booting returned OKAY. The user reported no repeat panic during the test, while touch, volume/power keys and brightness remained unusable. Test duration was not specified; this does not qualify long-term stability or input.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot -s 3B15BB01BAT00000 boot stage7-run-49/boot.img; user observation</code>. Revision: `be18db0025fbde66ffd0a55302f9c1bc0fe3c122`.
- `host`: [Build 49 passed configuration, UFS regressions, complete kernel link/prelink and matching boot-image assembly/readback. The UFS completion recheck is included; hardware retest remains pending.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>test-format2.py; test-stage6.py; ./unixnu kernel -j 3; ./unixnu payload; ./unixnu bootimg; FAT readback</code>. Revision: `be18db0025fbde66ffd0a55302f9c1bc0fe3c122`.
- `device`: [Build 48 briefly reached the UI. Touch, volume/power keys and brightness did not respond; a UFS read timed out after 297989 reads. The screenshot shows one busy sample, elapsed time beyond the deadline and a later completed DMA snapshot. No partition was flashed.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot -s 3B15BB01BAT00000 boot out/oneplus13t/boot/stage7-run-48/boot.img</code>. Revision: `e6435b2bda6e91431f3bc0c442d1ff9c47be1451`.
- `host`: [Read-only partition bounds, root-window contracts, RAM Data preparation and original storage ABI qualification passed; UFS, Virtio and RAMBlock linked successfully.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40174199304)
  Command: <code>test-stage6.py; test-root-audit.py; test-ram-data.py; ./unixnu kernel -j 3</code>. Revision: `af2ba2975a5f0f6dcedfdcc719a1c646876f5804`.
- `source`: [Current format-2 selection and board policy.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/board.toml)
- `source`: [Historical PKX110 observations through build 39; no claim of migrated-image hardware verification.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)

## Display {#display}

`device-verified`

Components: `NativeMobileDisplay`, `PaganiPanel`.

### Hardware and dependencies {#display-inputs}

- Firmware GOP: 1216x2640, 32 bpp, stride 4864. The active AA594\_P\_7\_A0020 command-mode panel uses DSI0 at 0xae94000 and 12-bit DCS brightness, high byte first \(51 0d bb in its own tables, qcom,mdss-dsi-bl-inverted-dbv, the vendor UEFI\); level 1 to normal max 0xdbb \(hardware max 0xffe for HBM\), initial level 0x599.

### Configuration {#display-configuration}

- Native Legacy CPU framebuffer, sheng-vsync=60 and pagani-panel=1. Board constants are in PaganiPeripherals.h.

### Procedure {#display-procedure}

- Run test-stage7.py and test-peripherals.py against the resolved tree; run build-pagani-peripherals.py --audit-only against the pinned kernelcache, then build the full display archive with XNU compiler records. After a separately authorized temporary boot, verify first brightness completion before testing slider and power transitions.

### Development findings {#display-findings}

- PaganiPanel derives from the genuine original AppleARMBacklight class with qualified 0x370 storage and 169 virtual entries. It sends DCS 0x51/0x28/0x29 through the command FIFO and stops after a transport failure. The controller setup, DSC and panel timing stay as handed off by firmware.
- Corrected 2026-10-31, host only: the driver sent 51 low high, which the panel reads as 0x9905; brightness now goes out high byte first and high speed as the DT says, the first DCS decides whether backlight-control is published \(with a forced retry when the enable-bit read refuses it, as Build 50 saw\), NativeSandboxGrantProcess=backboardd lets CoreBrightness set FadePeriod \(no literal in any profile of the 21H461 kernelcache; sheng int-276 needed the grant with the same ancestry\), and the driver fades itself. boot-arg pagani-panel is now a bit mask \(drivers/PaganiPanel/README.md\); leaving it out, or bit 4, leaves the system without a backlight as before, and bit 6 keeps the black-frame display off without real 0x28/0x29.
- The 60 Hz software presentation timer pauses for logical display-off and resumes with a fresh deadline. Build 48 passed MMIO/timer tests, original and compiled-object ABI checks, full kernel link and prelink. PaganiPanel symbols are present in the downloaded kernel; Build-48 hardware testing reached the UI, but brightness and power-key control did not respond before a UFS timeout panic. Physical display control remains unverified.
- Build-49 feedback still reports unusable brightness and short power-key control. Build 50 retains panel map/start failures, DSI command results and accepted brightness requests on screen, with a count of successful DSI commands. The complete display archive and compiled ABI checks passed; physical control awaits runtime feedback.
- Build 50 shows the lock screen. The user confirmed short power presses switch the screen off/on and a long press opens the shutdown UI. PANEL reports DSI disabled \(e00002d8\); physical brightness remains unqualified. This iteration only changes the placement of diagnostic rows to clear the camera cutout.
- The next diagnostic candidate adds two retained SPI rows after KEYS/TOUCH/PANEL, below the camera. Host framebuffer bounds, overlay gating and panic-protection tests pass; no panel programming changes.
- Build 52 reached input object compilation but the early-console dependency check rejected a compiler-generated bzero from the five-row stack snapshot. The renderer now copies one 80-byte row at a time. ARM64 automatic-initialization reproduction and host display/panic checks pass; build 53 subsequently passed the full production object and final kernel build.
- DMA failures reuse the existing two diagnostic rows; SMMU refusal shows slot/bank and SMR/S2CR. The console uses the same per-row stack copy and retains panic/display boundaries. Local sanitizer checks pass.
- Build 54 passed the actual early-console runtime checks, diagnostic-row/panic regressions and compiled backlight ABI checks. DMA/SMMU diagnostic strings are present in the final kernel; brightness remains deferred.
- The first successful touch read now populates the existing two diagnostic rows even if a later protocol check fails. The number and placement of rows remain unchanged. Host console and panic-freeze checks pass.
- Build 55 passed early-console runtime and diagnostic-row/panic checks plus original/compiled backlight ABI checks. The final kernel contains both first-success SPI formats in the existing rows. Brightness remains deferred.
- Build-55 user-transcribed SPI RX and SPI dma rows confirm that the retained success snapshot is visible alongside TOUCH. This is diagnostic-overlay evidence only; brightness remains deferred.
- The existing two SPI diagnostic rows now retain the delay register or an RPMh failure snapshot. No rows are added; display-boundary and panic-preservation tests pass. Panel brightness work remains deferred.
- Build 56 passed display object/ABI and early-console checks with the new power/timing diagnostics in the existing rows. The downloaded binary contains both PWR formats and the SPI dly field; panel hardware and brightness remain unqualified.
- Build 56 was temporarily booted after image readback. The new SPI delay or PWR diagnostic rows await user observation; this does not establish system-UI entry, brightness or panel behavior.
- On build 56, bottom-up and top-down swipes do not move the lock screen; the power menu opens via the physical key, but its Cancel button does not respond to touch. The static SPI rows intentionally retain the first successful read. Brightness remains deferred.
- The HID edge band uses 48 pixels normalized against the actual unrotated console dimensions. Existing rendering and panic precedence are preserved; hardware coordinate calibration is pending.
- Build 57 compiled the console-derived 48-pixel edge band and passed overlay bounds/panic regressions. Coordinates, edge calibration and UI reception remain untested on hardware.
- The build-57 image passed ADT identity, embedded-payload integrity and peripheral-argument checks, then was accepted for temporary boot. Display state, event coordinates and edge calibration await observation.
- The user reports working touch after build 57. This adds basic interactive feedback to the existing CPU display path; it does not qualify brightness, full-screen coordinate calibration or display timing.
- Build 59 passes production display object/ABI checks and retains CPU framebuffer presentation with the 60 Hz software timer. UI performance and frame presentation under the eight-core candidate remain untested.
- Fastboot accepted the build-59 temporary launch with the existing CPU presentation path. Reaching the system UI and its performance under SMP await user feedback.
- The build-59 user photograph confirms the panic renderer works on secondary affinity 0x200. System UI and sustained presentation under SMP are not qualified.
- Build 60 passes existing production display/ABI checks. The actual panic renderer displays all eight trace addresses without clipping at 1216x2640 with full stage history and fault fields in the host ASan/UBSan check. System UI under SMP remains unqualified.
- The build-60 temporary launch was accepted with the existing CPU presentation path and expanded panic trace. System UI, stability and displayed trace values await user observation.
- Build 62 passes existing display, console and original/compiled ABI checks. This build has not been booted; sustained UI behavior under eight-core scheduling remains unqualified.
- Fastboot accepted the build-62 temporary launch with the existing CPU framebuffer path. System UI behavior and sustained interaction under eight-core scheduling await observation.
- The user confirmed build-62 slot 345, object 0xfffffff9e67f9000, caller 0xfffffff00578c1cc. Original code calls this boolean TimingEnable query after a five-second swap wait timeout. A deterministic test reproduces lost handoff on console contention; the fix waits for the bounded writer and exits immediately on panic. The qualified query reports logical display state. Actual hardware contention was not captured and other timeout causes remain possible; full compilation and runtime validation are pending.
- Build 63 passes the original boolean call-site checks and compiled 358-slot vtable checks. The actual final vtable slot 345 points to isTimingEnabled and the old opaque345 guard is absent. The compiled handoff includes its contention retry. These checks do not establish that the hardware swap timeout is resolved; this build has not been booted.
- The verified build-63 image includes the logical slot-345 query and console-contention handoff retry. Fastboot accepted its temporary launch. Resolution of the prior swap timeout and sustained UI interaction await hardware observation.
- The user confirmed entry into the system after the build-63 display handoff and timing-query fixes. The prior display panic did not prevent this observed startup. This does not isolate contention as its sole cause or establish long-term swap reliability, physical vblank timing or brightness behavior.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- The DSI brightness/blanking command path has not passed hardware testing. Physical refresh measurement, TE/vblank synchronization, high-refresh switching, brightness calibration and full panel suspend/resume remain incomplete. CoreBrightness property access and coexistence with firmware scanout remain unverified.

### Next action {#display-next_action}

- Observe repeated swaps and sustained UI use; separately qualify brightness, physical timing and suspend/resume.

### Evidence {#display-evidence}

- `device`: [The user confirmed entry into the system after the build-63 display handoff and timing-query fixes. The prior display panic did not prevent this observed startup. This does not isolate contention as its sole cause or establish long-term swap reliability, physical vblank timing or brightness behavior.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot boot stage7-run-63/boot.img; user-observed system, touch and CPU/RAM overlay</code>. Revision: `3c39bafed673ce1233f533e5b8193a1436d894a3`.
- `host`: [The verified build-63 image includes the logical slot-345 query and console-contention handoff retry. Fastboot accepted its temporary launch. Resolution of the prior swap timeout and sustained UI interaction await hardware observation.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `3c39bafed673ce1233f533e5b8193a1436d894a3`.
- `host`: [Build 63 passes the original boolean call-site checks and compiled 358-slot vtable checks. The actual final vtable slot 345 points to isTimingEnabled and the old opaque345 guard is absent. The compiled handoff includes its contention retry. These checks do not establish that the hardware swap timeout is resolved; this build has not been booted.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40520726310)
  Command: <code>Actions build 63; download; actual display-vtable, Clutch-policy and paired Data checks</code>. Revision: `3c39bafed673ce1233f533e5b8193a1436d894a3`.
- `host`: [The user confirmed build-62 slot 345, object 0xfffffff9e67f9000, caller 0xfffffff00578c1cc. Original code calls this boolean TimingEnable query after a five-second swap wait timeout. A deterministic test reproduces lost handoff on console contention; the fix waits for the bounded writer and exits immediately on panic. The qualified query reports logical display state. Actual hardware contention was not captured and other timeout causes remain possible; full compilation and runtime validation are pending.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>ASan/UBSan console and display regressions; exact original slot-345 ABI checks</code>. Revision: `14f50fce9778a8bb19ec6b0b7dc199863526c996`.
- `host`: [Fastboot accepted the build-62 temporary launch with the existing CPU framebuffer path. System UI behavior and sustained interaction under eight-core scheduling await observation.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `c87bced3d8fba74f11c9f91ed6494fb741f29f90`.
- `host`: [Build 62 passes existing display, console and original/compiled ABI checks. This build has not been booted; sustained UI behavior under eight-core scheduling remains unqualified.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40505777459)
  Command: <code>Actions build 62; download; source-pin, linked Clutch policy and paired Data verification</code>. Revision: `c87bced3d8fba74f11c9f91ed6494fb741f29f90`.
- `host`: [The build-60 temporary launch was accepted with the existing CPU presentation path and expanded panic trace. System UI, stability and displayed trace values await user observation.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `faa6aa2cbd8d0a005f85cb2ad6749c769df6e586`.
- `host`: [Build 60 passes existing production display/ABI checks. The actual panic renderer displays all eight trace addresses without clipping at 1216x2640 with full stage history and fault fields in the host ASan/UBSan check. System UI under SMP remains unqualified.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40499765573)
  Command: <code>Actions build 60; download; source-pin, panic-format and paired Data verification</code>. Revision: `faa6aa2cbd8d0a005f85cb2ad6749c769df6e586`.
- `device`: [The build-59 user photograph confirms the panic renderer works on secondary affinity 0x200. System UI and sustained presentation under SMP are not qualified.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-59 temporary boot; user panic photograph and matching-kernel symbol lookup</code>. Revision: `859dbce9a793d194f48399633353073df1dc880f`.
- `host`: [Fastboot accepted the build-59 temporary launch with the existing CPU presentation path. Reaching the system UI and its performance under SMP await user feedback.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `859dbce9a793d194f48399633353073df1dc880f`.
- `host`: [Build 59 passes production display object/ABI checks and retains CPU framebuffer presentation with the 60 Hz software timer. UI performance and frame presentation under the eight-core candidate remain untested.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40483050380)
  Command: <code>Actions build 59; download; source-pin and paired Data verification</code>. Revision: `859dbce9a793d194f48399633353073df1dc880f`.
- `device`: [The user reports working touch after build 57. This adds basic interactive feedback to the existing CPU display path; it does not qualify brightness, full-screen coordinate calibration or display timing.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-57 fastboot boot; user confirmed touch is working</code>. Revision: `ad6ed2d5dcb0a12e7d0b24108440b265df33a477`.
- `host`: [The build-57 image passed ADT identity, embedded-payload integrity and peripheral-argument checks, then was accepted for temporary boot. Display state, event coordinates and edge calibration await observation.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT readback; fastboot boot</code>. Revision: `ad6ed2d5dcb0a12e7d0b24108440b265df33a477`.
- `host`: [Build 57 compiled the console-derived 48-pixel edge band and passed overlay bounds/panic regressions. Coordinates, edge calibration and UI reception remain untested on hardware.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40461298553)
  Command: <code>Actions build 57; gh run download; kernel/source-pin and packed/raw Data verification</code>. Revision: `ad6ed2d5dcb0a12e7d0b24108440b265df33a477`.
- `source`: [The HID edge band uses 48 pixels normalized against the actual unrotated console dimensions. Existing rendering and panic precedence are preserved; hardware coordinate calibration is pending.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `device`: [On build 56, bottom-up and top-down swipes do not move the lock screen; the power menu opens via the physical key, but its Cancel button does not respond to touch. The static SPI rows intentionally retain the first successful read. Brightness remains deferred.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-56 temporary boot; user transcribed TOUCH/SPI rows and tested press/release, both edge swipes and power-menu Cancel</code>. Revision: `3a12121d3ef9fdee1636500665c5cbb4baf5b83c`.
- `host`: [Build 56 was temporarily booted after image readback. The new SPI delay or PWR diagnostic rows await user observation; this does not establish system-UI entry, brightness or panel behavior.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT readback; fastboot boot</code>. Revision: `3a12121d3ef9fdee1636500665c5cbb4baf5b83c`.
- `host`: [Build 56 passed display object/ABI and early-console checks with the new power/timing diagnostics in the existing rows. The downloaded binary contains both PWR formats and the SPI dly field; panel hardware and brightness remain unqualified.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40448445357)
  Command: <code>Actions build 56; gh run download; local kernel/source-pin and packed/raw Data verification</code>. Revision: `3a12121d3ef9fdee1636500665c5cbb4baf5b83c`.
- `source`: [The existing two SPI diagnostic rows now retain the delay register or an RPMh failure snapshot. No rows are added; display-boundary and panic-preservation tests pass. Panel brightness work remains deferred.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `device`: [Build-55 user-transcribed SPI RX and SPI dma rows confirm that the retained success snapshot is visible alongside TOUCH. This is diagnostic-overlay evidence only; brightness remains deferred.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-55 temporary boot; user transcribed TOUCH and both SPI rows, then confirmed return code b9</code>. Revision: `664530f8de814569c8255d07b67c7e2f6d6db3bd`.
- `host`: [Build 55 passed early-console runtime and diagnostic-row/panic checks plus original/compiled backlight ABI checks. The final kernel contains both first-success SPI formats in the existing rows. Brightness remains deferred.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40437346840)
  Command: <code>Actions build 55; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback; fastboot boot</code>. Revision: `664530f8de814569c8255d07b67c7e2f6d6db3bd`.
- `host`: [Build 54 passed the actual early-console runtime checks, diagnostic-row/panic regressions and compiled backlight ABI checks. DMA/SMMU diagnostic strings are present in the final kernel; brightness remains deferred.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40369222494)
  Command: <code>Actions build 54; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback; fastboot boot</code>. Revision: `fba147283bead8e3e9f7c3ce9edc36f012bb1ec9`.
- `host`: [Build 53 passed the actual early-console runtime/FP checks after reducing the status snapshot to one 80-byte row. Diagnostic drawing, panic protection, compiled backlight ABI and full link/prelink passed. No new hardware brightness result is claimed.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Actions build 53; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback</code>. Revision: `c5edbf3617dd5effd63b74f915218539adca1476`.
- `host`: [Build 51 passed diagnostic-row drawing and panic-protection tests, original/compiled backlight ABI checks and full kernel link/prelink. The status rows moved below the camera; no new hardware brightness result is claimed.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Actions build 51; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback</code>. Revision: `9d9726f53038aa5d090dd13502064de9b4c94128`.
- `host`: [Build 50 passed display/status drawing regressions, C/C++ compilation, original and compiled backlight ABI checks, final kernel link/prelink and image readback. Physical brightness, blanking and the PANEL row await runtime observation.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Actions build 50; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback</code>. Revision: `1e98cc4c10c86904d7cafc6cb98dc4a29538628d`.
- `device`: [Sending and Booting returned OKAY. The user reported no repeat panic during the test, while touch, volume/power keys and brightness remained unusable. Test duration was not specified; this does not qualify long-term stability or input.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot -s 3B15BB01BAT00000 boot stage7-run-49/boot.img; user observation</code>. Revision: `be18db0025fbde66ffd0a55302f9c1bc0fe3c122`.
- `device`: [Build 48 briefly reached the UI. Touch, volume/power keys and brightness did not respond; a UFS read timed out after 297989 reads. The screenshot shows one busy sample, elapsed time beyond the deadline and a later completed DMA snapshot. No partition was flashed.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot -s 3B15BB01BAT00000 boot out/oneplus13t/boot/stage7-run-48/boot.img</code>. Revision: `e6435b2bda6e91431f3bc0c442d1ff9c47be1451`.
- `host`: [Display timer and DSI transport checks passed. The owned panel object passed the original/compiled ABI audit, entered the display archive and linked into the prelinked kernel; no hardware result claimed.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40183635568)
  Command: <code>test-stage7.py; test-peripherals.py; ./unixnu kernel -j 3</code>. Revision: `e6435b2bda6e91431f3bc0c442d1ff9c47be1451`.
- `source`: [DSI command transport, genuine backlight ancestry, timer PM integration and explicit runtime limits; not a complete-kernel or device result.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/drivers/PaganiPanel/README.md)
- `host`: [Display lifecycle checks and original Legacy ABI qualification passed; the CPU presentation archive compiled and linked. The migrated framebuffer has not been observed on hardware.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40174199304)
  Command: <code>test-stage7.py; ./unixnu kernel -j 3</code>. Revision: `af2ba2975a5f0f6dcedfdcc719a1c646876f5804`.
- `source`: [Current format-2 selection and board policy.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/board.toml)
- `source`: [Historical PKX110 observations through build 39; no claim of migrated-image hardware verification.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)

## Input {#input}

`device-verified`

Components: `PaganiInput`, `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- S3910 HBP on GENI SPI QUP1 S4 at 0xa90000, wrapper 0xac0000, mode 0, maximum 19 MHz. GPIOs 48..51 carry SPI; reset 161 and ATTN 162 are active low. TLMM GPIO windows include the SM8750 0x100000 offset.
- SPMI v7 observer: PON SID 0 peripheral 0x13, bits 7/6 = Power/Volume Up; GPIO SID 1 peripheral 0x8d bit 0 active low = Volume Down.
- Live DTB: apps-smmu at 0x15000000, size 0x100000; QUP wrapper stream 0xa3 for SE DMA. GPI uses a different stream and is not selected.

### Configuration {#input-configuration}

- pagani-touch=1 and pagani-buttons=1 select two original-ABI HID devices. Board wiring and timing are defined in PaganiPeripherals.h.

### Procedure {#input-procedure}

- Run test-peripherals.py --tree &lt;resolved-tree&gt; and the original HID ABI audit; build the full archive. On hardware first check SPI protocol, ID/application status and LBP/configuration acknowledgements, then single contacts, coordinate orientation, simultaneous contacts, releases and physical key holds.

### Development findings {#input-findings}

- The stock HBP driver exposes an LBP fallback through dynamic config 0x11=2. The new transport drains queued raw frames, installs and reads back a custom report format, filters palms and emits explicit releases with stable IDs. TouchComm CRC command suffixes are detected from identification.
- PMIC reads are bounded and keys use 32 ms debounce. Failed key reads release all keys; touch transport failure releases held contacts and disables further touch reads. ATTN is polled at 8 ms, keys at 16 ms. Build 48 passed portable tests, the original 207-slot HID and compiled-object ABI audits, C/C++ compilation, final link and prelink. Input, S3910 and GENI SPI symbols are present in the downloaded kernel; build-48 hardware testing found touch and volume/power keys unresponsive. Initialization status and event routing still need runtime evidence.
- Build-49 touch and keys remained unusable. Build 50 puts a keyboard application before the digitizer as in upstream NativeHidInput 5f3a37c; the physical report IDs and payload sizes remain unchanged. Retained status distinguishes HID resource/class/start failures, SPMI channel/subtype checks, SPI clock/firmware/setup, TouchComm startup and report submission.
- Build 50 confirms power-key short/long actions and increasing key report counts for volume presses. Touch stops at TouchComm start with r=ffffffb9 and n=0; its raw value is obscured by the camera. Compared with OnePlus S3910 and data-a-live S3910P, build 51 sends 0xff during full-duplex reads, supports validated v1/v2 headers, v2 CRC/ACK/RETRY/fragments, a 100 ms reset wait and detailed retained diagnostics. Host tests, full kernel build and image readback passed. The matching image was temporarily booted; the hardware fault is not yet qualified as fixed.
- Build 51 still has no touch response: T0 00 header r=ffffff92 v=0 n=0. The first four-byte full-duplex SPI transfer times out before protocol detection; v=0 is the unset header detail. The next candidate forwards GENI firmware/interface-disable and pre-cancel state/IRQ/TX/RX FIFO snapshots to two visible rows. It changes no transport mode, IRQ routing or wiring. Actual adapter and existing transport regressions pass.
- Build 53 passed full compilation/link/prelink and matching image readback; fastboot accepted the temporary boot. The pre-cancel GENI rows are present in the final kernel. No FIFO/DMA or IRQ-routing change has been made, and usable touch remains unverified.
- Build 53 remains unresponsive: TOUCH T0 00 header r=ffffff92 v=0 n=0; SPI fw=102 if=1 st=41 irq=0; SPI FIFO tx=0 rx=0. Bit 0 of if confirms FIFO disabled; bit 0 of st indicates the active master. The candidate reuses SE DMA with separate 4 KiB TX/RX buffers, explicit cache maintenance and the live-DTB QUP SID 0xa3. It refuses existing translated/shared firmware mappings and displays SMR/S2CR on refusal. DMA-exposed buffers remain allocated until reboot pending reset qualification.
- Build 54 compiled the DMA allocation/cache/SMMU adapter against the original kernel ABI and passed transport/contact/button regressions. The matching image passed local readback and fastboot boot. Whether the QUP stream is available and SE DMA works on the phone remains unverified.
- Build 54 returns success from its first SPI read, then rejects four zero header bytes with -71 before IOHIDDevice::start. No SPI error rows are expected on that path. The candidate captures the first successful read length/head, ATTN before/after, RESET GPIO low bits, DMA length-in readings and GENI status. Later protocol rejection preserves that evidence; no protocol, reset-timing or transport-mode change is made.
- Build 55 passed actual-adapter first-success retention and zero-header rejection tests, protocol/contact/button/PIO/SE DMA regressions, C/C++ compilation and original/compiled HID ABI checks. Both first-read diagnostic formats are present in the final kernel. The matching image passed readback and fastboot boot; raw RX/GPIO/counter values and usable touch remain unverified.
- Build 55 reports TOUCH T0 00 header r=ffffffb9 v=0 n=0; SPI RX n=4 h=00000000 a=0/0 rst=3; SPI dma=1 ti=4 ri=4 st=0. The RX canary is replaced by zeros and both DMA length-in readings are 4, but no valid sensor header or UI touch is obtained. ATTN is low before/after; RESET input and output latch are high. Stock Android explicitly enables ldob4 at 1.8 V and ldob16 at 3.1 V; this port still adopts retained rails, whose XNU state is unknown.
- The Android baseline uses the OnePlus HBP driver on the local 6.6.118 kernel. Retained GPI logs show ff TX, a5 23 ca 05 RX, CS delay 50 and inter-word delay 0. Idle RESET/ATTN are high and SPI is runtime suspended; live sampling captured no gesture or active interval. The current port omits an explicit SE\_SPI\_DELAY\_COUNTERS write, but its inherited value and XNU rail state remain unknown, so timing is a candidate cause rather than a confirmed diagnosis.
- A synchronized Android gesture capture contains 40 complete press/release cycles over 18.793234 seconds, 726 frames and 51 overlapping valid SPI RX records. Following the hummer S3910 power diagnosis, the candidate validates the 13T command DB resources, requests 1800/3100 mV, waits 200 ms, and sets checked CS/word delays to 50/0 before reset. First-read diagnostics include dly; power failures preserve resource, RSC, TCS and acknowledgement state. Host regressions pass; SE DMA and protocol validation are unchanged, and XNU touch remains unverified.
- Build 56 compiled and linked the explicit 1800/3100 mV touch requests, 200 ms power wait and checked SPI delays of 50/0. The downloaded kernel contains the new diagnostics and matches all source pins and its RAM Data UUID. No XNU hardware test was performed; valid S3910 traffic and UI touch remain unverified.
- The matching build-56 image was sent with fastboot boot after the user connected the device. Sending/Booting returned OKAY; touch response and the TOUCH, SPI RX/dly or PWR diagnostic values await hardware feedback.
- Build 56 shows TOUCH HID report r=0 with count increasing \(observed 430\); v is nonzero while pressed and returns to zero on release. Valid protocol and parsed contact activity now reach the kernel HID API, while UI swipes and an ordinary Cancel tap fail. Current code does not observe event-driver attachment or digitizer dispatch; keyboard-first identity, downstream matching, coordinates and release delivery require investigation.
- Following the input guide, the candidate separates touchscreen Usage 13/4 from buttons, installs a Pagani S3910 SPI-only IOHIDEventDriver personality, and requires actual driver/ABI/usage/collection binding before sending. A per-instance qualified dispatch wrapper preserves edge-origin 0x800 through release and observes event counts and X/Y. Descriptor, personality, contact/edge lifecycle, bounds and existing transport/power tests pass. Ordinary taps and system gestures remain unverified.
- Build 57 compiled and linked the standalone touch descriptor, product-scoped event-driver matching, qualified per-instance dispatch and edge-origin lifecycle. The downloaded kernel contains binding/event/X/Y diagnostics and matches the pinned sources. No hardware boot was performed; binding, coordinates, ordinary taps and system gestures remain unqualified.
- The user-authorized build-57 temporary boot returned Sending/Booting OKAY. Lock-screen state, ordinary taps, swipes and the TOUCH/HID/XY rows are requested; event binding and UI delivery remain unqualified.
- The user confirmed that touch is working after the build-57 temporary boot. This is hardware evidence of basic touch response beyond build-56 accepted HID reports. No HID/XY readings or separate multi-touch, coordinate-calibration, edge-gesture, sleep/wake or long-duration results were supplied.
- After confirmed basic touch in build 57, the candidate removes pagani-peripheral-status=1 from default boot arguments. Touch transport, HID binding and coordinate handling are unchanged.
- Build 59 preserves the build-57 touch implementation and passes transport, HID and original/compiled ABI regressions. Its default boot policy disables touch diagnostics and enables CPU/RAM rows. Touch under the new SMP configuration has not been tested on hardware.
- The build-59 temporary launch was accepted with unchanged touch implementation and touch diagnostic rows disabled. Touch behavior under SMP awaits feedback; build 57 remains the confirmed basic-touch baseline.
- Build 59 stopped with a scheduler ticket-lock panic while the last recorded stage was IOHIDEventDriver matching. That stage does not identify the locking caller. Touch under SMP is unqualified; build 57 remains the basic-touch baseline.
- Build 60 passes existing touch/HID regressions and production ABI checks without changing the touch implementation. Build 57 remains the basic-touch hardware baseline; touch under SMP remains unqualified.
- The build-60 image preserves the build-57 touch implementation and disables touch diagnostic rows. Fastboot accepted temporary launch; touch under SMP remains unqualified.
- Build 62 passes existing touch/HID contracts and original/compiled ABI checks without changing the touch implementation. Build 57 remains the confirmed basic-touch baseline; touch under SMP awaits hardware testing.
- The build-62 temporary launch was accepted with unchanged touch implementation and touch diagnostic rows disabled. Touch under SMP awaits observation; build 57 remains the confirmed basic-touch baseline.
- The build-63 temporary launch was accepted with unchanged touch implementation and touch diagnostic rows disabled. Touch under SMP awaits observation; build 57 remains the confirmed basic-touch baseline.
- The user confirmed normal touch after the build-63 eight-core temporary boot. Basic UI touch now has device evidence under SMP, in addition to build 57. Detailed multi-touch, coordinate calibration, edge gestures, sleep/wake and long-term stability still require focused validation.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- GENI firmware is retained. Basic touch response is user-confirmed; physical rail voltage has not been measured. No GIC IRQ path, GPI DMA, v1 command fragmentation, firmware recovery or system-sleep wake. Existing translated QUP mappings are refused. The exposed 8 KiB DMA buffer and any timed-out TCS remain reserved until reboot pending reset qualification. Multi-touch, full-screen coordinate calibration, system edge gestures and long-term stability remain unqualified.

### Next action {#input-next_action}

- Test multi-touch, full-screen coordinates, edge gestures and sleep/wake on the eight-core baseline.

### Evidence {#input-evidence}

- `device`: [The user confirmed system UI and normal basic touch with the resource-only GPU candidate. The DTS changes were committed after this test; multi-touch, edge gestures and sleep/wake were not tested.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot boot out/oneplus13t/boot/stage7-gpu-resources/boot.img; user observed UI and touch</code>. Revision: `830e21446dd45a1b8c0c7b350221ce60e87c2379`.
- `device`: [The user confirmed normal touch after the build-63 eight-core temporary boot. Basic UI touch now has device evidence under SMP, in addition to build 57. Detailed multi-touch, coordinate calibration, edge gestures, sleep/wake and long-term stability still require focused validation.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot boot stage7-run-63/boot.img; user-observed system, touch and CPU/RAM overlay</code>. Revision: `3c39bafed673ce1233f533e5b8193a1436d894a3`.
- `host`: [The build-63 temporary launch was accepted with unchanged touch implementation and touch diagnostic rows disabled. Touch under SMP awaits observation; build 57 remains the confirmed basic-touch baseline.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `3c39bafed673ce1233f533e5b8193a1436d894a3`.
- `host`: [The build-62 temporary launch was accepted with unchanged touch implementation and touch diagnostic rows disabled. Touch under SMP awaits observation; build 57 remains the confirmed basic-touch baseline.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `c87bced3d8fba74f11c9f91ed6494fb741f29f90`.
- `host`: [Build 62 passes existing touch/HID contracts and original/compiled ABI checks without changing the touch implementation. Build 57 remains the confirmed basic-touch baseline; touch under SMP awaits hardware testing.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40505777459)
  Command: <code>Actions build 62; download; source-pin, linked Clutch policy and paired Data verification</code>. Revision: `c87bced3d8fba74f11c9f91ed6494fb741f29f90`.
- `host`: [The build-60 image preserves the build-57 touch implementation and disables touch diagnostic rows. Fastboot accepted temporary launch; touch under SMP remains unqualified.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `faa6aa2cbd8d0a005f85cb2ad6749c769df6e586`.
- `host`: [Build 60 passes existing touch/HID regressions and production ABI checks without changing the touch implementation. Build 57 remains the basic-touch hardware baseline; touch under SMP remains unqualified.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40499765573)
  Command: <code>Actions build 60; download; source-pin, panic-format and paired Data verification</code>. Revision: `faa6aa2cbd8d0a005f85cb2ad6749c769df6e586`.
- `device`: [Build 59 stopped with a scheduler ticket-lock panic while the last recorded stage was IOHIDEventDriver matching. That stage does not identify the locking caller. Touch under SMP is unqualified; build 57 remains the basic-touch baseline.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-59 temporary boot; user panic photograph and matching-kernel symbol lookup</code>. Revision: `859dbce9a793d194f48399633353073df1dc880f`.
- `host`: [The build-59 temporary launch was accepted with unchanged touch implementation and touch diagnostic rows disabled. Touch behavior under SMP awaits feedback; build 57 remains the confirmed basic-touch baseline.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `859dbce9a793d194f48399633353073df1dc880f`.
- `host`: [Build 59 preserves the build-57 touch implementation and passes transport, HID and original/compiled ABI regressions. Its default boot policy disables touch diagnostics and enables CPU/RAM rows. Touch under the new SMP configuration has not been tested on hardware.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40483050380)
  Command: <code>Actions build 59; download; source-pin and paired Data verification</code>. Revision: `859dbce9a793d194f48399633353073df1dc880f`.
- `source`: [After confirmed basic touch in build 57, the candidate removes pagani-peripheral-status=1 from default boot arguments. Touch transport, HID binding and coordinate handling are unchanged.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `device`: [The user confirmed that touch is working after the build-57 temporary boot. This is hardware evidence of basic touch response beyond build-56 accepted HID reports. No HID/XY readings or separate multi-touch, coordinate-calibration, edge-gesture, sleep/wake or long-duration results were supplied.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-57 fastboot boot; user confirmed touch is working</code>. Revision: `ad6ed2d5dcb0a12e7d0b24108440b265df33a477`.
- `host`: [The user-authorized build-57 temporary boot returned Sending/Booting OKAY. Lock-screen state, ordinary taps, swipes and the TOUCH/HID/XY rows are requested; event binding and UI delivery remain unqualified.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT readback; fastboot boot</code>. Revision: `ad6ed2d5dcb0a12e7d0b24108440b265df33a477`.
- `host`: [Build 57 compiled and linked the standalone touch descriptor, product-scoped event-driver matching, qualified per-instance dispatch and edge-origin lifecycle. The downloaded kernel contains binding/event/X/Y diagnostics and matches the pinned sources. No hardware boot was performed; binding, coordinates, ordinary taps and system gestures remain unqualified.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40461298553)
  Command: <code>Actions build 57; gh run download; kernel/source-pin and packed/raw Data verification</code>. Revision: `ad6ed2d5dcb0a12e7d0b24108440b265df33a477`.
- `source`: [Following the input guide, the candidate separates touchscreen Usage 13/4 from buttons, installs a Pagani S3910 SPI-only IOHIDEventDriver personality, and requires actual driver/ABI/usage/collection binding before sending. A per-instance qualified dispatch wrapper preserves edge-origin 0x800 through release and observes event counts and X/Y. Descriptor, personality, contact/edge lifecycle, bounds and existing transport/power tests pass. Ordinary taps and system gestures remain unverified.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `device`: [Build 56 shows TOUCH HID report r=0 with count increasing \(observed 430\); v is nonzero while pressed and returns to zero on release. Valid protocol and parsed contact activity now reach the kernel HID API, while UI swipes and an ordinary Cancel tap fail. Current code does not observe event-driver attachment or digitizer dispatch; keyboard-first identity, downstream matching, coordinates and release delivery require investigation.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-56 temporary boot; user transcribed TOUCH/SPI rows and tested press/release, both edge swipes and power-menu Cancel</code>. Revision: `3a12121d3ef9fdee1636500665c5cbb4baf5b83c`.
- `host`: [The matching build-56 image was sent with fastboot boot after the user connected the device. Sending/Booting returned OKAY; touch response and the TOUCH, SPI RX/dly or PWR diagnostic values await hardware feedback.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT readback; fastboot boot</code>. Revision: `3a12121d3ef9fdee1636500665c5cbb4baf5b83c`.
- `host`: [Build 56 compiled and linked the explicit 1800/3100 mV touch requests, 200 ms power wait and checked SPI delays of 50/0. The downloaded kernel contains the new diagnostics and matches all source pins and its RAM Data UUID. No XNU hardware test was performed; valid S3910 traffic and UI touch remain unverified.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40448445357)
  Command: <code>Actions build 56; gh run download; local kernel/source-pin and packed/raw Data verification</code>. Revision: `3a12121d3ef9fdee1636500665c5cbb4baf5b83c`.
- `source`: [A synchronized Android gesture capture contains 40 complete press/release cycles over 18.793234 seconds, 726 frames and 51 overlapping valid SPI RX records. Following the hummer S3910 power diagnosis, the candidate validates the 13T command DB resources, requests 1800/3100 mV, waits 200 ms, and sets checked CS/word delays to 50/0 before reset. First-read diagnostics include dly; power failures preserve resource, RSC, TCS and acknowledgement state. Host regressions pass; SE DMA and protocol validation are unchanged, and XNU touch remains unverified.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `device`: [The Android baseline uses the OnePlus HBP driver on the local 6.6.118 kernel. Retained GPI logs show ff TX, a5 23 ca 05 RX, CS delay 50 and inter-word delay 0. Idle RESET/ATTN are high and SPI is runtime suspended; live sampling captured no gesture or active interval. The current port omits an explicit SE\_SPI\_DELAY\_COUNTERS write, but its inherited value and XNU rail state remain unknown, so timing is a candidate cause rather than a confirmed diagnosis.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Read-only ADB root capture of Android regulator, GPIO, clock and existing SPI IPC logs; compare OnePlus touch and GENI source</code>. Revision: `bdeec6693f1b8488a3286446f0b93c13c02d6785`.
- `device`: [Build 55 reports TOUCH T0 00 header r=ffffffb9 v=0 n=0; SPI RX n=4 h=00000000 a=0/0 rst=3; SPI dma=1 ti=4 ri=4 st=0. The RX canary is replaced by zeros and both DMA length-in readings are 4, but no valid sensor header or UI touch is obtained. ATTN is low before/after; RESET input and output latch are high. Stock Android explicitly enables ldob4 at 1.8 V and ldob16 at 3.1 V; this port still adopts retained rails, whose XNU state is unknown.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-55 temporary boot; user transcribed TOUCH and both SPI rows, then confirmed return code b9</code>. Revision: `664530f8de814569c8255d07b67c7e2f6d6db3bd`.
- `host`: [Build 55 passed actual-adapter first-success retention and zero-header rejection tests, protocol/contact/button/PIO/SE DMA regressions, C/C++ compilation and original/compiled HID ABI checks. Both first-read diagnostic formats are present in the final kernel. The matching image passed readback and fastboot boot; raw RX/GPIO/counter values and usable touch remain unverified.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40437346840)
  Command: <code>Actions build 55; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback; fastboot boot</code>. Revision: `664530f8de814569c8255d07b67c7e2f6d6db3bd`.
- `device`: [TOUCH T0 00 header r=ffffffb9 v=0 n=0. SPI returned success but the protocol parser rejected a zero header; touch setup stopped before HID start. No SPI error rows appeared. Valid sensor data and UI touch remain unverified.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-54 temporary boot; user transcribed TOUCH row and absent SPI rows</code>. Revision: `fba147283bead8e3e9f7c3ce9edc36f012bb1ec9`.
- `host`: [Build 54 compiled the DMA allocation/cache/SMMU adapter against the original kernel ABI and passed transport/contact/button regressions. The matching image passed local readback and fastboot boot. Whether the QUP stream is available and SE DMA works on the phone remains unverified.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40369222494)
  Command: <code>Actions build 54; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback; fastboot boot</code>. Revision: `fba147283bead8e3e9f7c3ce9edc36f012bb1ec9`.
- `device`: [First four-byte SPI read still times out. fw=102 if=1 st=41 irq=0; FIFO tx=0 rx=0. FIFO interface disabled is observed; successful DMA and touch are not established.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-53 temporary boot; user transcribed TOUCH and SPI rows</code>. Revision: `c5edbf3617dd5effd63b74f915218539adca1476`.
- `host`: [Build 53 passed actual SPI callback/snapshot and protocol/contact/button regressions, C/C++ compilation and original/compiled HID ABI checks. The final image contains both SPI status formats and was temporarily booted; hardware register values are pending.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Actions build 53; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback</code>. Revision: `c5edbf3617dd5effd63b74f915218539adca1476`.
- `device`: [Touch remains unresponsive. TOUCH T0 00 header r=ffffff92 v=0 n=0 locates the timeout in the first SPI transfer, before protocol identification. No GENI register snapshot was visible in build 51.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-51 temporary boot; user transcribed TOUCH status</code>. Revision: `9d9726f53038aa5d090dd13502064de9b4c94128`.
- `host`: [Build 51 passed actual SPI read callback tests, v1/v2 protocol and contact/button/SPMI/GENI regressions, C/C++ compilation and original/compiled HID ABI checks. The matching image was temporarily booted; touch behavior and protocol status await observation.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Actions build 51; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback</code>. Revision: `9d9726f53038aa5d090dd13502064de9b4c94128`.
- `device`: [Lock screen after skipping Setup; short power presses switch the screen off/on, long press opens shutdown UI. Volume presses advance the key-report counter. Touch has no response: TouchComm start r=ffffffb9, n=0, raw value hidden by camera.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-50 temporary boot; photo and user observation</code>. Revision: `1e98cc4c10c86904d7cafc6cb98dc4a29538628d`.
- `host`: [Build 50 passed actual HID descriptor parsing, TouchComm/contact/button/SPMI/GENI tests, C/C++ compilation and original/compiled HID ABI checks. The matching image was temporarily booted; touch/key response and KEYS/TOUCH rows await observation.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Actions build 50; ./unixnu payload; ./unixnu bootimg; APFS/FAT readback</code>. Revision: `1e98cc4c10c86904d7cafc6cb98dc4a29538628d`.
- `device`: [Sending and Booting returned OKAY. The user reported no repeat panic during the test, while touch, volume/power keys and brightness remained unusable. Test duration was not specified; this does not qualify long-term stability or input.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot -s 3B15BB01BAT00000 boot stage7-run-49/boot.img; user observation</code>. Revision: `be18db0025fbde66ffd0a55302f9c1bc0fe3c122`.
- `device`: [Build 48 briefly reached the UI. Touch, volume/power keys and brightness did not respond; a UFS read timed out after 297989 reads. The screenshot shows one busy sample, elapsed time beyond the deadline and a later completed DMA snapshot. No partition was flashed.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot -s 3B15BB01BAT00000 boot out/oneplus13t/boot/stage7-run-48/boot.img</code>. Revision: `e6435b2bda6e91431f3bc0c442d1ff9c47be1451`.
- `host`: [TouchComm, contact lifecycle, key debounce/failure, SPMI and GENI tests passed. The HID object passed ABI checks and the S3910/GENI sources compiled as C; all three objects linked into the prelinked kernel. Hardware input remains untested.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40183635568)
  Command: <code>test-peripherals.py; test-stage7.py; ./unixnu kernel -j 3</code>. Revision: `e6435b2bda6e91431f3bc0c442d1ff9c47be1451`.
- `source`: [Physical HID adapters, bounded TouchComm/SPMI paths, contact and key lifecycle tests; no hardware result claimed.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/drivers/PaganiInput/README.md)

## GPU {#gpu}

`device-verified`

Components: `Adreno830`, `AdrenoMetal`, `AdrenoPM4`, `ArmSmmu4K`, `Adreno740`, `AdrenoFirmware`, `Sm8550Platform`.

### Hardware and dependencies {#gpu-inputs}

- PKX110 Android runtime DTB 运行中设备树.dtb \(1427077 bytes, SHA-256 13b8b74a8dba343b96fd34910858f66501ce7ab4eb9ce2eec1787f55fc2ffe60, pinned in scripts/data/sm8750-gpu-inputs.json\). It is not the author's capture d00767f2 in proprietary-files.txt. Its GPU values the UniXNU DTS does not carry \(six qcom,gpu-pwrlevel-bins, the DDR/CNOC bus tables, the GMU frequency table, apps DRV-2, AOSS QMP, IPCC and TSENS windows, the SCM wait-queue interrupt, ACTLR, UBWC, the SoC ids\) are normalised into scripts/data/sm8750-gpu-inputs.json runtime\_dt with their SHA-256 52899bfa…6cd1; windows, interrupts, SIDs \(0 user, 1 LPAC, 5 GMU\), the SMMU interrupts \(global SPI 674, 25 context banks\), the qfprom speed-bin cell \(0x138, 9 bits\) and the LLCC windows now come from soc:dts/sm8750.dtsi and dts/oneplus13t.dts and are checked against the runtime DTB.
- GPU firmware from the PKX110 vendor backup, local only in .cache/firmware/pkx110-gpu: gen80000\_gmu.bin 88896 bytes 1ad8175e…63a5, gen80000\_sqe.fw 111892 bytes 9c8f009b…6b5, gen80000\_aqe.fw 25340 bytes f04cb97e…ed20, gen80000\_zap.mbn 12088 bytes 1aa7af12…3c43 \(full pins in scripts/data/sm8750-gpu-inputs.json\).
- Measured on PKX110: SMEM 0x81D00000 is readable only in the global partition \[0x1000,0x9E000\) and the partition table \[0x1FF000,0x200000\); SoC id 618; the gpucc-sm8750 power-up, SCM GPU\_INIT\_REGS and apps DRV-2 votes worked; the GPU SMMU global space is hypervisor-emulated \(S2CR boot value 0x03000018, only ACTLR 0x303 sticks, CB registers random at boot\).
- Adreno 830/SM8750 needs the Gen8 backend: catalog Adreno740 stays scoped to A740/SM8550; the source driver is the local Adreno830 component \(Adreno830 docs/ARCHITECTURE.md, docs/IMPLEMENTATION\_PLAN.md\).

### Configuration {#gpu-configuration}

- board.toml selects Adreno830 \(with AdrenoPM4, ArmSmmu4K, Sm8750Platform\) and AdrenoMetal; \[kernel\] archives add component:Adreno830 and build-pagani-gpu.py; CONFIG\_XNU\_NATIVE\_ADRENO=y force-loads build/adreno830/libAdreno830.a through CONFIG\_XNU\_NATIVE\_ADRENO\_ARCHIVE; \[kernel.prelink\] roots add com.apple.iokit.IOGPUFamily \(S9 loads it for the staged AGXAccelerator\).
- \[payload\] \(M7-M9\): size\_mib 192 for the Data seed with the plugin and Turnip; kernel\_args drop pagani-platform-status=1 and add pagani-gpu=1, sheng-gpu-addon=1, sheng-gpu-metal-opens=0 and sheng-fb-gpu=1. Per-milestone arguments \(pagani-gpu-stop=N, pagani-gpu-status=2, pagani-gpu-perf=7, the M11 experiments\) go on the payload command line with --kernel-arg, never into board.toml; --kernel-arg pagani-gpu=0 gives the CPU-composited image of before.
- dts/oneplus13t.dts adds the cmd-db, SMEM and GPU microcode reserved regions and enables the GPU, GMU, GPUCC, GPU SMMU, qfprom and LLCC nodes as generator inputs only; none carries unixnu,adt-name, so the ADT and arm-io are unchanged. soc:dts/sm8750.dtsi carries the GPU/GMU iommus, the SMMU interrupts, the qfprom speed-bin cell and the LLCC windows \(disabled by default\).
- Development sources: the ignored local.toml points sm8750 to ../UniXNU-sm8750-common, Adreno830 to ../Adreno830 and drivers/kits to the UniXNU-Pagani-Drivers fast-display work tree \(Stage7Probe and BootProgress GPU hooks\).

### Procedure {#gpu-procedure}

- C1: in Adreno830, python3 tests/run-host-tests.py --unixnu ../UniXNU --firmware ../UniXNU-Pagani\_SM8750-gpu/.cache/firmware/pkx110-gpu.
- C2: python3 scripts/prepare-pagani-gpu-inputs.py --check \(DTS plus the recorded runtime DT values; add --live-dtb &lt;runtime DTB&gt; to re-extract them, --record to pin a new capture\); python3 scripts/test-gpu-inputs.py \[--live-dtb &lt;runtime DTB&gt;\].
- C3: from UniXNU, defconfig oneplus13t\_defconfig -D ../UniXNU-Pagani\_SM8750-gpu --out out-gpu \(append the Data seed's CONFIG\_XNU\_OWNER\_DATA\_VOLUME\_UUID\), then kernel with --local-module driver:Adreno830=../Adreno830; check libAdreno830.a and kernel.macho with llvm-nm.
- C4: payload and bootimg with --kernel &lt;out-gpu kernel.macho&gt; and the milestone's --kernel-arg values \(pagani-gpu-stop=N pagani-gpu-status=2 while bringing the stages up\); temporary boot only after the user approves it.

### Development findings {#gpu-findings}

- The UniXNU catalog resolves AdrenoMetal's dependencies to Adreno740, AdrenoFirmware and Sm8550Platform; this board builds Adreno830, Sm8750Platform and the gen80000 firmware in their place.
- The stock DTB names the GPU Adreno830v2 but advertises qcom,adreno-gpu-gen8-0-1; the two strings are preserved as observed, without inferring a different GPU revision.
- The disabled DTS nodes record four GPU windows, two GMU windows, GPUCC and the separate GPU SMMU. No clock, power, firmware, SMMU or command operation is activated.
- The SpringBoard/input and eight-core candidates continue to use CPU framebuffer copies. Their hardware observations do not establish GPU/Metal acceleration.
- M0 \(build integration\): Adreno830 builds as a UniXNU kernel component \(32 objects: the generation-independent NativeAdreno core, Adreno830Start/Status, Sm8750GpuPower, AdrenoPM4, ArmSmmu4K and the staged AGXAccelerator\); build-pagani-gpu.py appends the strong pagani\_gpu\_start and the four gen80000 images after checking their pins. The kernel links and prelinks; kernel.macho defines \_adreno830\_start, \_adreno830\_status, \_pagani\_gpu\_start \(the board's strong definition, called from native\_legacy\_display\_late\_probe after PE\_parse\_boot\_argn\("pagani-gpu"\)==1\) and carries the four images page aligned in \_\_DATA\_CONST with their pinned sizes and SHA-256.
- The overlay rows are drawn by BootProgress on text rows 10-13 when they change. Until NativeLegacyDisplay skips boot\_progress\_gpu\_band\(\), the first system frame overwrites them.
- Source \(2026-10-29\): adreno830\_start runs S0..S10 of ARCHITECTURE 3.4 against the Gen8 modules \(cmd-db, SMEM socinfo, speed-bin fuse and level table in S0; host votes and Sm8750GpuPowerOn in S1; GPU\_INIT\_REGS, CN0 and DDR in S2; the SMMU survey, bank resets, BO pool and the CB2/CB0 contexts with LPAC in S3; CX timer and firmware memory in S4; the GMU cold boot with up to three attempts, HFI, OOB and GX check in S5; CP, ZAP, self-test, publication and DCVS in S6-S10\). Host doubles cover every stage, every injected module failure and the pagani-gpu-stop points; no stage has run on the phone yet.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- Pipelines still compile on first use inside the render server commit \(about 1 s once per boot\); single-buffer copy can tear; first runs after each boot are slower until the shader cache is harvested.

### Next action {#gpu-next_action}

- Harvest the pipeline cache on hardware, confirm the surface maintenance rule \(no stale tiles\), then measure the 8 GiB window and the compressor.

### Evidence {#gpu-evidence}

- `device`: [2026-10-30 to 11-01, PKX110: the Adreno830 driver runs the iPadOS 17.7.11 desktop through Metal \(metal2vulkan, Turnip\); system apps, widgets and Control Center render, the user reports it near native. Run 20261101-110201: 16 GiB aperture, IOVA past 4 GiB, no GPU fault. Booted from the working tree just before this revision.](https://github.com/Shad0w23333/Adreno830/blob/1a1321056ffc5428ae925f4680093718b46ca7c2/docs/PROGRESS.md)
  Command: <code>python3 tools/gpu-test-loop/gpu-loop.py --image &lt;stage image&gt; --serial &lt;device&gt; --android-timeout 1200 --yes (UniXNU-OnePlus13T)</code>. Revision: `870457ebc0a5eb79cd4b0511c57c71b5489183f7`.
- `device`: [The resource-only candidate reached the system UI with normal basic touch. Its GPU nodes remain disabled and were omitted from ADT, so this test provides no GPU power-up or rendering evidence. The DTS changes were committed after this test.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot boot out/oneplus13t/boot/stage7-gpu-resources/boot.img; user observed UI and touch</code>. Revision: `830e21446dd45a1b8c0c7b350221ce60e87c2379`.
- `source`: [The recorded Android runtime DTB hash identifies the source for the disabled GPU/GMU/GPUCC/SMMU resource nodes and board chip ID.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/proprietary-files.txt)
- `source`: [Related SM8750 stock firmware list supplies candidate Gen8 filenames; PKX110 firmware is not pinned.](https://github.com/jjpprrrr/android_device_oneplus_sm8750-common/blob/l23.2/proprietary-files.txt)
- `source`: [Pins of the four gen80000 images and the PKX110 runtime DTB used by build-pagani-gpu.py, prepare-pagani-gpu-inputs.py and test-gpu-inputs.py; the firmware itself stays in the ignored .cache.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/scripts/data/sm8750-gpu-inputs.json)
- `source`: [Generated from dts/oneplus13t.dts with soc:dts/sm8750.dtsi \(windows, interrupts, SIDs, SMMU interrupts, speed-bin cell, LLCC windows\) and the recorded runtime DT values \(42 inputs: 14 windows, the optional AOSS, IPCC, TSENS and 6 LLCC windows, 10 interrupts, 3 SIDs, chip and SoC id, fuse, six power-level bins with speed-bin/SKU match data and initial levels, the 11-level common table, bus and GMU tables, ACTLR, UBWC\); --live-dtb checks every value against the pinned runtime DTB.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/package/PaganiGpuInputs.h)
- `source`: [Board glue of the A830 driver: fills every Adreno830Board input from PaganiGpuInputs.h \(windows, interrupts, streams, the six level bins, common count, bus and GMU tables, LLCC windows\) and the embedded images, parses pagani-gpu-\* through Adreno830ParseKnobs and runs adreno830\_start \(optionally on a kernel thread\).](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/package/PaganiGpuBoard.cpp)

## Network {#network}

`implemented`

Components: `PaganiWifi`, `PaganiBt`.

### Hardware and dependencies {#network-inputs}

- Wi-Fi: peach \(17cb:110e\) on PCIe0, firmware read in place from modem\_a; Bluetooth: peach BT on QUP2 SE6 UART, firmware read in place from bluetooth\_a.

### Configuration {#network-configuration}

- pagani-wifi=1..6 \(6 runs the Ath12kWifi stack and the network service\); pagani-bt=N \(40 stand-in, 48 real controller to bluetoothd\). Both absent: nothing runs.

### Procedure {#network-procedure}

- Wi-Fi rounds A, B, C, D with tools/gpu-test-loop/wifi-rounds.py of UniXNU-OnePlus13T; Bluetooth rounds in drivers/PaganiBt/README.md.

### Development findings {#network-findings}

- Rails touch S7I, which also feeds UFS vccq: both drivers only raise it, never switch it off, and hold the UFS log writer around first accesses.
- wifid already runs on this system without a wlan node; the settings page path was checked against 21H461 statically.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### Current limits {#network-limits}

- Off by default; no boot argument for it has run on PKX110 yet, so every result is host-only.

### Next action {#network-next_action}

- Run Wi-Fi rounds A and B, then the stack rounds with a test network; Bluetooth with the stand-in first.

### Evidence {#network-evidence}

- `host`: [Host model of bring-up, MHI, firmware, RDDM and the apple80211 service passes; 72 mutants caught.](https://github.com/Shad0w23333/UniXNU-Pagani-Drivers/tree/3d570b7653bf9831def8fe49b339b42990508d83/drivers/PaganiWifi)
  Command: <code>python3 drivers/PaganiWifi/Test/check-pagani-wifi-host.py</code>. Revision: `3d570b7653bf9831def8fe49b339b42990508d83`.
- `host`: [Host checks pass; the firmware download replays the Android hsuart trace for the bytes the trace kept; 217 mutants caught.](https://github.com/Shad0w23333/UniXNU-Pagani-Drivers/tree/3d570b7653bf9831def8fe49b339b42990508d83/drivers/PaganiBt)
  Command: <code>python3 drivers/PaganiBt/Test/check-pagani-bt-host.py</code>. Revision: `3d570b7653bf9831def8fe49b339b42990508d83`.

## Audio {#audio}

`implemented`

Components: `PaganiAdsp`, `PaganiAudio`, `PaganiSpeaker`, `PaganiHaptics`.

### Hardware and dependencies {#audio-inputs}

- ADSP from modem\_a through PAS, SMP2P, GLINK and QRTR; two TFA9873 amplifiers; the PMIH010x haptics; the PaganiAudio HAL plug-in in the Data seed.

### Configuration {#audio-configuration}

- pagani-adsp=1, pagani-speaker=1, pagani-audio=1, pagani-haptics=1, pagani-audio-srzl=7 \(VirtualAudio haptics settings for J120\).

### Procedure {#audio-procedure}

- ADSP rounds with tools/gpu-test-loop/adsp-rounds.py of UniXNU-OnePlus13T; drivers/PaganiAudio/scripts/sound-verdict.py reads a run.

### Development findings {#audio-findings}

- On hardware the volume bar works but routing never initialised: VirtualAudio throws Invalid Product Type for J120 under the haptics node; pagani-audio-srzl bit 1 supplies the settings \(host-tested only\).

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- The ADSP has never been started on PKX110; nothing has played yet.

### Next action {#audio-next_action}

- Run the audio route round, then the ADSP rounds A1-B2, then the tone rounds with someone listening.

### Evidence {#audio-evidence}

- `host`: [Host model of the ADSP bring-up passes.](https://github.com/Shad0w23333/UniXNU-Pagani-Drivers/tree/3d570b7653bf9831def8fe49b339b42990508d83/drivers/PaganiAdsp)
  Command: <code>python3 -B drivers/PaganiAdsp/Test/check-pagani-adsp-host.py</code>. Revision: `3d570b7653bf9831def8fe49b339b42990508d83`.
- `host`: [Plug-in and VirtualAudio settings checks pass against the 21H461 binary.](https://github.com/Shad0w23333/UniXNU-Pagani-Drivers/tree/3d570b7653bf9831def8fe49b339b42990508d83/drivers/PaganiAudio)
  Command: <code>python3 -B drivers/PaganiAudio/scripts/check-pagani-audio-host.py</code>. Revision: `3d570b7653bf9831def8fe49b339b42990508d83`.

## Power {#power}

`host-verified`

Components: `ShengPlatformPower`, `PaganiBattery`.

### Hardware and dependencies {#power-inputs}

- The component preserves the original Apple PMGR ABI and restricted boot-time operations.

### Configuration {#power-configuration}

- XNU\_SHENG\_PMGR=y; sheng-pmgr=2; sleep-disabled=1.

### Procedure {#power-procedure}

- Build the compatibility PMGR archive against the exact kernelcache; observe boot transitions before changing any firmware-owned vote.

### Development findings {#power-findings}

- The existing PMGR compatibility behavior is unchanged. PaganiInput adds QUP1 S4 clock votes and GPIO reset while retaining firmware regulator state. PaganiPanel requests display blanking without turning off rails or replacing full suspend/resume.
- Battery, charging, suspend and frequency scaling remain unverified.
- The new touch-only RPMh path validates command DB bounds, unique VRM resources and captured board addresses before any rail write. It uses only an idle ACTIVE TCS, verifies register readback and all three voltage/mode/enable acknowledgements, and preserves unrelated TCSes and IRQ bits. Timeout retains the armed slot with its IRQ masked. Shared rail votes remain enabled on cleanup. This establishes a tested host implementation, not measured rail voltage or XNU hardware success.
- Build 56 passed production compilation/linking and host fault regressions for the checked touch-only RPMh path. The kernel is downloaded, but no RPMh acknowledgement or physical rail state has yet been observed under XNU.
- The user-authorized build-56 temporary boot was accepted by fastboot. RPMh acknowledgement values and effective touch rail state under XNU remain unobserved; no power-management completion claim is made.
- Reaching build-56 HID report submission implies that the checked RPMh requests and protocol initialization completed along the current control flow. This is not a physical rail-voltage measurement and does not isolate the contributions of the power and SPI-timing changes.
- The HID candidate preserves the build-56 checked RPMh requests, 200 ms power wait and SPI timing. No new power-management behavior or physical voltage claim is introduced.
- Build 57 retains the checked build-56 touch power and SPI timing. Host power fault regressions and production compilation pass; this round adds no hardware power observation.
- The build-57 image was temporarily booted with the retained build-56 touch power sequence. New hardware power or runtime acknowledgement values have not been observed.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- Battery, charging, sleep and full regulator/clock control are unsupported.

### Next action {#power-next_action}

- Record any power failure values from this boot; distinguish successful request flow from measured physical voltage.

### Evidence {#power-evidence}

- `host`: [The build-57 image was temporarily booted with the retained build-56 touch power sequence. New hardware power or runtime acknowledgement values have not been observed.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT readback; fastboot boot</code>. Revision: `ad6ed2d5dcb0a12e7d0b24108440b265df33a477`.
- `host`: [Build 57 retains the checked build-56 touch power and SPI timing. Host power fault regressions and production compilation pass; this round adds no hardware power observation.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40461298553)
  Command: <code>Actions build 57; gh run download; kernel/source-pin and packed/raw Data verification</code>. Revision: `ad6ed2d5dcb0a12e7d0b24108440b265df33a477`.
- `source`: [The HID candidate preserves the build-56 checked RPMh requests, 200 ms power wait and SPI timing. No new power-management behavior or physical voltage claim is introduced.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `device`: [Reaching build-56 HID report submission implies that the checked RPMh requests and protocol initialization completed along the current control flow. This is not a physical rail-voltage measurement and does not isolate the contributions of the power and SPI-timing changes.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-56 temporary boot; user transcribed TOUCH/SPI rows and tested press/release, both edge swipes and power-menu Cancel</code>. Revision: `3a12121d3ef9fdee1636500665c5cbb4baf5b83c`.
- `host`: [The user-authorized build-56 temporary boot was accepted by fastboot. RPMh acknowledgement values and effective touch rail state under XNU remain unobserved; no power-management completion claim is made.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT readback; fastboot boot</code>. Revision: `3a12121d3ef9fdee1636500665c5cbb4baf5b83c`.
- `host`: [Build 56 passed production compilation/linking and host fault regressions for the checked touch-only RPMh path. The kernel is downloaded, but no RPMh acknowledgement or physical rail state has yet been observed under XNU.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40448445357)
  Command: <code>Actions build 56; gh run download; local kernel/source-pin and packed/raw Data verification</code>. Revision: `3a12121d3ef9fdee1636500665c5cbb4baf5b83c`.
- `source`: [The new touch-only RPMh path validates command DB bounds, unique VRM resources and captured board addresses before any rail write. It uses only an idle ACTIVE TCS, verifies register readback and all three voltage/mode/enable acknowledgements, and preserves unrelated TCSes and IRQ bits. Timeout retains the armed slot with its IRQ masked. Shared rail votes remain enabled on cleanup. This establishes a tested host implementation, not measured rail voltage or XNU hardware success.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `host`: [The PMGR builder qualified the pinned original imports/provider dispatch and linked its archive. Physical power transitions, battery and frequency control remain unverified.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40174199304)
  Command: <code>./unixnu kernel -j 3</code>. Revision: `af2ba2975a5f0f6dcedfdcc719a1c646876f5804`.
- `source`: [Current format-2 selection and board policy.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/board.toml)
- `source`: [Historical PKX110 observations through build 39; no claim of migrated-image hardware verification.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)

## Image assembly {#packaging}

`device-verified`

Components: `NativePrelink`.

### Hardware and dependencies {#packaging-inputs}

- Kernel ABI and IPSW stay at 21H461. NativePrelink stays pinned in the community bundle; the OS series selects its matching patches.

### Configuration {#packaging-configuration}

- kernel.prelink roots preserve the previously qualified subset; payload.adt.root\_match\_volume\_uuid=04769D26-2CA0-4825-B443-E2E5F88300F2.

### Procedure {#packaging-procedure}

- Run ipsw fetch, kernel, build package, firmware, payload, bootimg in order; inspect payload.json and the ADT in FAT.

### Development findings {#packaging-findings}

- Kernel ABI and IPSW stay at 21H461. NativePrelink stays pinned in the community bundle; the OS series selects its matching patches.
- Four byte-qualified userspace fixups now come from the shared OS profile and common validated-page implementation. Board root UUID and PackedRAMDisk/TrustCache placeholders are preserved.
- Android boot v4 packages gzip\(BootShim+3 MiB FD+160 MiB FAT\) followed by all stock DTBs; Android ramdisk remains empty.
- The build-48 kernel and matching trust/Data inputs are assembled at out/oneplus13t/boot/stage7-run-48/boot.img: 87945216 bytes, SHA-256 ed302c539495dcae18e21fefe0a424d4f09f2b5f480741dbd5b5f6f7ab44a9fe. The existing firmware was reused after confirming its source inputs and FD hash were unchanged. Image unpacking and FAT readback passed. The later temporary boot reached the UI, with nonfunctional peripheral controls and a subsequent UFS read-timeout panic; see STAGE6.md.
- Build 49 boot.img remains 87945216 bytes with SHA-256 5bceb7c3cac31cafde66d8b349c0fec547684aa16e7266645af544a7ae20564f. Its temporary boot succeeded and the user reported no repeat panic in this test. The next image must pair its new kernel, trust cache and pre-edited skip-Setup Data from one cloud build; the next image does not exist yet.
- Build-57 boot.img is 87957504 bytes, SHA-256 33ad1883076f25b944ccde4fd89776e28c9576589eb0cc6fb8e6df10aeee8b55, at out/oneplus13t/boot/stage7-run-57/boot.img. Android v4, empty ramdisk, unchanged UEFI and actual FAT kernel/trust/Data/ADT passed readback. Fastboot accepted the user-requested temporary boot without flashing; earlier images are retained.
- Build-59 kernel/kernel.macho is downloaded at out/oneplus13t/actions/run-59/ with 127803392 bytes and SHA-256 2f501babd1daf3a60700588d21b1ff90394d471fd82751158c726ebaf1033400. Its paired RAM Data UUID is 2B2FB879-4530-4537-8CBD-50692F3F0CA0. Source pins, packed/raw Data integrity and UUID embedding pass; no build-59 boot image has been assembled or booted.
- Build-59 boot.img is 87957504 bytes with SHA-256 a58808d933c713e5a32c068f36791d09d2917d2216c7b788250a5a8bafcca349 at out/oneplus13t/boot/stage7-run-59/boot.img. Android v4, unchanged UEFI, actual FAT inputs, eight-affinity ADT and boot arguments passed readback. Fastboot accepted the temporary launch in 2.680s without flashing a partition.
- The verified build-59 image was temporarily loaded successfully, then panicked in the kernel. The next image must use the diagnostic kernel and its matching trust/Data inputs; previous images are retained.
- Build-60 kernel/kernel.macho is downloaded at out/oneplus13t/actions/run-60/ with 127803392 bytes and SHA-256 422074400f8eff7b9be51dfec3e895a207f304deb678ba527dcaf23da2eeea35. Its paired RAM Data UUID is E81D6D67-C2F6-4CAC-9FF9-100EDFF76900. Source pins, selected diagnostic patch, actual panic strings, packed/raw Data integrity and UUID embedding pass; no build-60 boot image was assembled or booted.
- Build-60 boot.img is 87957504 bytes with SHA-256 fddce67146aca4ce607975264689f3cac014f712f7409c00d5f4de923315b4bf at out/oneplus13t/boot/stage7-run-60/boot.img. Android v4, unchanged UEFI, FAT inputs, eight-affinity ADT and same-build kernel/trust/Data checks pass. Fastboot Sending/Booting returned OKAY in 2.659s without flashing.
- Build-62 kernel/kernel.macho is downloaded at out/oneplus13t/actions/run-62/ with 127803392 bytes and SHA-256 671d5cc0c9b60b594b481914d3a5874d88e78ebac906834e78577618cfe6629e. Paired RAM Data UUID is 9E72E6D9-AC74-428E-A275-E8A25FD3264C. Source pins, actual Clutch policy, panic strings, packed/raw Data integrity and UUID embedding pass. No build-62 boot image was assembled or booted.
- Build-62 boot.img is 87957504 bytes with SHA-256 d15c0f5fca06ad13047e653aeaa778b1d3b5c6610448113143d5aa6ab7f1bd2b at out/oneplus13t/boot/stage7-run-62/boot.img. Android v4, unchanged UEFI, actual FAT inputs, eight-affinity ADT and boot arguments passed readback. Fastboot accepted the temporary launch in 2.671s without flashing a partition.
- The verified build-62 temporary boot subsequently panicked at display slot 345. No replacement image has been assembled or booted; its kernel, trust cache and RAM Data remain the current local packaging inputs, and earlier images are retained.
- Build-63 kernel/kernel.macho is downloaded at out/oneplus13t/actions/run-63/ with 127803392 bytes and SHA-256 076c87c95bf3a1496722f4bddf7538b4be336cc80908e4ef3a15eeb4b0f64540. Paired RAM Data UUID is 1726EAC0-2168-4118-AFD6-19E12FE306E7. Source pins, actual display vtable, Clutch policy, packed/raw Data integrity and UUID embedding pass. No build-63 boot image was assembled or booted.
- Build-63 boot.img is 87957504 bytes with SHA-256 af6090c46e4b56a5d83d201273a2bb67466bd13457c44921a3d9e56cd7b41149 at out/oneplus13t/boot/stage7-run-63/boot.img. Android v4, unchanged UEFI, actual FAT inputs, eight-affinity ADT and boot arguments passed readback. Fastboot accepted temporary launch in 2.791s without flashing a partition.
- The user-confirmed build-63 system startup used boot.img SHA-256 af6090c46e4b56a5d83d201273a2bb67466bd13457c44921a3d9e56cd7b41149, 87957504 bytes, with the recorded same-build kernel/trust/Data and unchanged UEFI. The temporary boot route is device-observed; no partition was flashed.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- Build 63 and the resource-only GPU candidate are device-observed through temporary boot. This does not qualify partition flashing, persistence or later images.

### Next action {#packaging-next_action}

- Retain the verified build-63 image and its matching inputs as the baseline for later independently checked images.

### Evidence {#packaging-evidence}

- `device`: [The resource-only image is 87957504 bytes, SHA-256 34b8738bf6ad044df6045039971936644d32690fa354c524478aed51719e0a22. Fastboot Sending and Booting returned OKAY in 2.656s without partition flash; the user confirmed system UI and normal touch. The DTS additions were committed after this test.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot boot out/oneplus13t/boot/stage7-gpu-resources/boot.img; user observed UI and touch</code>. Revision: `830e21446dd45a1b8c0c7b350221ce60e87c2379`.
- `device`: [The user-confirmed build-63 system startup used boot.img SHA-256 af6090c46e4b56a5d83d201273a2bb67466bd13457c44921a3d9e56cd7b41149, 87957504 bytes, with the recorded same-build kernel/trust/Data and unchanged UEFI. The temporary boot route is device-observed; no partition was flashed.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot boot stage7-run-63/boot.img; user-observed system, touch and CPU/RAM overlay</code>. Revision: `3c39bafed673ce1233f533e5b8193a1436d894a3`.
- `host`: [Build-63 boot.img is 87957504 bytes with SHA-256 af6090c46e4b56a5d83d201273a2bb67466bd13457c44921a3d9e56cd7b41149 at out/oneplus13t/boot/stage7-run-63/boot.img. Android v4, unchanged UEFI, actual FAT inputs, eight-affinity ADT and boot arguments passed readback. Fastboot accepted temporary launch in 2.791s without flashing a partition.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `3c39bafed673ce1233f533e5b8193a1436d894a3`.
- `host`: [Build-63 kernel/kernel.macho is downloaded at out/oneplus13t/actions/run-63/ with 127803392 bytes and SHA-256 076c87c95bf3a1496722f4bddf7538b4be336cc80908e4ef3a15eeb4b0f64540. Paired RAM Data UUID is 1726EAC0-2168-4118-AFD6-19E12FE306E7. Source pins, actual display vtable, Clutch policy, packed/raw Data integrity and UUID embedding pass. No build-63 boot image was assembled or booted.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40520726310)
  Command: <code>Actions build 63; download; actual display-vtable, Clutch-policy and paired Data checks</code>. Revision: `3c39bafed673ce1233f533e5b8193a1436d894a3`.
- `source`: [The verified build-62 temporary boot subsequently panicked at display slot 345. No replacement image has been assembled or booted; its kernel, trust cache and RAM Data remain the current local packaging inputs, and earlier images are retained.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `host`: [Build-62 boot.img is 87957504 bytes with SHA-256 d15c0f5fca06ad13047e653aeaa778b1d3b5c6610448113143d5aa6ab7f1bd2b at out/oneplus13t/boot/stage7-run-62/boot.img. Android v4, unchanged UEFI, actual FAT inputs, eight-affinity ADT and boot arguments passed readback. Fastboot accepted the temporary launch in 2.671s without flashing a partition.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `c87bced3d8fba74f11c9f91ed6494fb741f29f90`.
- `host`: [Build-62 kernel/kernel.macho is downloaded at out/oneplus13t/actions/run-62/ with 127803392 bytes and SHA-256 671d5cc0c9b60b594b481914d3a5874d88e78ebac906834e78577618cfe6629e. Paired RAM Data UUID is 9E72E6D9-AC74-428E-A275-E8A25FD3264C. Source pins, actual Clutch policy, panic strings, packed/raw Data integrity and UUID embedding pass. No build-62 boot image was assembled or booted.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40505777459)
  Command: <code>Actions build 62; download; source-pin, linked Clutch policy and paired Data verification</code>. Revision: `c87bced3d8fba74f11c9f91ed6494fb741f29f90`.
- `host`: [Build-60 boot.img is 87957504 bytes with SHA-256 fddce67146aca4ce607975264689f3cac014f712f7409c00d5f4de923315b4bf at out/oneplus13t/boot/stage7-run-60/boot.img. Android v4, unchanged UEFI, FAT inputs, eight-affinity ADT and same-build kernel/trust/Data checks pass. Fastboot Sending/Booting returned OKAY in 2.659s without flashing.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `faa6aa2cbd8d0a005f85cb2ad6749c769df6e586`.
- `host`: [Build-60 kernel/kernel.macho is downloaded at out/oneplus13t/actions/run-60/ with 127803392 bytes and SHA-256 422074400f8eff7b9be51dfec3e895a207f304deb678ba527dcaf23da2eeea35. Its paired RAM Data UUID is E81D6D67-C2F6-4CAC-9FF9-100EDFF76900. Source pins, selected diagnostic patch, actual panic strings, packed/raw Data integrity and UUID embedding pass; no build-60 boot image was assembled or booted.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40499765573)
  Command: <code>Actions build 60; download; source-pin, panic-format and paired Data verification</code>. Revision: `faa6aa2cbd8d0a005f85cb2ad6749c769df6e586`.
- `device`: [The verified build-59 image was temporarily loaded successfully, then panicked in the kernel. The next image must use the diagnostic kernel and its matching trust/Data inputs; previous images are retained.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-59 temporary boot; user panic photograph and matching-kernel symbol lookup</code>. Revision: `859dbce9a793d194f48399633353073df1dc880f`.
- `host`: [Build-59 boot.img is 87957504 bytes with SHA-256 a58808d933c713e5a32c068f36791d09d2917d2216c7b788250a5a8bafcca349 at out/oneplus13t/boot/stage7-run-59/boot.img. Android v4, unchanged UEFI, actual FAT inputs, eight-affinity ADT and boot arguments passed readback. Fastboot accepted the temporary launch in 2.680s without flashing a partition.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `859dbce9a793d194f48399633353073df1dc880f`.
- `host`: [Build-59 kernel/kernel.macho is downloaded at out/oneplus13t/actions/run-59/ with 127803392 bytes and SHA-256 2f501babd1daf3a60700588d21b1ff90394d471fd82751158c726ebaf1033400. Its paired RAM Data UUID is 2B2FB879-4530-4537-8CBD-50692F3F0CA0. Source pins, packed/raw Data integrity and UUID embedding pass; no build-59 boot image has been assembled or booted.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40483050380)
  Command: <code>Actions build 59; download; source-pin and paired Data verification</code>. Revision: `859dbce9a793d194f48399633353073df1dc880f`.
- `host`: [Build-57 boot.img is 87957504 bytes, SHA-256 33ad1883076f25b944ccde4fd89776e28c9576589eb0cc6fb8e6df10aeee8b55, at out/oneplus13t/boot/stage7-run-57/boot.img. Android v4, empty ramdisk, unchanged UEFI and actual FAT kernel/trust/Data/ADT passed readback. Fastboot accepted the user-requested temporary boot without flashing; earlier images are retained.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT readback; fastboot boot</code>. Revision: `ad6ed2d5dcb0a12e7d0b24108440b265df33a477`.
- `device`: [Sending and Booting returned OKAY. The user reported no repeat panic during the test, while touch, volume/power keys and brightness remained unusable. Test duration was not specified; this does not qualify long-term stability or input.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot -s 3B15BB01BAT00000 boot stage7-run-49/boot.img; user observation</code>. Revision: `be18db0025fbde66ffd0a55302f9c1bc0fe3c122`.
- `host`: [Build 49 passed configuration, UFS regressions, complete kernel link/prelink and matching boot-image assembly/readback. The UFS completion recheck is included; hardware retest remains pending.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>test-format2.py; test-stage6.py; ./unixnu kernel -j 3; ./unixnu payload; ./unixnu bootimg; FAT readback</code>. Revision: `be18db0025fbde66ffd0a55302f9c1bc0fe3c122`.
- `device`: [Build 48 briefly reached the UI. Touch, volume/power keys and brightness did not respond; a UFS read timed out after 297989 reads. The screenshot shows one busy sample, elapsed time beyond the deadline and a later completed DMA snapshot. No partition was flashed.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot -s 3B15BB01BAT00000 boot out/oneplus13t/boot/stage7-run-48/boot.img</code>. Revision: `e6435b2bda6e91431f3bc0c442d1ff9c47be1451`.
- `host`: [The build-48 boot image passed Android v4, embedded payload and stock-DTB round-trip checks. FAT readback matched the cloud kernel, trust cache and Data seed; all three pagani peripheral arguments and the 4 GiB DarwinBoot, root UUID and PackedRAMDisk/TrustCache handoff properties passed. Hardware remains untested.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/README.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; mcopy FAT readback and input hash checks</code>. Revision: `fcab49e2ea2f9ddfaa08ee6e8109ba7ed67029ac`.
- `host`: [Kernel/prelink, 160 MiB FAT payload and 87928832-byte Android v4 boot image succeeded. Extracted ADT and payload kernel hashes match the reports; no GPU addon is supplied.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/MIGRATION.md)
  Command: <code>./unixnu kernel -j 3; ./unixnu build package; ./unixnu firmware; ./unixnu payload; ./unixnu bootimg</code>. Revision: `af2ba2975a5f0f6dcedfdcc719a1c646876f5804`.
- `source`: [Current format-2 selection and board policy.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/board.toml)
- `source`: [Historical PKX110 observations through build 39; no claim of migrated-image hardware verification.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)

## Diagnostics {#diagnostics}

`device-verified`

Components: `BootProgress`, `Stage7Probe`.

### Hardware and dependencies {#diagnostics-inputs}

- Early framebuffer, root checkpoints and panic rendering remain enabled. Source-only diagnostics are separate from the prelinked userspace kernel.

### Configuration {#diagnostics-configuration}

- XNU\_BOOT\_PROGRESS=y; XNU\_EARLY\_BOOT\_PROGRESS=y; optional native-root-audit triggers the binding report.

### Procedure {#diagnostics-procedure}

- Run the panic/ADT/boot container checks; preserve old run artifacts; capture the last completed checkpoint in a future explicitly authorized temporary boot.

### Development findings {#diagnostics-findings}

- Early framebuffer, root checkpoints and panic rendering remain enabled. Source-only diagnostics are separate from the prelinked userspace kernel.
- Build 39 reached the iPadOS UI; see STAGE6.md. The complete driver archive plan passes on macOS. The early boot-logo builder now reads the IPSW from the format-2 output root and compiles successfully. A host regression checks that the final link selects the RAMBlock object beside the configured archive; the final kernel/prelink and local firmware, payload and boot-image assembly have now passed; build 48 subsequently reached the UI and captured the UFS timeout panic. Its screenshot distinguishes the earlier busy sample from the later completed DMA snapshot; see STAGE6.md.
- Build-49 feedback reports no repeat panic while input and brightness remain unusable. pagani-peripheral-status=1 keeps KEYS/TOUCH/PANEL stages, hexadecimal result/sample and decimal successful report/command counts visible after display handoff. The same three rows refresh once per second and after frame copies; host tests cover opt-in behavior, bounds, preserved UI pixels and panic precedence.
- Power failures retain PWR address/hardware/slot and status/command snapshots in the existing two diagnostic rows. Successful first-read diagnostics add the actual SPI delay register. Host tests verify formatting, retained first-read evidence and frozen panic output; kernel compilation passed in build 56, while hardware readings remain pending.
- Build-56 kernel size is 127799296 bytes and SHA-256 is 42500cf7b10de6ef3f51c1114de5f31f7652c1697e4844d53d40d77bf0848121. Local checks passed for source pins, actual PWR/dly strings, packed/raw RAM Data integrity and matching UUID E9CAF07B-447E-4020-AF28-0E4B3A0B1296. Hardware readings await a separately authorized boot.
- Build-56 boot.img is 87953408 bytes, SHA-256 66aebc977d9558905f25851b8753e06556bb64f29df25a8d5feab3e970e3b5fd. Android header, embedded UEFI/FAT, matching kernel/trust/Data and ADT arguments passed readback. Fastboot Sending/Booting returned OKAY in 2.683s, without flashing; runtime diagnostics await observation.
- Build-56 readings are SPI RX n=4 h=001c10a5 a=0/0 rst=3 and SPI dma=1 ti=4 ri=4 st=0 dly=c800. These are fixed first-read snapshots. TOUCH v is the contact-ID mask and n counts accepted handleReport calls, not UI events. Add downstream binding/dispatch and X/Y observation in the next candidate.
- After valid touch parsing, two existing rows show HID binding bits, usage, dispatch/digitizer counts, edge starts, input/event X/Y and event mask. Protocol/SPI failure snapshots and panic freeze remain intact. Full binding is 0x1f; accepted reports and dispatched events remain separate from UI delivery.
- Build-57 kernel is 127803392 bytes with SHA-256 42dd53a4341d47ac5da894ae4ad1df02f7f5e5b5d7de5ee3b58ed07f0b744a87. Source pins, actual HID/XY/wait/bind strings, packed/raw Data integrity and UUID ADDC2464-BA09-47F6-B71E-EA117F2C0F73 passed local checks. Hardware readings await a separate boot instruction.
- Build-57 image readback verified the matching kernel and Data UUID ADDC2464-BA09-47F6-B71E-EA117F2C0F73. Fastboot Sending/Booting returned OKAY in 2.706s. The image directory contains fastboot-boot.log; TOUCH/HID/XY or SPI/PWR readings await user observation.
- Build-57 user feedback confirms working touch, but the HID binding/event counters and XY rows have not been transcribed. Preserve the verified image as the basic-touch baseline; detailed counters and gesture behavior remain unmeasured.
- Normal console writers use a nonblocking cross-CPU lock after VM setup; contended observations are skipped and a first-writer panic owner prevents another CPU from replacing its message. The opted-in platform overlay reports processor\_count, processor\_avail\_count, timer/IPI bitmaps and RAM/free/available MiB in two rows. Touch status is disabled by default.
- Build 59 compiles the SMP console, passes first-panic ownership and contention tests, and contains the CPU registered/online, timer/IPI and RAM status formats. The actual runtime values have not yet been observed.
- The build-59 image enables the two CPU/RAM status rows and disables touch status rows. The user has been asked to transcribe registered/online CPU counts, timer/IPI masks and RAM MiB after the accepted temporary launch; no runtime values are recorded yet.
- The build-59 panic identifies pset0+0x100 on secondary affinity 0x200 but lacks a call trace. The device patch preserves the ownership assertion and appends compact IDs, ticket state and an eight-frame XNU backtrace. The host regression covers 0-8 frames, zero-filled unused entries, formatting and unchanged lock state; full compilation and hardware trace capture are pending.
- Build 60 contains the CPU/compact-ID/ticket and BT 0-7 formats in the actual linked kernel. The real diagnostic function passes 0-8-frame and unchanged-lock checks, and the actual renderer keeps all eight addresses visible. Hardware capture and the panic root cause remain pending.
- The matching build-60 image was temporarily launched. If the lock panic repeats, capture cpu/ctid/owner/tickets and all BT 0-7 addresses for symbolication against this exact kernel. No new device trace has been recorded yet.
- The build-60 photo provides all eight return addresses. Its own symbols and call instructions locate thread\_select after Clutch steal on the thread termination path; current and owner compact IDs both equal f1d34. This identifies the recursive pset0 lock mechanism. The ownership assertion and bounded backtrace remain enabled for the correction.
- Build 62 retains the ticket ownership assertion, logical CPU/compact thread IDs, raw ticket state and eight bounded return addresses. Existing source and console tests pass, and the actual kernel contains the expected formats. Hardware verification of the scheduler correction remains pending.
- The build-62 image retains the CPU/RAM status rows and bounded ticket-lock trace while disabling touch status rows. Runtime CPU counts, timer/IPI masks or a new panic trace await user feedback after the accepted temporary launch.
- Normal SMP diagnostics retain try-lock behavior. Display ownership handoff now retries contention and aborts on panic ownership; the actual-code regression fails before the fix and passes after it with ASan/UBSan. Panic remains independent of a stopped console-lock owner. The slot-345 method is qualified against exact original instructions and its timeout format.
- Build 63 passes actual-code console contention and panic regressions with ASan/UBSan, including handoff success after the other writer releases and immediate failure when a panic owner exists. The normal log try-lock and first-panic retention remain unchanged. Hardware contention was not captured in the build-62 photograph.
- The build-63 image retains CPU/RAM status rows and the bounded ticket-lock trace while disabling touch status rows. Actual CPU counts, timer/IPI masks or a new panic trace await user feedback after the accepted temporary launch.
- The user read CPU reg=8 online=8 T=ff I=ff and RAM MiB=4096 free=24 avail=2368 from the build-63 overlay. The masks show historical nonzero per-core timer/IPI counts, not rate or cross-core stress coverage. The memory counters are dynamic snapshots.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- CPU masks record historical coverage and may include self-IPIs; RAM counters are snapshots. These readings alone do not establish rates or stress-test reliability.

### Next action {#diagnostics-next_action}

- Keep snapshot values separate from rates; obtain timed per-core measurements or a matching panic trace when investigating later failures.

### Evidence {#diagnostics-evidence}

- `device`: [The user read CPU reg=8 online=8 T=ff I=ff and RAM MiB=4096 free=24 avail=2368 from the build-63 overlay. The masks show historical nonzero per-core timer/IPI counts, not rate or cross-core stress coverage. The memory counters are dynamic snapshots.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot boot stage7-run-63/boot.img; user-observed system, touch and CPU/RAM overlay</code>. Revision: `3c39bafed673ce1233f533e5b8193a1436d894a3`.
- `host`: [The build-63 image retains CPU/RAM status rows and the bounded ticket-lock trace while disabling touch status rows. Actual CPU counts, timer/IPI masks or a new panic trace await user feedback after the accepted temporary launch.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `3c39bafed673ce1233f533e5b8193a1436d894a3`.
- `host`: [Build 63 passes actual-code console contention and panic regressions with ASan/UBSan, including handoff success after the other writer releases and immediate failure when a panic owner exists. The normal log try-lock and first-panic retention remain unchanged. Hardware contention was not captured in the build-62 photograph.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40520726310)
  Command: <code>Actions build 63; download; actual display-vtable, Clutch-policy and paired Data checks</code>. Revision: `3c39bafed673ce1233f533e5b8193a1436d894a3`.
- `host`: [Normal SMP diagnostics retain try-lock behavior. Display ownership handoff now retries contention and aborts on panic ownership; the actual-code regression fails before the fix and passes after it with ASan/UBSan. Panic remains independent of a stopped console-lock owner. The slot-345 method is qualified against exact original instructions and its timeout format.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>ASan/UBSan console and display regressions; exact original slot-345 ABI checks</code>. Revision: `14f50fce9778a8bb19ec6b0b7dc199863526c996`.
- `host`: [The build-62 image retains the CPU/RAM status rows and bounded ticket-lock trace while disabling touch status rows. Runtime CPU counts, timer/IPI masks or a new panic trace await user feedback after the accepted temporary launch.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `c87bced3d8fba74f11c9f91ed6494fb741f29f90`.
- `host`: [Build 62 retains the ticket ownership assertion, logical CPU/compact thread IDs, raw ticket state and eight bounded return addresses. Existing source and console tests pass, and the actual kernel contains the expected formats. Hardware verification of the scheduler correction remains pending.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40505777459)
  Command: <code>Actions build 62; download; source-pin, linked Clutch policy and paired Data verification</code>. Revision: `c87bced3d8fba74f11c9f91ed6494fb741f29f90`.
- `device`: [The build-60 photo provides all eight return addresses. Its own symbols and call instructions locate thread\_select after Clutch steal on the thread termination path; current and owner compact IDs both equal f1d34. This identifies the recursive pset0 lock mechanism. The ownership assertion and bounded backtrace remain enabled for the correction.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-60 panic photo; matching kernel llvm-nm and llvm-objdump; selected scheduler source comparison</code>. Revision: `faa6aa2cbd8d0a005f85cb2ad6749c769df6e586`.
- `host`: [The matching build-60 image was temporarily launched. If the lock panic repeats, capture cpu/ctid/owner/tickets and all BT 0-7 addresses for symbolication against this exact kernel. No new device trace has been recorded yet.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `faa6aa2cbd8d0a005f85cb2ad6749c769df6e586`.
- `host`: [Build 60 contains the CPU/compact-ID/ticket and BT 0-7 formats in the actual linked kernel. The real diagnostic function passes 0-8-frame and unchanged-lock checks, and the actual renderer keeps all eight addresses visible. Hardware capture and the panic root cause remain pending.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40499765573)
  Command: <code>Actions build 60; download; source-pin, panic-format and paired Data verification</code>. Revision: `faa6aa2cbd8d0a005f85cb2ad6749c769df6e586`.
- `source`: [The build-59 panic identifies pset0+0x100 on secondary affinity 0x200 but lacks a call trace. The device patch preserves the ownership assertion and appends compact IDs, ticket state and an eight-frame XNU backtrace. The host regression covers 0-8 frames, zero-filled unused entries, formatting and unchanged lock state; full compilation and hardware trace capture are pending.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `host`: [The build-59 image enables the two CPU/RAM status rows and disables touch status rows. The user has been asked to transcribe registered/online CPU counts, timer/IPI masks and RAM MiB after the accepted temporary launch; no runtime values are recorded yet.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT/ADT readback; fastboot boot</code>. Revision: `859dbce9a793d194f48399633353073df1dc880f`.
- `host`: [Build 59 compiles the SMP console, passes first-panic ownership and contention tests, and contains the CPU registered/online, timer/IPI and RAM status formats. The actual runtime values have not yet been observed.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40483050380)
  Command: <code>Actions build 59; download; source-pin and paired Data verification</code>. Revision: `859dbce9a793d194f48399633353073df1dc880f`.
- `source`: [Normal console writers use a nonblocking cross-CPU lock after VM setup; contended observations are skipped and a first-writer panic owner prevents another CPU from replacing its message. The opted-in platform overlay reports processor\_count, processor\_avail\_count, timer/IPI bitmaps and RAM/free/available MiB in two rows. Touch status is disabled by default.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `device`: [Build-57 user feedback confirms working touch, but the HID binding/event counters and XY rows have not been transcribed. Preserve the verified image as the basic-touch baseline; detailed counters and gesture behavior remain unmeasured.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-57 fastboot boot; user confirmed touch is working</code>. Revision: `ad6ed2d5dcb0a12e7d0b24108440b265df33a477`.
- `host`: [Build-57 image readback verified the matching kernel and Data UUID ADDC2464-BA09-47F6-B71E-EA117F2C0F73. Fastboot Sending/Booting returned OKAY in 2.706s. The image directory contains fastboot-boot.log; TOUCH/HID/XY or SPI/PWR readings await user observation.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT readback; fastboot boot</code>. Revision: `ad6ed2d5dcb0a12e7d0b24108440b265df33a477`.
- `host`: [Build-57 kernel is 127803392 bytes with SHA-256 42dd53a4341d47ac5da894ae4ad1df02f7f5e5b5d7de5ee3b58ed07f0b744a87. Source pins, actual HID/XY/wait/bind strings, packed/raw Data integrity and UUID ADDC2464-BA09-47F6-B71E-EA117F2C0F73 passed local checks. Hardware readings await a separate boot instruction.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40461298553)
  Command: <code>Actions build 57; gh run download; kernel/source-pin and packed/raw Data verification</code>. Revision: `ad6ed2d5dcb0a12e7d0b24108440b265df33a477`.
- `source`: [After valid touch parsing, two existing rows show HID binding bits, usage, dispatch/digitizer counts, edge starts, input/event X/Y and event mask. Protocol/SPI failure snapshots and panic freeze remain intact. Full binding is 0x1f; accepted reports and dispatched events remain separate from UI delivery.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `device`: [Build-56 readings are SPI RX n=4 h=001c10a5 a=0/0 rst=3 and SPI dma=1 ti=4 ri=4 st=0 dly=c800. These are fixed first-read snapshots. TOUCH v is the contact-ID mask and n counts accepted handleReport calls, not UI events. Add downstream binding/dispatch and X/Y observation in the next candidate.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>Build-56 temporary boot; user transcribed TOUCH/SPI rows and tested press/release, both edge swipes and power-menu Cancel</code>. Revision: `3a12121d3ef9fdee1636500665c5cbb4baf5b83c`.
- `host`: [Build-56 boot.img is 87953408 bytes, SHA-256 66aebc977d9558905f25851b8753e06556bb64f29df25a8d5feab3e970e3b5fd. Android header, embedded UEFI/FAT, matching kernel/trust/Data and ADT arguments passed readback. Fastboot Sending/Booting returned OKAY in 2.683s, without flashing; runtime diagnostics await observation.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>./unixnu payload; ./unixnu bootimg; Android/FAT readback; fastboot boot</code>. Revision: `3a12121d3ef9fdee1636500665c5cbb4baf5b83c`.
- `host`: [Build-56 kernel size is 127799296 bytes and SHA-256 is 42500cf7b10de6ef3f51c1114de5f31f7652c1697e4844d53d40d77bf0848121. Local checks passed for source pins, actual PWR/dly strings, packed/raw RAM Data integrity and matching UUID E9CAF07B-447E-4020-AF28-0E4B3A0B1296. Hardware readings await a separately authorized boot.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40448445357)
  Command: <code>Actions build 56; gh run download; local kernel/source-pin and packed/raw Data verification</code>. Revision: `3a12121d3ef9fdee1636500665c5cbb4baf5b83c`.
- `source`: [Power failures retain PWR address/hardware/slot and status/command snapshots in the existing two diagnostic rows. Successful first-read diagnostics add the actual SPI delay register. Host tests verify formatting, retained first-read evidence and frozen panic output; kernel compilation passed in build 56, while hardware readings remain pending.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
- `device`: [Sending and Booting returned OKAY. The user reported no repeat panic during the test, while touch, volume/power keys and brightness remained unusable. Test duration was not specified; this does not qualify long-term stability or input.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot -s 3B15BB01BAT00000 boot stage7-run-49/boot.img; user observation</code>. Revision: `be18db0025fbde66ffd0a55302f9c1bc0fe3c122`.
- `device`: [Build 48 briefly reached the UI. Touch, volume/power keys and brightness did not respond; a UFS read timed out after 297989 reads. The screenshot shows one busy sample, elapsed time beyond the deadline and a later completed DMA snapshot. No partition was flashed.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)
  Command: <code>fastboot -s 3B15BB01BAT00000 boot out/oneplus13t/boot/stage7-run-48/boot.img</code>. Revision: `e6435b2bda6e91431f3bc0c442d1ff9c47be1451`.
- `host`: [Source-kernel regressions, early console compilation and panic-entry contract passed in CI; runtime checkpoints still require a hardware boot.](https://github.com/IssacL04/UniXNU-Pagani_SM8750/actions/runs/40174199304)
  Command: <code>test-kernel-source.py; drivers/BootProgress/Test/panic-entry.py</code>. Revision: `af2ba2975a5f0f6dcedfdcc719a1c646876f5804`.
- `source`: [Current format-2 selection and board policy.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/board.toml)
- `source`: [Historical PKX110 observations through build 39; no claim of migrated-image hardware verification.](https://github.com/Shad0w23333/UniXNU-Pagani_SM8750/blob/25b110978fec628cc29bf5bd1b5b5ce830156bfd/STAGE6.md)

## sensors {#sensors}

`implemented`

Components: `PaganiSensors`.

### Hardware and dependencies {#sensors-inputs}

- The sensor hub on the ADSP \(SSC\) over QRTR.

### Configuration {#sensors-configuration}

- pagani-sensors=1..3; 2 and 3 need pagani-adsp=1.

### Procedure {#sensors-procedure}

- Stage rounds in drivers/PaganiSensors/README.md.

### Development findings {#sensors-findings}

- iOS sensor services publish; data needs the ADSP.

### Completion criteria {#sensors-completion}

- Accelerometer, gyroscope and ambient light reach iOS with plausible values.

### Current limits {#sensors-limits}

- Off by default; no boot argument for it has run on PKX110 yet, so every result is host-only.

### Next action {#sensors-next_action}

- Follow the ADSP rounds.

### Evidence {#sensors-evidence}

- `host`: [Host checks pass.](https://github.com/Shad0w23333/UniXNU-Pagani-Drivers/tree/3d570b7653bf9831def8fe49b339b42990508d83/drivers/PaganiSensors)
  Command: <code>python3 drivers/PaganiSensors/Test/check-pagani-sensors-host.py</code>. Revision: `3d570b7653bf9831def8fe49b339b42990508d83`.

## camera {#camera}

`implemented`

Components: `PaganiCamera`, `PaganiTorch`.

### Hardware and dependencies {#camera-inputs}

- Telephoto S5KJN5 on CCI0, titan GDSC, camcc, MCLK0; the flash LED on PM8550.

### Configuration {#camera-configuration}

- pagani-cam=1..4 \(survey to telephoto sensor ID\); pagani-torch=1 and pagani-torch-ios=1 for the flashlight and the test pattern camera.

### Procedure {#camera-procedure}

- Camera levels 1-4 and the test pattern image in docs/测试清单.md of UniXNU-OnePlus13T.

### Development findings {#camera-findings}

- Without H6ISPCaptureDeviceCreate the capture device vendor is nil on 21H461, so the plug-in carries a correction for the flashlight and external cameras.

### Completion criteria {#camera-completion}

- The code scanner shows a test pattern; level 4 reads ID 0x38e5.

### Current limits {#camera-limits}

- Off by default; no boot argument for it has run on PKX110 yet, so every result is host-only.
- Before level 4 the parent rail of ldoi1 must be known \(it may be S7I\).

### Next action {#camera-next_action}

- Run camera levels 1-3, then the test pattern image.

### Evidence {#camera-evidence}

- `host`: [Host checks pass; 126 mutants caught.](https://github.com/Shad0w23333/UniXNU-Pagani-Drivers/tree/3d570b7653bf9831def8fe49b339b42990508d83/drivers/PaganiCamera)
  Command: <code>python3 -B drivers/PaganiCamera/Test/check-pagani-camera-host.py --tree &lt;UniXNU tree&gt;</code>. Revision: `3d570b7653bf9831def8fe49b339b42990508d83`.

</div>
