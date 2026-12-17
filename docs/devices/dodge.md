# OnePlus 13 CPH2653: iPhone iOS 16 source preparation

[lihenggui/UniXNU_dodge_SM8750](https://github.com/lihenggui/UniXNU_dodge_SM8750)

<div v-pre>

OnePlus 13 Dodge \(SM8750\), PJZ110 hardware with CPH2653 global firmware. The active UniXNU Format 2 target is iPadOS 27.0.1 \(24A446\) on arm64e, with XNU 12377.121.6 and 4 KiB translation tables. The 33 passing reports through Phase 8 preparation cover offline captures, arm64e builds, host models and QEMU 9.2.2, including the U1 external USB disk layout and U2 eight-core USB boot and runtime UFS guard checks. Every report records hardware\_tested=false.

Source record: [porting.toml](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/porting.toml), `cbb24e273a8fd119cf9f171ab132ca59b5ddc88f`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `host-verified` |
| [CPU and interrupts](#cpu) | `host-verified` |
| [Memory and DMA](#memory) | `host-verified` |
| [Storage and root](#storage) | `host-verified` |
| [security](#security) | `host-verified` |
| [Display](#display) | `host-verified` |
| [Input](#input) | `host-verified` |
| [keyboard](#keyboard) | `host-verified` |
| [GPU](#gpu) | `host-verified` |
| [bluetooth](#bluetooth) | `host-verified` |
| [usb](#usb) | `host-verified` |
| [Network](#network) | `host-verified` |
| [Audio](#audio) | `host-verified` |
| [Power](#power) | `host-verified` |
| [Image assembly](#packaging) | `host-verified` |
| [Diagnostics](#diagnostics) | `host-verified` |
| [arm64e-os](#arm64e-os) | `host-verified` |
| [video](#video) | `host-verified` |
| [cellular](#cellular) | `host-verified` |
| [sensors](#sensors) | `host-verified` |
| [camera](#camera) | `host-verified` |
| [nfc-fingerprint](#nfc-fingerprint) | `host-verified` |
| [haptics-ir](#haptics-ir) | `host-verified` |

## Configuration {#configuration}

`host-verified`

Components: `XnuPrelink`.

### Hardware and dependencies {#configuration-inputs}

- CPH2653 stock and PJZ110 runtime captures, the pinned UniXNU Format 2 workspace, SM8750 feed and iPadOS 27 arm64e profiles.

### Configuration {#configuration-configuration}

- dodge\_ipados27\_defconfig layers the Dodge configuration after architecture and OS fragments. The launcher verifies and applies the locked overlays.

### Procedure {#configuration-procedure}

- Resolve the configuration with ./unixnu defconfig dodge\_ipados27\_defconfig, ./unixnu status --json and ./unixnu fetch. Check offline captures and build the SM8750 platform archive.

### Development findings {#configuration-findings}

- The configuration resolves nine components and seven OSS feeds with a four-job build default. The capture-derived board map feeds the arm64e platform archive and passes host range and resource checks.
- Phase 7.5 tracks the board glue, userspace source, test fixtures and firmware metadata. Original inputs and generated artifacts use ignored directories.
- U2 readback matched the board profile for eight-core SMP, Adreno 830 acceleration settings, USB root selection and the default dodge-ufs-block=1 guard.

### Completion criteria {#configuration-completion}

- The pinned workspace resolves and the offline inventory reproduces the committed board inputs.

### Current limits {#configuration-limits}

- Local overrides can select another source revision. Physical resource ownership still needs device observations.

### Next action {#configuration-next_action}

- Check the effective source pins and board map when preparing the Phase 8 RAM probe.

### Evidence {#configuration-evidence}

- `host`: [Resolved Format 2, iPadOS 27, arm64e and nine components.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/docs/bring-up.md)
  Command: <code>./unixnu defconfig dodge_ipados27_defconfig &amp;&amp; ./unixnu status --json</code>. Revision: `47657585ad2b357de7d544e7bd94057d0cef6c13`.
- `host`: [Resolved and verified the seven OSS checkout revisions against the selected OS profile and mainline feeds.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/unixnu.lock)
  Command: <code>./unixnu fetch</code>. Revision: `47657585ad2b357de7d544e7bd94057d0cef6c13`.
- `source`: [T02 derives Dodge hardware inputs from existing captures. The raw captures are local.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/hardware/dodge-platform-memory.json)
- `host`: [Regenerated inventory content from the local captures and compared it with the committed sanitized JSON without writing the inventories.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/scripts/extract_dodge_hardware_inventory.py)
  Command: <code>.venv-uefi/bin/python scripts/extract_dodge_hardware_inventory.py --check</code>. Revision: `aa20f1d8a37bcab2b632596ae2ea54604a2c0237`.
- `host`: [The arm64e platform archive and all 32 ASan/UBSan cases passed, including offline capture-range comparisons.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-sm8750-platform.json)
  Command: <code>.venv-uefi/bin/python scripts/build_sm8750_platform.py</code>. Revision: `500961b0210c394517b624bac1faea3bdffc7c4f`.

## Firmware and boot {#firmware}

`host-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- CPH2653\_16.0.1.304\(EX01\) reservations, Mu-Silicium Dodge, pinned Mu\_Basecore and DarwinBoot.

### Configuration {#firmware-configuration}

- The Dodge DSC builds with the pinned CPH2653 memory reservation patch, a 2 MiB DXE logger and OneSend QR export.
- The I2 manifest lists eight stock peripheral firmware families for CPH2653\_16.0.1.304\(EX01\). Staging consumes local extracts and publishes a dedicated snapshot with per-file digests.

### Procedure {#firmware-procedure}

- Build with scripts/build\_uefi.py --with-unixnu-menu, validate with scripts/validate\_uefi\_artifacts.py and check the DarwinBoot handoff with the QEMU entry suite.
- Run scripts/stage\_dodge\_firmware27.py --check-manifest and --self-test for the captured pins and synthetic staging fixtures.

### Development findings {#firmware-findings}

- Host readback verified 54 EFI images and six embedded modules against FVMAIN. DarwinBoot 98f528dd matches 13 XNU boot\_args fields and the 1024-byte command line. The separate QEMU fixture uses AAVMF with the verified modules.
- The manifest matches five captured firmware pins. All 22 staging tests passed, including refusal of incomplete or invalid requested inputs under default staging policy.
- U2 readback matched the guarded USB default, the internal UFS choice, safe diagnostics and cold reset against the packaged UEFI menu. Both storage choices name the same kernel.macho. The internal UFS entry passes dodge-ufs-block=0 native-ufs-root=1 with zero kernel rebuilds.

### Completion criteria {#firmware-completion}

- The patched firmware and production payload pass host readback. DarwinBoot reaches XNU with the QEMU ADT. Offline manifest and fail-closed staging checks pass.

### Current limits {#firmware-limits}

- Physical Dodge firmware entry, menu, logger export and cold reset remain unverified. The DXE buffer excludes SEC logs.
- Phase 8 must confirm unpinned firmware paths, board variants and digests. Structural checks leave OEM signature authentication and live firmware loading unverified.

### Next action {#firmware-next_action}

- Collect Phase 8 firmware and EL1 checkpoints from the RAM-only probe. Confirm stock inputs before staging and qualifying each peripheral family.

### Evidence {#firmware-evidence}

- `host`: [The existing reservation patch is present in the local firmware checkout.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/scripts/apply_uefi_patch.py)
  Command: <code>.venv-uefi/bin/python scripts/apply_uefi_patch.py --source uefi/Mu-Silicium</code>. Revision: `6b3d90b79e191e08171bfedd3980234a7e49d340`.
- `host`: [Host firmware readback verified 54 EFI images, six embedded modules, the DarwinBoot boot\_args layout and the DXE logger and QR exporter.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-uefi-payload.json)
  Command: <code>.venv-uefi/bin/python scripts/build_uefi.py --with-unixnu-menu &amp;&amp; .venv-uefi/bin/python scripts/validate_uefi_artifacts.py --output build/ipados27-uefi --report reports/ipados27-uefi-build.json</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.
- `host`: [Production FAT and Android v4 readback passed with the host-validated Dodge firmware, 24A446 Fileset and iPad17,3 ADT.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-uefi-payload.json)
  Command: <code>.venv-uefi/bin/python scripts/build_ipados27_payload.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.
- `host`: [QEMU 9.2.2 reached bsd\_init in EL1 with the MMU, 4 KiB granules and all five PAC keys active. DarwinBoot refreshed EFI RNG and rejected three missing-input controls before ExitBootServices.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-qemu-entry.json)
  Command: <code>.venv-uefi/bin/python scripts/check_qemu_ipados27_entry.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.
- `host`: [Eight stock firmware families, five captured firmware pins and 22/22 synthetic staging tests passed.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-firmware-staging.json)
  Command: <code>.venv-uefi/bin/python scripts/stage_dodge_firmware27.py --self-test</code>. Revision: `0df9a169c20690aae31da7f944ce5d8161a55df9`.

## CPU and interrupts {#cpu}

`host-verified`

Components: `ArmCpu`, `ArmDTPlatform`.

### Hardware and dependencies {#cpu-inputs}

- Captured SM8750 topology, GIC, timer and PSCI data, plus the virtual GICv3 and PSCI topology.

### Configuration {#cpu-configuration}

- The storage fixture boots one CPU by default. The SMP ADT describes both affinities and the PSCI HVC conduit. Its ArmCpu build reserves GIC SPIs 272–279 and runs two vCPUs on one round-robin TCG thread.

### Procedure {#cpu-procedure}

- Run the QEMU entry and SMP checkers and compare QMP CPU enumeration with live per-core ArmCpu counters.

### Development findings {#cpu-findings}

- QEMU observed EL1 entry, a successful PSCI CPU\_ON and secondary MPIDR 1. Both vCPUs received architectural timer interrupts and IPIs. The portable ArmCpu test covers optional platform-sleep registration.
- U2 recorded all eight QEMU vCPUs online in each case. All seven secondary PSCI CPU\_ON calls succeeded, timers and IPIs arrived on all eight cores, and all eight ArmCpu failure counters stayed zero.

### Completion criteria {#cpu-completion}

- The emulator reaches both CPU and service checkpoints with per-core timer and IPI delivery.

### Current limits {#cpu-limits}

- Multi-threaded TCG reached secondary startup and timed out on an XNU scheduler ticket lock before services. Physical PAC, PSCI, timer, GIC and SMP behavior remain unverified.

### Next action {#cpu-next_action}

- In the planned guarded USB boot, observe physical PAC/EL1 and per-core PSCI, timer and IPI checkpoints.

### Evidence {#cpu-evidence}

- `host`: [The portable ArmCpu fixture passed 1,038 checks. The arm64e archive passed the -Werror and deployment audit with no import of the optional platform sleep hook.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/patches/armcpu/0001-gate-optional-platform-sleep-hook.patch)
  Command: <code>mkdir -p build/ipados27-armcpu-host &amp;&amp; clang-14 -std=c11 -O1 -g -Wall -Wextra -Werror -fsanitize=address,undefined -fno-omit-frame-pointer sources/UniXNU/drivers/ArmCpu/tests/armcpu_sleep_host.c -o build/ipados27-armcpu-host/armcpu_sleep_host &amp;&amp; build/ipados27-armcpu-host/armcpu_sleep_host</code>. Revision: `5f3702697ed80fd2e98594de1af7e32b4b77b08b`.
- `host`: [QEMU 9.2.2 reached bsd\_init in EL1 with the MMU, 4 KiB granules and all five PAC keys active. DarwinBoot refreshed EFI RNG and rejected three missing-input controls before ExitBootServices.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-qemu-entry.json)
  Command: <code>.venv-uefi/bin/python scripts/check_qemu_ipados27_entry.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.
- `host`: [QEMU 9.2.2 round-robin TCG observed both vCPUs, PSCI CPU\_ON, GICv3, per-core timers and IPIs. Guest AES and KeyStore checks and a separate host AppSync policy test passed.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-qemu-smp.json)
  Command: <code>.venv-uefi/bin/python scripts/check_qemu_ipados27_smp.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.

## Memory and DMA {#memory}

`host-verified`

### Hardware and dependencies {#memory-inputs}

- Captured DRAM and carveouts, the UEFI reservation patch, QEMU RAM and SM8750 Apps SMMU resources.

### Configuration {#memory-configuration}

- The arm64e profile uses 4 KiB translation tables. Dodge keeps the captured reservations and the platform archive implements a 4 KiB SMMU mapping path.

### Procedure {#memory-procedure}

- Run the SM8750 platform builder and QEMU entry. Check carveout collisions, stream isolation, table exhaustion, TLB timeout and EL1 granules.

### Development findings {#memory-findings}

- Host fixtures passed captured range, reservation and DMA mapping checks with modeled hardware. In QEMU, keeping overlapping \_\_TEXT and \_\_PRELINK\_TEXT unhinted preserved the final XNU lockdown protections.
- The U2 QEMU entry helper supplies an eight-vCPU tree while the packaged Dodge ADT retains 24 GiB of installed RAM metadata. U2 verified 4 KiB EL1 granules in QEMU and ArmSmmu4K symbols in the packaged Fileset.

### Completion criteria {#memory-completion}

- Capture-derived range checks and modeled SMMU mappings pass. QEMU observes 4 KiB TG0 and TG1 through bsd\_init.

### Current limits {#memory-limits}

- Live carveout ownership, DMA/cache visibility, stream attachment and SMMU behavior remain unverified.

### Next action {#memory-next_action}

- Compare the physical probe memory map with the captured reservations before enabling DMA.

### Evidence {#memory-evidence}

- `host`: [The arm64e platform archive and all 32 ASan/UBSan cases passed, including offline capture-range comparisons.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-sm8750-platform.json)
  Command: <code>.venv-uefi/bin/python scripts/build_sm8750_platform.py</code>. Revision: `500961b0210c394517b624bac1faea3bdffc7c4f`.
- `host`: [QEMU 9.2.2 reached bsd\_init in EL1 with the MMU, 4 KiB granules and all five PAC keys active. DarwinBoot refreshed EFI RNG and rejected three missing-input controls before ExitBootServices.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-qemu-entry.json)
  Command: <code>.venv-uefi/bin/python scripts/check_qemu_ipados27_entry.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.

## Storage and root {#storage}

`host-verified`

Components: `RamBlock`, `VirtioMmioBlock`, `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- Pinned IOStorageFamily, signed 24A446 OS and SystemOS, APFS Data seed and six captured UFS GPT tables.

### Configuration {#storage-configuration}

- QEMU uses the source IOBlockStorageDevice class and VirtIO. The UFS archive provides UFSHCI legacy and MCQ, SCSI, RPMB and VerifiedRoot windows with injected platform callbacks for the host fixtures.

### Procedure {#storage-procedure}

- Run the UFS builder for host controller and window checks. Run the QEMU storage/userspace checker with the pinned emulator and local inputs.
- For U1, run the USB disk builder self-test and test\_dodge\_usb\_boot27.py host suite. The Phase 8 checklist gives the build procedure for pinned roots and a writable APFS Data seed.

### Development findings {#storage-findings}

- The QEMU arm64e transport supplied 11 IOBlockStorageDevice imports and checked the original instance size and 190 PAC vtable entries. The signed roots and independent APFS readback passed. A second VM read the same marker after SIGKILL of the first VM.
- UFS host fixtures passed 4 KiB PRDT, legacy/MCQ, flush/FUA, reset and DMA quarantine, authenticated RPMB frames and GPT/window checks.
- U1 verified UNIXNU\_EFI, iPadOS27-OS, iPadOS27-SystemOS and iPadOS27-Data on a synthetic external GPT image. It seeds Data with the six-binary dodge-addon27.bin, six-entry owner-trust.bundle and launchd cache, with optional staging for all eight firmware families. The builder refuses /dev/\* output by default.
- U2 observed a read-only synthetic disk attached over emulated xHCI and exercised the internal UFS guard in both states with the same kernel.

### Completion criteria {#storage-completion}

- Both virtual APFS persistence and capture-derived UFS transport/window contracts have scoped verification.

### Current limits {#storage-limits}

- The VirtIO storage test establishes marker persistence. The U2 USB fixture verifies attachment and guard state. USB root mounting, persona-state equality, physical UFS, RPMB and hardware Data protection remain unverified.

### Next action {#storage-next_action}

- Qualify guarded external USB root first. Bind the UFS callbacks and qualify read-only internal UFS discovery in a separate session before enabling persistent Data or RPMB operations.

### Evidence {#storage-evidence}

- `host`: [Original APFS mounted signed OS and SystemOS and writable Data. Original dyld, launchd, keybagd and usermanagerd ran in EL0. Three refusal controls passed and cold resume read the marker after SIGKILL.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-qemu-storage-userspace.json)
  Command: <code>.venv-uefi/bin/python scripts/check_qemu_ipados27_storage_userspace.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.
- `host`: [The arm64e archive, all nine ASan/UBSan suites and offline checks of six captured GPT tables passed.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-ufs.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_ufs.py</code>. Revision: `500961b0210c394517b624bac1faea3bdffc7c4f`.
- `host`: [U1 passed 13/13 host tests for both GPT copies, signed root envelopes, FAT and APFS Data readback, optional firmware staging and output refusal. The layout report records hardware\_tested=false and boot\_tested=false.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-usb-disk-layout.json)
  Command: <code>.venv-uefi/bin/python scripts/prepare_dodge_usb_disk27.py --self-test &amp;&amp; .venv-uefi/bin/python -m unittest discover -s tests -p test_dodge_usb_boot27.py</code>. Revision: `855cbef15c1026777dda7a6c8e93833a38360ef9`.

## security {#security}

`host-verified`

Components: `VerifiedRoot`, `AppleKeyStoreState`, `SoftwareAES`.

### Hardware and dependencies {#security-inputs}

- Owner RSA-3072 root manifests, pinned 24A446 trust caches, XNU crypto and the captured Qualcomm TRNG.

### Configuration {#security-configuration}

- The QEMU trust anchor authenticates its virtual roots. The arm64e security archive takes board-owned TRNG I/O and RPMB authentication and binds selected XNU, AES and KeyStore APIs.

### Procedure {#security-procedure}

- Run the Security27 builder and the QEMU storage/userspace and SMP checkers.

### Development findings {#security-findings}

- QEMU checked authorized roots and refusal controls, original keybagd and usermanagerd, AES KAT/0x899 operations and KeyStore per-user refusal. AppSync policy runs on the host with a mocked trust-cache runtime.
- Security27 host tests cover TRNG failures, authenticated generation and nonce updates, seed replacement and crash recovery, and scheduler identity and POST gates.
- U2 shares virtual SMP tree construction with the storage fixture. All three U2 QEMU cases observed AppleImage4, AMFI, Sandbox and vnguard registration.

### Completion criteria {#security-completion}

- Virtual security services and modeled board security policy pass their respective checks.

### Current limits {#security-limits}

- TRNG rate qualification, physical RPMB, hardware key protection, live AppSync userspace and persistent persona equality remain open.

### Next action {#security-next_action}

- Bind board-owned TRNG and RPMB I/O and collect physical evidence before enabling secure persistence.

### Evidence {#security-evidence}

- `host`: [Original APFS mounted signed OS and SystemOS and writable Data. Original dyld, launchd, keybagd and usermanagerd ran in EL0. Three refusal controls passed and cold resume read the marker after SIGKILL.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-qemu-storage-userspace.json)
  Command: <code>.venv-uefi/bin/python scripts/check_qemu_ipados27_storage_userspace.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.
- `host`: [QEMU 9.2.2 round-robin TCG observed both vCPUs, PSCI CPU\_ON, GICv3, per-core timers and IPIs. Guest AES and KeyStore checks and a separate host AppSync policy test passed.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-qemu-smp.json)
  Command: <code>.venv-uefi/bin/python scripts/check_qemu_ipados27_smp.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.
- `host`: [The arm64e archive and all 17 ASan/UBSan cases passed for TRNG health, RPMB rollback, atomic seed publication and AES/KeyStore gates.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-security.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_security27.py</code>. Revision: `500961b0210c394517b624bac1faea3bdffc7c4f`.

## Display {#display}

`host-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- Captured AA569 panel and DPU data, the 24A446 Legacy framebuffer contract and firmware GOP.

### Configuration {#display-configuration}

- The QEMU kernel presents the XNU text console through GOP ramfb. The Display27 archive contains AA569 power/DCS, DPU scanout, fences and Legacy frame swap.

### Procedure {#display-procedure}

- Run the Display27 builder for modeled panel/DPU and ABI checks and the QEMU desktop checker for QMP screendumps.

### Development findings {#display-findings}

- Display27 passed power, TE/IOVA, PLL drift, GPU fence, fault and timed-presentation tests. QEMU captured an 800×600 console frame with 23 colors and 3,328 changed pixels.
- The shared storage and display prelink helper accepts the U2 USB/SCSI profile and saves a prelink audit. The U2 Fileset passed the audit with zero regressions.

### Completion criteria {#display-completion}

- The host verifies the modeled panel/scanout contracts and QEMU shows an XNU-rendered frame.

### Current limits {#display-limits}

- Physical panel enable and scanout, native Legacy binding, WindowServer and SpringBoard remain unverified.

### Next action {#display-next_action}

- Verify static physical scanout with board-owned panel power and DMA before connecting the compositor.

### Evidence {#display-evidence}

- `host`: [QEMU 9.2.2 captured the XNU console over GOP ramfb and injected a key down/up pair and one absolute tablet frame through the guest VirtIO queues.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-qemu-desktop.json)
  Command: <code>.venv-uefi/bin/python scripts/check_qemu_ipados27_desktop.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.
- `host`: [The arm64e archive, 24A446 Legacy ABI fixture and all seven ASan/UBSan cases with simulated panel and scanout peers passed.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-display.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_display27.py</code>. Revision: `0ede01387a802a46531293edd010e92e92486003`.

## Input {#input}

`host-verified`

### Hardware and dependencies {#input-inputs}

- Captured S3910 touch, GENI SPI, PMIC GPIO, clock, button and Hall-slider resources, plus the 24A446 HID ABI.

### Configuration {#input-configuration}

- The Input27 archive implements TouchComm, GENI recovery and HID lifecycle handling. The HapticsIr27 archive models button and slider input. QEMU desktop consumes virtual keyboard and tablet reports through VirtIO.

### Procedure {#input-procedure}

- Run the input and haptics/IR builders for the hardware transport models and the QEMU desktop checker for virtual event delivery.

### Development findings {#input-findings}

- Host tests passed contact/rotation, reset/DMA ownership, reentrant lifecycle and teardown checks. Buttons and Hall slider have separate modeled event tests. QMP injected both absolute axes in one delivered tablet frame.

### Completion criteria {#input-completion}

- Touch transport and lifecycle pass host checks, and QEMU virtual input reaches the guest queues.

### Current limits {#input-limits}

- Native HID personality registration, board clocks/DMA and physical touch/button events are pending.

### Next action {#input-next_action}

- Qualify touch geometry and IRQs, then button and slider ordering on the physical device.

### Evidence {#input-evidence}

- `host`: [The arm64e archive and all 12 sanitizer cases passed. The 24A446 HID fixture checked 207 device slots, the EventDriver slot signature and three partial-init free layouts.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-input.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_input27.py</code>. Revision: `b36ac34d27263e3ccdbc0100566b7427042c23a0`.
- `host`: [The arm64e archive and all eight sanitizer cases passed for buttons, Hall-sensor slider, haptics and IR using modeled transports.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-haptics-ir.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_haptics_ir27.py</code>. Revision: `b36ac34d27263e3ccdbc0100566b7427042c23a0`.
- `host`: [QEMU 9.2.2 captured the XNU console over GOP ramfb and injected a key down/up pair and one absolute tablet frame through the guest VirtIO queues.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-qemu-desktop.json)
  Command: <code>.venv-uefi/bin/python scripts/check_qemu_ipados27_desktop.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.

## keyboard {#keyboard}

`host-verified`

### Hardware and dependencies {#keyboard-inputs}

- QMP keyboard events and the USB and Bluetooth transport models.

### Configuration {#keyboard-configuration}

- The QEMU desktop fixture delivers a virtual keyboard through a VirtIO event queue.

### Procedure {#keyboard-procedure}

- Run the desktop checker and verify guest-observed key-down and key-up counts.

### Development findings {#keyboard-findings}

- One key down and one key up reached the live guest queue with zero reported input errors. USB and Bluetooth archives cover their underlying transports in separate host fixtures.

### Completion criteria {#keyboard-completion}

- Basic simulated keyboard delivery passes.

### Current limits {#keyboard-limits}

- Repeat, disconnect and native USB or Bluetooth HID keyboard delivery are outside this QEMU check.

### Next action {#keyboard-next_action}

- Qualify external HID keyboards after the native USB and Bluetooth transport bindings are ready.

### Evidence {#keyboard-evidence}

- `host`: [QEMU 9.2.2 captured the XNU console over GOP ramfb and injected a key down/up pair and one absolute tablet frame through the guest VirtIO queues.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-qemu-desktop.json)
  Command: <code>.venv-uefi/bin/python scripts/check_qemu_ipados27_desktop.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.
- `host`: [The arm64e archive, 24A446 ABI checks and all ten ASan/UBSan cases for PHY, role switching, DP Alt Mode, USB and usbmux/Lockdown passed.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-usb.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_usb27.py</code>. Revision: `e6aca90f4e4895d667688606edf996740a1fc43a`.
- `host`: [The arm64e archive and all eight ASan/UBSan cases passed for board power, Peach UART/IBS/HCI and userspace profile/PCM IPC models.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-bluetooth.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_bluetooth27.py</code>. Revision: `e6aca90f4e4895d667688606edf996740a1fc43a`.

## GPU {#gpu}

`host-verified`

### Hardware and dependencies {#gpu-inputs}

- Captured A830 registers, clocks, GMU firmware digests and the pinned Metal, Turnip and shader translation sources.

### Configuration {#gpu-configuration}

- The A830 arm64e archive contains board sequencing, SMMU, submission and recovery paths. The separate Metal builder emits an arm64e userspace add-on and trust-cache metadata.

### Procedure {#gpu-procedure}

- Run the GPU builder for simulated MMIO/DMA and resource lifecycle. Run the Metal builder for offline translation, cache and cross-build checks.

### Development findings {#gpu-findings}

- Host checks passed A830 isolation, submission/fence ownership and recovery. Metal validated offline shader pipelines, cache/retirement behavior and the packaged add-on with 4 KiB hash pages.
- U2 packaged the signed NativeAdrenoMetal and Turnip add-on. QEMU observed the GPU service and successful IOMobileGraphicsFamily load, client initialization and release.

### Completion criteria {#gpu-completion}

- The A830 archive and Metal/Turnip add-on build for arm64e and pass the scoped host checks.

### Current limits {#gpu-limits}

- Physical GPU service activation, iPadOS add-on loading, real rendering, Objective-C callback execution and IOSurface scanout remain unverified.

### Next action {#gpu-next_action}

- Bind the native GPU platform callbacks and service, then qualify one controlled render/present path.

### Evidence {#gpu-evidence}

- `host`: [The arm64e archive and all 12 ASan/UBSan cases passed for A830 board sequencing, SMMU, submission, fences and recovery.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-gpu.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_gpu27.py</code>. Revision: `0ede01387a802a46531293edd010e92e92486003`.
- `host`: [The arm64e Metal/Turnip add-on cross-build, seven offline shader pipelines, five refusal controls and 19 host pipeline-cache cases passed.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-metal.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_metal27.py</code>. Revision: `0ede01387a802a46531293edd010e92e92486003`.

## bluetooth {#bluetooth}

`host-verified`

### Hardware and dependencies {#bluetooth-inputs}

- Captured Peach Bluetooth power, shared WLAN rails, GENI UART candidate and firmware metadata.

### Configuration {#bluetooth-configuration}

- The arm64e archive contains board power, HCI and firmware/IBS transport and a userspace profile/PCM bridge. I1 packages dodge-btd and DodgeBTAudioHAL.driver with one Owner TrustCache bundle and a launchd cache manifest.

### Procedure {#bluetooth-procedure}

- Run the Bluetooth builder with modeled regulators, GENI UART, firmware replies and IPC. Run scripts/build\_dodge\_bluetooth\_userspace27.py for the arm64e add-on build and host fixtures.

### Development findings {#bluetooth-findings}

- The host suite passed shared rail ownership and rollback, H4 ACL/SCO/LE ISO framing, IBS recovery and btaudiohal profile/PCM checks.
- Both userspace Mach-O binaries passed 4 KiB signature checks. The daemon and HAL passed all nine ASan/UBSan tests.

### Completion criteria {#bluetooth-completion}

- Peach transport, userspace IPC and signed add-on packaging pass their scoped host checks.

### Current limits {#bluetooth-limits}

- Native regulator and GENI bindings, the IOKit HCI and firmware service, iPadOS launchd/XPC/AudioServerPlugIn loading, radio pairing, audio and HID delivery remain unverified.

### Next action {#bluetooth-next_action}

- Qualify the board UART and Bluetooth pairing after Wi-Fi/shared-rail ownership is established.

### Evidence {#bluetooth-evidence}

- `host`: [The arm64e archive and all eight ASan/UBSan cases passed for board power, Peach UART/IBS/HCI and userspace profile/PCM IPC models.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-bluetooth.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_bluetooth27.py</code>. Revision: `e6aca90f4e4895d667688606edf996740a1fc43a`.
- `host`: [Two signed arm64e PAC00 binaries, a two-entry Owner TrustCache bundle, a launchd cache manifest and 9/9 host ASan/UBSan tests passed.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-bluetooth-userspace.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_bluetooth_userspace27.py</code>. Revision: `0556933e5a435f996a649e1ea38949da52edf350`.

## usb {#usb}

`host-verified`

### Hardware and dependencies {#usb-inputs}

- Captured DWC3, M31 eUSB2 and QMP PHY resources, UCSI/GLINK data and the 24A446 xDCI/xHCI ABI fixture.

### Configuration {#usb-configuration}

- The arm64e archive implements modeled role/PHY sequencing, DP Alt Mode, control and bulk transfer and usbmux/Lockdown framing.

### Procedure {#usb-procedure}

- Run the USB builder to validate the observed ABI and modeled Type-C, DMA and USB control/data paths.

### Development findings {#usb-findings}

- Host tests passed DRP/host/device transitions, two/four-lane DP and HPD, EP0, TRB recovery, Apple descriptors and bulk/plist framing.
- U2 audited eight original 24A446 USB/SCSI kexts and verified QEMU xHCI and read-only USB disk attachment in all three cases.

### Completion criteria {#usb-completion}

- USB protocol and PHY ownership contracts pass the offline test peers.

### Current limits {#usb-limits}

- Native Apple stack, GLINK, DMA and display callbacks plus physical enumeration and DP/link behavior remain unverified.

### Next action {#usb-next_action}

- Qualify board PHY and role transitions before connecting Apple USB clients or DP output.

### Evidence {#usb-evidence}

- `host`: [The arm64e archive, 24A446 ABI checks and all ten ASan/UBSan cases for PHY, role switching, DP Alt Mode, USB and usbmux/Lockdown passed.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-usb.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_usb27.py</code>. Revision: `e6aca90f4e4895d667688606edf996740a1fc43a`.

## Network {#network}

`host-verified`

### Hardware and dependencies {#network-inputs}

- Captured Peach WLAN PCIe0, six rails, eight pins, PHY sequence and firmware/BDF references.

### Configuration {#network-configuration}

- The arm64e archive models board/link ownership, MHI/CE DMA, MSI and firmware staging, plus station, supplicant and AWDL policy. I1 packages dodge-wifid with one Owner TrustCache bundle and a launchd cache manifest.

### Procedure {#network-procedure}

- Run the Wi-Fi builder against the captured invariants and modeled PCIe, station and peer scheduling fixtures. Run scripts/build\_dodge\_wifi\_userspace27.py for the daemon and offline supplicant checks.

### Development findings {#network-findings}

- The host suite passed the 128 PHY writes, S7I protection, link recovery, regulatory and association policy, control framing and AWDL discovery/windows.
- The daemon passed 4 KiB signature checks and all eight ASan/UBSan tests, including offline WPA negotiation and AWDL peer synchronization.

### Completion criteria {#network-completion}

- The board model, wireless control paths and signed daemon packaging pass offline checks.

### Current limits {#network-limits}

- Real radio firmware, the native nw\_control endpoint and station events, iPadOS daemon loading and over-the-air AWDL remain unverified.

### Next action {#network-next_action}

- Bring up PCIe and firmware with board DMA/MSI ownership, then qualify basic Wi-Fi association before AWDL.

### Evidence {#network-evidence}

- `host`: [The arm64e archive and all ten ASan/UBSan cases passed for PCIe bring-up, firmware staging, DMA, station policy and AWDL scheduling.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-wifi.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_wifi27.py</code>. Revision: `e6aca90f4e4895d667688606edf996740a1fc43a`.
- `host`: [Signed arm64e PAC00 dodge-wifid, a one-entry Owner TrustCache bundle, a launchd cache manifest and 8/8 host ASan/UBSan tests passed.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-wifi-userspace.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_wifi_userspace27.py</code>. Revision: `0556933e5a435f996a649e1ea38949da52edf350`.

## Audio {#audio}

`host-verified`

### Hardware and dependencies {#audio-inputs}

- Captured ADSP, LPASS SoundWire, Awinic amp, four DMIC and audio topology references.

### Configuration {#audio-configuration}

- The arm64e archive provides AudioReach, SoundWire/amp, capture and Core Audio HAL control and ring adapters with injected platform peers. I1 packages DodgeAudioHAL.driver as an AudioServerPlugIn with one Owner TrustCache bundle.

### Procedure {#audio-procedure}

- Run the audio builder for graph lifecycle, DMA rings, SoundWire, clock/timestamp and HAL handoff tests. Run scripts/build\_dodge\_audio\_hal27.py for the plug-in build and host fixtures.

### Development findings {#audio-findings}

- Host tests passed ADSP restart replay, playback/capture DMA, amp limiter/ramp, four-DMIC processing and USB handoff/rollback. A host fixture covers absent hardware behavior.
- The plug-in passed 4 KiB signature checks and all four ASan/UBSan tests for lifecycle, PCM, controls and absent-service fallback.

### Completion criteria {#audio-completion}

- Modeled playback and capture and signed HAL packaging pass their scoped host checks.

### Current limits {#audio-limits}

- ADSP PAS/GLINK, live SoundWire and amps, DMA, IOKit selector binding, USB-C routing and iPadOS AudioServerPlugIn loading remain unverified.

### Next action {#audio-next_action}

- Bind ADSP and SoundWire, then verify bounded playback and capture before HAL and USB handoff.

### Evidence {#audio-evidence}

- `host`: [The arm64e archive and all nine ASan/UBSan cases passed with injected AudioReach, DMA, SoundWire, amp and Core Audio HAL peers.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-audio.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_audio27.py</code>. Revision: `f19b12befccacb45c3206e848f80da3147db5873`.
- `host`: [Signed arm64e PAC00 DodgeAudioHAL.driver, a one-entry Owner TrustCache bundle and 4/4 host ASan/UBSan tests passed.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-audio-hal.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_audio_hal27.py</code>. Revision: `0556933e5a435f996a649e1ea38949da52edf350`.

## Power {#power}

`host-verified`

### Hardware and dependencies {#power-inputs}

- Captured SPMI, RPMh, thermal, battery, charger and UFS retention resources.

### Configuration {#power-configuration}

- DodgePower models PMGR/security state with physical readback hooks, battery and wired/wireless charging, thermal/cpufreq and PSCI sleep. The initial ADT disables sleep.

### Procedure {#power-procedure}

- Run power and platform builders for modeled power, readback/refusal, calibration and retention checks.

### Development findings {#power-findings}

- Host cases covered PMGR votes, battery/charger contracts, thermal and CPUCP policy, suspend/resume and the UFS retention lease. The advertised CPU frequencies come from runtime SCMI tables.

### Completion criteria {#power-completion}

- The arm64e archive and modeled power transitions pass all six host suites.

### Current limits {#power-limits}

- The report marks runtime binding false. Security authority, charging/thermal calibration, warm resume and physical retention remain unverified.

### Next action {#power-next_action}

- Establish board-owned readback, temperature and retention observations before enabling charging changes or sleep.

### Evidence {#power-evidence}

- `host`: [The arm64e archive and 190 checks in six ASan/UBSan suites passed. The report records 77 captured thermal zones and runtime CPUCP SCMI table discovery.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-power.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_power.py</code>. Revision: `500961b0210c394517b624bac1faea3bdffc7c4f`.
- `host`: [The arm64e platform archive and all 32 ASan/UBSan cases passed, including offline capture-range comparisons.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-sm8750-platform.json)
  Command: <code>.venv-uefi/bin/python scripts/build_sm8750_platform.py</code>. Revision: `500961b0210c394517b624bac1faea3bdffc7c4f`.

## Image assembly {#packaging}

`host-verified`

### Hardware and dependencies {#packaging-inputs}

- The pinned iPad17,3 restore identity, checked 24A446 IPSW members, the source-built Fileset and validated Dodge firmware.
- Dodge hardware inventories and the pinned runtime FDT supply the production ADT resources. The signed Metal/Turnip, Audio HAL, Wi-Fi and Bluetooth builds supply the Data add-on.

### Configuration {#packaging-configuration}

- The baseline uses the iPad17,3 J820AP ADT and three menu entries in a 160 MiB FAT. P1 packages production.adt in the unified Android v4 image, which uses UEFI-compressed chunks and a 100,663,296-byte slot limit.
- P3 packages six signed arm64e PAC00 binaries into build/ipados27-dodge-data-addon/dodge-addon27.bin with one strictly sorted six-entry owner-trust.bundle and one merged two-daemon launchd-cache.plist. The builder supports optional staging for eight stock firmware families.

### Procedure {#packaging-procedure}

- Run ./unixnu release --check --no-deps, the kernel validator and the production payload builder. The baseline builder also has an isolated --transport-test fixture. Use scripts/build\_dodge\_production\_kernel27.py to build and verify the unified payload.
- Run scripts/build\_dodge\_adt27.py and scripts/build\_dodge\_data\_addon27.py for the standalone ADT and Data add-on builds. Run the respective unittest suites for host fixtures.

### Development findings {#packaging-findings}

- The Phase 1 report records a 32,452,608-byte baseline image and 68,210,688 bytes of slot headroom. Host readback verified the shim, firmware, Dodge DTB, decoded FAT, ADT and Fileset.
- P1 produced a 26,180-byte ADT with 17 Dodge subsystem nodes and 24 GiB of captured RAM. Host readback matched its bytes in build/ipados27-production-kernel/boot.img. That snapshot measures 32,780,288 bytes \(31.26 MiB\) with 67,883,008 bytes of slot headroom.
- P3 verified NGPUADD2 readback, all six code signatures and the merged trust and launchd metadata. All 11 host unit tests passed, including the eight-family firmware staging fixture. The published add-on snapshot excludes optional firmware.
- U2 built build/ipados27-usb-boot/dodge-usb-boot.img at 42,274,816 bytes \(40.32 MiB\), within the 96 MiB slot. Its production.adt describes six performance and two prime Oryon cores with PSCI cpu-on, 17 subsystem nodes and 24 GiB of installed RAM.

### Completion criteria {#packaging-completion}

- Host readback passes for the baseline container, unified production image, Data add-on and U2 USB boot image.

### Current limits {#packaging-limits}

- QEMU uses a separate AAVMF package and reads the packaged Dodge subtree in its audit case. Physical bootloader acceptance, firmware menu, cold reset and runtime add-on loading remain unverified.

### Next action {#packaging-next_action}

- Verify the USB boot image and Data add-on digests against their published reports before the corresponding Phase 8 checks.

### Evidence {#packaging-evidence}

- `host`: [Packaging selected the Dodge iPadOS 27 defconfig and listed all 74 ordered XNU patches.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/docs/bring-up.md)
  Command: <code>./unixnu release --check --no-deps</code>. Revision: `47657585ad2b357de7d544e7bd94057d0cef6c13`.
- `host`: [All seven IPSW inputs were extracted. The decompressed kernelcache and raw OS and SystemOS disks matched the profile SHA-256 pins. The original IMG4 kernelcache, DeviceTree and three trust caches matched the Apple BuildManifest SHA-384 digests.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/docs/bring-up.md)
  Command: <code>./unixnu ipsw fetch KernelCache DeviceTree StaticTrustCache 'Cryptex1,SystemTrustCache' 'Cryptex1,AppTrustCache' OS 'Cryptex1,SystemOS'</code>. Revision: `47657585ad2b357de7d544e7bd94057d0cef6c13`.
- `host`: [The isolated 80 MiB transport fixture round-tripped through the three Dodge boot choices, iPad17,3 ADT, FAT and Android v4. The fixture image stayed below the captured boot slot capacity.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/scripts/build_ipados27_payload.py)
  Command: <code>.venv-uefi/bin/python scripts/build_ipados27_payload.py --transport-test</code>. Revision: `47657585ad2b357de7d544e7bd94057d0cef6c13`.
- `host`: [The host validator checked the production 24A446 Fileset, 4 KiB alignment, the native and relocated corecrypto POST HMACs, 1,491 reviewed chained pointers and zero prelink regressions.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-kernel-prelink.json)
  Command: <code>.venv-uefi/bin/python scripts/validate_ipados27_kernel.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.
- `host`: [Production FAT and Android v4 readback passed with the host-validated Dodge firmware, 24A446 Fileset and iPad17,3 ADT.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-uefi-payload.json)
  Command: <code>.venv-uefi/bin/python scripts/build_ipados27_payload.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.
- `host`: [Android v4 readback verified the exact production.adt bytes in the 32,780,288-byte unified image, with 67,883,008 bytes of slot headroom.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-production-kernel-integration.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_production_kernel27.py</code>. Revision: `72fde50db25705694c3d703d16d6631160b7374e`.
- `host`: [The 26,180-byte production.adt adds 17 capture-derived subsystem nodes and describes 24 GiB of RAM. Four host unit tests cover exact round-trip and Apple property preservation.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-adt.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_adt27.py &amp;&amp; .venv-uefi/bin/python -m unittest discover -s tests -p test_dodge_adt27.py</code>. Revision: `72fde50db25705694c3d703d16d6631160b7374e`.
- `host`: [U2 records eight Oryon CPU nodes, with performance MPIDRs 0x0 through 0x500 in steps of 0x100 and prime MPIDRs 0x10000 and 0x10100. The standalone ADT also records 17 subsystems, 24 GiB installed RAM and the PSCI SMC conduit with CPU\_ON 0xc4000003.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-adt.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_adt27.py &amp;&amp; .venv-uefi/bin/python -m unittest discover -s tests -p test_dodge_adt27.py</code>. Revision: `b7aa91e16d1446a37db350d253ca23da7fbeeb88`.
- `host`: [The NGPUADD2 snapshot passed host readback with NativeAdrenoMetal, libvulkan\_freedreno.dylib, DodgeAudioHAL, dodge-wifid, dodge-btd and DodgeBTAudioHAL. It has six Owner TrustCache entries and two launchd jobs. All 11 unit tests passed. The report records hardware\_tested=false.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-data-addon.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_data_addon27.py &amp;&amp; .venv-uefi/bin/python -m unittest discover -s tests -p test_dodge_data_addon27.py</code>. Revision: `158a5369b5aeaee746be3e34d97d43820a93651b`.
- `host`: [QEMU 9.2.2 reached bsd\_init in EL1 with the MMU, 4 KiB granules and all five PAC keys active. DarwinBoot refreshed EFI RNG and rejected three missing-input controls before ExitBootServices.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-qemu-entry.json)
  Command: <code>.venv-uefi/bin/python scripts/check_qemu_ipados27_entry.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.

## Diagnostics {#diagnostics}

`host-verified`

### Hardware and dependencies {#diagnostics-inputs}

- QEMU serial, GDB checkpoints, QMP, Fileset symbols, and the firmware DXE logger.

### Configuration {#diagnostics-configuration}

- The entry and storage checkers record serial/GDB observations. Desktop uses GOP/QMP, and SMP collects live ArmCpu and service counters. Production firmware embeds the DXE QR exporter.

### Procedure {#diagnostics-procedure}

- Run each QEMU checker and inspect serial, checkpoint and refusal data, display captures and independent Data readback. The unified kernel builder monitors board initialization through bsd\_init in the default, dodge-drivers=0 and Dodge ADT audit cases.

### Development findings {#diagnostics-findings}

- The reports record EL1 and PAC state, original EL0 service checkpoints, a visible text console and per-core counters. Firmware readback confirms the 2 MiB DXE logger and OneSend exporter.
- I3 observed the board boot hook, live IOLog and bsd\_init on QEMU 9.2.2 with PAC active. The virtual board produced 17/17 graceful skips by default. The dodge-drivers=0 run disabled probes.
- P1 used live XNU SecureDT to match all 17 packaged Dodge nodes and verify their resource values. P2 observed registration of six IOKit services and the Wi-Fi control socket in the default and ADT audit boots. All three cases recorded zero MMIO map attempts, reads and writes and zero panics and synchronous faults from the board hook through bsd\_init.

### Completion criteria {#diagnostics-completion}

- The simulator diagnostics reproduce entry, userspace, display and SMP observations. The unified kernel reaches bsd\_init with PAC, audits the packaged Dodge nodes and registers its IPC services in QEMU. The firmware exporter passes host readback.

### Current limits {#diagnostics-limits}

- Physical UART/QR, SEC logs and compositor checkpoints remain open.

### Next action {#diagnostics-next_action}

- Correlate the first physical EL1 observation with UART and DXE QR logs.

### Evidence {#diagnostics-evidence}

- `host`: [QEMU 9.2.2 reached bsd\_init in EL1 with the MMU, 4 KiB granules and all five PAC keys active. DarwinBoot refreshed EFI RNG and rejected three missing-input controls before ExitBootServices.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-qemu-entry.json)
  Command: <code>.venv-uefi/bin/python scripts/check_qemu_ipados27_entry.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.
- `host`: [Original APFS mounted signed OS and SystemOS and writable Data. Original dyld, launchd, keybagd and usermanagerd ran in EL0. Three refusal controls passed and cold resume read the marker after SIGKILL.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-qemu-storage-userspace.json)
  Command: <code>.venv-uefi/bin/python scripts/check_qemu_ipados27_storage_userspace.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.
- `host`: [QEMU 9.2.2 captured the XNU console over GOP ramfb and injected a key down/up pair and one absolute tablet frame through the guest VirtIO queues.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-qemu-desktop.json)
  Command: <code>.venv-uefi/bin/python scripts/check_qemu_ipados27_desktop.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.
- `host`: [QEMU 9.2.2 round-robin TCG observed both vCPUs, PSCI CPU\_ON, GICv3, per-core timers and IPIs. Guest AES and KeyStore checks and a separate host AppSync policy test passed.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-qemu-smp.json)
  Command: <code>.venv-uefi/bin/python scripts/check_qemu_ipados27_smp.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.
- `host`: [Production FAT and Android v4 readback passed with the host-validated Dodge firmware, 24A446 Fileset and iPad17,3 ADT.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-uefi-payload.json)
  Command: <code>.venv-uefi/bin/python scripts/build_ipados27_payload.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.
- `host`: [The unified Fileset reached bsd\_init at EL1 with 4 KiB granules and PAC in all three QEMU 9.2.2 cases. The SecureDT audit recorded adt\_nodes\_matched=17 and adt\_resource\_values\_verified=true. Six IOKit services and the Wi-Fi control socket registered in the default and ADT audit cases.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-production-kernel-integration.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_production_kernel27.py</code>. Revision: `72fde50db25705694c3d703d16d6631160b7374e`.
- `host`: [QEMU 9.2.2 passed usb-8core-gpu-ufs-blocked, ufs-unblocked-toggle and adt-8core-17subsystems-audit with -smp 8, qemu-xhci and usb-storage. Eight vCPUs received timers and IPIs with zero failures, the same kernel exercised both guard states, and XNU SecureDT matched eight CPU and 17 subsystem nodes. The report records hardware\_tested=false, usb\_root\_mount\_verified=false and gpu\_rendering\_verified=false.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-usb-boot-8core-gpu.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_usb_boot27.py &amp;&amp; .venv-uefi/bin/python scripts/check_qemu_ipados27_usb_boot.py</code>. Revision: `b7aa91e16d1446a37db350d253ca23da7fbeeb88`.

## arm64e-os {#arm64e-os}

`host-verified`

Components: `AppleKeyStoreState`, `SoftwareAES`.

### Hardware and dependencies {#arm64e-os-inputs}

- Public XNU 12377.121.6, the pinned 24A446 arm64e kernelcache and trust caches, and the Linux arm64e compiler and LTO reference toolchain.

### Configuration {#arm64e-os-configuration}

- Format 2 builds the source archives, RELEASE reference and DEVELOPMENT kernel. The defconfig selects source crypto and chained fixups. The iPadOS compatibility patches adapt 4 KiB user mappings, dyld fixup pages and Darwin 26 posix\_spawn attributes.
- I3 links all 17 Dodge driver archives and DodgeBoardGlue27's XNU/IOKit integration into one arm64e kernel.native and prelinks it into kernel.macho. P2 adds XNU IOService and IOUserClient IPC classes through DodgeUserClients27.

### Procedure {#arm64e-os-procedure}

- Run ./unixnu kernel -j 4 and the kernel validator, then the entry and storage/userspace QEMU checkers. Run scripts/build\_dodge\_production\_kernel27.py to verify the unified link, Fileset and QEMU boot.

### Development findings {#arm64e-os-findings}

- Host readback verified 357 reviewed function targets, seven data targets and 1,491 chained pointers. The 39-bundle policy reported two missing sites, 19 reporting-trap sites and zero excess sites.
- Baseline QEMU reached bsd\_init with PAC and registered AppleImage4, AMFI and Sandbox. Original dyld and launchd ran in EL0 with PAC, followed by keybagd and usermanagerd.
- P2 used llvm-nm to audit all 17 drivers and 13 IOKit classes in the 32-entry Fileset. Ten host ASan/UBSan/LSan suites passed and prelink reported zero regressions.
- U2 verified eight original 24A446 USB/SCSI kexts, 17 Dodge drivers, 13 IOKit classes, ArmCpu and ArmSmmu4K in the arm64e Fileset. The USB/SCSI policy recorded zero prelink regressions. The board hook exercised both runtime UFS guard settings through bsd\_init in QEMU.

### Completion criteria {#arm64e-os-completion}

- The baseline and unified Filesets pass the pinned 24A446 policy. The baseline fixture reaches the recorded original userspace checkpoints, and the unified Fileset reaches bsd\_init in QEMU.

### Current limits {#arm64e-os-limits}

- Physical PAC/EL1, live Dodge driver activation, iPadOS add-on loading, full iPadOS boot and the compositor remain unverified.

### Next action {#arm64e-os-next_action}

- Verify physical PAC/EL1 first and extend later userspace and compositor checkpoints independently.

### Evidence {#arm64e-os-evidence}

- `source`: [Selects the iPadOS 27 source-built platform baseline and chained fixups.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/configs/dodge_ipados27_defconfig)
- `host`: [The host validator checked the production 24A446 Fileset, 4 KiB alignment, the native and relocated corecrypto POST HMACs, 1,491 reviewed chained pointers and zero prelink regressions.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-kernel-prelink.json)
  Command: <code>.venv-uefi/bin/python scripts/validate_ipados27_kernel.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.
- `host`: [QEMU 9.2.2 reached bsd\_init in EL1 with the MMU, 4 KiB granules and all five PAC keys active. DarwinBoot refreshed EFI RNG and rejected three missing-input controls before ExitBootServices.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-qemu-entry.json)
  Command: <code>.venv-uefi/bin/python scripts/check_qemu_ipados27_entry.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.
- `host`: [Original APFS mounted signed OS and SystemOS and writable Data. Original dyld, launchd, keybagd and usermanagerd ran in EL0. Three refusal controls passed and cold resume read the marker after SIGKILL.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-qemu-storage-userspace.json)
  Command: <code>.venv-uefi/bin/python scripts/check_qemu_ipados27_storage_userspace.py</code>. Revision: `d3b305f892e9b326db6b536d95feb2e78e5d66dc`.
- `host`: [llvm-nm verified all 17 drivers and 13 IOKit classes in the 32-entry kernel.macho. Five board registry suites and five user-client suites passed with ASan/UBSan/LSan. Prelink regressions were zero.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-production-kernel-integration.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_production_kernel27.py</code>. Revision: `72fde50db25705694c3d703d16d6631160b7374e`.

## video {#video}

`host-verified`

### Hardware and dependencies {#video-inputs}

- Captured Iris VPU35 resources, firmware references and IOSurface/DMA constraints.

### Configuration {#video-configuration}

- The freestanding arm64e archive supplies Gen2 HFI and a VideoToolbox-facing bridge with platform-owned PAS, SMMU and workloop callbacks.

### Procedure {#video-procedure}

- Run the video builder for modeled HFI/firmware, buffer layout, codec parameters, EOS and fault recovery.

### Development findings {#video-findings}

- Host fixtures exercised H.264, HEVC and AV1 parameters, ring wraparound, encode and teardown, and reset recovery.

### Completion criteria {#video-completion}

- Iris and media adapter host contracts pass the modeled firmware checks.

### Current limits {#video-limits}

- Runtime binding, firmware scheduling, IOSurface on hardware and live VideoToolbox decode/encode remain unverified.

### Next action {#video-next_action}

- Bind Iris hardware ownership and qualify a known clip after DMA and display are stable.

### Evidence {#video-evidence}

- `host`: [The arm64e archive and 732 checks in six ASan/UBSan suites passed for modeled Iris HFI, codecs, IOSurface buffers and recovery.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-video.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_video27.py</code>. Revision: `0ede01387a802a46531293edd010e92e92486003`.

## cellular {#cellular}

`host-verified`

### Hardware and dependencies {#cellular-inputs}

- Captured modem/IPA resources and PJZ110 dual-SIM topology. GNSS is a runtime QMI LOC service on modem QRTR.

### Configuration {#cellular-configuration}

- The arm64e archive provides modeled PAS/SMP2P, GLINK/QRTR, dual-SIM QMI, IPA/QMAP and GNSS event bridges.

### Procedure {#cellular-procedure}

- Run the baseband builder for modem restart, SIM, bearer and QMI LOC fixtures without live credentials.

### Development findings {#cellular-findings}

- Tests passed in-flight restart recovery, QMUX, UIM/NAS/DMS, IPv4/IPv6 bearer rollback, IPA queues and GNSS/Core Location event modeling.

### Completion criteria {#cellular-completion}

- Modem and location transport/service contracts pass in the host model.

### Current limits {#cellular-limits}

- Native PAS, SMEM/GLINK, IPA/GSI, CommCenter and Core Location integration, live SIM and GNSS remain open.

### Next action {#cellular-next_action}

- Verify modem discovery and restart before enabling cellular registration, traffic or GNSS.

### Evidence {#cellular-evidence}

- `host`: [The arm64e archive and all eight ASan/UBSan cases passed for modeled modem restart, QRTR/QMI, dual-SIM, IPA/QMAP and QMI LOC.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-baseband.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_baseband27.py</code>. Revision: `e6aca90f4e4895d667688606edf996740a1fc43a`.

## sensors {#sensors}

`host-verified`

### Hardware and dependencies {#sensors-inputs}

- Captured AP sensor resources plus modeled SLPI SSC messages and QTimer correlation.

### Configuration {#sensors-configuration}

- The arm64e archive supplies SSC QMI/QRTR, sensor fusion and Core Motion HID event serialization.

### Procedure {#sensors-procedure}

- Run the sensors builder for service/SUID discovery, malformed packets, restart, calibration and event delivery.

### Development findings {#sensors-findings}

- The host suite covered eight sensor types, timestamp and orientation transforms, FIFO overflow, late generations and local Hall wake.

### Completion criteria {#sensors-completion}

- Modeled sensor timestamps, units and orientation pass host serialization checks.

### Current limits {#sensors-limits}

- Live SLPI discovery, clock correlation, board Hall/flicker data and IOHIDEventService binding remain open.

### Next action {#sensors-next_action}

- Qualify the native clock and sample sources before exposing motion events to iPadOS clients.

### Evidence {#sensors-evidence}

- `host`: [The arm64e archive and all seven ASan/UBSan cases passed with injected SSC, fusion and Core Motion HID peers.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-sensors.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_sensors27.py</code>. Revision: `f19b12befccacb45c3206e848f80da3147db5873`.

## camera {#camera}

`host-verified`

### Hardware and dependencies {#camera-inputs}

- Captured four-slot camera, CCI/CSI resources, calibration references and PM8550 flash topology.

### Configuration {#camera-configuration}

- The arm64e archive models CAMSS CCI, CSIPHY/CSID/IFE ownership, flash/torch and an AVCapture adapter with injected bindings.

### Procedure {#camera-procedure}

- Run the camera builder for power sequence, CCI errors, frame formats and queues, flash safety and asynchronous capture leases.

### Development findings {#camera-findings}

- Host tests covered all four camera paths, NV12/RAW buffers, teardown/recovery and modeled flash current, timer and thermal limits.

### Completion criteria {#camera-completion}

- Camera and flash sequencing and userspace capture contracts pass with host peers.

### Current limits {#camera-limits}

- Live camera IDs, calibrated power/thermal limits, native ISP/DMA and AVFoundation registration remain unverified.

### Next action {#camera-next_action}

- Qualify one camera at a time with flash disabled before testing bounded torch or flash.

### Evidence {#camera-evidence}

- `host`: [The arm64e archive and all nine ASan/UBSan cases passed with modeled camera, flash and capture-framework peers.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-camera.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_camera27.py</code>. Revision: `f19b12befccacb45c3206e848f80da3147db5873`.

## nfc-fingerprint {#nfc-fingerprint}

`host-verified`

### Hardware and dependencies {#nfc-fingerprint-inputs}

- Captured SN220T I2C/GPIO and fingerprint SPI/IRQ/power resources.

### Configuration {#nfc-fingerprint-configuration}

- The arm64e archive implements reader-mode NCI and a Core NFC adapter contract, plus an ultrasonic diagnostic capture path.

### Procedure {#nfc-fingerprint-procedure}

- Run the NFC/fingerprint builder for NCI A/B/F, Type 4 NDEF, SPI/IRQ capture, zeroization and authorization refusal cases.

### Development findings {#nfc-fingerprint-findings}

- The host suite passed discovery and tag I/O, transport faults, diagnostic capture and rejection of every Apple biometric or payment claim.

### Completion criteria {#nfc-fingerprint-completion}

- Modeled transport and reader/capture contracts pass. Apple authorization remains denied.

### Current limits {#nfc-fingerprint-limits}

- Physical RF, native Core NFC and sensor calibration remain unverified. Apple SEP keys and its authenticated sensor channel are outside the diagnostic path.

### Next action {#nfc-fingerprint-next_action}

- Qualify passive NFC reader mode. Keep fingerprint capture diagnostic-only and preserve the SEP/BiometricKit refusal boundary.

### Evidence {#nfc-fingerprint-evidence}

- `host`: [The arm64e archive and all 11 ASan/UBSan cases passed for modeled NFC and fingerprint transports, including rejection of Apple biometric and payment claims.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-nfc-fp.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_nfc_fp27.py</code>. Revision: `f19b12befccacb45c3206e848f80da3147db5873`.

## haptics-ir {#haptics-ir}

`host-verified`

### Hardware and dependencies {#haptics-ir-inputs}

- Captured button GPIO, Hall slider, PMIH010x haptics and Kookong IR controller data.

### Configuration {#haptics-ir-configuration}

- The arm64e archive supplies button and alert-slider event logic, PMIH010x actuator control and Kookong IR framing.

### Procedure {#haptics-ir-procedure}

- Run the haptics/IR builder with modeled SPMI, Hall I2C and SPI peers.

### Development findings {#haptics-ir-findings}

- Host tests passed debounce and hysteresis, FIFO/refill, thermal and overdrive limits, IR framing, duty-cycle limits and stop/recovery.

### Completion criteria {#haptics-ir-completion}

- Modeled event, actuator and IR timing and failure bounds pass.

### Current limits {#haptics-ir-limits}

- Live Hall centers, actuator electrical limits, IR output and iPadOS service bindings require board qualification.

### Next action {#haptics-ir-next_action}

- Validate board calibration and transport before enabling physical haptics or IR transmission.

### Evidence {#haptics-ir-evidence}

- `host`: [The arm64e archive and all eight sanitizer cases passed for buttons, Hall-sensor slider, haptics and IR using modeled transports.](https://github.com/lihenggui/UniXNU_dodge_SM8750/blob/cbb24e273a8fd119cf9f171ab132ca59b5ddc88f/reports/public/ipados27-dodge-haptics-ir.json)
  Command: <code>.venv-uefi/bin/python scripts/build_dodge_haptics_ir27.py</code>. Revision: `b36ac34d27263e3ccdbc0100566b7427042c23a0`.

</div>
