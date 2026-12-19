# Xiaomi 13 \(Kerfand\)

[Kerfand/UniXNU-fuxi](https://github.com/Kerfand/UniXNU-fuxi)

<div v-pre>

Xiaomi 13 \(fuxi, SM8550\) with iPhone 17 \(V57AP\) iOS 27.0.1 \(24A446\) arm64e donor. Verified on hardware through UFS OS/SystemOS/Data mounts, system-wide dyld shared cache mapping, launchd full boot, Adreno 740 GPU + NativeAdrenoMetal \(Turnip Darwin + metal2vulkan\) hardware-accelerated rendering, and live SpringBoard Home Screen via NativeLegacyDisplay \(1080x2400x32\).

Source record: [porting.toml](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/porting.toml), `8797e079c5448af4a51d467d35d16c720bb2c1cd`.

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
| [Network](#network) | `implemented` |
| [Audio](#audio) | `implemented` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |
| [sensors](#sensors) | `implemented` |
| [camera](#camera) | `implemented` |
| [cellular](#cellular) | `planned` |
| [video](#video) | `implemented` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`, `ShengUfs`, `RamBlock`, `GopFramebuffer`, `AppleKeyStoreState`, `Adreno740`, `AdrenoMetal`, `AirNir`.

### Hardware and dependencies {#configuration-inputs}

- Identify the configuration hardware, resources and existing component interfaces for this board.

### Configuration {#configuration-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for configuration.

### Procedure {#configuration-procedure}

- Follow the configuration stage in the porting guide and record the actual commands.

### Development findings {#configuration-findings}

- The V57AP 24A446 ADT supplies /chosen/crypto-hash-method as a 9-byte NUL-terminated sha2-384 string. The fuxi OS profile now emits the same bytes. Paired RAM-only boots still hit panic before bsd\_init. The previous empty crypto hash method message did not match the new panic. The new panic format belongs to com.apple.driver.AppleMobileFileIntegrity. Its static format is '"AMFI: no amfi-only-platform-code device tree node\!" @%s:%d'. Capture summary: evidence/v57ap-24A446-hash-method.json.
- The fuxi V57AP profile supplies /chosen/amfi-only-platform-code as u32 1 using the UniXNU 24A446 platform-only policy. The static V57AP IPSW ADT stores u32 0. The missing-property panic did not recur. The kernel still reached a panic before bsd\_init. First diagnostic match: panic\_with\_thread\_kernel\_state. At the reporter, live ESR\_EL1.EC was 0x3c \(AArch64 breakpoint\). The original faulting instruction was not identified. Capture summary: evidence/v57ap-24A446-amfi-platform-code.json.
- SM8550 CTRR declaration: the boot ADT carries /chosen/kernel-ctrr-to-be-enabled as u32 zero. return from sdt\_init: milestone \(paired delta 4.968 s\). IOFindBSDRoot entry: milestone \(paired delta 4.969 s\). Measurements: evidence/v57ap-24A446-ctrr.json.
- 24A446 profile defaults: the generated V57AP ADT carries osenvironment=main and security-domain=1 from the selected restore identity. WSL prelink reproduced the previous kernel byte-for-byte. See evidence/v57ap-24A446-profile-defaults.json.
- Standardized board.toml \(example=false, MuPatches list, SimpleFbDxe/FUXI\_VENDOR\_HW=0 defines, bootimg payload=image with InPlace.S\) and .github/workflows/package.yml to point to Mrioosts/UniXNU and Mrioosts/uefi-fuxi for ios-27.0.1-24A446-v57ap; standard unixnu build firmware, payload, and bootimg succeed locally.
- Enabled ShengUfs \(pinned to qusno1/ShengUfs@3475e76 for runtime vermeer-root-partition=unixnu selection\), RamBlock, soc:patches/xnu-12377/series \(including SM8550 Affinity1 MPIDR mask for secondary CPUs\), CONFIG\_XNU\_SOURCE\_STORAGE=y, CONFIG\_XNU\_OWNER\_ROOT\_AUDIT=y, CONFIG\_XNU\_OWNER\_ROOT\_TRUST=y, \[adt.chosen.bytes\] boot-manifest-hash, and automated V57AP root policy/TrustCache generation in .github/workflows/package.yml.
- Checked out UniXNU-fuxi at path UniXNU-fuxi in .github/workflows/package.yml so UniXNU/profiles/os/ios-27.0.1-24A446-v57ap \(symlink to ../../../UniXNU-fuxi/os-profiles/ios-27.0.1-24A446-v57ap\) resolves on CI runners.
- Raised \[payload\] size\_mib to 128 in board.toml for SourceStorage + TrustCache headroom and passed --edk2 ../uefi-fuxi/Mu\_Basecore in .github/workflows/package.yml.
- Added 32 GiB \[userdata\] unixnu LBA bounds \(115942144..124331002\) in board.toml and fast root\_image\_only workflow option in .github/workflows/package.yml.
- Enabled SystemOS union mount and volatile APFS Data mount \(CONFIG\_XNU\_OWNER\_CACHE\_MOUNT, CONFIG\_XNU\_OWNER\_CACHE\_STARTUP, CONFIG\_XNU\_OWNER\_BOOT\_MANIFEST, CONFIG\_XNU\_OWNER\_UNION\_SYSTEMOS, CONFIG\_XNU\_OWNER\_DATA\_MOUNT, CONFIG\_XNU\_NATIVE\_RAM\_BLOCK\) in configs/fuxi\_defconfig, switched board.toml to dynamic boot-manifest-hash plus packed\_data\_ramdisk=true and -apfs\_shared\_datavolume/no-lc=1, and wired data seed generation into .github/workflows/package.yml.
- Removed serial=3 from board.toml kernel\_args to prevent double-printed console characters on the live framebuffer.
- Added owner-dataprotect=1 to board.toml kernel\_args for unencrypted APFS Data volume file-protection class D emulation.
- Enabled GopFramebuffer and AppleKeyStoreState components, CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY=y, device:scripts/build-fuxi-legacy-display-27.py archive builder, CPU software presentation + AKS boot-args \(offline-legacy-unit-scale=3, vsync=60, aks=1, aks-sls=3\), 4 GiB owned\_memory\_size with kern.maxvnodes=66560, \[adt.product\] and \[adt.buttons\], and removed 02-video-text-console.patch so DarwinBoot hands off v\_display=1 for NativeLegacyDisplay primary scanout.
- Removed -v and offline-mobile-graphics-client=1 \(V57AP IOMobileFramebufferUserClient inherits IOUserClient2022 and panics at IOUserClient.cpp:6640 on legacy externalMethod probe\) from board.toml kernel\_args, and enabled disable-watchdogd=1, lite=1, and disable-jobs=com.apple.cameracaptured.
- On-device hardware test exposed two post-early-boot blockers: \(1\) AMFI panicked at OSEntitlements.cpp:863 \('AMFI: failed to create OSDictionary copy: 14'\) because V57AP AMFI's PAGE\_SHIFT\_CONST GOT slot \(0xfffffe000812db68\) still pointed to 4 KiB PAGE\_SHIFT\_CONST \(12\) instead of \_unixnu\_kernel\_stack\_shift \(15\); binding that site in UniXNU/.github/fuxi/fileset-fuxi-24A446-symbols.json eliminated the panic and lit up the iOS 27 Apple logo on Xiaomi 13 \(fuxi-fb: copy 5: 10368000 bytes in 45811 us\); \(2\) the 512 MiB volatile APFS Data disk \(disk2s1\) hit ENOSPC \(28\) during first boot from swapfile creation and coresymbolicationd/daemon writes, coinciding with SpringBoard\[301\] SIGABRT. Raised package.yml Data seed to --mib 2048 \(2 GiB sparse RAM\) and added vm\_compressor=2 to board.toml.
- With the 2 GiB Data seed and permanent AMFI fix, disk2s1 ran with zero ENOSPC errors, backboardd\[68\] drew the Apple logo, and SpringBoard entered UIApplicationMain/CFRunLoop/UIKitCore layout before aborting inside framework 0x2dfd3af74..0x2dfd4e8bc, causing launchd to log 'rebooting due to critical process crashes: SpringBoard'. Added .github/workflows/symbolicate.yml to resolve the exact V57AP 24A446 dyld\_shared\_cache\_arm64e symbols for the captured SpringBoard crash stack.
- Symbolicated SpringBoard crash to -\[CASecureIndicatorLayer \_copyRenderLayer:layerFlags:commitFlags:\]+328 \(QuartzCore VA 0x18456f058, dyld\_shared\_cache\_arm64e.01+0x416f058\) raising CASecureIndicatorLayerInvalidName without Apple Exclave/SIL hardware. Patching that single branch \(21020054 -&gt; 11000014\) via native-text-fixup brought up the live iOS 27.0.1 Hello/Setup UI on Xiaomi 13 \(multi-language 'Swipe up to open', Home indicator bar, info \(i\) button, battery icon\). Committed permanent \[payload\] text\_fixups, panic\_screen=true, and DEVELOPMENT kernel debug-mode disables \(sched\_preemption\_disable\_debug\_mode=0, interrupt-masked-debug-mode=0, validation\_disables=0x11040\) while removing vsync-fixed=1 in board.toml.
- Enabled Adreno740, AdrenoMetal, and AirNir components, CONFIG\_XNU\_NATIVE\_ADRENO=y, \[payload\] size\_mib=192, and GPU boot arguments \(gpu-power=9, gpu-metal=1, fb-gpu=1, fb-bgra=1, gpu-dcvs=1, gpu-addon=1\) in board.toml and configs/fuxi\_defconfig; wired out-of-band Xiaomi 13 a740\_zap.mbn verification \(FUXI\_A740\_ZAP\_MBN\_B64\) plus NativeAdrenoMetal/Turnip GPU addon and owner trust cache generation into .github/workflows/package.yml.
- Added actions/cache@v4 for UniXNU/build/adreno-metal-bridge/ios27 in .github/workflows/package.yml keyed on translator pin and bridge sources so subsequent builds reuse the 127 MiB arm64e Rust LTO bridge archive.
- Full GPU XNU kernel link, prelink \(kernel.macho sha256 e1e15f22...\), and UEFI package all passed; removed validation\_disables=0x11040 from board.toml kernel\_args because seal-source-crypto-kernel.py refuses boot args that flip unmodeled static\_if keys \(keeping sched\_preemption\_disable\_debug\_mode=0 and interrupt-masked-debug-mode=0\), and switched Rust bridge caching to restore/save with if: always\(\).
- Added gpu-hud=1 to board.toml kernel\_args to render live GPU/GMU/ZAP/Metal status rows at the top of the GOP framebuffer during Phase 9 GPU bring-up.
- Updated board.toml GPU diagnostic boot arguments for Phase 9 triage: added gpu-owned-coherent=1 \(after bbb3399 exposed the Vulkan coherent memory requirement and the bidirectional IO-coherence probe passed\) and switched to gpu-ttbr=1 with fb-gpu=0 \(CPU scanout baseline while diagnosing the fence-8 ring stall\).
- Root-caused ZAP PAS init\_image X0=0xFFCFFFBB to the test-key-signed a740\_zap.mbn \(sha256 2015e9bb..., Qualcomm SecTools Test Root\) from vendor.img; updated FUXI\_A740\_ZAP\_MBN pin in scripts/build-fuxi-adreno740-kits.py and .github/workflows/package.yml to the Xiaomi production SecureBoot-signed a740\_zap.mbn \(12088 B, sha256 4d6dc27c..., Generated Xiaomi Root CA1, hardware-verified to render the colorful Metal background on fuxi\). Restored fb-gpu=1 and dropped temporary gpu-ttbr=1 in board.toml \(keeping gpu-owned-coherent=1 and gpu-hud=1\), and added the 4 dev-fused /chosen activation properties \(certificate-production-status=0, effective-production-status-ap=0, certificate-security-mode=1, effective-security-mode-sep=1\) to os-profiles/ios-27.0.1-24A446-v57ap/profile.toml so --skip-setup skips the Hello screen into SpringBoard.
- Hardware boot of b927b7f reached the live iOS 27.0.1 SpringBoard Home Screen with Adreno 740 Metal acceleration on Xiaomi 13. Removed gpu-hud=1 from board.toml and cleaned up temporary Phase 9 HUD overlays.
- Integrated QcomXnuUsbDebug \(ljhhkx529/QcomXnuUsbDebug@de6d7548\) via feeds.toml \(kind=refer\), configs/fuxi\_defconfig \(CONFIG\_XNU\_EXTRA\_CFLAGS -DXNU\_QCOM\_USB\_DEBUG=1 and CONFIG\_XNU\_EXTRA\_LD\_ARCHIVES libQcomXnuUsbDebug.a\), and board.toml \(device:scripts/build-fuxi-usb-debug.py plus qcom-usb-debug=1 and qcom-usb-ctl=1 kernel\_args\).
- Included UniXNU/drivers/AdrenoMetal/bridge/patches/\*.patch in .github/workflows/package.yml Rust bridge cache key after syncing UniXNU to upstream f383c9f \(M4.6-M5.0 Turnip/metal2vulkan, compositor QoS, R16 kernel/VM, and SM8550 cpufreq LUT\).
- Replaced the post-build hashFiles\('UniXNU/build/adreno-metal-bridge/ios27/libadreno\_metal\_bridge.a'\) expression in .github/workflows/package.yml with a shell file-existence check step so saving the Rust bridge cache no longer hits GitHub Actions' 120s hashFiles timeout while scanning Cargo target artifacts.
- Enabled QcomGeniSpi component, pinned FuxiFtsTouch \(OddlyLabs/FuxiFtsTouch@a9237037\) and ShengHidInput \(UniXNU/ShengHidInput@11406145\) in feeds.toml, wired device:scripts/build-fuxi-touch-hid-27.py and libFuxiTouchHid.a into board.toml and configs/fuxi\_defconfig, and added fuxi-touch=4 offline-hid-input=1 offline-hid-home=1 touch-hid=1 boot args.
- Enabled SM8550 TSENS thermal monitoring \(thermal=1 thermal-ms=200\) and EPSS dynamic CPU/L3/LPDDR5X frequency governor with thermally gated turbo \(cpufreq=4 cpufreq-boost=1 cpufreq-boost-max-c=85\) in board.toml.
- Enabled SM8550 DPU direct scanout and SMMU diagnostics \(dpu=2 dpu-scanout=2\) in board.toml for Xiaomi 13's 1080x2400 single-DSI DSC command-mode OLED panel \(iommus = &lt;&amp;apps\_smmu 0x1c00 0x02&gt;, cont\_splash at 0xb8000000\).
- Enabled 120 GiB \(\~128.85 GB decimal\) persistent UFS Data volume \(persistent\_data=true, data-persist=2, staged-apps=1, \[payload.install\], \[userdata\] 140 GiB LBA 87630592..124331002\) in board.toml and cached the 120 GiB DBRDISK1 seed across CI builds in .github/workflows/package.yml so seedHash and APFS volume UUID stay stable across kernel updates.
- Switched board.toml from staged-apps=1 \(1.16 GiB Data copy ignored when com.apple.migration skips first-boot migration\) to owner-staged-apps=1 so the OS volume's /private/var/staged\_system\_apps is bindfs union-mounted directly over /Applications on iOS 27.
- Expanded owned\_memory\_size from 4 GiB \(0x100000000\) to 8 GiB \(0x200000000\) in board.toml and adjusted persistent Data seed size in .github/workflows/package.yml from 120 GiB \(128.85 GB -&gt; 129 GB in Settings\) to 119 GiB \(127.78 GB -&gt; exact 128 GB in Settings, cache key 119gib-v1\).
- Hardware-verified 8 GiB RAM + 119 GiB \(128 GB\) clean init and persistence resume \(boot.img sha256 c7c1c7c1..., zone\_init metabits 23M, disk0=31195136 blocks, Settings -&gt; General -&gt; About Capacity=128 GB, Available=126.69 GB, persist st=2 hdr=0 err=0\); added armcpu-edge=1, edge-prime-cpu=7, and jetsam-min-mb=128 to board.toml kernel\_args to resolve E-core UI saturation and 15 MiB iconservicesagent Jetsam loops.
- The complete patch series resolves to 112 patches for ios-27.0.1-24A446-v57ap \(scripts/package.sh --check --no-deps\).

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.

### Current limits {#configuration-limits}

- Built and used daily on one macOS host; the sequence in README has not been run end to end on a clean host.

### Next action {#configuration-next_action}

- Run the README sequence on a clean host and publish the logs.

### Evidence {#configuration-evidence}

- `source`: [The V57AP DeviceTree component encodes sha2-384 followed by NUL at /chosen/crypto-hash-method.](https://updates.cdn-apple.com/2026FallFCS/052dd27b-a831-4746-b00a-2e6a7f5a5586/iPhone18%2C3_27.0.1_24A446_Restore.ipsw)
- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/board.toml)
- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/configs/fuxi_defconfig)

## Firmware and boot {#firmware}

`implemented`

### Hardware and dependencies {#firmware-inputs}

- Identify the firmware and boot hardware, resources and existing component interfaces for this board.

### Configuration {#firmware-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for firmware and boot.

### Procedure {#firmware-procedure}

- Follow the firmware and boot stage in the porting guide and record the actual commands.

### Development findings {#firmware-findings}

- The stock FD overlaps Android ramoops. The original ABL loaded the diagnostic Image at 0xA8000000 and its 3 MiB diagnostic slot passed the on-device checksum and entry test at 0xA8001000. The board map reserves the shim and the executable in-place FD separately. The board's bring-up FD builds with SEC and DXE core. QEMU reached the SEC witness at 0xA8002008.
- Hardware capture-sec-entry-01 reached the SEC assembly checkpoint at 0xa8002008. Hardware capture-sec-c-entry-01 reached linked SecEntry at 0xa80029f8 and returned SP=0xa8344000 on the dedicated in-Image diagnostic stack, FDT=0xb5ec5000. Boot SHA-256 1baad7912307f332ee23a9661139740fa686caad0db565efc7b52a4ecae29c0f.
- Hardware capture-sec-main-01 reached SecMain after SecEntry C initialization, PC=0xa8002e50, SP=0xa8343ff0, FDT=0xb5ec5000, image SHA-256 1c2f2df9a9661e32641a5116563684661c730d74c70485d39eb08b95a29f9da9.
- The before-call control reported PC=0xa8002e58 SP=0xa8343fe0 on fuxi. The real platform-return image \(a864418eb2800d65e91832dd75271aca56775959c7761ae6d8e66456111ff378\) timed out without USB enumeration. The physical return is unconfirmed; QEMU alone reached 0xa8002e5c. Both images stop before InitializeMemory.
- Timing at platform return 0xa8002e5c, 15 s minus 3 s: control 12.002 s, real call 11.978 s. The gated reset timing matched at the real return site. This independently supports reaching the return branch with an aligned SP in the configured image-backed stack.
- On-device timing supports HobConstructor writing the initial 56-byte PHIT and 8-byte end HOB inside the dedicated 64 KiB Image-backed heap at 0xa8350000. The normal 15-3 difference was 12.003 s and normal 15 vs invalid upper guard was 13.988 s. No MMU or external DXE heap test.
- On physical fuxi, the ABL-loaded 36 MiB image entered EDK II UEFI Shell v2.2 and ran memmap. Capture evidence/capture-fuxi-shell-03 has 30 descriptors, 32 MiB managed, and 4 MiB reserved including the 3 MiB FD at 0xa8001000. Scope is the secondary UEFI image only.
- Pre-root read-only preflight: stock ABL bootconfig reported orange/unlocked; secondary UEFI VerifiedBoot protocol lookup returned EFI\_NOT\_FOUND. Android recovered.
- The boot shim compares an FNV-1a checksum of the 3 MiB firmware volume with a constant and resets on a mismatch; scripts/swap-uefi.py updates both.
- Round 555 built DEBUG UEFI with DarwinBoot f4fda813 and the rebased fuxi entry cache maintenance patch. Verified that the 3 MiB FD is present at offset 8192 in boot-ios27-round555.img and the payload matches the staged volume. Rounds 555 and 556 reached the lock screen. Round 559 restored the round 556 GPU bundle and enabled Apple USB. macOS detected iPhone18,3 and usbmuxd attached. Pairing remains unverified.

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- The firmware is built from a separate repository; menu keys need the key driver of uefi-fuxi.

### Next action {#firmware-next_action}

- Confirm menu navigation with the volume and power keys on the packed image.

### Evidence {#firmware-evidence}

- `device`: [Pre-root read-only preflight: stock ABL bootconfig reported orange/unlocked; secondary UEFI VerifiedBoot protocol lookup returned EFI\_NOT\_FOUND. Android recovered.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/evidence/fuxi-abl-verified-boot.json)
  Command: <code>fastboot boot preflight.img</code>. Revision: `b303410c8e401fc9419ae65a024356ed09a438ef`.
- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/scripts/swap-uefi.py)

## CPU and interrupts {#cpu}

`implemented`

### Hardware and dependencies {#cpu-inputs}

- Identify the cpu and interrupts hardware, resources and existing component interfaces for this board.

### Configuration {#cpu-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for cpu and interrupts.

### Procedure {#cpu-procedure}

- Follow the cpu and interrupts stage in the porting guide and record the actual commands.

### Development findings {#cpu-findings}

- Live Android FDT confirms 8 CPU affinities, 3/4/1 topology, PSCI SMC, GIC registers and 19.2 MHz timer. Host DTB compared against capture.
- Enabled 8-core SMP configuration: added unixnu,cluster-type E/P on cpu0-cpu7 in dts/fuxi.dts and replaced cpus=1 with smp=1 armcpu-spi-ipi=1 armcpu-self-ipi=1 in board.toml. On-device RAM-only boot \(boot.img sha256 b503517ecb47eba369603a744bf8604bcd0f3f215becee3d0f8322cc29929bfc\) reached Still waiting for root device / IOKitBSDInit.cpp:1001 cleanly without SMP hang or panic; per-core online count confirmation remains pending runtime stats.
- Integrated SM8550 3-domain EPSS CPU/L3/LPDDR5X dynamic governor \(package/CpuFreqProbe.cpp, package/CpuFreqSnapshot.h\) with 16 ms load sampling via patches/xnu/fuxi-cpu-idle.patch, touch boost hooked to NativeHidInput, GPU frame floor, and TSENS-gated 3.19 GHz turbo \(85 C cap, 90-95 C monotonic active throttle\).
- Hardware telemetry on c7c1c7c1 showed A510 E-cores \(d0\) pegged at 85-96% while Cortex-X3 Prime \(d2\) idled at 0-1% without AMP/Edge scheduling; ported UniXNU-sheng SM8550 AMP Edge scheduler patches \(fuxi-amp-edge.patch, fuxi-edge-matrix.patch, fuxi-edge-prime-cpu.patch\) and enabled armcpu-edge=1 edge-prime-cpu=7 in board.toml so UI and keyboard threads schedule on P/Prime cores.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- CPU frequency, scheduling and thermal limits are implemented; suspend is not.

### Next action {#cpu-next_action}

- Find the core that stops in the whole-phone freeze.

### Evidence {#cpu-evidence}

- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/package/CpuFreqProbe.cpp)

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- Identify the memory and dma hardware, resources and existing component interfaces for this board.

### Configuration {#memory-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for memory and dma.

### Procedure {#memory-procedure}

- Follow the memory and dma stage in the porting guide and record the actual commands.

### Development findings {#memory-findings}

- Live Android FDT b059dc5483af31b8a2ccb07d2631345ebb4ca9ee51d0dbc77c1c7f45451469e7: 8 nonempty RAM ranges, 35 fixed reservations, 17 size-based requests. 13 nodes have no usable extent. UniXNU hardware FDT compiled; the current ADT generator requires one contiguous interval.
- The 24A446 fuxi build hit the live PTE contiguous-hint invariant in arm\_vm\_page\_granular\_helper \(arm\_vm\_init.c:1107 in this build\). DarwinBoot now passes use\_contiguous\_hint=0 from the board bring-up configuration. Paired RAM-only hardware tests reached bsd\_init before any monitored panic. Measurements: evidence/v57ap-24A446-pte-hint.json.
- Updated dts/fuxi.dts memory@80000000 to the verified single contiguous 1 GiB high-DRAM handoff interval \(0x900004000, size 0x40000000\) and disabled /cpus/cpu-map so standard unixnu build payload generates kernel.macho.adt directly without external fdtput patching.
- Removed the non-hardware apple\_pmgr\_stub@f800000 node from dts/fuxi.dts: 0x0f000000-0x10000000 belongs to SM8550 TLMM MMIO, and static disassembly of 24A446 AppleBringUpPMGR confirmed initRegMaps requires two reg maps, initRegGroups panics without misc-cores-offset/misc-acg-offset, and \_publishNubs requires child DT nodes. /arm-io now maps only the SM8550 GIC window at 0x17000000.
- Enabled &amp;ufs \(ufshc@1d84000\) and &amp;ufsphy \(phy@1d80000\) in dts/fuxi.dts after verifying both windows and apps-smmu@15000000 stream 0x60 in the live Xiaomi 13 ABL DTB; /arm-io ranges cover 0x01000000..0x18000000 without overlapping TLMM or falling below 16 MiB.
- Expanded dts/fuxi.dts memory@80000000 and uefi-fuxi DRAM bank 1 \(0x900000000\) from 1 GiB to 4 GiB \(0x100000000 / 0x100200000\) inside the verified 9 GiB unreserved high DRAM bank \(0x8c0000000..0xb00000000\) so iOS 27 userspace and backboardd/SpringBoard have \~3.3 GiB free after the 512 MiB volatile Data RAM disk.
- Added package/SmmuBypass.h so QUP1 SE4 SPI DMA \(apps-smmu stream 0xa3\) shares the existing apps-smmu bypass context bank already initialized for UFS stream 0x60.
- Added package/AppsSmmuLock.h \(backed by strong sm8550\_apps\_smmu\_lock/unlock in LegacyDisplaySupport27.cpp\) to serialize shared apps RSC TCS 2 transactions between FuxiTouchProbe and CpuFreqProbe mem-bcm voting.
- Expanded dts/fuxi.dts memory@80000000 and uefi-fuxi DRAM bank 1 to 8 GiB \(0x8c0000000..0xac0200000, XNU window 0x8c0004000..0xac0004000\) inside the verified 9 GiB unreserved high DRAM bank \(0x8c0000000..0xb00000000\), staying 926 MiB below the earliest high dynamic reservation mem\_dump\_region@0xafa000000.
- An unaligned access on an arena mapped as Device memory reset the phone without a panic.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- XNU receives one contiguous 8 GiB high DRAM window; low DRAM banks are not adopted.

### Next action {#memory-next_action}

- Audit accesses to memory mapped as Device for unaligned loads and stores.

### Evidence {#memory-evidence}

- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/dts/fuxi.dts)

## Storage and root {#storage}

`implemented`

Components: `ShengUfs`, `RamBlock`, `VerifiedRoot`, `VirtioMmioBlock`.

### Hardware and dependencies {#storage-inputs}

- Identify the storage and root hardware, resources and existing component interfaces for this board.

### Configuration {#storage-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for storage and root.

### Procedure {#storage-procedure}

- Follow the storage and root stage in the porting guide and record the actual commands.

### Development findings {#storage-findings}

- Collect the first storage and root observation, its cause when established, and the resulting implementation decision.
- 24A446 root discovery on fuxi: IOBSD matched. IOFindBSDRoot selected the default IOMedia matching path. A plain panic was observed about 30 seconds into the root service wait, before the call returned. The diagnostic stopped before mount. See evidence/v57ap-24A446-root-discovery.json.
- 24A446 profiled root wait: AMFI calls panic at ConfigurationSettings.cpp:392 \(No PMGR?\) about 30 s into the root-media wait. ApplePMGRNub service wait result: null. See evidence/v57ap-24A446-profile-wait-panic.json.
- On-device RAM-only boot with vmm-present=1, DarwinBoot Video\[1\]=0 text console, and AMFI \_enable\_developer\_mode/\_disable\_developer\_mode bindings \(boot.img sha256 3cae8def25eed05c4724ed15f837196cb2f98416290f58fddce25a9aaf076641\) passed MAC Framework, AMFI, and BSD init on the live framebuffer console, reaching 'Still waiting for root device' and 'Failed to mount root device @IOKitBSDInit.cpp:1001'.
- Verified live Xiaomi 13 ABL DTB \(OS3.0.310.0.WMCCNXM\): ufshc@1d84000, ufsphy@1d80000, clock-controller@100000, and apps-smmu@15000000 stream 0x60 match sm8550.dtsi and ShengUfs constants. Added minimal SourceStorage runtime \(package/SourceStorage.cpp, SourceRootPolicies.cpp, SourceRootBinding.cpp, BootLog.c and iOS 27 stub units\), enabled &amp;ufs/&amp;ufsphy in dts/fuxi.dts, and added patches/xnu/fuxi-source-storage.patch and fuxi-jetsam-thread-wake-guard.patch for read-only UFS probe against dedicated GPT partition 'unixnu'.
- Supplied strong \(non-weak\) ml\_static\_mfree\_prepare\(\) and boot\_progress\_poll\(\) in package/SourceStorage.cpp to satisfy NativeRamBlock.late.o arm64e PAC weak\_import without emitting N\_WEAK\_DEF DYLD\_CHAINED\_IMPORT entries that XnuPrelink rejects; raised payload size\_mib to 128 and passed --edk2 ../uefi-fuxi/Mu\_Basecore in package.yml.
- First green macos-26 SourceStorage CI build \(boot.img sha256 070ca9fca81bcb812b4c249a556268499101f00c5cbfc97756f2d03172796d6b, kernel.macho sha256 08bdd2136a5c16d58dc41909c12f78ffc8ca3b66ae3ce8ccf5dca3f06ef4fc03\): pinned V57AP OS \(UUID A2237493-68A2-454A-BC51-E8F295BE13DF, 10345250816 B, sha256 5f4750d9...\) and SystemOS \(UUID 1FF48D03-2062-45C0-BBAE-8E5634756B19, 6157238272 B, sha256 fc8357f0...\) \[root\] metadata in os-profiles/ios-27.0.1-24A446-v57ap/profile.toml and signed policy headers in scripts/policies/ios-27.0.1-24A446-v57ap/&\#123;OS,SystemOS&\#125;/ \(owner anchor sha256 03241b47...\).
- On-device RAM-only boot of boot.img 070ca9fca81bcb812b4c249a556268499101f00c5cbfc97756f2d03172796d6b passed IOStorageFamily/APFS load, RSA-3072 RootPolicies authentication, SM8550 GCC clocks, apps-smmu@15000000 stream 0x60 VA64 bypass, ufshc@1d84000 SCSI READ\(10\) DMA, and LUN 0 GPT header/entries CRC32 validation, stopping cleanly at 'no userdata partition' \(dedicated 'unixnu' partition not yet created\). Measured live 512 GB fuxi sda geometry \(124331008 x 4096 B sectors, 32 entries max, userdata 3110976..124331002\); configured 32 GiB \[userdata\] unixnu bounds \(115942144..124331002\) in board.toml and added fast root\_image\_only mode to .github/workflows/package.yml.
- On-device RAM-only boot with all 22 V57AP kext bindings \(boot-amfi-all22.img sha256 ba35cb9f...\) mounted the verified APFS OS root from UFS unixnu, executed /sbin/launchd \(PID 1\), and entered Darwin Ignition Sequence Version 1.0.0 \(libignition-64\~19679/RELEASE\_ARM64E\), halting at Libignition1: halt after stage : n/a with vm\_shared\_region\_start\_address\(\) returning 0x1 because SystemOS was not union-mounted and dyld\_flags bit 3 \(no-ignition\) was unset. Enabled CONFIG\_XNU\_OWNER\_CACHE\_MOUNT, CONFIG\_XNU\_OWNER\_CACHE\_STARTUP, CONFIG\_XNU\_OWNER\_BOOT\_MANIFEST, CONFIG\_XNU\_OWNER\_UNION\_SYSTEMOS, CONFIG\_XNU\_OWNER\_DATA\_MOUNT, and CONFIG\_XNU\_NATIVE\_RAM\_BLOCK in configs/fuxi\_defconfig, removed static /chosen/boot-manifest-hash from board.toml, enabled packed\_data\_ramdisk=true plus -apfs\_shared\_datavolume and no-lc=1, and added scripts/prepare-fuxi-data-seed.py for a volatile 512 MiB packed APFS Data seed.
- On-device RAM-only boot of commit 3366420 \(8 GiB shared region + 47-bit T0SZ\_USER=17 + 16 KiB dyld pager + Darwin 26 posix\_spawnattr/lockdown\_mode\) mounted V57OS, V57SystemCryptex, and volatile APFS Data, mapped dyld\_shared\_cache\_arm64e system-wide, executed /sbin/launchd \(PID 1\) through mount-phase-2, init-with-data-volume, fips, keybag, usermanagerd, xpcroleaccountd, init\_featureflags, auearlyboot, aidearlyboot, tzinit, finish-restore, sysstatuscheck, prng\_seedctl, and launchd\_cache\_loader \(AMFI TrustCache accepted cdhash 817394b9... and sent cache to launchd\), logged 'Early boot complete. Continuing system boot.', and spawned xpcproxy\[26..28\].
- Configured 120 GiB \(\~128.85 GB\) persistent UFS Data store \(data-persist=2, staged-apps=1\) inside a 140 GiB unixnu partition \(LBA 87630592..124331002: \~15.5 GiB read-only root + 120 GiB Data + 1 GiB reserve + 3.5 GiB margin\) with cached seed-data-grow.py DBRDISK1 seed.
- Hardware-verified 120 GiB UFS persistent Data initialization \(persist st=3 hdr=1 wb=1 lba=92610618 pages=31457280 wr=360305 sync=7643 err=0, Settings -&gt; General -&gt; About Available=126.7 GB\); root-caused About Capacity=6 GB to NativeUfs publishing SystemCryptex \(6.15 GB\) as disk0 before NativeRamBlock. Updated package/SourceStorage.cpp to start NativeRamBlock first \(waiting for its whole-disk IOMedia so the 120 GiB Data disk claims disk0 -&gt; 128 GB Capacity\) and publish Protocol Characteristics \(Physical Interconnect = Apple Fabric, Location = Internal\) on all IOBlockStorageDevice instances.
- Hardware-verified b24f385 persistent resume \(persist st=2 hdr=0 wb=1 lba=92610618 xid=1657 err=0\), disk0=NativeRamBlock \(Settings -&gt; General -&gt; About Capacity=129 GB, Available=126.6 GB\), 3 internal block devices marked, and owner-staged-apps union=5/0 + ls=1033 restoring all stock iOS apps. Adjusted Data seed from 120 GiB \(128.85 GB -&gt; 129 GB\) to 119 GiB \(127.78 GB -&gt; exact 128 GB\).

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory.
- Reads: SCSI capacity, GPT and known blocks are correct; OS/SystemOS windows stay within userdata.
- Root: the configured volume mounts and launchd starts. Persistence: writes survive reboot within the allocated Data region.

### Current limits {#storage-limits}

- The boot arguments carry no vermeer-root-partition, so the driver uses the Android userdata partition and the first installation erases it. A separate unixnu partition needs vermeer-root-partition=unixnu. The Files app crashes in TNode::GetNodeFromPath.

### Next action {#storage-next_action}

- Test the separate unixnu partition layout.

### Evidence {#storage-evidence}

- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/package/SourceRootPolicies.cpp)
- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/board.toml)

## Display {#display}

`implemented`

Components: `GopFramebuffer`, `AppleKeyStoreState`.

### Hardware and dependencies {#display-inputs}

- Identify the display hardware, resources and existing component interfaces for this board.

### Configuration {#display-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for display.

### Procedure {#display-procedure}

- Follow the display stage in the porting guide and record the actual commands.

### Development findings {#display-findings}

- Extracted and byte-verified the V57AP 24A446 IOMobileFramebufferLegacy \(379 vtable slots, instance\_size 0x1dd8, \_\_ZTV 0xfffffe0008333ed0, gMetaClass 0xfffffe000b980eb8, C2 0xfffffe000a186f34, D2 0xfffffe000a186f2c, \_\_TEXT\_EXEC 0xfffffe000a174f30..0xfffffe000a198160, \_\_cxa\_pure\_virtual 0xfffffe000b43aad8\) and IOSurface/IOSurfaceRoot ABI against kernelcache.decompressed \(sha256 349c4692...\), verifying all 211 SipHash-2-4 PAC slot discriminators and all 10 instruction checks in scripts/legacy-display-24A446-v57ap.json.
- Added minimal fuxi package/LegacyDisplayProbe.cpp and scripts/build-fuxi-legacy-display-27.py to assemble libNativeLegacyDisplay.late.a \(NativeLegacyDisplay + NativeGOPPresenter + AppleKeyStoreState + strong zero-weak-import stubs\) for CPU software presentation onto Xiaomi 13's 1080x2400x32 UEFI GOP framebuffer at 3x scale \(360x800 points\).
- Removed duplicate native\_ufs\_dpu\_map and native\_ufs\_dpu\_state stubs from LegacyDisplaySupport27.cpp because NativeUfs.late.o in libShengSourceStorage.a already defines both symbols.
- Hardware boot of boot-text-gui.img \(4 GiB DRAM, PE\_create\_console forced to kPETextMode, offline-mobile-graphics-client=0\) passed NativeUfs, IOMobileGraphicsFamily, NativeLegacyDisplay, AppleKeyStore, and launchd early boot through workload-properties-init with zero panics; boot-gui.img \(kPEGraphicsMode, no -v\) remained on the handoff green bar for 3 minutes without panic. Added a 45-second no-transfer diagnostic thread to package/LegacyDisplayProbe.cpp that switches to kPETextMode only if zero frames have been transferred, reporting NativeLegacyDisplay, AppleKeyStore, PE\_Video, and live process state.
- Wired sheng\_gpu\_power\_probe\(\) into package/LegacyDisplayProbe.cpp and compiled package/GpuPowerProbe.cpp into libNativeLegacyDisplay.late.a via scripts/build-fuxi-legacy-display-27.py with boot\_progress\_ext\_wide and native\_hid\_input\_events definitions and conditional Adreno stubs.
- Added strong no-op definitions for optional Adreno weak imports boot\_log\_export\_put \(-1\) and iokit\_physical\_descriptor\_close\_notify \(KERN\_NOT\_SUPPORTED\) to LegacyDisplaySupport27.cpp in scripts/build-fuxi-legacy-display-27.py so arm64e.kernel PAC auth-pointer linking succeeds.
- Updated package/LegacyDisplayProbe.cpp to start sheng\_gpu\_power\_probe\(\) after NativeLegacyDisplay reaches stage 10 and wait up to 8 s for AGXAccelerator publication before launchd/backboardd starts, plus added an optional gpu-hud=1 5x7 bitmap GOP framebuffer overlay rendering live GPU/ZAP/Metal/Turnip diagnostic rows.
- Extended the gpu-hud=1 overlay in package/LegacyDisplayProbe.cpp \(with package/FuxiGpuHud.h and scripts/build-fuxi-legacy-display-27.py\) to display ZAP stage/PA/X0/X1 and native\_adreno\_cp\_aperture\[0..3\], the IO-coherence probe row, and live Adreno740 open-refusal/hang/recovery/hangcheck snapshots.
- Removed the temporary GOP bitmap HUD overlay \(kHudFont5x7/fuxiDrawGpuHud\) from package/LegacyDisplayProbe.cpp and unused HUD stubs from scripts/build-fuxi-legacy-display-27.py after b927b7f reached the live iOS 27 SpringBoard desktop on hardware, leaving an unobstructed display while retaining the 45 s zero-transfer console fallback.
- Registered the retained 1080x2400 BGRA8888 GOP scanout mapping with qcom\_usb\_debug\_register\_framebuffer\(\) in package/LegacyDisplayProbe.cpp \(with QcomXnuUsbDebug include path in scripts/build-fuxi-legacy-display-27.py\) to support live PNG screenshots over USB CDC-ACM.
- Removed the two remaining fuxiDrawGpuHud\(\) calls in package/LegacyDisplayProbe.cpp left over from the Phase 9 HUD cleanup.
- Allocated the USB screenshot RGB staging buffer dynamically via IOBufferMemoryDescriptor::withCapacity\(\) in package/LegacyDisplayProbe.cpp and passed it to qcom\_usb\_debug\_set\_screenshot\_buffer\(\) so QcomUsbScreenshot.c no longer consumes 16 MiB of static kernel \_\_DATA.
- Tracked new GopFramebuffer 2bb3503 headers and added non-Adreno fallback stubs for the new display fence-watch hooks in scripts/build-fuxi-legacy-display-27.py.
- Started native\_touch\_probe\(\) and native\_hid\_input\_probe\(\) in package/LegacyDisplayProbe.cpp after Adreno 740 startup and removed the temporary native\_hid\_input\_events stub from scripts/build-fuxi-legacy-display-27.py now that HidInputProbe.cpp provides it.
- Started sheng\_thermal\_probe\(\) and sheng\_cpufreq\_probe\(\) before sheng\_gpu\_power\_probe\(\) in package/LegacyDisplayProbe.cpp and compiled ThermalProbe.cpp, CpuFreqProbe.cpp, and sm8550\_apps\_smmu\_lock/unlock into libNativeLegacyDisplay.late.a via scripts/build-fuxi-legacy-display-27.py.
- Generalized NativeLegacyDisplay DPU direct scanout in scripts/build-fuxi-legacy-display-27.py \(temporary submodule-preserving transform\) to auto-discover SM8550 DPU 9.2 active SSPP pipes \(VIG 0-3 / DMA 0-5\), active CTL 0-3, boot IOVA/stride, and video vs command-mode CTL\_FLUSH/CTL\_START latch behavior via a safe no-op self-test; upgraded package/LegacyDisplayProbe.cpp USB screenshots to invoke native\_legacy\_direct\_snapshot\(\) and added \[fuxi-dpu\] telemetry.
- Hardware-verified DPU direct scanout and V57AP fb-bgra on Xiaomi 13 \(boot.img sha256 e5ef8e68...\): SMMU display bank 3 stage 1 enabled with 0 faults \(live=61/400\), DPU 9.0 VIG0 \(0x4000\) mask=0x1 CTL 0 \(0x15000\) top=0xf0020000 command mode with TE+autorefresh \(intf1=0/1/1\) latched flush-only in 8.02 ms avg / 11.13 ms max, 100% 8-bit BGRA direct flips \(dir=3 g8=0 g16=0 c8=0 c16=0\), and live 1080x2400 USB screenshot captured via native\_legacy\_direct\_snapshot\(\). Added \[fuxi-data\] persistent store and staged-apps counters to package/LegacyDisplayProbe.cpp.
- Extended package/LegacyDisplayProbe.cpp \[fuxi-data\] telemetry with owner-staged-apps union mount, dynamic LaunchServices drop, and MobileGestalt cache drop status, and invoked native\_source\_storage\_mark\_internal\(\) before launchd startup so asynchronously published UFS block windows carry Internal protocol characteristics.
- Added fuxiStallDiagThread \(stall-diag=10 default\) in package/LegacyDisplayProbe.cpp invoking fuxi\_stall\_diag\_tick\(\) and printing live touch/DPU snapshot counters alongside CPU/memory/UI main-thread state.
- The render server paces its display timer by the presentation times of frame info notifications; without them the timer drifted against the panel refresh \(8333 us against 8290 us\).

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- 120 Hz scanout and brightness control are implemented. Brightness control stops after the screen has been off. Auto-brightness is unconfirmed.

### Next action {#display-next_action}

- Trace brightness requests after a screen off/on cycle.

### Evidence {#display-evidence}

- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/scripts/build-fuxi-legacy-display-27.py)

## Input {#input}

`implemented`

Components: `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- Identify the input hardware, resources and existing component interfaces for this board.

### Configuration {#input-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for input.

### Procedure {#input-procedure}

- Follow the input stage in the porting guide and record the actual commands.

### Development findings {#input-findings}

- Verified Xiaomi 13 \(fuxi\) DTBOs \(dtbo-fuxi-&\#123;3,4,5&\#125;.dts\) enable STMicroelectronics FingerTip FTM5 \(fts@0, st,spi\) on qupv3\_se4\_spi \(0x00a90000, 12 MHz, GPIO 44-47 SPI, GPIO 24 reset, GPIO 25 IRQ, TLMM summary GIC SPI 208, super-resolution 10800x24000, on-chip flash firmware st\_fts\_m3.ftb\) powered by RPMh ldob12 \(1800 mV\) and ldom6 \(3200 mV\).
- Extracted and verified the V57AP iOS 27.0.1 \(24A446\) IOHIDDevice arm64e ABI fixture \(scripts/hid-device-24A446-v57ap.json: vtable 0xfffffe0008314590, 207 PAC-diversified slots, instance\_size 0xd0, gMetaClass 0xfffffe000b9789e0, C2 0xfffffe000a0b3834, D2 0xfffffe000a0b386c\) and confirmed all 220 IOHIDEventDriver/AppleUserHIDEventService PAC slot diversities match ShengHidInput's edge-gesture hook.
- Integrated FuxiTouchProbe.cpp, FuxiTouchBoard.h, TouchBoard.h, HidInputProbe.cpp, FuxiFtsTouch, QcomGeniSpi, and scripts/build-fuxi-touch-hid-27.py with dynamic AOP cmd-db allocation \(zero static 128 KiB \_\_DATA\) and 1080x2400 portrait edge-swipe thresholds \(48 px\).
- Replaced native\_prelink.macho \(arm64-only\) with a local arm64e Mach-O relocatable object parser in scripts/build-fuxi-touch-hid-27.py after NativeHidInput.cpp compiled cleanly for arm64e iOS 27.
- Hardware-verified ST FTM5 touch and V57AP IOHIDDevice on Xiaomi 13 \(boot.img sha256 54def1e4...\): stage 4/4 chip ID 36 40, 12 MHz SPI + SMMU bypass bank 69, irqArmed=1, AppleUserHIDEventService 0x0d/4 published, live tap and bottom-edge swipe contacts verified in UI and USB log. Serialized FuxiTouchProbe::rpmhSend\(\) via AppsSmmuLock for coexistence with CpuFreqProbe mem-bcm.
- Root-caused multi-touch freeze \(dragging a Home Screen icon with finger 0 while flipping pages with finger 1 froze the dragged icon\) to 0-based FTM5 touch IDs \(0..9\) colliding with zero-filled unused slots \(Contact Identifier 0\) in NativeHidInput's 10-finger HID report; updated package/FuxiTouchProbe.cpp to publish 1-based contact IDs \(p\[i\].id + 1, matching ShengNovatekTouch\) and log multi-touch and edge-install counters.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- Ten-finger touch and the power and volume buttons are implemented.

### Next action {#input-next_action}

- Record a device log for the published revision.

### Evidence {#input-evidence}

- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/package/FuxiTouchProbe.cpp)
- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/package/HidInputProbe.cpp)

## GPU {#gpu}

`implemented`

Components: `Adreno740`, `AdrenoMetal`, `AirNir`, `AdrenoFirmware`, `AdrenoPM4`, `ArmSmmu4K`, `Sm8550Platform`.

### Hardware and dependencies {#gpu-inputs}

- Identify the gpu hardware, resources and existing component interfaces for this board.

### Configuration {#gpu-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for gpu.

### Procedure {#gpu-procedure}

- Follow the gpu stage in the porting guide and record the actual commands.

### Development findings {#gpu-findings}

- Verified Xiaomi 13 \(fuxi\) SM8550 Adreno 740 hardware resources \(gpu@3d00000, gmu@3d6a000, gpucc@3d90000, adreno\_smmu@3da0000, gpu\_micro\_code\_region@9b09a000, aop\_cmd\_db\_region@81c60000\) match SM8550/sheng layout; extracted official OS3.0.310.0.WMCCNXM vendor.img GPU firmware confirming identical gmu\_gen70200.bin \(66844 B, sha256 1a2a419c...\) and squashed Xiaomi 13 TrustZone-signed a740\_zap.mbn \(12088 B, sha256 2015e9bb..., supplied out-of-band via FUXI\_A740\_ZAP\_MBN\). Ported GpuPowerBoard.h, GpuPowerProbe.cpp, ShengGmuVotes.c, audit-adreno-platform.py, GMU/SMMU/votes generators, V57AP 24A446 IOAcceleratorES ABI \(scripts/data/ioaccelerator-base-abi-24A446-v57ap.json\), staged AGXAccelerator builder, and NativeAdrenoMetal \(Turnip Darwin + metal2vulkan\) GPU addon + owner trust builder \(scripts/build-fuxi-gpu-addon.py\).
- First GPU CI run verified FUXI\_A740\_ZAP\_MBN\_B64, built Turnip for ios27 \(18.1 MB\), and built the arm64e Rust metal2vulkan bridge \(127 MB\), then failed at NativeBridgeMetalFrontend.mm:2606 because MTLBarrierScopeRenderTargets is API\_UNAVAILABLE\(ios\) in iPhoneOS26.5.sdk. Patched scripts/build-fuxi-gpu-addon.py to substitute the equivalent typed bitmask \(MTLBarrierScope\)\(1UL&lt;&lt;2\) during iOS builds and restore the submodule cleanly afterwards.
- Hardware test of boot.img \(15797ef7...\) booted cleanly into the live animated iOS 27 Hello UI with zero freeze and zero panic, but backgrounds remained black \(no Metal acceleration yet\). Fixed three blockers: \(1\) removed the hardcoded 10-second IOSleep\(10000\) in package/GpuPowerProbe.cpp \(now gpu-delay-ms, default 0\) and synchronized AGXAccelerator publication before launchd starts so backboardd does not race ahead onto software rendering; \(2\) disabled the hardcoded J820AP iPadOS 27 QuartzCore raw-memory writes in NativeAdrenoMetalPlugin.mm:520-561 via scripts/build-fuxi-gpu-addon.py so V57AP backboardd is not corrupted; \(3\) added gpu-hud=1 live GOP overlay to inspect exact GPU/GMU/ZAP/Metal/Turnip rows on hardware.
- The subsequent hardware HUD showed M=5 and D=1, confirming the kernel CP scratch write and fence and accelerator registration, with ZAP stopping at PAS init\_image \(Z=3, combined status -3145797\). Marker 68f2 and W1 showed that backboardd reached the bundled Turnip path but could not open a device. The fuxi addon now selects AGXAccelerator explicitly before the iOS client and render-server paths diverge and shows the Vulkan failure detail in W1. The HUD also shows both SCM result words for PAS init\_image failures. The link between the PAS error and the Vulkan refusal is unverified.
- The bbb3399 hardware retest reached the Vulkan runtime capability check, which refused a memory type. PAS init\_image returned X0=FFCFFFBB and X1=00000000. The fuxi profile now requests coherent owned GPU buffers with gpu-owned-coherent=1. The driver advertises this capability only if the existing bidirectional IO-coherence probe passes, and the HUD shows that probe result.
- An e7d617a RAM boot with fb-gpu=0 and gpu-ttbr=1 restored the animated foreground on fuxi. The Hello background stayed black. The HUD showed a passing coherence probe, O2/12/1 \(granted/refused/closed across all callers\), and a backboardd publish failure at vkEnumeratePhysicalDevices with the result clipped. Its relationship to the open refusals is unresolved.
- On build 28bf3a0 \(boot.img SHA-256 28d781f5b4624410c9d479acaa6ff19bb9727e1654920cd17cd0b8d8d8248bd0\), W1 reported vkEnumeratePhysicalDevices ERROR\_INITIALIZATION\_FAILED in PID 149. The driver recorded CORE E00002C2 for backboardd\[149\] and MercuryPosterExtens\[378\], with O2/12/1 at capture and the coherence probe ON. The open guard checks for a poisoned VM, submit object, or primary ring alongside pointer and address-width checks. The HUD does not identify the first fault.
- With the same payload and only gpu-preempt=0 added \(RAM boot SHA-256 ee77aa568ed801814d1ddf9558e009c00b22c94b2ae381b80c210874c700d3c5\), the loading spinner appeared and the Hello background remained black. W1 again reported ERROR\_INITIALIZATION\_FAILED in backboardd\[159\]. Both backboardd\[159\] and MercuryPosterExtens\[374\] failed at CORE E00002C2 with O2/12/1. Single-ring mode alone did not restore the background.
- On 698d226 the first hang was fence 8, CP read/write 0x78/0x18e, CP\_HW\_FAULT 0. Recovery 1 stopped at step 5 with kIOReturnBadArgument \(outer kIOReturnIOError\), bank status success and FSR 0. backboardd\[162\] and MercuryPosterExtens\[378\] subsequently reported CORE V0 S1 R0 I48 O40 E00002C2. In the pinned Adreno740 host fixture, a mode-1 replay into a client VM waited on a job whose fence had not yet been issued on the reset ring, reproduced step 5 and poisoned the submit object. The replay fix waits for ring 0 to go idle before a CPU table switch. Host checks cover successful replay, a new client open and refusal to change tables while the hardware remains busy. The cause of the original fence-8 stall and the effect on the Hello background are unconfirmed.
- On the 6266205 retest the first recovery returned success \(T0/0, bank and FSR zero\). No open refusal or hangcheck error was recorded in the photographed HUD. Hello, the battery and the home indicator were missing. At H232 and H260 the BR SQE reported PC 0x51b and header 0x70bc8006, BR RPTR stayed at 0x26, and WPTR advanced from 0x560 to 0x1efc. A subsequent boot captured fence 8 with RPTR/WPTR 0x78/0x136 before recovery. At H406 and H424 after recovery the header was 0x70bc8006 and RPTR/WPTR remained 0x26/0x1774. Host reconstruction with the pinned NativeAdrenoCpInit and NativeAdrenoRing placed the wait for RBBM\_PERFCTR\_SRAM\_INIT\_STATUS bit 0 immediately before RPTR 0x78 on cold boot and 0x26 on replay. The probe recognized both status values and a wrapped secondary ring, and rejected mismatched packets or a moving read pointer. The hardware wait target and bit value still need confirmation.
- On fuxi, XNU's managed DRAM starts at 0x900004000 \(&gt; 4 GiB\), so gZapMetadata.allocate\(..., 40, ...\) passed a &gt;4 GiB cacheable address to qcom\_scm\_pas\_init\_image \(returning X0=0xFFCFFFBB and leaving the GPU in secure mode before fence 8's protected 0x050e/0x050f SRAM init\). Updated zapAndSecure\(\) in package/GpuPowerProbe.cpp \(gpu-zap-low=1 default\) to stage the 4 KiB ZAP metadata in a &lt;4 GiB non-cacheable post-UEFI scratch page at 0xC7000000 \(inside DXE Heap 0xBAB00000..0xC7CC0000, outside all DT no-map carveouts\), clean+invalidate to PoC, and unmap before the SMC call, while reporting ZAP stage/PA/X0/X1 and native\_adreno\_cp\_aperture\[0..3\] on HUD row 9. Also made scripts/build-fuxi-adreno740-kits.py clean build/adreno740/fuxi-src before copying and patching.
- Binary comparison against a hardware-verified 28bf3a0-based fuxi boot image \(sha256 76d0487d..., which rendered the live colorful Metal background on this Xiaomi 13\) proved the true root cause of ZAP PAS init\_image X0=0xFFCFFFBB and the subsequent fence-8 0x050f stall: our prior a740\_zap.mbn \(sha256 2015e9bb...\) carried Qualcomm SecTools Test Root \('for testing only'\), whereas the working 12088 B image \(sha256 4d6dc27c...\) carries Xiaomi's production SecureBoot chain \('Generated Xiaomi Root CA1', from modem / /vendor/firmware\_mnt/image\). With the production-signed ZAP, standard gZapMetadata.allocate\(..., 40, ...\) authenticates directly without needing a &lt;4 GiB scratch page. Updated FUXI\_ZAP\_SHA256 to 4d6dc27c..., reverted the unnecessary gpu-zap-low workaround in package/GpuPowerProbe.cpp \(retaining HUD row 9 ZAP/PA/AP telemetry\), and restored fb-gpu=1 \(without gpu-ttbr=1\) in board.toml.
- Hardware boot of b927b7f with the production Xiaomi-signed ZAP \(sha256 4d6dc27c...\), fb-gpu=1, gpu-owned-coherent=1, and dev-fused skip-setup reached the live iOS 27.0.1 SpringBoard Home Screen on Xiaomi 13 \(initial frame pacing still rough due to volatile first-boot shader priming and GOP handoff\). Cleaned up temporary HUD instrumentation: removed patches/adreno740/open-failure-hud.patch, package/FuxiGpuHud.h, sampleRingSramWait\(\) and extra ZAP HUD slots from package/GpuPowerProbe.cpp, while retaining patches/adreno740/cpu-table-replay.patch.
- Added fail-closed QuartzCore \_\_TEXT,\_\_text scanner \(patchFuxiFramebufferBranch\) in scripts/build-fuxi-gpu-addon.py so fb-bgra=1 NOPs the CADeviceIsVirtualized tbnz branch inside IOMFBDisplay::framebuffer\_pixel\_format on V57AP iOS 27 \(24A446\) without hardcoded J820AP addresses, allowing backboardd to present 8-bit BGRA/&amp;BGA surfaces compatible with DPU direct scanout.
- Metal 3.2 and later compilers write a constexpr sampler as an inttoptr constant with bit 63 set; taken for a null pointer, every sample used the unbound slot 0 and Douyin video was one flat colour.
- Runtime shader compiles take 200-700 ms each; the disk cache needs the kernel grant of fuxi-metal-cache-access.patch.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- NativeMetal is the default driver. Weather hangs or ends because custom\_mesh\_vert does not translate \(Cmp missing SSA operand\). GPU suspend is not implemented.

### Next action {#gpu-next_action}

- Give the host translator function constants, reproduce the Weather failure and handle the pointer compare.

### Evidence {#gpu-evidence}

- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/scripts/nativemetal/README.md)
- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/upstream-patches/NativeMetal.patch)
- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/patches/xnu/fuxi-metal-cache-access.patch)

## Network {#network}

`implemented`

Components: `Ath12kWifi`.

### Hardware and dependencies {#network-inputs}

- Identify the network hardware, resources and existing component interfaces for this board.

### Configuration {#network-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for network.

### Procedure {#network-procedure}

- Follow the network stage in the porting guide and record the actual commands.

### Development findings {#network-findings}

- Collect the first network observation, its cause when established, and the resulting implementation decision.
- Added empty package/WifiFirmware.c and package/BluetoothFirmware.c stubs required by build-sheng-source-storage.py for iOS 27 builds; WiFi/Bluetooth bring-up remains deferred.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### Current limits {#network-limits}

- Wi-Fi transfers data but is slow and sometimes fails to join. Bluetooth scans slowly; pairing is untested. The Wi-Fi MAC address is not randomized.

### Next action {#network-next_action}

- Measure Wi-Fi throughput and log a failed 5 GHz join.

### Evidence {#network-evidence}

- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/scripts/build-ath12k-wifi.py)
- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/scripts/build-qca-bluetooth.py)
- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/upstream-patches/Ath12kWifi.patch)

## Audio {#audio}

`implemented`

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

- Speaker playback and microphone capture are implemented.

### Next action {#audio-next_action}

- Record a device log for the published revision.

### Evidence {#audio-evidence}

- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/package/AudioProbe.cpp)
- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/hal/ShengAudioPlugIn.c)

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- Identify the power hardware, resources and existing component interfaces for this board.

### Configuration {#power-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for power.

### Procedure {#power-procedure}

- Follow the power stage in the porting guide and record the actual commands.

### Development findings {#power-findings}

- 24A446: ApplePMGR module start and class initialization ran. No AppleBringUpPMGR, ApplePMGRv2 or ApplePMGRNub instance was observed before the root-wait panic. AMFI matched no ApplePMGRNub in 30 s. See evidence/v57ap-24A446-pmgr-activation.json.
- The iPad and iPhone donor PMGR nodes match AppleT8142PMGR and AppleT8150PMGR respectively. The fuxi boot ADT contains no matching provider node; the physical fuxi DT describes Qualcomm RPMh RSCs and AOSS QMP.
- The device/ Sheng PMGR provider assumes an ApplePMGR class smaller than that registered by V57AP 24A446. The nub size matches; the private provider ABI is unqualified. scripts/check-fuxi-pmgr-layout.py reproduces the size comparison. See evidence/v57ap-24A446-sheng-pmgr-layout.json and evidence/v57ap-24A446-sheng-pmgr-retest.json for the baseline hardware result.
- The 24A446 AMFI matched-nub path requests a 32-bit BPR read/modify/write. The stock fuxi ABL AVB state does not establish a BPR bit mapping. See evidence/v57ap-24A446-amfi-bpr.json.
- Configured \[adt.defaults.u32\] vmm-present = 1 and sleep-disabled = 1 in board.toml for initial bring-up without a bare-metal PMGR provider: static disassembly of fuxi kernel.macho confirmed PE\_get\_default\("vmm-present"\) feeds kern.hv\_vmm\_present and causes AMFI to skip PMGRAON BPR latch rather than panicking with "AMFI: No PMGR?".
- On 6266205 the GPU heartbeat sampled an undrained command ring with the GX power domain on at H406 and H424. The SRAM status probe uses this existing GX-on heartbeat to read register 0x050f when the active ring matches the wait packet.
- Updated zapAndSecure\(\) in package/GpuPowerProbe.cpp to stage ZAP PAS init\_image metadata in a &lt;4 GiB non-cacheable post-UEFI scratch page \(0xC7000000, gpu-zap-low=1 default\) and unmap it before invoking the TrustZone SMC.
- Reverted the &lt;4 GiB gpu-zap-low scratch workaround in package/GpuPowerProbe.cpp after hardware comparison confirmed standard gZapMetadata passes TrustZone PAS authentication once the production Xiaomi-signed a740\_zap.mbn \(sha256 4d6dc27c...\) is used.
- Removed temporary sampleRingSramWait\(\) and ZAP HUD fields from package/GpuPowerProbe.cpp after hardware SpringBoard desktop verification.
- Added package/QcomRpmh.h and package/QcomRpmh.c for AOP cmd-db lookup and apps RSC TCS active-only power rail votes \(ldob12 1800 mV HPM, ldom6 3200 mV\) required to power the Xiaomi 13 ST FTM5 touch controller.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- Battery readings and PD/PPS/MiPPS charging are implemented. Suspend and resume are not.

### Next action {#power-next_action}

- Qualify a board power provider against the SM8550 hardware and the V57AP service contract.

### Evidence {#power-evidence}

- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/package/BatteryProbe.cpp)

## Image assembly {#packaging}

`implemented`

### Hardware and dependencies {#packaging-inputs}

- Identify the image assembly hardware, resources and existing component interfaces for this board.

### Configuration {#packaging-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for image assembly.

### Procedure {#packaging-procedure}

- Follow the image assembly stage in the porting guide and record the actual commands.

### Development findings {#packaging-findings}

- For v57ap 24A446, run 46219415249 measured 95 unique unresolved targets \(123 references\) with an arm64e RELEASE/LTO naming reference, compared with 686 \(1446 references\) without it. The strict profile now builds this reference. The next native run must verify the new reviewed bindings.
- Added board-level patches/darwinboot/&\#123;01-entry-poc-clean.patch,02-video-text-console.patch&\#125; applied and reverted automatically during unixnu build firmware: cleans DarwinEnter instructions to PoC before disabling caches/MMU and sets Video\[1\]=0 so XNU PE\_create\_console enables the live framebuffer text console.
- Removed resolved AMFI developer-mode stubs \(0xfffffe000b131688, 0xfffffe000b1316d8\) from scripts/policies/ios-27.0.1-24A446-v57ap/prelink-regression.json, added scripts/prepare-fuxi-root-policies.py and scripts/make-sparse-root-image.py, and wired TrustCache bundling plus V57AP root-policy signing into .github/workflows/package.yml.
- Fixed hunk line count \(22 vs 24\) in patches/xnu/fuxi-jetsam-thread-wake-guard.patch and verified all board XNU patches with git apply --stat.
- Pinned verified V57AP OS/SystemOS 544-byte signed policy headers, 395-byte owner anchor, and verification records under scripts/policies/ios-27.0.1-24A446-v57ap/&\#123;OS,SystemOS&\#125;/; AMFI stubbed count dropped from 19 to 17 with permanent developer-mode bindings.
- On-device boot with dedicated 32 GiB unixnu partition flashed with userdata-root-sparse.img mounted the verified iOS 27.0.1 \(24A446\) APFS root volume from UFS, completed BSD init, and reached Load\_init\_program: attempting to load /sbin/launchd before panicking on unmapped AMFI call \_query\_trust\_cache\_with\_length \(0xfffffff009229668 -&gt; 0xfffffe000b130ca4\). Added all 22 remaining resolvable V57AP kext bindings \(17 AMFI, 3 Sandbox, 1 APFS, 1 IOGPU/IOSurface, 2 CoreCrypto; 25 stub sites\) to UniXNU/.github/fuxi/fileset-fuxi-24A446-symbols.json and removed their ceilings from scripts/policies/ios-27.0.1-24A446-v57ap/prelink-regression.json.
- On-device RAM-only boot with SystemOS union mount and 512 MiB volatile APFS Data seed mounted disk5s1 \(V57OS\), disk3s1 \(V57SystemCryptex\), and disk2s1 \(Data DBF99C11-BE73-4727-9F3D-51BB56BFADD8\) cleanly and skipped Libignition; launchd failed mapping the final V57AP dyld\_shared\_cache\_arm64e subcache \(address 0x2dd260000 + size 0x285a0000 = 0x305800000 unslid, exceeding xnu-12377's 6 GiB 0x180000000..0x300000000 shared region by 88 MiB with kr=0x1 KERN\_INVALID\_ADDRESS\). Added patches/xnu/fuxi-shared-region-size.patch expanding kernel SHARED\_REGION\_SIZE\_ARM64 to 0x200000000ULL \(8 GiB, 0x180000000..0x380000000\).
- On-device RAM-only boot with the 8 GiB shared region mapped the entire V57AP dyld\_shared\_cache\_arm64e system-wide \('dyld cache mapped system-wide: customer, auth GOTs: unmapped'\) and unnested 0x1ec000000-&gt;0x1ee000000, then launchd exited with SIGSEGV \(namespace 2 subcode 0xb, \_handle\_user\_abort\) because fuxi lacked the arm64e 4K iOS 27 bringup patches \(47-bit T0SZ\_USER=17 for libobjc 43-bit PAC mask, 16 KiB dyld chained-fixup page assembly on 4 KiB kernel + source-page deadlock release, Darwin 26 0x100-byte posix\_spawnattr, security.mac.lockdown\_mode\_state\_public sysctl, 16-bit ASIDs, 4K stack alignment, and user exception register dump\). Added curated patches/xnu/fuxi-ios27-bringup.patch and patches/xnu/fuxi-dyld-pager-source-release.patch from UniXNU-sheng.
- Added patches/xnu/fuxi-watchdog-policy.patch to invoke sheng\_boot\_watchdog\_policy\(\) after native\_owner\_data\_prepare\(\) without requiring CONFIG\_XNU\_BOOT\_PROGRESS.
- Added SpringBoard to default sheng\_exc\_names in patches/xnu/fuxi-ios27-bringup.patch so any SpringBoard exception logs registers and user-space backtrace.
- Added patches/xnu/fuxi-adreno-sandbox.patch \(wildcard NativeSandboxGrantProcess, AGXDeviceUserClient kobject map grant for io\_connect\_map\_memory\_into\_task/io\_connect\_unmap\_memory\_from\_task, and IOUserClient2022 probe guard\) to patches/xnu/series.
- Added native\_pmap\_user\_mappings\(\) in osfmk/arm/pmap/pmap.c to patches/xnu/fuxi-adreno-sandbox.patch so NativeAdrenoMemory::release\(\) checks live user mappings before freeing BO pages.
- Added board-staged Adreno740 patches patches/adreno740/open-failure-hud.patch and patches/adreno740/cpu-table-replay.patch applied to a clean copy of UniXNU/drivers/Adreno740 during scripts/build-fuxi-adreno740-kits.py without dirtying upstream submodules.
- Removed temporary patches/adreno740/open-failure-hud.patch after SpringBoard desktop verification; retained patches/adreno740/cpu-table-replay.patch.
- Added patches/xnu/fuxi-qcom-usb-debug.patch \(guarded by DEVELOPMENT\|\|DEBUG and XNU\_QCOM\_USB\_DEBUG so RELEASE fileset reference builds remain untouched\) to patches/xnu/series for XNU 12377.121.6 USB CDC-ACM console tee, panic drain, and bsd\_autoconf control worker.
- Updated patches/xnu/fuxi-qcom-usb-debug.patch to use XNU 12377's boot\_cpu\_id symbol instead of the removed Darwin 22 master\_cpu global.
- Rebased patches/darwinboot/01-entry-poc-clean.patch onto DarwinBoot@59fcf5d4 and patches/adreno740/cpu-table-replay.patch onto Adreno740@a8a41de8 for zero-fuzz application after syncing UniXNU to upstream f383c9f.
- Added patches/xnu/fuxi-cpu-idle.patch \(exporting sheng\_cpu\_idle\_mach\(\) over recount\_processor\_usage in osfmk/kern/processor.c\) to patches/xnu/series.
- Added patches/xnu/fuxi-staged-apps-union.patch to patches/xnu/series \(ported from UniXNU-sheng iPadOS 27\): bindfs union-mounts OS /private/var/staged\_system\_apps over /Applications when owner-staged-apps=1 before Data mounts over /private/var, and replaces the fixed-UUID native\_ls\_store\_drop\(\) with a dynamic container scan clearing com.apple.LaunchServices-\* at boot so lsd registers all stock iOS apps.
- Corrected hunk line counts in patches/xnu/fuxi-staged-apps-union.patch \(hunks 3 and 4\) and verified clean application with git apply --stat and git apply --check.
- Added patches/xnu/fuxi-8gib-bootstrap-tables.patch \(raising 4 KiB native BOOTSTRAP\_TABLE\_SIZE from 16 to 34 pages in osfmk/arm/pmap/pmap.h so an 8 GiB mapping spanning up to 9 1-GiB L1 regions never exhausts start.s bootstrap tables\), removed obsolete unreferenced patches/darwinboot/02-video-text-console.patch, and updated README.md.
- Added patches/xnu/fuxi-amp-edge.patch, fuxi-edge-matrix.patch, fuxi-edge-prime-cpu.patch \(SM8550 AMP Edge + Prime CPU scheduling\) and fuxi-jetsam-floor.patch \(optional jetsam-min-mb floor in memstat\_set\_memlimits\_locked to stop 15 MiB iconservicesagent/extension Jetsam loops plus rate-limited fuxi-exit crash logging in proc\_prepareexit\) to patches/xnu/series; all 98 patches verified cleanly against XNU 12377.121.6.
- Hardware-verified fe81ace \(boot.img sha256 d877fe2c...\): multi-touch fixed \(multi=77/2/36, 1-based IDs\), AMP Edge + Prime X3 3.16 GHz active \(boot time halved, idle CPU 3-12%, 898 DPU flips\), zero iconservicesagent 15 MiB kills, and captured Preferences\[372\] 0x2182bad2 main-thread hang; added patches/xnu/fuxi-sync-wait-trace.patch \(sync-wait-ms default 200 ms\) in osfmk/ipc/mach\_msg.c to identify the exact peer process blocking Preferences, MobileNotes, SpringBoard, InputUI, and kbd.
- Hardware-verified 1ee28c0 with sync-wait-ms=600: captured 11.5s of synchronous SpringBoard-&gt;iconservicesagent waits at boot, 1.027s Adreno recovery hang \#1, d1 P-core 99% @ 2803 MHz during Notes/keyboard, SpringBoard crossing 550 MB EXC\_RESOURCE watermark during App Library search, Preferences\[358\] RunningBoard 0x2182bad2 timeout, and zero returning &gt;=600ms Mach waits during the keyboard/Cancel stall; removed temporary patches/xnu/fuxi-sync-wait-trace.patch and broadened fuxi-exit logging in patches/xnu/fuxi-jetsam-floor.patch to capture all abnormal SIGKILL/signal exits and watched keyboard/UI processes.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- A full package build yields the metal2vulkan base image. NativeMetal, the sensor service and the Apple ID parts are merged into the add-on afterwards.

### Next action {#packaging-next_action}

- Make the full package build produce the same add-on as the daily image.

### Evidence {#packaging-evidence}

- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/scripts/package.sh)
- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/scripts/repack-bootimg-v4-payload.py)

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- Identify the diagnostics hardware, resources and existing component interfaces for this board.

### Configuration {#diagnostics-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for diagnostics.

### Procedure {#diagnostics-procedure}

- Follow the diagnostics stage in the porting guide and record the actual commands.

### Development findings {#diagnostics-findings}

- Collect the first diagnostics observation, its cause when established, and the resulting implementation decision.
- Added minimal package/BootLog.c \(boot\_log\_state=3, no storage writes\) and empty iOS 27 diagnostic stubs \(BootReset.c, BootProcessProbe.c, BootUiTraceProbe.c, BootProcessWorker.c, BootWatchdogPolicy.c, BootDiagExport.c\) required by build-sheng-source-storage.py; NativeUfs failure paths format UfsRootDiagnostics onto the live framebuffer console.
- Added scripts/prepare-fuxi-data-seed.py to generate a 512 MiB packed volatile APFS Data seed \(DBRDISK1, &lt;= 2 GiB so NativeRamBlock uses sparse RAM with zero UFS writes\) from the V57AP OS image and bind its volume UUID into configs/fuxi\_defconfig.
- Added package/KeyStoreProbe.cpp to register the owned AppleKeyStore state and software key-wrapping service \(aks=1, aks-sls=3\) during native\_legacy\_display\_late\_probe.
- Populated package/BootWatchdogPolicy.c \(disable-watchdogd=1, lite=1, disable-jobs\) to write root-owned /private/var/db/com.apple.xpc.launchd/disabled.plist and disabled.migrated before launchd exec, disabling watchdogd, fairplayd.A2, adid, identityservicesd, locationd, CommCenter, coreduetd, and cameracaptured.
- Added com.apple.coresymbolicationd and com.apple.cameracaptured to lite\_jobs in package/BootWatchdogPolicy.c and cleared disableConsoleOutput before fuxiDisplayDiagThread prints in package/LegacyDisplayProbe.cpp.
- Added V57AP crash-looping daemons \(com.apple.fairplayd.H2, com.apple.aonsensed, com.apple.fskitd\) to lite\_jobs in package/BootWatchdogPolicy.c \(enlarged policy buffer to 4096 B\) and added SBDisableAutoDim/SBDontDimOrLockOnAC/SBDisableIdleSleep to scripts/prepare-fuxi-data-seed.py.
- Added minimal inline no-op package/BootLatencyTrace.h stub for GpuPowerProbe.cpp and recorded verified V57AP 24A446 IOAcceleratorES ABI in scripts/data/ioaccelerator-base-abi-24A446-v57ap.json \(gMetaClass 0xfffffe000b976c78, C2 0xfffffe000a04bc50/0xfffffe000a04bc88, D2 0xfffffe000a04bcc0, getMetaClass 0xfffffe000a04bd30\).
- HUD row 2 prints the sampled SRAM status as eight hex digits after matching the full register wait packet. The host fixture exercised status words 0 and 1, ring wrap, an active indirect buffer, a failed register read and a changing ring pointer.
- HUD row 9 now always reports ZAP stage, metadata PA, init\_image X0/X1 and native\_adreno\_cp\_aperture\[0..3\] alongside row 2's SRAM wait status.
- Retained HUD row 9 ZAP/PA/X0/X1/AP telemetry after reverting gpu-zap-low so hardware tests confirm Z=9 and CP aperture tableMode=2.
- Removed temporary Phase 9 HUD overlay \(gpu-hud=1, FuxiGpuHud.h, open-failure-hud.patch, sampleRingSramWait\) after hardware verification reached the live iOS 27 SpringBoard Home Screen.
- Added scripts/build-fuxi-usb-debug.py and package/BootUsbDebugGlue.c \(SM8550 PSCI SYSTEM\_RESET conduit plus audio/modem diag stubs\) to build and symbol-audit libQcomXnuUsbDebug.a against XNU pe\_kprintf.o.json for USB CDC-ACM kernel logs, remote reboot, and framebuffer screenshots.
- Updated scripts/build-fuxi-usb-debug.py to map master\_cpu to boot\_cpu\_id \(-Dmaster\_cpu=boot\_cpu\_id\) and allow \_boot\_cpu\_id for XNU 12377.121.6 compatibility.
- Staged QcomXnuUsbDebug in scripts/build-fuxi-usb-debug.py to shrink static SOC\_USB\_LOG\_BUFFER\_BYTES from 4 MiB to 64 KiB and replace the 16 MiB static screenshot BSS array with runtime qcom\_usb\_debug\_set\_screenshot\_buffer\(\), reducing libQcomXnuUsbDebug.a \_\_DATA from 20 MiB to 148 KiB so it fits inside V57AP's 1.91 MiB prelink \_\_DATA slot.
- Added package/FuxiTouchProbe.cpp and package/HidInputProbe.cpp with live printf diagnostics over QcomXnuUsbDebug for FTM5 stages 1-4, chip ID, IRQ/DMA status, first touch contacts, and IOHIDFamily/NativeHidInput registration.
- Added package/ThermalProbe.h, package/ThermalProbe.cpp, and package/CpuFreqProbe.cpp with live USB printf telemetry for SM8550 TSENS v2 temperatures, EPSS d0/d1/d2/L3 frequencies, mem-bcm tiers, and touch boost counts.
- Added \[fuxi-dpu\] kernel log telemetry \(SMMU display bank, DPU pipe/CTL auto-discovery, direct flip/latch counters, and BGRA/RGhA format counts\) and direct-scanout-aware USB screenshot capture \(calling native\_legacy\_direct\_snapshot\) to package/LegacyDisplayProbe.cpp.
- Extended scripts/prepare-fuxi-data-seed.py with --gib and --reuse \(via seed-data-grow.py\) for 120 GiB persistent Data seeds, added \[fuxi-data\] persistence/staged-apps logging to package/LegacyDisplayProbe.cpp, and disabled respawning background daemons \(com.apple.pfd, com.apple.fskit.fskitd, com.apple.nearbyd, com.apple.mobile.backupd\) in package/BootWatchdogPolicy.c.
- Added owner-staged-apps union, LaunchServices store drop, and MobileGestalt cache drop telemetry to \[fuxi-data\] in package/LegacyDisplayProbe.cpp.
- Added com.apple.FSKit.fskitd to lite\_jobs in package/BootWatchdogPolicy.c and multi-touch/edge counters to \[fuxi-touch\] logs in package/FuxiTouchProbe.cpp.
- Implemented live stall/CPU/memory diagnostic snapshots in package/BootProcessProbe.c \(fuxi\_stall\_diag\_tick via proc\_iterate, recount\_thread\_time\_mach, get\_task\_phys\_footprint, and ipc\_port\_translate\_send peer resolution for SpringBoard, backboardd, InputUI, kbd, Spotlight, Preferences, MobileNotes, and iconservicesagent\) driven every 10s by fuxiStallDiagThread in package/LegacyDisplayProbe.cpp.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- The whole phone sometimes freezes after some minutes without a panic and the Gunyah watchdog then resets it to fastboot. The cause is not known.

### Next action {#diagnostics-next_action}

- Keep the last interrupt, interrupted address and watchdog stack of every CPU in memory that survives the reset and print them at the next boot.

### Evidence {#diagnostics-evidence}

- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/package/FuxiHwdt.inc.c)
- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/scripts/fuxi-ctl.py)
- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/scripts/fuxi-serial.py)

## sensors {#sensors}

`implemented`

### Hardware and dependencies {#sensors-inputs}

- The phone's own Android sensor configuration and calibration files, packed by scripts/make-sensor-pack.py; never committed.
- The ADSP sensors protection domain over FastRPC and QRTR.

### Configuration {#sensors-configuration}

- The pack is sensors/pack.bin in the add-on.

### Procedure {#sensors-procedure}

- Pull the files from Android, run scripts/make-sensor-pack.py, add the pack to the add-on, boot, then check auto-rotate and the compass.

### Development findings {#sensors-findings}

- iOS 27 takes a 108-byte compass report; its first 88 bytes have the layout of iOS 16.
- The compass fusion code does not fit in the kernel: fuxi-sensord publishes compass and light from user space.

### Completion criteria {#sensors-completion}

- Auto-rotate follows the phone, the compass heading follows the phone, and auto-brightness follows the light sensor.

### Current limits {#sensors-limits}

- Auto-rotate and compass are implemented. Light samples reach iOS; auto-brightness is unconfirmed.

### Next action {#sensors-next_action}

- Check whether CoreBrightness sets a report interval on the light sensor.

### Evidence {#sensors-evidence}

- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/package/SensorsCore.c)
- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/package/fuxi-sensord.m)

## camera {#camera}

`implemented`

### Hardware and dependencies {#camera-inputs}

- Regulators, clocks, reset lines and CCI buses of the four sensors from the Xiaomi 13 device tree.

### Configuration {#camera-configuration}

- The probe is package/FuxiCamSensorProbe.cpp.

### Procedure {#camera-procedure}

- Power each sensor, read its identification register over CCI and compare it with the expected value.

### Development findings {#camera-findings}

- All four sensors are powered by the PMIC regulators and fixed GPIO regulators; there is no external camera PMIC.

### Completion criteria {#camera-completion}

- All four sensors answer, then a frame reaches the camera framework.

### Current limits {#camera-limits}

- Power-up and identification only; there is no image path. The PM8550 flash driver works, the flashlight button is not connected.

### Next action {#camera-next_action}

- Connect the flashlight button, then start the CSIPHY and CSID path.

### Evidence {#camera-evidence}

- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/package/FuxiCamSensorProbe.cpp)

## cellular {#cellular}

`planned`

### Hardware and dependencies {#cellular-inputs}

- Modem firmware, EFS/NV, QRTR/QMI and SIM identity.

### Configuration {#cellular-configuration}

- No baseband component is selected in this revision.

### Procedure {#cellular-procedure}

- Select a baseband component, read the SIM identity, then register on a network.

### Development findings {#cellular-findings}

- No implementation result is recorded for this revision.

### Completion criteria {#cellular-completion}

- The phone registers on a network and carries a data session.

### Current limits {#cellular-limits}

- The phone does not register on the network.

### Next action {#cellular-next_action}

- Choose the baseband implementation to port.

### Evidence {#cellular-evidence}

Collect evidence using the next action.

## video {#video}

`implemented`

### Hardware and dependencies {#video-inputs}

- Iris VPU firmware of the Xiaomi 13 stock image and its carveout at 0x9bb00000.

### Configuration {#video-configuration}

- The VPU serves VideoToolbox through the paravirtualized host in drivers/QcomIris/kernel.

### Procedure {#video-procedure}

- Build with scripts/build-qcom-iris.py, load the firmware, then play an H.264 video in Safari.

### Development findings {#video-findings}

- The firmware carveout is write-combining memory: memcpy and bzero hang the phone there, so VideoProbe.cpp copies with 8-byte volatile writes.

### Completion criteria {#video-completion}

- Hardware-decoded video plays without decode errors.

### Current limits {#video-limits}

- H.264 decoding is implemented. Encoding is not.

### Next action {#video-next_action}

- Record a device log for the published revision.

### Evidence {#video-evidence}

- `source`: [Implementation of this area.](https://github.com/Kerfand/UniXNU-fuxi/blob/8797e079c5448af4a51d467d35d16c720bb2c1cd/package/VideoProbe.cpp)

</div>
