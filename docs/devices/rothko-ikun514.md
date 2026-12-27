# Redmi K70 Ultra / Dimensity 9300+ \| iPhone iOS 27.2.1 candidate \(ikun514\)

[ikun514/K70U-UniXNU-Port](https://github.com/ikun514/K70U-UniXNU-Port)

<div v-pre>

Redmi K70 Ultra iPhone iOS 27.2.1 candidate. Native arm64e XNU compiled and linked on Linux. System prelink, packaging and device boot remain unverified.

Source record: [porting.toml](https://github.com/ikun514/K70U-UniXNU-Port/blob/3240c0cef6dddabbc8e3c3945ea5af91a5f46c69/porting.toml), `3240c0cef6dddabbc8e3c3945ea5af91a5f46c69`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `host-verified` |
| [CPU and interrupts](#cpu) | `host-verified` |
| [Memory and DMA](#memory) | `planned` |
| [Storage and root](#storage) | `planned` |
| [Display](#display) | `planned` |
| [Input](#input) | `planned` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [cellular](#cellular) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `planned` |
| [Diagnostics](#diagnostics) | `planned` |

## Configuration {#configuration}

`host-verified`

Components: `ArmDTPlatform`, `ArmCpu`, `XnuPrelink`.

### Hardware and dependencies {#configuration-inputs}

- 24B156 iPhone18,2 profile and MT6989 SoC pin

### Configuration {#configuration-configuration}

- board.toml selects the external ios-27.2.1-24B156 profile for rothko.

### Procedure {#configuration-procedure}

- Compare IPSW identity, phone ADT and source revision using scripts/verify-rothko.py --profile.

### Development findings {#configuration-findings}

- The memory\_revision field identifies the post-build source correction for the 12 GiB layout. The independent shim\_revision pins the one-page K70U handoff and emulator. The RELEASE build at db63110 used the firmware\_lab entry, which records the isolated UEFI branch and its sibling core and DarwinBoot revisions. The main resolver selects arm64e and 103 patches for the external iPhone profile. The isolated Linux build uses five archive commands and checks the device ArmCpu path before compilation. The board check compiles the DTS with the pinned MT6989 include. The optional local Android DT comparison resolves named SPI and DSI fragments. The offline ADT test reads back 20 nodes including 8 CPUs and an empty chosen memory-map.

### Completion criteria {#configuration-completion}

- Resolve a complete arm64e source tree with no legacy device patches.

### Current limits {#configuration-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#configuration-next_action}

- Verify the prelink interface for the selected iPhone profile separately.

### Evidence {#configuration-evidence}

- `host`: [UniXNU selected the arm64e phone profile and applied 103 patches to ac9718fb. The resulting tree matched fe0381d9. No compilation or hardware run.](https://github.com/ikun514/K70U-UniXNU-Port/blob/3240c0cef6dddabbc8e3c3945ea5af91a5f46c69/docs/iphone-check.md)
  Command: <code>python scripts/resolve-iphone.py ../deps</code>. Revision: `8eacda86ebe26dd71f618b04f737f75842777617`.
- `host`: [Clean native-only arm64e link passed with 103 patches. SHA-256 104791f0e8298391a9d78870b59aa843572167153f606b190a8c35f3a1993347.](https://github.com/ikun514/K70U-UniXNU-Port/blob/3240c0cef6dddabbc8e3c3945ea5af91a5f46c69/docs/linux-build.md)
  Command: <code>MAKEFLAGS=-j32 python3 scripts/build-iphone-linux.py ../deps ../full-b -j 48</code>. Revision: `c94ea7278c0257aaa2552c605efd46d8dc2d37ad`.

## Firmware and boot {#firmware}

`host-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Silicium-Rothko, DarwinBoot and MT6989 memory map

### Configuration {#firmware-configuration}

- board.toml retains the external Silicium-Rothko platform reference.

### Procedure {#firmware-procedure}

- Establish a recoverable non-LK boot path and reconcile the firmware reservations.

### Development findings {#firmware-findings}

- b17202 instruments the lab Linux banner instead of the initrd and retains the same c94ea72 entry and return. Its boot key matches the live engineering B chain. B reached the lab Linux PID 1 with the b17201 signed set. The loader logged a rejected engineering root and continued on this unlocked device. Hardware fastboot did not enumerate on the requested reboot. A recovered automatically. b17201 has three independently built engineering images. The boot-only parent stays internal to the build. A was active and marked successful before the experiment. The b17201 probe uses the live 32-bit initrd bounds and a literal LZ4 mailbox. It returns to the reference Linux entry after the XNU argument loads. The optional 68e275f FAT12 driver accepted M01 under mocked boot services on the phone. Core 988d8af can also show its built-in menu with no external config. After set\_active b the first Fastboot session still reported a. A fresh session reported b and two remaining retries. After explicitly selecting a, a new bootloader session confirmed a and Android completed. B has a recovery fragment but its existing boot key field differs from the new lab key. A remains active. After recovery, six retained boot\_a metadata header errors were found with a boot header assertion. No matching XNU marker was found. Restoring the reference boot\_a returned Android A with Root. This is not a result for the UEFI FD. The isolated entry diagnostic is independent of the UEFI FD. Its exit returns to the reference Linux Image without installing XNU translation tables. Do not deploy db63110. The Android live FDT showed three overlapping allocations and firmware 4dffe3f trims those regions. The isolated Linux kernel build excludes UEFI and passes --skip-prelink. The CPU-only ADT omits root-matching. The RAM-only transfer succeeded but the bootloader rejected the boot command. No probe executed. A is marked successful and B unbootable with zero retries. Fastbootd reports no snapshot update, zero bytes for system\_b and vendor\_b, and no usable vendor\_boot readback size. The upstream loader parsers accepted the native kernel and test ADT inside an Android process. The checker builds only parser and placement code. No UEFI allocation or kernel entry occurred. The earlier BROM incident remains unresolved. A separate firmware\_lab pin selects the read-only K70UTEST slice driver. Its entry and Block I/O ran with synthetic services in Android userspace. The RELEASE FD linked and passed build image validation for 54 modules. Its decompressed volume contains the new slice driver, DarwinBoot and UniXNU at the reported file offsets. Arm64 emulation with the separate shim reached ArmGicDxe and stopped before a physical register read. No hardware firmware dispatch was observed.

### Completion criteria {#firmware-completion}

- Verify handoff and storage ownership before any hardware run.

### Current limits {#firmware-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#firmware-next_action}

- Establish a recoverable non-LK boot path and reconcile the firmware reservations.

### Evidence {#firmware-evidence}

- `source`: [RothkoRamDiskDxe publishes a bounded read-only volume. See docs/rothko-lab.md for the simulated Android harness.](https://github.com/ikun514/Silicium-Rothko/tree/db6311053464bbd1dbbfe313ce7b8d14eb68eed7/Platforms/Xiaomi/rothkoPkg)
- `host`: [Silicium-Rothko produced a 2097152-byte FD with 54 modules. No Android boot image or device execution.](https://github.com/ikun514/K70U-UniXNU-Port/blob/3240c0cef6dddabbc8e3c3945ea5af91a5f46c69/docs/rothko-lab.md)
  Command: <code>python3 Platforms/Xiaomi/rothkoPkg/DeviceBuild.py TARGET=RELEASE ENABLE_SECUREBOOT=0 FD_BASE=0x40400000 FD_SIZE=0x200000 FD_BLOCKS=0x200 DEVICE_MODEL=0 DISABLE_DEBUG_MACRO_CHECK=TRUE</code>. Revision: `db6311053464bbd1dbbfe313ce7b8d14eb68eed7`.
- `host`: [The db63110 FD dispatched ArmGicDxe under Unicorn 2.1.4 and stopped on GICD\_TYPER.](https://github.com/ikun514/K70U-UniXNU-Port/blob/3240c0cef6dddabbc8e3c3945ea5af91a5f46c69/docs/rothko-lab.md)
  Command: <code>python check_handoff.py shim.bin SILICIUM_UEFI.fd vendor_boot.img</code>. Revision: `48c5c0c8e14e55abd0dd564f724ab4ef44ee3163`.

## CPU and interrupts {#cpu}

`host-verified`

Components: `ArmCpu`, `MtkCpuFreq`.

### Hardware and dependencies {#cpu-inputs}

- MT6989 GICv3, PSCI and 13 MHz timer

### Configuration {#cpu-configuration}

- rothko\_defconfig requests ArmCpu and architectural timer support.

### Procedure {#cpu-procedure}

- Compare the SoC DTSI with the generated ADT and ArmCpu startup code.

### Development findings {#cpu-findings}

- Android reports arch\_timer on GICv3 INTID 27. K70U ArmCpu uses ArmCpuStartupPolicy.h and omits obsolete framebuffer markers. The shared ArmDTPlatform is linked. The host test checks the device CPU affinities, GICv3, PSCI and 13 MHz timer settings. Android measured advancing 13 MHz counters on all eight CPUs across two runs. CPU 7 required a targeted sample while awake. The matching vendor base DTB maps node names to the same eight reg values used by the generated ADT.

### Completion criteria {#cpu-completion}

- Capture eight CPU starts and timer interrupts on the candidate.

### Current limits {#cpu-limits}

- No evidence of interrupt delivery, timer operation, multi-core startup or CPU frequency control on this target.

### Next action {#cpu-next_action}

- Compare CPU identifiers and timer routing with the generated ADT and the effective device tree.

### Evidence {#cpu-evidence}

- `host`: [The local ArmCpu and shared ArmDTPlatform passed the arm64e object audit and linked without undefined symbols.](https://github.com/ikun514/K70U-UniXNU-Port/blob/3240c0cef6dddabbc8e3c3945ea5af91a5f46c69/docs/linux-build.md)
  Command: <code>MAKEFLAGS=-j32 python3 scripts/build-iphone-linux.py ../deps ../full-b -j 48</code>. Revision: `c94ea7278c0257aaa2552c605efd46d8dc2d37ad`.
- `host`: [All eight affinities matched only their own reset target and produced distinct SGI targets.](https://github.com/ikun514/K70U-UniXNU-Port/blob/3240c0cef6dddabbc8e3c3945ea5af91a5f46c69/docs/linux-build.md)
  Command: <code>python3 scripts/check-rothko-dts.py ../deps/soc</code>. Revision: `6610484ec5dc1ba4863ca32f55fb5d034b18b083`.

## Memory and DMA {#memory}

`planned`

Components: `RamBlock`.

### Hardware and dependencies {#memory-inputs}

- Reserved memory, kernel page size and DMA mappings

### Configuration {#memory-configuration}

- The historical 4 KiB bootstrap assumptions are unqualified for arm64e.

### Procedure {#memory-procedure}

- Compare live memory ranges with the UEFI exclusion list and kernel page tables.

### Development findings {#memory-findings}

- The 12 GiB live FDT pstore reservation and ramoops boot arguments match the reserved firmware range. The inferred pmsg range is 0x480f0000 through 0x4816ffff. The rooted Android A boot reports 12 GiB. The revised system ranges do not intersect the 57 fixed reservations. Dynamic allocations remain unverified. The native build uses 4 KiB CPU pages. Android reports 4 KiB pages. The device exposes reservation names but not their ranges to the shell. Static RAM ranges span 1 GiB in the vendor DTB and 7 GiB in the public DTS. Neither qualifies the upstream 24 GB layout. PlaceImage used 23.75 MiB in a synthetic 256 MiB window. Two static low memory ranges have sufficient space before firmware allocations.

### Completion criteria {#memory-completion}

- Reconcile all CPU and DMA mappings without overlap.

### Current limits {#memory-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#memory-next_action}

- Compare the board memory range against the UEFI exclusions and active reserved-memory nodes.

### Evidence {#memory-evidence}

- `host`: [Page stamp 0 and both startup compilation records agree with the 4096-byte profile.](https://github.com/ikun514/K70U-UniXNU-Port/blob/3240c0cef6dddabbc8e3c3945ea5af91a5f46c69/docs/linux-build.md)
  Command: <code>MAKEFLAGS=-j32 python3 scripts/build-iphone-linux.py ../deps ../full-b -j 48</code>. Revision: `c94ea7278c0257aaa2552c605efd46d8dc2d37ad`.

## Storage and root {#storage}

`planned`

Components: `SoftwareAES`, `RamBlock`, `AppleKeyStoreState`, `VerifiedRoot`, `NativeMtkUfs`, `NativeAES`, `NativeRamBlock`.

### Hardware and dependencies {#storage-inputs}

- UFS4 controller, root volume and read-only policy

### Configuration {#storage-configuration}

- Storage remains disabled and no GPT range has been selected.

### Procedure {#storage-procedure}

- Audit DMA ownership, bounds and all storage operations before testing reads.

### Development findings {#storage-findings}

- The source-only build omits storage archives and does not fetch an IPSW. Android binds the host at 0x112b0000. XNU UFS is disabled and no GPT range is selected. All ten B logical partitions lack extents in the inspected Virtual A/B metadata. The board removes the inherited ADT root selector without discarding the OS build metadata.

### Completion criteria {#storage-completion}

- Establish a verified read-only path and identify the matching root volume.

### Current limits {#storage-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#storage-next_action}

- Audit DMA ownership, bounds and all storage operations before testing reads.

### Evidence {#storage-evidence}

Collect evidence using the next action.

## Display {#display}

`planned`

Components: `GopFramebuffer`, `NativeMobileDisplay`.

### Hardware and dependencies {#display-inputs}

- 1220x2712 panel and GOP framebuffer

### Configuration {#display-configuration}

- The previous framebuffer ABI is version-specific.

### Procedure {#display-procedure}

- Validate stride, format, flush and the iPhone compositor interface.

### Development findings {#display-findings}

- The phone profile carries display identity only. The test ADT contains only the interrupt controller under arm-io. Android binds n12\_36\_02\_0b\_dsc\_cmd on this unit. No display initialization is in this kernel target.

### Completion criteria {#display-completion}

- Demonstrate sustained updates at native resolution.

### Current limits {#display-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#display-next_action}

- Validate stride, format, flush and the iPhone compositor interface.

### Evidence {#display-evidence}

Collect evidence using the next action.

## Input {#input}

`planned`

Components: `NativeHidInput`, `GoodixBerlin9916K`.

### Hardware and dependencies {#input-inputs}

- FocalTech SPI6 on the test phone and physical keys

### Configuration {#input-configuration}

- Input is disabled pending ABI validation.

### Procedure {#input-procedure}

- Check HID descriptors and coordinate mapping against phone orientation.

### Development findings {#input-findings}

- Android reports SPI6 on GICv3 INTID 303 and FocalTech on mtk-eint 4. Android binds focaltech\_ts on spi6.0 with ten slots. DTBO specifies 100 units per pixel and a 15 MHz SPI ceiling. The legacy Goodix initialization is unsuitable for this unit. Input remains disabled.

### Completion criteria {#input-completion}

- Verify UI hit targets and key wake across lock cycles.

### Current limits {#input-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#input-next_action}

- Identify the FocalTech controller and packet format before enabling a transport.

### Evidence {#input-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Immortalis-G720 resources and memory ownership

### Configuration {#gpu-configuration}

- No native GPU driver selected.

### Procedure {#gpu-procedure}

- Document GPU firmware, address translation and driver requirements.

### Development findings {#gpu-findings}

- No native GPU driver selected.

### Completion criteria {#gpu-completion}

- Verify a rendered frame with independent completion evidence.

### Current limits {#gpu-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#gpu-next_action}

- Document GPU firmware, address translation and driver requirements.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- MT6639 Wi-Fi and Bluetooth controller

### Configuration {#network-configuration}

- No radio service selected.

### Procedure {#network-procedure}

- Inventory bus, clocks and firmware transport.

### Development findings {#network-findings}

- No radio service selected.

### Completion criteria {#network-completion}

- Demonstrate stable Wi-Fi association and Bluetooth discovery independently.

### Current limits {#network-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#network-next_action}

- Inventory bus, clocks and firmware transport.

### Evidence {#network-evidence}

Collect evidence using the next action.

## cellular {#cellular}

`planned`

### Hardware and dependencies {#cellular-inputs}

- MT6989 modem and IPC inventory

### Configuration {#cellular-configuration}

- No cellular integration selected.

### Procedure {#cellular-procedure}

- Identify the modem transport and service boundary.

### Development findings {#cellular-findings}

- No cellular integration selected.

### Completion criteria {#cellular-completion}

- Document transport availability before any service claim.

### Current limits {#cellular-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#cellular-next_action}

- Identify the modem transport and service boundary.

### Evidence {#cellular-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Board codec, DSP and speaker routing

### Configuration {#audio-configuration}

- No audio driver selected.

### Procedure {#audio-procedure}

- Trace the playback path and required power sequencing.

### Development findings {#audio-findings}

- No audio driver selected.

### Completion criteria {#audio-completion}

- Demonstrate controlled output and stream teardown.

### Current limits {#audio-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#audio-next_action}

- Trace the playback path and required power sequencing.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

Components: `MtkCpuFreq`.

### Hardware and dependencies {#power-inputs}

- Battery gauge, charger, thermal and CPU clocks

### Configuration {#power-configuration}

- Old fixed frequency requests are disabled.

### Procedure {#power-procedure}

- Map power domains and sensor interfaces before enabling policy.

### Development findings {#power-findings}

- Old fixed frequency requests are disabled.

### Completion criteria {#power-completion}

- Verify telemetry, thermal response and resume separately.

### Current limits {#power-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#power-next_action}

- Map power domains and sensor interfaces before enabling policy.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`planned`

Components: `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#packaging-inputs}

- External iPhone profile and K70U firmware adapter

### Configuration {#packaging-configuration}

- scripts/package.sh --check runs only the source configuration check.

### Procedure {#packaging-procedure}

- Check the candidate configuration and ensure the old package entry fails closed.

### Development findings {#packaging-findings}

- The b17202 signed boot uses a 32007866-byte compressed kernel with the b17201 init\_boot and parent. Only boot differs. Boot 32008282 bytes compressed, initrd 55691811 bytes before bootconfig. Real entry logs show both components. Linux also logged an initramfs decoding warning. lab\_set.py generated boot, init\_boot and vbmeta with distinct lab identities and preserved 35 descriptors for other components. All metadata flags are zero. lab\_ramdisk.py builds a newc archive containing only the static PID 1 and a tagged mailbox, outside the source checkout. K70U-M01-v1.menu.fat is a 1 MiB menu-only FAT12 fixture without a kernel or Android container. The K70U notes branch uses a separate 1 MiB FAT12 init\_boot for early UEFI. The 40 MiB FAT32 lab volume is unsuitable for that partition. No experimental container was flashed for the slot test. B has its own boot v4 and recovery ramdisk. A 40 MiB raw test volume cannot fit init\_boot. lab\_sign.py built the offline 0a4875 boot fixture with two local certificates, a 64 MiB footer layout and a separate boot-only parent. This omits the other partitions. The first entry carrier omitted the 16 KiB GKI certificate area and boot AVB metadata. boot\_layout.py checks the v4 body, certificate coverage, footer and public key fields without authenticating the payload. Restrict the reproducer to offline output. The entry diagnostic preserves the reference Android kernel body and adds a private return shim plus the staged native kernel. It changes the Linux header branch and Image length and inserts a diagnostic branch after the initial XNU boot argument loads. The Android init\_boot change affects initrd length. Measure it on each handoff. The offline v4 LZ4 sample combines a 4096-byte shim, 2 MiB RELEASE FD and 40 MiB test volume. Its 42287104 bytes exclude the vendor DT, actual vendor and init ramdisks and external OS files. The Windows cloud artifact downloader streams disjoint byte ranges into their final offsets in one file, using eight SSH connections by default. The Linux target selects chained fixups because the toolchain lacks ld-classic. The local CPU driver no longer calls the historical screen marker. The script verifies the native arm64e executable against its receipt. The Android loader check stages ten nonempty segments in process memory and accepts a length-prefixed input pair. The CPU sampler runs as a standalone Android process. The reset probe is a separate RAM-only v4 container, never a persistent boot image. The comparison reads DT entries without unpacking the ramdisk. A byte-granular host scan located a unique FAT32 slice at a 288-byte residue modulo 512 in a simulated unpadded concatenation. Actual firmware handoff remains unknown. The offline FAT32 fixture contains the kernel, synthetic ADT and menu in 40 MiB. The page-rounded vendor, test and init ramdisks total 100425728 bytes before bootconfig. The ADT test uses a synthetic identity and limits output to external test files.

### Completion criteria {#packaging-completion}

- Reproduce a complete iPhone package with tracked inputs.

### Current limits {#packaging-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#packaging-next_action}

- Use the matching ROM build signing workflow and validate the complete boot container before testing a real handoff.

### Evidence {#packaging-evidence}

- `host`: [Native-only MH\_EXECUTE, 23760648 bytes, 18 segments and 27 load commands. No boot image.](https://github.com/ikun514/K70U-UniXNU-Port/blob/3240c0cef6dddabbc8e3c3945ea5af91a5f46c69/docs/linux-build.md)
  Command: <code>MAKEFLAGS=-j32 python3 scripts/build-iphone-linux.py ../deps ../full-b -j 48</code>. Revision: `c94ea7278c0257aaa2552c605efd46d8dc2d37ad`.

## Diagnostics {#diagnostics}

`planned`

### Hardware and dependencies {#diagnostics-inputs}

- UEFI handoff and kernel progress markers

### Configuration {#diagnostics-configuration}

- The previous 18-patch replay is historical evidence only.

### Procedure {#diagnostics-procedure}

- Assign a source revision and artifact name to every captured boot stage.

### Development findings {#diagnostics-findings}

- LAB\_BANNER writes a stage and computed x25 plus CurrentEL in the in-memory build timestamp. Emulated EL1 and EL2 reached X. An altered placeholder skipped XNU. b17201 produced pending\! in pmsg and console. Linux PID 1 ran, but no XNU PC is attributable yet. Instrument the path before the first guard. The b17201 init archive contains one pending mailbox. Neither of the current pstore files contained this tag before deployment. Emulation reached 14 XNU PCs with one mailbox. The PID 1 emulator relayed only the supplied build marker to both logs. No hardware conclusion from these runs. The M01 volume tests external configuration discovery separately from the core built-in menu. Actual firmware has not displayed either one on this device. The live map audit rejects a different pmsg size and a missing pstore reservation. The original K1 through K4 assembly needs register adaptation for this iPhone build. The retained console after the B selection contained an init exit 127 panic without a build tag. The optional Linux log reader ran under emulated syscalls only. The 0a4875 lab fixture was checked for structure and key fields only. Neither device slot uses this boot key. The reference boot image layout matched the chain in the running vbmeta\_a. The withdrawn image, padding-only case and old UEFI sample were rejected. 842a7f6 on boot\_a did not enumerate ADB or fastboot during the observation window. Host USB history later showed a MediaTek USB port for 4-5 seconds every 57-58 seconds. This alone cannot identify the failed stage. No XNU execution claim. Under Unicorn, the c94ea7 marker path executed the native initial branch and 12 original startup instructions before the instrumented return. Zero or duplicate tokens bypassed the probe. check-live-map.py accepts a binary FDT via stdin and checks active AddMem descriptors without writing the device tree to disk. The simulator verified the DTB HOB, EL1 MMU enable and the driver behind the first unmapped read at 0x0c400004. A real eight-way WLAN download recovered the 457117-byte build report. Local tests covered out-of-order writes, incomplete reads and interval arithmetic beyond 4 GiB. Administrator route changes were not exercised. The independent compiler probe checks four-argument pointer qualifiers. The target rejects a fallback to a different ArmCpu path. The board test rejects unexpected timer frequencies and CPU IDs. ADT readback verifies relocated GIC addresses and the 256-byte random seed. The standalone DarwinBoot parser and layout program ran successfully on Android using the c94ea72 kernel and synthetic test ADT. The check excludes calls to firmware boot services. The simulated volume reader opens the kernel header and ADT through the discovered slice. The volume test checks menu paths and directory sizes separately from the carrier capacity estimate. The Android image comparison reports static memory discrepancies independently of CPU matches. Targeted CPU checks report the allowed CPU mask and actual placement. Android counter results and the rejected boot command are recorded in docs/rothko-lab.md. Neither qualifies XNU boot.

### Completion criteria {#diagnostics-completion}

- Reproduce early kernel checkpoints with redacted evidence.

### Current limits {#diagnostics-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#diagnostics-next_action}

- Obtain a properly signed development boot image and verify recovery before another hardware trial.

### Evidence {#diagnostics-evidence}

- `host`: [Compiler checks passed for runtime authenticated null operations. Static authenticated null initialization and hardware PAC remain unqualified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/3240c0cef6dddabbc8e3c3945ea5af91a5f46c69/docs/linux-build.md)
  Command: <code>MAKEFLAGS=-j32 python3 scripts/build-iphone-linux.py ../deps ../full-b -j 48</code>. Revision: `c94ea7278c0257aaa2552c605efd46d8dc2d37ad`.

</div>
