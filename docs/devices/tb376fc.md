# Lenovo Xiaoxin Pad Pro 13 \(TB376FC\)

[KremeCN/UniXNU-tb376fc](https://github.com/KremeCN/UniXNU-tb376fc)

<div v-pre>

Lenovo Xiaoxin Pad Pro 13 \(TB376FC, Qualcomm SM8735P\) board support for iPadOS 27.0.1 \(24A446, arm64e\): Adreno 825 Metal-to-Turnip GPU stack, 60/120 Hz Dual-DSI DPU and USB-C DisplayPort Alt-Mode, Spectra CAMSS dual cameras with Metal ISP, Iris 3.3 VPU 8-bit H.264/HEVC VideoToolbox decode, ADSP quad speakers and dual mics, WCN7750 2.4/5 GHz Wi-Fi and Bluetooth, DWC3 USB CDC-NCM and OTG, UFS 4.0 VerifiedRoot storage, microSD, Novatek touch/stylus, and coordinated S2Idle standby.

Source record: [porting.toml](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/porting.toml), `fbd533ffbf502afdaee6831d112c26aa890380b4`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `host-verified` |
| [Memory and DMA](#memory) | `host-verified` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `host-verified` |
| [Input](#input) | `host-verified` |
| [GPU](#gpu) | `host-verified` |
| [Network](#network) | `device-verified` |
| [cellular](#cellular) | `not-applicable` |
| [Audio](#audio) | `host-verified` |
| [Power](#power) | `host-verified` |
| [camera](#camera) | `host-verified` |
| [video](#video) | `host-verified` |
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`implemented`

### Hardware and dependencies {#configuration-inputs}

- Lenovo Xiaoxin Pad Pro 13 \(TB376FC\) hardware parameters on Qualcomm SM8735P \(12 GiB LPDDR5X, UFS 4.0, 3504x2190 Dual-DSI\).
- Target OS profile ipados-27.0.1-24A446 \(arm64e\) paired with upstream UniXNU@7b12379, shared SoC repository UniXNU-sm8735-common@5578b83, and companion UEFI firmware repository uefi-tb376fc.

### Configuration {#configuration-configuration}

- board.toml declares schema\_version = 2, board.name = tb376fc, board.soc = SM8735P, board.soc\_source = sm8735 \(pinned to UniXNU-sm8735-common@5578b83f43352d1ae9fd4be9456e38eb8f5ce2bb in feeds.toml and unixnu.lock\), board.os\_profile = ipados-27.0.1-24A446, kernel.defconfig = tb376fc\_defconfig, kernel.archives, kernel.embedded\_components, kernel.prelink \(scripts/emit-tb376fc-prelink.py + regression\_policy\), os\_overrides."ipados-27.0.1-24A446".kernel.prelink.roots \(33 roots including com.apple.filesystems.lifs\), package.defconfig, payload.kernel\_args \(44 tokens, 748 B matching tools/pack.py --mode prod\), three-layer kernel.config\_fragments, four-layer kernel.patch\_series, device\_tree = device:dts/tb376fc.dts, ADT properties, and 11 upstream support components.
- .github/workflows/ci.yml installs host LLVM/Clang, libssl-dev, GNU patch, and dtc \(device-tree-compiler\) to run repository hygiene plus all 88 host verification targets; .github/workflows/porting-record.yml validates porting.toml structure and area ownership.

### Procedure {#configuration-procedure}

- Run python3 -B tools/check\_hygiene.py to verify zero proprietary blobs or machine-specific paths.
- Run ./unixnu fetch sm8735 --out /tmp/unixnu-out -D ../UniXNU-tb376fc, ./unixnu defconfig tb376fc\_defconfig --out /tmp/unixnu-out -D ../UniXNU-tb376fc, ./unixnu status --json --out /tmp/unixnu-out -D ../UniXNU-tb376fc, and ./unixnu build kernel --out /tmp/unixnu-out -D ../UniXNU-tb376fc from a fresh output directory to verify clean-room Format 2 profile resolution, four-layer XNU patch ordering, native arm64e kernel link, and MH\_FILESET prelinking.
- Run python3 -B tools/test.py to execute all 88 host verification targets.
- Run python3 /path/to/UniXNU/scripts/porting-record.py check --device . to validate Format 2 metadata and area ownership.

### Development findings {#configuration-findings}

- Separating --mode prod \(900 B boot-args project gate, 748 B default output\) from --mode verify inside tools/pack.py keeps production images free of debug interfaces while sharing one unified kernel binary.
- Enforcing SPDX headers, binary-magic checks, dense C/C++ byte-array allowlist auditing, and path hygiene in CI \(with explicit GNU patch and dtc host dependencies in .github/workflows/ci.yml\) prevents proprietary firmware, device calibration dumps, patch/DTS regressions, or local host identifiers from entering version control.
- Explicitly declaring kernel.defconfig = tb376fc\_defconfig alongside configs/tb376fc\_defconfig and dts/tb376fc.dts allows ./unixnu fetch, ./unixnu defconfig, ./unixnu status --json, and devicetree.py ADT compilation to succeed in a brand-new --out directory without relying on remembered local state, with 0 duplicate XNU patches and clean sequential application \(initially verified at 104/104 on pure UniXNU@7b12379 and 110/110 with the arm64e 4K arch overlay in reports/format2-profile-report.json prior to adding patch 0023, and currently 105/105 and 111/111 in reports/format2-kernel-build-report.json\).
- Asserting byte-for-byte parity between board.toml payload.kernel\_args \(44 tokens, 748 B\) and tools/pack.py --mode prod inside tests/test\_pack\_and\_codesign.py prevents drift between Format 2 configuration and the production image packer.
- Mapping SoftwareAES, AppleKeyStoreState, and RamBlock through \[kernel.embedded\_components\] to build-tb376fc-kernel-archives.py and setting CONFIG\_XNU\_DETERMINISTIC\_BUILD=y, -ffile-prefix-map, and -Wl,-oso\_prefix,&\#123;tree&\#125;/ in configs/tb376fc\_defconfig allows ./unixnu build kernel to build and prelink TB376FC's 95,731,712 B MH\_FILESET kernelcache bit-identically across independent different-length --out directories \(2x sha256 2c71247d..., 1 missing / 11 stubbed, zero build-path or host-username embeds\).

### Completion criteria {#configuration-completion}

- board.toml, configs/tb376fc\_defconfig, dts/tb376fc.dts, feeds.toml, unixnu.lock, and porting.toml load cleanly in a brand-new --out directory via ./unixnu fetch, ./unixnu defconfig tb376fc\_defconfig, ./unixnu status --json, ./unixnu build kernel, devicetree.py ADT generation, and porting-record.py check.
- All four XNU patch layers apply cleanly without duplicates or conflicts on xnu-12377.121.6 while keeping the 23 device patches compatible with tools/pack.py.
- All tracked non-documentation files map to an owning area and pass check\_hygiene.py.

### Current limits {#configuration-limits}

- Format 2 ./unixnu build kernel and prelink are integrated, while full Android v4 boot.img assembly uses tools/build\_uefi.py and tools/pack.py because TB376FC requires DynamicBoot plus two-pass CLANGDWARF SEC and High-DRAM DXE relocation rather than upstream single-pass BootShim + CLANGPDB firmware.py/bootimg.py.
- Physical UFS boot\_a and boot\_b partitions are 96 MiB \(100,663,296 B\); the monolithic 105.0 MiB \(110,071,808 B\) boot.img embeds the 48 MiB FAT32 ESP for RAM-only fastboot boot within ABL's download buffer.

### Next action {#configuration-next_action}

- Evaluate optional Format 2 runtime/payload integration or preserve tools/pack.py as the dedicated DynamicBoot + High-DRAM DXE boot-image assembler.

### Evidence {#configuration-evidence}

- `source`: [Format 2 board metadata for TB376FC selecting soc\_source = sm8735, defconfig = tb376fc\_defconfig, device:dts/tb376fc.dts, and four-layer kernel patch inheritance.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/board.toml)
- `source`: [Board kernel configuration fragment enabling CONFIG\_XNU\_DETERMINISTIC\_BUILD=y, -ffile-prefix-map, -Wl,-oso\_prefix,&\#123;tree&\#125;/, and all 18 forced TB376FC kernel link inputs over arch, sm8735 SoC, and ipados-27.0.1-24A446 OS fragments.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/configs/tb376fc_defconfig)
- `source`: [Pinned Format 2 SoC feed pointing sm8735 to UniXNU-sm8735-common@5578b83f43352d1ae9fd4be9456e38eb8f5ce2bb.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/feeds.toml)
- `source`: [Initial pre-0023 \(22 device patches\) fresh-output-directory ./unixnu fetch/defconfig/status --json, DTS-to-ADT compilation, and four-layer XNU patch application baseline report \(104/104 on pure UniXNU@7b12379, 110/110 with arm64e 4K arch overlay, 0 duplicates; current 23-patch 105/105 pure-upstream and 111/111 overlay counts verified in reports/format2-kernel-build-report.json\).](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/format2-profile-report.json)
- `source`: [Reusable upstream CI workflow validating board.toml and porting.toml structure and area ownership \(.github/workflows/ci.yml runs repository hygiene and host suites\).](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/.github/workflows/porting-record.yml)
- `host`: [88/88 baseline host verification targets pass \(65 ASan+UBSan driver suites, 11 C11/C++17 header checks, and 12 hygiene, signing, lockfile, and packaging checks\).](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/host-test-report.json)
  Command: <code>python3 -B tools/test.py</code>. Revision: `b927e5fcf6a76b001e3c57ec86f9cea8866d28dc`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Android Bootloader \(ABL\) Linux/Android v4 boot image handoff with flattened device tree \(FDT\) and pre-initialized Dual-DSI GOP framebuffer.
- Freestanding AArch64 DynamicBoot trampoline \(tools/boot\_stub/\) plus companion UEFI SEC \(TB376FCMinimalSec.efi\) and High-DRAM DXE volume \(TB376FC\_MINIMAL\_DXE.fd\) built from uefi-tb376fc.
- Eleven board firmware and sensor-registry inputs listed in proprietary-files.txt \(10 factory firmware blobs with pinned SHA-256 digests plus per-device TBQSHRG1 qsh\_sensor\_registry.bin\).

### Configuration {#firmware-configuration}

- Android v4 boot.img \(110,071,808 B, 4 KiB page-aligned\) embeds DynamicBoot, relocated minimal UEFI SEC + DXE, and a 48 MiB FAT32 ESP carrying EFI/UniXNU/unixnu.toml and kernel payloads.
- proprietary-files.txt pins expected vendor\_a, bluetooth\_a, and persist source paths and SHA-256 digests for GPU, Bluetooth, Novatek touch, Iris 3.3 VPU, Awinic SmartPA ACF, and QSH sensor registry inputs.

### Procedure {#firmware-procedure}

- Build deterministic SEC and DXE outputs from uefi-tb376fc using tools/build\_uefi.py --verify-determinism.
- Pack boot.img with tools/pack.py --uefi-sec TB376FCMinimalSec.efi --uefi-fd TB376FC\_MINIMAL\_DXE.fd.
- Boot in RAM without flashing Android boot partitions via fastboot boot boot-tb376fc-prod.img.

### Development findings {#firmware-findings}

- Relocating the minimal UEFI DXE firmware volume into high DRAM preserves the stock low-DRAM ABL framebuffer and reserved PIL/TZ carveouts across DarwinBoot handoff.
- Normalizing PE/COFF timestamps with GenFw --zero and prefix-mapping compiler paths produces bit-identical SEC \(30,720 B, sha256 654cbb09...\) and DXE FD \(5,242,880 B, sha256 a70213c7...\) across independent build directories.

### Completion criteria {#firmware-completion}

- TB376FC boots the 110,071,808 B Android v4 image end-to-end via RAM-only fastboot boot into XNU and iPadOS 27.0.1 userland while leaving all five Android \_b boot partitions bit-for-bit SHA-256 unchanged.

### Current limits {#firmware-limits}

- Proprietary Qualcomm and OEM firmware files are not redistributed and must be extracted from the user's own TB376FC device or factory package.
- reports/usb-isolation-summary.json records end-to-end RAM boot completion and post-boot partition integrity rather than separate per-stage SEC, DXE, DarwinBoot, or GOP framebuffer trace logs.

### Next action {#firmware-next_action}

- Evaluate optional CLANGPDB build target parity in uefi-tb376fc if integrating with upstream unixnu firmware.py.

### Evidence {#firmware-evidence}

- `source`: [SHA-256 manifest and partition sources for all 11 external TB376FC firmware and sensor-registry inputs.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/proprietary-files.txt)
- `host`: [Embeds deterministic uefi-tb376fc SEC \(30,720 B, sha256 654cbb09...\) and High-DRAM DXE FD \(5,242,880 B, sha256 a70213c7...\) with DynamicBoot into 110,071,808 B boot-tb376fc-prod.img.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/pack-report-prod.json)
  Command: <code>python3 -B tools/pack.py --mode prod</code>. Revision: `b927e5fcf6a76b001e3c57ec86f9cea8866d28dc`.
- `device`: [TB376FC boots boot-tb376fc-prod.img \(pre-externalization sha256 9d2228604764..., rebuilt sha256 54c92db0683a... with uefi-tb376fc d44c89b...\) in RAM to XNU and iPadOS 27.0.1 userland while leaving all five Android \_b boot partitions bit-for-bit SHA-256 unchanged.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/usb-isolation-summary.json)
  Command: <code>fastboot boot boot-tb376fc-prod.img</code>. Revision: `b927e5fcf6a76b001e3c57ec86f9cea8866d28dc`.

## CPU and interrupts {#cpu}

`host-verified`

Components: `ArmDTPlatform`, `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Qualcomm SM8735P 8-core ARMv9 CPU topology \(efficiency cluster 0x03, 5-Big performance cores 0x7C including Cortex-X4 Prime\), GICv3 interrupt controller, 24.0 MHz architectural timer, PSCI CPU\_SUSPEND, and hardware EPSS frequency domains.

### Configuration {#cpu-configuration}

- Boot arguments: tb376fc-epss=1, tb376fc-psci-idle=4, tb376fc-a1-tier=4.
- 32 patched XNU overlays under patches/xnu/0001..0023 implement 4 KiB page support, arm64e PAC/BTI integration, unclamped timer deadlines, S2Idle user-idle timer slop, warm-band 0x83 efficiency-core avoidance for compositor threads, and opt-in deterministic newvers.pl version stamping.

### Procedure {#cpu-procedure}

- Run python3 -B tools/test.py --suite power --suite common to execute test\_epss\_smooth and test\_psci\_deep\_idle under ASan+UBSan.
- Boot --mode verify with tb376fc-perf-trace=1 to capture EPSS frequency domain and Big-core residency telemetry.

### Development findings {#cpu-findings}

- Symmetric 5-Big EPSS governance models efficiency \(1824/1478 MHz\), ThermalCap \(&gt;= 78.0 C, 1401/480 MHz\), cold turbo \(2323 MHz\), and &gt;= 82.5 C hard thermal relief with 80.5 C release hysteresis.
- Unclamped CPU timer deadlines paired with S2Idle timer\_set\_user\_idle\_level\(128\) prevent unnecessary deep-idle timer wakeups when display sleep is active.
- Guarding osfmk/prng/prng\_random.c's early retained-corecrypto bootstrap block with defined\(XNU\_SOURCE\_CORECRYPTO14\) \|\| defined\(XNU\_M4\_RETAINED\_CRYPTO\) in patches/xnu/0007-prng-retained-corecrypto-guard.patch keeps source\_corecrypto14\_original and source\_corecrypto14\_start\_once available under CONFIG\_XNU\_CRYPTO\_BOOTSTRAP="prelinked" \(-UXNU\_SOURCE\_CORECRYPTO14\) without pulling libcorecrypto\_kernel\_noasm-namespaced.a into the native kernel while preserving identical preprocessed output and line numbers in tools/pack.py.
- Adding opt-in XNU\_DETERMINISTIC\_BUILD=1 stamping \(plus KERNEL\_BUILDER override support\) to config/newvers.pl in patches/xnu/0023-config-newvers-deterministic-stamp.patch eliminates wall-clock timestamps, host usernames, and OBJROOT path drift from XNU's version.o without altering legacy tools/pack.py overlay builds.

### Completion criteria {#cpu-completion}

- EPSS thermal/frequency state machine, PSCI deep-idle timer-slop logic, and 32 XNU arm64e overlays pass host ASan+UBSan suites and link with 0 unresolved symbols.

### Current limits {#cpu-limits}

- System standby uses coordinated S2Idle with PSCI CPU\_SUSPEND rather than S3 suspend-to-RAM; a revision-pinned hardware EPSS/CPU soak JSON log is not yet archived under reports/.

### Next action {#cpu-next_action}

- Archive a sanitized revision-pinned CPU/EPSS thermal soak report under reports/ to promote this area to device-verified.

### Evidence {#cpu-evidence}

- `source`: [Symmetric 5-Big EPSS frequency and thermal relief governor implementation.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/drivers/power/Tb376fcEpssSmooth.cpp)
- `host`: [All 9 Tb376fcEpssSmooth suites \(test\_epss\_smooth\) in power and test\_psci\_deep\_idle in common pass under ASan+UBSan.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/host-test-report.json)
  Command: <code>python3 -B tools/test.py</code>. Revision: `b927e5fcf6a76b001e3c57ec86f9cea8866d28dc`.

## Memory and DMA {#memory}

`host-verified`

### Hardware and dependencies {#memory-inputs}

- 12 GiB LPDDR5X DRAM map handed off via ABL FDT, PIL/TZ/display reserved carveouts, apps\_smmu and lpass\_smmu ARM SMMUv500 context banks, and late OSMetaClass registration table.

### Configuration {#memory-configuration}

- Tb376fcQcomIpcSmmu manages bottom-up IOVA allocation, quarantine TLB synchronization, SMEM/GLINK/SMP2P/QMI transport, and TZ PAS remoteproc bring-up.
- NativeAdrenoPool enforces 100% zero-initialized GPU page grants, 64 disjoint per-client SMMU VA windows, iova0 rejection, and a utility-priority \(pri=20\) touch-deferred background scrubber.

### Procedure {#memory-procedure}

- Run python3 -B tools/test.py --suite common --suite gpu to verify SMMU, page-table pool, coherence, guard, and swap suites.

### Development findings {#memory-findings}

- Deferring background GPU pool zeroing for 500 ms after active touch input \(with a 128 MiB emergency watermark\) prevents page-scrub worker preemption of compositor threads.
- Stripping \_\_DATA,\_\_mod\_init\_func from all C++ driver objects and invoking initializers deterministically in Tb376fcLateRegistration.cpp eliminates metaclass ordering panics against retained Apple kexts.
- Declaring the 5 GiB contiguous High-DRAM handoff range \(memory@8c0000000\) alongside all 36 firmware/PIL/display reserved-memory carveouts in dts/tb376fc.dts satisfies upstream devicetree.py single-range ADT validation while documenting the full physical DRAM layout.

### Completion criteria {#memory-completion}

- SMMU context mapping, TLB quarantine, cross-PID zeroed GPU page pooling, swap cooldown guard, and kernel Mach-O segment budgets pass host ASan+UBSan and link checks.

### Current limits {#memory-limits}

- Kernel Mach-O layout budgets must remain below \_\_DATA &lt; 0x1e8000 \(actual 0x1e0000\) and \_\_TEXT\_EXEC + \_\_KLD &lt;= 0xb90000 \(actual 0xb58000\) for the 24A446 fileset.

### Next action {#memory-next_action}

- Archive a sanitized revision-pinned multi-subsystem SMMU soak report under reports/ to promote this area to device-verified.

### Evidence {#memory-evidence}

- `source`: [Board device tree declaring the 5 GiB High-DRAM handoff bank \(memory@8c0000000\), 17 secondary DRAM banks, reserved-memory carveouts, and enabled SM8735P nodes.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/dts/tb376fc.dts)
- `source`: [Shared Qualcomm SMMU context bank mapping, quarantine TLB sync, GLINK/SMEM, and TZ PAS implementation.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/drivers/common/Tb376fcQcomIpcSmmu.cpp)
- `host`: [test\_qcom\_ipc\_smmu \(23/23\) and test\_native\_swap\_guard in common plus test\_gpu\_pool, test\_gpu\_ptpool, test\_gpu\_coherence, and test\_gpu\_guard in gpu pass.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/host-test-report.json)
  Command: <code>python3 -B tools/test.py</code>. Revision: `b927e5fcf6a76b001e3c57ec86f9cea8866d28dc`.

## Storage and root {#storage}

`device-verified`

Components: `VerifiedRoot`, `RamBlock`, `SoftwareAES`, `AppleKeyStoreState`.

### Hardware and dependencies {#storage-inputs}

- Qualcomm UFS 4.0 host controller \(QD=8 UTRD, AHIT link power management\), signed SHNGEXT1/SHNGDAT1/SHNGFW01 VerifiedRoot manifests, Qualcomm SDCC2 microSD controller, and retained apfs/lifs kexts.

### Configuration {#storage-configuration}

- Boot arguments: tb376fc-ufs-data=1, tb376fc-ufs-ahit=1, tb376fc-swap=1, tb376fc-sdcard=2, -apfs\_shared\_datavolume.
- Custom VerifiedRoot trust anchors can be compiled cleanly via --ufs-trust-anchors without dirtying the repository tree.

### Procedure {#storage-procedure}

- Run python3 -B tools/test.py --suite storage --suite common --suite connectivity/sdcard to execute UFS LBA write-firewall, NVRAM/COW persistence, warm LaunchServices stamp, and SDHC hotplug assertions.
- Verify root container integrity and 5/5 Android \_b partition SHA-256 invariance before and after live RAM boots on TB376FC.

### Development findings {#storage-findings}

- Hardware LBA firewalling restricts all UFS write commands strictly to the authenticated SHNGDAT1 Data container extent list while keeping SystemOS, Cache, and Android \_b partitions read-only.
- Preserving the NGPUADD2 extraction stamp when all extracted files already match on disk \(wr=0 -&gt; ngpu\_mm=0\) avoids unnecessary LaunchServices cache invalidation across warm boots.

### Completion criteria {#storage-completion}

- TB376FC boots via RAM-only fastboot boot and preserves all five Android \_b boot-partition SHA-256 digests and immutable unixnu-root.bin container integrity across prod and verify runs; UFS LBA write-firewall, NVRAM/COW persistence, and SDCC2 microSD suites pass host verification.

### Current limits {#storage-limits}

- Hardware SEP keybags are absent on SM8735P \(handled via AppleKeyStoreState + SoftwareAES\); dedicated APFS SystemOS/Data mount telemetry, cross-reboot COW write-persistence logs, and physical microSD card-mount logs are not yet separately archived under reports/.

### Next action {#storage-next_action}

- Add sanitized live APFS Data persistence and microSD hotplug block-read reports under reports/.

### Evidence {#storage-evidence}

- `host`: [10/10 test\_ufs\_storage suites and 4/4 test\_nvram\_cow\_persist suites in storage, test\_warm\_ls\_stamp in common, and 9/9 test\_sdcard suites in connectivity/sdcard pass.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/host-test-report.json)
  Command: <code>python3 -B tools/test.py</code>. Revision: `b927e5fcf6a76b001e3c57ec86f9cea8866d28dc`.
- `device`: [TB376FC boots boot-tb376fc-prod.img \(pre-externalization sha256 9d2228604764..., rebuilt sha256 54c92db0683a...\) via RAM-only fastboot boot and preserves all five Android \_b boot-partition SHA-256 digests plus immutable unixnu-root.bin container integrity \(root\_container\_intact=true\).](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/usb-isolation-summary.json)
  Command: <code>fastboot boot boot-tb376fc-prod.img</code>. Revision: `b927e5fcf6a76b001e3c57ec86f9cea8866d28dc`.

## Display {#display}

`host-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- Qualcomm DPU 12.0.3 display controller, 13.0-inch 3504x2190 Dual-DSI NT36536 LCD panel \(60/120 Hz ProMotion, 12-bit DCS backlight\), QSEED4 rev 0x3004 scaler, and QMP v420 USB-C DisplayPort Alt-Mode PHY on INTF\_0.

### Configuration {#display-configuration}

- Boot arguments: vsync=120, fb-bgra=1, tb376fc-dfps=120, tb376fc-promotion=1, tb376fc-dpu-early=1, tb376fc-disp-sync=1, tb376fc-dp=3, tb376fc-dp-pm=1, tb376fc-dp-audio=2, tb376fc-dp-aud-ladder=1.

### Procedure {#display-procedure}

- Run python3 -B tools/test.py --suite display/dpu --suite display/dp --suite power --suite common --suite hygiene to execute all internal DPU, external DisplayPort, backlight, and UI identity suites.

### Development findings {#display-findings}

- Pairing DPU per-surface pacing \(tb376fc-dpu-early=1\) and IOMobileFramebuffer doSwapInfoNotify VBlank feedback with the shown\_surf-IOVA-aware KMD VBlank latch guard prevents front-buffer scanout hazards without blocking triple-buffered 120 Hz submits.
- Aligning backboardd DisplayTimings to 2 quanta and synchronizing SpringBoard CAPresentationModifierGroup Phase-1 commits coordinates client-server swap timing.

### Completion criteria {#display-completion}

- Internal 3504x2190 Dual-DSI pacing, ProMotion ramp, ULPS, linear PCC color, QSEED4 scaling, backlight soft-ramp, and external USB-C DP Alt-Mode link/EDID/audio state machines pass all host ASan+UBSan suites.

### Current limits {#display-limits}

- Internal 144 Hz panel mode, HDR/EDR, HDCP, DisplayPort MST, and MaxNumLayers &gt; 1 are not enabled; a sanitized revision-pinned FBCAP001 and DP Alt-Mode hardware capture report is not yet archived under reports/.

### Next action {#display-next_action}

- Archive sanitized FBCAP001 internal scanout and 4K60 DisplayPort Alt-Mode verification reports under reports/ to promote this area to device-verified.

### Evidence {#display-evidence}

- `source`: [DPU 12.0.3 external DisplayPort Alt-Mode, EDID/DisplayID, HBR3..RBR link training, and DP Audio implementation.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/drivers/display/dp/Tb376fcDpAltMode.cpp)
- `host`: [All 7 display/dpu suites, 2 display/dp suites, test\_backlight in power, test\_ui\_identity\_and\_ext\_disp in common, and test\_ext\_disp\_pack\_guard in hygiene pass.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/host-test-report.json)
  Command: <code>python3 -B tools/test.py</code>. Revision: `b927e5fcf6a76b001e3c57ec86f9cea8866d28dc`.

## Input {#input}

`host-verified`

Components: `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- Novatek NT36536 SPI TDDI 10-finger touch controller with AP501U active stylus protocol and LPWG tap-to-wake, PMK8550 SPMI PON power/volume keys, Qualcomm Sensor Hub \(QSH\) IMU and ALS/color sensors, and GPIO 135 Hall smart-cover sensor.

### Configuration {#input-configuration}

- Boot arguments: tb376fc-touch=1, tb376fc-touch-lpwg=1, tb376fc-stylus=1.
- HID vtable bindings are generated deterministically by tools/abi\_gen.py from tools/abi/ipados-27.0.1-24A446/hid-device.json.

### Procedure {#input-procedure}

- Run python3 -B tools/test.py --suite input --suite sensors to execute all 8 touch, stylus, LPWG, SPMI key, IMU, ALS, and Hall sensor ASan+UBSan test suites.

### Development findings {#input-findings}

- Lock-free finger-down signaling from the Novatek SPI IRQ path wakes ProMotion from 60 Hz to 120 Hz and boosts EPSS/GPU clocks ahead of userspace HID dispatch.
- Throttling QSH IMU diagnostic setProperty\(\) updates from 20 Hz to 1 Hz and GPIO136 DRI polling when idle avoids IORegistry wake churn during S2Idle, while externalizing QSH sensor configs and unit-specific factory calibration into TBQSHRG1 qsh\_sensor\_registry.bin \(tools/extract\_sensor\_registry.py\) keeps per-unit calibration out of version control.

### Completion criteria {#input-completion}

- 10-finger multi-touch, AP501U stylus tilt/pressure/hover/buttons, LPWG tap-to-wake, SPMI power/volume keys, QSH IMU/ALS, and Hall cover state machines pass all host ASan+UBSan suites.

### Current limits {#input-limits}

- Pogo-pin keyboard/trackpad bridge code in drivers/sensors/ has not been tested on a physical pogo accessory; sanitized revision-pinned touch/sensor hardware logs are not yet archived under reports/.

### Next action {#input-next_action}

- Archive a sanitized revision-pinned touch/stylus/LPWG and QSH sensor hardware log under reports/ to promote this area to device-verified.

### Evidence {#input-evidence}

- `source`: [Novatek NT36536 SPI TDDI multi-touch, AP501U stylus, and LPWG tap-to-wake driver.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/drivers/input/touch/Tb376fcNovatekTouch.cpp)
- `host`: [All 5 input suites \(test\_multitouch, test\_tap\_wake, test\_stylus, test\_tddi\_lpwg, test\_spmi\_keys\) and 3 sensor suites \(test\_imu, test\_als\_color, test\_sensors\_peripherals\) pass.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/host-test-report.json)
  Command: <code>python3 -B tools/test.py</code>. Revision: `b927e5fcf6a76b001e3c57ec86f9cea8866d28dc`.

## GPU {#gpu}

`host-verified`

Components: `AdrenoPM4`.

### Hardware and dependencies {#gpu-inputs}

- Qualcomm Adreno 825 \(Gen8.6.0\) GPU, GMU CM3 power controller, TZ PAS\_ID=13 Zap shader, gpu\_gmu.bin/gpu\_sqe.fw/gpu\_aqe.fw/gpu\_zap.mbn firmware, and retained 24A446 IOGPUFamily.
- Userspace translation stack: NativeAdrenoMetal \(patches/adreno-metal/0001..0022\), metal2vulkan-runtime@87a869f7fc4b \(patches/metal2vulkan/0001..0004\), and Mesa Turnip@85fda3b36405 \(patches/turnip/0001..0011\).

### Configuration {#gpu-configuration}

- Boot arguments: tb376fc-gpu-ifpc=2, tb376fc-gpu-cam-pace=1, tum=n.
- Adreno 825 Turnip configures Color CCU EIGHTH \(1,440 KiB usable GMEM\), exact-height linear RT GMEM with 3520x96 1x23 wide horizontal-stripe tiling plus 2-row bottom split, and TILE6\_3 + UBWC 5.0.

### Procedure {#gpu-procedure}

- Run python3 -B tools/test.py --suite gpu --suite tools to execute all 15 KMD, NativeAdrenoMetal, and Turnip ASan+UBSan suites plus the Rust bridge builder self-test.
- Build libNativeMetalBridge\_pac.a via tools/build\_rust\_bridge.py and gpuaddon.bin + trustcache.bin via tools/build\_gpu\_addon.py --verify-determinism.

### Development findings {#gpu-findings}

- Single-RB0 dependency-preserving software priority scheduling avoids Gen8.6.0 multi-RB preemption context-record memory overhead \(24.6-49.2 MiB\) while prioritizing compositor submissions.
- Coherent Normal-NC/OSH scanout marking \(tb376fc\_a825\_mark\_dpu\_scanout\_pa\) eliminates redundant 0x7102 CPU cache-clean flushes, and exact-height 3520x96 wide-stripe GMEM tiling handles 2190%4==2 render targets without OverCopy.

### Completion criteria {#gpu-completion}

- All 15 Adreno 825 KMD, NativeAdrenoMetal, and Turnip host ASan+UBSan suites pass, and deterministic GPU addon payloads pack cleanly into the 110,071,808 B production image.

### Current limits {#gpu-limits}

- Hardware ray tracing, mesh shaders, Metal 3 sparse textures, and hardware multi-RB preemption are unsupported; a sanitized revision-pinned 120 Hz PRF1 GPU benchmark summary is not yet archived under reports/.

### Next action {#gpu-next_action}

- Archive a sanitized revision-pinned 120 Hz PRF1 GPU benchmark and thermal soak JSON summary under reports/ to promote this area to device-verified.

### Evidence {#gpu-evidence}

- `source`: [Deterministic arm64e Rust Metal2Vulkan bridge builder pinned via tools/policies/Cargo.bridge.lock.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/tools/build_rust_bridge.py)
- `host`: [All 15 GPU ASan+UBSan suites \(including 25 upstream GPU addon suites\) and test\_build\_rust\_bridge lockfile/patch self-tests pass.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/host-test-report.json)
  Command: <code>python3 -B tools/test.py</code>. Revision: `b927e5fcf6a76b001e3c57ec86f9cea8866d28dc`.

## Network {#network}

`device-verified`

### Hardware and dependencies {#network-inputs}

- Qualcomm WCN7750 Wi-Fi \(WPSS PAS, QMI/QRTR/CE/HTC/WMI/SRNG\) and Bluetooth \(GENI UART HCI + ornbtfw10.tlv/ornnv10.bin\), and Synopsys DWC3 USB3/USB2 dual-role controller with QMP Combo PHY and UCSI v2 GLINK mux.

### Configuration {#network-configuration}

- Boot arguments: tb376fc-wifi=2, tb376fc-wifi-settings=1, tb376fc-wifi-ps=3, tb376fc-bt=1, tb376fc-bt-settings=1, tb376fc-bt-pen-snoop=1, tb376fc-usb-ncm=1, tb376fc-usb-vbus-track=1, tb376fc-otg-host=2 \(plus tb376fc-usb-dbg=1 in --mode verify only\).
- In --mode prod, Tb376fcDwc3Config::enableDebugInterface defaults fail-closed to false, exposing a 3-interface CDC-NCM layout \(IF 0..2, 103 B HS\) with Bulk debug endpoints 0x02/0x82 omitted and unconfigured \(DALEPENA=0x8F\).

### Procedure {#network-procedure}

- Run python3 -B tools/test.py --suite connectivity/wifi --suite connectivity/bt --suite connectivity/usb to execute all 15 wireless and USB ASan+UBSan suites.
- Verify --mode prod 3-interface enumeration, wake/replug NCM recovery, and --mode verify 4-interface TDBG + PRF1 + NCM coexistence on TB376FC hardware.

### Development findings {#network-findings}

- Tracking Tb376fcDwc3Engine::configGeneration in Tb376fcUsbNcmEngine::boundConfigGen ensures Bulk OUT 0x01 RX transfers re-arm reliably across same-tick USB bus resets and physical cable replugs.
- Extending unassociated Wi-Fi background scan TTL to 180 s with a 5 s active-touch deferral gate prevents RF scan stalls during touch interaction while keeping interactive Settings scans immediate.

### Completion criteria {#network-completion}

- DWC3 USB 2.0 production 3-interface isolation, CDC-NCM wake/replug recovery, and verification 4-interface TDBG/PRF1/NCM coexistence are device-verified in reports/usb-isolation-summary.json; WCN7750 Wi-Fi, Bluetooth + BlueTool, and USB-OTG pass all 15 host ASan+UBSan suites.

### Current limits {#network-limits}

- 6 GHz Wi-Fi, 802.11be MLO, 802.1X Enterprise, Personal Hotspot, AWDL/Continuity, USB Audio Class, UVC webcams, and USB Ethernet host adapters are unsupported.
- Physical USB 3.x SuperSpeed enumeration, Windows CDC-NCM interoperability, and revision-pinned WCN7750 Wi-Fi/BT hardware capture logs under reports/ remain pending.

### Next action {#network-next_action}

- Capture sanitized live WCN7750 Wi-Fi/BT association logs and run USB 3.x SuperSpeed and Windows CDC-NCM interoperability tests.

### Evidence {#network-evidence}

- `host`: [All 6 Wi-Fi suites, 5 Bluetooth suites, and 4 USB suites \(test\_usb\_net\_dbg 17/17, test\_usb\_vbus 1264/1264, test\_usb\_otg, test\_usb\_vbus\_c11\) pass.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/host-test-report.json)
  Command: <code>python3 -B tools/test.py</code>. Revision: `b927e5fcf6a76b001e3c57ec86f9cea8866d28dc`.
- `device`: [15/15 live-hardware USB checks pass on TB376FC at 480 Mbps: prod 3-IF 103 B isolation across initial boot and cable replug \(devnum 110-&gt;111\), wake and replug NCM recovery, verify 4-IF 126 B DALEPENA=0xbf with 21/21 complete 68,800 B PRF1 pulls and 56/56 successful ICMP pings \(16 direct single-pull temporal overlaps\), and S2Idle ncm\_gate=1 wake recovery in 184.81 ms.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/usb-isolation-summary.json)
  Command: <code>fastboot boot boot-tb376fc-prod.img</code>. Revision: `b927e5fcf6a76b001e3c57ec86f9cea8866d28dc`.

## cellular {#cellular}

`not-applicable`

### Hardware and dependencies {#cellular-inputs}

- Lenovo Xiaoxin Pad Pro 13 \(TB376FC\) is a Wi-Fi-only tablet SKU without a cellular baseband modem, RF front-end, or SIM slot.

### Configuration {#cellular-configuration}

- No cellular baseband, QMI modem, or IPA/QMAP components are selected in board.toml.

### Procedure {#cellular-procedure}

- Confirm Wi-Fi-only hardware inventory in board.toml and docs/hardware-matrix.md.

### Development findings {#cellular-findings}

- UniXNU-sm8735-common covers both SM8735 \(TUNA\) and the AP-only Wi-Fi tablet variant SM8735P \(TUNAP, soc\_id = 694\); TB376FC exposes WPSS \(WCN7750 Wi-Fi/BT\), ADSP, CDSP/VPU, and GPU PAS remoteprocs only, with no MPSS cellular subsystem populated.

### Completion criteria {#cellular-completion}

- Marked not-applicable for Wi-Fi-only tablet hardware.

### Current limits {#cellular-limits}

- Cellular voice, SMS, mobile data, and GPS/GNSS hardware blocks are absent on TB376FC.

### Next action {#cellular-next_action}

- None; hardware block is absent on this board.

### Evidence {#cellular-evidence}

Collect evidence using the next action.

## Audio {#audio}

`host-verified`

### Hardware and dependencies {#audio-inputs}

- Qualcomm ADSP remoteproc \(dtb\_pas=36 -&gt; adsp\_pas=1\), SMEM/GLINK adsp\_apps transport, AudioReach SPF/GPR graph service, 4x AW88461 SmartPA speaker amplifiers with factory ACF calibration, and WCD939x SoundWire dual microphones.

### Configuration {#audio-configuration}

- Boot arguments: tb376fc-audio=1, tb376fc-mic=1, tb376fc-audio-delay-ms=8500 \(plus tb376fc-audio-hw-mute=1 enforced in --mode verify and rejected in --mode prod\).
- IOAudio2Device PAC vtable bindings are generated from tools/abi/ipados-27.0.1-24A446/ioaudio2.json.

### Procedure {#audio-procedure}

- Run python3 -B tools/test.py --suite audio to execute all 19 speaker RX suites and 9 microphone TX suites.

### Development findings {#audio-findings}

- Multiplexing Speaker RX \(0x2001\), Microphone TX \(0x2002\), and DisplayPort Audio \(0x2005\) over one ADSP GLINK session with dedicated Audio RPMh stream hold prevents screen-off microphone drops and wake storms.
- Silent-default boot initialization, externalized aw882xx\_acf.bin SmartPA profile loading \(SHNGFW01 first, --firmware-dir libtb376fc\_external\_blobs.a fallback, weak 0 B in-repo default\), partial Phase-1 AW88461 PWDN rollback, and idle SPF safety-net quiesce prevent startup speaker pops and idle power drain.

### Completion criteria {#audio-completion}

- 4-channel speaker RX orientation matrix, AW88461 SmartPA state machine, and WCD939x dual-mic TX AudioReach SPF graph lifecycle pass all 28 host ASan+UBSan sub-suites.

### Current limits {#audio-limits}

- Always-on DSP wake-word / Voice Trigger is not implemented; a sanitized revision-pinned audio playback/capture hardware log is not yet archived under reports/.

### Next action {#audio-next_action}

- Archive a sanitized revision-pinned speaker RX and dual-mic TX hardware verification log under reports/ to promote this area to device-verified.

### Evidence {#audio-evidence}

- `source`: [ADSP AudioReach SPF/GPR quad-speaker RX, AW88461 SmartPA, and dual-mic TX driver.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/drivers/audio/Tb376fcAudio.cpp)
- `host`: [19/19 test\_audio speaker RX suites and 9/9 test\_mic\_tx WCD939x dual-mic TX suites pass under ASan+UBSan.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/host-test-report.json)
  Command: <code>python3 -B tools/test.py</code>. Revision: `b927e5fcf6a76b001e3c57ec86f9cea8866d28dc`.

## Power {#power}

`host-verified`

### Hardware and dependencies {#power-inputs}

- PMK8550 SPMI PMIC \(QBG smart battery telemetry, ripple-safe RTC, PON\), ADSP battery-manager GLINK service, GMU HFI Mode 2 CX slumber, and coordinated S2Idle subsystem hooks.

### Configuration {#power-configuration}

- Boot arguments: tb376fc-chg-ctrl=0 \(autonomous PMIC charging with read-only OS telemetry\), tb376fc-a1-tier=4, tb376fc-psci-idle=4.
- --mode prod strips tb376fc-standby-log so SmartBattery S2Idle poll backoff \(5 s plugged / 15 s unplugged with immediate USB-edge wake\) runs unhindered.

### Procedure {#power-procedure}

- Run python3 -B tools/test.py --suite power to execute all 14 SmartBattery RO-firewall/QBG suites and 5 RTC/backlight suites.

### Development findings {#power-findings}

- Coalescing IOPMPowerSource::updateStatus\(\) to 30 s awake / 60 s S2Idle \(with immediate publish on state, SoC, or &gt;=1 C delta\) and parking idle peripheral workers at 0 Hz minimizes S2Idle wakeups.

### Completion criteria {#power-completion}

- PMK8550 read-only SPMI allowlist, QBG battery telemetry decoding, ADSP battery-manager firewall, and ripple-safe RTC pass all host ASan+UBSan suites.

### Current limits {#power-limits}

- Host-writable charge-limit control remains disabled by default \(tb376fc-chg-ctrl=0 read-only safety firewall\); a standalone revision-pinned battery/RTC soak report is not yet archived under reports/ \(USB S2Idle sleep/wake transitions are logged in reports/usb-isolation-summary.json\).

### Next action {#power-next_action}

- Archive a sanitized revision-pinned SmartBattery telemetry and unplugged S2Idle soak report under reports/ to promote this area to device-verified.

### Evidence {#power-evidence}

- `source`: [PMK8550 QBG smart battery telemetry, read-only charging firewall, and S2Idle poll backoff implementation.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/drivers/power/Tb376fcSmartBattery.cpp)
- `host`: [14/14 test\_smart\_battery suites and 5/5 test\_backlight PMK8550 RTC/DCS suites pass under ASan+UBSan.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/host-test-report.json)
  Command: <code>python3 -B tools/test.py</code>. Revision: `b927e5fcf6a76b001e3c57ec86f9cea8866d28dc`.

## camera {#camera}

`host-verified`

### Hardware and dependencies {#camera-inputs}

- Qualcomm Spectra CAMSS \(CSIPHY/CSI/IFE/CCI\), rear OV13B10 4K sensor \(3840x2160\) with GT9772 VCM voice-coil autofocus actuator, front GC08A8 sensor \(1632x1224\), and iPadOS 27 CoreMediaIO framework.

### Configuration {#camera-configuration}

- Boot argument: tb376fc-cam=7.
- Userspace UVCAssistant CMIOExtensionProvider \(Adreno 825 Metal GPU ISP demosaic for 420v and 420f with BT.709 color metadata and reproducible AIR64 metallib\) paired with H6ISP.mediacapture.

### Procedure {#camera-procedure}

- Run python3 -B tools/test.py --suite camera to verify 11 kernel suites, 28 extension suites, and canonical AIR64 metallib equivalence.

### Development findings {#camera-findings}

- Offloading Bayer demosaic and YCbCr 420v/420f conversion to Adreno 825 Metal compute shaders achieves 0-LSB parity against reference C++ demosaic.
- OOM-safe live format-switch pool rollback and kIOReturnAborted S2Idle sleep-abort hooks prevent DMA buffer leaks across session switches.

### Completion criteria {#camera-completion}

- Spectra CAMSS kernel pipeline, UVCAssistant Metal ISP extension, AIR64 metallib IR equivalence, and 4K-signed NGPUADD2 packaging pass all host ASan+UBSan and packaging checks.

### Current limits {#camera-limits}

- TB376FC has no rear LED flash; ANE-dependent effects \(Portrait, Studio Light, Center Stage\) and RAW DNG capture are unsupported; a sanitized revision-pinned camera capture report is not yet archived under reports/.

### Next action {#camera-next_action}

- Archive a sanitized revision-pinned rear 4K CAF and front camera capture verification report under reports/ to promote this area to device-verified.

### Evidence {#camera-evidence}

- `source`: [Qualcomm Spectra CAMSS dual-sensor kernel driver with GT9772 VCM CAF and S2Idle sleep abort.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/drivers/camera/kernel/Tb376fcCameraCore.cpp)
- `host`: [11/11 test\_camera\_kernel suites, 28/28 test\_camera\_ext suites, and check\_camera\_metallib MTLB v2.8 IR equivalence pass.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/host-test-report.json)
  Command: <code>python3 -B tools/test.py</code>. Revision: `b927e5fcf6a76b001e3c57ec86f9cea8866d28dc`.

## video {#video}

`host-verified`

### Hardware and dependencies {#video-inputs}

- Qualcomm Iris 3.3 / Venus VPU30 hardware video decoder \(PAS\_ID=9, vpu30\_2v.mbn, VIDEO\_CC\_PLL0 Lucid Evo 576 MHz, SMMU CB12\) and iPadOS 27 VideoToolbox plug-in host.

### Configuration {#video-configuration}

- Boot arguments: tb376fc-vpu=2, tb376fc-vpu-idle=1.
- tools/pack.py bundles vpu30\_2v.mbn into NGPUADD2 usr/local/share/vpu30\_2v.mbn and 4K-signs videodecoders/H8.videodecoder.

### Procedure {#video-procedure}

- Run python3 -B tools/test.py --suite video --suite power to run all 19 kernel VPU suites, 17 H8.videodecoder VideoToolbox suites, and VPU packaging checks.

### Development findings {#video-findings}

- Dynamic 4-to-20-slot DPB reuse, HFI\_PROP\_CROP\_OFFSETS 1920x1080 display cropping, and heap-allocated HFI runtime buffers \(reclaiming 20.9 KiB kernel BSS\) fit within 24A446 \_\_DATA limits.
- Quarantining orphaned client DMA descriptors in Tb376fcVpuOrphanDmaPool until deferred VPU hardware quiesce/reset prevents SMMU use-after-free faults when userland sessions close mid-decode.

### Completion criteria {#video-completion}

- Iris 3.3 HFI/PAS/SMMU state machine, orphan DMA quarantine, H8.videodecoder SPS/PPS/VPS validation, and NGPUADD2 vpu30\_2v.mbn packaging pass all 37 host verification suites.

### Current limits {#video-limits}

- 10-bit/HDR profiles, VP9, AV1, and hardware video encoding \(VTCompressionSession\) are rejected cleanly by H8.videodecoder; a sanitized revision-pinned VPU decode hardware log is not yet archived under reports/.

### Next action {#video-next_action}

- Archive a sanitized revision-pinned H.264/HEVC VideoToolbox hardware decode report under reports/ to promote this area to device-verified.

### Evidence {#video-evidence}

- `source`: [Iris 3.3 / Venus VPU30 8-bit H.264/HEVC kernel decoder with dynamic 4..20 DPB slots and orphan DMA quarantine.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/drivers/power/Tb376fcVpu.cpp)
- `host`: [19/19 test\_vpu kernel ASan+UBSan suites in power plus 17/17 test\_vpu\_vt ASan+UBSan suites and test\_vpu\_vt\_pack packaging checks in video pass.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/host-test-report.json)
  Command: <code>python3 -B tools/test.py</code>. Revision: `b927e5fcf6a76b001e3c57ec86f9cea8866d28dc`.

## Image assembly {#packaging}

`device-verified`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- Decompressed stock 24A446 MH\_FILESET kernelcache, static and system TrustCaches, TB376FC stock Android v4 boot.img header template, base ADT, VerifiedRoot partition manifests, and optional 24A446 App Cryptex overlay.

### Configuration {#packaging-configuration}

- tools/abi\_gen.py emits arm64e PAC/BTI stubs for 5 retained kext families \(hid-device, legacy-display, ioaudio2, iogpu, software-aes\).
- tools/pack.py enforces prelink-regression.json \(1 missing / 11 stubbed, 0 new missing\), Mach-O section budgets, 4 KiB-page ad-hoc signing \(tools/codesign4k.py\), 3-module v2 TrustCache merging, 900 B --mode prod boot-args gate, and final binary hygiene scanning.
- scripts/build-tb376fc-kernel-archives.py, scripts/build-tb376fc-fileset-reference.py, and scripts/emit-tb376fc-prelink.py bridge tools/abi\_gen.py, tools/build.py, and tools/retained\_emit.py into Format 2 ./unixnu build kernel and ./unixnu build prelink.

### Procedure {#packaging-procedure}

- Run python3 -B tools/test.py --suite tools to verify 4K ad-hoc signing, prelink policy, pack gates, Format 2 metadata/kernel\_args/archive parity, and App Cryptex addon generation.
- Run scripts/package.sh --os 27 --no-deps --check --out /tmp/unixnu-out \(after ./unixnu fetch sm8735\) to verify Format 2 release preflight and XNU patch ordering.
- Run ./unixnu build kernel -D ../UniXNU-tb376fc --out /tmp/unixnu-out --kernelcache /path/to/kernelcache.decompressed \(with UNIXNU\_FIRMWARE\_DIR and UNIXNU\_ASSETS\_DIR staged\) to build and prelink out/.../kernel/kernel.macho.
- Cross-compile all 18 components with python3 -B tools/build.py --verify-determinism.
- Pack deterministic production or verification images with python3 -B tools/pack.py --mode prod \(or --mode verify\), passing --unixnu-out /tmp/unixnu-out \(or --xnu-obj-dir\) when consuming an external Format 2 build directory.

### Development findings {#packaging-findings}

- Partitioning read-only firmware across \_\_TEXT,\_\_const \(GPU + touch\), \_\_TEXT\_EXEC,\_\_const \(Bluetooth\), and \_\_DATA\_CONST,\_\_const \(VerifiedRoot manifests\) plus packing vpu30\_2v.mbn into NGPUADD2 leaves 32 KiB \_\_DATA \(0x1e0000 &lt; 0x1e8000\) and 224 KiB \_\_TEXT\_EXEC \(0xb54000..0xb58000 &lt;= 0xb90000\) link headroom in tools/pack.py \(176 KiB \_\_TEXT\_EXEC+\_\_KLD margin at 0xb64000 &lt;= 0xb90000 and identical 0x1e0000 \_\_DATA under ./unixnu build kernel\).
- Two independent clean builds of tools/pack.py --mode prod against the unpatched legacy XNU tree emit bit-for-bit identical 110,071,808 B boot.img outputs \(sha256 54c92db0683a90bc47dbe173f8ab6f58140a69d540ddfd24b8f622b2dbfe9ed8\) with 748 B boot-args \(152 B below the 900 B prod gate, 275 B below XNU's 1023 B limit\) and 12.79 MiB FAT32 ESP free space, while tools/pack.py --unixnu-out also packs cleanly from a 111-patch Format 2 XNU tree and rejects partial-patch or ambiguous multi-tree directories.
- Copying upstream templates/package.sh unchanged to scripts/package.sh and pairing \[package.defconfig\] with scripts/policies/ipados-27.0.1-24A446/tb376fc-prelink-regression.json allows scripts/package.sh --os 27 --no-deps --check to complete deps, preflight, and patch planning in a clean-room --out directory.
- Building the RELEASE --lto comparison kernel from an isolated upstream XNU source copy prior to device:patches/xnu/series preserves stock 24A446 \_\_DATA VFS descriptor ordering \(15,288 paired functions, 973 paired data slots\), and combining patches/xnu/0023-config-newvers-deterministic-stamp.patch \(CONFIG\_XNU\_DETERMINISTIC\_BUILD=y\) with -ffile-prefix-map and -Wl,-oso\_prefix,&\#123;tree&\#125;/ yields 100% bit-for-bit identical 95,731,712 B kernel.macho outputs \(sha256 2c71247d...\) and 110,071,808 B Format 2 tools/pack.py --mode prod images \(sha256 c5f97834...\) across independent different-length --out directories and timestamps while preserving bit-exact legacy production baseline parity \(sha256 54c92db0683a...\).

### Completion criteria {#packaging-completion}

- Deterministic 2x bit-exact 110,071,808 B Android v4 boot.img builds from clean checkouts \(reports/pack-report-prod.json\), boots in RAM to iPadOS 27.0.1 on TB376FC hardware across both the legacy XNU tree \(rebuilt sha256 54c92db0683a..., pre-externalization live-tested sha256 9d2228604764..., reports/usb-isolation-summary.json\) and the cross-directory deterministic Format 2 --unixnu-out tree \(rebuilt sha256 c5f97834320c..., pre-externalization live-tested sha256 acac5d5c90d0..., reports/format2-kernel-build-report.json\), and Format 2 ./unixnu build kernel deterministically compiles and prelinks bit-identical 95,731,712 B MH\_FILESET kernel.macho binaries across independent different-length --out directories.

### Current limits {#packaging-limits}

- Requires an external UniXNU checkout, iOS SDK \(for userspace bundles\), and user-supplied stock OS/device extracts outside the repository; full Android v4 boot.img packaging uses tools/build\_uefi.py and tools/pack.py for TB376FC's DynamicBoot and two-pass SEC + High-DRAM DXE UEFI layout.

### Next action {#packaging-next_action}

- Evaluate optional Format 2 payload/runtime integration alongside tools/pack.py while preserving frozen production boot.img determinism.

### Evidence {#packaging-evidence}

- `source`: [Unmodified upstream Format 2 device packaging entrypoint \(byte-identical to UniXNU templates/package.sh\).](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/scripts/package.sh)
- `source`: [Clean-room scripts/package.sh --os 27 --no-deps --check verification report \(deps, preflight tb376fc\_defconfig, ordered XNU patches, and 748 B prod kernel\_args parity\).](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/format2-package-check-report.json)
- `source`: [Cross-directory deterministic ./unixnu build kernel + incremental rebuild + dual-path tools/pack.py --mode prod + live hardware RAM-boot verification report \(bit-identical 95,731,712 B kernel.macho sha256 2c71247d..., native kernel sha256 b912906e..., all 19 TB376FC kernel link inputs sha256 e4fbc519..., 110,071,808 B Format 2 boot.img rebuilt sha256 c5f97834... / pre-externalization live-tested sha256 acac5d5c... verified on TB376FC with 3-interface USB isolation and 4/4 CDC-NCM ping, plus bit-exact legacy baseline parity 54c92db0683a...\).](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/format2-kernel-build-report.json)
- `device`: [TB376FC boots the 110,071,808 B Format 2 --unixnu-out production image \(pre-externalization sha256 acac5d5c90d0..., rebuilt sha256 c5f97834320c... with uefi-tb376fc d44c89b...\) cleanly in RAM after 5/5 Android \_b partition verification, enumerating 3 USB interfaces \(wTotalLength=103, 0 FF:DB debug interface, 0 0x02/0x82 endpoints\) with 4/4 CDC-NCM ICMP echo replies \(0% loss, 6.055 ms avg RTT\) plus verified interactive desktop/Settings touch-GPU scroll and power-button S2Idle sleep/wake.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/format2-kernel-build-report.json)
  Command: <code>fastboot boot boot-tb376fc-format2-prod.img</code>. Revision: `890cd79229ab21ecd15af994bbc8c9a890599291`.
- `host`: [test\_pack\_and\_codesign \(4K ad-hoc signing, TrustCache v2 merge, prod boot-args gate\) and test\_prepare\_app\_cryptex\_addon pass.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/host-test-report.json)
  Command: <code>python3 -B tools/test.py</code>. Revision: `b927e5fcf6a76b001e3c57ec86f9cea8866d28dc`.
- `host`: [2x bit-exact 110,071,808 B boot-tb376fc-prod.img \(sha256 54c92db0683a...\) with 748 B boot-args \(152 B prod-gate headroom / 275 B XNU headroom\), 0 unresolved symbols, \_\_DATA=0x1e0000, prelink 1/11, and 12.79 MiB FAT32 free space.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/pack-report-prod.json)
  Command: <code>python3 -B tools/pack.py --mode prod</code>. Revision: `b927e5fcf6a76b001e3c57ec86f9cea8866d28dc`.
- `device`: [TB376FC boots the sealed 110,071,808 B production image \(pre-externalization sha256 9d2228604764..., rebuilt sha256 54c92db0683a... with uefi-tb376fc d44c89b...\) cleanly in RAM with 3-interface USB isolation and verified post-boot Android \_b partition integrity.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/usb-isolation-summary.json)
  Command: <code>fastboot boot boot-tb376fc-prod.img</code>. Revision: `b927e5fcf6a76b001e3c57ec86f9cea8866d28dc`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- Lazy 8 MiB \(262,144 x 32 B\) lock-free PRF1 kernel/userspace binary trace ring \(drivers/common/Tb376fcPerfTrace.&\#123;h,c&\#125;\), verify-only TDBG v1 framed USB Bulk protocol \(0x02 OUT / 0x82 IN\), and offline Python trace analyzers \(tools/perf/\).

### Configuration {#diagnostics-configuration}

- PRF1 allocates 0 B in --mode prod \(where tb376fc-perf-trace and tb376fc-usb-dbg are forbidden\) and activates lazily in --mode verify when tb376fc-perf-trace=1 or CMD\_PERF\_CTRL \(0x8E\) is issued.

### Procedure {#diagnostics-procedure}

- Run python3 -B tools/test.py --suite hygiene --suite tools --suite common to execute check\_hygiene, test\_perf\_trace, test\_analyze\_perf\_trace, test\_usb\_perf\_client, and test\_compare\_ab\_runs.
- In --mode verify, pull live PRF1 traces over USB Bulk endpoints 0x02/0x82 via tools/perf/usb\_perf\_client.py and analyze with tools/perf/analyze\_perf\_trace.py.

### Development findings {#diagnostics-findings}

- Avoiding exact 512-byte USB 2.0 High-Speed max-packet-size multiples on PKT\_PERF\_DATA chunks eliminates DWC3 zero-length-packet framing ambiguity during multi-chunk PRF1 pulls.
- Sequential TDBG command draining and per-chunk offset validation confirm 21/21 contiguous 68,800 B PRF1 pulls alongside 56/56 zero-loss CDC-NCM pings \(16 direct single-pull temporal overlaps\) on the same DWC3 controller.
- Scoping reports/ path ownership per owning area \(format2-profile-report.json under configuration, pack-report-prod.json under packaging, and host-test-report.json plus usb-isolation-summary.json under diagnostics\) keeps porting-record.py change attribution specific.
- Scanning C/C++ initializers in tools/check\_hygiene.py against an audited byte-count allowlist prevents device-extracted firmware or calibration dumps converted into C arrays from bypassing binary-magic checks.

### Completion criteria {#diagnostics-completion}

- Offline host test runner \(88/88 targets in reports/host-test-report.json\), repository hygiene gate, and live verify-only USB TDBG/PRF1 telemetry pull and remote reboot \(reports/usb-isolation-summary.json\) pass verification.

### Current limits {#diagnostics-limits}

- Live TDBG console/trace/reboot commands are intentionally absent in --mode prod; production diagnostics rely on standard userland logs or booting a --mode verify image in RAM.

### Next action {#diagnostics-next_action}

- Archive additional sanitized per-subsystem JSON verification reports under reports/ as follow-up hardware validation runs are recorded.

### Evidence {#diagnostics-evidence}

- `host`: [Repository hygiene gate, 8/8 test\_perf\_trace ring tests, 13/13 test\_usb\_perf\_client TDBG/PRF1 protocol checks, test\_analyze\_perf\_trace, and test\_compare\_ab\_runs pass.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/host-test-report.json)
  Command: <code>python3 -B tools/test.py</code>. Revision: `b927e5fcf6a76b001e3c57ec86f9cea8866d28dc`.
- `device`: [TB376FC boots boot-tb376fc-verify.img \(110,071,808 B, uefi-tb376fc d44c89b...\) and passes TDBG PING/STATUS, 21/21 contiguous 68,800 B PRF1 pulls \(2,148 events, 0 dropped\), CMD\_PWRKEY S2Idle transitions, and CMD\_REBOOT.](https://github.com/KremeCN/UniXNU-tb376fc/blob/fbd533ffbf502afdaee6831d112c26aa890380b4/reports/usb-isolation-summary.json)
  Command: <code>fastboot boot boot-tb376fc-verify.img</code>. Revision: `b927e5fcf6a76b001e3c57ec86f9cea8866d28dc`.

</div>
