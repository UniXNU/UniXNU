# Xiaomi Pad 6S Pro \(xuliji\)

[xuliji/xiaomipad-6spro-macos](https://github.com/xuliji/xiaomipad-6spro-macos)

<div v-pre>

Xiaomi Pad 6S Pro 12.4 uses shared SM8550 support and board-owned storage, input, firmware and power integration. This record describes implementation coverage and the evidence required for each milestone.

Source record: [porting.toml](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/porting.toml), `2762623d01686276ebde9bd529b03110a47fca5b`.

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
| [keyboard](#keyboard) | `device-verified` |
| [GPU](#gpu) | `implemented` |
| [bluetooth](#bluetooth) | `device-verified` |
| [usb](#usb) | `device-verified` |
| [Network](#network) | `implemented` |
| [Audio](#audio) | `implemented` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |
| [arm64e-os](#arm64e-os) | `planned` |
| [video](#video) | `implemented` |
| [camera](#camera) | `implemented` |
| [rotation](#rotation) | `implemented` |
| [osk](#osk) | `host-verified` |
| [screenshot](#screenshot) | `host-verified` |

## Configuration {#configuration}

`implemented`

### Hardware and dependencies {#configuration-inputs}

- SM8550, the default iPadOS 27.0.1 profile \(24A446\), the macOS 27.3 override \(26C5035r\), and pinned arm64e component sources.

### Configuration {#configuration-configuration}

- board.soc\_source = sm8550; board.os\_profile = ipados-27.0.1-24A446; schema\_version = 2.
- The device owns ShengUfs, ShengHidInput, ShengNovatekTouch and ShengPreflight submodules.

### Procedure {#configuration-procedure}

- Read https://unixnu.com/porting/device-repository and https://unixnu.com/porting/records.
- Run ./unixnu defconfig sheng\_ipados27\_defconfig -D ../UniXNU-sheng from UniXNU.
- Run ./unixnu status --json -D ../UniXNU-sheng and review profiles, components, source pins and patch order.
- For macOS, select sheng\_macos\_defconfig with --os macos-27 and pass --os macos-27 to each build command.

### Development findings {#configuration-findings}

- board.toml names the chip in the device tree \(product-soc-name\). XNU takes machdep.cpu.brand\_string from it, and macOS the Chip line of the About page and of System Information, which said Unknown. hw.cpufamily stays unknown.
- The board selects Android boot header v4 with embedded UNXNFAT1 payload for sheng images, including local, linux-log/linux-ref, and CI desktop packaging.
- The macOS desktop override selects os:configs/macos.config. package.sh uses the board desktop arguments with the preserved installation seed, and macos-lab.yml selects the matching build driver revision.
- The kernel-cache export selects Xcode 26.6 and stages its compiler, classic linker, SDK, resource directory and non-system dylib dependencies. Its staged arm64e compile and partial-link check verifies the exported toolchain.
- The local-input export job selects Xcode 26.6, follows non-system dynamic library dependencies and runs the staged compiler, IIG and linker, then compiles and partially links an arm64e object with the packaged classic linker.
- The macOS lab preserves Data and shader checkpoints. Shader Cache provides manual inventory compilation, progress and stop controls; --shader-cache-view opens its window for inspection.
- The macOS kernel adopts loader-listed free memory outside the managed span using the profile memory map and access checks.
- The macOS profile uses a 6 GiB high-memory window, 64 excluded-range slots and 8 outside-memory slots. The SoC feed is 2dc650ca76ae38715cd0712e60a44b14fe251745; unixnu.lock records the same source.
- The macos-lab workflow builds on macos-26 and selects the core\_ref input, defaulting to main. The workflow revision selects the device sources and pins UEFI. Actions secrets supply the platform identifier and account password; source and dependency caches support incremental builds.
- The runtime payload lists firmware\_tools: scripts/stage-video-firmware.py stages the VPU firmware of proprietary-files.txt under the Data addon's firmware/ prefix. The VPU starts by default; sheng-video=0 leaves it off and vt-paravirt=0 keeps VideoToolbox on its own codecs.
- The kernel adopts the low DRAM bank by default; memory-outside=0 on the command line leaves it alone. The built-in macOS arguments include gpu-pool=0.
- The macOS 27.3 kernel arguments drop -v and serial=3 and add ca-fb-8bit=1, armcpu-edge=1, boot-payload-release=1, thermal=1 and board-clock=7; the macOS payload.adt sets owned\_memory\_size 0x180000000 with owned\_memory\_excluded\_ranges 64 and loader\_inputs. Not yet run on hardware.
- The macOS 27.3 kernel arguments in board.toml include fb-half=2, the reading of WindowServer half-float frames that gives correct colours on hardware.
- The macOS 27.3 override of board.toml keeps the Bluetooth runtime tool with target macos27 and adds bluetooth=1 to the kernel arguments \(864 bytes\); the iPadOS settings are unchanged.
- The 24A446 kernel arguments include keyboard=1, which starts the keyboard cover driver; the 17 and 26 overrides do not.
- The 24A446 profile enables payload.runtime.appsync and appsync=1. The 17 and 26 overrides remove payload.runtime and replace the kernel arguments, so they do not select this adapter.
- Tables merge in ARM64, SoC, OS, device order. Arrays replace inherited selections, so include every required component and fragment.
- The selected defconfig applies after the explicit configuration fragments. Keep OS ABI and IPSW pins in the OS profile.
- The active 23F84 configuration remains minimal. Source storage/input archives are built separately and are not yet selected for boot. OS-profile source pins select the public macOS 26.5 families without claiming binary ABI compatibility.
- feeds.toml pins the SoC source at the commit that holds patches/xnu-12377/series, which board.toml lists as soc:patches/xnu-12377/series; a pin older than that commit leaves the series missing.
- board.toml carries the 27 values at the top level and the differences of the 17 and 26 profiles under os\_overrides, so one branch serves every profile., .github/workflows/package.yml runs scripts/package.sh on a macOS runner with the UniXNU and uefi-sheng checkouts beside the device repository; the platform seed comes from the UNIXNU\_UNIQUE\_CHIP\_ID secret, and the run offers boot.img, payload.img, kernel.macho and the manifest as its artifacts. Run it in a fork and delete the run after downloading them., and the run passes its own GITHUB\_TOKEN to the packaging step for api.github.com, whose anonymous quota a hosted runner exhausts., The kernel archives of the 27 and 26 profiles list build-sheng-source-storage.py after component:ShengUfs, so the source storage archive and root-policies.bin the defconfigs link no longer depend on a leftover of an earlier build., and name scripts/policies/&lt;profile&gt; in --policy-dir, the signed headers the repository ships., and the 27 kernel archives run fetch-adreno-inputs.py and the three prepare-sheng-\* generators before build-adreno740-kits.py, so the generated GMU and SMMU headers no longer come from earlier local runs., with fetch-sheng-dts.py first: the firmware step runs after the kernel step, and the generators read the DTS sources it fetches.
- \[firmware\] preflight lists scripts/fetch-sheng-dts.py before scripts/check-sheng.py, and \[bootimg\] dtb names the device tree it builds \(build/sheng/sheng.dtb\) for the pack step.
- .gitignore keeps policies/\*\*/\*.bin tracked under the global \*.bin ignore: the signed root-policy headers are repository inputs of the storage area.
- .gitignore keeps firmware/\*\*/\*.bin tracked under the global \*.bin ignore.
- The 27 kernel archives end with build-fileset-release-reference.py --tree . --lto, the comparison kernel the prelink step reads.
- .github/workflows/package.yml puts /opt/homebrew/opt/llvm/bin first on the package step PATH: the packaging step needs lld-link of the Homebrew LLVM the tools step installs.
- The tools step also installs cmake: the packaging step builds EDK II BaseTools with it.
- The package step PATH keeps /opt/homebrew/bin ahead of the LLVM tools: dropping it hid the tools step installs \(cmake\).
- The tools step installs lld beside llvm \(the keg-only llvm bottle has no lld-link; the packaging step finds /opt/homebrew/opt/lld/bin through the loader\), and the PATH override is gone: the default runner PATH keeps Apple clang driving the kernel link.
- The tools step installs the complete external set \(dtc, llvm, lld, cmake, mtools, blacktop/tap/ipsw\) and asserts every tool of the flow before the build: mtools builds the payload FAT volume, the ipsw tool fetches the AEA keys of the OS images.
- The keg-only tool check accepts either the llvm or the lld keg for a tool: ls with two paths fails when only one of them carries it.
- The uefi-sheng checkout carries its submodules recursively: the firmware volume builds from Binaries/sheng, itself a submodule.
- The firmware preflight runs the download, extract and import scripts between the DTS fetch and the memory-map check.
- .github/workflows/package.yml pins UniXNU revision be0e4fab0072bceaa8d744a4a6875ba5461cd7ff, which selects the GPU, Metal, display and source-storage latency integration. Existing installations retain their original Data seed through the packaging cache or an explicit seed import.
- The packaging workflow pins the UniXNU commit with the GMEM colour order fix and lazily allocated memory for memoryless attachments.
- The packaging workflow pins the Wi-Fi runtime builder and Data firmware integration; device gitlinks pin the matching Ath12kWifi and Wi-Fi DMA support.
- The 24A446 runtime selects signed Bluetooth userland and bluetooth=1. Other OS profiles remove the runtime stanza.
- drivers/QcomDwc3 is a submodule. The iPadOS 27 prelink roots add the USB stacks, and its boot arguments add usb=1 and aks-sls=3.
- The board's kernel.prelink.roots \(the iPadOS 27 list plus the USB stacks\) replaced every profile's list, so the macOS kernel was prelinked with the iPadOS closure. The list moved to os\_overrides."ipados-27.0.1-24A446"; iPadOS 27, 26 and 17 resolve to unchanged roots and macos-27.3-26C5035r uses its profile list. An os\_overrides remove deletes the merged key, so it cannot drop only the board value.
- The macOS override \(macos-27.3-26C5035r\) removes the iPadOS install entry, seed-edit tool and audio, Wi-Fi, Bluetooth, wallpaper and AppSync runtime layers, and sets ADT chip\_id 6050 \(T6050, Mac17,11\).
- macOS 27.3 kernel\_args omits the iPadOS-only aks-sls=3 override \(PR \#144\); PE\_builtin\_boot\_args combines acm\_fastsim=1, gpu-owned-coherent=1 and vmm-hide=adid,fairplayd,fairplaydeviceidentityd,akd while scripts/stage-devauth-firmware.py is wired in board.toml for keyboard MiAuth \(PR \#145\).
- Default macOS board.toml kernel\_args removes autoreset=7200 and keeps verbose diagnostics \(diag, gpu-trace, log-\*\) opt-in for debug builds; .github/workflows/package.yml updates its UniXNU checkout pin to f5c9e727fa7f so firmware\_tools staging is included.
- Moved kernel-only disable-watchdogd=1 and offline-legacy-cpu-present=1 out of board.toml macOS 27.3 kernel\_args into PE\_builtin\_boot\_args \(alongside gpu-bundle-system=1, preserving explicit =0 overrides and keeping cmdline headroom within the 994-byte limit\).
- .github/workflows/macos-lab.yml updates its UniXNU/uefi-sheng pin from 8156d2e54a9f to 4e782bdcb040 \(PR \#9 M6.0 static Kernel carveout memory reclaim; full git tree audit confirms 4e782bdcb040 is a strict superset of 8156d2e54a9f with zero lost code\).
- .github/workflows/package.yml updates its UniXNU core pin from f5c9e727fa7f to 47657585ad2b \(merged UniXNU \#332 GPU, display, and memory fixes\).
- The macOS 27.3 board.toml profile lowers kern.maxvnodes from 78848 to 32768 \(\~110-180 MiB wired saved while staying well above desktop active vnodes\); verified on 8 GiB sheng R1-R16 \(hw.memsize=7,699.5 MiB, steady used RAM 3.09-3.39 GiB, swap=0\).
- Migrated sheng macOS 27 and iPadOS 27 defaults to 16 KiB CPU + 4 KiB GPU hybrid page tables \(CONFIG\_XNU\_ARM64\_16K\_PAGES=y, CONFIG\_XNU\_NATIVE\_CS\_HASH\_CACHE=n, vm\_compression\_limit=163840\) with optional 4 KiB defconfigs retained; synced all driver submodules and feeds.toml to merged main commits and fixed board.toml archive ordering and CI workflows.
- Installed glslang in package.yml and macos-lab.yml, exported NATIVE\_METAL\_DIR, cached apple-auth-deps for iPadOS 27, and enabled apple\_auth\_compat by default in board.toml for iPadOS 27.
- Updated sm8550 feed pin in feeds.toml and unixnu.lock to UniXNU-sm8550-common 507be685956d29a7e0f256f44547b732618c5375 to supply SM8550 DPU 9.0 catalog headers \(kits/Sm8550Platform/dpu/\).
- configs/sheng\_ipados27\_defconfig passes -Os in CONFIG\_XNU\_EXTRA\_CFLAGS so the 16K iPadOS 27 DEVELOPMENT kernel and archive replays fit in native \_\_TEXT\_EXEC below collection \_\_DATA.
- Bumped UniXNU/uefi-sheng pin in package.yml and macos-lab.yml from 4e782bdcb040 to e0dcc1144a02 \(PR \#11\) so 12 GiB and 16 GiB units use live ABL FDT /memory/reg instead of falling back to the 8 GiB 0x8BB300000 static bank-1-low extent that caused a synchronous external abort at 0x8B9D00000 during DarwinFlush.
- Added explicit 8/12/16 GiB UEFI RAM memory-map targets \(--ram 8gb\|12gb\|16gb\|all in scripts/package.sh, SHENG\_RAM\_GB in scripts/build-uefi-sheng.sh, and ram input in package.yml and macos-lab.yml\) pinned to UniXNU/uefi-sheng 5ab39e04dc2a \(PR \#12\), emitting boot-8gb.img, boot-12gb.img and boot-16gb.img.
- .gitmodules adds drivers/QcomCamera submodule \(UniXNU/QcomCamera @ 87d6e70, gated by cam=1\).
- Updated QcomCamera to 9b42272 \(aligned sensor reset delays, link frequencies, and default exposure/gain\) and wired pure-kernel Virtual UVC 1.1 \(build-sheng-uvc.py, usb-uvc-26C5035r.json, ShengVirtualUvc.cpp, default-on macOS CameraProbe.cpp, cameracaptured re-enabled on macOS in BootWatchdogPolicy.c, policy host tests updated\); existing subsystems are unchanged.
- .github/workflows/package.yml bumps UniXNU/uefi-sheng pin from 39e7a6e to f8cd578 \(PR \#15\) so SEC does not persist PMIC SDAM 0x48=2 \(bootloader\) across normal power-off/on.
- Bumped feeds.toml sm8550 feed to e595ea04228e \(CTL\_LAYER\_EXT4 0x00b8 and 2-LM DPU\_MIXER\_SOURCESPLIT pipe-priority invariant\) and documented default-on 4-layer DPU 9.0 scanout in board.toml \(dpu-layers=1 remains opt-out\).
- Moved DPU 9.0 multi-layer scanout \(commits 0e33453..a9c02a6\) to branch feat/dpu-multilayer and restored main to single-layer ShengDpu9Backend \(sm8550 pin 507be685956d\) while keeping GopFramebuffer static-link compatibility stubs; changed default macOS 27.3 boot-arg aks-data-identity=2 to aks-data-identity=1 \(confirm\_args adds aks-data-identity=2 only on fresh Data initialization\) so upgrades do not silently rotate unique-chip-id AKS keychains and sign out Apple ID.
- Combined \[payload.install\] confirm\_args into one space-separated string entry \("data-reset=1 aks-data-identity=2"\) to match confirm\_titles length in unixnu/payload.py.
- Added configs/companion-pins.toml pinning exact UniXNU \(4a9aab78c1f4\), NativeMetal \(13fdbead6307\), and uefi-sheng \(f8cd5789f336\) commits; updated .github/workflows/package.yml and .github/workflows/macos-lab.yml to check out device first and resolve tags, main, and forks to the pinned commits \(keeping feature-branch matching and explicit overrides\) so every release tag reproduces its exact build.
- On branch feat/sheng-dpu4-latest, updated configs/companion-pins.toml \(UniXNU 9db49d28420e including GopFramebuffer\#33 and AppleKeyStoreState\#13, NativeMetal 19d7e705ad71, uefi-sheng f8cd5789f336\) and feeds.toml/unixnu.lock sm8550 pin \(e595ea04228e\) with 4-layer DPU 9.0 ABI v2 enabled by default.
- Merged feat/sheng-dpu4-latest into main, added drivers/NativeTouchID submodule \(UniXNU/NativeTouchID efd6177d\), and updated configs/companion-pins.toml to main pins \(UniXNU 45d3308c932c, NativeMetal 19d7e705ad71, uefi-sheng f8cd5789f336\).
- Bumped configs/companion-pins.toml to UniXNU 8d507acef18c and NativeMetal 46e522aa14d1 \(NativeMetal\#153 A740 serial compute and overlapping GMEM ordering fixes\) while preserving 3-layer DPU default.
- Bumped configs/companion-pins.toml to UniXNU 114d5fa7cfd0 and NativeMetal 2ff51c48d998 \(NativeMetal\#155 A740 texture barrier and SYSMEM clear coherency fixes\) and drivers/QcomIris to 3944d594347d \(QcomIris\#4/\#5\).
- Pinned drivers/GopFramebuffer to xuliji/GopFramebuffer sheng-truetone commit d6be9ea5692623c8e42fa366892bbf902b1e2ecf: sheng-v1.2.0 display identity/timing/wake changes \(\#34/\#35/\#37\) plus GopFramebuffer\#36 color matrix hooks for True Tone and Night Shift; .gitmodules records the branch.
- Pinned drivers/Ath12kWifi to xuliji/Ath12kWifi sheng-v1.2.2-8021x commit fab3a1ec911ed9d7bc923fb3057130dce67e81a3: PR \#35 sleep/AWDL fixes plus PR \#24 802.1X external-EAP/PMK; .gitmodules points at the public fork so clean package checkouts can fetch the pin.
- board.toml adds com.apple.iokit.IOAudioFamily and com.apple.driver.AppleUSBAudio to os\_overrides.macos-27.3-26C5035r.kernel.prelink.roots on top of the 77-root UniXNU@114d5fa7 baseline for UAC USB audio devices.

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.

### Current limits {#configuration-limits}

- Local overrides can select a different source from the published pin; record the effective source in each verification result.

### Next action {#configuration-next_action}

- Compare the effective status output whenever a profile, source or component selection changes.

### Evidence {#configuration-evidence}

- `source`: [Enabled dpu-ubwc=2 and log-display=1 in macos-27.3-26C5035r kernel\_args \(900 B &lt; 1000 B\) on branch feat/ubwc-scanout-4.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
- `source`: [Round 4 decoder pin: drivers/QcomIris points at xuliji/QcomIris branch sheng-decoder-robustness \(cba5d6ae65e3c154435d54fafb62e1c40ce202e9 on 3944d594\), decoder-only \(\#6/\#8/\#13 plus test fix\). The Ath12kWifi and QcomDwc3 fork URLs and the macOS prelink roots from d811b39 are preserved.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/.gitmodules)
- `source`: [Opt-in Focus Pen pins use xuliji fork URLs on branch sheng-stylus: ShengNovatekTouch bde30ec \(PR \#9 on 3a7a0be\), ShengHidInput 49c3721 \(PR \#12 on 57ad33a\), QcaBluetooth 5e4d141 \(PR \#13+\#14 combined on 2e10ce0\). These xuliji forks are published on the sheng-stylus branch, so a fresh submodule update resolves them. QcomIris is separately pinned to xuliji/QcomIris sheng-decoder-robustness at cba5d6a \(decoder-only\). Ath12kWifi/QcomDwc3 fork URLs and board prelink roots from d811b39 are preserved.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/.gitmodules)
- `source`: [Implementation and configuration described in this section](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
- `source`: [The lite=2 profile disables com.apple.iconservices.iconservicesagent in addition to the lite=1 jobs.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-boot-watchdog-policy.py)
- `device`: [Boot 50d4021e7 with lite=2 recorded no iconservicesagent PID or associated main-thread wait. Settings opened. All app icon artwork was missing from the photographed Home Screen and Dock. The continuous-HID flip median changed from 15.358 to 9.631 ms and P99 from 43.232 to 46.384 ms.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados27-touch-frame-gaps.md)
  Command: <code>fastboot boot sch4.img</code>. Revision: `fe636ce2c24b5f5ef406e2dc70504d2573f00092`.
- `source`: [On 24A446, iconservicesagent runs on demand with FORCE\_SOFTWARE\_RENDERER=0 and CI\_ENABLE\_METAL\_GPU=0. The stock J820 Jetsam profile sets a 15 MiB inactive hard limit and a 1,224 MiB active soft limit.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
- `device`: [On 24A446 boot 41dcdcce, iconservicesagent PID 168 obtained the Adreno 740 Metal device and created a command queue. Eight completed command buffers contained 149 draws. The kernel recorded 495 paired submissions and retirements with zero replays. No fault or exit of that agent was recorded through the 240-second export.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados27-touch-frame-gaps.md)
  Command: <code>fastboot boot ico4.img</code>. Revision: `1c0d9770f6b3cf8de565ba793146c8d5427b979f`.
- `device`: [On cold-cache boot 41ee75ce, the Home Screen displayed complete Settings and App Store icons. The 56 px Wi-Fi, Battery and About cache variants were transparent. All 488 GPU submissions from iconservicesagent PID 139 retired. Launchd recorded a per-process Jetsam termination after 173.752 s.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados27-touch-frame-gaps.md)
  Command: <code>fastboot boot ico4-lock-fix.img</code>. Revision: `571fcc972a4ea3e8c402183ba98a0a8f67a4750a`.
- `host`: [The macOS 27.3 profile and pinned inputs produce the prepared source-built lab image.](https://github.com/rponeawa/UniXNU-sheng/blob/d4f97b86b7bcf239f03ab9fe34bfb1f295901400/reports/sheng-macos27-source-lab.json)
  Command: <code>prepare-sheng-gpu-lab.py --preserve-data</code>. Revision: `d4f97b86b7bcf239f03ab9fe34bfb1f295901400`.
- `source`: [The macOS lab preserves Data and shader checkpoints. Shader Cache provides manual inventory compilation, progress and stop controls; --shader-cache-view opens its window for inspection.](https://github.com/rponeawa/UniXNU-sheng/blob/ef84485040ae364c91caeeed3a1a342a9b40d89d/.github/workflows/macos-lab.yml)
- `host`: [Enabled aks-keybag=1 in macos-27.3-26C5035r kernel\_args \(912 of 1000 bytes\); iPadOS overrides unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 scripts/check-aks-diag-export-host.py &amp;&amp; python3 tomllib check on board.toml</code>. Revision: `7f0c07a38cd81169cc6a79886a826cda2b662197`.
- `host`: [Enabled dpu-vblank=1 in macos-27.3-26C5035r kernel\_args \(925 of 1000 bytes\); verified live on sheng 8GB \(5115/5115 flips/irqs, fault=0, spur=0, mean=4922us, max=9192us, err=0x0, to=0\).](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>fastboot boot boot-8gb-dpu-vblank.img &amp;&amp; ssh sysctl kern.unixnu_disp_diag</code>. Revision: `0dfcbc71a304246a65f9076e6ca19d1c11026d53`.
- `host`: [The macOS integration resolves the SM8550 GENI UART and video interfaces from the selected platform source.](https://github.com/UniXNU/UniXNU-sheng/pull/99)
  Command: <code>python3 scripts/run-local-kernel.py --sdk SDK --tools TOOLCHAIN -- build kernel prelink -D ../UniXNU-sheng --os macos-27 --data-ramdisk installed-data.dbr --skip-preflight</code>. Revision: `ef015993fb686b29d915a64463a4adaf03dbf77e`.
- `host`: [The exported Xcode 26.6 compiler, classic linker, SDK and kernel tools build the macOS arm64e kernel and prelink it locally. The current component selection also builds the signed Metal plugin and guarded 256 MiB lab payload.](https://github.com/UniXNU/UniXNU-sheng/commit/9ea98e5b491c96883e5ea55659d8e0b9feb7ab33)
  Command: <code>python3 scripts/run-local-kernel.py --sdk SDK --tools TOOLS -- build kernel prelink -D DEVICE --os macos-27 --data-ramdisk installed-data.dbr --skip-preflight</code>. Revision: `9ea98e5b491c96883e5ea55659d8e0b9feb7ab33`.
- `host`: [The macOS desktop release completed with the selected profile and local build inputs. The 972-byte boot argument string matches the manual desktop image.](https://github.com/UniXNU/UniXNU-sheng/commit/9890389dd7c7a1ec0f7dcdab62cb979fd2bb0cbe)
  Command: <code>scripts/package.sh --os macos-27</code>. Revision: `9890389dd7c7a1ec0f7dcdab62cb979fd2bb0cbe`.
- `host`: [The Xcode 26.6 and Python 3.14 CI release completed. Its 972-byte kernel command line matches the local manual desktop build.](https://github.com/UniXNU/UniXNU-sheng/actions/runs/43848064083)
  Command: <code>scripts/package.sh --os macos-27 --uefi ../uefi-sheng</code>. Revision: `6a99956461d3808e36ba2047e18cf6083a6dcb82`.
- `device`: [The v0 desktop and reader images passed the runner preflight. Capture sbd840-26c4b6aa6 reached the desktop without input, returned after 204.555 seconds, exported a fresh log through Linux and finished in responsive fastboot. The test preserved Data.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-unattended-desktop.md)
  Command: <code>AUTORESET_SECONDS=180 ADDON=autologin-unlocked-addon.bin scripts/run-sheng-unattended.sh sheng-macos27-desktop.img 420</code>. Revision: `ac5daa1710800d80adc8a385b65e55eb85ad5658`.
- `host`: [The core\_ref workflow source matches the dispatched CI version. The input selects the core checkout and defaults to main; the active macOS lab run selects core 6d059b16c2f09f2f6911d5a5c1ee0d8ee4c866f5.](https://github.com/UniXNU/UniXNU-sheng/pull/118)
  Command: <code>git diff --exit-code fd225e4d444b840e2749d60a71cc02a70ea3792e 855a9a65ff15a96b2c44429e0deed21c59cbf28a -- .github/workflows/macos-lab.yml</code>. Revision: `855a9a65ff15a96b2c44429e0deed21c59cbf28a`.
- `host`: [The deliberate unavailable-core workflow run was accepted and failed during checkout. Build-input and kernel-record cache saves both reported skipped under the successful-image publication condition.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-lab-cache.md)
  Command: <code>gh workflow run macos-lab.yml --ref fix/ci-cache-publish-after-build --field core_ref=0000000000000000000000000000000000000000 --field root_storage=false</code>. Revision: `f08e5c5e1449ecc0730a335e66978c52732f451b`.
- `host`: [Extended owned\_memory\_outside\_reserved from 0xd0000000:0x10000 to 0xd0000000:0x11000 to reserve the 4 KiB low-DRAM WC page at 0xd0010000 for Dual-DSI CMD DMA on all board memory sizes.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 scripts/check-display-standby-host.py</code>. Revision: `4839727859a2c9403542807b17597e223355857a`.
- `host`: [Removed ca-free-wakeup=1 from macos-27.3-26C5035r kernel\_args \(now 875 bytes, &lt;1000 B\) after decoupling the PR \#75 WindowServer finishExternalUpdate: hook in NativeMetal\#79. Host-verified only; awaiting on-device verification.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 tomllib check on board.toml</code>. Revision: `80f5551caab4f028bbdd38b1ee5640125166fe2b`.
- `host`: [Added AppPredictionClient signed-text fixup \(dyld\_shared\_cache\_arm64e.11 +0x7389ac4\) in macOS 27.3 board.toml so firmlinked user apps and Safari appear in Apps.app; TOML syntax validated.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 tomllib check on board.toml</code>. Revision: `732eb51fb83c06f7d7dc0fc62fba09fc4193f0e1`.
- `host`: [Removed leftover bring-up debug boot-arg log-display=1 from macos-27.3-26C5035r kernel\_args \(keeping standard log=1\); TOML syntax validated.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 tomllib check on board.toml</code>. Revision: `532d4a8c1ac122cde7fe7522ac2d65428a5789eb`.
- `host`: [Enabled awdl=1 \(AirDrop\) and als=2 \(QSH ALS auto-brightness with TFTP/FastRPC sensorspd and embedded OS3.0.305.0.WNXMIXM sensor configs\) in macos-27.3-26C5035r kernel\_args.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 tomllib check on board.toml &amp;&amp; kernel_args byte-length check (899 bytes &lt; 1000)</code>. Revision: `2407e9e0bd9a35406cc36f6d4cc71a01f91fbded`.
- `host`: [Expanded owned\_memory\_outside\_reserved from 0xd0000000:0x11000 to 0xd0000000:0x70000 \(16 KiB-aligned within the 76.94 MiB conventional low-DRAM gap 0xd0000000..0xd4d00000\) to provide dedicated &lt;4 GiB DMA windows for ShengFastRpc metadata \(0xd0020000, 16 KiB\) and listener heap \(0xd0030000, 256 KiB\).](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 tomllib check on board.toml &amp;&amp; python3 scripts/check-sensors-fastrpc-host.py</code>. Revision: `abfc6515f41bd86db9f3dd34ba9b4d2a3d6b6fef`.
- `host`: [Enabled dp=3 in macos-27.3-26C5035r kernel\_args \(930 B &lt; 1000 B\) for USB-C DisplayPort Alt-Mode external display with DPU 9.0 UBWC 4.0 and INTF\_0 VSync IRQ; host-verified only, awaiting on-device external monitor verification.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 scripts/check-sheng-dp-host.py &amp;&amp; python3 tomllib kernel_args length check (930 bytes &lt; 1000)</code>. Revision: `2b4662bca3615c412d73f565cc78d0d57639986e`.
- `host`: [product-soc-name = Snapdragon 8 Gen 2 under adt.product.string. On sheng \(12 GiB, macOS 27.3 26C5035r\) the same change ran in a local image; this branch itself has not been built into an image. There, machdep.cpu.brand\_string and the Chip line of system\_profiler SPHardwareDataType read Snapdragon 8 Gen 2.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 scripts/check-gpu-power-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `58f8ebb380fc71c1c2833c94a9a616ba10edb5e5`.
- `host`: [Updated companion-pins.toml for v1.0.1 to UniXNU e839161d2405ef2fcb4bea26ba72e6203aabc1bf \(PR \#457, including Adreno740 \#48, GopFramebuffer \#32, and NativeMetal \#140\) and NativeMetal 6e484f522ef620d1fa93a58a32f3f27ea054b43e \(PR \#140\), keeping uefi-sheng f8cd5789f33614fabee0901fbb512b050efbaa58; check-companion-pins.py PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/configs/companion-pins.toml)
  Command: <code>python3 scripts/check-companion-pins.py</code>. Revision: `46b3bcfd634b5dfc3276d9299291d51598a9de23`.
- `host`: [v1.2.0: ErhaiStatus profile/LaunchAgent and ShengBootSwitch policy check PASS; boot menu timeout 8 s; ADT product name Xiaomi Pad 6S Pro 12.4; previous Data-preserving workflow settings retained. tomllib requires Python 3.14 locally; the CI runner provides Python 3.12.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>/opt/homebrew/bin/python3.14 scripts/check-sheng-boot-switch-host.py &amp;&amp; python3 -m py_compile scripts/build-boot-runtime-sheng.py</code>. Revision: `fb1f16298b656532900c99cb6665e743ceb265d4`.
- `source`: [macOS 27.3 auto-rotation configuration: added QuartzCore IOMFBDisplay::use\_assembly\_surface \(+0x5de5d24\) and CoreUI part=9 \(+0x6fcd28c/+0x6fcd7b4\) text\_fixups, ADT partially-occluded-display=0, and the build-sheng-rotate-agent addon tool. The macOS kernel\_args keep als=2 and add no orient= or dpu-layers= override \(4-layer DPU scanout remains default\); the macOS profile's artwork-device-subtype=1986 is not overridden. configs/status-profile.json5 adds the real auto-rotate preference-toggle \(org.erhai.sheng-rotated Locked, invert, notify org.erhai.sheng-rotated.prefs\) and ShowControl.auto-rotate=true.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
- `source`: [Standalone project migration: ErhaiStatus platform.github points to xuliji/xiaomipad-6spro-macos while the built v1.2.1 image and reports remain attributed to the predecessor xuliji/sheng-macos-install build. Device profile semantics are unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/configs/status-profile.json5)
- `source`: [License migration for the standalone xiaomipad-6spro-macos project: original project contributions and docs are MIT \(LICENSE\); upstream-derived files keep BSD-2-Clause-Patent \(LICENSE-BSD-2-Clause-Patent, THIRD\_PARTY\_NOTICES.md\). Configuration, profile GitHub field, boot switch and package workflow name references updated; no device behavior changed.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/LICENSE)
- `source`: [Release-process guard added: pull requests to main that change non-documentation files require a successful package workflow run on the exact PR head commit. Branch protection requires this Package evidence check together with porting-record; documentation-only changes pass without a package run. No device behavior changes.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/.github/workflows/main-gate.yml)
- `source`: [Kernel arguments now include gpu-dcvs-display-wake=2 so WindowServer display-wait hints can wake and boost the GPU even while a non-WindowServer Metal client is active. The macOS macOS-27.3 line is 976 bytes, under the 1000-byte limit. Other boot arguments and devices are unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
- `source`: [macOS 27.3 addon\_tools appends scripts/build-sheng-osk.py after the display override and rotation agent. Kernel arguments stay 976/1000 bytes and text\_fixups stay 7/32, with no vkbd, OSK, rotation or display-path boot argument added by this work.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
- `source`: [The combined Ath12kWifi fork at xuliji/Ath12kWifi serves sheng-v1.2.2-8021x at fab3a1ec \(parents 6f50d56d PR \#35 and 171a58a3 PR \#24\). WifiNet 802.1X wiring and the pinned driver are reproducible from a clean checkout; enterprise-AP hardware acceptance remains pending.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/.gitmodules)
- `source`: [NativeMetal pin bumped from 2ff51c48 to 9d25294954cbc1aa51a91db5a9c285644639af6d = pinned tree + NativeMetal PR \#92 only \(pm4-a740: drop colour writes to attachments a render pass leaves nil, 2 files +80/-2\). The commit is published on the public fork xuliji/NativeMetal branch sheng-pr92; host C++ and Rust suites pass and no FFI/schema/ABI pin change is involved. Packaging workflow repository and inputs remain unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/configs/companion-pins.toml)

## Firmware and boot {#firmware}

`implemented`

Components: `ShengPreflight`.

### Hardware and dependencies {#firmware-inputs}

- uefi-sheng firmware, stock firmware DTB, GOP handoff, PSCI SMC interface and vendor firmware inventory.

### Configuration {#firmware-configuration}

- firmware.dsc = Platforms/Xiaomi/shengPkg/sheng.dsc; firmware.config = sheng.
- proprietary-files.txt records input paths and provenance.
- The firmware DSC and FDF embed UniXNU, UniXNUDxe, DarwinBoot, UniXNURamDiskDxe, DiskIoDxe and FAT support.

### Procedure {#firmware-procedure}

- Run ./unixnu build firmware -D ../UniXNU-sheng --uefi ../uefi-sheng.
- Record the firmware commit, output FD and handoff memory map before a boot attempt.
- Build the payload, then run ./unixnu bootimg with the firmware DTB. Inspect boot.json ramdisk\_bytes and the required firmware modules.

### Development findings {#firmware-findings}

- The macOS boot transport uses a SHA-256-pinned qualified firmware template. The current build replaces only its DarwinBoot PE; the other 53 inner-FV modules, BootShim, firmware DTB collection and encoded Android OS metadata remain unchanged. A 187 MiB payload keeps the image below the qualified 193 MiB boundary. QEMU verifies the loader handoff and a menu that waits for input; sheng reached the desktop after explicit Data initialization on 2026-11-15. The newly built full firmware volume is not qualified by this compatibility result.
- The board stores FAT payloads as independently UEFI-compressed 1 MiB chunks. The encoded ramdisk limit is 199229440 bytes; UniXNURamDiskDxe exposes the logical FAT through a 1 MiB cache.
- The sheng firmware profile enables SHENG\_BOOT\_GUARD. SEC verifies the SDAM bootloader reboot reason and arms the 30000 ms Gunyah watchdog. DXE pings every 2 s within a 180 s firmware budget and hands the armed timer to XNU at ExitBootServices. The matching kernel takes over at EARLY\_BOOT with uefi-watchdog=1, pings the running timer and starts its servicing thread.
- The Wi-Fi runtime fetches WCN7850 amss.bin, m3.bin and board-2.bin from linux-firmware revision a4ce85e98a33fa1021c31d1887fc2dffed27e8dd into .cache/firmware/wcn7850 and checks their sizes and SHA-256 values against firmware/wcn7850/manifest.json.
- proprietary-files.txt has a Video section: qcom/sm8550/sheng/vpu30\_4v.mbn, extracted into .cache/firmware and staged into the Data addon at build time. The VPU loads it from /private/var/ngpu/firmware at its first power-on.
- proprietary-files.txt pins nanosic/MCU\_Upgrade.bin, the keyboard controller image, under Keyboard.
- The firmware DTB is an input to boot-image assembly. XNU consumes the separately generated ADT.
- The sheng preflight component belongs with board integration and its firmware requirements.
- The shared UniXNURamDiskDxe reads the Mu-Silicium entry-argument HOB and FDT initrd range to publish the payload block device. ShengBootMemoryDxe owns memory expansion.
- Configured menu entries require a payload FAT filesystem containing EFI/UniXNU/unixnu.toml. Check the UNIXNURAMDISK initrd block-device status when entries are absent.
- fetch-sheng-dts.py writes the firmware device tree at build/sheng/sheng.dtb and the copy the GPU generators bind to at build/adreno-firmware/sheng.dtb.
- firmware/novatek/novatek\_nt36532\_n81a\_fw\_csot.bin is the pinned touch firmware of proprietary-files.txt; the build reads the extracting machine cache first and this copy on a clean checkout.
- board.toml \[firmware.image\] pins the official fastboot archive \(url, SHA-256, MD5, bytes\); the firmware preflight downloads it, streams out only the porting inputs, deletes the archive and generates Binaries/sheng in the firmware checkout from them. No extracted binaries live in any repository.
- A completed extraction skips both scripts: porting-inputs.json records the archive as deleted with the pinned source url and SHA-256, so a rerun rebuilds Binaries/sheng without downloading again.
- import-sheng-uefi.py regenerates Binaries/sheng only when its manifest differs from the cache: a matching tree is left in place.
- Wi-Fi firmware files are pinned by firmware/wcn7850/manifest.json and packaged under the shared Data directory; VFS loading waits for addon installation.
- Bluetooth firmware and NVM files are pinned by firmware/bluetooth/manifest.json and staged by scripts/stage-bluetooth-firmware.py under firmware/qca in the Data addon.
- proprietary-files.txt pins devauth.mbn under the Keyboard section for QTEE WN8030 cover authentication \(PR \#145\).
- Added FPC1020 fingerprint and WCN7850 firmware manifests and unified stage\_firmware.py staging helpers with clean missing-firmware handling for OSS CI runs.
- scripts/build-uefi-sheng.sh accepts SHENG\_RAM\_GB \(8, 12, or 16\), cleans stale MemoryMapLib objects before invoking EDK II build, and passes -D SHENG\_RAM\_GB to select the matching 8/12/16 GiB uefi-sheng memory-map target.
- scripts/stage-fingerprint-firmware.py skips absent owner-supplied fpcsheng.mbn/keymint.mbn TAs with a warning unless UNIXNU\_REQUIRE\_FINGERPRINT\_TA=1, keeping all fetched firmware strictly verified in zero-config CI.
- scripts/extract-sheng-firmware.py and scripts/download-sheng-firmware.py now retain images/keymint.mbn and images/NON-HLOS.bin from the pinned sheng fastboot archive, reconstruct fpcsheng.mbn via scripts/extract-fpcsheng.py, verify both TAs against firmware/fingerprint/manifest.json, and stage them in .cache/firmware/qcom/sm8550/sheng/ automatically.
- Updated scripts/stage-fingerprint-firmware.py documentation references from scripts/fp/README.md to drivers/NativeTouchID/README.md.

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- Boot-image assembly requires the selected firmware DTB and proprietary input files.

### Next action {#firmware-next_action}

- Capture firmware revision and memory reservations with the next image verification.

### Evidence {#firmware-evidence}

- `device`: [Firmware fb2b2ae1: the kernel-entry probe waited before EARLY\_BOOT with a 120 s PSCI reset fallback. Fastboot returned 70.503 s after the boot command, before that fallback. The configured hardware watchdog timeout was 30 s; elapsed time includes firmware startup.](https://github.com/rponeawa/UniXNU-sheng/blob/9dc8a4143932caaade50c02cfe1323b5f9fa1965/reports/sheng-early-watchdog.json)
  Command: <code>python3 scripts/prepare-sheng-watchdog-probe.py known-boot.img watchdog-probe.img --uefi ../uefi-sheng --fd SILICIUM_UEFI.fd --dtb sheng.dtb; fastboot -s SERIAL boot watchdog-probe.img</code>. Revision: `011f452ac016a67664a63a879a62f506fc133796`.
- `device`: [The encoded ramdisk was 72935112 bytes. Fastboot acknowledged boot in 1.978 s and answered getvar product 76.221 s after the command. The firmware watchdog was configured for 30 s and the kernel-entry reset fallback for 120 s.](https://github.com/rponeawa/UniXNU-sheng/blob/8d4eae0/reports/sheng-packed-watchdog.json)
  Command: <code>fastboot boot packed-watchdog-probe.img</code>. Revision: `9525a4674bf775e8373d5e3e2b3cf15882d75287`.
- `source`: [Implementation and configuration described in this section](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/proprietary-files.txt)
- `source`: [Shared FDT initrd block-device publication; board memory policy remains in uefi-sheng.](https://github.com/rponeawa/UniXNU/blob/9113590/package/UniXNUPkg/Driver/UniXNURamDiskDxe/UniXNURamDiskDxe.c)
- `host`: [2026-10-26: DEBUG firmware and a 219283456-byte boot image built for the minimal arm64e kernel. DarwinBoot accepts arm64e capability bits. The kernel was relinked with legacy threaded starts, all 103192 fixups were walked, and the source corecrypto HMAC was regenerated after the entry and panic probes. Prior notes report fastboot download and boot returned OKAY; kernel and userspace execution remain unobserved. This handoff only rechecked the existing image SHA-256 against the archived manifest; it did not boot this image. The recorded base revision has uncommitted build changes.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados26-boot-build.json)
  Command: <code>shasum -a 256 ../UniXNU/out/sheng/ipados-26.5.2-23F84/sheng_ipados26/boot/boot.img</code>. Revision: `2ab05c11ae80e8b59dac2d312f627e78cacc0fca`.
- `host`: [The compressed-FAT firmware builds and the packager applies the 190 MiB encoded-ramdisk limit.](https://github.com/rponeawa/UniXNU-sheng/blob/d4f97b86b7bcf239f03ab9fe34bfb1f295901400/reports/sheng-macos27-source-lab.json)
  Command: <code>prepare-sheng-gpu-lab.py --preserve-data</code>. Revision: `d4f97b86b7bcf239f03ab9fe34bfb1f295901400`.

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmCpu`, `ArmDTPlatform`.

### Hardware and dependencies {#cpu-inputs}

- SM8550 CPU affinities, GIC distributor at 0x17100000, redistributors at 0x17180000, 0x40000 stride and 19.2 MHz timer.
- PSCI uses SMC. All eight CPUs are enabled; the DTS tags cpu0 to cpu2 \(A510\) as an E cluster and cpu3 to cpu7 as a P cluster with unixnu,cluster-type.

### Configuration {#cpu-configuration}

- dts/sheng.dts includes sm8550.dtsi; shared CPU and interrupt definitions come from the SoC source.
- Kernel arguments select smp=1 and armcpu-spi-ipi=1.

### Procedure {#cpu-procedure}

- Compile the board DTS and inspect enabled CPUs, GIC ranges and timer properties in the ADT.
- Record per-CPU entry, timer interrupts and inter-processor interrupt delivery.

### Development findings {#cpu-findings}

- macOS 27.3: timebase-user=1 lets userspace read the 5/4 scaled timebase without a trap; the kernel changes libsystem's counter path in place after code signing validation. Not yet run on hardware.
- armcpu-edge=1 with the two-cluster matrix of zzzzzzzzzzz-sheng-edge-matrix.patch lets an idle P core take waiting E work; without the argument no thread moves between the clusters \(macOS runs 56 to 61: the busiest E core at 90 % or more in 13 to 28 % of the rows\). Not yet run on hardware.
- The cores are registered without a power gate latency, so every IODelay of a thread blocks on a timer; armcpu-idle-latency-us sets one \(default 0\).
- cpufreq=4 is in the macOS 27.3 kernel arguments; the probe runs there unchanged.
- CPU affinity values are hardware identifiers. Enabled CPU count and MPIDR affinities must be checked together.
- GIC register ranges must use translated physical addresses from the hardware tree.
- XNU accepts work interval operations 6, 7 and 8 \(interval start, update and finish\) through patches/xnu/native-work-interval-instance.patch in UniXNU; without a performance controller they only succeed.
- patches/xnu/zzyf-sheng-amp.patch runs the Edge scheduler with the E and P clusters from the ADT; UI work stays on the P cluster and coreduetd is stopped.
- Added a short-lived HID-triggered CPU frequency boost hook in package/CpuFreqProbe.cpp to support 120 Hz desktop interaction responsiveness without altering OPP limits.
- The cached text snapshot distinguishes frequency votes from hardware state and adds gated turbo state. The raw LUT ABI v2 preserves all 40 rows of each captured domain. The final single-core turbo row is separate from normal levels and respects cpufreq-cap; touch and frame floors remain non-turbo. The saved cf2 test observed a 3187200 kHz vote with 2956800 kHz hardware samples, followed by protection fallback; sustained turbo operation is not qualified.
- The current development version consumes completed thermal snapshots, refuses unknown LMh state and stale samples, adds a 768 MHz E-domain floor \(cpufreq-e-min\), and issues load-tier MC0/SH0 BCM votes in governor mode \(cpufreq-mem-bcm\). The user reported this version built and booted successfully on 2026-12-01. This submission copies the three CPU/thermal source files unchanged from that development checkout; no new build, host regression or hardware operation was performed during submission.
- BCM requests retain the shared apps-SMMU lock across a delayed completion; only the governor thread reclaims ownership. Confirmed completion publishes the saved target tier/votes and increments sends before releasing ownership. The governor reconciles the confirmed tier before choosing a new target. Host regressions cover blocked competing ownership, incomplete commands, late completion and tier-zero release. A permanently stalled request keeps shared clients blocked; device recovery qualification remains outstanding.
- CpuFreqProbe routes its power votes through QcomPMGR and the cpu frequency snapshot host checks pass.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- CPU selection and frequency policy are board inputs; SoC topology describes all cores.

### Next action {#cpu-next_action}

- Attach per-CPU and interrupt observations for the selected firmware and image.

### Evidence {#cpu-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/dts/sheng.dts)
- `device`: [Boot da1dbd496 recorded 6,680 exact SpringBoard samples with CPU IDs, 6,679 ready Arm PMU readings, 8,485 DVFS windows and main-thread Mach wait durations. The five busy long flips had maximum votes in all 82 governor windows. A synchronous XPC wait involving iconservicesagent overlapped 4.444 seconds of a flip gap.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados27-touch-frame-gaps.md)
  Command: <code>fastboot boot sch3.img</code>. Revision: `948a8b8696e56c0ab74a4a1ee22753744ea462e3`.
- `source`: [Replaced the unconditional over\_any 75% P-cluster cliff with ACK-aligned E-first shedding \(d0 82/66/55% above 85/90/95 C or P LMh, never below gEFloorKHz=768 MHz\) plus efficiency-knee d0 framing caps \(1344/1017.6/902.4 MHz when d2\_busy &gt;= 500 or Gold-shed latched\), d1 LMh anti-overvoltage clip \(2323.2/2188.8/2054.4 MHz\) and multi-Gold phantom d2 3187.2 MHz vote blocking on shared VDD\_APC1, default edge-gold-lmh-shed=1 fixed Stage-1 1-core A710 WFI parking \(0xBFu, 3 Gold + 1 Prime; optional adaptive Stage-2 0x9Fu in mode 2\), smooth P/Prime thermal curves \(98..106 C and 100..107 C\), DDR mem-thermal 90/85 C hysteresis, PR \#171 TRAPPING/SLEEPING enforcement with fail-closed stale-snapshot retention, native\_adreno\_submit\_count\(\) frame-floor tracking, non-sticky LMh backoff, and XNU Prime X3 \(CPU 7\) role-based steering/preemption. Verified by host ASan/UBSan suites check-thermal-policy-host.py, check-cpufreq-snapshot-host.py, and check-thermal-level-host.py.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ThermalPolicy.h)
- `host`: [Added panel-off P-core/SPI parking, Wave B1 bright-screen CPU/DDR idle saver \(cpufreq-bright-save=1\), bright-screen quiet L3 307 MHz scaling with SPI-burst debounce, desktop HID boost, and thermal/anti-LMh controls; 24/24 cpufreq snapshot host suites and thermal policy host suite PASS; CpuFreqProbe.cpp compiles cleanly with XNU flags and -Werror.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/CpuFreqProbe.cpp)
  Command: <code>python3 scripts/check-cpufreq-snapshot-host.py &amp;&amp; python3 scripts/check-thermal-policy-host.py</code>. Revision: `c3a70473c8895809b54ede6125962e810e260b7e`.
- `host`: [Wired IOMobileFramebufferLegacy::protectionBits\(\) ABI/JSON \(slot 367 macOS 26C5035r, slot 263 iPadOS 24A446, NATIVE\_LEGACY\_PROTECTION\_BITS=1\) and weak\_import native\_external\_display\_active clamshell guards in CpuFreqProbe, GpuPowerProbe, and ThermalProbe \(cpu area\). All host suites PASS \(cpufreq panel-off-park 55 checks\). Not run on hardware.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/legacy-display-26C5035r.json)
  Command: <code>python3 scripts/check-cpufreq-snapshot-host.py &amp;&amp; python3 scripts/check-gpu-power-host.py &amp;&amp; python3 scripts/check-thermal-policy-host.py &amp;&amp; python3 scripts/check-thermal-level-host.py</code>. Revision: `548c70c0bf32b0f1f9fb71d986d23272c9f2e4d5`.
- `host`: [Passed effPressure instead of lagging liveThermLevel to sheng\_mem\_bcm\_effective\_max\_tier\(\); 24/24 cpufreq snapshot suites and thermal\_policy\_host PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/CpuFreqProbe.cpp)
  Command: <code>python3 scripts/check-cpufreq-snapshot-host.py &amp;&amp; python3 scripts/check-thermal-policy-host.py</code>. Revision: `4c623073f91a583af0cbcab39436e44ec866019c`.
- `host`: [Reported requested, capped, and failed mem\_bcm tier votes in CpuFreqProbe.cpp; all 24/24 cpufreq snapshot host scenarios PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/CpuFreqProbe.cpp)
  Command: <code>python3 scripts/check-cpufreq-snapshot-host.py</code>. Revision: `732eb51fb83c06f7d7dc0fc62fba09fc4193f0e1`.
- `host`: [Set sheng\_bright\_save default to 0 to disable heuristic CPU/DDR bright-screen idle overrides and align with mainline scaling behavior; all 24/24 cpufreq snapshot scenarios PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/CpuFreqProbe.cpp)
  Command: <code>python3 scripts/check-cpufreq-snapshot-host.py</code>. Revision: `2407e9e0bd9a35406cc36f6d4cc71a01f91fbded`.
- `host`: [ShengTelemetry publishes per-cluster current/max kHz, hottest CPU and GPU temperature, GPU ceiling and active refresh rate; CpuFreqProbe telemetry copy and thermal-level host checks PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/CpuFreqProbe.cpp)
  Command: <code>python3 scripts/check-thermal-level-host.py</code>. Revision: `fb1f16298b656532900c99cb6665e743ceb265d4`.

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- Handoff DRAM at 0x80000000 with size 0x80000000; splash reservation at 0xb8000000 with size 0x2b00000.
- The macOS high-memory request is 0x180000000; the outside-memory table describes the low bank. Device DMA requires controller stream IDs, address widths and ownership.

### Configuration {#memory-configuration}

- device\_tree.source = device:dts/sheng.dts; include\_dirs = \[soc:dts\].
- payload.adt.owned\_memory\_size and firmware reservations describe separate allocations.

### Procedure {#memory-procedure}

- Compare firmware RAM ranges, reserved regions, DTS ranges and ADT memory-map entries.
- Check DMA buffers against controller address width, cache policy and SMMU mapping before submitting work.

### Development findings {#memory-findings}

- On sheng, macOS 27.3 build 26C5035r reported hw.memsize 6914097152 and an active VM compressor.
- The macOS ADT provides 8 outside-memory slots and preserves the audio DSP buffer at 0xd0000000 for 64 KiB. The kernel keeps up to 16 adopted runs after reservation splitting. The boot capture records hw.memsize and kern.boot\_payload\_memory.
- The host keyboard HID fixture checks one reusable input descriptor across varying lengths, concurrent producers, reentrant callbacks and partial-start cleanup. The IOMemoryDescriptor stub is test-only and does not change device DMA policy.
- On sheng with macOS 27.3 \(26C5035r\), run139 exercised 5120 MiB of incompressible allocations, swap-out and swap-in. Before pressure the compressor stored 287653 pages in 101994 pages \(2.82:1\). Swap grew to four 1 GiB files, the test exited 0, and pressure returned to normal after release. No compressor or swap policy change was needed. Capture excerpts and limits: reports/macos27-memory-run139.md.
- macOS 27.3: DarwinBoot lists the free memory outside the kernel's window \(the low DRAM bank, about 867 MiB by the firmware's map\) and the kernel adopts it as ordinary VM memory, page by page after a probe load \(458 MiB on hardware, hw.memsize 6.37 GiB\). The aperture addresses of that memory lie below the kernel's static region, outside the addresses the kernel map's ranges share. The built-in arguments keep the GPU pool off \(gpu-pool=0\); the rest is memory another owner keeps \(the probe's load is refused\) and stays untouched. payload.adt owned\_memory\_outside\_reserved keeps the audio driver's DSP buffer \(64 KiB at 0xd0000000\) out. The GPU pool of package/GpuMemoryPool.cpp is used only by a kernel that does not adopt the memory.
- macOS 27.3: the kernel window starts at DRAM bank 1 \(0x880000000\) and spans the inaccessible range 0x8BB300000..0x8C0000000; DarwinBoot lists that range and firmware-held memory and the kernel leaves them out \(expected hw.memsize 5811 to 6067 MiB, was 4864\). Not yet run on hardware.
- The macOS kernel was built with the embedded jetsam policy: 196 highwater kills in five boots \(com.apple.dock.extra 113, iconservicesagent 62\); on the macOS target the highwater and compressor-thrashing kills are removed, as in Apple's macOS kernel.
- The sheng WLAN node exports the wlan ADT name used by wifid matching. It adds service-discovery metadata to the shared DTS; DRAM reservations and DMA resource ownership continue to use the existing board and controller descriptions.
- Physical register translation and CPU virtual mappings have different purposes. Preserve physical resource ranges in hardware descriptions.
- GPU and UFS use different SMMU instances and stream assignments.
- The DTS carries each CPU's cluster type for the ADT \(see the cpu area\).
- The GPU memory host fixture uses the current trace and task-role interfaces. Image backing reuse and deferred physical release are bounded by the Metal runtime; foreground placement and room-worker allocations can still overlap.
- The exported Bluetooth node carries transport encoding and baud as little-endian u32 properties; its runtime MAC address is derived from the chosen platform identity.
- The macOS outside-window handoff accepts up to 64 firmware free ranges, matching the exclusion table capacity; the fixed 64 KiB ADSP buffer remains reserved. This changes descriptor capacity, not the installed DRAM size.
- BCM requests retain the shared apps-SMMU lock across a delayed completion; only the governor thread reclaims ownership. Confirmed completion publishes the saved target tier/votes and increments sends before releasing ownership. The governor reconciles the confirmed tier before choosing a new target. Host regressions cover blocked competing ownership, incomplete commands, late completion and tier-zero release. A permanently stalled request keeps shared clients blocked; device recovery qualification remains outstanding.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- The DTS declares the current handoff window and splash region; memory sizing requires the selected firmware map.

### Next action {#memory-next_action}

- Record the firmware memory map and each DMA consumer when changing reserved memory.

### Evidence {#memory-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/dts/sheng.dts)
- `device`: [On sheng, macOS 27.3 build 26C5035r reported hw.memsize 6914097152 and an active VM compressor.](https://github.com/rponeawa/UniXNU-sheng/blob/ef84485040ae364c91caeeed3a1a342a9b40d89d/reports/sheng-macos27-first-boot.json)
  Command: <code>scripts/run-sheng-unattended.sh sheng-macos27-inherited-prime.img 7500</code>. Revision: `c30fec292042b44537bf764468e6a15d658f21b6`.
- `source`: [Memory info from upstream PR \#414: ShengMemoryInfo parses SMEM item 603 \(SMEM\_DDR\_INFO\) and the late probe publishes NUL-terminated dram-type/dram-vendor on IODeviceTree:/chosen for System Information SPMemoryReporter; both legacy-display builders compile the new object. Host check 27 checks plus builder/LegacyDisplayProbe wiring PASS. No memory sizing or SMEM layout change.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengMemoryInfo.cpp)

## Storage and root {#storage}

`implemented`

Components: `ShengUfs`, `VirtioMmioBlock`, `RamBlock`, `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- UFS host 0x01d84000/0x3000; PHY 0x01d80000/0x2000; GCC base 0x00100000.
- GCC AXI, AHB, UniPro, symbol and PHY auxiliary branches; power domains and firmware link state.
- Apps SMMU at 0x15000000, UFS stream 0x60, context-bank ownership, DMA width and cache maintenance.
- LUN 0 uses 4096-byte blocks; userdata spans LBAs 3094592 through 64007162.

### Configuration {#storage-configuration}

- iOS 17 uses CONFIG\_XNU\_NATIVE\_UFS=y. The 23F84 source adapter uses the deferred source archive with native-source-storage=1 native-ufs-root=1; do not also install the old personality.
- userdata defines OS and SystemOS windows. 23F84 payload.adt.root\_match\_volume\_uuid = 546DFF4A-4172-4026-9F1B-7FDAD45F3D2E.

### Procedure {#storage-procedure}

- Read https://unixnu.com/porting/ufs with this storage record.
- Inspect clock enables, power state, HCE/HCS, link state, request-list base and SMMU mappings before changing controller ownership.
- Validate SCSI capacity and GPT reads, then publish root windows and mount the configured root UUID.
- Verify persistent Data writes on the documented Data allocation with a recovery image available.

### Development findings {#storage-findings}

- SourceStorage registers the macOS platform power callback before storage startup, leaving XNU filesystem sync and unmount ordering unchanged. The registration does not access or modify userdata.
- SourceStorage records its family, policy, service and log initialization stages when storage-probe is selected.
- On sheng, macOS 27.3 mounted Data as writable APFS. The captured swap total and usage were both zero.
- make-userdata-full.py --raw ROOT\_IMAGE PARTITION\_BYTES OUTPUT preserves the complete root image and uses zero FILL chunks for the rest of userdata. This initializes persistent Data and diagnostic regions for a fresh installation.
- Storage maintenance and throughput diagnostics convert Mach absolute-time intervals through the kernel timebase. Raw controller measurements retain the hardware-counter frequency.
- Verified-root tables of header-only policies are read and authenticated whole at bring-up, but only a SHA-256 of each 4096-byte table page stays wired \(about 1 MiB for the macOS 27.3 windows instead of 130 MiB of tables\). A block takes its table page from a wired cache of native-vroot-cache MiB \(default 8\) shared by all windows, or reads it from the .vroot object through the transport, checks it against the kept page hash and caches it; a page that does not match refuses every block it covers. native-vroot-cache=0 keeps each whole table wired. The UFS row shows vt \(hits, misses, reads, evictions, waits, refused pages\) and vtc \(cache pages, wired KiB\). Not yet run on hardware.
- macOS 27.3: cs-lazy=1 authenticates a 16 KiB signed block when one of its pages is first validated instead of reading every image whole when its signature is added. Not yet run on hardware.
- Both block devices report Medium Type Solid State; before, every disk logged isssd 0 and swap, read-ahead and I/O throttling used their rotating-disk values. Not yet run on hardware.
- On macOS 27.3 no volume and no swap is encrypted; UFS command slots never ran out \(32, peak 13\). The signature pass over the dyld shared cache \(6873 MiB, about 30 s of every boot in one thread\) runs on every processor.
- ShengUfs also owns the apps SMMU stage 1 windows for the display bank \(dpu-scanout\) and the WiFi endpoint \(wifi=2 or more\); both are off by default.
- An idle AHB branch may report CLK\_OFF with hardware gating enabled. Check enable and gating bits together.
- SMMU bypass still has address-width constraints. Validate every DMA range and context-bank assignment.
- ShengUfs contains controller access, GPT/window parsing and sheng Data/log policy. Reuse each layer according to its inputs.
- iPadOS 26 source-interface build: ShengUfs and all 15 public IOStorageFamily 337.100.1 compilation units produce arm64e iOS 26 objects. Verified-root policy flags remain enabled; four root-path host suites pass ASan/UBSan.
- The Wi-Fi SMMU window is now 128 MiB: the mainline firmware/CE/DP allocation exceeded the previous 48 MiB window on device; stream ownership and 32-bit IOVA base remain unchanged. The display bank's TCR2 SEP field \(bits 17:15\) is set so IOVAs with bit 31 translate. The userdata reserve past the log and its export region is readable through native\_ufs\_import\_read and is never written by the driver.
- scripts/policies/ipados-\* carry the signed root-policy headers \(manifest.header.bin, trusted-key.bin, verification.json\) of each OS profile; the kernel archives pass scripts/policies/&lt;profile&gt; to build-sheng-source-storage.py with --policy-dir, and the full block tables stay local inputs of the userdata image., and .gitignore keeps scripts/policies/\*\*/\*.bin tracked under the global \*.bin ignore.
- ShengUfs runs up to 32 commands at once: the request list sits on a write-combined page of its own \(as Linux's coherent DMA memory on this non-coherent stream\) and slot s uses entry s; without that page 16 slots use the even entries of region A. Completion takes the controller interrupt \(GIC SPI 265, UTRCE, UTRD interrupt bit\) and wakes only the slots whose doorbell bits cleared; a wait spins for 200 us \(native-ufs-spin-us\), one WFE between polls instead of 2 us timer pauses, then sleeps on the interrupt, earlier if another thread waits for its CPU; native-ufs-wait=0 restores the timer pauses and 2 sleeps at once. The UFS row shows where commands complete, the spins and the commands still in flight. Not yet run on hardware. Page-aligned buffers are read and written by DMA through a PRDT of up to 1 MiB per command. A full slot pool hands a freed slot to its oldest waiter.
- The link runs HS-G5 Rate A on two lanes in FAST mode as the boot firmware left it \(PA\_TxGear and PA\_RxGear 5, PA\_PWRMode 0x11\). ufs-bench=1 runs, before the boot goes on, the read tests of the Linux reader's ufsbench on the same LBAs of the root image, compares zero copy with the data-area path, prints the results into the message buffer and restarts into fastboot. scripts/linux-ufsbench.py runs the same tests on the same LBAs under the mainline Linux reader, unattended; scripts/compare-ufsbench.py compares the two.
- NativeRamBlock serves direct Data requests without its gate: reads take no lock, a write holds its page range and the flush lock shared and commits its bits under one lock, a flush holds the flush lock exclusive. A synchronize with no write since the last flush sends no command.
- macOS mounts Data at /System/Volumes/Data. The system volume's /private is empty; /etc, /var and /tmp resolve through the /private firmlink of /usr/share/firmlinks. APFS sets firmlinks only for the Data volume of the system volume's own group, and the owner Data volume is on another device, so macos-owner-data-firmlinks.patch sets each listed firmlink with vnode\_setasfirmlink after the mount and follows firmlinks on name cache misses.
- The macOS Data seed comes from /System/Library/Templates/Data \(about 0.8 GiB\). Its entries are owned by root and service accounts \(\_windowserver, \_mdnsresponder, \_postfix and others\), so scripts/make-macos-data-seed.py copies it with ditto as root; the iPadOS seed is written with owners off \(uid 99\).
- The Data seed is carried in every payload beside the 137 MiB macOS kernel, and the packed format holds at most 256 MiB, so the 0.8 GiB template is not copied whole: files below private/, Users/, Library/Preferences/ and Library/Keychains/ \(267 files, 18 MiB\) are copied, and the other 13004 files become links to the system volume's template, as macOS does for Data.symlink-patterns. The copy goes through a scratch volume so the seed image holds no blocks of the replaced files; the macOS payload volume is 192 MiB.
- A fresh macOS userdata image leaves the persistent Data overlay blank. The 210 GiB seed requires the explicit Initialize macOS Data and boot entry \(data-reset=1\) before writable Data is available; ordinary Boot preserves the existing overlay. Setup Assistant and account settings come from the selected seed.
- The macOS storage checkout identifies verified UFS windows as internal media so Disk Arbitration can mount the App cryptex before login.
- drivers/ShengUfs is pinned to 02a67a796f0c \(ShengUfs PR \#13\), exposing pooled UFS descriptor read and RPMB W-LUN SCSI hooks used by QcomDevAuth.
- drivers/ShengUfs pins the merged multi-UPL Wi-Fi DMA contiguity fix \(8f7ea0f20e\), resolving the 64 MiB MAX\_UPL\_SIZE\_BYTES truncation on the 96 MiB DMA window; verified on sheng R9-R16 with 0 UFS or DMA faults.
- Updated ShengUfs submodule to 16 KiB-safe 16x64 MiB DPU SMMU tables with per-range TLBIVA, runtime-only UFS WriteBooster flags, and non-quarantining QSEE RPMB pass-through \(native\_ufs\_rpmb\_transfer\).
- SourceStorage starts the small ShengButtons IOKit service in the macOS-only block after ShengBootSwitch and before ShengOrient/user space; the UFS/storage root path, startup order and boot arguments are otherwise unchanged by the screenshot chord.

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory.
- Reads: SCSI capacity, GPT and known blocks are correct; OS/SystemOS windows stay within userdata.
- Root: the configured volume mounts and launchd starts. Persistence: writes survive reboot within the allocated Data region.

### Current limits {#storage-limits}

- The SoC DTSI exports host and PHY ranges. GCC and UFS SMMU handling currently use constants and operations in ShengUfs.
- The root transport uses a polled request slot. Its firmware adoption path requires a usable existing request list.
- 23F84 now has deferred source storage registration, original IOStorageFamily/APFS loading, signed policy sidecar handoff and build selection. These latest changes have not been built or run: the user explicitly stopped testing. Runtime class/interface compatibility, root mount and persistence remain unqualified. See reports/ipados26-source-storage-runtime.json.
- The macOS Data template has 19 entries with the restricted flag \(Library/StagedExtensions, private/var/db/oah and others\). With System Integrity Protection enabled on the build Mac no process may set that flag, so make-macos-data-seed.py copies them without it and fails on any other copy error; on the device those Data directories are not SIP-protected.

### Next action {#storage-next_action}

- Record clock/PHY/reset initialization ownership and the SMMU stream before adapting this driver to another board.

### Evidence {#storage-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/UniXNU/ShengUfs/blob/e2b32cc429e8cf1501161c1d8c517f8994ceb9b2/NativeUfs.cpp)
- `host`: [Source-interface compile audit with uncommitted workspace changes; source and object hashes are recorded. Link/runtime/edge qualification remain false. Historical device results in this area apply to iOS 17.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados26-source-drivers.json)
  Command: <code>cd ../UniXNU &amp;&amp; python3 scripts/build-sheng-source-drivers.py --tree out/sheng/ipados-26.5.2-23F84/sheng_ipados26/tree --device ../UniXNU-sheng --storage-source out/driver-sources/IOStorageFamily --hid-source out/driver-sources/IOHIDFamily --with-storage-family</code>. Revision: `2ab05c11ae80e8b59dac2d312f627e78cacc0fca`.
- `device`: [Every read test \(4 KiB to 1 MiB, queue depth 1, 8 and 32, random and sequential\) matches or exceeds the mainline Linux 7.2 ufshcd-qcom driver on the same tablet; worst ratio 1.013 \(4 KiB at queue depth 8\). 1000 zero-copy reads match the data-area path.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/SourceStorage.cpp)
  Command: <code>boot with ufs-bench=1 and read the UFS log; ufsbench on the Linux reader over the same LBAs; three runs each</code>. Revision: `fd420df000f43213d9cd019725abff0849c98c72`.
- `source`: [The macos-27.3-26C5035r override selects the UniXNU macOS profile, whose macos-owner-data-firmlinks.patch mounts owner Data at /System/Volumes/Data and sets the firmlinks; not yet run on the device.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
- `source`: [\[os\_overrides."macos-27.3-26C5035r".payload.runtime\] data\_seed\_tool selects UniXNU scripts/make-macos-data-seed.py, which copies the system volume's Data template with owners as root.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
- `host`: [The source-built kernel includes the owner Data path and the pinned verified-root policy inputs.](https://github.com/rponeawa/UniXNU-sheng/blob/d4f97b86b7bcf239f03ab9fe34bfb1f295901400/reports/sheng-macos27-source-lab.json)
  Command: <code>prepare-sheng-gpu-lab.py --preserve-data</code>. Revision: `d4f97b86b7bcf239f03ab9fe34bfb1f295901400`.
- `device`: [On sheng, macOS 27.3 mounted Data as writable APFS. The captured swap total and usage were both zero.](https://github.com/rponeawa/UniXNU-sheng/blob/ef84485040ae364c91caeeed3a1a342a9b40d89d/reports/sheng-macos27-first-boot.json)
  Command: <code>scripts/run-sheng-unattended.sh sheng-macos27-inherited-prime.img 7500</code>. Revision: `c30fec292042b44537bf764468e6a15d658f21b6`.
- `host`: [The selected ShengUfs b6fe07b307eeddc5e258c9d5d4387b968a55e4e9 source compiles and links in the macOS 27.3 kernel; the validated integration mounts its sealed root and persistent Data volumes.](https://github.com/UniXNU/UniXNU-sheng/pull/99)
  Command: <code>python3 scripts/run-local-kernel.py --sdk SDK --tools TOOLCHAIN -- build kernel prelink -D ../UniXNU-sheng --os macos-27 --data-ramdisk installed-data.dbr --skip-preflight</code>. Revision: `ef015993fb686b29d915a64463a4adaf03dbf77e`.
- `host`: [The complete SourceStorage startup, authenticated root policies and native UFS runtime compile and link in the macOS kernel. The original Data seed and volume UUID are retained.](https://github.com/UniXNU/UniXNU-sheng/commit/9890389dd7c7a1ec0f7dcdab62cb979fd2bb0cbe)
  Command: <code>scripts/package.sh --os macos-27</code>. Revision: `9890389dd7c7a1ec0f7dcdab62cb979fd2bb0cbe`.
- `host`: [Storage startup exposes policy, APFS, class-registration, UFS, Data and log-writer checkpoints. The source compiled with the configured kernel records and the complete macOS kernel prelink passed.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-sleep-wake.md)
  Command: <code>configured macOS kernel build, production ABI audits and existing diagnostic host checks</code>. Revision: `5d8fedb97a1834db292fdc8f2b09b95c2c9fdb2e`.
- `host`: [Bumped drivers/ShengUfs to 7d6a27c5678887b490b0783ce63a3098197905ca \(UniXNU/ShengUfs\#22\): streams PRDT directly into slot UCD and removes PRD recursion in hostRead4k/hostWrite4k/hostReadRuns \(hostRead4k stack frame 1168 B -&gt; 288 B\). ASan/UBSan RootCommands tests PASS.](https://github.com/UniXNU/ShengUfs/commit/7d6a27c5678887b490b0783ce63a3098197905ca)
  Command: <code>clang++ -std=c++17 -Wall -Wextra -Werror -Wno-unused-function -fsanitize=address,undefined tests/RootCommands.cpp</code>. Revision: `7d6a27c5678887b490b0783ce63a3098197905ca`.
- `host`: [Bumped drivers/ShengUfs to d9cdb02ce0f9a601224612cbbc791dc71c101801 \(UniXNU/ShengUfs\#21\): aligns configureVerification\(\) policy buffer allocation to PAGE\_SIZE for 16K pages.](https://github.com/UniXNU/ShengUfs/commit/d9cdb02ce0f9a601224612cbbc791dc71c101801)
  Command: <code>git update-index --cacheinfo 160000,d9cdb02ce0f9a601224612cbbc791dc71c101801,drivers/ShengUfs</code>. Revision: `d9cdb02ce0f9a601224612cbbc791dc71c101801`.
- `source`: [ShengBootSwitch startup is guarded to macOS; UFS Auto-Hibernate and prior storage changes arrived with the earlier sleep branch. No storage host check was rerun in v1.2.0.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/SourceStorage.cpp)
- `source`: [SourceStorage starts the ShengOrient service for macOS only, after ShengBootSwitch and before user space; UFS/storage start order and roots are otherwise unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/SourceStorage.cpp)

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- UEFI GOP framebuffer, stride, pixel format, splash reservation and board panel/backlight controls.

### Configuration {#display-configuration}

- Select GopFramebuffer; CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY=y; artwork-display-gamut = sRGB.
- vsync=120 requests board display timing.
- dpu-scanout=2 lets the display pipes fetch the compositor surface through a stage 1 window of the display bank \(TCR2 SEP 7\); off by default. The flip waits for the GPU fence of the frame \(always on\).
- backlight=1 starts the backlight driver; backlight-control=0 leaves out backlight-control and the AppleARMBacklight metaclass answer.

### Procedure {#display-procedure}

- Verify GOP address, dimensions, stride and pixel layout before enabling presentation.
- Build the late display archive with the selected OS ABI records, then check display publication and frame presentation.

### Development findings {#display-findings}

- Defer ShengExternalDisplay IOService registration and /arm-io/dispext0 gIODTPlane publication until USB-C DP hotplug \(dp-always-reg=1 restores eager boot registration\), eliminating the 30.003 s IOMobileFramebuffer Ref\_FB=2 vs Act\_FB=1 enumeration timeout at boot and on Photos.app launch when no external monitor is connected.
- A single-plane &amp;BGA external surface on 26C5035r reported a 3840-byte surface stride and a 15360-byte plane 0 stride at 3840x2160. Validation and scanout use the plane pitch when present. The host test covers the fallback when the plane binding or pitch is unavailable.
- A mode change of the external display cuts the running stream, and the sink then loses the link for good: a dock with an AOC 2279W reported DPCD lanes=0/0 until 1.5 s after the change. ShengDp.cpp trains the link again at its own rate after every cut, looks at the link again after an HPD pulse before it gives it up, and brings the same monitor back in the mode it was showing.
- The macOS display archive includes ShengChargeAuth.c with the battery manager and USB role integration. Archive source fingerprints include those inputs.
- The macOS display archive source fingerprint includes the keyboard worker policy header, so scheduling changes invalidate the linked archive.
- The late probe starts the VPU after the GPU power probe \(sheng\_video\_probe\), and the display archive carries the iris driver, the decoder device and the VideoToolbox host; the transport's classes are registered late, as the display's are.
- macOS 27.3: QuartzCore presents half float because the device answers as virtualized \(vmm-present\); ca-fb-8bit=1 makes WindowServer present 8-bit BGRA, which the display pipes scan out directly. Not yet run on hardware.
- macOS: WindowServer presents half-float frames that are already encoded; fb-half=2 in the macOS kernel arguments takes them as such, and the grey cast of the linear reading \(fb-half=1\) is gone on hardware.
- The GENI I2C core also moves buffered transfers of any length for the keyboard cover; the backlight register transfers are unchanged.
- iPadOS 27 reads the nits range from IODisplayParameters.BrightnessMilliNits and sets brightness-nits as signed 16.16. CoreBrightness needs backlight-marketing-table and backlight-calibration-parameters to create the display. BrightnessControl reads LmaxProduct as 4 bytes of 16.16 and LmidProduct and LminProduct as numbers; a zero LmaxProduct makes every slider position the maximum. iPadOS 17 uses brightness and FadePeriod; the service accepts both.
- ADT vmm-present makes MobileGestalt answer IsVirtualDevice, and iPadOS 27 CoreBrightness then selects VMBLControl, which drops every brightness request. AMFI and many frameworks need the answer, so UniXNU scripts/appsync/BacklightMode.m changes only backboardd: initBLControl: gets mode 1 instead of 3.
- The board archive records SmmuBypass.h and AppsSmmuLock.h from the resolved board package directory as Bluetooth build dependencies.
- The 24A446 display adapter declares fixed original targets. XnuPrelink relocates BTI/B stubs after native segment placement; a cached native-slide value is no longer used. The 2026-11-02 device log showed the unrelocated constructor branch jumping to 0xfffffff00dbb4c74 instead of 0xfffffff00a288c74, an excess of 0x392c000.
- The display source and ABI binding are selected independently from the physical panel configuration.
- The board configuration declares sRGB for the current 8-bit framebuffer path.
- scripts/build-gop-legacy-display.py also builds the board driver objects in the display archive, including the ADSP, IPC router, FAT reader and battery manager.
- With dpu=2 DisplayTimingProbe reads the VIG 0 and 1 pipes, CTL 0 and the tear checks; dpu=3 also rewrites the pipe addresses and times the flush latch \(5.4 ms, no start needed: the panel refreshes by itself\).
- Direct scanout: the compositor submits a swap when the command buffer is scheduled, so the flip waits until the GPU wrote the frame; the wait removes the flicker \(content changes of the shown surface fell from 808 to 2 per run\). Direct scanout needs the 8-bit BGRA framebuffer.
- The GENI I2C core also moves 1 to 8 byte writes and 1 to 4 byte reads \(the audio amplifiers use 32-bit registers\); the backlight keeps its 8-bit transfers.
- The legacy display builder now refuses arm64e/iOS 26 before reading original ABI addresses. Its existing use of kernel\_target.TRIPLE does not qualify the iOS 17 class layout for 23F84. Source input transport compilation is independent of this builder.
- The 24A446 adapter creates a BGRA IOSurface through the original IOSurfaceRoot factory, checks allocation and geometry, and transfers its reference to the family default-surface field. The void create\_default\_fb\_surface slot is invoked by the original start method.
- build-gop-legacy-display-27.py reads the device checkout from UNIXNU\_DEVICE \(set by the release\) before the sibling directory name, so a checkout under any name works., and the HID source is the tree pin \(refer/IOHIDFamily of the feed\) instead of a hand-placed driver-sources copy.
- The 24A446 board archive resolves QcaBluetooth from the assembled tree before the device fallback, matching the selected runtime component.
- The late probe starts USB through the weak sheng\_usb\_probe, and the board package build compiles QcomDwc3.
- The macOS display archive source fingerprint also tracks NativeAES.cpp, OriginalAESABI.h, SoftwareAesProbe.cpp and software-aes-&lt;build&gt;.json, so a SoftwareAES change rebuilds it.
- AppleARMBacklight publishes force-brightness-control and grants WindowServer/corebrightnessd write access for macOS physical backlight control \(PR \#146\).
- scripts/build-gop-legacy-display-27.py records AppleARMBacklight.cpp, ShengBattery.cpp and ShengBattmgr.c in build-report.json source\_sha256.
- Bound IOMobileFramebufferLegacy::finfoSupportIOSharedQueue \(slot 461, PAC 0xd3c1\) in scripts/legacy-display-26C5035r.json and wired M4.8 direct-scanout ABI headers \(queuedAfter, NativeScanReturn, NativeLatchSchedule, NativeSnapshotPin, NativeTimedPresent\) in scripts/build-gop-legacy-display-27.py.
- scripts/legacy-display-26C5035r.json binds the native legacy relbufinfo notify dispatch paired with GopFramebuffer\#14 \(120 Hz latch-up escape and 64-frame estimator\); verified Obs5Bench 9/9 PASS \(119.4-119.6 FPS\) on 3048x2032@120 Hz.
- The shared board-object source list adds CpuFreqSnapshot.h so snapshot ABI changes invalidate its build input hash; display behavior and the native display ABI are unchanged.
- scripts/build-gop-legacy-display-27.py compiles WifiAwdl.cpp and hashes WifiAwdl\*.h and WifiLogExport.h into the macOS archive fingerprint; display behavior and the native display ABI are unchanged.
- Added ShengDpu9Backend.cpp registering SM8550 DPU 9.0 \(NT36532E 3048x2032, 2-LM DSC 1.1, multi-layer, QSEED4, NV12/P010, UBWC 4.0, DSPP color, bidirectional GPU/DPU sync\) with GopFramebuffer NativeDpuBackend.h and aligned DisplayTimingProbe.cpp mappings to PAGE\_SIZE.
- Added UNIXNU\_ALLOW\_MISSING\_FIRMWARE=1 fallback for nanosic/MCU\_Upgrade.bin in scripts/build-gop-legacy-display-27.py; display objects are unchanged.
- scripts/build-gop-legacy-display-27.py now builds WifiAwdl.cpp unconditionally so iPadOS 27 receives the non-macOS AWDL link stubs; display objects are unchanged.
- LegacyDisplayProbe.cpp guards macOS-only native\_legacy\_request\_layout, sheng\_ethernet\_probe, sheng\_software\_aes\_probe, and sheng\_devauth\_probe under XNU\_TARGET\_OS\_OSX, and LegacyDisplaySupport27.c provides non-macOS kernel-link stubs for iokit\_physical\_descriptor\_close\_notify, ml\_static\_mfree\_prepare, and sheng\_devauth\_\* hooks.
- scripts/build-gop-legacy-display-27.py compiles board C and C++ objects with -Os so native \_\_TEXT\_EXEC stays below collection \_\_DATA on iPadOS 27 16K prelink.
- Updated ShengDpu9Backend.cpp and removed deleted pen headers from scripts/build-gop-legacy-display-27.py.
- LegacyDisplayProbe.cpp and build-gop-legacy-display-27.py hook QcomCamera \(gated by cam=1\); display paths are unchanged.
- Updated QcomCamera to 9b42272 \(aligned sensor reset delays, link frequencies, and default exposure/gain\) and wired pure-kernel Virtual UVC 1.1 \(build-sheng-uvc.py, usb-uvc-26C5035r.json, ShengVirtualUvc.cpp, default-on macOS CameraProbe.cpp, cameracaptured re-enabled on macOS in BootWatchdogPolicy.c, policy host tests updated\); existing subsystems are unchanged.
- Upgraded package/ShengDpu9Backend.cpp to NativeDpuBackend ABI v2 with kCapDefaultMultiLayer \(default 4 layers\), DP-safe slot mask 0x0f0f, live DPU\_MIXER\_SOURCESPLIT detection, LM0/LM1 blend stage init, VIG0 QoS snapshot copy, corrected SmartDMA v2.5 REC1 offsets \(0x160..0x17c\), CTL\_LAYER\_EXT4 \(0x00b8\), multi-LM split QSEED4 v3.2 + SW\_PIX\_EXT seam overfetch, full CSC10 clamp/bias, removed-pipe cleanup, UBWC data+meta W1C clearing, 128-entry registry + native\_dpu\_query\_ubwc\_surface, 16-slot tracking, 3-stage scanout-busy handoff, INTF\_1 frameCounter, and sheng\_dpu9\_release\_dma45\(\) wired into package/ShengDp.cpp before CTL\_1 claims DMA4/5; added 7 IOSurface planar/attribute bindings to scripts/legacy-display-26C5035r.json for macOS 27.3 YUV/TransferFunction support.
- Replaced volatile array parameter syntax in ScanoutBusyTracker \(ShengDpu9Backend.cpp\) with pointer parameters to satisfy C++2b -Werror,-Wdeprecated-volatile in kernel builds.
- Deferred original-bindings.S emission in scripts/build-gop-legacy-display-27.py until after scanning ShengExternalDisplay so non-pure IOMobileFramebufferLegacy base slots overridden by NativeLegacyDisplay \(such as slot 100 setProperties in GopFramebuffer@06b3fbf\) and inherited by ShengExternalDisplay are bound automatically.
- Added weak no-op stubs for qcom\_dsi\_backlight\_set\_level, sheng\_backlight\_set\_level, and qcom\_dsi\_backlight\_set\_nits in generated LegacyDisplaySupport27.cpp \(scripts/build-gop-legacy-display-27.py\) so GopFramebuffer@06b3fbf setProperties\(\) links cleanly in static arm64e kernel links while AppleARMBacklight retains backlight ownership on sheng.
- Changed the GopFramebuffer backlight stubs in generated LegacyDisplaySupport27.cpp \(scripts/build-gop-legacy-display-27.py\) from weak to strong \(plus non-macOS strong fallbacks for planar IOSurface getters\) so ld emits local rebases rather than chained-fixup imports rejected by XnuPrelink.
- Moved DPU 9.0 ABI v2 4-layer scanout changes \(ShengDpu9Backend.cpp, ShengDp.cpp, legacy-display-26C5035r.json\) to branch feat/dpu-multilayer and restored main to the hardware-verified single-layer DPU 9.0 direct scanout backend pending root-cause fix of the multi-layer cursor-only black screen.
- Emitted strong planar IOSurface fallback stubs in scripts/build-gop-legacy-display-27.py whenever \_native\_legacy\_surface\_plane\_offset is absent from the active fixture so single-layer main links cleanly against GopFramebuffer multi-layer frontend.
- Exported native\_dpu\_query\_ubwc\_surface in single-layer package/ShengDpu9Backend.cpp so main links cleanly against GopFramebuffer c24022f without weak\_import unresolved symbols.
- On branch feat/sheng-dpu4-latest, enabled ABI v2 4-layer DPU 9.0 scanout by default \(kCapDefaultMultiLayer, defaultMaxLayers=4, 3-stage ScanoutBusyTracker, INTF\_1/2 frameCounter latch gate, UBWC companion registry\) and fixed DisplayTimingProbe kTimingEnable to 0x00.
- Exported lock-free sheng\_display\_standby\_clocks\_gated\(\), sheng\_display\_standby\_mmio\_enter\(\), and sheng\_display\_standby\_mmio\_exit\(\) with DISP\_CC reader drain in package/ShengDisplayStandby.cpp/.h for static kernel link compatibility with ShengDpu9Backend DpuMmioGuard.
- Merged UniXNU-sheng\#346 sheng\_display\_standby\_mmio\_ready\(\) sleep update so disp-standby=0 keeps MMIO ready through system sleep when gStandbyWaitNeeded is clear.
- Set ShengDpu9Backend defaultMaxLayers to 3 so DPU 9.0 multi-layer scanout defaults to 3 layers \(dpu-layers=4 remains available as a boot-arg override and dpu-layers=1 opts out\).
- Restored ShengDpu9Backend defaultMaxLayers to native\_dpu::kMaxLayers \(4 layers\) so default multi-layer scanout enables 4-layer composition and dedicated slot-3 cursor motion.
- Panel bias is cut across platform sleep by default \(ShengPanelPower\), display standby mode is enabled with disp-standby=3, and the display power/standby host check passes.
- Added QSH cct\_front subscription and colored IOHID ALS events \(integer Kelvin to CIE XYZ through the public color overload\) plus the DPU9 DSPP PCC 4.0 matrix pipeline for True Tone/Night Shift: legacy getMatrix/setMatrix slots, location/swap affine composition, sRGB gain adaptation, lock-free staging with CTL\_FLUSH bit 29, DSPP0/1 0x2000 stride, and reapply after restart/standby; check-qsh-als-host.py \(326 checks\) and check-dpu9-backend-host.py pass, verified on sheng macOS 27.3 26C5035r.
- scripts/build-gop-legacy-display-27.py delegates xHCI ABI header generation and slot-390 verification to scripts/usb\_xhci\_abi\_check.py; display backend objects are unchanged.
- The macOS display archive also compiles the opt-in Focus Pen ShengPenHidService.cpp alongside ShengAlsHidService.cpp, adds the four 26C5035r IOHIDEvent bindings, applies the same vtable-diversity checks to both event services and hashes the pen headers. iPadOS builds keep HAS\_ALS\_HID false; display pipelines and the native display ABI are unchanged.
- scripts/build-gop-legacy-display-27.py adds the small ShengButtons late class and its ShengButtons.cpp/ShengButtonCombo.h macOS inputs for the screenshot chord; display backend sources, Gop/DPU9 wiring and the object set are otherwise unchanged.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- The late display builder needs qualified prelink candidates and ABI records. A timing request requires a measured presentation result. The 24A446 default-surface adapter still requires a hardware boot result.
- On iPadOS 27 backlight off on sleep is not verified. The range of 2, 140 and 500 nits is not measured and only sets the slider's scale.

### Next action {#display-next_action}

- Test 5120x2880 to 3840x2160 scanout on the four-layer default while starting and stopping internal video. Check both panels and verify that VIG2/3 return to CTL0 after disconnect.
- Record frame timing, pixel format and presentation evidence for each image used to qualify display.
- On iPadOS 27, verify that sleep turns the backlight off.

### Evidence {#display-evidence}

- `host`: [C11 and C++17 each passed 331 checks with ASan and UBSan. Extended receiver capability validation, HBR3 fallback limits, reduced-blanking 4K60 mode selection, TU calculation and dual-LM planning passed with the pinned ShengUfs and QcomDwc3 submodules.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/sheng_dp_core_host.c)
  Command: <code>python3 scripts/check-sheng-dp-host.py</code>. Revision: `eb6bb8d1b1c6c12304cb34e8850743cdbb0cfa5b`.
- `device`: [The same ShengDp.cpp and ShengDpCore.h were tested by RAM boot on sheng 16 GB, macOS 27.3 26C5035r, dp=3. A USB-C HDMI dock advertised HBR2 x2 in the base block and HBR3 x2 at 0x2200 \(AUX interval byte 0x81\). The preferred 527850 kHz timing ran at 3840x2160 60 Hz SDR with USB 3 active. The link stayed at HBR3 through a manual 1440p60 to 2160p60 mode change, with zero underruns and UBWC errors.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengDp.cpp)
  Command: <code>sysctl -n kern.unixnu_dp_status</code>. Revision: `eb6bb8d1b1c6c12304cb34e8850743cdbb0cfa5b`.
- `source`: [The added xHCI interrupter define affects only the generated USB header. The display objects and bindings are built as before.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
- `host`: [Aligned ShengDpu9Backend MDSS/SSPP UBWC 4.0/4.3 registers with ianchb/sm8550-mainline \(MDSS+0x58 read-only version, MDSS+0x144/0x150/0x154 with readback rollback, SSPP FETCH\_CONFIG/UBWC\_STATIC\_CTRL/FETCH\_MODE/WZYX/PE\_OVERRIDE/W1C\), implemented UBWC companion/DPUQ hooks and hw.unixnu\_dpu\_ubwc\_scanout sysctl, enabled dpu-ubwc=2 and log-display=1 on feat/ubwc-scanout-4, and verified 2-LM 3048x2032 UBWC4/linear/registry tests pass with ASan/UBSan.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengDpu9Backend.cpp)
  Command: <code>clang++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined package/tests/sheng_dpu9_backend_host.cpp</code>. Revision: `bfb976e4c0e426ad9abfdee1ea0561068fcda5d2`.
- `source`: [The four-layer backend refuses conflicting CTL0 plans while DP owns VIG2/3. DP waits for the old video route to latch out and keeps ownership across a failed stop. Hardware scaling evidence below covers the earlier single-layer implementation.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/sheng_dpu9_video_host.cpp)
- `device`: [Tested together with UniXNU-sheng\#316 \(8f5500227488\) on a 16 GiB sheng running macOS 27.3 \(26C5035r\). Publishing scaler limits before hotplug let WindowServer offer 2560x1440 at 2x. The P275MV PLUS received 3840x2160 at 60 Hz SDR from a 5120x2880 linear source over an HDMI dock. The owner confirmed a clear image across both halves. The driver counted 374 scaled submissions in 30 seconds with no underruns, UBWC errors or scaler rejections. Reconnecting the dock after a reboot restored the same mode.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengExternalDisplay.cpp)
  Command: <code>sysctl -n kern.unixnu_dp_status</code>. Revision: `cca54eb93923876ca3c16b1322766aec10234d26`.
- `host`: [Hardware log \(253 s, 5322/5325 UBWC flips\) showed held for the GPU 0 / fence waits 0 and uerr=1049 \(last=ff0001\) only during active GPU writes because dpu9QuerySurfaceFences returned ready without calling GPU fences, and MDSS\_UBWC\_CTRL\_2 was set to 3 instead of UBWC 4.0 tag 2. Delegated querySurfaceFences to GopFramebuffer OPT-E1 \(native\_adreno\_surface\_fence\), set ctrl2=2 per sm8550-mainline ubwc\_4\_0\_hbb16, and set kSsppSrcImgSize to full source dimensions. Host ASan/UBSan test PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengDpu9Backend.cpp)
  Command: <code>clang++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined package/tests/sheng_dpu9_backend_host.cpp</code>. Revision: `20bb0d66bab45f3422a4d53db56dab0e6ef01028`.
- `source`: [Added ThermalPolicy.h, ThermalProbe.&\#123;h,cpp&\#125;, ThermalLevel.&\#123;h,cpp&\#125;, and GpuPowerProbe.cpp to the board archive source\_sha256 fingerprint; display pipelines unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
- `source`: [Implementation and configuration described in this section](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/LegacyDisplayProbe.cpp)
- `source`: [The diagnostic ring timestamps VSync timer arms, sends, idle stops, late ticks, starts and refresh-rate reports.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/LegacyDisplayProbe.cpp)
- `host`: [The source kernel links the macOS display adapter; the six-minute Core Animation scene builds with a preferred 120 Hz frame rate.](https://github.com/rponeawa/UniXNU-sheng/blob/d4f97b86b7bcf239f03ab9fe34bfb1f295901400/reports/sheng-macos27-source-lab.json)
  Command: <code>prepare-sheng-gpu-lab.py --preserve-data</code>. Revision: `d4f97b86b7bcf239f03ab9fe34bfb1f295901400`.
- `host`: [The 26C5035r Legacy backend compiles with 30 owned, 258 native and 214 original bindings. Its source driver helper resolves the selected build tree and macOS profile.](https://github.com/UniXNU/UniXNU-sheng/commit/9890389dd7c7a1ec0f7dcdab62cb979fd2bb0cbe)
  Command: <code>scripts/package.sh --os macos-27</code>. Revision: `9890389dd7c7a1ec0f7dcdab62cb979fd2bb0cbe`.
- `host`: [The cover candidate kernel compiled and prelinked. Desktop and General Settings remained visible through the retained 175-second photo; physical lid transitions remain pending.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-cover-input.md)
  Command: <code>macOS cover host checks and guarded v0 desktop capture</code>. Revision: `ac40d6811c15f775371db7d0aa1fccb3f099b8e6`.
- `host`: [The wake backlight waits for two presented frames with a 1500 ms bound, or 600 ms when frame counts are unavailable. The existing readiness host checks and target backlight compilation passed.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-sleep-wake.md)
  Command: <code>existing sleep, input, backlight, WN8030, previous-log and target XNU compile checks</code>. Revision: `5d8fedb97a1834db292fdc8f2b09b95c2c9fdb2e`.
- `host`: [Added KTZ8866 BL\_EN bit 6 gating, 17-step MacBook backlight curve, opt-in display standby Stages 1A-1D \(Dual-DSI LP DCS + DISP\_CC CBCR clock gating\), SM8550 hardware DPU VBlank IRQ \(dpu-vblank=1\) with standby-enter error recovery, and opt-in NT36532E panel bias standby with cold-init DSC RC registers \(0x91/0x92 + 0x0A PPS\). Display standby \(194x2\), panel power \(216x2 + wiring\), and backlight curve \(393,628+ checks\) host tests PASS; AppleARMBacklight.cpp, LegacyDisplayProbe.cpp, ShengDisplayStandby.cpp, and ShengPanelPower.cpp compile cleanly with XNU flags and -Werror.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengDisplayStandby.cpp)
  Command: <code>python3 scripts/check-display-standby-host.py &amp;&amp; python3 scripts/check-panel-power-host.py &amp;&amp; python3 scripts/check-backlight-curve-host.py</code>. Revision: `527386d4e41960a54f6b83bfdd274ce840441e04`.
- `host`: [Added GENI\_STATUS/GENI\_M\_CMD\_ACTIVE/GENI\_OP\_STOP\_ON\_BUS, M\_IRQ\_CLEAR on start, 2-word RFR clock-stretch headroom, and geni\_i2c\_recover\(\); 3185 GENI I2C host checks PASS. Host-verified only.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GeniI2c.c)
  Command: <code>GENI I2C host tests</code>. Revision: `80f5551caab4f028bbdd38b1ee5640125166fe2b`.
- `host`: [Wired IOMobileFramebufferLegacy::protectionBits\(\) ABI/JSON \(slot 367 macOS 26C5035r, slot 263 iPadOS 24A446, NATIVE\_LEGACY\_PROTECTION\_BITS=1\) and weak\_import native\_external\_display\_active clamshell guards in CpuFreqProbe, GpuPowerProbe, and ThermalProbe \(display area\). All host suites PASS \(cpufreq panel-off-park 55 checks\). Not run on hardware.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/legacy-display-26C5035r.json)
  Command: <code>python3 scripts/check-cpufreq-snapshot-host.py &amp;&amp; python3 scripts/check-gpu-power-host.py &amp;&amp; python3 scripts/check-thermal-policy-host.py &amp;&amp; python3 scripts/check-thermal-level-host.py</code>. Revision: `548c70c0bf32b0f1f9fb71d986d23272c9f2e4d5`.
- `host`: [Added SM8550 USB-C DisplayPort Alt-Mode \(dp=1\|2\|3\) with QMP v6 DP PLL tables, AUX/DPCD/EDID, Linux-aligned TU/dual-LM/INTF math, DPU 9.0 CTL\_1/INTF\_0 ShengExternalDisplay scanout \(sRGB BGRA, PAGE\_SIZE scratch alignment\), shared MDSS SPI 83 INTF\_0 VSync/underrun dispatch, and link/pixel clock quiesce before PHY PLL reset on unplug/HPD drop. Host suites PASS \(sheng\_dp\_core\_host 208x2, display\_standby\_host 196x2, 144 IOLog checks\).](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengExternalDisplay.cpp)
  Command: <code>python3 scripts/check-sheng-dp-host.py &amp;&amp; python3 scripts/check-display-standby-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `82aca6834c04b1192042e491f8d7c45e40428396`.
- `host`: [Armed standby wait guard during debounce so active flips cancel wantOff, captured system-sleep state under lock for panel bias cut, and hardened NT36532E cold-init wake recovery; display\_standby\_host \(210x2\) and panel\_power\_host \(221x2\) PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengDisplayStandby.cpp)
  Command: <code>python3 scripts/check-display-standby-host.py &amp;&amp; python3 scripts/check-panel-power-host.py</code>. Revision: `732eb51fb83c06f7d7dc0fc62fba09fc4193f0e1`.
- `host`: [Added ShengStockFallbackEq.h to the build-gop-legacy-display-27.py source list; display driver logic unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>python3 scripts/check-audio-lifecycle-host.py</code>. Revision: `532d4a8c1ac122cde7fe7522ac2d65428a5789eb`.
- `host`: [Replaced undeclared native\_legacy\_background\_only\_state\(\) call in ShengExternalDisplay.cpp:1329 with local extBackgroundOnlyState\(\) helper \(CI run 50525077005 archive-18 fix; avoids colliding with future GopFramebuffer headers\); sheng\_dp\_host PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengExternalDisplay.cpp)
  Command: <code>python3 scripts/check-sheng-dp-host.py</code>. Revision: `da8e0a0622ea40bb23a1025b550e8cdf23471a97`.
- `host`: [Added protectionBits\(\) override returning 0 in ShengExternalDisplay under NATIVE\_LEGACY\_PROTECTION\_BITS \(matching GopFramebuffer\#18 and fixing CI run 50528747055 unbound slot 367 PAC check\); sheng\_dp\_host PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengExternalDisplay.cpp)
  Command: <code>python3 scripts/check-sheng-dp-host.py</code>. Revision: `79050c5f68a13b9298a4f7f9e1bc7bc17ad03f3d`.
- `host`: [Defined native\_external\_display\_active = 0u in ShengDisplayStandby.cpp and updated it atomically on plug/unplug in ShengExternalDisplay.cpp \(fixes CI run 50532258598 final kernel link error\); display\_standby\_host and sheng\_dp\_host PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengDisplayStandby.cpp)
  Command: <code>python3 scripts/check-display-standby-host.py &amp;&amp; python3 scripts/check-sheng-dp-host.py</code>. Revision: `d3ce90488831742d5972b7f464331c01e55b9d13`.
- `host`: [Switched cold/init files ShengDp, ShengExternalDisplay, and FingerprintProbe from -Os to -Oz in build-gop-legacy-display-27.py to clear the 952 B \(0x3b8\) \_\_PRELINK\_TEXT overflow \(0x1dbb08 vs 0x1db750\) without touching hot paths.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>CI run 50535900651 prelink.log check</code>. Revision: `ca91e778aaa515d71e99b7241ad47c3a5bb5ff87`.
- `host`: [Compiled cold audio graph/DSP-init files ShengAudioReach.c \(-17724 B: 24736 -&gt; 7012\) and ShengCs35Halo.c \(-1924 B: 8515 -&gt; 6591\) with -Oz, freeing 19648 B vs the 872 B \(0x368\) \_\_PRELINK\_TEXT shortfall in CI run 50539415963.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>cc -std=c11 -Oz -Wall -Wextra -Werror -c package/ShengAudioReach.c package/ShengCs35Halo.c &amp;&amp; size</code>. Revision: `ddeab4c3fb5f94edc5857e05153d5e18dbc9789a`.
- `host`: [Moved ShengPanelPower.h \(704 B\), ShengRpmb.c \(512 B\), GpuIfpc.h \(296 B\), ShengStockFallbackEq.h \(140 B\), and ShengDisplayStandby.h \(48 B\) read-only tables to \_\_DATA\_CONST,\_\_const \(-1700 B from \_\_TEXT/\_\_PRELINK\_TEXT vs 872 B shortfall\); display\_standby\_host \(212x2\) and panel\_power\_host \(221x2\) PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengPanelPower.h)
  Command: <code>cc -std=c11 -Os -Wall -Wextra -Werror -c package/ShengRpmb.c &amp;&amp; size -m &amp;&amp; python3 scripts/check-display-standby-host.py &amp;&amp; python3 scripts/check-panel-power-host.py</code>. Revision: `c7c1b95a8a8c89eeb1a5c23669fc74f7944ee829`.
- `host`: [Aligned kMacMarketingTable\[17\], kMinLevel=100, and lMinProduct/lMidProduct/lMaxProduct 1:1 with SharkyWoA Adreno740-KMD g\_PctToDbv\[101\] \(linear DBV 100..2047; bar 0 stays dim-readable at DBV 100 / 1355 mNits instead of turning BL\_EN off\). All backlight curve \(394204 + 129809 + 129809\), standby \(212x2\), and 154 IOLog checks PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/AppleARMBacklight.cpp)
  Command: <code>python3 scripts/check-backlight-curve-host.py &amp;&amp; python3 scripts/check-display-standby-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `ca144a524f8a6ecb82b1db0f4ee3da1db990d5ba`.
- `host`: [Added opt-in QSH ALS auto-brightness \(als=0 default, als=1 observe-only, als=2 closed-loop\) using integer-only IEEE-754/curve math, EMA smoothing, hysteresis, manual override pause, and NO\_WAKEUP display-off gating. Audit fixes: always enable on SUID\_EVENT even while display is off, align floor to 1355 mNits \(matching \#244 kMacMarketingTable\[0\]/DBV 100\), ignore duplicate NEW\_SERVER for the same node:port, and relabel native\_als\_stats\[12\] to suppressed samples \(sup=%d\). All host tests PASS \(qsh\_als 123, qrtr 41, backlight curve 394204+129809+129809, power policy 8441+44, standby 212x2, 154 IOLog checks\).](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengAls.c)
  Command: <code>python3 scripts/check-qsh-als-host.py &amp;&amp; python3 scripts/check-qrtr-host.py &amp;&amp; python3 scripts/check-backlight-curve-host.py &amp;&amp; python3 scripts/check-power-policy-host.py &amp;&amp; python3 scripts/check-display-standby-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `77d03e20444939cfe8bb10517a151277a544985d`.
- `host`: [Added ALS Phase 2 stack: TFTP-over-QRTR \(svc 4096\), FastRPC sensorspd listener over SMMU compute-cb@3 \(SID 0x1003/0x0080 and 0x1063, fail-closed &lt;4 GiB DMA\), shared ShengSensorsVfs with 512 RW overlay slots and multi-chunk fwrite, and embedded stock OS3.0.305.0.WNXMIXM sensor configs \(50 files, 107300 B\). All ASan/UBSan suites PASS \(sensors\_fastrpc 153, qsh\_als 123, qrtr 41, 154 IOLog checks\).](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengFastRpc.cpp)
  Command: <code>python3 scripts/check-sensors-fastrpc-host.py &amp;&amp; python3 scripts/check-qsh-als-host.py &amp;&amp; python3 scripts/check-qrtr-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `2407e9e0bd9a35406cc36f6d4cc71a01f91fbded`.
- `host`: [Fixed XNU kernel build of ShengFastRpc.cpp: replaced missing IOKit/IOMemoryMap.h with IOKit/IOMemoryDescriptor.h, added IOKit/IOLocks.h and kern/sched\_prim.h, used const\_cast&lt;uint32\_t \*&gt; before reinterpret\_cast&lt;event\_t&gt;, replaced deprecated volatile ++ with + 1, and cast kIODirectionInOut/kIOMemoryPhysicallyContiguous to IOOptionBits. Strict stub compile, sensors\_fastrpc \(153 checks\), and 154 IOLog checks PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengFastRpc.cpp)
  Command: <code>xcrun clang++ -std=gnu++2b -Wall -Wextra -Werror (stub XNU headers) &amp;&amp; python3 scripts/check-sensors-fastrpc-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `82c7918d64323ac8065adec9df01e9d21eb29db4`.
- `host`: [Moved kShengSensorRegBlob \(107300 B\) and kShengSensorRegPaths \(1316 B\) into \_\_DATA,\_\_firmware on macOS \(XNU\_TARGET\_OS\_OSX, matching touch/keyboard firmware placement\) and \_\_DATA\_CONST,\_\_const on other Darwin builds \(verified 0 B in \_\_TEXT,\_\_const/\_\_TEXT,\_\_cstring via size -m\), keeping kShengSensorRegFiles \(1200 B\) relocatable in \_\_DATA,\_\_const; compiled ShengAls.c and ShengTftp.c with -Oz in build-gop-legacy-display-27.py to clear the 107432 B \(0x1a3a8\) \_\_PRELINK\_TEXT overflow \(0x1f5af8 vs 0x1db750 in CI run 50602390066\); all host suites PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengSensorsRegistryData.h)
  Command: <code>xcrun size -m &amp;&amp; python3 scripts/check-sensors-fastrpc-host.py &amp;&amp; python3 scripts/check-qsh-als-host.py &amp;&amp; python3 scripts/check-qrtr-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `2b40a2c0536be2c24b99a9dc94255519741e6e66`.
- `host`: [Moved ShengSensorsVfs.h static config/prefix/dir strings and QcomFastrpcListener.h kPath into \_\_DATA,\_\_firmware on macOS \(\_\_DATA\_CONST,\_\_const on other Darwin\) to free \~1.5 KiB from \_\_PRELINK\_TEXT vs the 688 B \(0x2b0\) shortfall \(0x1db2b0 vs 0x1db000 whole pages in CI run 50604889806\); all host suites PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengSensorsVfs.h)
  Command: <code>xcrun size -m &amp;&amp; python3 scripts/check-sensors-fastrpc-host.py &amp;&amp; python3 scripts/check-qsh-als-host.py &amp;&amp; python3 scripts/check-qrtr-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `3c5ab850656e1066d92490c3152f4dea51afe5e3`.
- `host`: [Registered ShengBattmgr.h, ShengAdc5Gen3.h, and ShengChargeThermal.h in the board display archive source fingerprint and compiled ShengBattery.cpp and ShengBattmgr.c with -Oz to preserve \_\_PRELINK\_TEXT headroom; all host suites PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>python3 -m py_compile scripts/build-gop-legacy-display-27.py &amp;&amp; python3 scripts/check-charge-thermal-host.py &amp;&amp; python3 scripts/check-battery-host.py</code>. Revision: `401699a241c86d0bc0443a1d3c841bd666fca9b6`.
- `host`: [Fixed ShengFastRpc low-DRAM DMA via IODeviceMemory::withRange + WriteCombine \(0xd0020000/0xd0030000\) and shared SmmuBypass bank for &\#123;0x1003,0x1083,0x1063&\#125;, and added native macOS IOHIDEventService ALS publisher \(ShengAlsHidCore.h, ShengAlsHidService.cpp, gen-hid-event-service-abi.py, hid-event-service-26C5035r.json, staged IOHIDEventTypes.h ABI header, -Oz\) with ShengAls kernel-loop handoff to CoreBrightness; verified green in CI 50934904476.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengAlsHidService.cpp)
  Command: <code>python3 scripts/check-qsh-als-host.py &amp;&amp; python3 scripts/check-sensors-fastrpc-host.py &amp;&amp; python3 scripts/check-qrtr-host.py &amp;&amp; python3 scripts/check-display-standby-host.py &amp;&amp; python3 scripts/check-backlight-curve-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `1b09355ba2d2ddff138573d483cca2ad27b5903f`.
- `device`: [Deferred CurrentLux publication until the first live QSH sample and verified end-to-end auto-brightness on sheng 8GB: als st=6 rx=21 err=0 smp=8 mlux=64000, als-hid in=8 tx=8 cp=7 lux=64 CurrentLux=64, WindowServer commitBrightness ambient lux=62 -&gt; sdr=81.42 nits \(DBV 1449..1452\), smooth shading/brightening transitions confirmed live.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengAlsHidService.cpp)
  Command: <code>fastboot boot ci-51027095063/boot-8gb.img &amp;&amp; ssh sysctl -n kern.unixnu_als_diag &amp;&amp; ioreg -r -c ShengAlsHidService &amp;&amp; log show WindowServer commitBrightness</code>. Revision: `b8f7588ab42aa3091fb82bbe8672723c96f06ebc`.
- `host`: [Implemented external DisplayPort DPU 9.0 UBWC 4.0 direct scanout on DMA4/DMA5 strictly aligned with internal ShengDpu9Backend: exported native\_dpu\_ubwc\_hbb\(\), added pure-C UBWC coverage/SSPP encoder \(SRC\_IMG\_SIZE, SRC0/SRC2 flag+pixel planes, YSTRIDE0/1, WZYX unpack, UBWC\_STATIC\_CTRL RGB 4.0, FETCH\_CONFIG HBB, SW\_PIX\_EXT, W1C error observation/clear, clean linear reset on stop/transition\) in ShengDpCore.h and ShengDp.cpp, wired UBWC companion lookup/staleness/lifetime and DPU scanout slot 4..6 registration in ShengExternalDisplay.cpp, and enabled dp=3 in macOS board.toml. All host ASan/UBSan tests PASS \(sheng\_dp\_core\_host 258 checks C11+C++17, sheng\_dpu9\_backend\_host PASS, 160 IOLog checks PASS\); awaiting on-device verification.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengExternalDisplay.cpp)
  Command: <code>python3 scripts/check-sheng-dp-host.py &amp;&amp; python3 scripts/check-log-formats.py &amp;&amp; clang++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined package/tests/sheng_dpu9_backend_host.cpp</code>. Revision: `2b4662bca3615c412d73f565cc78d0d57639986e`.
- `host`: [Fixed USB-C AltMode PAN handshake ordering and decode resilience: schedule ALTMODE\_PAN\_EN at 200 ms after PMIC\_RTR\_ADSP\_APPS opens \(before UCSI PPM\_RESET at 1500 ms\) with bounded 1 s retry until ACK, decode short &gt;=12 B USBC\_NOTIFY\_IND and legacy SC8180X notices so ALTMODE\_PAN\_ACK is never skipped, cache early AltMode events arriving before sheng\_dp\_probe\(\), re-trigger PAN enable on kern.unixnu\_dp\_ctrl=1 when unacked, and export pan= handshake counters in kern.unixnu\_dp\_status. Host ASan/UBSan tests PASS \(268 C11+C++17 DP checks, 17248 battery checks, 162 IOLog checks\); awaiting on-device single-cable USB-C monitor verification.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengDp.cpp)
  Command: <code>python3 scripts/check-sheng-dp-host.py &amp;&amp; python3 scripts/check-battery-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `b80f7aafe27e569cfaceb6970198f8c3ed23dd96`.
- `device`: [Verified live on sheng 8GB: ALTMODE\_PAN\_EN acked on first try \(pan=1/1 r0 op=0x15:16\) and UCSI reached Ready \(st=9 ver=110\); single-cable powered USB-C DP monitor reported stat=0x202b0000 \(PD Consumer, Partner=DFP, AltMode=0, QcomDwc3Xdci Disconnected/OnBus=No\). Added guarded 1-shot UCSI SET\_UOR\(DFP\) after 2 s when PD partner stays DFP with no USB host enumeration so ADSP initiates DP Alt-Mode SVDM discovery, plus pan rc= result telemetry.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengDp.cpp)
  Command: <code>fastboot boot ci-51066557474/boot-8gb.img &amp;&amp; ssh sysctl -n kern.unixnu_dp_status &amp;&amp; sysctl -n kern.unixnu_charger_diag</code>. Revision: `1084014faab8c203d7e0c249ec79afd9c81867d5`.
- `device`: [Verified live 4K@60Hz external DisplayPort + Dual-LM DPU 9.0 UBWC 4.0 + simultaneous PD charging with keyboard cover attached on sheng 8GB \(Mi Monitor 3840x2160@60: stage=7 alt=1\(5\) lanes=4 rate=540000 aux ok=76 err=0 dpu active=1 dual=1 ubwc=1 flips=102 uflips=96 uerr=0 frames=1028 vblanks=1027 ur=1\). Fixed dual-&gt;single LM mode-switch underrun \(2560x1440@60 ur=2480/2481\) by clearing MERGE\_3D\_2 and LM\_5 before flush and always setting CTL\_MERGE\_3D\_FLUSH + FLUSH\_MERGE3D/LM5/DMA5 in dpDpuStopLocked\(\) and dpDpuStartLocked\(\).](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengDp.cpp)
  Command: <code>fastboot boot ci-51079645125/boot-8gb.img &amp;&amp; ssh sysctl -n kern.unixnu_dp_status &amp;&amp; python3 scripts/check-sheng-dp-host.py</code>. Revision: `cc0e1a3c33ded2696bb0fa172de8c6727ab4b139`.
- `host`: [The DP pipe model passes 753 checks and the DP core 302. The model covers a dock that reports no display or no lock after a change, a pulse between stop and start, a failed training, sleep and a pulled cable during the wait, and another monitor on the same dock. On sheng \(12 GiB, macOS 27.3 26C5035r\) the same change ran in a local image that also carries two DisplayPort sleep and wake fixes; this branch itself has not been built into an image. There, five changes between 1280x720 and 1920x1080 kept the monitor attached, the first look after each pulse found both lanes locked and aligned \(lanes=77\), and the picture went out 50 to 53 ms after the request, against about 1.7 s before.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengDp.cpp)
  Command: <code>python3 scripts/check-sheng-dp-host.py &amp;&amp; python3 scripts/check-sheng-dp-pipe-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `ac7a2c664ec86cf3d4e04985cacd2c992dea6f59`.
- `host`: [Two-stage CTL\_1 stop \(DMA/LM detach then CTL\_SW\_RESET + PERIPH\_FLUSH\), stop-failure pinning of direct/scratch slots, hotplug event tokens with owner-qualified clear, pixel-clock failure recovery, pending teardown separation from new events, and single-layer owned UBWC companion state registry \(UBWP/UBWR/UBWI/UBWQ\) with layout-aware slot matching pass ASan/UBSan host tests \(DP core 302 C + 302 C++, DP pipe 2054 checks, DPU9 backend, 172 IOLog formats\). Not run on hardware from this branch.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengDp.cpp)
  Command: <code>python3 scripts/check-sheng-dp-host.py &amp;&amp; python3 scripts/check-sheng-dp-pipe-host.py &amp;&amp; python3 scripts/check-dpu9-backend-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `e734d6671c2158ed9ca7f818e2cb4431641e7264`.
- `host`: [Backlight wake timer serialization under BacklightStateGuard, ALS notify ordering, blind-fallback/cycle-scoped wake frame gating \(zero swapstat\[10\] shortcut and zero shared weak sheng\_display\_standby\_mmio\_ready symbol\), bounded BL\_EN/LSB/MSB retries, and abortable panel power with half-rail rollback/completion pass ASan/UBSan host tests \(lid/backlight 111+24+19+17, panel power 222 C/C++ + 30 abort checks, 164 IOLog formats\). Not run on hardware from this branch.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/AppleARMBacklight.cpp)
  Command: <code>python3 scripts/check-lid-clamshell-host.py &amp;&amp; python3 scripts/check-panel-power-host.py &amp;&amp; python3 scripts/check-backlight-curve-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `7c485ee60c0c84b1e1d18d5a2df44dba04babfef`.
- `host`: [Exported lock-free sheng\_display\_standby\_mmio\_ready\(\) \(gMmioReady + syncMmioReadyLocked checking system sleep, clocksGated, audit.mmio\_ready, MDP CBCR running, and standby state\) to satisfy GopFramebuffer NativeLegacyDisplay references caught by the v1.0.1 static arm64e.kernel link \(CI run 52087865801\). Host ASan/UBSan suites \(display\_standby 223x2, sheng\_sleep 498+32, 174 IOLog formats\) and real arm64e XNU TU compiles \(XNU\_TARGET\_OS\_OSX=1 and 0\) pass. Not run on hardware.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengDisplayStandby.cpp)
  Command: <code>python3 scripts/check-display-standby-host.py &amp;&amp; python3 scripts/check-sheng-sleep-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `a1622b05998251b495c1bd7f4837340d0676bd72`.
- `host`: [ASan and UBSan passed with GopFramebuffer 082b3c8d and SM8550 e595ea04. The host submitted a desktop, two split NV12 surfaces and a cursor. Four VIG pipes were assigned and the four-layer count advanced once after both link counters advanced. Tests also covered per-pipe tap limits, reset, wrap, blank and stop. Four simultaneous layers still need device confirmation.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-dpu9-backend-host.py)
  Command: <code>python3 scripts/check-dpu9-backend-host.py &amp;&amp; python3 scripts/check-sheng-dp-host.py</code>. Revision: `03752e64881af734a1b95e0be012194d6e590186`.
- `host`: [ASan and UBSan passed with the pinned GopFramebuffer 9c23b508 and SM8550 e595ea04. The frontend confirmed a full RGB surface, NV12, P010 and a cursor in one simulated frame. A cloned video did not count as two backings. Tests covered early and live publication, one to four layers, cursor moves, failed stores, changed descriptors and a one-sided wake over 50 ms. The board backend confirmed two split NV12 planes with desktop and cursor. Device retest is pending.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-sheng-dpu9-frontend-host.py)
  Command: <code>python3 scripts/check-sheng-dpu9-frontend-host.py &amp;&amp; python3 scripts/check-display-standby-host.py</code>. Revision: `4e7314ce8fe6fd7e55b3b89087dbd467bb013993`.
- `host`: [The 26C5035r arm64e kernel built with UniXNU 45d3308c. Both display objects matched 483 ABI slots. The prelink included 91 components with zero unresolved closure references and zero stubbed functions. Device qualification is pending.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>./unixnu build kernel --device ../UniXNU-sheng --os macos-27.3-26C5035r --kernelcache "$UNIXNU_KERNELCACHE"</code>. Revision: `a5c17946fd3351568f6437670862502afb610509`.
- `host`: [ASan and UBSan passed against GopFramebuffer 9c23b508 and SM8550 e595ea04. The staged backend matched full register programming through desktop rotation, split cursor crops and NV12/P010 movement, including a three-slot video case. With linear RGB and DP idle, 240 combined updates took 960 mock writes versus 19920 for forced full programming. The unmodified GOP header also passed the compatibility tests. Device retest pending.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/sheng_dpu9_drag_host.cpp)
  Command: <code>python3 scripts/check-sheng-dpu9-frontend-host.py &amp;&amp; python3 scripts/check-dpu9-backend-host.py</code>. Revision: `b9dd283e650695ecda97f3a9ae8e56993ca423b9`.
- `host`: [v1.2.0 display stack: DPU9 30/48/50/60/90/120/144 Hz timing switch, FRC and touch re-wake, frontend staging, and 900-nit backlight curve host checks PASS \(701127 macOS curve checks\).](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengDpu9Backend.cpp)
  Command: <code>python3 scripts/check-dpu9-backend-host.py --gop drivers/GopFramebuffer --kit ../UniXNU-sm8550-common/kits/Sm8550Platform &amp;&amp; python3 scripts/check-sheng-dpu9-frontend-host.py --gop drivers/GopFramebuffer --kit ../UniXNU-sm8550-common/kits/Sm8550Platform &amp;&amp; python3 scripts/check-backlight-curve-host.py</code>. Revision: `fb1f16298b656532900c99cb6665e743ceb265d4`.
- `source`: [Accel orientation is multiplexed onto the existing QSH SNS ALS client with no extra QRTR port, service hook or kernel boot argument: orient=0 is a diagnostic opt-out and the stream is on by default with als=2. The integer filter \(unit normalisation, 4/8 low-pass, magnitude/flat gates, 196% hysteresis, 350/400 ms dwell\) publishes ShengOrient/ShengOrientSeq 0/90/180/270 through the ShengOrient IOKit service, and sleep quiesce disables and re-enables both streams. The DPU9 single-layer fallback now retains IOMFBDisableFlip and pins RGB layers 1:1 while the default 4-layer path keeps its scaling limits; GopFramebuffer \#31 is already in the d2367f9 pin. check-sheng-dpu9-frontend-host.py PASS and check-qsh-als-host.py PASS 475 checks.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengAls.c)
- `source`: [Memory info from upstream PR \#414: ShengMemoryInfo parses SMEM item 603 \(SMEM\_DDR\_INFO\) and the late probe publishes NUL-terminated dram-type/dram-vendor on IODeviceTree:/chosen for System Information SPMemoryReporter; both legacy-display builders compile the new object. Host check 27 checks plus builder/LegacyDisplayProbe wiring PASS. Display probe/scanout behavior is unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display.py)
- `host`: [ASan and UBSan passed against GopFramebuffer 9c23b508 and SM8550 e595ea04. Ten simulated seconds with cursor moves at 120 Hz latched 600 of 600 content swaps at 60 Hz and 1200 of 1200 at 120 Hz. The longest wait was 16.7 ms and no cursor position went backward. The cases also cover hide and show order, timed swaps, a swap canceled before its first register write, a full queue and dpu-sched=0. Both display objects compile for the 26C5035r arm64e kernel. The same scheduler ran on a 12 GiB tablet in a build that also held other display and driver changes: with picture in picture and a second video playing, content kept moving while the pointer moved, with no display errors. This branch alone has not run on hardware.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/display/ShengDpu9Sched.inc)
  Command: <code>python3 scripts/check-sheng-dpu9-frontend-host.py --gop ../UniXNU/drivers/GopFramebuffer --kit ../UniXNU-sm8550-common/kits/Sm8550Platform &amp;&amp; python3 scripts/check-display-standby-host.py</code>. Revision: `fce39e4f40de622d16bc044e876254b6214143f3`.
- `host`: [ASan and UBSan passed against GopFramebuffer 9c23b508 and SM8550 e595ea04. In 400000 random crops every trimmed crop was even, not empty, inside the requested crop and within 4x enlargement. NV12 and P010 planes with odd edges were accepted with the destination unchanged, RGB crops stayed as requested, and a 1385x858 crop crossed the panel seam on whole chroma samples. Both display objects compile for the 26C5035r arm64e kernel. The same change ran on a 12 GiB tablet in a build that also held other display and driver changes: a video window partly off screen showed 1841 trimmed frames in two 30 second runs with none refused, no display errors, no visible line at the edge and no visible softening. This branch alone has not run on hardware.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/display/ShengDpu9VideoCrop.h)
  Command: <code>python3 scripts/check-sheng-dpu9-frontend-host.py --gop ../UniXNU/drivers/GopFramebuffer --kit ../UniXNU-sm8550-common/kits/Sm8550Platform</code>. Revision: `46d0a7531e0aee04d618d9c530a4ad5cd2f89fc0`.

## Input {#input}

`implemented`

Components: `ShengHidInput`, `ShengNovatekTouch`, `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- Novatek NT36532 sensor, GENI SPI controller, pin configuration, reset/interrupt lines, firmware and touch coordinate geometry.

### Configuration {#input-configuration}

- Select ShengHidInput, ShengNovatekTouch and QcomGeniSpi; touch=4 and touch-hid=1 select board integration.

### Procedure {#input-procedure}

- Read TouchBoard.h and verify the SPI clock and mode against the controller setup.
- Validate protocol reports, contact tracking and coordinate orientation before publishing HID events.

### Development findings {#input-findings}

- New contacts require a peak at the adaptive down threshold and at least two nodes above the noise floor in the same region. The first qualifying scan reaches HID. The reference updates every ten quiet scans.
- Digitizer usage matching retains both registry properties while reading their numeric values, so concurrent event-driver updates cannot invalidate borrowed OSObject pointers.
- Keyboard HID host stubs model synchronous report consumption and gate serialization for buffer lifetime tests; they do not qualify the touchscreen driver.
- GPIO 25 signals frame readiness. The touch thread checks the frame counter before requesting a full frame.
- GENI SPI DMA completion uses INTID 389 with a shared deadline for TX and RX. The driver checks final status on timeout.
- The macOS digitizer uses active and game modes while awake. Lid and display transitions update scan mode. Power changes select charger filtering.
- On macOS 27.3 the HID device starts with offline-hid-home=1, and WindowServer pairs the touch screen with the display by the service's displayUUID, the UUID the framebuffer publishes as IOMFBUUID.
- ButtonProbe retries the PMIC interrupt setup up to four times; a failure records the failing command in B err.
- The split touch device publishes primary usage 0x0d/4 and observes IOHIDEventDriver publication. Combined devices use a startup usage guard.
- The shared SMMU fixture adds UART14 stream 0x423 beside touch without modifying its route and accepts a 64-bit DMA buffer address.
- The arm64e HID adapter uses the same fixed-target stub contract as the display adapter. Host verification checks all 51 IOHIDFamily stub destinations after fileset placement.
- Controller transfer logic, sensor protocol and board sensor geometry are separate inputs.
- Track contact IDs across movement and lift events; a register read alone covers only transport access.
- sheng\_buttons\_press\(\) holds a button mask for a given time through the HID sink, for unattended tests \(the audio lock sound test uses it\).
- iPadOS 26 source-interface build: IOHIDDevice reports and independent touch/button, GENI SPI, Novatek and firmware archives compile. Four host model suites pass ASan/UBSan. The source path does not patch a foreign vtable.
- On arm64e the event driver's vtable is copied and every slot is re-signed with the 220 discriminators read from the 24A446 kernelcache; each slot is checked against the original table first, and AppleUserHIDEventService, this device's event driver, takes the copy as well. A search over 16-bit values can accept a second discriminator with the same 24-bit signature and stops touch events.
- With latency capture enabled, the HID input path records the time of each touch report handed to the event driver; these times bound the analysed touch windows. Contact IDs and coordinates are not recorded.
- ButtonProbe.cpp extends short power-button press reports to at least 420 ms on macOS so sleep and wake presses register reliably \(PR \#154\).
- FPC1020 fingerprint QSEE/RPMB driver and auth app, ShengNovatekTouch reference rebuild and palm rejection, and dedicated Consumer Control \(0x0C/0x01\) power/volume HID service.
- Pinned ShengHidInput 57ad33add7ec79c129c0c657307e009c2f09ff3a \(pen removed, native touch split\) and ShengNovatekTouch 3a7a0be1334fbebaea5081400e2d5481de4a26b4 \(SharkyWoA 1:1 core, cmd 0x04=0x00 lock\).
- Opt-in Xiaomi Focus Pen M80p integration pins ShengHidInput 49c3721bbc16a0fb918a25bafc797067727f6507 \(PR \#12 BLE Report 5/2 observer\) and ShengNovatekTouch bde30ecfe4d1269727b83e8e6cd3d4c4466d5d74 \(PR \#9 active-stylus mode and scan-start helper\). touch-pen=0 keeps the finger-only scan sequence and starts no pen observer, BLE advertiser registration or BLE connection-parameter floor; pen paths trigger only for touch-pen 1..6.
- Merged UniXNU-sheng\#346 in package/ButtonProbe.cpp so releasing the power button while the macOS keybag is locked and the panel is awake calls sleepSystem\(\) directly without holding keybag locks.
- Extracted scripts/fp and PR \#347 Mesa Touch ID daemon \(sheng-biometricd, BiometricKit/BiometricSupport stubs, FPC1020 bridge\) into the standalone drivers/NativeTouchID submodule \(UniXNU/NativeTouchID efd6177d\), and extended package/FingerprintProbe.cpp and package/ShengFingerprint.h with /arm-io/mesa publication, SHENG\_FP\_CTL\_BIO\_UNLOCKED, and SHENG\_FP\_CTL\_ACM\_MATCH.
- FingerprintProbe routes its RPMh votes through QcomPMGR and its host checks pass.
- ButtonProbe.cpp checks the live backlight BL\_EN gate in addition to native\_legacy\_panel\_off, so a power press on an already-dark panel requests user activity and is swallowed instead of entering another sleep; locked-screen sleep with the panel on is unchanged.
- ShengAlsHidService publishes colored ALS events through the public IOHIDEvent color overload/setDoubleValue symbol bindings, with CCT delta filtering, crgb/ColorSupport and CurrentLuxValue/CurrentCCT properties; scripts/gen-hid-event-service-abi.py and hid-event-service-26C5035r.json add only those two symbols.
- ButtonProbe.cpp detects power and the near volume key \(PON RESIN, reported as volume down on sheng\) on the raw PMIC levels with package/ShengButtonCombo.h: 150 ms combine delay, near key held back when first, screenshot at the first release, 1500 ms desktop-held chord becomes the power long press \(the locked screen keeps its existing masked power sleep on release\), far volume ends a chord. On macOS a completed chord withdraws power from report 2 before loginwindow's 350 ms debounce, cancels locked-screen power sleep and the 420 ms stretch, and publishes ShengScreenshots via the small ShengButtons IOService; a press that does not complete the chord keeps the existing power and volume handling. A wake press, dark panel, system sleep or missing service disables the chord; the kernel compile is left to CI.
- ShengButtons.cpp is a separate IOService \(modeled on ShengOrient.cpp\) started from SourceStorage on macOS only. It publishes ShengScreenshots and messages clients only for a completed chord; sheng\_buttons\_service\_ready\(\) gates ButtonProbe's chord so a missing service cannot withhold a power press. It adds no boot argument, user client, addon tool or userland product.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- Sensor firmware and board dimensions remain sheng inputs.
- 23F84 HID linking/startup and edge gestures remain unqualified. Apple IOHIDFamily 2238.120.5 omits event-type/struct headers and the complete device build needs private reporting/analytics dependencies.
- The opt-in Focus Pen kernel service, BLE discovery, 15 ms connection-interval floor and dock telemetry are not hardware-verified on this integration; the PR author reports M80p results on a separate build. Focus Pen Pro scaling is host-tested only.

### Next action {#input-next_action}

- Attach contact and orientation observations when firmware or geometry changes.
- Build the stylus branch with touch-pen=4 and run the Focus Pen acceptance checklist before claiming hardware support.

### Evidence {#input-evidence}

- `source`: [The touch worker handles frame, wake, lid and charger events. GPIO 25 and the SPI engine interrupt must both attach for stage 4.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/TouchProbe.cpp)
- `source`: [Opt-in M80p/P81c BLE Report 5 pressure and Report 2 lower/upper/Focus key profiles \(drivers/ShengHidInput sheng-stylus @ 49c3721, checked by scripts/check-touch-stylus-deps-host.py\). The BLE observer starts only for the pen-only HID device or from the kernel pen service once touch-pen selects a pen mode.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-touch-stylus-deps-host.py)
- `source`: [Active-stylus mode &\#123;0x7b, model&\#125; and nvt\_start\_scanning\_ex \(drivers/ShengNovatekTouch sheng-stylus @ bde30ec, checked by scripts/check-touch-stylus-deps-host.py\). With touch-pen=0 the board calls the locking finger-only path, whose command sequence matches the former nvt\_start\_scanning.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-touch-stylus-deps-host.py)
- `source`: [The joint latency capture exports vsync tick events and CPU frequency windows alongside HID report times. Exact user-stack samples are marked with peer -2.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BootDiagExport.c)
- `host`: [Host replays cover adjacent-key taps, bottom-edge tip-down coordinates and four- and five-finger pinches with stable IDs.](https://github.com/UniXNU/ShengNovatekTouch/blob/3b44b1b7603eaadae942ea44ddc51bdcc48ad060/Test/touch-core.c)
  Command: <code>python3 scripts/check-touch-host.py</code>. Revision: `3b44b1b7603eaadae942ea44ddc51bdcc48ad060`.
- `host`: [Four model suites pass ASan and UBSan, including thermal drift, edge contacts and multi-finger tracking.](https://github.com/UniXNU/ShengNovatekTouch/pull/5)
  Command: <code>python3 scripts/check-touch-host.py (resolved device and board sources)</code>. Revision: `57f9428f8825bfc882552f863f8e8e1839cd7226`.
- `source`: [Implementation and configuration described in this section](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/TouchBoard.h)
- `host`: [Source-interface compile audit with uncommitted workspace changes; source and object hashes are recorded. Link/runtime/edge qualification remain false. Historical device results in this area apply to iOS 17.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados26-source-drivers.json)
  Command: <code>cd ../UniXNU &amp;&amp; python3 scripts/build-sheng-source-drivers.py --tree out/sheng/ipados-26.5.2-23F84/sheng_ipados26/tree --device ../UniXNU-sheng --storage-source out/driver-sources/IOStorageFamily --hid-source out/driver-sources/IOHIDFamily --with-storage-family</code>. Revision: `2ab05c11ae80e8b59dac2d312f627e78cacc0fca`.
- `device`: [Boot 532856a9 retained 6,195 HID report timestamps. The median interval between reports was 8.334 ms.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/TouchProbe.cpp)
  Command: <code>fastboot boot sch1.img</code>. Revision: `8fcf9a4e0f3c5a23a820f85fd25189e2c7e83f87`.
- `device`: [Five fingers retained distinct IDs through a 250 ms pause. All 57 rapid typing contacts released. Both App Switcher gestures failed and rapid taps sometimes selected alternate characters.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados27-touch-frame-gaps.md)
  Command: <code>fastboot boot sch2.img</code>. Revision: `8ec842f38c21ef1d73e12000fae16df7442e0c73`.
- `host`: [The selected input archives compile and link into the macOS 27.3 kernel image.](https://github.com/rponeawa/UniXNU-sheng/blob/d4f97b86b7bcf239f03ab9fe34bfb1f295901400/reports/sheng-macos27-source-lab.json)
  Command: <code>prepare-sheng-gpu-lab.py --preserve-data</code>. Revision: `d4f97b86b7bcf239f03ab9fe34bfb1f295901400`.
- `host`: [ShengNovatekTouch 69fdd6223ed2572aa8bd8351e77c53a238276130 compiles and links against the selected SM8550 interfaces in the macOS 27.3 integration.](https://github.com/UniXNU/UniXNU-sheng/pull/99)
  Command: <code>python3 scripts/run-local-kernel.py --sdk SDK --tools TOOLCHAIN -- build kernel prelink -D ../UniXNU-sheng --os macos-27 --data-ramdisk installed-data.dbr --skip-preflight</code>. Revision: `ef015993fb686b29d915a64463a4adaf03dbf77e`.
- `host`: [The production touch-lid gate host checks passed and the integrated kernel reached the desktop. Physical lid transitions remain pending.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-cover-input.md)
  Command: <code>macOS cover host checks and guarded v0 desktop capture</code>. Revision: `ac40d6811c15f775371db7d0aa1fccb3f099b8e6`.
- `host`: [The touchscreen sends a release frame on cover closure and gates later frames until opening. Power-key wakes are consumed by the wake path and request a full user wake. Existing lid-gate and wake-source host checks passed.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-sleep-wake.md)
  Command: <code>existing sleep, input, backlight, WN8030, previous-log and target XNU compile checks</code>. Revision: `5d8fedb97a1834db292fdc8f2b09b95c2c9fdb2e`.
- `host`: [Wired sheng\_touch\_post\_display\_wake\(\) TDDI recovery verifying fw\_info and advancing THP frames after display wake, reloading touch firmware with SPI waits disarmed and resetting touch core via nvt\_touch\_reset\(\) when stalled, and exporting \[touch\] wake counters. TouchProbe.cpp compiles cleanly with XNU flags and -Werror against upstream ShengNovatekTouch and ShengHidInput.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/TouchProbe.cpp)
  Command: <code>python3 scripts/check-display-standby-host.py</code>. Revision: `18528b19301b88071755c40ad6858134e26632ca`.
- `host`: [Extended macOS vmm-hide host test coverage for Weather and WeatherWidget \(16 names, 184/255 bytes\); input paths unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-vmm-hide-policy-host.py)
  Command: <code>python3 scripts/check-vmm-hide-policy-host.py</code>. Revision: `732eb51fb83c06f7d7dc0fc62fba09fc4193f0e1`.
- `host`: [Wired macOS-only ShengAlsHidService IOHIDEventService bring-up in HidInputProbe.cpp \(gated on native\_hid\_class\_sizes\[2\]==200 and als\!=0\) with 326-slot 26C5035r vtable/PAC descriptor \(hid-event-service-26C5035r.json\); digitizer, button, and fingerprint input paths unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/HidInputProbe.cpp)
  Command: <code>python3 scripts/check-qsh-als-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `abfc6515f41bd86db9f3dd34ba9b4d2a3d6b6fef`.
- `host`: [A display wake counts as healthy only when the frame counter moves between peeks. A stopped controller with a valid stale header, one valid peek or a failed firmware read is reloaded.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/touch_wake_host.c)
  Command: <code>python3 scripts/check-touch-wake-host.py</code>. Revision: `a8baa50ca20fe4d87d15ebc0edb8ddfeca6071d7`.
- `device`: [Xiaomi Pad 6S Pro 12 GiB, macOS 27.3 26C5035r, in a build of an earlier main with the same wake code: touch works after a cold boot, and two display wakes found the scan stopped, reloaded the firmware and received touches again. Lid closing was not tested.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/TouchProbe.cpp)
  Command: <code>sysctl -n kern.unixnu_disp_diag</code>. Revision: `a8baa50ca20fe4d87d15ebc0edb8ddfeca6071d7`.
- `host`: [The pinned macOS process matcher accepted WindowServer and rejected partial and case-changed names. The entry list fits in 197 bytes and the iPadOS fixture has no such list. The touch lid and wake host models passed.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-vmm-hide-policy-host.py)
  Command: <code>python3 scripts/check-vmm-hide-policy-host.py &amp;&amp; python3 scripts/check-touch-lid-host.py &amp;&amp; python3 scripts/check-touch-wake-host.py</code>. Revision: `4e7314ce8fe6fd7e55b3b89087dbd467bb013993`.
- `host`: [Touch display-wake and refresh-change branches pass 11 host checks; ButtonProbe/FingerprintProbe changes are from the earlier sleep branch.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/TouchProbe.cpp)
  Command: <code>python3 scripts/check-touch-wake-host.py</code>. Revision: `fb1f16298b656532900c99cb6665e743ceb265d4`.
- `source`: [The host IOHID mock defines the common property-change message and a no-op messageClients for KeyboardCover's cover-state notification. Real touch/HID drivers are unchanged: sheng's built-in NativeHidInput digitizer is mapped by macOS to the rotated display, and PR \#360 verified aligned touch in all four orientations without input changes.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/keyboard-hid/MockHid.h)
- `source`: [TouchProbe reports each new touchscreen contact to the weak GPU gesture hook so the first touch-down can pre-boost the GPU; touch transport, stroke records and HID delivery are unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/TouchProbe.cpp)
- `source`: [Portable sheng chord state machine adapted from the reference KeyCombo.h: power = 1&lt;&lt;1, near volume = volume down \(PON RESIN\) = 1&lt;&lt;3; 150 ms combine delay, 1500 ms long press, a pulse for a short near press, the far volume key ends the chord, and power is withheld only while the chord is considered/taken.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengButtonCombo.h)
- `source`: [Small IOService started from SourceStorage: sets ShengScreenshots and messages clients only for a completed chord; sheng\_buttons\_service\_ready\(\) gates the kernel chord and no boot argument is added.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengButtons.cpp)
- `host`: [PASS button combo \(100 checks\) under ASan/UBSan: both key orders, 150 ms boundary, late near/power, near-only short pulse and held report, far volume ending the chord, 1500 ms long press with power re-reported, disabled/reset, and holding state.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/button_combo_host.cpp)
  Command: <code>c++ -std=c++17 -Wall -Wextra -Werror -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all -I package package/tests/button_combo_host.cpp &amp;&amp; ./button_combo_host</code>. Revision: `99f9825799e3a60ab7f5b82c2c647b05a5d4b1d3`.

## keyboard {#keyboard}

`device-verified`

### Hardware and dependencies {#keyboard-inputs}

- Nanosic WN8030 keyboard controller on I2C9 \(QUP2 SE1 at 0x884000, client 0x4c, GIC SPI 583\); interrupt GPIO 62, reset GPIO 58, sleep GPIO 57, status GPIO 56, supplies vreg\_l12b\_1p8 and vreg\_l13b\_3p3, from sm8550-xiaomi-sheng.dts of https://github.com/ianchb/sm8550-mainline.
- Lid and tablet-mode hall sensors on GPIO 171 and 172, active low.
- The controller RAM image nanosic/MCU\_Upgrade.bin pinned in proprietary-files.txt.
- SmartCoverServiceFilter.plugin and the IOHIDFamily-2238.120.5 event driver of iPadOS 27.0.1 \(24A446\).

### Configuration {#keyboard-configuration}

- keyboard=1 starts the driver. keyboard-khz selects 1000 \(default\), 400 or 100 kHz; keyboard-backlight sets the backlight from 0 \(default\) to 100.
- The supplies use active TCS 2 of the apps RSC under AppsSmmuLock, as the microphone and USB rails do.
- The iPadOS 27 build compiles KeyboardCover.cpp with the source interface command of NativeHidInput and embeds the pinned image.

### Procedure {#keyboard-procedure}

- Run scripts/extract-files.py --section Keyboard before building.
- Run scripts/check-wn8030-host.py, scripts/check-qcom-tee-wire-host.py, scripts/check-keyboard-cover-host.py, scripts/check-keyboard-service-host.py and scripts/check-geni-i2c-host.py.
- Boot with the cover attached, verify MiAuth completion past 10 minutes without lockout, type, use the touchpad, fold the cover behind the tablet, close it and detach it, then read the K and KA rows of the boot log.

### Development findings {#keyboard-findings}

- Without MiAuth, the WN8012 keyboard cover retries 0x24 eight times at \~60 s intervals \(\~7.5 to 8 minutes\) and then stops emitting 0x05 keyboard reports while keepalive and accelerometer frames continue. QcomDevAuth.cpp authenticates the cover asynchronously over Qualcomm QTEE SMCInvoke, SHMBridge, a UFS RPMB listener \(service 0x2000 over ShengUfs W-LUN 0xC4\) and the pinned devauth.mbn TA staged into /private/var/ngpu/firmware/qcom/sm8550/sheng/devauth.mbn; on macOS 27.3 hardware \(2026-11-21\) the handshake completed \(ta\_status 0xaa00000d, rpmb read err=0\), 0x24 retries stopped immediately, and typing remained responsive past 40 minutes.
- The shared macOS display archive compiles battery authentication alongside the keyboard, display and USB services. Battery authentication requests use the existing serialized battery-manager queue.
- The macOS pointer sends raw controller displacement at a declared 828 counts/inch. Every nonzero single-count sample, including diagonal motion, reaches HID; only unchanged reports are suppressed. Scroll remains 48 counts per step.
- Each HID device owns one 21-byte input buffer, serialized by its command gate. Synchronous report consumers finish before reuse; recursive submissions are rejected. Stop prevents further input, and free removes the gate and releases the buffer.
- The worker drains at most 16 frames before servicing control deadlines. Failed reads retain their pending interrupt and retry after 100 ms. Failed keepalive commands wake the controller through its sleep GPIO; three consecutive read or control failures release input and reload firmware, with failed reloads backing off to 32 s. Idle alone never triggers a reset. A 12 s frame poll catches missed controller edges; a 1 s hall poll repairs missed gate changes.
- Cover attach/detach queues Xiaomi battery property 0xe4 through the battery work loop.
- keyboard-lone=1 keeps a report's only touching contact although the controller gives it no confidence; two or more such contacts are still lifted as resting hands. Not yet run on hardware.
- On macOS the touchpad is dead while its reports carry only touching contacts without confidence \(3 to 28 s at first use\); cause unknown, the KP rows record such reports. The pointer takes movement only between reports with the same contact ids and keeps a click's button until release.
- On macOS 27.3 the cover is a keyboard and a pointer: no Keyboard Power input \(macOS reads it as the power key held down\) and the touchpad as relative motion, scroll steps and two buttons \(wn8030\_pointer\_report\). On the tablet the keys work, macOS's keyboard setup completes and the pointer moves in the right directions \(macOS 27.3, 2026-11-10\); scrolling and the buttons were not reported on.
- keyboard=1 is in the macOS 27.3 kernel arguments; the cover enumerates there as an I2C HID keyboard.
- The boot ROM answers id 0xc8 in state 0, takes a 65-byte header \(state 1\), 99 data blocks of up to 503 bytes, a verify command \(state 3\) and a boot command. The image header's ram\_code\_checksum is the byte sum of the 49756 code bytes; the header command carries their 32-bit word sum.
- Controller frames start with 0x57 and byte 3 names the content: report 5 keyboard, 6 consumer, 0x19 touchpad, 0x22 to 0x24 vendor messages \(0xa2 attach state, 0x64 accelerometer, 0x24, 0x31 and 0x32 authentication\).
- SmartCoverServiceFilter matches a service whose usage pairs include Touch Pad, Finger and Keyboard and whose transport does not contain test, and it needs SurfaceDimensions. IOHIDDevice lists only Application and Physical collections as usage pairs, so the fingers are Physical collections of one device.
- The event driver's SurfaceDimensions conversion handles only centimetre units \(0x11\); the touchpad X and Y extents are 9.35 and 5.55 cm.
- Keyboard Power \(page 7, usage 0x66\) as a feature and an input element sets KeyboardEnabled, which decides whether the system shows the on-screen keyboard.
- Every I2C transfer runs from the engine interrupt. The keyboard thread sleeps until a controller, hall or engine event or the 12 s keep-awake deadline.
- The controller's touchpad Y grows toward the hinge; the driver sends 2031 minus Y.
- SmartCoverServiceFilter aborts backboardd \(index past the end of the hand event's children\) when a touching contact with Touch Valid 0 is the last child. The driver sends such palms as lifted.
- While a finger moves, the controller sends about 20 touchpad frames per second at both 100 kHz and 1 MHz.
- build-gop-legacy-display-27.py records the macOS SoftwareAES sources in its archive fingerprint; the keyboard cover objects and vtable bindings are unchanged.
- scripts/build-gop-legacy-display-27.py includes AppleARMBacklight.cpp, ShengBattery.cpp and ShengBattmgr.c alongside keyboard sources in its archive fingerprint.
- Kept existing keyboard and HID input wiring unchanged while extending scripts/build-gop-legacy-display-27.py with the M4.8 direct-scanout display headers.
- The shared board builder hashes CpuFreqSnapshot.h with board inputs; this dependency update does not change keyboard behavior.
- scripts/build-gop-legacy-display-27.py compiles WifiAwdl.cpp and hashes WifiAwdl\*.h and WifiLogExport.h into the macOS archive fingerprint; keyboard behavior is unchanged.
- Ported native built-in Apple MTCompactV7 multitouch trackpad split \(ShengTrackpadCover\) and WN8030 cover MIAUTH authentication and link recovery with host unit tests.
- scripts/package.sh runs scripts/extract-files.py via the @fetch mirror by default so pinned nanosic/MCU\_Upgrade.bin is staged automatically, while build-gop-legacy-display-27.py also supports UNIXNU\_ALLOW\_MISSING\_FIRMWARE=1 for --skip-extract builds.
- scripts/build-gop-legacy-display-27.py compiles WifiAwdl.cpp unconditionally alongside board objects; keyboard driver objects are unchanged.
- scripts/build-gop-legacy-display-27.py compiles LegacyDisplaySupport27.c on non-macOS builds so KeyboardProbe.cpp and FingerprintProbe.cpp link cleanly without macOS ShengDevauth objects.
- scripts/build-gop-legacy-display-27.py compiles board objects with -Os for prelink \_\_TEXT\_EXEC headroom; keyboard driver behavior is unchanged.
- Removed --skip-extract from CI packaging so real MCU\_Upgrade.bin firmware \(82524 bytes\) is embedded for KeyboardProbe.cpp.
- build-gop-legacy-display-27.py hooks QcomCamera \(gated by cam=1\); keyboard cover paths are unchanged.
- Updated QcomCamera to 9b42272 \(aligned sensor reset delays, link frequencies, and default exposure/gain\) and wired pure-kernel Virtual UVC 1.1 \(build-sheng-uvc.py, usb-uvc-26C5035r.json, ShengVirtualUvc.cpp, default-on macOS CameraProbe.cpp, cameracaptured re-enabled on macOS in BootWatchdogPolicy.c, policy host tests updated\); existing subsystems are unchanged.
- Deferred IOMobileFramebufferLegacy original-bindings.S emission in scripts/build-gop-legacy-display-27.py for ShengExternalDisplay inherited slots; keyboard driver objects are unchanged.
- Added weak GopFramebuffer backlight hook stubs in scripts/build-gop-legacy-display-27.py for static arm64e kernel links; keyboard driver objects are unchanged.
- Switched GopFramebuffer backlight hook stubs in scripts/build-gop-legacy-display-27.py to strong symbols for XnuPrelink compatibility; keyboard driver objects are unchanged.
- Gated planar IOSurface fallback stubs in scripts/build-gop-legacy-display-27.py on fixture bindings instead of XNU\_TARGET\_OS\_OSX; keyboard driver objects are unchanged.
- Keyboard cover quiesces the link across platform sleep, reports lid changes during DarkWake and no longer treats empty cover reports as activity; host checks pass.
- scripts/build-gop-legacy-display-27.py adds ALS HIDEvent color header declarations and bridge bindings only; keyboard generated headers and bindings are unchanged.
- scripts/build-gop-legacy-display-27.py delegates xHCI ABI header generation and slot-390 verification to scripts/usb\_xhci\_abi\_check.py; keyboard driver objects are unchanged.
- The shared display builder also compiles the opt-in Focus Pen HID object and hashes its pen headers for the macOS archive; keyboard cover objects, HID bindings and keyboard behavior are unchanged.
- scripts/build-gop-legacy-display-27.py adds the small ShengButtons late class and its ShengButtons.cpp/ShengButtonCombo.h macOS inputs for the screenshot chord; keyboard driver objects, cover bindings and generated headers are unchanged.

### Completion criteria {#keyboard-completion}

- Keys, consumer keys and the touchpad reach iPadOS, with touchpad gestures from SmartCoverServiceFilter.
- Folding the cover behind the tablet or closing it releases input and shows the on-screen keyboard; attaching and detaching create and remove the device.

### Current limits {#keyboard-limits}

- The pointer hitches about once a second while moving; the cause is not known.
- The tablet accelerometer is not available, so only the hall sensors gate input, not the hinge angle.
- The mic mute LED is not synchronized, and the backlight is a fixed level.
- Raw pointer motion, buffer reuse, battery synchronization and communication recovery have host coverage; their effect on the reported macOS charging and idle failures is not yet measured on hardware.
- Controller suspend and resume are not implemented.

### Next action {#keyboard-next_action}

- Measure diagonal pointer cadence, charging at boot and keyboard/touchpad response after extended idle with the recovery image.
- Implement controller suspend and resume.

### Evidence {#keyboard-evidence}

- `source`: [The added xHCI interrupter define affects only the generated USB header. The keyboard objects and bindings are built as before.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
- `source`: [Thermal/GPU header and source hashes added to the shared board archive fingerprint; keyboard driver and HID behavior unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
- `source`: [Implementation and configuration described in this section](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/KeyboardProbe.cpp)
- `host`: [2536 codec checks pass under ASan and UBSan. For the pinned image the header command and the first and last data commands match the script's own encoding of the boot ROM structures \(99 blocks, 49756 code bytes\).](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-wn8030-host.py)
  Command: <code>python3 scripts/check-wn8030-host.py</code>. Revision: `87dd80c2de24d40a5038e4d73f2ce444e23de84c`.
- `device`: [iPadOS 27.0.1 \(24A446\) with appsync=1: the image loads in 586 ms at 1 MHz, attach creates the HID device, typing, Caps Lock, the touchpad and its pointer and scroll gestures work, folding the cover behind the tablet disables input, and the buttons arm \(B st=3\).](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/KeyboardProbe.cpp)
  Command: <code>fastboot boot boot.img</code>. Revision: `87dd80c2de24d40a5038e4d73f2ce444e23de84c`.
- `host`: [3185 checks pass under ASan and UBSan, including 67- and 513-byte writes and 68-byte reads through a 16-word FIFO model.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/geni_i2c_host.c)
  Command: <code>python3 scripts/check-geni-i2c-host.py</code>. Revision: `83e43ef798df30a889a3cea76d6393a962d35d77`.
- `host`: [PASS WN8030: 5195 checks under ASan and UBSan, including raw single-count motion, diagonal cadence, contact transitions, buttons and scroll. Pinned firmware commands match all 99 blocks.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-wn8030-host.py)
  Command: <code>python3 scripts/check-wn8030-host.py</code>. Revision: `e0fbcadbb6f26ff232703e6bb1bfc18bfbb2ffb9`.
- `host`: [PASS keyboard HID: 5199 iPadOS checks and 5107 macOS checks under ASan and UBSan. The actual KeyboardCover.cpp uses one descriptor across mixed report lengths and concurrent producers; recursive input and stopped devices cannot overwrite or submit it. Failure cleanup releases all mock objects. The macOS descriptor declares 828 counts/inch and leaves scroll units unset.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-keyboard-cover-host.py)
  Command: <code>python3 scripts/check-keyboard-cover-host.py</code>. Revision: `e0fbcadbb6f26ff232703e6bb1bfc18bfbb2ffb9`.
- `host`: [PASS keyboard service: 123 checks under ASan and UBSan for retry without a new edge, bounded input batches, idle without resets, keepalive wake, failed state writes, repeated read failures, recovery backoff and counter wrap.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-keyboard-service-host.py)
  Command: <code>python3 scripts/check-keyboard-service-host.py</code>. Revision: `e0fbcadbb6f26ff232703e6bb1bfc18bfbb2ffb9`.
- `host`: [The keyboard integration compiles and links into the macOS 27.3 kernel image.](https://github.com/rponeawa/UniXNU-sheng/blob/d4f97b86b7bcf239f03ab9fe34bfb1f295901400/reports/sheng-macos27-source-lab.json)
  Command: <code>prepare-sheng-gpu-lab.py --preserve-data</code>. Revision: `d4f97b86b7bcf239f03ab9fe34bfb1f295901400`.
- `host`: [The arm64e source input transport builds with GENI SPI. NativeHidInput and ShengKeyboardCover vtables match the original diversities, with 76 IOHIDDevice bindings.](https://github.com/UniXNU/UniXNU-sheng/commit/9890389dd7c7a1ec0f7dcdab62cb979fd2bb0cbe)
  Command: <code>scripts/package.sh --os macos-27</code>. Revision: `9890389dd7c7a1ec0f7dcdab62cb979fd2bb0cbe`.
- `host`: [WN8030, macOS HID and keyboard trace host checks passed. The device cover-service query returned ProductID 163; physical trackpad motion remains pending.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-cover-input.md)
  Command: <code>macOS cover host checks and guarded v0 desktop capture</code>. Revision: `ac40d6811c15f775371db7d0aa1fccb3f099b8e6`.
- `host`: [Cover pointer reports use their arrival timestamps; a gap above 60 ms resets contact tracking and pending motion. Immutable cover metadata remains in read-only data. Existing macOS keyboard HID and pinned WN8030 firmware-command checks passed.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-sleep-wake.md)
  Command: <code>existing sleep, input, backlight, WN8030, previous-log and target XNU compile checks</code>. Revision: `5d8fedb97a1834db292fdc8f2b09b95c2c9fdb2e`.
- `host`: [Added WakeOnClamshell lid policy gating in LidClamshell.h and registered ShengDisplayStandby, ShengPanelPower, ShengPowerPolicy, ShengPowerBus, and ShengLed in build-gop-legacy-display-27.py; lid\_clamshell\_host \(71 checks\) PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/LidClamshell.h)
  Command: <code>cc -std=c11 -O2 -Wall -Wextra -Werror -fsanitize=address,undefined package/tests/lid_clamshell_host.c &amp;&amp; ./a.out</code>. Revision: `4839727859a2c9403542807b17597e223355857a`.
- `host`: [Fixed SharkyWOA-aligned keyboard/trackpad hang causes: 400 kHz I2C \(5/12/24\), GPIO 62 TLMM\_PULL\_NONE + stuck-LOW heal + multi-frame drain, recoverController\(\), polled RPMh TCS 2, applyInputState\(\) fail-fast, wn8030\_keep\_lone\_contact=1 default with confidence bit promotion. All host checks PASS \(GENI I2C 3185, WN8030 2851, service 123, iPadOS HID 5200, macOS HID 8189, link 25\). Host-verified only; awaiting on-device verification.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/KeyboardProbe.cpp)
  Command: <code>WN8030, GENI I2C, keyboard service, keyboard HID (iPadOS/macOS), keyboard link host tests</code>. Revision: `80f5551caab4f028bbdd38b1ee5640125166fe2b`.
- `host`: [Wired IOMobileFramebufferLegacy::protectionBits\(\) ABI/JSON \(slot 367 macOS 26C5035r, slot 263 iPadOS 24A446, NATIVE\_LEGACY\_PROTECTION\_BITS=1\) and weak\_import native\_external\_display\_active clamshell guards in CpuFreqProbe, GpuPowerProbe, and ThermalProbe \(keyboard area\). All host suites PASS \(cpufreq panel-off-park 55 checks\). Not run on hardware.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/legacy-display-26C5035r.json)
  Command: <code>python3 scripts/check-cpufreq-snapshot-host.py &amp;&amp; python3 scripts/check-gpu-power-host.py &amp;&amp; python3 scripts/check-thermal-policy-host.py &amp;&amp; python3 scripts/check-thermal-level-host.py</code>. Revision: `548c70c0bf32b0f1f9fb71d986d23272c9f2e4d5`.
- `host`: [Added ShengStockFallbackEq.h to the build-gop-legacy-display-27.py source list; keyboard code and tests unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>python3 scripts/check-audio-lifecycle-host.py</code>. Revision: `532d4a8c1ac122cde7fe7522ac2d65428a5789eb`.
- `host`: [Switched ShengDp, ShengExternalDisplay, and FingerprintProbe to -Oz for \_\_PRELINK\_TEXT headroom; keyboard code unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>CI run 50535900651 prelink.log check</code>. Revision: `ca91e778aaa515d71e99b7241ad47c3a5bb5ff87`.
- `host`: [Moved read\_result\_reg\[512\] \(512 B\) to \_\_DATA\_CONST,\_\_const under \_\_APPLE\_\_ \(verified via size -m\); keyboard behavior unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengRpmb.c)
  Command: <code>cc -std=c11 -Os -Wall -Wextra -Werror -c package/ShengRpmb.c &amp;&amp; size -m</code>. Revision: `c7c1b95a8a8c89eeb1a5c23669fc74f7944ee829`.
- `host`: [Compiled ShengAudioReach.c and ShengCs35Halo.c with -Oz \(\~19.6 KiB saved\); keyboard code unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>cc -std=c11 -Oz -Wall -Wextra -Werror -c package/ShengAudioReach.c package/ShengCs35Halo.c</code>. Revision: `ddeab4c3fb5f94edc5857e05153d5e18dbc9789a`.
- `host`: [Added ShengAls.c to the build-gop-legacy-display-27.py source list; keyboard behavior unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>python3 scripts/check-qsh-als-host.py</code>. Revision: `77d03e20444939cfe8bb10517a151277a544985d`.
- `host`: [Registered ShengDp \(-Os\) and macOS-only ShengExternalDisplay compilation units and source-hash inputs in scripts/build-gop-legacy-display-27.py; keyboard build units unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>python3 -m py_compile scripts/build-gop-legacy-display-27.py &amp;&amp; python3 scripts/check-sheng-dp-host.py</code>. Revision: `82aca6834c04b1192042e491f8d7c45e40428396`.
- `host`: [Added ShengTftp.c, ShengFastRpc.cpp \(-Oz\), and ALS/QRTR/FastRPC/TFTP/VFS headers to build-gop-legacy-display-27.py object and source-fingerprint lists; keyboard build units unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>python3 -m py_compile scripts/build-gop-legacy-display-27.py &amp;&amp; python3 scripts/check-sensors-fastrpc-host.py</code>. Revision: `2407e9e0bd9a35406cc36f6d4cc71a01f91fbded`.
- `host`: [Compiled ShengAls.c and ShengTftp.c with -Oz for \_\_PRELINK\_TEXT headroom; keyboard build units unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>python3 -m py_compile scripts/build-gop-legacy-display-27.py &amp;&amp; python3 scripts/check-sensors-fastrpc-host.py &amp;&amp; python3 scripts/check-qsh-als-host.py</code>. Revision: `2b40a2c0536be2c24b99a9dc94255519741e6e66`.
- `host`: [Added ShengAdc5Gen3.h, ShengChargeThermal.h, and ShengBattmgr.h to the board archive fingerprint and compiled ShengBattery.cpp/ShengBattmgr.c with -Oz; keyboard cover units unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>python3 -m py_compile scripts/build-gop-legacy-display-27.py &amp;&amp; python3 scripts/check-charge-thermal-host.py &amp;&amp; python3 scripts/check-battery-host.py</code>. Revision: `401699a241c86d0bc0443a1d3c841bd666fca9b6`.
- `host`: [Compiled and PAC-verified macOS ShengAlsHidService.cpp \(-Oz, staged IOHIDEventTypes.h\) against hid-event-service-26C5035r.json in build-gop-legacy-display-27.py; keyboard build units unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>python3 -m py_compile scripts/build-gop-legacy-display-27.py scripts/gen-hid-event-service-abi.py &amp;&amp; python3 scripts/check-qsh-als-host.py</code>. Revision: `1b09355ba2d2ddff138573d483cca2ad27b5903f`.
- `host`: [KeyboardProbe notifies ShengSleep on lid edges, gates kIOPMSetValue on WakeOnClamshell, and defers bare kIOPMClamshellOpened while WakeOnClamshell=0 during sleep; host tests pass \(17 publishLid integration checks, keyboard cover 5200/8189, link 25, touch lid 323\). Not run on hardware from this branch.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/KeyboardProbe.cpp)
  Command: <code>python3 scripts/check-lid-clamshell-host.py &amp;&amp; python3 scripts/check-keyboard-cover-host.py &amp;&amp; python3 scripts/check-keyboard-link-host.py &amp;&amp; python3 scripts/check-touch-lid-host.py</code>. Revision: `7c485ee60c0c84b1e1d18d5a2df44dba04babfef`.
- `host`: [The display archive builder applies its new video flag only to ShengDpu9Backend. The keyboard cover and service host tests passed 8189 and 123 checks respectively.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>python3 scripts/check-keyboard-cover-host.py &amp;&amp; python3 scripts/check-keyboard-service-host.py</code>. Revision: `03752e64881af734a1b95e0be012194d6e590186`.
- `host`: [The shared archive builder retained the keyboard cover components. Host checks passed for 8189 macOS and 5200 iPadOS keyboard HID cases, plus 123 keyboard service cases.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>python3 scripts/check-keyboard-cover-host.py &amp;&amp; python3 scripts/check-keyboard-service-host.py</code>. Revision: `4e7314ce8fe6fd7e55b3b89087dbd467bb013993`.
- `source`: [The macOS kernel builder now force-loads board service archives and compiles ShengBootSwitch.cpp for macOS only; KeyboardProbe changes are from the earlier sleep branch. No keyboard host check was rerun for this build.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
- `source`: [KeyboardCover publishes ShengCoverAttached and messages interested clients on real attach/detach/resume; KeyboardProbe publishes it at those transitions. Key and trackpad HID behavior is unchanged; keyboard cover host tests PASS 5200 \(iPadOS\) and 8189 \(macOS\) checks.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/KeyboardCover.cpp)
- `source`: [MacBook modifier layout remap added from upstream PR \#333: Wn8030.c wn8030\_keyboard\_report\(\) swaps Left Alt/Left GUI, maps Right Alt to Right Command and Right Control/Right GUI/Application \(0x65\) to Right Option under keyboard-mac-layout \(default 1 on macOS, 0 on iPadOS\), with key-slot compaction. KeyboardProbe routes the remapped report to HID and typing/palm checks. Host checks: WN8030 2908 checks pass \(both OS variants\), keyboard HID 5200/8189 checks, keyboard service 123 checks; hardware layout acceptance pending.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-wn8030-host.py)
- `source`: [Memory info from upstream PR \#414: ShengMemoryInfo parses SMEM item 603 \(SMEM\_DDR\_INFO\) and the late probe publishes NUL-terminated dram-type/dram-vendor on IODeviceTree:/chosen for System Information SPMemoryReporter; both legacy-display builders compile the new object. Host check 27 checks plus builder/LegacyDisplayProbe wiring PASS. Keyboard assembly adds only the new object; keyboard behavior is unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
- `source`: [WN8030 gesture predicates cover multi-finger trackpad contacts, Command/Control shortcuts, F3/F4 and consumer keys; KeyboardProbe calls the weak GPU hook for those reports after remapping. One-finger pointer and plain typing do not call it. WN8030 host checks now 2921 checks.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/KeyboardProbe.cpp)
- `source`: [Added display/ShengDpu9Sched.h to the build-gop-legacy-display-27.py source list; keyboard behavior unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)

## GPU {#gpu}

`implemented`

Components: `Adreno740`, `AdrenoMetal`, `NativeMetal`, `AirNir`, `Sm8550Platform`, `AdrenoPM4`, `AdrenoFirmware`, `ArmSmmu4K`.

### Hardware and dependencies {#gpu-inputs}

- A740 GPU/GMU registers, GPU SMMU streams 0/1 and GMU stream 5, signed ZAP firmware and board power votes.
- Turnip, metal2vulkan, AIR translation and the selected OS GPU/Metal ABI.

### Configuration {#gpu-configuration}

- Select Adreno740, AdrenoMetal and AirNir; shared SM8550 operations arrive through component dependencies.
- Board scripts combine shared GMU code with package/ShengGmuVotes.c.
- gpu-preempt defaults to 2: requested high priorities use ring 0, normal/low work uses ring 1. Mode 1 sends only low/background to ring 1; mode 0 selects one ring.

### Procedure {#gpu-procedure}

- Qualify power, firmware, SMMU and GMU startup before command submission.
- Check memory mapping, command completion and a known rendered image before staging the Metal plugin.

### Development findings {#gpu-findings}

- On macOS, System Information lists a GPU only below a service named sgx, from the model and gpu-core-count of its first child. GpuPowerProbe.cpp puts the accelerator below such a node. The node has no device\_type: with sgx there, the report names Apple as the vendor and the chip as the GPU.
- Shared uniform descriptor ranges in RUNTIME 2339 can place a binding beyond its window-sized shader array. AdrenoMetal 79a2d579 sizes eligible uniform arrays to the aligned device range limit and selects a separate compiler cache version. On sheng both the corrected 1b5a527f source and complete be905fd8 development source produce a 56-source atlas pixel-identical to the main reference. CB 4 passes 2, 4 and 5 match the reference statistics, and widget and Settings backgrounds are complete. Both unattended cycles returned to fastboot.
- The macOS 27.3 capture completed 19572 function checkpoints and 129 of 258 eligible libraries. The pass reported 8037 refused functions and one GPU recovery; numerical and performance comparison awaits complete priming.
- The macOS runtime build inventories Metal libraries from OS, SystemOS and App, embeds the list in the plugin and packages its sidecar. Missing or invalid inventory keeps the priming pass incomplete. Planned lab returns record prime-resume so interrupted work can resume after reboot.
- The macOS run139 lowering-worker-off experiment \(metal-flow=6\) did not demonstrate a lower heavy-frame commit-to-schedule median: 17.4 ms versus run136 at 17.0 ms, with unequal retained trace windows. The default is retained and the experiment is closed. The final capture still reports one recovered GPU hang; the zero-high-word fault root cause remains unresolved. See reports/macos27-memory-run139.md.
- The GPU governor counts a 16 ms window as work only when the GPU was busy for 1 % of it or the ring holds jobs; an idle window's trace of busy time is rest, so the wake boost fires at the first work after a pause \(60 to 95 boosts a run on hardware, none before\).
- macOS 27.3: DarwinBoot lists the free memory outside the kernel's window \(the low DRAM bank, about 867 MiB\) and package/GpuMemoryPool.cpp hands it to the GPU driver, which serves buffer objects from it before it takes window memory \(gpu-pool=0 turns it off\). gpu-bundle-system=1 is off: with the plugin only under /System/Library/Extensions IOGPU refuses it and WindowServer gets no Metal device.
- Fence waiters are woken by the driver's completion pass from the GPU interrupt \(gpu-fence-wake=0 keeps the timed pause\); a submission no longer cleans the driver's eleven context buffers \(8548 KiB each time before\); a GPU-denied task submits at background priority; gpu-dcvs-span sets how many 16 ms windows the governor sums \(default 1\). Not yet run on hardware.
- The Metal runtime discards idle resources that callers declare Volatile and answers Empty when they are used again \(gpu-purge=0 keeps them\). Not yet run on hardware.
- The GPU governor treats the GPU as idle only after 80 ms without work. One empty 16 ms window at the floor level used to count as idle, so every light frame after it took the wake boost to the top level: macOS at rest spent 96 % of the time above the floor with the GPU under 1 % busy. With the corrected rule the wake boosts at rest dropped from 530 to none in a run.
- Each ring restores its executed page-table snapshot, saves GMEM and runs the SRAM postamble. GMU keepalive covers restore-register writes through the incoming WPTR update; board writes retry AHB-fence drops.
- The shared process queue keeps FIFO across priority changes. Current live Metal requests determine priority, with task GPU role selecting foreground or background.
- All AdrenoMetal clients use one sample by default; NATIVE\_METAL\_SINGLE\_SAMPLE=0 preserves a process's requested sample counts. The frontend implements heap aliasing, swizzles, mip/slice copies, function constants and callbacks, specialized link names, backing-allocation statistics, queue capacity and full viewport/scissor arrays.
- Writable same-user caches cover frontend, runtime and Turnip IR3 artifacts; restricted clients use private caches. Normal builds enable Mesa disk caching and apply the recorded vendor patches.
- The optional wallpaper-freeze=1 mode retains a Poster renderer's first completed large IOSurface draw and parks later runtime commits. PosterBoard and compositor clients keep running. Event 60 identifies the completion boundary and parked commands.
- The current sheng iPadOS 27 image boots and accepts touch interaction, and shader priming covers 280 of 280 selected libraries. Foreground and room-worker 64 MiB allocations still overlap. Focused latency capture retains full-width runtime memory phases, command and pass timings, paired callbacks and allocation roles. GPU pixel collection and per-frame content scans are disabled.
- The kernel GPU ring keeps submission, retirement, display arrival, fence, latch, build identity and the render server's render, encode and completion thread identities; client processes forward nothing else. The decoders read only these records and write touch-window subsets.
- check-gpu-trace.py checks that Turnip's GMEM swap trace \(passes, transfers, attachments\) leaves only the render server, and the kernel store keeps events 36, 37 and 44.
- The resolved core manifest selects the complete metal2vulkan source revision and its recorded consumer patch. Imported surfaces and padded buffers render in place under the board policy, and pipeline waits use Exact.
- The macos27 target builds Turnip, the Rust bridge and NativeAdrenoMetal.bundle as arm64e Mach-Os for macOS 27 \(LC\_BUILD\_VERSION platform 1, minos 27.0\). The macOS bundle keeps the executable and Turnip in Contents/MacOS \(turnip::libraryPath looks beside the executable\) and gpu-build.json in Contents/Resources, which codesign seals as data. The macOS payload packages the plugin in its GPU addon and publishes it under /Library/GPUBundles.
- Mesa's ir3 parser needs GNU Bison 3 or newer \(-Wcounterexamples\); Xcode's bison is 2.3. The builds take tools from .cache/mesa-tools/bin first.
- GPU diagnostics retain bounded submission and wait records alongside the native driver recovery state.
- The metal2vulkan runtime refuses a device without a HOST\_VISIBLE, HOST\_COHERENT and HOST\_CACHED memory type. Turnip offers its cached coherent type only when the kernel reports NativeAdrenoParamsOwnedCoherent \(turnip-darwin-runtime-capabilities\), and the kernel reports it only with gpu-owned-coherent=1 and a passed coherence proof. On a 12 GiB sheng with macOS 27.3, a boot without the switch logged runtime floor: BelowFloor for that memory type, WindowServer found no Metal device after 30 s and aborted in WSSystemCanCompositeWithMetal, and launchd started it four times in two minutes. The same build with gpu-owned-coherent=1 started WindowServer once, and reached the desktop, Dock and Finder within a minute with the wallpaper, Dock icons and widgets drawn correctly. The macOS built-in arguments include gpu-owned-coherent=1; gpu-owned-coherent=0 on the command line turns it off.
- scripts/check-fairplay-diag-export-host.py is a diagnostics check \(its name matches scripts/\*air\*\); the GPU and AIR translation paths are unchanged.
- Attached AGXAccelerator to NativeAdrenoGpu in package/GpuPowerProbe.cpp while keeping the factory SM8550-AB GPU OPP table unchanged.
- package/GpuPowerProbe.cpp heap-allocates gSubmit/gClient to fit kernel \_\_DATA, adds telemetry, and advertises IOGLBundleName=AppleMetalOpenGLRenderer on AGXAccelerator; verified hardware OpenGL 4.1 Metal-91.7 \(ID=0x1027f00 Accel=1\) on sheng R11-R16.
- Switched mainline GPU backend default to NativeMetal, updated GpuPowerProbe.cpp for PAGE\_SHIFT cache queries and PAGE\_SIZE alignment without the legacy 2 s zapEnd delay, and wired yielding ShengScm locks.
- Updated scripts/check-fairplay-diag-export-host.py to match macOS leaving com.apple.cameracaptured enabled for pure-kernel Virtual UVC 1.1; GPU is unchanged.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- A740 coverage depends on the selected firmware and OS ABI; board qualification requires its own memory and power evidence.

### Next action {#gpu-next_action}

- Qualify concurrent Metal clients, repeated preemption, rendered pixels and frame pacing on sheng with iPadOS 27.
- Run third-party Metal applications with cryptid 0 on the metal2vulkan 963f0e64 build. Find why backboardd stopped presenting with metal-flow=1 before enabling any of its three paths.

### Evidence {#gpu-evidence}

- `host`: [Address/undefined-behavior checks pass for ring packets, preemption power sequencing, per-ring tables, queue FIFO, fence-history rollover and CPU-table fallback. Kernel, board, Turnip and Metal bridge builds target arm64e iPadOS 27. Hardware qualification of these changes is pending.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados27-gpu.md)
  Command: <code>python3 scripts/check-native-adreno-scheduling.py</code>. Revision: `509bd695c4f58dab8d2d005d1b92f5ba85312595`.
- `device`: [iPadOS 27 build 24A446, capture 532856a9, panicked while idle on the home screen. The interrupted stack reached lck\_mtx\_unlock\_contended from native\_adreno\_preempt\_irq via gpuIrq. The board now queues preemption completion on a serialized thread call.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuPowerProbe.cpp)
  Command: <code>fastboot boot sch1.img</code>. Revision: `8fcf9a4e0f3c5a23a820f85fd25189e2c7e83f87`.
- `device`: [Boot 5cfa7b18a recorded a responsive desktop through 360 s with deferred CP preemption and cross-core stack sampling disabled.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados27-touch-frame-gaps.md)
  Command: <code>fastboot boot sch2.img</code>. Revision: `8ec842f38c21ef1d73e12000fae16df7442e0c73`.
- `host`: [The patch series check passes for 25 patches over metal2vulkan 963f0e64. The frontend host check passes through the scanout presenter on Apple M1 through MoltenVK with the lowering thread, commit submission and warm pass enabled. The Turnip host simulation does not link, so its driver cache and plugin bridge phases did not run.](https://github.com/UniXNU/AdrenoMetal/tree/c333f988df1196a19abbe756f6e199984300a487/bridge/patches)
  Command: <code>python3 scripts/check-metal2vulkan-pin.py --latest; python3 scripts/check-native-metal-frontend-host.py</code>. Revision: `642c4fef77c28c5f9f32a3eb862fe8bea9ed0339`.
- `device`: [iPadOS 27 build 24A446, same manual sequence in each boot. metal-flow=0: fps average 72.1 and 68.2, low 41.5 and 35.2. metal-flow=1: fps average 67.4 and 73.2, low 30.5 and 32.3. No swap-to-GPU delay data. A further metal-flow=1 boot did not reach the desktop: backboardd stopped at 4 commits about 81 s after the boot marker, with the warm pass at 1271 records and no panic. No stacks were captured, so its cause is unknown. In all metal-flow=1 boots the warm pass added no driver data.](https://github.com/UniXNU/AdrenoMetal/blob/6d7f73437087c57ee54a41adceb1735daaea405e/bridge/NativeMetalObjects.rs)
  Command: <code>fastboot boot m2v-flow-off.img; fastboot boot m2v-flow-on.img</code>. Revision: `8d96e320996cdf33aa739ad8bf336cff0459a268`.
- `source`: [Removed the unconditional displayBound -&gt; 680 MHz lock \(rollback gpu-dcvs-display-top=1\), lowered activeFloor default from level 6 \(550 MHz\) to level 3 \(348 MHz, tunable gpu-dcvs-active-min\), smoothed GPU DCVS averaging with gpu-dcvs-span=3 \(\~50 ms window, rollback 1\), tuned ramp thresholds \(&gt;75% busy or &gt;=32 ms job -&gt; top, 1.15x up / 0.85x down\), and enforced ACK-aligned GPU thermal ceilings \(88/92/96 C 2 C hyst + PR \#171 TRAPPING/SLEEPING\) strictly after floor/touch/wake with fail-closed stale-snapshot retention. Verified by host ASan/UBSan suite check-thermal-policy-host.py.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuPowerProbe.cpp)
- `host`: [Plugin ad47c08 and the acceptance executable build against translator 400efe79 and runtime 97dc9478424a6febf81d087923e488a3; the system inventory contains 434 libraries.](https://github.com/rponeawa/UniXNU-sheng/blob/d4f97b86b7bcf239f03ab9fe34bfb1f295901400/reports/sheng-macos27-source-lab.json)
  Command: <code>prepare-sheng-gpu-lab.py --preserve-data</code>. Revision: `d4f97b86b7bcf239f03ab9fe34bfb1f295901400`.
- `device`: [The macOS 27.3 capture completed 19572 function checkpoints and 129 of 258 eligible libraries. The pass reported 8037 refused functions and one GPU recovery; numerical and performance comparison awaits complete priming.](https://github.com/rponeawa/UniXNU-sheng/blob/ef84485040ae364c91caeeed3a1a342a9b40d89d/reports/sheng-macos27-first-boot.json)
  Command: <code>scripts/run-sheng-unattended.sh sheng-macos27-inherited-prime.img 7500</code>. Revision: `c30fec292042b44537bf764468e6a15d658f21b6`.
- `device`: [Capture s4fa13-4bd7e1abb, boot DBCB42BF-E951-4E1D-91D9-CAFE40F2B363, used AdrenoMetal 840e10fc and upstream be905fd8 with the uniform array capacity correction. All pixels of the 56-source atlas match the main reference. CB 4 passes 2, 4 and 5 match the reference statistics with RGB minimum zero. The v0 image returned after 206.204 seconds; Linux retrieval took 19.213 seconds and fastboot responded.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/metal-upstream-rendering.md)
  Command: <code>AUTORESET_SECONDS=180 ADDON=latest-uniform-icons-login-addon.bin CAMERA_FRAME=observations/latest.jpg CAMERA_KEEP_SECONDS='60 90 120 150 175' scripts/run-sheng-unattended.sh sheng-latest-uniform-icons.img 420</code>. Revision: `63354480e52ca4e0e7c93f43d0f6654be7c4f387`.
- `host`: [The replacement-kernel preparation produced a v0 desktop image with runtime 2bb0552b6e78724f9ab119c3370d20ed. Retained 120 to 175 second photos show complete widget and Settings backgrounds.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-cover-input.md)
  Command: <code>macOS cover host checks and guarded v0 desktop capture</code>. Revision: `ac40d6811c15f775371db7d0aa1fccb3f099b8e6`.
- `host`: [The production launch policy check passed. The four lab control files match device revision 4a3945586f915c4891c7465dc727bf9538737da3 used by guarded capture s2fc70-50e43ee32, with enabled SSH, replacement-kernel preparation, bounded cover diagnostics and responsive final fastboot.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-cover-input.md)
  Command: <code>python3 scripts/check-boot-watchdog-policy.py</code>. Revision: `a7489b1662e6ba1753415448c928cb7d7f74ca73`.
- `host`: [The one-pass image with core 97fcbfc05da43805c123bf1c3d59337edded63c4 and component 3e556b62f9b9b05e250e41a79caf1f4e016b3ec8 passed signing and packaging. Capture sa5ae6-42021120d retained the reference atlas pixels, console user unixnu, SSH enabled and Shader Cache running=false; automatic return and Linux retrieval confirmed fastboot.](https://github.com/UniXNU/UniXNU-sheng/commit/e19928db3e6f49247f21b4593906edfc70750d65)
  Command: <code>python3 scripts/prepare-sheng-gpu-lab.py INPUT.img OUTPUT.img --core CORE --plugin PLUGIN --tools TOOLS --icon-path settings --icon-dump-cb 4:1 --auto-login-user unixnu --password-stdin --capture-graphics --ssh-public-key authorized-key.pub --preserve-data --autoreset 180 &lt; account-password</code>. Revision: `e19928db3e6f49247f21b4593906edfc70750d65`.
- `host`: [A 100495360-byte v0 image passed one-pass packaging and guarded capture s3e223-6182b8d69. A740 settled LinearCheap: linear 1.339 ms, optimal 1.048 ms, download 0.889 ms, upload 0.342 ms over eight rounds. All atlas pixels and selected attachment statistics matched the reference; automatic return and Linux retrieval confirmed fastboot.](https://github.com/UniXNU/UniXNU-sheng/commit/64e00e4d90e6455257ed477de703dfd95d25c68b)
  Command: <code>python3 scripts/prepare-sheng-gpu-lab.py INPUT.img OUTPUT.img --core CORE --plugin PLUGIN --tools TOOLS --icon-path settings --icon-dump-cb 4:1 --tiling-cost-check --auto-login-user unixnu --password-stdin --capture-graphics --ssh-public-key authorized-key.pub --preserve-data --autoreset 180 &lt; account-password</code>. Revision: `64e00e4d90e6455257ed477de703dfd95d25c68b`.
- `host`: [Both reference and candidate one-pass v0 images passed signing and packaging with the short comparison timing. A740 reference capture sa9df1-14c2a47f6 completed all four pane requests and settling with the animation, returned after 195.718 seconds, and Linux collection confirmed fastboot after 25.033 seconds.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-unattended-desktop.md)
  Command: <code>python3 scripts/prepare-sheng-gpu-lab.py INPUT.img OUTPUT.img --core CORE --plugin PLUGIN --tools TOOLS --graphics-comparison --autoreset 180 --auto-login-user unixnu --password-stdin --preserve-data &lt; account-password; SERIAL=b714917c READER=LINUX_READER CORE=CORE AUTORESET_SECONDS=180 scripts/run-sheng-unattended.sh OUTPUT.img 420</code>. Revision: `365890c8965e2698100804b41b079b32d3419055`.
- `host`: [The ordered arm64e scene and both signed v0 packages compiled locally. Reference capture sc3cc5-70185657 completed all pane requests and settling with Settings in front of the animation, then returned to fastboot. Candidate sf2a4f-76733c08 restarted WindowServer during the workload; the report command rejected it with status 2.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-unattended-desktop.md)
  Command: <code>python3 scripts/audit-gpu-desktop-comparison.py REFERENCE_CAPTURE CANDIDATE_CAPTURE --output comparison.json</code>. Revision: `fd964ee46eb855543482e2f7261bf49df3d22178`.
- `host`: [Added opt-in GPU IFPC with active-3D keepalive \(GpuIfpc.h\), SM8550 GPU LLCC v4.1 SCID 9/11 bring-up \(GpuLlcc.h\), sleep quiesce, and Wave B1 bright-screen desktop L1 \(220 MHz\) idle floor \(GpuDcvsPolicy.h\); gpu\_ifpc\_host \(216 checks\), gpu\_llcc\_host, check-gpu-power-host.py, and check-gpu-dcvs-policy-host.py ALL PASS; GpuPowerProbe.cpp compiles cleanly with XNU flags and -Werror.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuPowerProbe.cpp)
  Command: <code>python3 scripts/check-gpu-power-host.py &amp;&amp; python3 scripts/check-gpu-dcvs-policy-host.py</code>. Revision: `c3a70473c8895809b54ede6125962e810e260b7e`.
- `host`: [Wired IOMobileFramebufferLegacy::protectionBits\(\) ABI/JSON \(slot 367 macOS 26C5035r, slot 263 iPadOS 24A446, NATIVE\_LEGACY\_PROTECTION\_BITS=1\) and weak\_import native\_external\_display\_active clamshell guards in CpuFreqProbe, GpuPowerProbe, and ThermalProbe \(gpu area\). All host suites PASS \(cpufreq panel-off-park 55 checks\). Not run on hardware.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/legacy-display-26C5035r.json)
  Command: <code>python3 scripts/check-cpufreq-snapshot-host.py &amp;&amp; python3 scripts/check-gpu-power-host.py &amp;&amp; python3 scripts/check-thermal-policy-host.py &amp;&amp; python3 scripts/check-thermal-level-host.py</code>. Revision: `548c70c0bf32b0f1f9fb71d986d23272c9f2e4d5`.
- `host`: [Added IRQ-safe keepalive spinlock/refcount, IFPC and non-IFPC GX MMIO/IRQ hang guards, level-IRQ livelock prevention, SMMU CB0 fault logging, paired SPI 332 unmask, and regression check keeping RBBM\_SW\_RESET\_CMD recovery when gpu-ifpc=0 gpu-acd=0; gpu\_ifpc\_host \(470 checks\), gpu\_llcc\_host, and gpu\_dcvs\_policy\_host PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuIfpc.h)
  Command: <code>python3 scripts/check-gpu-power-host.py &amp;&amp; python3 scripts/check-gpu-dcvs-policy-host.py</code>. Revision: `732eb51fb83c06f7d7dc0fc62fba09fc4193f0e1`.
- `host`: [Added SM8550 DTS-aligned 1 C hysteresis on intermediate GPU warm thermal ramp \(warm\_cap in ShengGpuDcvsState\) and 2 s thermal snapshot freshness check in GpuPowerProbe.cpp before updating gpuMc \(holds active cooldown when stale\); gpu\_dcvs\_policy\_host ASan/UBSan PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuDcvsPolicy.h)
  Command: <code>clang++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined package/tests/gpu_dcvs_policy_host.cpp</code>. Revision: `4c623073f91a583af0cbcab39436e44ec866019c`.
- `host`: [Removed undeclared native\_gpu\_acd\[0\] references in gpuRestart\(\) \(lines 2212 and 2259\), leaving gVoteInputs.enable\_acd as the single ACD flag source; fixes macOS 27.3 kernel compile break.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuPowerProbe.cpp)
  Command: <code>CI run 50521553106 archive-18 error log check + grep native_gpu_acd</code>. Revision: `25d4ab9dd3f0b0fdfec50db29fd217cc79ddfe55`.
- `host`: [Moved ShengA740IfpcRegs \(232 B\) and ShengA740PwrupRegs \(64 B\) to \_\_DATA\_CONST,\_\_const under \_\_APPLE\_\_ to free \_\_PRELINK\_TEXT; register lists unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuIfpc.h)
  Command: <code>cc -std=c11 -Os -Wall -Wextra -Werror (size -m section check)</code>. Revision: `c7c1b95a8a8c89eeb1a5c23669fc74f7944ee829`.
- `host`: [Changed gpu-dcvs-min default from 3 \(348 MHz\) to 1 \(220 MHz\) to match the mainline SM8550 GPU OPP floor while keeping sheng\_bright\_save default 0; all gpu\_dcvs\_policy\_host scenarios PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuPowerProbe.cpp)
  Command: <code>python3 scripts/check-gpu-dcvs-policy-host.py</code>. Revision: `2407e9e0bd9a35406cc36f6d4cc71a01f91fbded`.
- `host`: [Restored mainline simple\_ondemand thresholds \(85% top, 1.1x need\_mhz, no 25% +2 jump, 4+hold step-down, 80 ms idle, active-min=1, boost-ms=0, hid-boost=0\) while keeping desktop display\_wake, 220 MHz floor, and 90-95 C + 1 C thermal hysteresis; all host tests PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuDcvsPolicy.h)
  Command: <code>python3 scripts/check-gpu-dcvs-policy-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `b8c1396383bb40137a742ad811440babead85dcd`.
- `host`: [The GPU power host tests pass. On sheng \(12 GiB, macOS 27.3 26C5035r\) the same change ran in a local image; this branch itself has not been built into an image. There, system\_profiler SPDisplaysDataType lists Adreno 740 with 6 cores, and the desktop ran 38110 compressed-scanout frames without a decoder error.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuPowerProbe.cpp)
  Command: <code>python3 scripts/check-gpu-power-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `58f8ebb380fc71c1c2833c94a9a616ba10edb5e5`.
- `host`: [Refcounted IFPC OOB hooks with Dekker raw-reader drain, live-GX readiness verification before granting OOB window, late GPU\_SET ACK timeout reconciliation, and SFINAE/weak compatibility across 6-field and 9-field Adreno740 headers pass host tests \(5 GMU, 16 gated-sequence, gpu\_llcc\_host, 470 gpu\_ifpc\_host checks, and extracted production board OOB tests\). Not run on hardware from this branch.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuPowerProbe.cpp)
  Command: <code>python3 scripts/check-gpu-power-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `e734d6671c2158ed9ca7f818e2cb4431641e7264`.
- `host`: [GpuPowerProbe exports native\_gpu\_ceiling\_level for ShengTelemetry; thermal-level host check passes with the ceiling stub. No GPU performance test was rerun in v1.2.0.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuPowerProbe.cpp)
  Command: <code>python3 scripts/check-thermal-level-host.py</code>. Revision: `fb1f16298b656532900c99cb6665e743ceb265d4`.
- `source`: [Targeted GPU gesture pre-boost from issue \#421 analysis: sheng\_gpu\_note\_gesture records a 220 ms deadline \(boot arg gpu-dcvs-gesture-ms, 0 disables\) and wakes the DCVS wait; the existing touch-active branch forces the top allowed OPP while allow\_boost is true, so Low Power, panel-off and thermal gates still win. native\_gpu\_gesture counts notifications and boost windows. Host GPU power tests pass \(470 IFPC checks plus DCVS wiring\). Hardware smoothness acceptance pending. No frequency table, thermal curve or OPP vote ABI change.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuPowerProbe.cpp)

## bluetooth {#bluetooth}

`device-verified`

Components: `QcaBluetooth`.

### Hardware and dependencies {#bluetooth-inputs}

- WCN7850 firmware and NVM pinned by firmware/bluetooth/manifest.json.
- Linux reference https://github.com/ianchb/sm8550-mainline at 1fb56e66091e71160d7c7f8e13b065d5b6ab8b8c and https://github.com/ianchb/debian-sheng.
- Original iPadOS 27 build 24A446 bluetoothd and BlueTool for native ABI adaptation.

### Configuration {#bluetooth-configuration}

- UART14 is QUP2 SE6 at 0x898000, GIC INTID 493, wrapper 0x8c0000 and apps-SMMU stream 0x423; CTS/RTS/TX/RX use GPIO 76/77/78/79 and BT\_EN uses GPIO 81.
- The board's 3.2 Mbaud operating rate uses a 51.2 MHz serial source and 16x oversampling.
- package/BluetoothFirmware.h and stage-bluetooth-firmware.py share firmware/qca under the Data addon.
- bluetooth=1 starts the bound UART14 worker after Data addon installation; log-bluetooth=1 enables initialization messages. The drivers/QcaBluetooth submodule or an explicit --local-module checkout supplies kernel and runtime sources.

### Procedure {#bluetooth-procedure}

- Stage firmware with scripts/stage-bluetooth-firmware.py OUTPUT --source FIRMWARE\_QCA\_DIRECTORY.
- Run scripts/check-wcn-power.py and scripts/check-bluetooth-board.py ASSEMBLED\_TREE after changing shared power.
- Build the protocol, GENI DMA and Skywalk sources with the selected arm64e kernel command, then package BlueTool and the native controller adapter.
- Boot the integrated image with log-bluetooth=1, then check pairing, reconnection, audio, sleep and recovery.

### Development findings {#bluetooth-findings}

- The macOS profile explicitly selects QcaBluetooth so the kernel component and runtime use the same pinned source checkout.
- log-bluetooth=3 captures bounded discovery HCI frames at UART acceptance and controller receive, including Inquiry Complete and full result payloads. BootLog reserves 16 KiB per slot, advances the trace cursor only after successful storage sync, and snapshots the newest sixteen records at panic. Physical discovery remains unverified.
- The Bluetooth RX wake pin shares TLMM summary interrupt 240 with touch and keyboard and its raw status latches while the wake is disarmed; a wake acknowledgement queued behind a stopped UART clock made the worker spin, fixed in QcaBluetooth. Not yet run on hardware.
- On macOS 27.3 the image carries the Bluetooth runtime: the serial device front end \(/dev/cu.BLTH\), the daemon patched by the 26C5035r adapter and BlueTool in the addon's sbin \(shown over /usr/sbin\), the capability library in the addon's lib \(shown over /usr/lib\), the firmware, and bluetooth=1. On the tablet the controller comes up, the system's job starts the patched daemon, it loads the library and opens the serial device; its initialization then failed on a Broadcom version command \(the daemon's default chipset\) and it restarted every ten seconds. The adapter now makes the third-party chipset the default; that has not run yet, so the Settings page and pairing are not confirmed.
- On iPadOS 27.0.1 \(24A446\) the device pairs AirPods Pro, reconnects after reboot without pairing again, toggles power, plays A2DP at normal volume and quality, and shows noise control and battery. Music over Bluetooth during 2.4 and 5 GHz speed tests stays normal.
- WcnPower records independent WLAN and Bluetooth ownership of the six shared supplies; the last owner releases them. Bluetooth-only startup omits the PCIe NoC vote. Wi-Fi startup uses this ownership interface.
- The firmware VFS reader waits for Data addon installation, accepts controller firmware names, bounds file size and rejects short reads.
- The protocol core uses the byte-identical Linux btqca.c initialization through namespaced host services. H4 backpressure retains input, and IBS control bytes enter only between TX packets.
- The GENI engine provides bounded DMA buffers, deferred IRQ work, wire drain checks, quiesce/resume and error reporting. UART.SK and BlueTool sources compile for the 27 target.
- BluetoothProbe binds UART14 clocks, 32 KiB of DMA buffers through the firmware-managed bypass bank, IRQ 493 and GPIO79 wake. The 64-bit physical DMA addresses use the same shared mapping planner as touch and audio; Bluetooth uses no private page tables. Shared configuration locks preserve touch and audio resources; GIC routes dispatch directly to registered handlers. Hardware faults abort command waiters immediately.
- The version-locked 27 adapter selects type zero, clears vendor hooks, preserves generic callbacks and skips the empty H4 pre-stop hook. Real HCI reports supply eleven capabilities, including coded and 2M PHY; an asynchronous 0x203b query supplies up to six native advertising sets. Model, cache, lower flags and broadcaster mode agree.
- The board publishes a bluetooth IOService before userland starts, with H4 encoding, 3.2 Mbaud and a private stable MAC. Public addresses use network order and convert to Linux bdaddr\_t at initialization. The runtime signs three arm64e binaries, preserves bluetoothd entitlements and uses read-only system-path overlays; BlueTool runs as root with transactions enabled.
- The kernel archive and runtime builder accept the same resolved QcaBluetooth checkout. UART clock-restore failures end the transport, preserve the hardware error and stop command waits and wake retries. The board startup entry uses C linkage to match the late platform probe. The archive record hashes the Bluetooth board, core, shim and SoC inputs before kernel linkage.
- Controller shutdown and faults clear the UART.SK queues, wake both rings and return the controller error from sync callbacks before data movement. In-flight notifications retain both rings until disconnect can release them.
- BlueTool starts the controller by reading kern.qbt\_power\_on because its sandbox denies sysctl writes; connecting to UART.SK also starts a stopped controller. Closing state belongs to the nexus that owns the session, so a channel torn down after its control socket closed cannot block the next connection.
- Extended scanning uses 0x2041 and 0x2042, because the controller rejects legacy scan commands once extended advertising commands have been used. Apple's scan extension stays off because it has no type zero backend.
- A random address \(0x2005\) is queued before a scan can be enabled, and starting an advertising set always sends its address \(0x2035\). When no resolvable address can be generated, the refresh uses a non-resolvable address and completes, so the daemon does not restart on the busy flag.
- Pairing keys need the keychain, which needs AppleKeyStoreState software key wrapping. The board returns /chosen/unique-chip-id through native\_aks\_device\_id.
- The macOS integration selects QcaBluetooth effe4ec5c57cd400a5f818b21c9903fef237edbc with the merged runtime and signed launchd configuration.
- drivers/QcaBluetooth is pinned to a47409377c4f \(QcaBluetooth PR \#6\), aligning the macOS Type 0 LE event mask with standard BLE 4.1-5.1 capabilities while retaining 2M PHY.
- BCM requests retain the shared apps-SMMU lock across a delayed completion; only the governor thread reclaims ownership. Confirmed completion publishes the saved target tier/votes and increments sends before releasing ownership. The governor reconciles the confirmed tier before choosing a new target. Host regressions cover blocked competing ownership, incomplete commands, late completion and tier-zero release. A permanently stalled request keeps shared clients blocked; device recovery qualification remains outstanding.
- Synced QcaBluetooth submodule with 2.4 GHz Wi-Fi/AWDL LE scan coexistence and added BluetoothProbe.cpp sleep/wake UART14 quiesce.
- Extended check-bluetooth-runtime.py addon allowlist for default-on lib/, bin/, and daemons/org.unixnu.anisetted.\* entries.
- Bluetooth releases the shared WCN rail votes across platform sleep and restores them at wake; check-wcn-power passes.

### Completion criteria {#bluetooth-completion}

- The integrated kernel and payload boot with independent Bluetooth power and live UART DMA/IRQ.
- The native stack scans, pairs, reconnects, stores keys, supports BLE and plays Bluetooth audio.
- Idle power, audio continuity, recovery and Wi-Fi coexistence have device measurements tied to the image revision.

### Current limits {#bluetooth-limits}

- Calls and microphone \(HFP/SCO\), sleep and wake, idle power and recovery are not tested.
- The kern.qbt\_\* sysctl names compile but have not run on the device; the device results use the earlier names. A build that resolves the driver from the submodule has not been run.
- Features that need Apple vendor commands are unavailable. Non-connectable advertising uses a non-resolvable address because the secondary IRK is zero.

### Next action {#bluetooth-next_action}

- Boot an image built from the submodule to confirm the kern.qbt\_\* sysctls, then test calls and microphone, sleep and wake, idle power and recovery.

### Evidence {#bluetooth-evidence}

- `source`: [With a profile-capable QcaBluetooth and touch-pen enabled, register the Focus Pen profile after each successful controller boot. Earlier registrations are cleared during startup.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BluetoothProbe.cpp)
- `source`: [Scratch pin 5e4d141 combines PR \#13 and \#14 on 2e10ce0; QBT\_STYLUS\_ADV\_API and QBT\_LE\_CONN\_PARAM\_API are present. The 15 ms floor stays API-default-off and BluetoothProbe sets it only for touch-pen 1..6, so touch-pen=0 leaves other BLE peripherals unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-touch-stylus-deps-host.py)
- `host`: [Production ownership code passes ASan/UBSan for both startup orders, idempotent votes, independent release, Bluetooth-only PCIe exclusion and failed transitions. The power operations are simulated.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-wcn-power.py)
  Command: <code>python3 scripts/check-wcn-power.py</code>. Revision: `bea420e4520654670b95549fb4d3ecb6511ae8e1`.
- `host`: [WifiProbe, BluetoothProbe, ArmCpu, touch, audio and boot-log sources compile using the selected iPadOS 27 arm64e kernel commands. The Bluetooth builder compiles eight protocol and SM8550 objects.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-bluetooth-board.py)
  Command: <code>python3 scripts/check-bluetooth-board.py ASSEMBLED_TREE --extra-source ../UniXNU/drivers/ArmCpu/ArmCpu.cpp --extra-source package/TouchProbe.cpp --extra-source package/AudioProbe.cpp --extra-source package/BootLog.c</code>. Revision: `d846103b491c082ebf3f7928e5d8de12f7f1c343`.
- `source`: [Data firmware prefix shared by the VFS reader and staging tool; firmware/bluetooth/manifest.json pins both WCN7850 firmware inputs.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BluetoothFirmware.h)
- `host`: [ASan/UBSan register models pass exact rate ratios, DFS handoff, native DMA page translation, ASID conflicts, bounded timeouts and preserved storage/touch routes.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-bluetooth-platform.py)
  Command: <code>python3 scripts/check-bluetooth-platform.py</code>. Revision: `d846103b491c082ebf3f7928e5d8de12f7f1c343`.
- `host`: [Production GIC/GCC code passes ASan/UBSan for shared level IRQs, edge/exclusive checks, direct dispatch, masking, concurrent registration and shared clock lifetime.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-bluetooth-shared.py)
  Command: <code>python3 scripts/check-bluetooth-shared.py</code>. Revision: `d846103b491c082ebf3f7928e5d8de12f7f1c343`.
- `host`: [The QcaBluetooth native adapter passes 144 AArch64 instruction cases at two ASLR slides and 58 ASan/UBSan HCI/policy cases. The arm64e library builds and passes signature verification. PAC operations are modeled without device keys; runtime installation and device checks are pending.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados27-bluetooth-native.md)
  Command: <code>cd drivers/QcaBluetooth &amp;&amp; out/native-venv/bin/python tools/test-native.py ORIGINAL_BLUETOOTHD &amp;&amp; python3 tools/test-type0.py ORIGINAL_BLUETOOTHD</code>. Revision: `97f48bf20bd47f233681668d50e5f5638e72384b`.
- `host`: [The combined runtime verifies 45 files, three signed arm64e Bluetooth binaries, 716 launchd jobs, preserved native entitlements, 12 unchanged input trust modules and the original Data seed. Host libxpc accepts the cache. Bluetooth UART properties encode as little-endian values; platform sources and the executable/library mount patch compile for the target. Protocol simulation covers the Linux address conversion. Device execution and a complete image rebuild are pending.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados27-bluetooth-native.md)
  Command: <code>python3 scripts/check-bluetooth-runtime.py --runtime RUNTIME --os-root ORIGINAL_OS --seed-record ORIGINAL_RUNTIME_INPUTS</code>. Revision: `1258c87da0cdbb0a25f59b030cd48997c2793548`.
- `host`: [The complete kernel and fileset link; the 176 MiB FAT payload and temporary boot image build. Actual payload extraction verifies nine Bluetooth exports, six packed files, runtime/trust hashes, H4/3.2 Mbaud ADT, preserved Data seed and no automatic reset. Device operation is pending.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados27-bluetooth-native.md)
  Command: <code>python3 drivers/QcaBluetooth/out/recovery-image/resume.py; python3 drivers/QcaBluetooth/out/recovery-image/verify-payload.py</code>. Revision: `b2c0146caafe7d23d57479ed401c7f4790e6c154`.
- `device`: [Device log untagged-55f92f8343 records successful cache and Bluetooth overlays, an AMFI cache-hash query, PID 1 No service cache and Bluetooth DMA allocation ENOSPC before UART startup. The log writer reports zero write errors; device Bluetooth operation is not verified.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados27-bluetooth-startup.md)
  Command: <code>fastboot boot UniXNU/out/sheng/inputs/sheng-linux-log.img; python3 UniXNU-sheng/scripts/read-sheng-log.py --wait 50 --out CAPTURE</code>. Revision: `8f2af527c7204b07535b9e015a53c05d8029c0ee`.
- `device`: [AirPods Pro pair, reconnect after reboot and play A2DP at normal volume and quality; noise control and battery work; one bluetoothd process for the whole run with no panic and no UART errors. The images predate the kern.qbt\_\* rename and the board and driver were local checkouts.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/read-sheng-log.py)
  Command: <code>fastboot boot boot.img (bluetooth=1 log-bluetooth=2); pair and play AirPods Pro; python3 scripts/read-sheng-log.py --wait 240</code>. Revision: `cc895db196751e155831d58e23a6e33984360367`.
- `host`: [The HCI recorder, QcaBluetooth runtime and GENI model checks pass ASan/UBSan, including full packets, retry cursors, overwrite accounting, fragmented writes and bounded callbacks. The selected kernel sources compile for macOS arm64e.](https://github.com/UniXNU/UniXNU-sheng/pull/104)
  Command: <code>clang -std=c11 -Wall -Wextra -Werror -fsanitize=address,undefined package/tests/bluetooth_hci_trace.c; python3 tools/test-runtime.py; python3 tools/test-geni.py</code>. Revision: `6866eae8f573e2be6db12b94d326ddb14646d8ec`.
- `host`: [Bumped drivers/QcaBluetooth to 2e10ce0cb3282d24ba511dc3ac11b9d108ec2073 \(UniXNU/QcaBluetooth\#10\) and forwarded --pagesize \(default UNIXNU\_PAGE\_SIZE, fallback 16384\) to build-userland.py for 16 KiB macOS AirDrop/Bluetooth codesigning. Python AST and --help checks PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-bluetooth-userspace.py)
  Command: <code>python3 scripts/build-bluetooth-userspace.py --help; QcaBluetooth#10 tools/build-*.py --help</code>. Revision: `80f5551caab4f028bbdd38b1ee5640125166fe2b`.
- `source`: [BluetoothProbe.cpp and check-wcn-power.py carry the earlier sleep-branch changes and are unchanged in v1.2.0. No Bluetooth host check was rerun for this build.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BluetoothProbe.cpp)

## usb {#usb}

`device-verified`

Components: `QcomDwc3`.

### Hardware and dependencies {#usb-inputs}

- AppleUSBXDCI, AppleUSBXHCI, IOUSBDeviceFamily, IOUSBHostFamily and AppleUSBDeviceMux from the 24A446 kernelcache.
- Linux reference https://github.com/ianchb/sm8550-mainline for the SoC sequences and sm8550-xiaomi-sheng.dts for the board.

### Configuration {#usb-configuration}

- drivers/QcomDwc3 is a submodule of https://github.com/xuliji/QcomDwc3.git, pinned to the combined sheng-usb-audio commit 0b967d8 \(PR \#9 repeater sleep hooks with PR \#10 xHCI IR2 isochronous filter\).
- usb=1 runs the driver; 2 adds register sampling; 3 also takes the controller off the bus and back once.
- usb-host=&lt;s&gt; forces host mode after a delay; usb-back=&lt;s&gt; then returns to the cable's role.
- aks-sls=3 reports no passcode.
- board.toml adds the USB device and host stacks to the prelink roots for iPadOS 27 and leaves out AppleOnboardSerial and AppleSMC.
- chip\_id 0x8142 comes from board.toml; board-id 0xc and security-domain 1 come from the OS profile.
- The provider's configuration-string is standardMuxOnly.

### Procedure {#usb-procedure}

- Generate the class layouts again after the kernelcache changes.
- Boot and connect to a Mac: the device lists as 05ac:12ab and lockdownd answers QueryType.
- Unlock the tablet and tap Trust: the Mac reports the device as paired and starts a lockdown session.

### Development findings {#usb-findings}

- LegacyDisplayProbe.cpp defers /arm-io/dispext0 gIODTPlane publication until ShengExternalDisplay registers on DP hotplug; USB controller and Alt-Mode transport stacks are unchanged.
- The macOS desktop transport builds BootShim, board firmware and DarwinBoot from the selected uefi-sheng checkout.
- QcomDwc3 exposes a UCSI data-host request and connector generation. Connection changes invalidate authentication; USB power-role control stays with the DSP.
- Keyboard attachment writes share the battery manager request queue; UCSI owner 32779 remains routed separately on the same GLINK channel. QcomDwc3 receives USB online only from a valid reading. The macOS archive source fingerprint includes KeyboardService.h.
- build-gop-legacy-display-27.py builds the video objects after the USB controller's and adds them to the same archive; the USB bindings are unchanged.
- board.toml documents the adoption of the low DRAM bank, on by default; nothing of the USB controller depends on it.
- The USB controller's buffers come from the VM, which on macOS 27.3 includes the adopted low DRAM bank; no USB memory sits at a fixed address there.
- The \[usb ...\] board rows come from package/UsbProbe.cpp; package/BootLog.c, which prints them, belongs to the diagnostics area.
- With log-power=1 the boot log has a \[pmic rtc\] row: the PMK8550 real-time clock's control register and seconds counter, read only. The counter runs but is not wall time, and the system has no real-time clock service yet; the calendar starts one day before the kernel build date until the network time arrives.
- The macOS 27.3 override of board.toml keeps the Bluetooth runtime tool with target macos27 and adds bluetooth=1 to the kernel arguments \(864 bytes\); the iPadOS settings are unchanged.
- ucsi-delay=&lt;seconds&gt; in ShengBattery.cpp holds the first UCSI command \(PPM\_RESET\) back after the channel comes up; it is a diagnosis of the missing USB input under this kernel and defaults to no delay.
- The \[kernel cpu\] rows that boot-ui-trace=1 adds to the boot log in BootLog.c do not change the \[usb\] rows or the USB stacks.
- keyboard=1 in board.toml and the keyboard cover in LegacyDisplayProbe.cpp, BootLog.c and the iPadOS 27 board build start after the USB probe and do not change the USB stacks.
- The boot log's \[usb\] rows travel in the text slot, which UFS log version 5 writes only up to its last used block.
- payload.runtime.appsync and appsync=1 in board.toml do not change the USB stacks; unsigned apps install over USB through installation\_proxy and the AppSync installation hook.
- AppleUSBXDCI programs the DWC3 itself; a subclass supplies the register window at base + 0xc000, one interrupter, power and PHYs. AppleUSBXDCI has no personality, so it needs an explicit kext load before the subclass registers.
- The driver does no cache maintenance. Stream 0x40 needs a stage 1 identity context with write-back inner shareable blocks; through the shared bypass bank the CPU reads stale event words.
- The eUSB2 reference is 38.4 MHz \(xo\_board 76.8 MHz, RPMH\_CXO\_CLK divides by 2\). With the 19.2 MHz table chirp passes and high-speed data fails.
- Slot 179 of the class keeps the family's configuration list when true, which leaves bNumConfigurations 0; it must stay false without an IOPort transport object.
- lockdownd starts on the IOResources property AppleUSBCableType=USBHost, one of its launch events; configd's USBDeviceConfiguration plug-in then sets the description and the family goes on the bus.
- UCSI reports the cable partner and selects the role. Until it answers, the charger's online value stands in for a host.
- In host mode the family's desired power is 0 once ports are idle, so the xHCI subclass answers on. The device stack answers 0 while the host role owns the core.
- A Mac looks up chip-id, board-id and security-domain in MobileDevice's device map. A pair that is missing makes it ask for a software update.
- SpringBoard accepts a CFUserNotification from a process on the system partition: it compares statfs f\_fsid of the executable with /System. The SystemOS union layer has its own number, so native-union-statfs-fsid reports the root volume's number for that layer.
- lockdownd completes Trust directly only in lock state 3. Any other state asks for a passcode.
- The BootLog.c DIO row does not change the USB stacks.
- The platform-sleep XNU patch preserves SIGPdisabled while a CPU is taken down.
- build-gop-legacy-display-27.py records the macOS SoftwareAES sources in its archive fingerprint; the USB objects and bindings are unchanged.
- scripts/build-gop-legacy-display-27.py includes ShengBattery.cpp and ShengBattmgr.c in its archive source\_sha256 fingerprint.
- Preserved usb=1 in board.toml and existing display/USB build wiring in scripts/build-gop-legacy-display-27.py while trimming kernel-builtin args from cmdline.
- R16 board.toml and xnu-12377 series updates verified on sheng with USB-CDC debug and HID unaffected \(0 regressions\).
- The shared board builder hashes CpuFreqSnapshot.h with board inputs; this dependency update does not change USB controller behavior.
- Updated patches/xnu-12377/sheng-edge-prime-cpu.patch touches only scheduler files \(processor.c, sched\_clutch.c, sched\_prim.c\) and does not change USB stacks.
- scripts/build-gop-legacy-display-27.py compiles WifiAwdl.cpp and hashes WifiAwdl\*.h and WifiLogExport.h into the macOS archive fingerprint; USB stacks are unchanged.
- Synced QcomDwc3 submodule pin, completed board.toml \[components\].include wiring, and aligned USB/display build-gop-legacy-display-27.py integration.
- Verified board.toml USB and runtime sections stay intact with apple\_auth\_compat enabled by default on iPadOS 27.
- Refreshed xnu-12377 kern\_exec.c patch context with no changes to USB stacks or drivers.
- Fixed -Wunused-lambda-capture in AudioProbe.cpp for 16 KiB constexpr PAGE\_SIZE; USB stacks are unchanged.
- Added UNIXNU\_ALLOW\_MISSING\_FIRMWARE=1 keyboard firmware fallback in build-gop-legacy-display-27.py; USB stacks are unchanged.
- scripts/build-gop-legacy-display-27.py compiles WifiAwdl.cpp unconditionally alongside board objects; USB stacks are unchanged.
- LegacyDisplayProbe.cpp guards macOS-only Ethernet/SoftwareAES/DevAuth probe hooks under XNU\_TARGET\_OS\_OSX; USB stacks are unchanged.
- scripts/build-gop-legacy-display-27.py compiles board objects with -Os for prelink \_\_TEXT\_EXEC headroom; USB stacks are unchanged.
- board.toml selects Android boot header v4, aks-data-identity=2, and drops pen boot arguments; removed pen references from ShengBattery.cpp and build-gop-legacy-display-27.py.
- board.toml adds dpu-ubwc=2 and log-display=1 on feat/ubwc-scanout-4; USB stacks are unchanged.
- .gitmodules adds drivers/QcomCamera \(gated by cam=1\); scripts/build-gop-legacy-display-27.py and LegacyDisplayProbe.cpp hook sheng\_camera\_probe\(\) after sheng\_video\_probe\(\); USB stacks are unchanged.
- Updated QcomCamera to 9b42272 \(aligned sensor reset delays, link frequencies, and default exposure/gain\) and wired pure-kernel Virtual UVC 1.1 \(build-sheng-uvc.py, usb-uvc-26C5035r.json, ShengVirtualUvc.cpp, default-on macOS CameraProbe.cpp, cameracaptured re-enabled on macOS in BootWatchdogPolicy.c, policy host tests updated\); existing subsystems are unchanged.
- board.toml comment documents default-on 4-layer DPU 9.0 scanout with DP-safe SMMU slot isolation \(0x0f0f\); USB/DP configuration unchanged.
- Deferred IOMobileFramebufferLegacy original-bindings.S emission in scripts/build-gop-legacy-display-27.py for ShengExternalDisplay inherited slots; USB stacks are unchanged.
- Added weak GopFramebuffer backlight hook stubs in scripts/build-gop-legacy-display-27.py for static arm64e kernel links; USB stacks are unchanged.
- Switched GopFramebuffer backlight hook stubs in scripts/build-gop-legacy-display-27.py to strong symbols for XnuPrelink compatibility; USB stacks are unchanged.
- Changed macOS 27.3 default aks-data-identity from 2 to 1 in board.toml \(aks-data-identity=2 moved to install confirm\_args\); USB and DP boot arguments and wiring are unchanged.
- Fixed \[payload.install\] confirm\_args string formatting in board.toml to match confirm\_titles length; USB arguments are unchanged.
- Updated planar IOSurface fallback stub gating in scripts/build-gop-legacy-display-27.py for single-layer macOS links; USB objects are unchanged.
- Added drivers/NativeTouchID submodule entry to .gitmodules; USB submodules and objects are unchanged.
- QcomDwc3 repeater rail suspend/resume hooks are called from WifiProbe across platform sleep, and UsbProbe routes its power votes through QcomPMGR.
- scripts/build-gop-legacy-display-27.py adds ALS HIDEvent color header declarations and bridge bindings only; USB generated headers and bindings are unchanged.
- scripts/usb-xhci-26C5035r.json names AppleUSBXHCI::isochronousFilterInterrupt at slot 390 \(bool\(IOFilterInterruptEventSource \*\), PAC 0x6a76, target 0xfffffe000b45fd30\). scripts/usb\_xhci\_abi\_check.py emits QCOM\_DWC3\_HAS\_XHCI\_ISO\_FILTER and enforces fail-closed 26C5035r fixture pins, vtable PAC/addend, bindings, and executable \_\_TEXT call verification \(zero-addend BL/B or register/stack-tracked arm64e -mkernel \_\_ZTV12AppleUSBXHCI+0xc40 super-calls, with an explicit SHA-256 exemption only for reviewed pre-bump QcomDwc3.cpp revisions\); board.toml prelinks IOAudioFamily and AppleUSBAudio.
- scripts/build-gop-legacy-display-27.py adds the small ShengButtons late class and its ShengButtons.cpp/ShengButtonCombo.h macOS inputs for the screenshot chord; the USB and xHCI stacks and their bindings are unchanged.

### Completion criteria {#usb-completion}

- A Mac enumerates the device, usbmuxd lists it and lockdownd answers, at 10 Gbps on a USB 3 cable and 480 Mbps on a USB 2 cable.
- A physical reconnect re-enumerates.
- Trust appears on the panel, the Mac pairs and starts a session, and lockdownd starts installation\_proxy, afc, atc and diagnostics\_relay.

### Current limits {#usb-limits}

- Sustained transfers and app installation have not run.
- One cable orientation has run on USB 3.
- Host mode runs Apple's xHCI stack and completes commands; enumerating a peripheral is not verified.
- MobileDeviceMinimumVersion has no answer; a Mac treats that as no update needed.
- fairplayd.A2 and adid stay disabled: with both enabled, SpringBoard does not finish starting.

### Next action {#usb-next_action}

- Run a sustained transfer and an app installation.
- Test the reverse cable orientation on USB 3.
- Verify peripheral enumeration in host mode.

### Evidence {#usb-evidence}

- `source`: [The pen observer reads the two existing pen address fields. It sends no USB or charger commands.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengBattery.cpp)
- `source`: [During an attached tick without a valid pack temperature the USB thermistor can request a lower charge current without changing the ADSP thermal level. Hardware behavior during sensor loss remains unverified.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengChargeThermal.h)
- `source`: [Pinned drivers/QcomDwc3 to 61dec8a73bf578217fca406339cb4948a5466fa8: defers xHCI port/hub power management and U3 suspend handling to the hardware power tree in ArmDTPlatform \(armdt\_platform\_pm\_tree\) while keeping Linux ucsi.c and ps5169.c alignment intact.](https://github.com/UniXNU/QcomDwc3/commit/61dec8a73bf578217fca406339cb4948a5466fa8)
- `source`: [Pinned drivers/QcomDwc3 to 9ebf88ef637db8bdc2a93d60ae3eabbf83869ce8 \(merged to QcomDwc3 main\): combines xHCI host enumeration, secondary interrupter polling and qcom\_dwc3\_format\_diag with UCSI CCI\_BUSY recovery, expands gXhciRegs MMIO mapping to 0x8000, and guards GUSB3PIPECTL resets/quirks while 4-lane DP Alt-Mode owns the QMP combo PHY.](https://github.com/UniXNU/QcomDwc3/commit/9ebf88ef637db8bdc2a93d60ae3eabbf83869ce8)
- `source`: [The macOS 27.3 AppleUSBXHCI layout names isochronousFilterInterrupt, isochronousInterrupt, ioInterrupt, ringDoorbell and the 32-bit register accessors \(slots 390, 391, 393, 398, 418, 420\). The names were added after the file was generated; add them again when it is regenerated. scripts/usb\_xhci\_abi\_check.py defines QCOM\_DWC3\_HAS\_XHCI\_INTR\_HOOKS and QCOM\_DWC3\_HAS\_XHCI\_ISO\_FILTER, enforces fail-closed 26C5035r slot 390 / PAC 0x6a76 / target 0xfffffe000b45fd30 / instance\_size 0xf88 / collection SHA / \_\_TEXT call checks \(zero-addend BL/B or tracked arm64e -mkernel \_\_ZTV12AppleUSBXHCI+0xc40 super-calls, with an explicit SHA-256 exemption only for reviewed pre-bump QcomDwc3.cpp revisions\), and leaves older layouts without those methods unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/usb-xhci-26C5035r.json)
- `host`: [The pinned driver 7c13943a757cd5e0234b51e13b159c858de6b57b and the host-mode driver both compile with -Werror. This revision has not run on hardware.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>Compile QcomDwc3.cpp as arm64e with the macOS kernel flags against the generated OriginalUsbXhciABI.h</code>. Revision: `34d454f1d52e022dfb23951dfd33bae2123e306d`.
- `source`: [The 2 ms period uses the existing ADSP buffer. USB and shared SMMU setup are unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/AudioProbe.cpp)
- `device`: [05ac:12ab at Device Speed 4 with a USB 3 cable; Trust accepted on the panel; a Mac reported Device Paired, then AMDeviceValidatePairing and AMDeviceStartSession succeeded.](https://github.com/UniXNU/QcomDwc3/blob/e4efe95c903a737e0f5955e5b50a8fb4d2a7d718/README.md)
  Command: <code>fastboot boot boot.img</code>. Revision: `1edc1ca7fc87defa8b2231254667ad4085320706`.
- `host`: [The source-built kernel includes the QcomDwc3 connector-generation and data-role APIs.](https://github.com/rponeawa/UniXNU-sheng/blob/d4f97b86b7bcf239f03ab9fe34bfb1f295901400/reports/sheng-macos27-source-lab.json)
  Command: <code>prepare-sheng-gpu-lab.py --preserve-data</code>. Revision: `d4f97b86b7bcf239f03ab9fe34bfb1f295901400`.
- `host`: [The macOS USB build matches 299 original bindings for QcomDwc3Xdci and QcomDwc3Xhci. The source-built guarded firmware completes with LLVM and LLD 22.1.8.](https://github.com/UniXNU/UniXNU-sheng/commit/9890389dd7c7a1ec0f7dcdab62cb979fd2bb0cbe)
  Command: <code>scripts/package.sh --os macos-27</code>. Revision: `9890389dd7c7a1ec0f7dcdab62cb979fd2bb0cbe`.
- `source`: [Pinned QcomDwc3 to the combined sheng-usb-audio merge commit 0b967d8: parents 8c427270 \(PR \#9 repeater sleep hooks\) and ff579a30 \(PR \#10 xHCI IR2 isochronousFilterInterrupt and QcomDwc3XhciHelpers.h\). Host tests xhci\_iso\_dispatch\_host \(9 suites\), usb\_host\_guard\_host and ucsi\_host PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/.gitmodules)
- `host`: [The macOS display archive passed its 299 original USB binding audit alongside the cover changes.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-cover-input.md)
  Command: <code>macOS cover host checks and guarded v0 desktop capture</code>. Revision: `ac40d6811c15f775371db7d0aa1fccb3f099b8e6`.
- `host`: [The display initialization archive includes the sleep probe. The production USB binding audit retained 299 original bindings and matching xDCI/xHCI vtable diversities; full kernel prelink passed.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-sleep-wake.md)
  Command: <code>configured macOS kernel build, production ABI audits and existing diagnostic host checks</code>. Revision: `5d8fedb97a1834db292fdc8f2b09b95c2c9fdb2e`.
- `host`: [Driver and board host checks passed with ASan/UBSan, including scan channels, sleep-aware ages, current scan-result timestamps and association events. The exported ABI check preserves all 24 functions. The complete macOS kernel built and prelinked successfully.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-wifi-wake.md)
  Command: <code>Existing driver lifecycle, cfg80211, supplicant, board scan, association and sleep checks</code>. Revision: `c8f9e6b939c84aa6517aca8f740435fe3d98d846`.
- `host`: [Registered ShengDisplayStandby, ShengPanelPower, ShengDscPps, ShengPowerPolicy, ShengPowerBus, and ShengLed in build-gop-legacy-display-27.py and kept USB/board build wiring intact; all affected host checks PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>python3 scripts/check-display-standby-host.py &amp;&amp; python3 scripts/check-panel-power-host.py</code>. Revision: `527386d4e41960a54f6b83bfdd274ce840441e04`.
- `host`: [Removed ca-free-wakeup=1 from macos-27.3-26C5035r kernel\_args; USB boot arguments and wiring remain unchanged \(875 bytes total\).](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 tomllib check on board.toml</code>. Revision: `80f5551caab4f028bbdd38b1ee5640125166fe2b`.
- `host`: [Added temporary workaround scoped strictly to dyld offset 0x120000 in parse\_machfile\(\); USB paths unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/patches/xnu-12377/sheng-tmp-dyld-initial-page-workaround.patch)
  Command: <code>git apply --check and patch --dry-run against xnu-12377.121.6 bsd/kern/mach_loader.c</code>. Revision: `5c0e2a72092df81cdc02ebf69f6d40a1204c8bd1`.
- `host`: [Wired IOMobileFramebufferLegacy::protectionBits\(\) ABI/JSON \(slot 367 macOS 26C5035r, slot 263 iPadOS 24A446, NATIVE\_LEGACY\_PROTECTION\_BITS=1\) and weak\_import native\_external\_display\_active clamshell guards in CpuFreqProbe, GpuPowerProbe, and ThermalProbe \(usb area\). All host suites PASS \(cpufreq panel-off-park 55 checks\). Not run on hardware.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/legacy-display-26C5035r.json)
  Command: <code>python3 scripts/check-cpufreq-snapshot-host.py &amp;&amp; python3 scripts/check-gpu-power-host.py &amp;&amp; python3 scripts/check-thermal-policy-host.py &amp;&amp; python3 scripts/check-thermal-level-host.py</code>. Revision: `548c70c0bf32b0f1f9fb71d986d23272c9f2e4d5`.
- `host`: [Routed PMIC GLINK Alt-Mode opcode 32780 packets to sheng\_dp\_altmode\_receive \(weak\_import\) in ShengBattery.cpp while keeping UCSI opcode 32779 and battery manager behavior intact; 16073 + 25 battery host checks and USB-C DP host wiring invariants PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengBattery.cpp)
  Command: <code>python3 scripts/check-battery-host.py &amp;&amp; python3 scripts/check-sheng-dp-host.py</code>. Revision: `82aca6834c04b1192042e491f8d7c45e40428396`.
- `host`: [Updated macOS 27.3 board.toml text\_fixups with AppPredictionClient entry; USB boot arguments and wiring unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 tomllib check on board.toml</code>. Revision: `732eb51fb83c06f7d7dc0fc62fba09fc4193f0e1`.
- `host`: [Bumped drivers/QcomDwc3 to 094920db1ce8348b079add904d037b815867c1b3 \(UniXNU/QcomDwc3\#3\): PS5169/QMP COM DP Alt-Mode coordination hooks and XDCI HS keepalive.](https://github.com/UniXNU/QcomDwc3/commit/094920db1ce8348b079add904d037b815867c1b3)
  Command: <code>git update-index --cacheinfo 160000,094920db1ce8348b079add904d037b815867c1b3,drivers/QcomDwc3</code>. Revision: `094920db1ce8348b079add904d037b815867c1b3`.
- `host`: [Switched ShengDp, ShengExternalDisplay, and FingerprintProbe to -Oz for \_\_PRELINK\_TEXT headroom; USB code unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>CI run 50535900651 prelink.log check</code>. Revision: `ca91e778aaa515d71e99b7241ad47c3a5bb5ff87`.
- `host`: [Compiled ShengAudioReach.c and ShengCs35Halo.c with -Oz \(\~19.6 KiB saved\); USB code unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>cc -std=c11 -Oz -Wall -Wextra -Werror -c package/ShengAudioReach.c package/ShengCs35Halo.c</code>. Revision: `ddeab4c3fb5f94edc5857e05153d5e18dbc9789a`.
- `host`: [Bumped drivers/QcomDwc3 to 7c13943a757cd5e0234b51e13b159c858de6b57b \(UniXNU/QcomDwc3\#4\): aligned UCSI 1.2/2.0 PPM init, strict ACK\_CC/ACK\_CI, CCI\_BUSY CANCEL, async IND\_READ stale CC cleanup, and gUcsi.ready gating with SharkyWoA/QcomAudio qcom\_battmgr\_mipps.c \(8531b88\); ASan/UBSan ucsi\_host tests and check-sheng-dp-host.py \(208 C + 208 C++ checks\) PASS.](https://github.com/UniXNU/QcomDwc3/commit/7c13943a757cd5e0234b51e13b159c858de6b57b)
  Command: <code>git update-index --cacheinfo 160000,7c13943a757cd5e0234b51e13b159c858de6b57b,drivers/QcomDwc3</code>. Revision: `7c13943a757cd5e0234b51e13b159c858de6b57b`.
- `host`: [AudioProbe.cpp macOS low-latency port \(1 ms periods, BASEPRI\_PREEMPT\_HIGH audioThread\) preserves TCS 2 / AppsSmmuLock serialization and does not alter USB stacks; lifecycle \(26635 checks\) and 154 IOLog checks PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/AudioProbe.cpp)
  Command: <code>python3 scripts/check-audio-lifecycle-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `29b410533e411a6301a89188ef1bb9628e857a73`.
- `host`: [Added ShengAls.c to the build-gop-legacy-display-27.py source list; USB behavior unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>python3 scripts/check-qsh-als-host.py</code>. Revision: `77d03e20444939cfe8bb10517a151277a544985d`.
- `host`: [Added \#undef MAXPRI before RootDomain.h in AudioProbe.cpp to resolve -Werror,-Wmacro-redefined between osfmk/kern/sched.h and bsd/sys/param.h; lifecycle \(26635 checks\) and 154 IOLog checks PASS; USB stacks unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/AudioProbe.cpp)
  Command: <code>python3 scripts/check-audio-lifecycle-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `0c6a9384af21df3dde54ee85ce2c3b032e9703b2`.
- `host`: [Switched ShengBattery.cpp to sheng\_battery\_thermal\_bypass\_step\(\) \(battery temp &gt;= 40 C + 30 s SoC sustain gate\); USB stacks unchanged; all host tests PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengBattery.cpp)
  Command: <code>python3 scripts/check-battery-host.py &amp;&amp; python3 scripts/check-charger-auth-host.py &amp;&amp; python3 scripts/check-thermal-policy-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `d8c0c85a8096ac57810c5afea607bc82c1f8a156`.
- `host`: [Raised SHENG\_ADSP\_MAX\_MESSAGE to 1200u for TFTP-over-QRTR packets and wired ShengTftp/ShengFastRpc startup in ShengQrtr.c when als\!=0; USB stacks unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengAdsp.h)
  Command: <code>python3 scripts/check-sensors-fastrpc-host.py &amp;&amp; python3 scripts/check-qrtr-host.py</code>. Revision: `2407e9e0bd9a35406cc36f6d4cc71a01f91fbded`.
- `host`: [Compiled ShengAls.c and ShengTftp.c with -Oz for \_\_PRELINK\_TEXT headroom; USB stacks unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
  Command: <code>python3 -m py_compile scripts/build-gop-legacy-display-27.py &amp;&amp; python3 scripts/check-sensors-fastrpc-host.py &amp;&amp; python3 scripts/check-qsh-als-host.py</code>. Revision: `2b40a2c0536be2c24b99a9dc94255519741e6e66`.
- `host`: [Enabled aks-keybag=1 in macos-27.3-26C5035r kernel\_args \(912 of 1000 bytes\); USB stacks unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 scripts/check-aks-diag-export-host.py &amp;&amp; python3 tomllib check on board.toml</code>. Revision: `7f0c07a38cd81169cc6a79886a826cda2b662197`.
- `host`: [Enabled dpu-vblank=1 in macos-27.3-26C5035r kernel\_args \(925 of 1000 bytes\); USB stacks unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>fastboot boot boot-8gb-dpu-vblank.img &amp;&amp; ssh sysctl kern.unixnu_disp_diag</code>. Revision: `0dfcbc71a304246a65f9076e6ca19d1c11026d53`.
- `host`: [Integrated PMK8550 ADC5\_GEN3 board thermistor sampling, Xiaomi sheng charging thermal policy, and USB-C NTC safety backstop into ShengBattery.cpp; UCSI/DWC3/MiPPS USB role paths unchanged and all host suites PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengBattery.cpp)
  Command: <code>python3 scripts/check-charge-thermal-host.py &amp;&amp; python3 scripts/check-battery-host.py &amp;&amp; python3 scripts/check-charger-auth-host.py</code>. Revision: `401699a241c86d0bc0443a1d3c841bd666fca9b6`.
- `host`: [Expanded owned\_memory\_outside\_reserved to 0xd0000000:0x70000 and added ShengAlsHidService build rules in build-gop-legacy-display-27.py; USB stacks unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 tomllib check on board.toml &amp;&amp; python3 -m py_compile scripts/build-gop-legacy-display-27.py</code>. Revision: `1b09355ba2d2ddff138573d483cca2ad27b5903f`.
- `host`: [Enabled dp=3 in macos-27.3-26C5035r kernel\_args \(930 of 1000 bytes\) for USB-C DisplayPort Alt-Mode \(PMIC GLINK owner 32780, FSA4480/PS5169/QMP combo mux coordination\); USB host/device stacks remain unchanged when no DP Alt-Mode sink is attached.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 scripts/check-sheng-dp-host.py &amp;&amp; python3 tomllib check on board.toml</code>. Revision: `2b4662bca3615c412d73f565cc78d0d57639986e`.
- `host`: [Deferred UCSI PPM\_RESET default delay to 1500 ms \(overridable via ucsi-delay\) and ordered PMIC GLINK AltMode PAN enable at 200 ms with 1 s ACK retry and wake/control re-enable so ADSP Type-C PD/AltMode bring-up settles before UCSI reset; host contract and ASan/UBSan suites PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengBattery.cpp)
  Command: <code>python3 scripts/check-battery-host.py &amp;&amp; python3 scripts/check-sheng-dp-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `b80f7aafe27e569cfaceb6970198f8c3ed23dd96`.
- `device`: [On live sheng 8GB with powered USB-C monitor, UCSI reported stat=0x202b0000 \(PD Consumer, Partner=DFP\) with QcomDwc3Xdci Disconnected/OnBus=No; added 2 s-delayed guarded UCSI SET\_UOR\(DFP\) in ShengBattery.cpp \(skipped when QcomDwc3Xdci is enumerated by a USB host such as a Mac\) to enable DP Alt-Mode DR\_SWAP.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengBattery.cpp)
  Command: <code>python3 scripts/check-battery-host.py &amp;&amp; python3 scripts/check-sheng-dp-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `1084014faab8c203d7e0c249ec79afd9c81867d5`.
- `host`: [Updated drivers/QcomDwc3 to 1d1ee95 \(fix/ucsi-busy-recovery\): added 1 s CCI\_BUSY polling grace window before UCSI 6.5.2 CANCEL, bounded 3x PPM\_RESET auto-recovery on command timeout, automatic revival from kUcsiFailed on incoming kUcsiOpNotify, and kUcsiFailed fallback in cableChanged\(\); prevents transient CCI\_BUSY during SET\_UOR\(DFP\) from wedging hotplug UCSI. Host ASan/UBSan tests PASS.](https://github.com/UniXNU/QcomDwc3/commit/1d1ee953b9f8b22c98e9dbf1ae4a00043dcdc594)
  Command: <code>clang++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined -I. tests/ucsi_host.cpp &amp;&amp; ./a.out</code>. Revision: `cc0e1a3c33ded2696bb0fa172de8c6727ab4b139`.
- `host`: [Pinned drivers/QcomDwc3 to 7d2219763f18c9df89f1ba0cb60294d9446e136a: aligned UCSI init/connector-change sequencing with Linux ucsi.c \(GET\_ALTERNATE\_MODES during init, non-fatal GET\_CAM\_SUPPORTED before ACK\_CI, post-ACK GET\_CONNECTOR\_STATUS re-read, 3 s CCI\_BUSY grace window\), added PS5169 SAFE mode on unplug in enterRole\(kRoleNone\) with orientation-preserving re-enable in followOrientation\(\), and added one-shot ALTMODE\_PAN\_EN hotplug refresh in ShengBattery.cpp. All host ASan/UBSan suites PASS.](https://github.com/UniXNU/QcomDwc3/commit/7d2219763f18c9df89f1ba0cb60294d9446e136a)
  Command: <code>clang++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined -I. tests/ucsi_host.cpp &amp;&amp; ./a.out &amp;&amp; python3 scripts/check-sheng-dp-host.py</code>. Revision: `c960029cff3c540494f0314815a907e40169d320`.
- `host`: [Pinned drivers/QcomDwc3 to 5682b962bc80047c974e0c369d6a745f932cf5af for strict 1:1 parity with official sheng-u-oss Linux drivers: gated UCSI GET\_ALTERNATE\_MODES \(0x0c\) behind UCSI\_CAP\_ALT\_MODE\_DETAILS \(skipped when features=0\), added UCSI\_GET\_ERROR\_STATUS \(0x13\) on CCI\_ERROR and post-ACK status change loop per ucsi.c, matched ps5169.c GPIO 7 suspend/50ms resume power cycle and Device-mode 0x04=0x44 config, aligned ALTMODE\_PAN\_EN delay to 20 ms per altmode-glink.c, and removed non-stock DP SET\_UOR and hotplug PAN resend workarounds from ShengBattery.cpp. All host ASan/UBSan suites PASS.](https://github.com/UniXNU/QcomDwc3/commit/5682b962bc80047c974e0c369d6a745f932cf5af)
  Command: <code>clang++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined -I. tests/ucsi_host.cpp &amp;&amp; ./a.out &amp;&amp; python3 scripts/check-sheng-dp-host.py</code>. Revision: `d00c73e6ce985b3b080162577f120ec33546fb52`.
- `host`: [board.toml changed only in adt.product.string \(product-soc-name\); the USB settings are untouched.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 scripts/check-gpu-power-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `58f8ebb380fc71c1c2833c94a9a616ba10edb5e5`.
- `host`: [With ShengUfs d9cdb02c and GopFramebuffer 082b3c8d, the compiled slot checks kept USB-C DP slots 4 through 7 separate from internal scanout and writeback slot 12. Both C and C++ DP core tests passed 302 checks.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-sheng-dp-host.py)
  Command: <code>python3 scripts/check-sheng-dp-host.py</code>. Revision: `03752e64881af734a1b95e0be012194d6e590186`.
- `host`: [The external timing query preserved the live request. Repeated family queue clears kept the CTL\_1 slot pinned until confirmation or a completed stop. Both C and C++ DisplayPort core tests passed 302 checks each and the pipe suite passed 2054. External output and mirroring still need device testing.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-sheng-dp-host.py)
  Command: <code>python3 scripts/check-sheng-dp-host.py &amp;&amp; python3 scripts/check-sheng-dp-pipe-host.py</code>. Revision: `4e7314ce8fe6fd7e55b3b89087dbd467bb013993`.
- `source`: [QcomDwc3, charging and UCSI-related changes arrived on the earlier sleep branch and are unchanged in v1.2.0. No USB host check was rerun for this build.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengBattery.cpp)
- `source`: [Rotation adds no USB kernel argument \(the display/ALS arguments already existed\) and the display fixups and addon tool leave USB configuration unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
- `source`: [The XNU patch series now applies sheng-arm64-tlbirange.patch: FEAT\_TLBIRANGE is declared for the SM8550 Cortex-X3/A715/A710/A510 cores and the tlb-rmi assembler extension is enabled at the range TLBI inline asm sites. This replaces per-page/whole-process TLB invalidation for large ranges and madvise reference clearing; adapted from the OnePlus Pad 2 Pro v1.3.0 range-TLBI patch \(upstream PR \#419\). No USB or packaging behavior changes.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/patches/xnu-12377/series)
- `source`: [Memory info from upstream PR \#414: ShengMemoryInfo parses SMEM item 603 \(SMEM\_DDR\_INFO\) and the late probe publishes NUL-terminated dram-type/dram-vendor on IODeviceTree:/chosen for System Information SPMemoryReporter; both legacy-display builders compile the new object. Host check 27 checks plus builder/LegacyDisplayProbe wiring PASS. No USB behavior change.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/LegacyDisplayProbe.cpp)
- `source`: [No USB behavior change: the only board edit is gpu-dcvs-display-wake=2 in the macOS-27.3 kernel arguments.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
- `source`: [No USB behavior change: the macOS-27.3 board edit only appends the userland OSK addon tool to addon\_tools; USB drivers, arguments, addon entries and policies are unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
- `source`: [The Ath12kWifi submodule URL moves to xuliji/Ath12kWifi sheng-v1.2.2-8021x at fab3a1ec for 802.1X; USB drivers, boot arguments, prelink roots and QcomDwc3 are unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/.gitmodules)
- `source`: [Round 4 decoder pin: drivers/QcomIris moves to xuliji/QcomIris sheng-decoder-robustness at cba5d6a \(decoder PR \#6/\#8/\#13 plus the test-only UBWC expectation fix\); no encoder wiring or \#191 is included. QcomIris pins are decoder-only and the board command line is unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/.gitmodules)
- `source`: [Added display/ShengDpu9Sched.h to the build-gop-legacy-display-27.py source list; USB behavior unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
- `source`: [No USB behavior change: the device XNU series gains arm64-daemon-ecore-pinning.patch, a default-off daemon E-core placement option. Kernel arguments remain 976/1000.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/patches/xnu-12377/series)

## Network {#network}

`implemented`

Components: `Ath12kWifi`.

### Hardware and dependencies {#network-inputs}

- WCN7850 PCIe endpoint, MSI routing, DMA callbacks and hash-pinned amss.bin, m3.bin and board-2.bin.

### Configuration {#network-configuration}

- wifi=5 selects the mainline cfg80211/mac80211/ath12k runtime; wpa\_supplicant 2.12 owns userspace authentication.
- WifiProbe supplies power/PCIe/MSI and the 128 MiB DMA window; WifiNet exposes en0/Apple80211. The DTS exports /arm-io/wlan for wifid.
- The signed service runs at /usr/libexec/unixnu-wpa\_supplicant. package/WifiFirmware.h defines the shared loader/packer directory /private/var/ngpu/firmware/ath12k/WCN7850/hw2.0/.

### Procedure {#network-procedure}

- Run host checks affected by source changes, build the kernel/payload/boot image and verify packed inputs.
- Check scanning, association, DHCP, traffic, cancellation and signal display on the device; measure throughput, jitter and heat.

### Development findings {#network-findings}

- The Wi-Fi runtime fetches WCN7850 amss.bin, m3.bin and board-2.bin from linux-firmware revision a4ce85e98a33fa1021c31d1887fc2dffed27e8dd into .cache/firmware/wcn7850 and checks their sizes and SHA-256 values against firmware/wcn7850/manifest.json.
- An earlier macOS bring-up checkpoint tested Ath12kWifi 39cc47b7bd1afef3c03a977c0c06fe475199ac0c with the SoC feed.
- The wireless daemon reaches the driver through its user client: the interface grants it to airportd, sharingd and wifivelocityd, a set request without a length takes the sent length, the capability reply states scan completion, and a scan-results request rewinds the result cursor. On hardware the daemon's scans complete without error and return 5 to 13 networks.
- wifi-aj=2 keeps the unattended-test join beside the wireless daemon: the kernel joins the network of join.txt, does not carry out the daemon's disconnect requests, and en0 gets its address by DHCP \(192.168.10.x on hardware, the router answers ping\). wifi-aj=1 stops once the daemon acts.
- Apple80211 byte replies \(country code, SSID, BSSID\) to a request the kernel made are copied with memcpy: its buffer is a kernel buffer, which copyout refuses. With that the wireless daemon's scan and country requests succeed on macOS 27.3.
- Receive path: packet metadata lives in heap memory instead of the uncached DMA window, the spare receive mbufs are kept between batches, and a frame is classified from its copy; log-wifi=1 adds per-stage times and TCP order counters. Not yet run on hardware.
- With log-power=1 the boot log has a \[pmic rtc\] row: the PMK8550 real-time clock's control register and seconds counter, read only. The counter runs but is not wall time, and the system has no real-time clock service yet; the calendar starts one day before the kernel build date until the network time arrives.
- WifiProbe.cpp also hosts the read-only charger PMIC survey for the power log \(sheng\_charger\_pmic\_sample\); the WiFi power sequence is unchanged.
- On macOS 27.3 \(26C5035r\) the module's frames travel over en0, an IOEthernetController of the original IONetworkingFamily; the supplicant is built for macOS and its job is a plist in /Library/LaunchDaemons. Association, DHCP and traffic are verified on the device.
- The supplicant job runs with -q -s and no StandardOutPath: warnings and errors go to syslog and logd's bounded store, and no Wi-Fi log file grows on Data. The Ath12kWifi pin builds the supplicant with CONFIG\_DEBUG\_SYSLOG.
- Device verification covers Wi-Fi toggling, SSID scanning, WPA2 association, DHCP, traffic and join-result delivery.
- Accepted joins complete after port authorization, cancel once and time out after 30 seconds. Association and cached peer RSSI supply signal updates.
- TX/RX use direct copies, shared DMA storage, bounded reuse and batching; mac80211 supplies aggregation, reordering, FQ and AQL.
- Data firmware reads wait for addon installation. Packaging validates file hashes, service/cache signatures, stock jobs, trust modules and the preserved Data seed.
- The shared runtime cache retains the native Wi-Fi jobs and adds the supplicant alongside the Bluetooth service configuration; the original Data seed and existing trust modules are preserved.
- The WCN7850 firmware manifest and source fetcher select matching pinned inputs for the macOS runtime.
- Apple80211 named scans advertise capabilities 22 and 46 and forward up to 32 requested frequencies to the supplicant. The macOS 27.3 scan-result record is 0x8e8 bytes with a continuous-clock timestamp at 0x8d0.
- BSS ages advance while asleep. The joined network has age zero; the module expires entries unheard for two minutes and the board omits results older than 60 seconds. Settled links refresh requested channels after a 20-second interval; authentication and the first 15 seconds of a link retain their channel.
- drivers/Ath12kWifi is pinned to 61c3fac122cc \(Ath12kWifi PR \#13 plus conditional-swap SAE ladder, Jacobian init cleanup, and scoped SAE confirm WRONG\_KEY reporting\).
- package/ShengEthernet.cpp adds TX pull backpressure, package/WifiNet.cpp adds stats, scripts/build-ath12k-wifi.py remaps macro paths to fit \_\_PRELINK\_TEXT, and scripts/check-wifi-dma.py tracks the 96 MiB multi-UPL Wi-Fi DMA window; verified en0 21.0 MB/s with 0 drops across R9-R16.
- Added the macOS awdl0/AirDrop interface \(WifiAwdl.cpp/h, WifiAwdlCore.h, WifiAwdlIoucRing.h\), TCP/UDP/IPv4/IPv6 checksum offload and BPF tap in ShengEthernet.cpp, PCIe 512 B MRRS and MSI-woken pSleep in WifiProbe.cpp, Darwin errno mapping and awdl=1 wiring in WifiNet.cpp, and kern.unixnu\_wifi\_log export in WifiLogExport.h.
- Synced Ath12kWifi submodule with 70x fast channel-filtered scanning \(per-scan 11D disabled, passive 802.11d country learning\), BDF fallback, per-radio reg ranges, and CoreWiFi 28-byte BSSID\_CHANGED handling in WifiNet.cpp.
- scripts/build-ath12k-wifi.py keeps \_nw\_wifi\_m3\_request and \_nw\_wifi\_m3\_state unprefixed for WifiNet.cpp, and package/WifiAwdl.cpp exports sheng\_wifi\_awdl\_panel\_power on both macOS and iPadOS 27.
- scripts/build-ath12k-wifi.py compiles Wi-Fi kernel objects with -Os to preserve native \_\_TEXT\_EXEC headroom below collection \_\_DATA on 16K prelink.
- Bumped drivers/Ath12kWifi to b5c542a \(PR \#23\), adding WCN7850 AWDL hardware datapath \(HWDP\), monitor continuation offset fix, and ADDBA BA session/deadline/ICMPv6 fixes on top of PR \#18, PR \#20, and PR \#21.
- Bumped drivers/Ath12kWifi to aa9a1b0 \(PR \#26: keep STA off-channel ROC backoff under background action frames and idle escalation, include bulk\_throughput in sta\_busy\) and wired ShengEthernet awdl0 enable/disable to sheng\_wifi\_awdl\_radio\_power\(\) so ifconfig awdl0 down pauses AWDL ROCs.
- On branch feat/sheng-dpu4-latest, bumped drivers/Ath12kWifi to eb9c033 \(PR \#28 scan cache updates + PR \#31 workqueue self-cancel recovery preventing Wi-Fi worker halt on firmware crash\) and updated package/WifiNet.cpp + scripts/check-wifi-association.py for on\_scan\_done\(int\) and on\_scan\_cache\_updated\(\) CoreLocation forwarding.
- Updated drivers/Ath12kWifi submodule pin on main to 247804bd \(merged Ath12kWifi:main with PR \#28 and PR \#31\).
- Wi-Fi stops the radio across platform sleep, defaults to cold power-off mode 4, adds WoW/MHI M3 paths, control reattach, AWDL HWDP teardown and sleep vote audit; Wi-Fi association and WCN power checks pass.
- package/WifiNet.cpp, package/ShengEthernet.cpp, and scripts/build-ath12k-wifi.py wire macOS 802.1X Enterprise association, eapolclient access, and PMK handoff with host association tests in scripts/check-wifi-association.py.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained bidirectional traffic pass with the selected firmware.

### Current limits {#network-limits}

- Current-image device checks pending: cancellation/timeout completion, runtime signal display, Data firmware startup, throughput, jitter and heat.

### Next action {#network-next_action}

- Complete the pending device checks and tune packet processing, scheduling and power from the measured results.

### Evidence {#network-evidence}

- `host`: [The signed supplicant links openlog and vsyslog, and the staged job runs it with -q -s and no StandardOutPath or StandardErrorPath. Ath12kWifi tools/test-supplicant.py passes with the syslog build.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-wifi-userspace.py)
  Command: <code>python3 scripts/build-wifi-userspace.py OUT ios27</code>. Revision: `9938cf3015072035fc0e27eed76c6b474ff26846`.
- `host`: [ASan/UBSan fixtures pass with simulated radio operations; the lifecycle releases 287 tracked allocations. Production audit: 125 objects, 13 XNU imports, zero missing imports and zero duplicate definitions. Kernel, payload and packed-image checks pass.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados27-wifi-mainline-migration.md)
  Command: <code>python3 scripts/check-wifi-association.py</code>. Revision: `fa9af675a5c56e27e1aaf0693c77939a4641a3ef`.
- `device`: [Wi-Fi toggling, SSID scanning, WPA2 association, DHCP, traffic and join-result delivery are verified. The current image has been accepted for temporary boot.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados27-wifi-association.md)
  Command: <code>fastboot boot build/wifi-mainline/fix9/boot.img</code>. Revision: `fa9af675a5c56e27e1aaf0693c77939a4641a3ef`.
- `source`: [The launchd cache fixture checks that the Wi-Fi job and other stock jobs retain their settings when the icon service environment is applied.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-wifi-launchd.py)
- `host`: [The selected network archives compile and link with the macOS 27.3 target.](https://github.com/rponeawa/UniXNU-sheng/blob/d4f97b86b7bcf239f03ab9fe34bfb1f295901400/reports/sheng-macos27-source-lab.json)
  Command: <code>prepare-sheng-gpu-lab.py --preserve-data</code>. Revision: `d4f97b86b7bcf239f03ab9fe34bfb1f295901400`.
- `host`: [The macOS 27.3 archive build resolves Ath12kWifi 39cc47b7bd1afef3c03a977c0c06fe475199ac0c with SM8550 2dc650ca and compiles the selected network sources with the exported Xcode 26.6 kernel toolchain.](https://github.com/UniXNU/UniXNU-sheng/pull/99)
  Command: <code>python3 scripts/run-local-kernel.py --sdk SDK --tools TOOLCHAIN -- build kernel prelink -D ../UniXNU-sheng --os macos-27 --data-ramdisk installed-data.dbr --skip-preflight</code>. Revision: `e4b7c7af39124d0e957fa73833ed6c98b361ed8b`.
- `host`: [Driver and board host checks passed with ASan/UBSan, including scan channels, sleep-aware ages, current scan-result timestamps and association events. The exported ABI check preserves all 24 functions. The complete macOS kernel built and prelinked successfully.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-wifi-wake.md)
  Command: <code>Existing driver lifecycle, cfg80211, supplicant, board scan, association and sleep checks</code>. Revision: `c8f9e6b939c84aa6517aca8f740435fe3d98d846`.
- `host`: [All 8 Wi-Fi/AWDL host test suites passed under ASan and UBSan \(check-wifi-awdl-host 1657 checks, check-wifi-association, check-wifi-rx, check-wifi-scan-host, check-wifi-scan-policy-host, check-wifi-scan-result-host, check-wifi-log-export-host, and wifi\_tx\_host\). Not run on hardware from this standalone PR branch.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/WifiAwdl.cpp)
  Command: <code>python3 -I scripts/check-wifi-awdl-host.py &amp;&amp; python3 -I scripts/check-wifi-association.py &amp;&amp; python3 -I scripts/check-wifi-rx.py &amp;&amp; python3 -I scripts/check-wifi-scan-host.py &amp;&amp; python3 -I scripts/check-wifi-log-export-host.py</code>. Revision: `d789c90e0dd31a41afa6ddfac4d96cd92a7ce0ee`.
- `host`: [Added opt-in post-load WCN7850 PCIe ASPM L1 control \(wifi-aspm=0\|1, kern.unixnu\_wifi\_aspm, \[wifi aspm\]\), opt-in platform-sleep radio-off and MHI M3 suspend/resume \(kern.unixnu\_wifi\_sleep\_off=0..2 with weak\_import fallback when NW\_M3\_BUSY is absent\), and preserved \_nw\_wifi\_m3\_request/\_nw\_wifi\_m3\_state in build-ath12k-wifi.py. power\_bus\_host \(14 checks\) and check-wifi-log-export-host.py PASS; WifiProbe.cpp and WifiNet.cpp compile cleanly with XNU flags and -Werror against both upstream and MHI-M3 Ath12kWifi headers.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/WifiNet.cpp)
  Command: <code>clang++ -std=c++17 -O2 -Wall -Wextra -Werror -fsanitize=address,undefined package/tests/power_bus_host.cpp &amp;&amp; ./a.out &amp;&amp; python3 scripts/check-wifi-log-export-host.py</code>. Revision: `0b6ceababe205ca23f5b9de4cb582c3a28e8e338`.
- `host`: [Fixed MHI M3 wake ordering in sheng\_wifi\_sleep\_radio\(0\): wait up to 8000 ms for nw\_wifi\_m3\_state\(\) to leave NW\_M3\_BUSY/NW\_M3\_SUSPENDED before queueing nw\_wifi\_power\(1\), update sheng\_wifi\_sleep\_stats\[5\], and log the wake state. check-wifi-log-export-host.py \(11 checks\), check-sheng-sleep-host.py \(467 checks\), and a 6-scenario ASan/UBSan host harness extracting sheng\_wifi\_sleep\_radio pass.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/WifiNet.cpp)
  Command: <code>python3 scripts/check-wifi-log-export-host.py &amp;&amp; python3 scripts/check-sheng-sleep-host.py</code>. Revision: `be43539592d786fed3046293653927d90c3bacdc`.
- `host`: [Wi-Fi LinkQuality thresholds \(-75 good 100, -82 poor 50, min 20\) and control-path host checks PASS; Ath12kWifi changes are from the earlier sleep branch. Hardware configd LinkQuality acceptance remains pending.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/WifiLink.h)
  Command: <code>python3 scripts/check-wifi-link-host.py &amp;&amp; python3 scripts/check-wifi-control.py</code>. Revision: `fb1f16298b656532900c99cb6665e743ceb265d4`.

## Audio {#audio}

`implemented`

Components: `NativeIOA2Audio`.

### Hardware and dependencies {#audio-inputs}

- ADSP firmware from modem\_a, SMEM, SMP2P, GLINK, the GPR channel adsp\_apps.
- Speakers: six CS35L43 amplifiers on QUP1 SE5 and QUP2 SE0 \(I2C 0x40 to 0x42\), shared reset gpio90, secondary MI2S \(gpio121 to 124\).
- Microphones: WCD938x codec on the TX SoundWire master \(0x6d30000\), reset gpio108, supply ldob15; TX and VA macros.

### Configuration {#audio-configuration}

- audio takes bits \(adsp=2 is required\): any nonzero value serves the audio service, 2 plays a 1.5 s 750 Hz test tone at boot, 4 brings up the microphone path and reads 200 periods, 8 runs the lock sound test.
- On macOS the shared period defaults to 2 ms with the microphone enabled and 1 ms otherwise. Use even audio-period-ms values for 64-byte alignment of mono S16 capture slots.
- audio-pa moves the DSP period buffer \(default 0xd0000000\); audio-tone-ms and audio-atten set the tone.
- The payload addon carries hal/ShengAudio.driver under audio/; patches/xnu/zzyd-sheng-audio-addon-mount.patch mounts it over /System/Library/Audio/Plug-Ins/HAL. Its CDHash joins the owner trust cache.

### Procedure {#audio-procedure}

- Read the \[audio\], \[amps\], \[audio-glink\], \[audio-buffer\], \[mic\], \[mic regs\] and \[mic capture\] log lines with scripts/read-sheng-log.py.
- Read \[audio-props\], \[audio-service\], \[audio-io\], \[audio-thread\], \[audio-clock\], \[audio-requests\] and \[audio-sync\] for the iOS path: the plug-in's volume and peak, late and silent periods, write-ahead and read-behind, IO cycle intervals, clock skew, the audio server's IO thread scheduling and host clock, and the plug-in's last start and stop requests.
- Run scripts/check-audioreach-host.py, scripts/check-cs35l43-host.py and scripts/check-geni-i2c-host.py after changing the codecs.

### Development findings {#audio-findings}

- The macOS audio plug-in queries the macosx SDK and builds as arm64e-apple-macos27.0. The iPhoneOS SDK query belongs to iPadOS targets.
- The audio server plug-in keeps its image's segments resident \(mlock\): the audio server had counted I/O overloads with page faults on the I/O thread under memory pressure. Not yet run on hardware.
- The GENI I2C core also moves buffered transfers of any length for the keyboard cover; the amplifier register transfers are unchanged.
- The ADSP image loads in place from the split adsp and adsp\_dtb files in /image of the modem\_a FAT volume.
- The DSP offers 24 intents of 128 bytes on adsp\_apps and grants a 4 KiB one on request; the GLINK remote intent table keeps it.
- The amplifiers play ASP RX1 directly \(DSP bypassed, no amplifier firmware\): top three slot 0, bottom three slot 1, gain 18 dB, 16-bit I2S at 48 kHz from the SoC as clock master.
- The DSP takes buffers as a 32-bit address with the stream index \(0x1001 &amp; 0xf\) in the upper word. The period buffer is low DRAM outside the kernel's window, mapped write-combined; the audio streams stay in SMMU pass-through.
- Programming a translating SMMU context for the audio streams resets the board; the hypervisor keeps those context banks.
- PRM commands go from the PRM port \(2\) and use PRM clock ids: the TX core clock is 0x30c. The macro and digital codec votes make the LPASS registers accessible.
- The VA macro gates the TX SoundWire master's clock on SM8550; with its gate and the TX macro's on, the link comes up and the codec enumerates as device 1.
- The primary microphone is AMIC3 on micbias 3 into ADC2, codec data port 1 channel 2, master port 2, TX decimator 0 from SWR\_MIC1 and codec DMA TX3, mono 48 kHz.
- iOS sees the plug-in device only with the Thunderbolt transport type: VirtualAudio makes it a driver device with one output and one input port. Built-in devices need Apple port descriptions, and a USB device needs a location the audio server does not take from a plug-in.
- The plug-in and the service share one timeline anchored at boot on the 19.2 MHz host timer \(400 ticks per frame, computed in 128-bit\). Playback and capture rings hold 65536 frames; the service takes 480-frame periods and keeps four in flight.
- The DSP answers a playback buffer once it has copied it, so the steady lead is measured per run \(about 1600 to 2000 frames\) and the published lead is at least 300 ms.
- Capture answers carry a byte count and an offset; only those bytes are taken, and a short period is normal.
- CoreAudio takes the host clock to be 24 MHz \(one constant behind AudioGetHostClockFrequency\). The plug-in finds that constant and the service sets it to 19.2 MHz on its shared page; without it the audio server's IO cycles ran 25 percent long and playback and recording stuttered.
- The zero time stamps start at the frame IO starts on, every 65536 frames, with the raw clock algorithm. A period under the safety offset stops the audio server's IO.
- The audio server's IO thread runs with a time constraint \(priority 97, period 409600 ticks, computation 204800\).
- The audio server is arm64e on iPadOS 27: dlsym signs the pointer it returns, so the plug-in strips the signature to read the two instructions behind AudioGetHostClockFrequency and calls through the signed pointer. The VirtualAudio image-added rebind is built for arm64 only, because the slot pointers there are authenticated with their slot address and a plain rebind faults.
- The audio overlay hides the system HAL plug-in directory from audiomxd. board.toml audio\_system\_plugins lists BTAudioHALPlugin.driver, and the runtime builder copies its unchanged bundle from the OS image. Other system plug-ins stay hidden.
- Audio takes AppsSmmuLock and uses sm8550\_gcc\_update32 for its GCC clock vote when present, so the vote and shared SMMU setup do not race Bluetooth and touch.
- The microphone rail request holds AppsSmmuLock because TCS 2 is shared with the USB rails. ADSP messages reach 560 bytes to fit UCSI.
- Wired pure-kernel NativeIOA2Audio \(IOAudio2Device\) for iPadOS 27 and ported Mode B stock Dolby DAP, 6-amp CS35L43 HALO DSP, mic capture, and sleep/wake lifecycle for macOS 27 with PAGE\_SIZE-safe AudioProbe.cpp mappings.
- Replaced explicit \[page\] capture with \[=\] in AudioProbe.cpp setupShared\(\) so 16 KiB constexpr PAGE\_SIZE builds pass -Werror,-Wunused-lambda-capture.
- QcomPMGR routes ADSP, Audio and QRTR sleep votes through the single-owner RPMh engine, and the microphone path quiesces and restores across platform sleep; the sleep host checks pass.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- Playback sounds harsh in places; no speaker equalization or protection runs.

### Next action {#audio-next_action}

- Qualify iOS playback and capture across apps and routes, then add speaker equalization and protection.

### Evidence {#audio-evidence}

- `device`: [On a 12 GiB sheng, the 1 ms probe stopped at st=-12 status=2 asked=3 back=1 bytes=96. The 2 ms override restored microphone input and speaker playback remained normal on the same kernel.](https://github.com/UniXNU/UniXNU-sheng/issues/270)
  Command: <code>Boot macOS 27.3 (26C5035r) with adsp=2 audio=4, check sysctl kern.unixnu_mic_diag, then reboot with audio-period-ms=2 and check input and playback.</code>. Revision: `358df514adf25918951b6391954964776d215315`.
- `source`: [Implementation and configuration described in this section](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/AudioProbe.cpp)
- `host`: [PASS audioreach: 182 checks; PASS cs35l43: 225 checks; PASS GENI I2C: 2169 checks](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-audioreach-host.py)
  Command: <code>python3 scripts/check-audioreach-host.py; python3 scripts/check-cs35l43-host.py; python3 scripts/check-geni-i2c-host.py</code>. Revision: `9e9971883be72b2fd76b8fb552367a9e4940aa63`.
- `device`: [Speaker test tone: DSP mapped the buffer, 155 periods sent and 151 returned, all six amplifiers PLL-locked with no error interrupts. WCD938x enumerated \(manufacturer 0x0217, part 0x010d\). Capture: 200 of 200 periods returned, 191328 bytes, 97 percent non-zero samples, peak 128 in a quiet room.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/read-sheng-log.py)
  Command: <code>fastboot boot boot.img (adsp=2 audio=6); python3 scripts/read-sheng-log.py --wait 240</code>. Revision: `9e2e6de1e63d9493e841d51c6b41108e75c7d537`.
- `device`: [Playback and recording smooth from the start. Host clock set to 19200000 Hz, IO thread period 409600 ticks. 4822 of 4843 IO cycles 15 to 25 ms apart. Write-ahead 16501 to 19638 frames, skew -474 to 1 frames, 0 late periods.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/read-sheng-log.py)
  Command: <code>fastboot boot boot.img (adsp=2 audio=14); play music and record in Voice Memos; python3 scripts/read-sheng-log.py --wait 240</code>. Revision: `dea464ef093349dd746582691b0eaa3807fe1441`.
- `host`: [ShengAudio.driver builds and passes strict code signature verification for arm64e-apple-macos27.0 using the host macOS SDK.](https://github.com/UniXNU/UniXNU-sheng/commit/9890389dd7c7a1ec0f7dcdab62cb979fd2bb0cbe)
  Command: <code>scripts/package.sh --os macos-27</code>. Revision: `9890389dd7c7a1ec0f7dcdab62cb979fd2bb0cbe`.
- `host`: [GENI I2C recovery/STOP\_ON\_BUS and RFR headroom changes keep shared bus host checks passing \(3185 checks\); audio-specific paths unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GeniI2c.c)
  Command: <code>GENI I2C host tests</code>. Revision: `80f5551caab4f028bbdd38b1ee5640125166fe2b`.
- `host`: [Added SharkyWOA-aligned CS35L43 VBST\_CTL\_2/AMP\_GAIN\_ZC/AMP\_HPF\_EN on both routes, legacy-only -6 dB tweeter trim \(amps 1/3\), and legacy-only 7-stage Q5.27 biquad EQ + -2.16 dB pregain + softclip \(ShengStockFallbackEq.h; stock AudioReach/Dolby DAP route is never double-EQ'd\). All host suites PASS \(cs35l43 1073, stock 321+59559, lifecycle 26635, enhancement, ASan/UBSan stock\_fallback\_eq\).](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengStockFallbackEq.h)
  Command: <code>python3 scripts/check-cs35l43-host.py &amp;&amp; python3 scripts/check-audio-stock-host.py &amp;&amp; python3 scripts/check-audio-lifecycle-host.py &amp;&amp; python3 scripts/check-audio-enhancement-host.py &amp;&amp; cc -std=c11 -Wall -Wextra -Werror -fsanitize=address,undefined -Ipackage package/tests/stock_fallback_eq_host.c</code>. Revision: `532d4a8c1ac122cde7fe7522ac2d65428a5789eb`.
- `host`: [Moved kShengFbEqStages \(140 B\) to \_\_DATA\_CONST,\_\_const under \_\_APPLE\_\_ to free \_\_PRELINK\_TEXT; stock\_fallback\_eq\_host ASan/UBSan PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengStockFallbackEq.h)
  Command: <code>cc -std=c11 -Wall -Wextra -Werror -fsanitize=address,undefined -Ipackage package/tests/stock_fallback_eq_host.c</code>. Revision: `c7c1b95a8a8c89eeb1a5c23669fc74f7944ee829`.
- `host`: [Rebased macOS CoreAudio low-latency port from \#182 onto 16K main preserving effects\_mode, volume\_gain\_q24, ar\_stream\_reserve\(\)/kCfgOffset, CS35L43/fallback EQ, 16K PAGE\_SIZE lambda, and per-client close\(client\). Latched ZeroTimeStampPeriod once \(no dynamic period jump\), enforced max-10 ms static\_assert, skipped stale WriteMix frames \(t &lt; out\_consumed\), and added audio-\* boot-args. All host suites and macOS HAL bundle build PASS \(CDHash eba939f7b4cffe93ae3d95fa7cfa9495e7705247\).](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/hal/ShengAudioPlugIn.c)
  Command: <code>All 10 audio host suites + python3 scripts/build-sheng-audio-hal.py &lt;out&gt; arm64e-apple-macos27.0</code>. Revision: `29b410533e411a6301a89188ef1bb9628e857a73`.
- `host`: [Added optional QcomQrtrServiceEvent callback and ShengQrtr port/send/hook wrappers; sensor\_pd services are only advertised when als\!=0. QRTR \(41 checks\) and QSH ALS \(123 checks\) PASS under ASan/UBSan.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/QcomQrtr.c)
  Command: <code>python3 scripts/check-qrtr-host.py &amp;&amp; python3 scripts/check-qsh-als-host.py</code>. Revision: `77d03e20444939cfe8bb10517a151277a544985d`.
- `host`: [Added \#undef MAXPRI before RootDomain.h in AudioProbe.cpp to resolve -Werror,-Wmacro-redefined between osfmk/kern/sched.h and bsd/sys/param.h; lifecycle \(26635 checks\) and 154 IOLog checks PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/AudioProbe.cpp)
  Command: <code>python3 scripts/check-audio-lifecycle-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `0c6a9384af21df3dde54ee85ce2c3b032e9703b2`.
- `host`: [Raised QcomQrtr MAX\_PACKET to 1200u, QCOM\_QRTR\_MAX\_LOCAL to 12u, AdspProbe kClients to 5, IPCRTR intent\_size to 1200, and added qcom\_qrtr\_set\_data\_hook\(\) for TFTP session ports 0x2040..0x2047; all ASan/UBSan suites PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/QcomQrtr.c)
  Command: <code>python3 scripts/check-qrtr-host.py &amp;&amp; python3 scripts/check-sensors-fastrpc-host.py &amp;&amp; python3 scripts/check-qsh-als-host.py</code>. Revision: `2407e9e0bd9a35406cc36f6d4cc71a01f91fbded`.
- `device`: [Fixed QCOM\_QRTR\_RESUME\_TX payload to acknowledge the destination endpoint \(dst\_node, dst\_port\) instead of \(src\_node, src\_port\), skipped NEW\_SERVER announcement for service=0 client ports, added broadcast NEW\_SERVER and QCOM\_QRTR\_NEW\_LOOKUP re-announcement, and expanded AdspProbe kQueue from 8 to 32 to avoid startup NEW\_SERVER burst refusals. Verified live on sheng 8GB \(qrtr rx=43 data=30 res=5, als st=6 rx=21 smp=8\); QRTR \(44 checks\) and QSH ALS \(192 checks\) PASS under ASan/UBSan.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/QcomQrtr.c)
  Command: <code>python3 scripts/check-qrtr-host.py &amp;&amp; python3 scripts/check-qsh-als-host.py &amp;&amp; fastboot boot ci-51027095063/boot-8gb.img &amp;&amp; ssh sysctl -n kern.unixnu_als_diag</code>. Revision: `b8f7588ab42aa3091fb82bbe8672723c96f06ebc`.
- `source`: [AudioProbe.cpp and AdspProbe.cpp changes arrived on the earlier platform-sleep branch and are unchanged in v1.2.0. No audio host check was rerun for this build.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/AudioProbe.cpp)

## Power {#power}

`implemented`

Components: `AppleKeyStoreState`.

### Hardware and dependencies {#power-inputs}

- Board PMGR integration, clocks/regulators and per-peripheral power requirements.
- ADSP battery manager: PMIC GLINK owner 32778 on PMIC\_RTR\_ADSP\_APPS; board properties use opcode 0x50; fuel gauges 0x8a/0x8b and 0xa6/0xa7.

### Configuration {#power-configuration}

- CONFIG\_XNU\_SHENG\_PMGR=y; pmgr=2 selects the board integration.
- AppleKeyStoreState is selected with the OS event integration.
- adsp=2 publishes the battery as an IOPMPowerSource; battery=0 leaves it off.
- usb-sdp-ma sets the input limit on a standard computer port \(default 900; 0 keeps the firmware limit\).
- cpufreq=4 scales the CPU domains with load \(cpufreq-min sets a floor in MHz\); cpufreq=3 fixes the highest non-turbo level.
- gpu-dcvs=1 scales the GPU clock with its busy time \(gpu-dcvs-min sets the floor level, default 3\); gpu-perf fixes a level instead.

### Procedure {#power-procedure}

- Document each clock, regulator and firmware-owned state before enabling power transitions.
- Check battery units and update behavior separately from suspend/resume and peripheral power.
- Read the \[battery\], \[battery-raw\] and \[charger\] log lines with scripts/read-sheng-log.py.

### Development findings {#power-findings}

- The macOS source-storage startup registers a PSCI SMC halt/restart callback only when PE\_halt\_restart is unowned. SYSTEM\_OFF and SYSTEM\_RESET availability is queried before registration; panic notifications do not trigger either operation. Unsupported or returned firmware calls report failure. Device power transitions remain pending validation.
- The macOS 27.3 PC-USB capture reported battery 97 percent, 4865 mV and 1109 mA at the input, with gauge authentication bits 3.
- AdapterDetails selects USB property 7 for the adapter family, the port maximum for advertised current and BmPowerMax for adapter wattage.
- run-sheng-charge-test.py boots the reader in RAM, starts authentication in an independent session with SIGHUP ignored, retrieves charger and kernel logs after USB reconnects and confirms fastboot within a 270 s host limit. The original 300 s reader return timer remains active.
- The Linux 7.3.4 charge reader packages a static aarch64 sheng-charge executable, ADSP firmware and the qcom\_battmgr dependency closure. sheng-charge-setup loads the modules after the reader starts its 300 s rebootbl timer. The tool discovers the pmic\_glink.power-supply auxiliary xiaomi sysfs directory, waits up to 30 s for a successful service response, reads the qcom-battmgr-usb and qcom-battmgr-bat supplies and runs the same ShengChargeAuth.c authentication state machine as macOS.
- ShengChargeAuth.c is shared by macOS and the Linux sysfs tool. It authenticates both gauges with HMAC-SHA256, then a Xiaomi adapter with SVID 0x2717 and valid PDO2. Authentication runs once per PD attachment, with bounded retries and serialized 24-, 32- and 52-byte battery-manager requests.
- The DSP owns PD/PPS contracts, charge pumps, current limits and thermal regulation. log-power=1 records authentication, PD state and both charge pumps. The Linux tool captures the same properties and runs the shared state machine with --authenticate.
- Host checks against an independent CommonCrypto peer passed for gauge and adapter authentication, reconnects, mismatched replies, digest lengths and timeouts. PD/PPS/MiPPS power measurement uses the physical charger and cable.
- Cover state uses Xiaomi board SET opcode 0x51, property 0xe4, and one outstanding battery-manager request. The queue coalesces state changes, retries failed writes at most three times per refresh cycle and replays the latest state after GLINK loss, including a coalesced down/up event. The keyboard thread performs no PMIC I/O.
- Failed status or USB-online reads retain the last successful charger values while latest-read validity records the error. Unknown charger fields do not publish a disconnect or a stopped charge. A successful zero online reading still publishes a disconnect.
- After a pause the GPU returns to the governor's floor \(348 MHz\) and the wake boost raises it at the first busy window; \[gpu dcvs\] boosts wake= and \[gpu dcvs why\] rests= count both.
- package/GpuPowerProbe.cpp keeps every row the GPU power-up sets in order \(native\_gpu\_row\_log\) with its stage, so a power-up that stops shows the step it stopped at.
- thermal-level=1 publishes the service thermalmonitord reads its pressure level from \(key mTPL, read once a second\); the level follows the CPU and GPU trip points of the device tree with hysteresis and is nominal for an unreadable sensor. Not yet run on hardware.
- thermal=1 adds \[thermal\] rows: the three TSENS controllers' sensors and, per CPU frequency domain, the temperature of the samples in which the firmware limited a busy domain \(thermal-ms sets the period\). board-clock=&lt;bits&gt; runs the calendar from the PMK8550 counter plus the offset at 0xbc of the second SDAM: 1 measures, 2 starts the calendar from it, 4 stores it when the system sets the time. Not yet run on hardware.
- At rest under macOS two things kept the load up with nobody using the tablet: the GPU governor boosted to the top level about once a second, and the touch thread read every frame of the touch controller after the first touch. The governor now needs an 80 ms rest before it calls the GPU idle, and the touch thread returns the controller to doze after three seconds without a finger. Both are confirmed on hardware.
- Under this kernel the charger firmware reports no USB input \(online 0, 6 to 44 mV\) although the bootloader charges on the same cable; the cause is not known. With log-power=1 the boot log shows the charger PMIC's own registers, and ucsi-delay=&lt;seconds&gt; holds the first UCSI command back for the diagnosis.
- The ADSP firmware runs charging and PD/PPS negotiation without host requests.
- Battery properties after 11 are shifted by one: charge current 12, temperature 13, charge counter 15, cycles 16, design 17, full 18, time to full 20, time to empty 21.
- Charge is the sum of both fuel gauges' remaining over full capacity. Battery current is reported discharge-positive.
- USB property 6 reads SDP on every port. Property 7 carries the adapter type \(6 PD, 8 PD PPS\).
- A PPS adapter gets a 3 A input limit at about 8.7 V; the battery charges at the 2000 mA charge current with the charge pump off.
- A Mac USB-C port negotiates PD 5 V with a 1.2 A input limit: about 1.1 A in, and the battery gains 0.25 to 0.4 A on the desktop.
- Power policy belongs to the board even when controller operations are shared.
- The GPU power probe hands the ring its register window without a GMU fence callback: only the GPU service checks fenced WPTR writes.
- The CPU governor reads each CPU idle time through patches/xnu/zzye-sheng-cpu-idle.patch. Domain 0, the E cluster, scales with load like the other domains.
- The GPU governor reads the GMU XO busy counter and votes over HFI with the level bandwidth.
- A touch holds the P CPU domains and the GPU at their top level for cpufreq-boost-ms and gpu-dcvs-boost-ms \(1000\) after the last report. GPU submits in 2 of 4 windows keep every CPU domain at 60 percent of its top for 300 ms. A fence waiter sleeps up to gpu-pause-us \(1000\) and the fence interrupt wakes it.
- The existing xnu-12377 migration uses kernel\_target.TRIPLE and DEPLOYMENT for platform-power binding assembly and the deployment audit instead of a fixed iOS 17 target. This compilation-target change does not provide new 23F84 power or charging device evidence.
- GpuPowerProbe retries AHB-fenced context-switch writes for up to 2 ms while keepalive is held. The governor records accepted frequency votes and, with gpu-perf=1 and diagnostic export enabled, samples 19 A7XX BR counters approximately every 32 ms with selector, reset and preemption validity.
- package/WcnPower.h keeps independent Wi-Fi and Bluetooth votes over the six shared WCN supplies; the last owner releases them. scripts/check-wcn-power.py covers both startup orders, independent release, repeated votes and failed transitions.
- ShengBattery routes GLINK owner 32779 to the UCSI client and passes the charger's USB online value to QcomDwc3.
- Charging authentication and battery reads share the serialized battery-manager request queue; reconnects retire earlier replies.
- Every platform-sleep preparation clears the lid interrupt status. SIGP recovery requires cpu\_running so a core being taken down retains its shutdown signal state.
- ShengBattmgr and ShengBattery fix non-PD wattage reporting and dual-gauge raw capacity scaling, and publish AppleRawExternalConnected so macOS powerd updates charge percentage while charging \(PR \#147\).
- Preserved GPU power management and clock rails in package/GpuPowerProbe.cpp while attaching AGXAccelerator to NativeAdrenoGpu.
- package/GpuPowerProbe.cpp heap allocation and telemetry updates verified on sheng R1-R16 with 0 GPU power/thermal regressions.
- Turbo requires valid ready temperature sampling, no thermal-over/LMh rejection and thermal hysteresis \(85 C limit, 78 C resume by default\). thermal=0 rejects turbo. The generic implementation starts disabled; the sheng macOS built-in policy enables cpufreq-boost=1 and an explicit zero disables it.
- ThermalProbe publishes completed-sample time, period, CPU temperatures and LMh pending state. CpuFreqProbe rejects snapshots older than max\(1 second, three sample periods\) and writes the EPSS 0x308 register when its sampled LMh state is pending. MC0/SH0 requests use the existing shared TCS ownership hooks. The current implementation is submitted unchanged after the user reported a successful build and boot; interrupt acknowledgement, snapshot concurrency and delayed RPMh completion remain separate review points.
- package/ShengSleep.cpp invokes weak sheng\_wifi\_awdl\_sleep\_quiesce\(\) on kIOMessageSystemWillSleep so AWDL/Wi-Fi quiesces cleanly before platform suspend.
- Ported SM8550 smart\_chg thermal charging bypass, charge limit, AC debounce, early PMIC\_RTR\_ADSP\_APPS GLINK registration, external-power IsCharging fallback, yielding ShengScm lock, and sleep-aware ThermalProbe sampling.
- Guarded macOS-only sleepWake helpers \(kWakeEventSource, lidArmed, powerArmed, counterMs\) in package/ShengSleep.cpp under XNU\_TARGET\_OS\_OSX so iPadOS 27 builds pass -Werror.
- Removed ShengPenPower.h and stylus battery/power reporting from package/ShengBattery.cpp.
- Added three-layer single-owner QcomPMGR: SoC-agnostic C11 engine \(QcomPmgr.h/QcomPmgrCore.c\), SM8550 SoC table \(Sm8550Pmgr.&\#123;h,c&\#125;: 5 MMIO domains, 13 GDSCs, 18 atomic-sleep clocks, 30 BCM/ARC resources, AOSS QMP cx\_mol/ddr\_mol release\), and sheng board table \(ShengPmgr.&\#123;h,c&\#125;: 9 PMIC VRMs, 8 clients\). QcomPmgr.cpp owns APPS RSC DRV2 active TCS 0 and sleep/wake TCS 3..6 with real cmd-db VCD grouping, guard\_gdsc skipping, and atomic CBCR/TCSR CLKREF gating. Routed Adsp, Wifi, Video, Audio, Fingerprint, Keyboard, CpuFreq, and Usb RPMh/GDSC votes through QcomPMGR, and added AOSS QMP and SMP2P sleepstate \(BIT 12\) handshakes via AdspProbe.cpp. Default sleep remains core-level 0x40000004 until ArmCpu PR \#19 is merged; opt-in 0x4100c344 achieved 9 uninterrupted APSS cluster power collapses including a 13 h 08 m lid-closed residency at 0.46 W \(1.31%/h\), while AOSD/CXSD/DDR counters remain 0.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- Charge current stays at 2 A without fuel gauge and adapter authentication.
- A low-battery shutdown panics in vnode\_rele\_ext during unmount.
- Per-peripheral controls and battery publication have separate coverage from system suspend.
- The GPU governor changes level several times a second and spends most busy time at 680 MHz; its effect on frame times is not measured.

### Next action {#power-next_action}

- Measure PD/PPS and MiPPS input power, both charge pumps and battery temperature with the physical adapter and cable; compare the matching Linux and macOS captures.

### Evidence {#power-evidence}

- `host`: [Standalone QcomPmgrCore.c C11 build OK; C11 and C++17 qcom\_pmgr\_host 150 checks PASS \(SoC-only 30 resources and SoC+sheng 39 resources\); check-sheng-sleep-host.py 467 checks plus QcomSleepStats+QcomRpmh PASS; cpufreq 24/24 scenarios, ADSP 4184 checks, and check-wcn-power PASS under ASan/UBSan.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-qcom-pmgr-host.py)
  Command: <code>python3 scripts/check-qcom-pmgr-host.py &amp;&amp; python3 scripts/check-sheng-sleep-host.py &amp;&amp; python3 scripts/check-cpufreq-snapshot-host.py &amp;&amp; python3 scripts/check-adsp-host.py &amp;&amp; python3 scripts/check-wcn-power.py</code>. Revision: `d08f67e108e3a123ad42b42c308fbc417da20951`.
- `device`: [9 consecutive PSCI 0x4100c344 APSS cluster power collapses \(apss=9/48978065ms, err=0, gicd\_lost=0, atomic=8/8, prog=5 clr=5 active=501 to=0, aoss\_mol=1 rc=0, smp2p=0 rc=0\). Uninterrupted 13 h 08 m 08 s single residency on battery drained 1602 mAh \(72.75% to 55.42%, 0.46 W / 1.31%/h steady-state\) and woke cleanly on lid open \(INTID 240\). RPMh AOSD/CXSD/DDR remain 0.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/QcomPmgr.cpp)
  Command: <code>sudo sysctl kern.unixnu_sleep_psci=0x4100c344; lid-closed overnight battery soak on sheng 12 GiB (macOS 27.3 26C5035r, local v85 build prior to split/prune on 82b9ecf6)</code>. Revision: `82b9ecf61bb4509fd69581cc8e160cc4a2e81272`.
- `source`: [The last valid nonzero pen address remains available to Bluetooth after undocking.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengBattery.cpp)
- `source`: [A hot USB connector retains its existing 1 A ceiling across missing samples. A valid connector reading at or below 55 C with a valid pack sample, or disconnect, releases the latch. A missing pack sample can tighten the current request without relaxing an existing lower limit.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengChargeThermal.h)
- `source`: [Before loading ADSP, the charge reader resolves the active device tree's SDAM reboot-reason cell, writes bootloader value 2 to bits 7:1 at offset 0x48 with bit 0 preserved, and verifies readback. A failed check runs rebootbl. The image selects panic=5 and qcom\_scm.download\_mode=off.](https://github.com/rponeawa/UniXNU-sheng/blob/4aac3f6d8eda279a9a24a135f4aa47ffcc13c10a/package/linux-log/charge.cpp)
- `device`: [Linux 7.3.4: SDAM bootloader reason write/readback passed, ADSP started, qcom\_battmgr properties returned and fastboot returned after 22.4 s. The connected PC was CDP, 5.181 V, 0.144 A, 0.9 A input limit; battery 73 percent at 23.4 C, both charge-pump chip\_ok values 1. The host reconnected its shell once while the RAM job continued.](https://github.com/rponeawa/UniXNU-sheng/blob/0e2df15070b32c41c024a37badf3e1fbe696d2a8/reports/sheng-linux-charge-734.json)
  Command: <code>python3 scripts/run-sheng-charge-test.py --serial SERIAL --reader sheng-linux-charge.img --out CAPTURE --snapshot</code>. Revision: `4aac3f6d8eda279a9a24a135f4aa47ffcc13c10a`.
- `source`: [Gated automatic UCSI SET\_UOR\(DFP\) behind boot-arg dp-uor=1 \(default off\) so non-DP cables do not trigger repeated CCI\_BUSY/PPM\_RESET cycles, allowed manual kern.unixnu\_dp\_ctrl=1 PAN re-enable to resend ALTMODE\_PAN\_EN, and removed the keyboard-attached gate from one-shot 0xda SC8581 OVPGATE unlatch when UCSI reports connected with usb=0 and mv&lt;2000.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengBattery.cpp)
- `source`: [Implementation and configuration described in this section](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengBattery.cpp)
- `host`: [PASS battery manager: 4074 checks](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-battery-host.py)
  Command: <code>python3 scripts/check-battery-host.py</code>. Revision: `8719a19294bc79eed72366a19070acfd8e131737`.
- `device`: [PPS adapter: 8.72 V at 1.3 A in, battery +1.99 A, 1 to 3 percent in 3 minutes. Mac: PD 5 V at 1.1 A in \(1.2 A limit\), battery +0.25 to +0.4 A on the desktop, 20 to 21 percent. Temperature 31.4 to 32.9 C; full 9353 mAh, design 9800 mAh, 172 cycles.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/read-sheng-log.py)
  Command: <code>fastboot boot boot.img; python3 scripts/read-sheng-log.py --wait 240</code>. Revision: `8f5d921d7a3b71a20a97f551cad546dc8e2f3700`.
- `device`: [CPU: domain 1 between 499 and 2803 MHz, domain 2 between 595 and 2956 MHz, about 1.2 GHz and 620 MHz mean when idle. GPU: every vote accepted, 61 percent of the time at 680 MHz at 7 percent mean busy.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/read-sheng-log.py)
  Command: <code>fastboot boot boot.img (cpufreq=4 gpu-dcvs=1); python3 scripts/read-sheng-log.py --wait 240</code>. Revision: `a338c71a6f83809c84686b4996478f1c4cd3f3ab`.
- `source`: [The GPU hard interrupt schedules CP preemption completion on a high-priority thread call that can take the submission mutex.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuPowerProbe.cpp)
- `host`: [PASS battery manager: 6785 checks under ASan and UBSan, including keyboard state coalescing, changes during an outstanding request, uncertain writes after timeout, bounded retries, replay after reinitialization and retained charger readings across errors and timeouts.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-battery-host.py)
  Command: <code>python3 scripts/check-battery-host.py</code>. Revision: `e0fbcadbb6f26ff232703e6bb1bfc18bfbb2ffb9`.
- `host`: [The source-built macOS kernel includes the shared charging state machine and battery-manager transport.](https://github.com/rponeawa/UniXNU-sheng/blob/d4f97b86b7bcf239f03ab9fe34bfb1f295901400/reports/sheng-macos27-source-lab.json)
  Command: <code>prepare-sheng-gpu-lab.py --preserve-data</code>. Revision: `d4f97b86b7bcf239f03ab9fe34bfb1f295901400`.
- `device`: [The macOS 27.3 PC-USB capture reported battery 97 percent, 4865 mV and 1109 mA at the input, with gauge authentication bits 3.](https://github.com/rponeawa/UniXNU-sheng/blob/ef84485040ae364c91caeeed3a1a342a9b40d89d/reports/sheng-macos27-first-boot.json)
  Command: <code>scripts/run-sheng-unattended.sh sheng-macos27-inherited-prime.img 7500</code>. Revision: `c30fec292042b44537bf764468e6a15d658f21b6`.
- `host`: [Platform sleep registers lid and power-key wake sources, uses an absolute wake timer and feeds the inherited watchdog every 10 seconds while asleep. Host checks and target-source compilation passed; 8 GiB device sleep/wake verification is pending.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-sleep-wake.md)
  Command: <code>existing sleep, input, backlight, WN8030, previous-log and target XNU compile checks</code>. Revision: `5d8fedb97a1834db292fdc8f2b09b95c2c9fdb2e`.
- `host`: [Driver and board host checks passed with ASan/UBSan, including scan channels, sleep-aware ages, current scan-result timestamps and association events. The exported ABI check preserves all 24 functions. The complete macOS kernel built and prelinked successfully.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-wifi-wake.md)
  Command: <code>Existing driver lifecycle, cfg80211, supplicant, board scan, association and sleep checks</code>. Revision: `c8f9e6b939c84aa6517aca8f740435fe3d98d846`.
- `source`: [Multi-source thermal fusion combines TSENS CPU, GPU, CPUSS and OTHER groups with battery pack temperature \(native\_battery\_stats\[4\], 42/45/48 C with 1.5 C hysteresis\) and charger BmThermalLevel \(native\_charger\_stats\[10\], 8/12/15 with hysteresis 2\), plus 3 s sustained critical overtemp admission \(SoC &gt;= 108 C or battery &gt;= 52 C\) into THERMAL\_LEVEL\_SLEEPING. Read-only trip tables and row formats are placed in \_\_DATA\_CONST,\_\_const. On macOS, IOPMrootDomain thermal warnings stay at kIOPMThermalLevelNormal \(0\) through NOMINAL/MODERATE/HEAVY so mTPL updates without triggering ThermalTrap.app popups; only TRAPPING \(100\) and SLEEPING \(110 with kIOPMOverTemp\) notify IOPMrootDomain with a 10 s clear hold. Host verification covers scripts/check-thermal-level-host.py under ASan/UBSan and standalone arm64e XNU header compilation. Prior integrated macOS 27.3 hardware testing on Xiaomi Pad 6S Pro \(sheng, SM8550\) verified multi-source sampling, no ThermalTrap.app false triggers at HEAVY, steady-state temperatures around 62 to 66 C and zero false alarms; this isolated branch has not been separately rebuilt and booted on hardware.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ThermalLevel.cpp)
- `source`: [Aligned GPU DCVS and thermal policy with ACK curves: removed unconditional display-active top-clock lock, set gpu-dcvs-active-min=3 \(348 MHz\) and gpu-dcvs-span=3, enforced 88/92/96 C plus \#171 TRAPPING/SLEEPING ceilings with fail-closed stale-snapshot retention, and updated ThermalPolicy.h domain curves and VDD\_APC1 LMh safeguards; verified under ASan/UBSan.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuPowerProbe.cpp)
- `host`: [Added ShengPowerPolicy, ShengPowerBus, ShengLed, system-sleep quiescing across display/Wi-Fi/CPU/GPU, and ArmCpu PSCI deep-sleep hypervisor watchdog suspend/resume \(armcpu\_sleep\_register\_deep\) with PoC cache cleaning; check-power-policy-host.py \(8440+44 checks\) and check-sheng-sleep-host.py \(467 checks + patch check\) PASS; ShengSleep.cpp, ShengPowerPolicy.cpp, ShengLed.cpp, and BootReset.c compile cleanly with XNU flags and -Werror.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengSleep.cpp)
  Command: <code>python3 scripts/check-power-policy-host.py &amp;&amp; python3 scripts/check-sheng-sleep-host.py</code>. Revision: `28894cc75e8a8ea815b7ece6683a3bc674e0b14e`.
- `host`: [Dropped the 2 s sleep fallback wake in ShengLed.cpp once sleepNotifier is registered \(infinite assert\_wait\). Host-verified only; awaiting on-device verification.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengLed.cpp)
  Command: <code>brace-balance check on package/ShengLed.cpp</code>. Revision: `80f5551caab4f028bbdd38b1ee5640125166fe2b`.
- `host`: [Wired IOMobileFramebufferLegacy::protectionBits\(\) ABI/JSON \(slot 367 macOS 26C5035r, slot 263 iPadOS 24A446, NATIVE\_LEGACY\_PROTECTION\_BITS=1\) and weak\_import native\_external\_display\_active clamshell guards in CpuFreqProbe, GpuPowerProbe, and ThermalProbe \(power area\). All host suites PASS \(cpufreq panel-off-park 55 checks\). Not run on hardware.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/legacy-display-26C5035r.json)
  Command: <code>python3 scripts/check-cpufreq-snapshot-host.py &amp;&amp; python3 scripts/check-gpu-power-host.py &amp;&amp; python3 scripts/check-thermal-policy-host.py &amp;&amp; python3 scripts/check-thermal-level-host.py</code>. Revision: `548c70c0bf32b0f1f9fb71d986d23272c9f2e4d5`.
- `host`: [Wired sheng\_dp\_sleep\_quiesce\(\) and sheng\_dp\_sleep\_wake\(\) \(weak\_import\) into ShengSleep.cpp sleep/wake transitions and deferred DISP\_CC clock gating until external DP stops; 467 sleep host checks PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengSleep.cpp)
  Command: <code>python3 scripts/check-sheng-sleep-host.py &amp;&amp; python3 scripts/check-battery-host.py</code>. Revision: `82aca6834c04b1192042e491f8d7c45e40428396`.
- `host`: [Defaulted platform-sleep PSCI deep wait to core-level 0x40000004 \(avoiding cluster 0x41000044 fastboot reset on lid wake\) and hardened panel bias sleep/wake state capture; 467 sleep checks and 221x2 panel power checks PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengSleep.cpp)
  Command: <code>python3 scripts/check-sheng-sleep-host.py &amp;&amp; python3 scripts/check-panel-power-host.py</code>. Revision: `732eb51fb83c06f7d7dc0fc62fba09fc4193f0e1`.
- `host`: [Aligned GPU warm thermal ramp with SM8550 DTS 1 C hysteresis, added 2 s thermal snapshot freshness check \(holding active cooldown when stale\), and passed effPressure to mem\_bcm cap; all host tests PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuPowerProbe.cpp)
  Command: <code>clang++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined package/tests/gpu_dcvs_policy_host.cpp &amp;&amp; python3 scripts/check-cpufreq-snapshot-host.py &amp;&amp; python3 scripts/check-thermal-policy-host.py</code>. Revision: `4c623073f91a583af0cbcab39436e44ec866019c`.
- `host`: [Removed undeclared native\_gpu\_acd\[0\] references in gpuRestart\(\) \(power area\); gVoteInputs.enable\_acd remains the single ACD state source.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuPowerProbe.cpp)
  Command: <code>CI run 50521553106 archive-18 error log check + grep native_gpu_acd</code>. Revision: `25d4ab9dd3f0b0fdfec50db29fd217cc79ddfe55`.
- `host`: [Moved ShengPanelPower.h \(704 B\) and ShengDisplayStandby.h \(48 B\) read-only tables to \_\_DATA\_CONST,\_\_const under \_\_APPLE\_\_ to clear \_\_PRELINK\_TEXT; all host tests PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengPanelPower.h)
  Command: <code>python3 scripts/check-panel-power-host.py &amp;&amp; python3 scripts/check-display-standby-host.py</code>. Revision: `c7c1b95a8a8c89eeb1a5c23669fc74f7944ee829`.
- `host`: [Aligned ShengChargeAuth, ShengBattmgr check\_limit\(\), and ShengBattery observeCable\(\) 1:1 with SharkyWoA/QcomAudio qcom\_battmgr\_mipps.c \(8531b88\); all host parity tests PASS \(16671 battery checks + 25 contract checks, 154 literal IOLog checks\).](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengChargeAuth.c)
  Command: <code>python3 scripts/check-charger-auth-host.py &amp;&amp; python3 scripts/check-battery-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `e7449e9057d85c108d2eeb2212a264a22945dfc9`.
- `host`: [Aligned SHENG\_BL\_MACOS\_MIN\_LEVEL to 100u \(SharkyWoA g\_PctToDbv\[0\]\) and clamped LPM scaling at &gt;= 100 so 0% slider stays readable under Low Power Mode; 8441 C + 44 C++ checks PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengPowerPolicy.h)
  Command: <code>python3 scripts/check-power-policy-host.py</code>. Revision: `ca144a524f8a6ecb82b1db0f4ee3da1db990d5ba`.
- `host`: [Gated automatic smart\_chg 60% thermal bypass on battery temp &gt;= 40 C \(exit &lt; 36 C\) and 30 s continuous SoC &gt;= 80 C so transient launch spikes never halt fast charging, and added bounded PDO2 background re-probes \(15s, 30s, 60s\) after PD reconnect in ShengChargeAuth; all host suites PASS \(16671 battery + 25 contract checks, charge-auth, thermal policy, 154 literal IOLog checks\).](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengChargeAuth.c)
  Command: <code>python3 scripts/check-battery-host.py &amp;&amp; python3 scripts/check-charger-auth-host.py &amp;&amp; python3 scripts/check-thermal-policy-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `d8c0c85a8096ac57810c5afea607bc82c1f8a156`.
- `host`: [Aligned power/DVFS defaults with mainline SM8550 behavior: gpu-dcvs-min=1 \(220 MHz OPP floor\) and sheng\_bright\_save=0; all host tests PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuPowerProbe.cpp)
  Command: <code>python3 scripts/check-gpu-dcvs-policy-host.py &amp;&amp; python3 scripts/check-cpufreq-snapshot-host.py</code>. Revision: `2407e9e0bd9a35406cc36f6d4cc71a01f91fbded`.
- `host`: [Restored mainline GPU DCVS defaults \(active-min=1, idle-ms=80, boost-ms=0, hid-boost=0, 85% top, 1.1x need\_mhz, 4+hold step-down\) while preserving desktop display\_wake and 1 C thermal hysteresis; all host tests PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuPowerProbe.cpp)
  Command: <code>python3 scripts/check-gpu-dcvs-policy-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `b8c1396383bb40137a742ad811440babead85dcd`.
- `host`: [Implemented PMK8550 ADC5\_GEN3 board thermistor reader \(ShengAdc5Gen3.h: quiet/cpu/wifi/charger0/usb 100k NTCs with adcmap7\_100k\), official Xiaomi sheng VIRTUAL-SENSOR, 12-step \[MONITOR-BAT\], incremental PID \[SIC-BAT\] across NORMAL/CHG-ONLY/TGAME profiles, pack JEITA &amp; USB-C NTC safety backstops, ADSP OP\_BATTERY\_SET \(0x31\) prop 10/12 writes, 2 s AC-only sleep-aware thermal loop, dynamic charging refresh cadence, and skin/battery thermal bypass v2; all host ASan/UBSan suites PASS \(227 charge-thermal + 16762 battery + 8441/44 power-policy + 160 literal IOLog checks\).](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengChargeThermal.h)
  Command: <code>python3 scripts/check-charge-thermal-host.py &amp;&amp; python3 scripts/check-battery-host.py &amp;&amp; python3 scripts/check-charger-auth-host.py &amp;&amp; python3 scripts/check-thermal-policy-host.py &amp;&amp; python3 scripts/check-thermal-level-host.py &amp;&amp; python3 scripts/check-power-policy-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `401699a241c86d0bc0443a1d3c841bd666fca9b6`.
- `host`: [Added one-shot two-step SC8581 OVPGATE unlatch state machine \(OP\_BOARD\_SET 0xda: 1 -&gt; 120 ms -&gt; 0 -&gt; refresh\) in ShengBattmgr and ShengBattery triggered when the keyboard cover is attached while UsbOnline==0 and UsbVoltage&lt;2000 mV \(once after channel settle and once per new UCSI cable generation\), preventing VBUS/WPCGATE lockout with powered USB-C monitors; 17248 battmgr checks \(+25 ShengBattery contract checks\) PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengBattmgr.c)
  Command: <code>python3 scripts/check-battery-host.py &amp;&amp; python3 scripts/check-charge-thermal-host.py &amp;&amp; python3 scripts/check-charger-auth-host.py</code>. Revision: `b80f7aafe27e569cfaceb6970198f8c3ed23dd96`.
- `device`: [On live sheng 8GB with keyboard cover attached, 0xda OVPGATE unlatch raised monitor VBUS from 0 mV to 4981 mV while UsbOnline remained 0 until cover 0xe4 toggled 0 -&gt; 1 \(after which charging stayed active at 4985 mV / 1109 mA with cover re-attached\). Added proactive unplug 0xda unlatch and bounded 1-shot 0xe4 re-arm \(0 -&gt; 120 ms -&gt; 1\) when UCSI connected with VBUS&gt;=3.5 V and UsbOnline==0; all host tests PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengBattmgr.c)
  Command: <code>python3 scripts/check-battery-host.py &amp;&amp; python3 scripts/check-charge-thermal-host.py</code>. Revision: `1084014faab8c203d7e0c249ec79afd9c81867d5`.
- `host`: [Aligned SC8581 0xda OVPGATE unlatch and keyboard 0xe4 AUTO-MOS re-arm timing in ShengBattmgr/ShengBattery: added 1500 ms post-0xda settle window with fresh ADSP poll before evaluating 0xe4 re-arm, extended 0xe4=0 AUTO-MOS hold up to 2500 ms with 500 ms BmUsbOnline polling, and restored 0xe4=1 early as soon as BmUsbOnline==1 arrives. All host suites PASS \(17858 battmgr + 25 contract + 227 charge-thermal + 8441/44 power-policy + 166 log-format checks\).](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengBattmgr.c)
  Command: <code>python3 scripts/check-battery-host.py &amp;&amp; python3 scripts/check-charge-thermal-host.py &amp;&amp; python3 scripts/check-charger-auth-host.py &amp;&amp; python3 scripts/check-power-policy-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `c960029cff3c540494f0314815a907e40169d320`.
- `host`: [Removed non-stock automatic 0xda \(XM\_PROP\_DAM\_OVPGATE\) and 0xe4 toggle workarounds from ShengBattmgr and ShengBattery so keyboard cover attachment sends only OP\_BOARD\_SET\(0xe4, 1/0\) on real cover attach/detach, matching official sheng-u-oss nanosic\_platform.c and main\_charge.c 1:1. All host ASan/UBSan suites PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengBattmgr.c)
  Command: <code>python3 scripts/check-battery-host.py &amp;&amp; python3 scripts/check-charge-thermal-host.py &amp;&amp; python3 scripts/check-charger-auth-host.py &amp;&amp; python3 scripts/check-power-policy-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `d00c73e6ce985b3b080162577f120ec33546fb52`.
- `host`: [Only the registry parent and two properties of the accelerator changed; GPU power, sleep and DCVS paths are untouched and their host tests pass.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuPowerProbe.cpp)
  Command: <code>python3 scripts/check-gpu-power-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `58f8ebb380fc71c1c2833c94a9a616ba10edb5e5`.
- `host`: [Refcounted IFPC OOB acquisition checks live GX power/fence readiness, unwinds only freshly acquired votes on failure, and reconciles late GPU\_SET ACK timeouts with GPU\_SET\_CLR; all GPU power host tests pass. Not run on hardware from this branch.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuPowerProbe.cpp)
  Command: <code>python3 scripts/check-gpu-power-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `e734d6671c2158ed9ca7f818e2cb4431641e7264`.
- `host`: [Packed 64-bit generation/lid-intent CAS state, WillSleep gSource reset, post-wake bare lid reconciliation, abortable panel power with SHENG\_PANEL\_ERR\_ABORTED \(-1000\) and half-rail cleanup, and hidden weak fallbacks placed below sleepWake\(\) pass ASan/UBSan host tests \(sleep 498 C + 32 integration, panel power 222 C/C++ + 30 abort checks, power policy 8441/44, DP wiring 302 C/C++\). Not run on hardware from this branch.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengSleep.cpp)
  Command: <code>python3 scripts/check-sheng-sleep-host.py &amp;&amp; python3 scripts/check-panel-power-host.py &amp;&amp; python3 scripts/check-power-policy-host.py &amp;&amp; python3 scripts/check-sheng-dp-host.py</code>. Revision: `7c485ee60c0c84b1e1d18d5a2df44dba04babfef`.
- `host`: [PSCI OSI capability attempt with fallback and cluster-state handling, ALS sleep quiesce, AppleSmartBattery pack/power telemetry, and ArmCpu fork host tests PASS. Hardware sleep residency and temperature acceptance pending.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengSleep.cpp)
  Command: <code>python3 scripts/check-sheng-sleep-host.py &amp;&amp; python3 scripts/check-qcom-pmgr-host.py</code>. Revision: `fb1f16298b656532900c99cb6665e743ceb265d4`.
- `source`: [GPU input-gesture pre-boost added without changing power policy: a 220 ms top-level boost deadline is only honored while allow\_boost is true, so Low Power mode, panel-off and thermal-level gates keep their existing suppress behavior. The board's gpu-dcvs-display-wake=2 only removes the active-GPU-render suppression of display-wait boosts; thermal and power-mode checks still run first. Host GPU power and policy suites pass; hardware power/thermal measurement pending.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuPowerProbe.cpp)

## Image assembly {#packaging}

`implemented`

Components: `DarwinBoot`, `XnuPrelink`, `SoftwareAES`.

### Hardware and dependencies {#packaging-inputs}

- Prelinked kernel, hardware DTB, generated ADT, trust cache, Data seed, platform identity and firmware DTB.

### Configuration {#packaging-configuration}

- The 27 archive recipe builds the fileset comparison kernel with --lto; the reference builder validates its inputs and output digest before reuse.
- The macOS desktop payload is a 256 MiB logical volume with a one-second Boot default. kernel.patch\_series selects ARM64, SoC, OS and device series in order.

### Procedure {#packaging-procedure}

- Build kernel and package, then payload with --unique-chip-id and the selected trust-cache/Data inputs.
- Run ./unixnu bootimg -D ../UniXNU-sheng --uefi ../uefi-sheng --dtb &lt;firmware.dtb&gt; and inspect the assembly report.

### Development findings {#packaging-findings}

- The selected --icon-path capture requests the chosen IconServices target and exports icons.png, command-buffer records and runtime messages under the matching boot identifier. graphics-state.log retains runtime messages separately from the command-buffer payloads. CAMERA\_FRAME and CAMERA\_KEEP\_SECONDS retain selected fresh camera frames with the boot tag in their filenames.
- sheng builds select Android boot header v0. The unattended runner accepts v0 test and reader images, selects a return deadline, runtime addon and EXTRA\_KERNEL\_ARGS diagnostics, retrieves a fresh tagged capture and confirms fastboot. capture-sheng-camera.sh atomically replaces one JPEG at the requested interval for a bounded duration.
- The macOS release selects os:configs/macos.config and builds the complete board firmware transport from source. Standard package.sh uses the desktop boot arguments and preserved Data input.
- restore-macos-images.py recovers OS, SystemOS and App from Android sparse userdata into the selected IPSW cache; each raw image must match its profile root digest.
- The matched-toolchain startup comparison records Data disk initialization and an approximately 80-second watchdog return for current, GPU-reference and combined CPU/GPU-reference kernel builds. Persistent checkpoints identify completion of BSD initialization; the bootstrap and PID 1 call sites record the subsequent startup path.
- Local kernel inputs include the Xcode 26.6 compiler, linker, resource directory, SDK and kernel tools. Cache relocation selects that toolchain for compile records and native component builds.
- The timed boot runner uses a six-character build-tag beginning with s. cycle.json records the expected tag and whether the capture matches it.
- The macOS lab restores cached XNU compile records, builds the source-matched Metal bridge, and supports a boot-only build with root\_storage=false.
- prepare-sheng-gpu-lab.py merges the current GPU bundle, signed arm64e acceptance tool, Vulkan loader, validation layer and lab scripts into a 256 MiB RAM payload while preserving the existing addon entries and owner trust bundle. make-userdata-full.py --zstd streams compressed root storage into a sparse image and fills the remaining userdata partition with zeros.
- The packaged Metal priming list and per-image counts accompany the build artifacts. The list covers the three installed root windows and preserves library paths containing spaces.
- prepare-macos-install.py creates a 210 GiB Data seed with Setup Assistant completed, a local administrator and automatic login. The username is unixnu and the password is supplied through UNIXNU\_LAB\_PASSWORD. It signs all three root-window policies and includes their hash tables in userdata.
- The macOS desktop image uses autoreset=7200, uefi-watchdog=1 and diag-export=7140. Shader Cache is installed in Applications. The Linux log reader has an independent 300-second return timer.
- run-sheng-unattended.sh bounds fastboot boot, image wait, log retrieval and final fastboot discovery. repack-sheng-boot.py changes XNU arguments or payload files and fits a header-v0 boot image to the measured partition capacity.
- The boot image gains about 120 KiB of kernel text for the VPU driver and the VideoToolbox host. The host's encoder half is compiled out, since the board offers a decoder alone.
- The built-in arguments of package/BootWatchdogPolicy.c carry the defaults a run may override on the command line \(gpu-pool\); the adoption of the low DRAM bank is on without an argument and memory-outside=0 turns it off.
- A run's extra kernel arguments are placed before the board's on the command line, so autoreset and the log switches are parsed first.
- macOS 27.3: with boot-payload-release=1 the kernel returns the GPU addon blob and the packed Data seed inside the boot image to the VM once they are installed \(about 40 MiB\); loader\_inputs records where the payload RAM disk lies in the firmware's memory map \(sysctl kern.boot\_payload\_memory\). Not yet run on hardware.
- The macOS 27.3 override of board.toml keeps the Bluetooth runtime tool with target macos27 and adds bluetooth=1 to the kernel arguments \(864 bytes\); the iPadOS settings are unchanged.
- The iPadOS 27 kernel embeds the pinned keyboard controller image \(82524 bytes\).
- The AppSync runtime applies native ad-hoc installation and FrontBoard trust to every user .app tree on Data. Rejected unsigned, fakesigned and expired bundles are repaired on device by the source-pinned ldid library inside installd, preserving entitlements, then revalidated. XNU registers validated CodeDirectory hashes on demand before AMFI checks, covering new apps, updates and nested code without per-app build inputs. Runtime hashes remain in the boot trust bundle; Data and original trust modules are preserved. Exec runs these apps without platform status. An unsigned arm64 app installs over USB, launches and stays installed across reboots; reports/ipados27-appsync.md describes the runtime.
- Addon replacement sets va\_data\_size explicitly with va\_mode after a successful write, removing stale tails when kernel vnode\_open leaves an existing size. The host fixture reproduces and removes the observed 55-byte tail.
- The cache-only export retains full plist bytes from the parser and filesystem; it is enabled by cache-log=1 and preserves the existing Data seed.
- The 27 patch series includes the opt-in launchd cache-input diagnostic; payloads retain the panic screen with automatic reset disabled.
- The next 24A446 device run passed the display branch but aborted in vfs\_fsadd+0x364: APFS still referenced an old vnop\_mknod descriptor address, which now held zone\_array data \(index 0xaaaaab\). XnuPrelink now pins 13 missing vnode descriptors, four metaclass pointer slots, gIODTPHandleKey and audio\_active by data identity and source consumers. A subsequent run mounted the OS root and SystemCryptex, then stopped because the payload omitted its Data seed. The payload now rejects CONFIG\_XNU\_OWNER\_DATA\_MOUNT without a seed; a persistent overlay also requires the original seed.
- Fileset adapters contain N\_ABS function branches without split-segment records. XnuPrelink now retargets them after placement and rejects destinations outside retained executable code. The final packed 24A446 kernel passes checks for 266 branches and five absolute data symbols; the scan covers 317146 branch-shaped words, with two source-confirmed inline constants.
- The 2026-11-02 packaged 24A446 image panicked at corecrypto\_kext\_start: its kprintf import was rebound to unixnu\_fileset\_unmapped. The recipe omitted --lto and the reference builder accepted any existing output. Restore LTO and rebuild the reference and mapping; packaging success with --allow-missing does not establish boot compatibility.
- The OS boot-progress integration follows the SoC hooks in patch order.
- The payload carries kernel.macho.adt; the boot image carries the firmware FDT. Keep the two inputs named explicitly.
- The device patch series adds zzyd-sheng-audio-addon-mount.patch: the payload addon's audio directory is union-mounted over /System/Library/Audio/Plug-Ins/HAL \(mount4 in the A log line\).
- zzyf-sheng-amp.patch follows it: the AMP Edge scheduler for the E and P clusters \(see the cpu area\).
- The selected xnu-12377 board series contains CPU-idle, AMP and audio-addon patches. The new source-driver archives are compile-audit outputs only and are not added to the minimal 23F84 boot payload.
- scripts/package.sh is the shared packaging script of the device repositories \(templates/package.sh in UniXNU\) and holds no board value: board.toml \[package\] names the UniXNU checkout and the defconfig of each OS profile, and \[os\_overrides\] holds the kernel, payload and component values of the 17 and 26 profiles. unixnu release --check lists 64 patches for 17, 75 for 26 and 78 for 27. scripts/package.sh --os 27 produces boot.img \(185733120 bytes\), payload.img \(184549376 bytes\) and kernel.macho \(96354304 bytes\) when --uefi and UNIXNU\_UNIQUE\_CHIP\_ID are given. The firmware preflight runs scripts/fetch-sheng-dts.py, which builds the firmware device tree that board.toml \[bootimg\] dtb names, and scripts/check-sheng.py reads the firmware checkout from UNIXNU\_UEFI. build-ath12k-wifi.py runs tools/fetch-sources.sh of Ath12kWifi first, which fetches the pinned Linux sources.
- The bringup patch includes sys/proc.h at its exception record: the RELEASE-config fileset reference build compiles the same tree without the DEVELOPMENT block that carried the declaration.
- The xnu-12377 board series includes optional latency hooks for IPC, user exceptions, fault registers and signal exit reasons. build-sheng-source-storage.py links BootLatencyTrace.c and includes its header hashes in the source identity.
- The xnu-12377 board series drops the IPC, user-client, contiguous-allocation and latency-detail trace patches and includes zzzzzzzzz-sheng-unnest-trace.patch, a board hook in log\_unnest\_badness before its rate limit; the latency trace patch keeps only the user-fault hook.
- The runtime merges the signed Wi-Fi service/cache and firmware into the Data addon, preserves stock launchd jobs and Data identity, and packages the bounded IEEE80211 association-event transport.
- Bluetooth and Wi-Fi share one signed launchd cache. The builder preserves existing trust modules and the Data seed, adds the service hashes, and installs the capability library before the executable overlay. Verified firmware downloads are cached after their hash check.
- The device series adds a patch that relaxes the disabled-signal assertion once sheng\_sigp\_recover has run.
- On macos-27.3-26C5035r the touch and keyboard firmware images \(0x5025c bytes\) are placed in \_\_DATA,\_\_firmware. Neither the kernel's \_\_TEXT nor its \_\_DATA\_CONST has room before the first retained kext segment of the macOS collection; native \_\_DATA has 0x9c000 bytes free. \_\_DATA,\_\_const is renamed to \_\_DATA\_CONST by the XNU link.
- The macOS closure \(84 bundles\) excludes AppleOnboardSerial and AppleSMC as on iPadOS and leaves out com.apple.kec.pthread, which the board builds from source. AMFI's \_\_start does not register its policy; the profile names \_amfi\_register\_mac\_policy \(0xfffffe0009840dd4\) as early\_security\_init. Prelink reports 0 unresolved closure references and 0 stubbed functions.
- The Wi-Fi build exports nw\_wifi\_scan\_frequencies and selects the sleep-aware Ath12kWifi source revision.
- macOS packaging drops aks-sls=3 from kernel\_args \(PR \#144\), stages pinned devauth.mbn via scripts/stage-devauth-firmware.py \(PR \#145\), and keeps SoftwareAES sources in build-gop-legacy-display-27.py archive fingerprints \(PR \#150\).
- scripts/prepare-macos-install.py passes --device explicitly to scripts/extract-files.py so shared .cache/firmware symlinks always read the current worktree proprietary-files.txt; default macOS kernel\_args omits autoreset=7200 and verbose lab diagnostics.
- scripts/run-sheng-unattended.sh passes diag=1 alongside autoreset and diag-export when AUTORESET\_SECONDS is set so unattended runs export diagnostics with default board.toml.
- Updated scripts/macos-lab/agent.sh and daemon.sh to prefer /System/Library/Extensions for NativeAdrenoMetal.bundle and Shader Cache.app with /Library/GPUBundles fallback, and aligned board.toml and scripts/gen-board-abi.py with the M4.8/M4.9 macOS 27.3 wiring.
- macOS 27.3 packaging updated for kern.maxvnodes=32768, scripts/gen-board-abi.py relbufinfo notify binding, and sheng-edge-prime-cpu.patch; verified full kernel build and boot on 8 GiB sheng.
- Fixed scripts/package.sh and .github/workflows/package.yml for NativeMetal mainline, 16K/4K page-size codesign propagation, dynamic UniXNU ref matching, macos/27/26/17 targets, and non-dirtying prepare-macos-install.py policy staging.
- Enabled default-on iPadOS 27 Apple ID, unixnu-anisetted, and APNs runtime staging in board.toml alongside NativeMetal packaging and glslang CI toolchain support.
- Refreshed xnu-12377 kern\_exec.c patch context in zzzz-sheng-ipados27-bringup.patch and sheng-startup-failure-log.patch; verified 186/186 macOS 27 and 116/116 iPadOS 27 patches apply cleanly against xnu-12377.121.6.
- Updated scripts/package.sh to invoke scripts/extract-files.py via proprietary-files.txt @fetch when VENDOR\_SOURCE is unset so real SHA-256-verified Touch/Keyboard/Video/Auth firmware is included in CI packages.
- Added --ram &lt;8gb\|12gb\|16gb\|all&gt; to scripts/package.sh \(forwarding UNIXNU\_FIRMWARE\_DEFINES=SHENG\_RAM\_GB=&lt;8\|12\|16&gt; and emitting boot-8gb.img, boot-12gb.img and boot-16gb.img for the three sheng RAM SKUs\).
- scripts/package.sh defaults UNIXNU\_UNIQUE\_CHIP\_ID to public 00000001 when unset \(matching .github/workflows/package.yml\) while honoring env or --unique-chip-id overrides.
- Updated scripts/gen-board-abi.py to emit the 7 IOSurface planar/attribute bindings \(getPlaneOffset/Size/Width/Height/BytesPerRow/BytesPerElement and copyValue\) for macOS 27.3 multi-layer YUV scanout and TransferFunction queries.
- Restored scripts/gen-board-abi.py and board.toml on main to single-layer DPU 9.0 scanout with aks-data-identity=1 default \(aks-data-identity=2 on install confirm\_args\) while retaining strong backlight/planar stubs in scripts/build-gop-legacy-display-27.py for GopFramebuffer static-link compatibility.
- Combined macOS \[payload.install\] confirm\_args into a single space-separated string matching confirm\_titles length.
- scripts/gen-board-abi.py records getMatrix \(slot 308\) and setMatrix \(slot 309\) as macOS IOMobileFramebufferLegacy family roles; the 26C5035r fixture supplies their prototypes and PAC-verified opaque names and no longer carries the superseded opaque308/opaque309 entries. check-dpu9-planar-host.py regenerates 31 methods and 211 names.
- board.toml adds com.apple.iokit.IOAudioFamily and com.apple.driver.AppleUSBAudio to the macOS 27.3 prelink roots and scripts/usb-xhci-26C5035r.json names slot 390 \(isochronousFilterInterrupt\).

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- Device logging confirms the reference/import repair passed corecrypto initialization and reached the native legacy-display constructor. The next failure exposed unrelocated absolute adapter branches. Hardware verifies the branch repair and vnode descriptor repair through OS/SystemCryptex mounting. The final collection still reports two unresolved data references and 24 trap references; later boot validation must be recorded separately.
- Image output depends on the selected ABI audits, firmware and volume policy inputs.

### Next action {#packaging-next_action}

- Attach artifact paths and exact source revisions to the next image build record.

### Evidence {#packaging-evidence}

- `source`: [The standard macOS packaging path prepares missing stock fingerprint TAs before runtime assembly and requires manifest validation. Explicit vendor, optional firmware, check and no-dependency modes keep their existing staging policy.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/package.sh)
- `source`: [The macOS 27.3 xHCI class layout gained method names. Its kernelcache hash, slot targets and diversities are unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/usb-xhci-26C5035r.json)
- `source`: [Enabled dpu-ubwc=2 and log-display=1 in macos-27.3-26C5035r kernel\_args \(900 B &lt; 1000 B\) on branch feat/ubwc-scanout-4.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
- `source`: [Defaults edge-prime-cpu=7 \(rollback -1\), adds lock-free 8-slot seqlock GPU render lease \(250 ms\), pins role &gt;= 3 GPU render threads to Prime CPU 7 bound\_runq \(with safe drain on both sched\_clutch and sched\_edge shutdown\), steers WindowServer \(role == 2\) onto A715 Gold cores \(CPU 3-4\) during active render to prevent Prime preemption, steers UT/BG work onto A510, publishes atomic per-CPU 2-bit role from processor\_state\_update\_&\#123;from\_thread,idle&\#125;\(\) for safe takeover with SCHED\_STIR\_POT preemption, and floors active GPU renderers DF/FG interactivity score in sched\_clutch.c. Patch applies cleanly across the full XNU 12377 series; concurrent seqlock stress verified by check-thermal-policy-host.py.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/patches/xnu-12377/sheng-edge-prime-cpu.patch)
- `source`: [Implementation and configuration described in this section](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/patches/xnu/series)
- `source`: [The 27 archive recipe explicitly selects --lto for the fileset reference. The common builder invalidates stale references and handles LTO link objects; XnuPrelink records the recovered 24A446 ABI identities.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
- `source`: [Historical working-tree observation: sheng b714917c, iPadOS 27.0.1 24A446, boot-prelink-fixed.img: instruction fetch abort at 0xfffffff00dbb4c74 with LR 0xfffffff00b5a3340 in native\_legacy\_display\_allocate. Corecrypto and SourceStorage initialization had completed.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados27-startup-repair-2026-11-02.md)
- `source`: [Historical working-tree observation: 62 prelink regressions pass. The packed kernel has 266 fixed original-function branches \(205 mobile graphics, 51 HID, eight IOSurface, two GPU\), preserved absolute GOT values and no additional native external branch instructions. This is host evidence, not a desktop boot result.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados27-startup-repair-2026-11-02.md)
- `source`: [Historical working-tree observation: sheng b714917c, 24A446: NativeLegacyDisplay and NativeHidInput initialized, APFS mounted the root OS and SystemCryptex, then load\_init\_program stopped with offline scratch Data mount failed: 2. The payload lacked initrd and PackedRAMDisk.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados27-startup-repair-2026-11-02.md)
- `source`: [Historical working-tree observation: Recovered runtime inputs match boot-framepath.img: seed 1bde7901df3acd0e8a14cd89928bedc12c07ef2128c6bce18ffccf3611a666a3 equals the existing data-seed-215g-skipca/data.dbr. The payload includes the original owner trust cache and GPU addon, required ADT placeholders and 870-byte normal arguments without autoreset or data-reset. Checks cover 266 branches, five absolute data symbols and 189 vnode descriptor pointer sites. Local inputs are stored in the ignored UniXNU unixnu.local.toml.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados27-startup-repair-2026-11-02.md)
- `source`: [Historical working-tree observation: The repaired v4 kernel and restored runtime inputs ran to the 120-second auto-reset deadline: log state 2, 61 rounds, zero write errors and no panic. SpringBoard PID 30, backboardd PID 61 and wifid PID 49 are present. The diagnostic image differs from the normal payload only by autoreset=120. Visual presentation was not verified. Two unresolved data imports and 24 trap references remain outside this boot qualification.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados27-startup-repair-2026-11-02.md)
- `source`: [The iPadOS 27 payload runtime prepares IPSW trust modules, source-built GPU/audio addons and explicit first-install Data before kernel compilation. Existing installations reuse the original seed; its content hash and UUID are recorded. The normal board arguments now include the validated persistence, GPU, display and log switches without relying on unixnu.local.toml.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
- `source`: [The package workflow runs zero-config on forks using default platform seed 00000001 \(with aks-data-identity=2 generating per-device AKS identity on first boot\), optional data\_size\_gib override, init\_data=true, and default unixnu/password account when secrets are unset. Pins uefi-sheng f8cd5789f33614fabee0901fbb512b050efbaa58, ShengHidInput 57ad33add7ec79c129c0c657307e009c2f09ff3a, and ShengNovatekTouch 3a7a0be1334fbebaea5081400e2d5481de4a26b4; removes --skip-extract and all stylus code.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/.github/workflows/package.yml)
- `source`: [The iPadOS 27 payload sets two environment variables for iconservicesagent in the launchd service cache.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
- `source`: [Global AppSync scope, on-device signature repair, dynamic kernel trust, native ABI observations and successful host/kernel/payload/boot-image builds with the concurrent backlight sources. Original Data is preserved. The combined image was accepted by fastboot boot on b714917c; desktop and application behavior remain to be observed.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/ipados27-appsync.md)
- `source`: [On macOS the keyboard firmware image is placed in \_\_DATA,\_\_firmware.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-gop-legacy-display-27.py)
- `host`: [The prepared RAM boot preserves Data and encodes its 256 MiB logical FAT in 98732528 bytes.](https://github.com/rponeawa/UniXNU-sheng/blob/d4f97b86b7bcf239f03ab9fe34bfb1f295901400/reports/sheng-macos27-source-lab.json)
  Command: <code>prepare-sheng-gpu-lab.py --preserve-data</code>. Revision: `d4f97b86b7bcf239f03ab9fe34bfb1f295901400`.
- `source`: [The macOS lab restores cached XNU compile records, builds the source-matched Metal bridge, and supports a boot-only build with root\_storage=false.](https://github.com/rponeawa/UniXNU-sheng/blob/ef84485040ae364c91caeeed3a1a342a9b40d89d/.github/workflows/macos-lab.yml)
- `host`: [Probe packaging resolves the LLVM tools through the shared host lookup used by the matching firmware build.](https://github.com/UniXNU/UniXNU-sheng/pull/99)
  Command: <code>python3 scripts/run-local-kernel.py --sdk SDK --tools TOOLCHAIN -- build kernel prelink -D ../UniXNU-sheng --os macos-27 --data-ramdisk installed-data.dbr --skip-preflight</code>. Revision: `ef015993fb686b29d915a64463a4adaf03dbf77e`.
- `host`: [The current ARM64e lab tools and source-built guarded firmware produce a 100921344-byte boot image within the board transport limit. The 256 MiB decoded payload retains the installed Data seed and includes both decoder fixtures.](https://github.com/UniXNU/UniXNU-sheng/commit/9a2ef561f225a440695f4304f608b62f90f208a3)
  Command: <code>python3 scripts/prepare-sheng-gpu-lab.py INPUT OUTPUT --tools TOOLS --plugin PLUGIN --video-fixture HEVC8 --video-fixture-10bit HEVC10 --bluetooth-runtime BLUETOOTH --refresh-payload --uefi UEFI --autoreset 600 --preserve-data</code>. Revision: `9a2ef561f225a440695f4304f608b62f90f208a3`.
- `host`: [The standard release produces a 79413248-byte boot image, a 256 MiB logical payload and a 143835136-byte prelinked kernel. Boot arguments, Data seed and Metal source fingerprint match the manual desktop inputs.](https://github.com/UniXNU/UniXNU-sheng/commit/9890389dd7c7a1ec0f7dcdab62cb979fd2bb0cbe)
  Command: <code>scripts/package.sh --os macos-27</code>. Revision: `9890389dd7c7a1ec0f7dcdab62cb979fd2bb0cbe`.
- `host`: [The CI release produces a 79351808-byte boot image, a 256 MiB logical payload and a 143835136-byte prelinked kernel, and publishes the packaged artifacts.](https://github.com/UniXNU/UniXNU-sheng/actions/runs/43848064083)
  Command: <code>scripts/package.sh --os macos-27 --uefi ../uefi-sheng</code>. Revision: `6a99956461d3808e36ba2047e18cf6083a6dcb82`.
- `device`: [The v0 desktop and reader images passed the runner preflight. Capture sbd840-26c4b6aa6 reached the desktop without input, returned after 204.555 seconds, exported a fresh log through Linux and finished in responsive fastboot. The test preserved Data.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-unattended-desktop.md)
  Command: <code>AUTORESET_SECONDS=180 ADDON=autologin-unlocked-addon.bin scripts/run-sheng-unattended.sh sheng-macos27-desktop.img 420</code>. Revision: `ac5daa1710800d80adc8a385b65e55eb85ad5658`.
- `device`: [Runner commit 4f1dda3: capture s1b88c-bcd3d5c5 on sheng b714917c used EXTRA\_KERNEL\_ARGS=icon-cb=1:2, v0 images, autoreset=180 and diag-export=150. It retained the matching boot 97012673-B5F9-45BF-A180-0223EF7CB77C, returned after 206.982 seconds, retrieved the Linux log in 18.331 seconds and confirmed responsive fastboot.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-unattended-desktop.md)
  Command: <code>EXTRA_KERNEL_ARGS=icon-cb=1:2 AUTORESET_SECONDS=180 scripts/run-sheng-unattended.sh sheng-upstream-39dc6585.img 420</code>. Revision: `4f1dda30cce03e5bd988534bb083b566abad7a11`.
- `device`: [Capture sf0ff4-22d059986 on sheng b714917c collected 56 icon sources and icons.png, boot 8D8D6012-53DA-4C8B-A8FD-FCEF1D52624E. The v0 image returned after 206.938 seconds, Linux retrieval completed in 19.012 seconds and fastboot responded. The GPU rendering source matched main component 26d4902c588d0d0c23993cc4f32ebe9062d5c377.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-unattended-desktop.md)
  Command: <code>AUTORESET_SECONDS=180 scripts/run-sheng-unattended.sh sheng-main-icons-reference.img 420</code>. Revision: `eb7b3c4ff99700a1f0f1483602548eb29444bbed`.
- `device`: [Capture se8d01-1cc2adcce, boot 832CF234-6DC1-42CE-8DE1-E529B70BB950, retained all three Settings camera frames and runtime messages. The v0 image returned after 205.388 seconds; Linux retrieval took 18.696 seconds and fastboot responded.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-unattended-desktop.md)
  Command: <code>CAMERA_FRAME=observations/latest.jpg CAMERA_KEEP_SECONDS='120 150 175' AUTORESET_SECONDS=180 scripts/run-sheng-unattended.sh sheng-coverage-icons.img 420</code>. Revision: `df1b6eb7c085f108b23611baec7c0d625cd30ef0`.
- `host`: [The macOS HID checker passed 5119 checks. The exported toolchain built and prelinked the DEVELOPMENT kernel with initial cover timing publication; the kernel SHA-256 is 7a246e83410c23a60d23427ae85aac56aeb0e6345cc37b59e88495881458972f. The guarded desktop capture and bounded cover-property selection retained ProductID 163.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-cover-input.md)
  Command: <code>macOS cover host checks and guarded v0 desktop capture</code>. Revision: `ac40d6811c15f775371db7d0aa1fccb3f099b8e6`.
- `host`: [The production launch policy check passed. The four lab control files match device revision 4a3945586f915c4891c7465dc727bf9538737da3 used by guarded capture s2fc70-50e43ee32, with enabled SSH, replacement-kernel preparation, bounded cover diagnostics and responsive final fastboot.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-cover-input.md)
  Command: <code>python3 scripts/check-boot-watchdog-policy.py</code>. Revision: `a7489b1662e6ba1753415448c928cb7d7f74ca73`.
- `host`: [One preparation produced a 100450304-byte v0 image with mode 0600, the signed GPU addon, existing-account automatic login, SSH and graphics capture.](https://github.com/UniXNU/UniXNU-sheng/commit/e19928db3e6f49247f21b4593906edfc70750d65)
  Command: <code>python3 scripts/prepare-sheng-gpu-lab.py INPUT.img OUTPUT.img --core CORE --plugin PLUGIN --tools TOOLS --auto-login-user unixnu --password-stdin --capture-graphics --ssh-public-key authorized-key.pub --icon-path settings --icon-dump-cb 4:1 --preserve-data --autoreset 180 &lt; account-password</code>. Revision: `e19928db3e6f49247f21b4593906edfc70750d65`.
- `device`: [Capture sa5ae6-42021120d, boot 50C2AB62-9A9F-40B9-9099-5B9C12872385, reached General Settings with user unixnu, caffeinate and SSH enabled. Shader Cache reported running=false. All atlas pixels matched the reference. Return took 206.224 seconds and Linux retrieval 18.856 seconds; fastboot responded.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-unattended-desktop.md)
  Command: <code>run-sheng-unattended.sh sheng-group2482-icons.img 420</code>. Revision: `e19928db3e6f49247f21b4593906edfc70750d65`.
- `host`: [A 100495360-byte v0 image passed one-pass packaging and guarded capture s3e223-6182b8d69. A740 settled LinearCheap: linear 1.339 ms, optimal 1.048 ms, download 0.889 ms, upload 0.342 ms over eight rounds. All atlas pixels and selected attachment statistics matched the reference; automatic return and Linux retrieval confirmed fastboot.](https://github.com/UniXNU/UniXNU-sheng/commit/64e00e4d90e6455257ed477de703dfd95d25c68b)
  Command: <code>python3 scripts/prepare-sheng-gpu-lab.py INPUT.img OUTPUT.img --core CORE --plugin PLUGIN --tools TOOLS --icon-path settings --icon-dump-cb 4:1 --tiling-cost-check --auto-login-user unixnu --password-stdin --capture-graphics --ssh-public-key authorized-key.pub --preserve-data --autoreset 180 &lt; account-password</code>. Revision: `64e00e4d90e6455257ed477de703dfd95d25c68b`.
- `host`: [Both reference and candidate one-pass v0 images passed signing and packaging with the short comparison timing. A740 reference capture sa9df1-14c2a47f6 completed all four pane requests and settling with the animation, returned after 195.718 seconds, and Linux collection confirmed fastboot after 25.033 seconds.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-unattended-desktop.md)
  Command: <code>python3 scripts/prepare-sheng-gpu-lab.py INPUT.img OUTPUT.img --core CORE --plugin PLUGIN --tools TOOLS --graphics-comparison --autoreset 180 --auto-login-user unixnu --password-stdin --preserve-data &lt; account-password; SERIAL=b714917c READER=LINUX_READER CORE=CORE AUTORESET_SECONDS=180 scripts/run-sheng-unattended.sh OUTPUT.img 420</code>. Revision: `365890c8965e2698100804b41b079b32d3419055`.
- `host`: [The ordered arm64e scene and both signed v0 packages compiled locally. Reference capture sc3cc5-70185657 completed all pane requests and settling with Settings in front of the animation, then returned to fastboot. Candidate sf2a4f-76733c08 restarted WindowServer during the workload; the report command rejected it with status 2.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-unattended-desktop.md)
  Command: <code>python3 scripts/audit-gpu-desktop-comparison.py REFERENCE_CAPTURE CANDIDATE_CAPTURE --output comparison.json</code>. Revision: `fd964ee46eb855543482e2f7261bf49df3d22178`.
- `device`: [Capture s3a6e1-222ad7510d exported the current boot runtime stderr marker for WindowServer PID 171. The ordered sequence completed with PID 171 unchanged and 78 matched GPU pass signatures. The image returned after 195.873 seconds; Linux collection took 24.889 seconds and final fastboot responded.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-unattended-desktop.md)
  Command: <code>scripts/run-sheng-unattended.sh sheng-runtime2507.img 420; scripts/audit-gpu-desktop-comparison.py REFERENCE_CAPTURE CANDIDATE_CAPTURE --output comparison.json</code>. Revision: `60bcf9ebb4413083e625897ff6667c0873be64af`.
- `host`: [The desktop repacker produced an 80887808-byte Android v0 image, with lab files removed, test jobs disabled and runtime output directed to /dev/null. Source review requires uefi-watchdog=1 with autoreset=0 for indefinite takeover of the armed firmware watchdog. The corrected image was flashed to active boot\_a and normal reboot acknowledged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-unattended-desktop.md)
  Command: <code>python3 scripts/repack-sheng-boot.py QUALIFIED.img DESKTOP.img --core CORE --desktop-session --partition-bytes 201326592</code>. Revision: `4d638584fa1fd8959392d386b24a8ff2b545eedf`.
- `host`: [The v0 reader can select the Android OS-version field. The previous-run log is exposed through kern.unixnu\_prev\_log and decoded with read-sheng-log.py --prev. The existing previous-log checker passed with a wrapped slot ring and failed reads.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-sleep-wake.md)
  Command: <code>existing sleep, input, backlight, WN8030, previous-log and target XNU compile checks</code>. Revision: `5d8fedb97a1834db292fdc8f2b09b95c2c9fdb2e`.
- `host`: [Driver and board host checks passed with ASan/UBSan, including scan channels, sleep-aware ages, current scan-result timestamps and association events. The exported ABI check preserves all 24 functions. The complete macOS kernel built and prelinked successfully.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-wifi-wake.md)
  Command: <code>Existing driver lifecycle, cfg80211, supplicant, board scan, association and sleep checks</code>. Revision: `c8f9e6b939c84aa6517aca8f740435fe3d98d846`.
- `host`: [Added patches/xnu-12377/sheng-psci-idle.patch to patches/xnu-12377/series with sleep-hook PoC cache cleaning and updated board.toml reserved low-DRAM DMA page.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/patches/xnu-12377/series)
  Command: <code>python3 scripts/check-sheng-sleep-host.py</code>. Revision: `28894cc75e8a8ea815b7ece6683a3bc674e0b14e`.
- `host`: [Removed ca-free-wakeup=1 from macos-27.3-26C5035r kernel\_args \(875 bytes, &lt;1000 B\).](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 tomllib check on board.toml</code>. Revision: `80f5551caab4f028bbdd38b1ee5640125166fe2b`.
- `host`: [Appended sheng-tmp-dyld-initial-page-workaround.patch \(temporary, scoped to dyld offset 0x120000\) to patches/xnu-12377/series.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/patches/xnu-12377/series)
  Command: <code>git apply --check and patch --dry-run against xnu-12377.121.6 bsd/kern/mach_loader.c</code>. Revision: `5c0e2a72092df81cdc02ebf69f6d40a1204c8bd1`.
- `host`: [Wired IOMobileFramebufferLegacy::protectionBits\(\) ABI/JSON \(slot 367 macOS 26C5035r, slot 263 iPadOS 24A446, NATIVE\_LEGACY\_PROTECTION\_BITS=1\) and weak\_import native\_external\_display\_active clamshell guards in CpuFreqProbe, GpuPowerProbe, and ThermalProbe \(packaging area\). All host suites PASS \(cpufreq panel-off-park 55 checks\). Not run on hardware.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/legacy-display-26C5035r.json)
  Command: <code>python3 scripts/check-cpufreq-snapshot-host.py &amp;&amp; python3 scripts/check-gpu-power-host.py &amp;&amp; python3 scripts/check-thermal-policy-host.py &amp;&amp; python3 scripts/check-thermal-level-host.py</code>. Revision: `548c70c0bf32b0f1f9fb71d986d23272c9f2e4d5`.
- `host`: [Updated macOS 27.3 board.toml text\_fixups with AppPredictionClient entry; packaging layout unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 tomllib check on board.toml</code>. Revision: `732eb51fb83c06f7d7dc0fc62fba09fc4193f0e1`.
- `host`: [Removed log-display=1 from macos-27.3-26C5035r kernel\_args; packaging layout and CI defaults unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 tomllib check on board.toml</code>. Revision: `532d4a8c1ac122cde7fe7522ac2d65428a5789eb`.
- `host`: [Added awdl=1 and als=2 to macos-27.3-26C5035r kernel\_args \(899 bytes\); packaging layout and CI defaults unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 tomllib check on board.toml</code>. Revision: `2407e9e0bd9a35406cc36f6d4cc71a01f91fbded`.
- `host`: [Enabled aks-keybag=1 in macos-27.3-26C5035r kernel\_args \(912 of 1000 bytes\); iPadOS overrides unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 scripts/check-aks-diag-export-host.py &amp;&amp; python3 tomllib check on board.toml</code>. Revision: `7f0c07a38cd81169cc6a79886a826cda2b662197`.
- `host`: [Enabled dpu-vblank=1 in macos-27.3-26C5035r kernel\_args \(925 of 1000 bytes\); verified live on sheng 8GB \(5115/5115 flips/irqs, fault=0, spur=0, mean=4922us, max=9192us, err=0x0, to=0\).](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>fastboot boot boot-8gb-dpu-vblank.img &amp;&amp; ssh sysctl kern.unixnu_disp_diag</code>. Revision: `0dfcbc71a304246a65f9076e6ca19d1c11026d53`.
- `host`: [Expanded owned\_memory\_outside\_reserved to 0xd0000000:0x70000 in board.toml for FastRPC low-DRAM buffers; packaging layout and CI defaults unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 tomllib check on board.toml</code>. Revision: `abfc6515f41bd86db9f3dd34ba9b4d2a3d6b6fef`.
- `host`: [Enabled dp=3 in macos-27.3-26C5035r kernel\_args \(930 of 1000 bytes\) for external DisplayPort UBWC 4.0 scanout; iPadOS overrides and packaging layout unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 scripts/check-sheng-dp-host.py &amp;&amp; python3 tomllib check on board.toml</code>. Revision: `2b4662bca3615c412d73f565cc78d0d57639986e`.
- `host`: [board.toml changed only in adt.product.string \(product-soc-name\); payload and image settings are untouched.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
  Command: <code>python3 scripts/check-gpu-power-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `58f8ebb380fc71c1c2833c94a9a616ba10edb5e5`.
- `host`: [The 26C5035r fixture supplied seven distinct IOSurface bindings. Each null entry was rejected. The 24A446 fixture retained the zero and null fallbacks and did not select the video latch guard.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-dpu9-planar-host.py)
  Command: <code>python3 scripts/check-dpu9-planar-host.py</code>. Revision: `03752e64881af734a1b95e0be012194d6e590186`.
- `host`: [Regenerated 29 methods, 211 names and the original bindings for slots 100 and 471. Missing planar and original bindings were rejected. The 24A446 fixture retained its timeout callback and fallback accessors.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-dpu9-planar-host.py)
  Command: <code>python3 scripts/check-dpu9-planar-host.py</code>. Revision: `4e7314ce8fe6fd7e55b3b89087dbd467bb013993`.
- `host`: [Runtime wrapper and display-override tool compile; simulated staging produced 11 addon entries including ErhaiStatus, LaunchAgent and DisplayProductID-8550 and added the ErhaiStatus CDHash to owner trust. Actual v1.2.0 build verification pending.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-boot-runtime-sheng.py)
  Command: <code>/opt/homebrew/bin/python3.14 -m py_compile scripts/build-boot-runtime-sheng.py scripts/build-display-override.py</code>. Revision: `fb1f16298b656532900c99cb6665e743ceb265d4`.
- `source`: [The status staging wrapper merges build-sheng-rotate-agent.py's Library/ErhaiStatus/sheng-rotated and Library/LaunchAgents/org.erhai.sheng-rotated.plist into the owner addon, rejects a missing agent report, CDHash or plist, appends the agent CDHash to the owner trust bundle, and records rotation\_agent in status-addon.json. image/org.erhai.sheng-rotated.plist runs in the LoginWindow and Aqua sessions.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-boot-runtime-sheng.py)
- `source`: [v1.2.1 adds a device-owned follow-up XNU patch after the core macos-vmm-present-proc-filter.patch: it enlarges hvg\_sysctl.c vmm\_hide and fallback from 256 to 1024 bytes so the 395-byte vmm-hide list is applied whole. The patch is last in patches/xnu-12377/series and applies cleanly to the core-patched hvg\_sysctl.c.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/patches/xnu-12377/sheng-vmm-hide-coverage.patch)
- `source`: [Standalone project migration: ErhaiStatus archive download User-Agent is xiaomipad-6spro-macos-runtime; staging, trust and Data-preservation behavior are unchanged from the v1.2.1 build.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-boot-runtime-sheng.py)
- `source`: [Standalone project/license metadata: runtime wrapper carries SPDX MIT, ErhaiStatus archive User-Agent is xiaomipad-6spro-macos-runtime, and image/org.erhai.status.plist is MIT; staging and trust behavior unchanged from the verified v1.2.1 build.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-boot-runtime-sheng.py)
- `source`: [The XNU patch series now applies sheng-arm64-tlbirange.patch: FEAT\_TLBIRANGE is declared for the SM8550 Cortex-X3/A715/A710/A510 cores and the tlb-rmi assembler extension is enabled at the range TLBI inline asm sites. This replaces per-page/whole-process TLB invalidation for large ranges and madvise reference clearing; adapted from the OnePlus Pad 2 Pro v1.3.0 range-TLBI patch \(upstream PR \#419\). No USB or packaging behavior changes.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/patches/xnu-12377/series)
- `source`: [Packaging input change: one GPU boot argument \(gpu-dcvs-display-wake=2\) in the macOS-27.3 kernel arguments; build scripts and runtime staging are unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/board.toml)
- `source`: [New addon tool build-sheng-osk.py compiles and ad-hoc signs sheng-osk and ShengTouchKeyboard.app at 16 KiB pages with the reference's restricted entitlements, and stages them under Library/ErhaiStatus and Library/Input Methods plus two LoginWindow/Aqua LaunchAgents. build-boot-runtime-sheng.py validate\_osk\(\) requires both signed CDHashes in the owner trust list, checks the staged files and records OSK paths/CDHashes in status-addon.json. Kernel and existing addon contents are unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-sheng-osk.py)
- `source`: [The XNU series adds a default-off daemon E-core placement patch; no packaging input or default boot argument changes. NativeMetal pin \#92 is covered under configuration.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/patches/xnu-12377/series)

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- Serial or framebuffer diagnostics, panic region, boot checkpoints and a recovery path.

### Configuration {#diagnostics-configuration}

- boot-progress=2 enables checkpoints; source and image revisions accompany every log.
- On the iPadOS 27 native source path, log=1 plus boot-ui-trace=1 starts a separate process-capture worker. boot-ui-focus3=chronod adds the display-query client to backboardd and SpringBoard on iOS, and WindowServer and Finder on macOS. Arm64e return-address PAC is stripped for diagnostic stacks.

### Procedure {#diagnostics-procedure}

- Run the existing check for the changed area and keep its command, output and input revision.
- Record the last completed checkpoint and the first failing operation; link the captured output.

### Development findings {#diagnostics-findings}

- Added package/tests/sheng\_ext\_display\_reg\_host.cpp and check-sheng-dp-host.py assertions verifying deferred ShengExternalDisplay registration, /arm-io/dispext0 gIODTPlane attach/detach symmetry, concurrent boot hotplug, and dp-always-reg=1 override under ASan/UBSan.
- prepare-macos-install.py resolves UniXNU through board.toml and uses the configured preserved Data seed. The CLI parser and installation argument parser have distinct names.
- The icon probe reads System Settings sidebar entries and their extension bundle icon configurations, compares NSWorkspace and asynchronous IconServices requests, and records 24-point and 128-point source pixels. The lab captures System Settings events and the user icon service launchd state. The graphics comparison closes restored GUI applications, repeats the same settings panes beside the fixed animation, and captures two WindowServer process samples with background shader priming paused. Manual inspection opens General settings and captures four process samples while keeping the desktop active.
- The macOS power callback logs installation, advertised PSCI operations and returned transition calls. A sheng shutdown capture completed Data unmount and driver quiescence before Halt/Restart Timed Out; registration addresses the absent platform callback.
- storage-probe=1 writes synchronous startup checkpoints to the spare UFS log blocks. Separate rings retain the bootstrap and PID 1 paths through BSD initialization, bootstrap completion and launchd execution. Records include sequence, PID, thread, build tag, stage, counters, virtual timer, DAIF, pending interrupt and caller. The reader exports startup-checkpoints.txt and the latest startup-checkpoint.txt, filtered by the expected build tag.
- The macOS lab exported 72721568 bytes through the Linux reader and returned to command-responsive fastboot. The clock probe records CNTFRQ, counter deltas and Darwin clock deltas around a one-second sleep.
- cycle.json records acknowledgement, elapsed test and reader time, exit status and the final fastboot command response. The six-minute scene covers the 120-second export budget.
- The lab agent clears Finder and System Settings saved-window state before priming, then runs the same numeric, paired-throughput and animation sequence after the current boot reports complete whole-system priming. The watchdog timeout is 30000 ms, with kernel pings every 10 s.
- With diag=1 or gpu-trace=1, timing.log records per-encoder timings and command buffers taking at least 8 ms, bounded to 512 KiB. runtime-policy.log records actual device policy, float controls and runtime path checks, bounded to 256 KiB. Both files are exported from the system shader-cache directory.
- The macOS process sampler targets WindowServer and Finder. Exported diagnostics include the macOS frame trace, build-specific priming checkpoints, lab logs and two screenshots. Bounded text captures retain their latest records.
- kern.unixnu\_diag\_request requests one export when diag=1. kern.unixnu\_diag\_status reports pending, running, completed or an error; the root lab job waits for completion before rebooting.
- The lab agent accepts a complete whole-system priming pass from the current boot before starting its fixed animation. Saved-window preferences disable restoration for subsequent controlled runs. Diagnostic export starts while the animation is active.
- The reset timer uses the raw hardware counter and its frequency. Diagnostic Mach intervals use the macOS timebase; GPU hardware timestamps retain their own clock domain.
- A Linux reader cycle on this device retrieved the existing macOS log and returned to fastboot using rebootbl. The reader accesses the reserved log blocks without mounting userdata.
- Digitizer diagnostics retain the usage-page and usage properties while reading them; a host property-replacement fixture passed with ASan and UBSan.
- The keyboard service retains failed frame interrupts for retry, limits each drain to 16 frames and reloads firmware after three communication failures with backoff. check-keyboard-service-host.py covers scheduling and check-keyboard-cover-host.py exercises the actual HID device against synchronous host stubs. These checks do not establish device recovery or charging behavior.
- The hang check retains the CP snapshot taken before GPU recovery until the next hang. The \[gpu stall\] taken at hang row identifies it; far found and far base report candidate low-word matches in the stalled job command buffers. A new snapshot clears the old fault search. These diagnostics do not fix the fault. Metal batch-end trace field d reports encode-thread CPU microseconds, and TUC reports Turnip BO cache activity.
- \[video vt log\] holds the VideoToolbox host's last 64 diagnostic lines, oldest first \(a session's codec and size, its first frame's flags and output order, the capture layout, failed stages\).
- log-video=1 prints \[video\] \(the VPU's state\), \[video vt\] \(the VideoToolbox transport and host: opens, messages, sessions, frames in and out, errors\) and \[video media\] \(the decoder device: sessions opened and closed, source changes, unsupported streams, firmware failures and the last error, buffers queued, pictures returned\). A ring switch that timed out records CP\_CONTEXT\_SWITCH\_CNTL and the two rings in its \[gpu switch timeout\] row.
- \[gpu dcvs why\] rests= counts the pauses the governor saw; 0 over a run with pauses means every idle window was taken as work.
- \[gpu switch timeout\] keeps the CP state \(the \[gpu stall\] words and the ring progress words\) of the first two ring switches the CP never finished.
- \[map met\] follows \[map fails\]: what the last refused GPU mapping asked \(address, bytes, 'again' where its handle was mapped already\) and the mapping at or past that address. A kernel memory allocation that fails prints a kmem\_alloc line in the message stream: size, flags, result, the free, reserved and wired page counts, the kernel map's bounds and its ranges. \[memory outside\] gives the pages the kernel adopted and left; \[gpu bring-up\] keeps the GPU probe's rows in the order they were set with its stage and the first failed kernel allocation; \[touch cost\] counts the touch thread's interrupts, wakes, reads and their time; \[cmdline\] shows what the kernel parses. autoreset marks the bootloader cell and arms the hypervisor watchdog as the first thing after the scheduler starts.
- Every slot has a \[cmdline\] row: the length of the command line the kernel parses, whether autoreset parses, and its last 80 characters.
- diag=1 keeps the normal board rows and the message stream and adds \[diag msgs\], the latency lines of the kernel messages new in each round. Every slot has \[log round\] \(last, longest and slowest step of a round\); a watch thread reports a round running over 10 s, and the panic flush names the step a round was in and marks a panic that left no text. New rows: \[gpu jobs\]/\[gpu long\]/\[gpu slow\], \[gpu kick\], \[gpu pool views\], \[edge queued\], \[cs sha\]. Not yet run on hardware.
- macOS 27.3: gpu-bundle-system=1 \(the Metal plugin only through a union over /System/Library/Extensions, /Library/GPUBundles covered\) left WindowServer without a Metal device: IOGPU's trusted-bundle check refuses the plugin there, WindowServer aborted in WSSystemCanCompositeWithMetal \(run64\). It stays off.
- With log-power=1 the boot log has a \[pmic rtc\] row: the PMK8550 real-time clock's control register and seconds counter, read only. The counter runs but is not wall time, and the system has no real-time clock service yet; the calendar starts one day before the kernel build date until the network time arrives.
- The macOS 27.3 override of board.toml keeps the Bluetooth runtime tool with target macos27 and adds bluetooth=1 to the kernel arguments \(864 bytes\); the iPadOS settings are unchanged.
- With log-power=1 the boot log has \[pmic chg\] rows: the charger PMIC's boost, charger, DC-DC, battery interface, USB input, Type-C and misc pages, registers 06 to 0d and 40 to 47, read through the arbiter's observer channel. The \[fb centre\] row prints the centre pixel of half-float frames in thousandths.
- With boot-ui-trace=1 each boot log slot has a \[kernel cpu\] section: the CPU time of all kernel threads in the last 10 s and the eight threads that used the most, by name. On macOS 27.3 under memory pressure it showed VM\_swapout and VM\_cswap\_trigger at 12 s of CPU per 10 s.
- The boot log K row shows the keyboard cover stage, boot ROM states, frames, reports, attach and hall state, I2C failures and the HID device counters; scripts/check-wn8030-host.py tests the controller codec.
- HidInputProbe logs \[hid\] digitizer usage pair published at +N ms each time it restores the pair.
- The device cache-only export contains five files and confirms identical parser, system-path and Data-path bytes with the packed cache as an exact prefix plus 55 stale bytes. GENI retains failed IRQ status for bounded error reports.
- A published parser-input snapshot triggers one cache-only export to the reserved diagnostic region. The export contains the immutable input, both fixed cache paths and the loader log, without starting GPU or latency capture.
- The shared bypass register fixture covers UART14 joining the touch bank with 64-bit physical DMA addresses and preserves the touch stream.
- A source implementation, a host check and a device observation establish different completion levels.
- Keep an unresolved cause explicit and record the next measurement that can distinguish it.
- The UFS log carries \[adsp\], \[qrtr\], \[battery\], \[battery-raw\] and \[charger\] lines for the DSP, the IPC router and the charger.
- BatteryProbe starts the battery with adsp=2, so the \[battery\] and \[charger\] lines appear on every DSP image; a missing \[battery\] line on such an image means battery=0 or a failed start.
- Host checks for the ADSP path: check-adsp-host.py, check-modem-fw-host.py, check-qrtr-host.py and check-battery-host.py.
- The log carries \[audio\], \[amps\], \[audio-glink\], \[audio-buffer\], \[mic\] and \[mic regs\] for the audio path, and \[gpu wptr\] for fenced GPU write pointer writes.
- GPU memory rows: \[vm map\], \[vm unmap\], \[vm kinds\] \(time per owned map, fast and full import, unmap by page and by ASID\) and \[bo memory\]. Governor rows: \[cpu gov\] with boost and frame-floor counts, \[cpu throttle\] and \[gpu dcvs\] with touch and wake boosts. \[touch doze\] counts the doze requests sent to the touch controller, the refused ones and the frames read after the last request. Display rows \(dpu=2 or 3, dpu-scanout\): \[dpu vig0\], \[dpu vig1\], \[dpu ctl0\], \[swap surfaces\], \[direct scanout\] and \[dpu smmu\].
- The 23F84 branch lock and source-driver report describe different stages: unixnu.lock covers the selected minimal build, while reports/ipados26-source-drivers.json records separate public-family compile inputs, object hashes, warning counts and unresolved imports. Neither report qualifies source-driver device execution.
- unixnu.lock records the sm8550 source at the same commit as feeds.toml; fetch rewrites it, so a hand edit and a fetch must agree.
- scripts/check-sheng.py reads the firmware checkout from UNIXNU\_UEFI, which the firmware step of unixnu sets for its preflight scripts.
- The direct scanout log labels native\_legacy\_direct\[12\] as waits&gt;=250ms. This counter records a slow GPU wait; direct display retries busy queries and keeps the current frame until completion or swap cancellation.
- kernel.latency.bin pairs IPC send attempts and receive completions by message cookie, records user exception registers, accepted GPU frequency votes and touch coordinates, and exports a bounded LAT1 ring before filesystem logs. Events 61-63 expose encoding batch waits, frontend phases and render-thread identities; client samples mark the selected render thread with state 0x1000, and CPU process names follow xpcproxy exec. The exporter prioritizes the complete backboardd frames.trace before optional CPU reports; framework files, unified logs, shader inventories and images are excluded.
- Detailed capture records slow encoding operations, callback and destructor identities, outgoing IPC/reply ports, blocked-thread user/kernel stacks and Mach service peers. Faults retain registers, bounded worker-read stacks and image UUIDs; signal exits include reason descriptions. gpu-perf=1 enables the 19-counter A7XX BR plan with selector, reset and preemption validity. The source-storage archive includes the latency capture object.
- LAT1 separates 32768 fault/identity records from 491519 ordinary events and one coverage summary. IPC keeps traced requests, matching receives and tracked replies, with unmatched or ambiguous traffic counted. Tracking tables are allocated when capture starts and do not occupy linked kernel data. Pending display queries retain state changes, a 100 ms heartbeat and omitted counts. Idle runtime stages and duplicate generic IOKit/GPU/IPC streams are excluded before recording. Fast unannounced resource spans below 250 microseconds are omitted; paired callback spans remain. Dispatch task tracing uses the optional introspection SPI.
- The latency capture keeps only seven-issue evidence: the backboardd frame trace, kernel GPU submission and display records, large GPU allocations, CPU occupancy and process CPU time, 4 ms samples of the render server's render, encode and completion threads and SpringBoard's main thread, blocked-thread waits, faults with exit reasons, shared-region unnests with kernel and user callers, and touch report times that bound the analysed windows. Mach message flow, user-client calls, contiguous allocations, per-contact touch records and dispatch points are not collected, and their xnu hooks are removed from the series. The export reads the sampler rings at their allocated sizes.
- scripts/sheng-latency-report.py prints the acceptance figures of a capture inside touch windows: frame intervals, large allocations, full-screen pass times, slow completions, encode thread priority and run-queue share, client crashes and Metal refusal texts.
- shots=&lt;s&gt; adds bursts of six quarter-resolution screenshots 50 ms apart, one burst every 10 s, as screen-&lt;s&gt;-&lt;index&gt;.bgrx; they are compared by code with a system memory reference tile by tile. With SHENG\_GPU\_TRACE the render server's Turnip sends its GMEM passes \(36\), transfers between tile memory and memory \(37\) and attachments \(44\) to the GPU trace, decoded by decode-gpu-trace.py.
- Disabled GPU/display groups skip collection, formatting and register reads. Wi-Fi fixtures cover native control, association events, RX batching, DMA capacity, cache serialization and VFS firmware reads.
- check-bluetooth-runtime.py validates the actual packed runtime, signatures, firmware, launchd jobs, preserved trust modules and Data seed. The bluetooth-runtime boot row records library and executable mount stages.
- Cache-loader capture uses the log writer's relative boot time and requires cache-log=1. On a 24A446 launchd cache failure this flag also records the parser input length, head, trailer and complete FNV-1a hash through bounded copyin reads. Bluetooth allocation failures emit one cached selection row without rescanning MMIO.
- The \[usb\] rows report QcomDwc3 state from native\_usb\_stats. The boot log allocates its large buffers at run time, including the 128 KiB message ring, because the kernel's \_\_DATA has no room with the USB stacks prelinked.
- UFS log version 5 writes per 2 s round only the used blocks of the text slot, the message-area blocks that new kernel messages reached, and the header. The message area is a ring of the message stream \(msg\_mode 1, msg\_head bytes appended\); the panic flush and diag=1 write the linear form \(msg\_mode 0\). read-sheng-log.py decodes versions 1 to 5, and check-boot-log-host.py covers wrap, quiet rounds, a replaced kernel ring and a failed write.
- The \[data\] DIO row reports Data disk requests \(count, MiB, time, lock wait, longest\), synchronize calls, the store window's UFS commands, the command slots \(in use, peak, waits\) and the root window reads with their transport and integrity check time.
- package/linux-log/ufsbench.c is a static aarch64 Linux program without libc: O\_DIRECT reads of a fixed-seed sequence of offsets at queue depths of forked processes, one line per test with IOPS, MB/s, mean, p50, p99 and longest latency.
- The \[gpu vm fail\] row reports GPU address spaces taken out of use \(count, the last one's status, the source line of the check in NativeAdrenoVm.cpp and whether it was a process's\), and \[gpu global fault\] the SMMU's global fault status seen by such a check and cleared at a recovery. The \[video fw\] and \[video fw error\] rows hold the video firmware's messages with log-video=1.
- The \[gpu stall\] ib2 row reports the search of a stalled job's IB1s for the IB2 address the GPU thread stopped in: how many CP\_INDIRECT\_BUFFER packets name it, the first one's IB1, offset and words, and how much was read.
- The persistent boot log records App Cryptex mount stage/status and HCI discovery commands \(sent, replies, status\), with classic, legacy LE and extended LE report counts. The counters distinguish an absent scan request, controller refusal and received reports; they do not establish radio discovery by themselves.
- Existing scan, scan-result, scan-policy, association, exported-ABI and sleep host checks exercise the wake/network integration.
- package/BootWatchdogPolicy.c adds gpu-owned-coherent=1 to the macOS built-in arguments \(the GPU area gives the reason\), so the 972-byte macOS command line in board.toml keeps its room for run arguments.
- kern.unixnu\_fairplay\_diag \(BootDiagExport.c, FairPlayDiagExport.h\) reports SoftwareAES registration, the uses of the 0x899 FairPlay and 0x8a4 nonce keys, the uses and last value of unsupported key selectors, vmm-hide hits and the effective vmm-hide list. The macOS built-in arguments \(BootWatchdogPolicy.c\) set vmm-hide=adid,fairplayd,fairplaydeviceidentityd,akd; the command line overrides them. On a 12 GiB sheng with macOS 27.3 and the matching UniXNU changes \(SoftwareAES selector 0x899, FairPlayIOKit prelinked, the vmm-present process filter\), the export read fairplay\_0x899\_uses=1 and last\_unsupported\_selector=0x89c, fairplayd kept running, akd reported that Anisette succeeded, AuthKit error -43004 no longer appeared and Apple ID sign-in completed. BAA still fails: SecKeyCreateRandomKey cannot create a SEP key \(-26275\). iCloud Keychain does not join the account: the software keybag has no local passcode, IDMS answers 401 and the device's machine ID is not on the account's list.
- Verbose macOS diagnostics \(diag, diag-export, gpu-trace, log-\*\) are opt-in rather than enabled in default board.toml kernel\_args; scripts/prepare-macos-install.py explicitly scopes firmware extraction to the current device tree.
- scripts/run-sheng-unattended.sh passes diag=1 alongside autoreset and diag-export when AUTORESET\_SECONDS is set so unattended runs export diagnostics even when default board.toml omits diag=1.
- Added phase1-obs=1 gated OBS-3, OBS-5, OPT-PF, OPT-E1, SnapshotPin and \[mem\] RAM/VM telemetry exports in BootDiagExport.c, BootLatencyFiles.h and BootLog.c \(static tables in \_\_DATA\_CONST\), and replaced top XNU entry probe bars with bottom-right 24x24 blue/magenta squares in scripts/patch-xnu-entry-probe.py.
- package/BootDiagExport.c hardens export lifecycle and package/BootLatencyFiles.h extends crash capture and R4 Chrome/ShaderCache/NativeMetal telemetry collection.
- kern.unixnu\_cpufreq and kern.unixnu\_cpufreq\_lut copy bounded cached data without live MMIO or storage access. The production host suite covers ten scenarios and the LUT ABI v2 decoder. Private cf2/sc2 captures are summarized as development observations, not published revision-qualified device evidence.
- The cached CPU text export adds L3 vote/LUT bounds and mem\_bcm readiness, tier, vote units and send counters. Existing ten-scenario host-suite results belong to the preceding PR revision; the newly submitted CPU/thermal version was not rerun through that suite. The user reported a successful build and boot, without a revision-qualified device capture supplied in this submission.
- BCM requests retain the shared apps-SMMU lock across a delayed completion; only the governor thread reclaims ownership. Confirmed completion publishes the saved target tier/votes and increments sends before releasing ownership. The governor reconciles the confirmed tier before choosing a new target. Host regressions cover blocked competing ownership, incomplete commands, late completion and tier-zero release. A permanently stalled request keeps shared clients blocked; device recovery qualification remains outstanding.
- Ported FairPlayIdentity, AksDiagExport, DtMissExport, FpCallExport, FairPlayDiagExport, expanded vmm-hide policy, persistent /private/var/.unixnu-aks-identity-v1 safeguard, pre-launchd display barrier, and sanitized helper scripts.
- Kept com.apple.familycircled enabled under lite=1 in BootWatchdogPolicy.c for iCloud Settings while preserving com.apple.adid and com.apple.fairplayd.A2 suppression.
- Updated package/TouchProbe.cpp TDDI wake recovery to use touch\_doze\_contact\(&amp;doze, ...\) so source-driver builds compile cleanly with TouchDoze.h.
- Updated AudioProbe.cpp setupShared\(\) lambda capture to \[=\] for 16 KiB PAGE\_SIZE -Werror compatibility.
- Updated unixnu.lock sm8550 feed pin to 507be685956d for SM8550 DPU 9.0 catalog headers.
- package/BootLog.c guards the 4 KiB cs\_native4k\_\* derived-hash telemetry declarations and output rows out of 16 KiB kernel builds so static arm64e links succeed when CONFIG\_XNU\_NATIVE\_CS\_HASH\_CACHE=n.
- BootDiagExport.c guards macOS-only FairPlay/SoftwareAES, DT-miss, and FairPlay user-client telemetry sysctls under XNU\_TARGET\_OS\_OSX so iPadOS 27 arm64e static links have no undefined macOS patch symbols.
- Removed stylus diagnostic fields from BootDiagExport.c and updated linux-log/linux-ref boot builders to emit Android boot header v4.
- Added hw.unixnu\_dpu\_ubwc\_scanout sysctl in BootDiagExport.c, \[dpu9 ubwc\] telemetry row in BootLog.c, and mainline UBWC 4.0/4.3 host assertions in package/tests/sheng\_dpu9\_backend\_host.cpp.
- Updated package/tests/sheng\_dpu9\_backend\_host.cpp to verify OPT-E1 fence delegation, MDSS\_UBWC\_CTRL\_2=2, and full SSPP\_SRC\_IMG\_SIZE.
- Added kernel\_stack\_pages=2 \(32 KiB stacks, unixnu\_kernel\_stack\_shift=15\) to macOS PE\_builtin\_boot\_args in package/BootWatchdogPolicy.c after IMG\_6638 showed deep APFS -&gt; IOStorageFamily -&gt; NativeRamBlock -&gt; ShengUfs \(hostRead4k 304 B -&gt; hostScsiAwait -&gt; hostAwait\) leaving 672 B below an 848 B ARM64 exception save frame on a 16 KiB stack.
- Added package/CameraProbe.cpp \(gated by cam=1\) and weak call in LegacyDisplayProbe.cpp; diagnostics logging is unchanged.
- Updated QcomCamera to 9b42272 \(aligned sensor reset delays, link frequencies, and default exposure/gain\) and wired pure-kernel Virtual UVC 1.1 \(build-sheng-uvc.py, usb-uvc-26C5035r.json, ShengVirtualUvc.cpp, default-on macOS CameraProbe.cpp, cameracaptured re-enabled on macOS in BootWatchdogPolicy.c, policy host tests updated\); existing subsystems are unchanged.
- boot\_reset\_arm\(\) now gates boot\_reset\_mark\_bootloader\(\) on autoreset \!= 0 so default macOS boots with uefi-watchdog=1 do not persist PMIC SDAM 0x48=2 \(bootloader\) across power-off.
- Wired opt-in aks-keybag=1 and passcode-reset=1 board callbacks \(lock, clock, scratch, copyin, dual-slot persistence via NativeKeyStoreKeybagFile.h, and heap-buffered load from native\_aks\_opened\) in package/KeyStoreProbe.cpp and enabled aks-keybag=1 in macos-27.3-26C5035r board.toml \(iPadOS overrides unchanged\).
- Exported read-only kern.unixnu\_als\_diag sysctl in package/BootDiagExport.c dumping native\_als\_stats, native\_qrtr\_stats, native\_qrtr\_text, native\_tftp\_stats, and native\_fastrpc\_stats via weak\_import hooks.
- Updated unixnu.lock sm8550 pin to e595ea04228e and expanded package/tests/sheng\_dpu9\_backend\_host.cpp + package/tests/sheng\_dp\_pipe\_host.cpp under ASan/UBSan to verify ABI v2 4-layer default, src\_split staging, SmartDMA REC1, CTL\_LAYER\_EXT4, DMA4/5 release, split QSEED4/CSC10, UBWC data+meta W1C, 16 slots, and 3-stage scanout-busy.
- Restored unixnu.lock sm8550 pin to 507be685956d and package/tests/&\#123;sheng\_dpu9\_backend\_host,sheng\_dp\_pipe\_host&\#125;.cpp to single-layer baseline on main \(both host tests PASS\); multi-layer backend and tests preserved on branch feat/dpu-multilayer.
- Added scripts/check-companion-pins.py verifying configs/companion-pins.toml 40-hex SHAs, feeds.toml/unixnu.lock sm8550 agreement, and package.yml/macos-lab.yml tag/main/branch/override resolution.
- Exported \[dpu9\], \[dpu9 ubwc\], \[dpu9 hw\], and \[dpu9 layers\] telemetry in package/BootDiagExport.c kern.unixnu\_disp\_diag on branch feat/sheng-dpu4-latest.
- Merged UniXNU-sheng\#346 exporting native\_aks\_per\_user\_enabled\(\), native\_aks\_caller\_uid\(\), and native\_aks\_caller\_is\_lastatus\(\) in package/KeyStoreProbe.cpp for Touch ID BioUnlock/per-user keybags, and lock-screen power-button sleep via native\_aks\_keybag\_locked\_fast\(\) in package/ButtonProbe.cpp; updated scripts/check-wifi-association.py and package/tests/sheng\_uvc\_host.cpp for Ath12kWifi\#28 and QcomCamera\#1 BT.709.
- Updated package/tests/fingerprint\_\*\_host.c and scripts/check-fingerprint-app-host.py to include from drivers/NativeTouchID submodule.
- Bumped drivers/NativeTouchID to efd6177d \(PR \#1 removing legacy standalone fingerprint app/PAM/installer files\) and trimmed scripts/build-fingerprint-app.py and scripts/check-fingerprint-app-host.py to native Mesa Touch ID \(sheng-biometricd\) only.
- Updated package/tests/sheng\_dpu9\_backend\_host.cpp defaultMaxLayers assertion to 3 layers.
- Updated ShengDpu9Backend, video, and drag host test assertions back to 4 default layers \(native\_dpu::kMaxLayers\).
- Added QcomPMGR sleep audit counters and power/sleep diagnostics in BootDiagExport, WifiProbe, AudioProbe, BluetoothProbe, KeyboardProbe, UsbProbe, VideoProbe, CpuFreqProbe and the panel/sleep host checks; host checks pass.
- ButtonProbe.cpp reuses the existing native\_backlight\_bl\_en and native\_legacy\_panel\_off telemetry to distinguish a dark panel; no diagnostic export fields or formats change.
- kern.unixnu\_als\_diag includes cct/cct-data/cct-raw rows and extended als-hid counters \(cct, cin, ctx\) for the QSH cct\_front color-temperature sensor and colored ALS HID events; kern.unixnu\_disp\_diag adds \[dpu9 color\] and kern.unixnu\_dpu9\_pcc\_gamma/mask sysctls for the DPU9 PCC pipeline.
- package/WifiNet.cpp, package/ShengEthernet.cpp, and scripts/build-ath12k-wifi.py wire macOS 802.1X Enterprise association, eapolclient access, and PMK handoff with host association tests in scripts/check-wifi-association.py.
- package/BootDiagExport.c restricts kern.unixnu\_usb\_diag to root \(uid == 0, returning EPERM otherwise\) because qcom\_dwc3\_format\_diag exposes xHCI DMA addresses and TRBs.
- scripts/check-screenshot-host.py compiles and runs the portable chord test \(100 checks, ASan/UBSan\), checks ButtonProbe/ShengButtons/SourceStorage and builder wiring, the sheng ScreenshotKeys watcher, desktop Shift-Command-3 injection and the locked-screen keyboard toggle, and asserts 976/1000 args, 7/32 fixups and no screenshot boot argument. scripts/check-sheng-osk-host.py now expects the sheng watcher and no reference ErhaiButtons lookups; check-log-formats.py counts 223 literal IOLog calls.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- Source references in this record describe implemented behavior. Host and device status require their respective evidence entries.

### Next action {#diagnostics-next_action}

- Add captured host or device evidence when repeating a checkpoint on a known image.

### Evidence {#diagnostics-evidence}

- `host`: [The wiring check follows kDpuSlots to the 16-slot definition in the pinned ShengUfs SmmuTakeover.h. The host suite passed in C and C++ with both display-related submodules present.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-sheng-dp-host.py)
  Command: <code>python3 scripts/check-sheng-dp-host.py</code>. Revision: `eb6bb8d1b1c6c12304cb34e8850743cdbb0cfa5b`.
- `source`: [A network-free package.sh fixture checks the order of firmware preparation, cache reuse, missing or invalid inputs and forwarded options against the production staging script. Enrollment still requires device testing.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-fingerprint-package.py)
- `source`: [Pen discovery uses the existing touch-pen setting. The dock address callback adds no address logging or diagnostics interface.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BluetoothProbe.cpp)
- `source`: [The host policy fixture covers repeated missing connector samples, the missing-value sentinel, the 55 C release boundary, a missing pack sample, a stricter pack limit and disconnect.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/charge_thermal_host.c)
- `source`: [kern.unixnu\_usb\_diag returns the text of qcom\_dwc3\_format\_diag\(\) \(roles, controller registers, interrupter progress, first failed transfers\). It returns ENOTSUP with a driver that has no such function.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BootDiagExport.c)
- `source`: [The capture probe still requests 200 periods. With the 2 ms macOS microphone default each full period carries 192 bytes. Inspect capture st, status and back via sysctl kern.unixnu\_mic\_diag.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/AudioProbe.cpp)
- `host`: [Linux with ASan and UBSan passed 330 DP core checks each in C11 and C++17, 797 pipe checks and the DPU9 backend suite. The pipe model exercises DMA to VIG transitions, split coordinates, linear and UBWC sources, busy panel pipes, undersized buffers and stop with a scaled frame active. Combining with \#316 and its pinned submodule check raised the core total to 359 per language.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-sheng-dp-pipe-host.py)
  Command: <code>python3 scripts/check-sheng-dp-host.py &amp;&amp; python3 scripts/check-sheng-dp-pipe-host.py &amp;&amp; python3 scripts/check-dpu9-backend-host.py</code>. Revision: `cca54eb93923876ca3c16b1322766aec10234d26`.
- `source`: [Implementation and configuration described in this section](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/read-sheng-log.py)
- `host`: [151 rounds over 2254981 stream bytes write 635 message blocks; a quiet round writes none, a failed write is retried by the next round, a replaced kernel ring restarts the stream once, and read-sheng-log.py returns the newest 131072 bytes and every slot. The kernel arm64e command compiles BootLog.c.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-boot-log-host.py)
  Command: <code>python3 scripts/check-boot-log-host.py</code>. Revision: `2a7187d270fdb20244353e7b949e60fdb5cc960a`.
- `source`: [CLI1 header flag 1 identifies exact user-mode samples with the interrupting CPU ID in the wait field. The target CPU records its own timestamp, PC, LR and FP. CPF1 records the policy vote and EPSS domain state per governor window.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BootUiTraceProbe.c)
- `host`: [The shared sampler retains the three expected return addresses for a blocked thread. The regression covers the TH\_WAIT \| TH\_RUN transition observed in boot 6ba5a54e, terminating threads, missing or out-of-stack saved state and a wrapping frame address.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-boot-ui-trace.py)
  Command: <code>python3 scripts/check-boot-ui-trace.py</code>. Revision: `571fcc972a4ea3e8c402183ba98a0a8f67a4750a`.
- `source`: [With cs-profile=1, exact cross-calls target the SpringBoard main thread. The trace includes Mach wait durations and destinations, per-core PMU availability, EL0 instructions and cycles, and sampler time.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/sheng-springboard-profile.py)
- `host`: [The signed numeric, native-control and scene tools are packaged with timed return, system logs and command-responsive fastboot checks.](https://github.com/rponeawa/UniXNU-sheng/blob/d4f97b86b7bcf239f03ab9fe34bfb1f295901400/reports/sheng-macos27-source-lab.json)
  Command: <code>prepare-sheng-gpu-lab.py --preserve-data</code>. Revision: `d4f97b86b7bcf239f03ab9fe34bfb1f295901400`.
- `device`: [The macOS lab exported 72721568 bytes through the Linux reader and returned to command-responsive fastboot. The clock probe records CNTFRQ, counter deltas and Darwin clock deltas around a one-second sleep.](https://github.com/rponeawa/UniXNU-sheng/blob/ef84485040ae364c91caeeed3a1a342a9b40d89d/reports/sheng-macos27-first-boot.json)
  Command: <code>scripts/run-sheng-unattended.sh sheng-macos27-inherited-prime.img 7500</code>. Revision: `c30fec292042b44537bf764468e6a15d658f21b6`.
- `device`: [With Xcode 26.6 tools, all three source-built kernels reached Data disk initialization and returned through the watchdog after approximately 80 seconds. GPU-only and combined CPU/GPU reference selections reproduced the stall; cause undetermined.](https://github.com/rponeawa/UniXNU-sheng/blob/788684be43e74755367a7d646ba39fed2d11a11e/reports/sheng-macos27-startup-comparison.json)
  Command: <code>SERIAL=SERIAL READER=reader.img OUT=capture scripts/run-sheng-unattended.sh boot.img 7500</code>. Revision: `a35cbc41487da1720147bea1fc887fb714a26ed8`.
- `host`: [The entry-probe build uses the shared LLVM lookup; the selected component lock resolves in the local macOS kernel and firmware builds.](https://github.com/UniXNU/UniXNU-sheng/pull/99)
  Command: <code>python3 scripts/run-local-kernel.py --sdk SDK --tools TOOLCHAIN -- build kernel prelink -D ../UniXNU-sheng --os macos-27 --data-ramdisk installed-data.dbr --skip-preflight</code>. Revision: `ef015993fb686b29d915a64463a4adaf03dbf77e`.
- `host`: [On Apple M1 Pro, 16 persistent IOSurface CPU/GPU round trips and both exact-heap layout policies pass. The 120-frame HEVC fixture returns 120 frames with no drops, and all 1880 sampled NV12 bytes match FFmpeg. The ARM64e lab tools and authored half compound AIR assemble and package successfully.](https://github.com/UniXNU/UniXNU-sheng/commit/9ea98e5b491c96883e5ea55659d8e0b9feb7ab33)
  Command: <code>gpu-correctness-probe --cache-only; video-probe video-probe.mp4 --require-hardware; python3 scripts/compare-video-probe.py video-probe.mp4 video-probe.log</code>. Revision: `9ea98e5b491c96883e5ea55659d8e0b9feb7ab33`.
- `host`: [On Apple M1 Pro, the source-compiled half kernel returns mix=0 and dot=32, missing-function lookup returns MTLLibraryErrorDomain code 5, both exact-heap layouts pass, and 16 persistent IOSurface CPU/GPU round trips pass. All 64 requested icons have finite source components; the RGBAh blur is finite.](https://github.com/UniXNU/UniXNU-sheng/commit/9a2ef561f225a440695f4304f608b62f90f208a3)
  Command: <code>gpu-correctness-probe --all; icon-probe icons.png</code>. Revision: `9a2ef561f225a440695f4304f608b62f90f208a3`.
- `host`: [The desktop runtime contains the manual-session marker and Shader Cache application entry. The boot profile retains autoreset=7200, uefi-watchdog=1 and diag-export=7140.](https://github.com/UniXNU/UniXNU-sheng/commit/9890389dd7c7a1ec0f7dcdab62cb979fd2bb0cbe)
  Command: <code>scripts/package.sh --os macos-27</code>. Revision: `9890389dd7c7a1ec0f7dcdab62cb979fd2bb0cbe`.
- `host`: [The CI manifest retains autoreset=7200, uefi-watchdog=1 and diag-export=7140. Its 434 shader-library inventory paths match the local desktop build.](https://github.com/UniXNU/UniXNU-sheng/actions/runs/43848064083)
  Command: <code>scripts/package.sh --os macos-27 --uefi ../uefi-sheng</code>. Revision: `6a99956461d3808e36ba2047e18cf6083a6dcb82`.
- `host`: [The production launch-policy initializer host checks passed, including enable-jobs. The device capture showed SSH enabled and completed the timed return and Linux retrieval.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-cover-input.md)
  Command: <code>macOS cover host checks and guarded v0 desktop capture</code>. Revision: `ac40d6811c15f775371db7d0aa1fccb3f099b8e6`.
- `host`: [The production launch policy check passed. The four lab control files match device revision 4a3945586f915c4891c7465dc727bf9538737da3 used by guarded capture s2fc70-50e43ee32, with enabled SSH, replacement-kernel preparation, bounded cover diagnostics and responsive final fastboot.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-cover-input.md)
  Command: <code>python3 scripts/check-boot-watchdog-policy.py</code>. Revision: `a7489b1662e6ba1753415448c928cb7d7f74ca73`.
- `host`: [The one-pass image with core 97fcbfc05da43805c123bf1c3d59337edded63c4 and component 3e556b62f9b9b05e250e41a79caf1f4e016b3ec8 passed signing and packaging. Capture sa5ae6-42021120d retained the reference atlas pixels, console user unixnu, SSH enabled and Shader Cache running=false; automatic return and Linux retrieval confirmed fastboot.](https://github.com/UniXNU/UniXNU-sheng/commit/e19928db3e6f49247f21b4593906edfc70750d65)
  Command: <code>python3 scripts/prepare-sheng-gpu-lab.py INPUT.img OUTPUT.img --core CORE --plugin PLUGIN --tools TOOLS --icon-path settings --icon-dump-cb 4:1 --auto-login-user unixnu --password-stdin --capture-graphics --ssh-public-key authorized-key.pub --preserve-data --autoreset 180 &lt; account-password</code>. Revision: `e19928db3e6f49247f21b4593906edfc70750d65`.
- `host`: [A 100495360-byte v0 image passed one-pass packaging and guarded capture s3e223-6182b8d69. A740 settled LinearCheap: linear 1.339 ms, optimal 1.048 ms, download 0.889 ms, upload 0.342 ms over eight rounds. All atlas pixels and selected attachment statistics matched the reference; automatic return and Linux retrieval confirmed fastboot.](https://github.com/UniXNU/UniXNU-sheng/commit/64e00e4d90e6455257ed477de703dfd95d25c68b)
  Command: <code>python3 scripts/prepare-sheng-gpu-lab.py INPUT.img OUTPUT.img --core CORE --plugin PLUGIN --tools TOOLS --icon-path settings --icon-dump-cb 4:1 --tiling-cost-check --auto-login-user unixnu --password-stdin --capture-graphics --ssh-public-key authorized-key.pub --preserve-data --autoreset 180 &lt; account-password</code>. Revision: `64e00e4d90e6455257ed477de703dfd95d25c68b`.
- `host`: [Both reference and candidate one-pass v0 images passed signing and packaging with the short comparison timing. A740 reference capture sa9df1-14c2a47f6 completed all four pane requests and settling with the animation, returned after 195.718 seconds, and Linux collection confirmed fastboot after 25.033 seconds.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-unattended-desktop.md)
  Command: <code>python3 scripts/prepare-sheng-gpu-lab.py INPUT.img OUTPUT.img --core CORE --plugin PLUGIN --tools TOOLS --graphics-comparison --autoreset 180 --auto-login-user unixnu --password-stdin --preserve-data &lt; account-password; SERIAL=b714917c READER=LINUX_READER CORE=CORE AUTORESET_SECONDS=180 scripts/run-sheng-unattended.sh OUTPUT.img 420</code>. Revision: `365890c8965e2698100804b41b079b32d3419055`.
- `host`: [The ordered arm64e scene and both signed v0 packages compiled locally. Reference capture sc3cc5-70185657 completed all pane requests and settling with Settings in front of the animation, then returned to fastboot. Candidate sf2a4f-76733c08 restarted WindowServer during the workload; the report command rejected it with status 2.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-unattended-desktop.md)
  Command: <code>python3 scripts/audit-gpu-desktop-comparison.py REFERENCE_CAPTURE CANDIDATE_CAPTURE --output comparison.json</code>. Revision: `fd964ee46eb855543482e2f7261bf49df3d22178`.
- `host`: [The previous-run UFS snapshot and decoder host check passed, including a wrapped ring, three-slot logs and failed reads. Board diagnostic format arrays compile in read-only constants and the full macOS kernel prelink passed.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-sleep-wake.md)
  Command: <code>configured macOS kernel build, production ABI audits and existing diagnostic host checks</code>. Revision: `5d8fedb97a1834db292fdc8f2b09b95c2c9fdb2e`.
- `host`: [Driver and board host checks passed with ASan/UBSan, including scan channels, sleep-aware ages, current scan-result timestamps and association events. The exported ABI check preserves all 24 functions. The complete macOS kernel built and prelinked successfully.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-wifi-wake.md)
  Command: <code>Existing driver lifecycle, cfg80211, supplicant, board scan, association and sleep checks</code>. Revision: `c8f9e6b939c84aa6517aca8f740435fe3d98d846`.
- `host`: [PASS: FairPlayDiagExport.h formatting and truncation bounds under ASan and UBSan and the macOS PE\_builtin\_boot\_args vmm-hide policy; PASS: the watchdog policy initializer.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-fairplay-diag-export-host.py)
  Command: <code>python3 -I scripts/check-fairplay-diag-export-host.py &amp;&amp; python3 -I scripts/check-boot-watchdog-policy.py</code>. Revision: `86d3c7d1b25986e8e6d08e0c700c350e5fabd8c3`.
- `source`: [Host ASan/UBSan suite covering thermal\_host.c, backward-compatible thermallevel\_host.c, multi-source fusion with hysteresis and 3 s sustained critical hold, and production ThermalLevel.cpp IOPMrootDomain gating, 10 s clear hold, kIOPMOverTemp and sleep gating.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-thermal-level-host.py)
- `source`: [Added decoupled native\_adreno\_submit\_count\(\) frame-floor tracking, efficiency-knee d0 framing caps, d1 LMh anti-overvoltage clip, multi-Gold phantom d2 3187.2 MHz vote blocking, and default edge-gold-lmh-shed=1 fixed Stage-1 0xBFu A710 WFI derecommendation; verified by check-cpufreq-snapshot-host.py and check-thermal-policy-host.py under ASan/UBSan.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/CpuFreqProbe.cpp)
- `host`: [Exported kern.unixnu\_wifi\_log bounded 512-line Wi-Fi ring buffer in BootDiagExport.c / WifiLogExport.h and added host ASan/UBSan tests for Wi-Fi log export, AWDL, association, RX, scan and TX paths. Not run on hardware from this standalone PR branch.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BootDiagExport.c)
  Command: <code>python3 -I scripts/check-wifi-log-export-host.py &amp;&amp; python3 -I scripts/check-wifi-awdl-host.py</code>. Revision: `d789c90e0dd31a41afa6ddfac4d96cd92a7ce0ee`.
- `host`: [Added root-only RW runtime sysctls \(unixnu\_power\_mode, unixnu\_psci\_idle, unixnu\_panel\_off\_park, unixnu\_disp\_standby, unixnu\_panel\_bias\_sleep, unixnu\_bright\_save, unixnu\_sleep\_psci, unixnu\_ufs\_ah8, unixnu\_ufs\_readv, unixnu\_wifi\_aspm, unixnu\_wifi\_sleep\_off, unixnu\_charge\_limit, unixnu\_kb\_backlight, unixnu\_led\_mode\) and RO kern.unixnu\_pm\_settings / kern.unixnu\_disp\_diag telemetry rows \(all external hooks weak\_import\); BootDiagExport.c compiles cleanly with XNU BSD flags and -Werror.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BootDiagExport.c)
  Command: <code>python3 scripts/check-display-standby-host.py &amp;&amp; python3 scripts/check-panel-power-host.py &amp;&amp; python3 scripts/check-power-policy-host.py &amp;&amp; python3 scripts/check-sheng-sleep-host.py</code>. Revision: `c01da817dffc9366e9538978aca2507efd2eda99`.
- `host`: [Added weak\_import native\_dpu9\_stats\[8\] \[dpu9\] telemetry row to BootLog.c \(\_\_DATA\_CONST,\_\_const format\). Host-verified only.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BootLog.c)
  Command: <code>log format check (126 IOLog calls) and brace balance check</code>. Revision: `80f5551caab4f028bbdd38b1ee5640125166fe2b`.
- `host`: [Wired IOMobileFramebufferLegacy::protectionBits\(\) ABI/JSON \(slot 367 macOS 26C5035r, slot 263 iPadOS 24A446, NATIVE\_LEGACY\_PROTECTION\_BITS=1\) and weak\_import native\_external\_display\_active clamshell guards in CpuFreqProbe, GpuPowerProbe, and ThermalProbe \(diagnostics area\). All host suites PASS \(cpufreq panel-off-park 55 checks\). Not run on hardware.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/legacy-display-26C5035r.json)
  Command: <code>python3 scripts/check-cpufreq-snapshot-host.py &amp;&amp; python3 scripts/check-gpu-power-host.py &amp;&amp; python3 scripts/check-thermal-policy-host.py &amp;&amp; python3 scripts/check-thermal-level-host.py</code>. Revision: `548c70c0bf32b0f1f9fb71d986d23272c9f2e4d5`.
- `host`: [Exported kern.unixnu\_dp\_status \(RO\) and root-only kern.unixnu\_dp\_ctrl \(RW\) sysctls via weak\_import hooks and added package/tests/sheng\_dp\_core\_host.c plus scripts/check-sheng-dp-host.py; all 208x2 DP checks, 196x2 display standby checks, and 144 IOLog checks PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BootDiagExport.c)
  Command: <code>python3 scripts/check-sheng-dp-host.py &amp;&amp; python3 scripts/check-display-standby-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `82aca6834c04b1192042e491f8d7c45e40428396`.
- `host`: [Added Weather/WeatherWidget to vmm-hide \(184/255 B\), excluded AKSHandle.systemKeychain \(-6\) from per-user KeyStoreProbe counter, added synchronous UFS BootLog flush, and verified all host suites plus 136 IOLog format checks PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BootWatchdogPolicy.c)
  Command: <code>python3 scripts/check-vmm-hide-policy-host.py &amp;&amp; python3 scripts/check-aks-diag-export-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `732eb51fb83c06f7d7dc0fc62fba09fc4193f0e1`.
- `host`: [Added stock\_fallback\_eq\_host.c \(ASan/UBSan clean\) and updated cs35l43\_host.c and audio\_lifecycle\_host.cpp for legacyEq and SharkyWOA CS35L43 controls; all suites PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/stock_fallback_eq_host.c)
  Command: <code>python3 scripts/check-cs35l43-host.py &amp;&amp; python3 scripts/check-audio-lifecycle-host.py &amp;&amp; cc -std=c11 -Wall -Wextra -Werror -fsanitize=address,undefined -Ipackage package/tests/stock_fallback_eq_host.c</code>. Revision: `532d4a8c1ac122cde7fe7522ac2d65428a5789eb`.
- `host`: [Added 1 C warm-ramp hysteresis coverage in gpu\_dcvs\_policy\_host.cpp; ASan/UBSan host tests, 24/24 cpufreq suites, thermal\_policy\_host, and 154 IOLog checks PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/gpu_dcvs_policy_host.cpp)
  Command: <code>clang++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined package/tests/gpu_dcvs_policy_host.cpp &amp;&amp; python3 scripts/check-cpufreq-snapshot-host.py &amp;&amp; python3 scripts/check-thermal-policy-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `4c623073f91a583af0cbcab39436e44ec866019c`.
- `host`: [Dropped undeclared native\_gpu\_acd\[0\] \!= 0 string assertion from check-gpu-power-host.py to match GpuPowerProbe.cpp; gVoteInputs.enable\_acd \!= 0u assertion remains.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-gpu-power-host.py)
  Command: <code>python3 scripts/check-gpu-power-host.py (needle check)</code>. Revision: `25d4ab9dd3f0b0fdfec50db29fd217cc79ddfe55`.
- `host`: [Updated ShengExternalDisplay marker assertion in check-sheng-dp-host.py to extBackgroundOnlyState; all checks PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-sheng-dp-host.py)
  Command: <code>python3 scripts/check-sheng-dp-host.py</code>. Revision: `da8e0a0622ea40bb23a1025b550e8cdf23471a97`.
- `host`: [Extended KeyStoreProbe boot-arg checks to cover aks-keybag and passcode-reset, wired native\_aks\_keybag\_copyin via \_\_asm\_\_\("\_copyin"\) to avoid libkern/copyio.h macro collision, enabled aks-keybag=1 on macos-27.3-26C5035r \(912 B\), and verified ARM64 kernel-stub compilation with the fortify copyin\(\) macro under -Wall -Wextra -Werror \(matching AppleKeyStoreState db4bbc3\).](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/KeyStoreProbe.cpp)
  Command: <code>python3 scripts/check-aks-diag-export-host.py</code>. Revision: `358df514084699e3b8d9a54405de518423930a38`.
- `host`: [Moved 25 BootLog.c snprintf format strings \(boot\_log\_dc\_fmt\_62..86, 2668 B\) to \_\_DATA\_CONST,\_\_const to clear the 1048 B \_\_PRELINK\_TEXT shortfall \(0x1db418 vs 0x1db000 in CI run 50546752955\); boot-log, prev-log, and 154 IOLog checks PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BootLog.c)
  Command: <code>python3 scripts/check-boot-log-host.py &amp;&amp; python3 scripts/check-boot-log-prev-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `2b312fb569841bb39500164381d7a53bafe2bb83`.
- `host`: [Added SharkyWoA 1:1 parity tests to charge\_auth\_host.c and battmgr\_host.c \(PD\_VERIFIED/FASTCHGMODE skip, HostRole 3000 ms SVID fallback and -16 DP guard, VDM5 500 ms delays, transient VdmState poll, AdapterId 15x100 ms retry, 3x1000 ms whole-MiPPS retry, FG1 15 s late retry, and SDP/CDP ICL priority\); all host tests PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/battmgr_host.c)
  Command: <code>python3 scripts/check-charger-auth-host.py &amp;&amp; python3 scripts/check-battery-host.py</code>. Revision: `e7449e9057d85c108d2eeb2212a264a22945dfc9`.
- `host`: [Updated audio\_lifecycle\_host.cpp mock gAudio with periodFrames/periodBytes/capBytes/inFlightMax for runtime-configurable macOS low-latency periods; 26635 lifecycle checks PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/audio_lifecycle_host.cpp)
  Command: <code>python3 scripts/check-audio-lifecycle-host.py</code>. Revision: `29b410533e411a6301a89188ef1bb9628e857a73`.
- `host`: [Updated backlight curve and power policy host checks to assert exact bar 0..16 SharkyWoA g\_PctToDbv roundtrip \(DBV 100..2047\) and LPM floor 100; all suites PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-backlight-curve-host.py)
  Command: <code>python3 scripts/check-backlight-curve-host.py &amp;&amp; python3 scripts/check-power-policy-host.py</code>. Revision: `ca144a524f8a6ecb82b1db0f4ee3da1db990d5ba`.
- `host`: [Added qsh\_als\_host.c \(123 ASan/UBSan checks including SUID\_EVENT while display-off, duplicate NEW\_SERVER idempotence, and suppression counter\), check-qsh-als-host.py, and optional \[als\] BootLog row gated on als\!=0 \(sup=%d\); boot-log \(151 rounds\) and 154 IOLog checks PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-qsh-als-host.py)
  Command: <code>python3 scripts/check-qsh-als-host.py &amp;&amp; python3 scripts/check-boot-log-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `77d03e20444939cfe8bb10517a151277a544985d`.
- `host`: [Added \#undef MAXPRI before RootDomain.h in AudioProbe.cpp to resolve -Werror,-Wmacro-redefined between osfmk/kern/sched.h and bsd/sys/param.h; lifecycle \(26635 checks\) and 154 IOLog checks PASS; diagnostics unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/AudioProbe.cpp)
  Command: <code>python3 scripts/check-audio-lifecycle-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `0c6a9384af21df3dde54ee85ce2c3b032e9703b2`.
- `host`: [Added host regression tests for gated battery thermal bypass and bounded PDO2 background re-probe recovery; both suites PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/charge_auth_host.c)
  Command: <code>python3 scripts/check-charger-auth-host.py &amp;&amp; python3 scripts/check-thermal-policy-host.py</code>. Revision: `d8c0c85a8096ac57810c5afea607bc82c1f8a156`.
- `host`: [Added ASan/UBSan host suite covering QcomQrtr 1200B/data\_hook, QcomTftpQrtr multi-block transfer of stock sm8550\_stk3bcx\_0.json \(8343 B\), QcomFastrpcProto, QcomFastrpcListener multi-chunk fwrite, and ShengSensorsVfs \(50 embedded files\); 153 checks PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/sensors_fastrpc_host.c)
  Command: <code>python3 scripts/check-sensors-fastrpc-host.py</code>. Revision: `2407e9e0bd9a35406cc36f6d4cc71a01f91fbded`.
- `host`: [Updated GPU DCVS host tests for mainline 85% top, 1.1x need\_mhz scaling, and 4+hold step-down while keeping display\_wake and thermal hysteresis coverage; PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/gpu_dcvs_policy_host.cpp)
  Command: <code>python3 scripts/check-gpu-dcvs-policy-host.py</code>. Revision: `b8c1396383bb40137a742ad811440babead85dcd`.
- `host`: [Added read-only kern.unixnu\_als\_diag sysctl exporting native\_als\_stats, native\_qrtr\_stats, native\_qrtr\_text, native\_tftp\_stats, and native\_fastrpc\_stats via weak\_import hooks; both host suites PASS \(123 ALS checks\). Not yet run on hardware.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BootDiagExport.c)
  Command: <code>python3 scripts/check-qsh-als-host.py &amp;&amp; python3 scripts/check-aks-diag-export-host.py</code>. Revision: `40f37b0ad492906c8e179773647b36f18e99d46c`.
- `host`: [Extended read-only kern.unixnu\_charger\_diag sysctl with charger-thermal line exporting native\_charge\_thermal\_stats \(ADC5\_GEN3 NTCs, VIRTUAL-SENSOR, profile, JEITA/USB flags, thermal level and FCC applied/acked/sets/results\) via weak\_import.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BootDiagExport.c)
  Command: <code>python3 scripts/check-charge-thermal-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `401699a241c86d0bc0443a1d3c841bd666fca9b6`.
- `host`: [Extended kern.unixnu\_als\_diag with als-hid counters \(native\_als\_hid\_stats\[8\]\) and expanded qsh\_als\_host.c \(159 checks\) and sensors\_fastrpc\_host.c \(167 checks\) with ShengAlsHidCore, ShengAls-to-HID handoff, and shared SmmuBypass bank regressions; all host suites PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BootDiagExport.c)
  Command: <code>python3 scripts/check-qsh-als-host.py &amp;&amp; python3 scripts/check-sensors-fastrpc-host.py &amp;&amp; python3 scripts/check-aks-diag-export-host.py</code>. Revision: `1b09355ba2d2ddff138573d483cca2ad27b5903f`.
- `device`: [Extended read-only kern.unixnu\_als\_diag with als-ev, als-pkt, fastrpc-miss, and qrtr res \(RESUME\_TX count\) using a heap-allocated 2304 B buffer; verified live on sheng 8GB \(CI 51027095063\) and all host suites PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BootDiagExport.c)
  Command: <code>python3 scripts/check-qrtr-host.py &amp;&amp; python3 scripts/check-qsh-als-host.py &amp;&amp; python3 scripts/check-sensors-fastrpc-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `b8f7588ab42aa3091fb82bbe8672723c96f06ebc`.
- `host`: [Expanded sheng\_dp\_core\_host.c \(258 checks C11+C++17\), sheng\_dpu9\_backend\_host.cpp, and check-sheng-dp-host.py to cover external DP UBWC 4.0 SSPP encoding \(single/dual-LM\), HBB fetch config, coverage bounds, scanout slots 4..6, and dp\_status UBWC telemetry \(ubwc/uflips/uerr\); all ASan/UBSan suites PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/sheng_dp_core_host.c)
  Command: <code>python3 scripts/check-sheng-dp-host.py &amp;&amp; clang++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined package/tests/sheng_dpu9_backend_host.cpp</code>. Revision: `2b4662bca3615c412d73f565cc78d0d57639986e`.
- `host`: [Extended read-only kern.unixnu\_charger\_diag with live usb-ucsi telemetry from weak\_import native\_usb\_stats\[54\] and expanded host tests \(sheng\_dp\_core\_host.c 268 checks for short AltMode notices and pan= telemetry; battmgr\_host.c 17248 checks for 0xda OVPGATE unlatch normal/timeout/error paths\); all ASan/UBSan suites PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BootDiagExport.c)
  Command: <code>python3 scripts/check-sheng-dp-host.py &amp;&amp; python3 scripts/check-battery-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `b80f7aafe27e569cfaceb6970198f8c3ed23dd96`.
- `host`: [Expanded battmgr\_host.c with one-shot keyboard 0xe4 re-arm and mid-wait detach regressions, and updated sheng\_dp\_core\_host.c for pan rc= telemetry; all ASan/UBSan suites PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/battmgr_host.c)
  Command: <code>python3 scripts/check-battery-host.py &amp;&amp; python3 scripts/check-sheng-dp-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `1084014faab8c203d7e0c249ec79afd9c81867d5`.
- `host`: [Expanded battmgr\_host.c to verify normal refresh polling proceeds while holding keyboard 0xe4=0 \(stage 5 AUTO-MOS wait\) so BmUsbOnline==1 can restore 0xe4=1 early; 17858 battmgr + 25 ShengBattery contract checks PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/battmgr_host.c)
  Command: <code>python3 scripts/check-battery-host.py &amp;&amp; python3 scripts/check-sheng-dp-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `c960029cff3c540494f0314815a907e40169d320`.
- `host`: [Removed deleted non-stock 0xda/0xe4 pulse cases from battmgr\_host.c after aligning ShengBattmgr/ShengBattery 1:1 with official sheng-u-oss keyboard plugin behavior; all host ASan/UBSan suites PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/battmgr_host.c)
  Command: <code>python3 scripts/check-battery-host.py &amp;&amp; python3 scripts/check-sheng-dp-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `d00c73e6ce985b3b080162577f120ec33546fb52`.
- `host`: [kern.unixnu\_disp\_diag has a \[touch state\] row: panel and lid state, hit frames, reference updates, palm frames, skipped frames, rebuilds and the interrupt line.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BootDiagExport.c)
  Command: <code>python3 scripts/check-touch-diag-export-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `12dbd4c7221f843e2c81ffa0178ca0c2fe951747`.
- `host`: [Added a host model of the external display pipe with its double-buffered registers and of a dock that pulses HPD; it runs the production functions of ShengDp.cpp. 753 checks pass.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-sheng-dp-pipe-host.py)
  Command: <code>python3 scripts/check-sheng-dp-host.py &amp;&amp; python3 scripts/check-sheng-dp-pipe-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `ac7a2c664ec86cf3d4e04985cacd2c992dea6f59`.
- `host`: [Only the registry parent and two properties of the accelerator changed; the diagnostic rows are untouched.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/GpuPowerProbe.cpp)
  Command: <code>python3 scripts/check-gpu-power-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `58f8ebb380fc71c1c2833c94a9a616ba10edb5e5`.
- `host`: [Extended host tests cover two-stage CTL\_1 stop, failed-stop slot retention, hotplug tokens, pixel-clock failure recovery, production board OOB/late-ACK/live-GX/SFINAE logic, and distinct-descriptor UBWC PA-collision/capacity/refcount lifecycle; DP core 302 C/C++, DP pipe 2054 checks, GPU IFPC 470 checks, DPU9 backend, and 172 IOLog format checks pass. Not run on hardware from this branch.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-sheng-dp-pipe-host.py)
  Command: <code>python3 scripts/check-sheng-dp-host.py &amp;&amp; python3 scripts/check-sheng-dp-pipe-host.py &amp;&amp; python3 scripts/check-gpu-power-host.py &amp;&amp; python3 scripts/check-dpu9-backend-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `e734d6671c2158ed9ca7f818e2cb4431641e7264`.
- `host`: [Added C++ integration host harnesses covering weak/strong AppleARMBacklight wake gating, KeyboardProbe publishLid deferral, ShengSleep generation/intent reconciliation, and ShengPanelPower half-rail abort handling; all 11 host suites pass under ASan/UBSan with -Werror. Not run on hardware from this branch.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-lid-clamshell-host.py)
  Command: <code>python3 scripts/check-lid-clamshell-host.py &amp;&amp; python3 scripts/check-sheng-sleep-host.py &amp;&amp; python3 scripts/check-panel-power-host.py &amp;&amp; python3 scripts/check-display-standby-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `7c485ee60c0c84b1e1d18d5a2df44dba04babfef`.
- `host`: [Added 11 sheng\_disp\_mmio\_ready\_state\(\) checks across all standby states, in\_system\_sleep, clocks\_gated, and audit\_mmio\_ready combinations plus lock-free/clearing wiring assertions in scripts/check-display-standby-host.py \(223 C + 223 C++ checks pass under ASan/UBSan\). Not run on hardware.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/display_standby_host.c)
  Command: <code>python3 scripts/check-display-standby-host.py</code>. Revision: `a1622b05998251b495c1bd7f4837340d0676bd72`.
- `host`: [The host rendered all 15 video counters in order, including maximum values, and checked the absent provider and output buffer boundary. All 174 IOLog calls used literal formats.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-dpu9-video-diag-host.py)
  Command: <code>python3 scripts/check-dpu9-video-diag-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `03752e64881af734a1b95e0be012194d6e590186`.
- `host`: [Host tests checked proposal and latch masks, the distinct video pair count, 64-bit store counters, absent providers, maximum values and output bounds. The split video report passed and all 183 IOLog calls used literal formats. The offline frame reader consumed rendered counter rows, distinguished proposals from paired latches and rejected missing fields and cross-boot captures.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-plane-diag-host.py)
  Command: <code>python3 scripts/check-plane-diag-host.py &amp;&amp; python3 scripts/check-dpu9-video-diag-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `4e7314ce8fe6fd7e55b3b89087dbd467bb013993`.
- `host`: [Verified the motion and video rows with absent counters, ordered values, maximum values and the report length guard. Plane and video store parsing passed. All 183 IOLog calls used literal formats. Motion counts successful submissions. Panel confirmation still uses the layer latch counters.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-dpu9-video-diag-host.py)
  Command: <code>python3 scripts/check-dpu9-video-diag-host.py &amp;&amp; python3 scripts/check-plane-diag-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `611012b11eaf63c5c9631144757cf74af945e759`.
- `host`: [Refresh/backlight and boot-diag additions pass log-format host checks; vmm-hide policy unchanged at 17 names in 197 of 255 bytes; BootReset host test passes.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BootDiagExport.c)
  Command: <code>python3 scripts/check-log-formats.py &amp;&amp; /opt/homebrew/bin/python3.14 scripts/check-vmm-hide-policy-host.py</code>. Revision: `fb1f16298b656532900c99cb6665e743ceb265d4`.
- `source`: [New host check PASS: portable rotation policy ASan/UBSan \(136 checks\), agent arm64e build/sign/stage/report and read-only host probe, board/display/profile/source/plist wiring. check-qsh-als-host.py PASS 475 checks \(orientation front end\), check-sheng-dpu9-frontend-host.py PASS, check-sheng-boot-switch-host.py PASS with the auto-rotate control, check-keyboard-cover-host.py PASS, check-log-formats.py PASS 216 calls.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-sheng-rotate-host.py)
- `source`: [v1.2.1 vmm-hide list grows from 17 names / 197 bytes to 33 names / 395 bytes, adding cloudd, bird, calaccessd, dataaccessd, accountsd, appleaccountd, syncdefaultsd, findmylocated, findmydevice-user-agent, fmfd, searchpartyd, locationd, appstoreagent, appstorecomponentsd, mstreamd and icloudmailagent. Host checks PASS: 33 names in 395 of 1023 bytes, kernel matcher compiled from the core patch, FairPlay vmm-hide diagnostics fit the 1023-byte list, and BootWatchdogPolicy initializer checks pass.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BootWatchdogPolicy.c)
- `source`: [License metadata: original host-check scripts authored for this project carry SPDX MIT; diagnostic logic and expected outputs are unchanged.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-sheng-boot-switch-host.py)
- `source`: [Memory info from upstream PR \#414: ShengMemoryInfo parses SMEM item 603 \(SMEM\_DDR\_INFO\) and the late probe publishes NUL-terminated dram-type/dram-vendor on IODeviceTree:/chosen for System Information SPMemoryReporter; both legacy-display builders compile the new object. Host check 27 checks plus builder/LegacyDisplayProbe wiring PASS. Diagnostics only gain the new host test.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-memory-info-host.py)
- `source`: [Host source checks now require the gesture hook, the gpu-dcvs-gesture-ms argument, and the gesture pre-boost telemetry. WN8030 host tests cover the gesture predicates.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-gpu-power-host.py)
- `host`: [PASS: adapted OSK policy and key/trackpad tests under ASan/UBSan; staged agent and app are thin arm64e, ad-hoc at 16 KiB pages with the expected restricted entitlements, Info.plist/IME metadata, localized strings and LaunchAgents; wrapper staging scans the three signed Mach-Os and validate\_osk\(\) accepts both OSK CDHashes and rejects an untrusted report; the no-entitlement --probe reports ShengKeyboardCover/ShengCoverAttached and target; 976/1000-byte kernel arguments and 7/32 text fixups remain.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-sheng-osk-host.py)
  Command: <code>python3 scripts/check-sheng-osk-host.py</code>. Revision: `958fd5a794bf423f086bc421eba3030e8c7b47e9`.
- `host`: [The swap front, dpu, sched and class rows of kern.unixnu\_swap\_diag passed with absent, zero, maximum and mixed providers, short buffers and two concurrent readers. The generated storage defaults report available=0. All 183 IOLog calls used literal formats.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-swap-diag-host.py)
  Command: <code>python3 scripts/check-swap-diag-host.py --unixnu ../UniXNU &amp;&amp; python3 scripts/check-plane-diag-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `fce39e4f40de622d16bc044e876254b6214143f3`.
- `host`: [The planes why row of kern.unixnu\_disp\_diag passed with an absent provider, ordered values, maximum values and the report length guard. All 183 IOLog calls used literal formats.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-plane-diag-host.py)
  Command: <code>python3 scripts/check-plane-diag-host.py &amp;&amp; python3 scripts/check-log-formats.py</code>. Revision: `46d0a7531e0aee04d618d9c530a4ad5cd2f89fc0`.

## arm64e-os {#arm64e-os}

`planned`

### Hardware and dependencies {#arm64e-os-inputs}

- iPadOS 26.5.2 build 23F84 IPSW for iPad17,1 to iPad17,4; target identity iPad17,3 J820AP.
- Public XNU source xnu-12377.121.6; arm64e profile requirements in https://unixnu.com/porting/arm64e.

### Configuration {#arm64e-os-configuration}

- board.os\_profile = ipados-26.5.2-23F84 with \[os\] arch = "arm64e"; kernel defconfig sheng\_ipados26\_defconfig selects the full sheng component set; the xnu-12377 patch series is split into arch, SoC, OS and device layers.
- Payload kernel arguments: -v serial=3 debug=0x14e kt\_fixed\_zones=120 -no\_slto\_panic; no install menu.
- The arm64e build uses the BCM2837 machine config restored for xnu-12377, the non-SPTM pmap and no Apple CPU counters.

### Procedure {#arm64e-os-procedure}

- Check FEAT\_PAuth, EL1 key register writes and PAC instruction behavior on all eight CPUs.
- Build the arm64e kernel from xnu-12377.121.6 with the ported 4 KiB patches, then prelink the 23F84 kexts.
- Follow the bring-up order: arm\_init, bsd\_init, root mount, launchd, SpringBoard.

### Development findings {#arm64e-os-findings}

- On sheng, macOS 27.3 build 26C5035r booted and automatically logged into the unixnu admin account with UID 501.
- The xnu-12377 device series gained vmwait-dyld-pager-source-release.patch \(the dyld pager held its source page busy while it faulted the other three 4 KiB parts of a 16 KiB fixup page; APFS verified page-in then waited for the thread's own page, and on macOS every later private mapping of the file waited too\) and zzzzzzzzzzz-sheng-edge-matrix.patch \(a two-cluster Edge matrix the scheduler accepts\). Not yet run on hardware.
- On macOS 27.3 the software AES accelerator is compiled against the 26C5035r class layout and started by its board probe; AppleImage4 finds it at boot.
- The series ends with sheng-appsync-runtime.patch and sheng-appsync-user-trust.patch. appsync=0 disables their mounts and registration; trust\_cache\_rt\_storage stays writable in either case.
- After load\_machfile, exec clears the platform status of an appsync user .app main executable, so the app runs without platform restrictions, the hardened IPC policy or the platform-only mapping rule.
- The shared region slider and the dyld pager use the upstream per-process jop\_key checks, so arm64 processes \(key 0\) get unsigned pointers; the arm64e profile runs arm64 processes at EL0 with the PAC keys off.
- The matched 24A446 failure frame publishes a bounded 4 MiB copyin snapshot through a weak board callback before process teardown.
- The 24A446 cache failure diagnostic uses the selected launchd frame layout and bounded copyin reads to record parser input under cache-log=1.
- The 23F84 kernelcache is xnu-12377.122.8; xnu-12377.121.6 is the closest public source.
- SM8550 CPUs implement FEAT\_PAuth; signatures are created on the device, so the PAC algorithm need not match Apple's.
- Public XNU programs PAC keys only for VMAPPLE through HVC; the arm64e profile provides native key programming.
- The 23F84 dyld cache is arm64e and contains SME code; SM8550 has no SME.
- The arm64e xnu-12377.121.6 kernel compiles and links as MH\_EXECUTE with chained fixups.
- The 23F84 kernelcache is an MH\_FILESET with stripped symbol tables; kext code branches directly into the kernel, so the prelink step for iPadOS 17 does not apply.
- The bringup patch includes sys/proc.h at its exception record: the RELEASE-config fileset reference build compiles the same tree without the DEVELOPMENT block that carried proc\_pid's declaration.
- The shared xnu-12377 device series carries latency, fault-detail and signal-exit hooks backed by BootLatencyTrace.c. The capture is enabled by diagnostic export; qualification of another OS profile requires its own build and device evidence.
- The iPadOS 27 kernel keeps the board user-fault and exit hooks and adds the shared-region unnest hook; the IPC send/receive, user-client call and contiguous-allocation hooks are no longer patched in.
- The selected device series supplies the launchd cache/executable overlays and the bounded 540-byte IEEE80211 association event transport for 24A446.
- The 24A446 Bluetooth runtime patch compiles with the target kern\_exec command. The signed native daemon retains its identifier and all original entitlements; the platform service carries typed properties for native transport selection.
- The device series relaxes the disabled-signal assertion in processor\_cpu\_reinit once sheng\_sigp\_recover has run.
- The macOS patch series includes bootstrap, headless-startup, process-exit and BSD checkpoints used by the local kernel build.
- The platform-sleep patch permits SIGP recovery only on a CPU whose cpu\_running flag is set.
- patches/xnu-12377/sheng-edge-prime-cpu.patch and zzzzzzzzzzz-sheng-edge-matrix.patch add edge prime-CPU scheduling support; verified on macOS 27.3 26C5035r across R3-R16.
- Guarded stack.c ptoa\(3\) padding with \#if \!\_\_ARM\_16K\_PG\_\_, added sheng-cpu-sched-ccidx.patch low-power Prime X3 avoidance, promoted Wi-Fi association event patch to UniXNU core, and wired SoftwareAES embedded\_components for Darwin 26/27.
- Aligned zzzz-sheng-ipados27-bringup.patch and sheng-startup-failure-log.patch kern\_exec.c hunks so the full xnu-12377 series applies cleanly on both macOS 27 and iPadOS 27.

### Completion criteria {#arm64e-os-completion}

- The arm64e kernel reaches launchd on sheng from the 23F84 root volume, then SpringBoard.

### Current limits {#arm64e-os-limits}

- Facts: only the boot core has a recorded PAC check; the other seven cores are unmeasured.
- Facts: no fileset prelink output exists yet, so the kernel has not booted.
- Facts: the storage, AES, HID, platform power, Adreno and GOP binding archives use original kext addresses recorded from the iPadOS 17 kernelcache; the iPadOS 26 kernelcache has no symbols for them.
- Guess: the SME functions are selected at run time from hw.optional and commpage features; this is unconfirmed.

### Next action {#arm64e-os-next_action}

- Produce a fileset kernel collection from the native kernel and the selected 23F84 kexts.
- Read ID\_AA64ISAR1\_EL1 and ID\_AA64ISAR2\_EL1 on all eight CPUs and run a PACIA and AUTIA round trip on each.

### Evidence {#arm64e-os-evidence}

- `host`: [IPSW SHA-256 f7f55fa36097a0c8f8784eefcd9eabfce3a1c55ecd470f6885f4862a9446f9c3; kernel Darwin 25.5.0, xnu-12377.122.8\~1/RELEASE\_ARM64\_T8142; 317 kexts.](https://updates.cdn-apple.com/2026SpringFCS/fullrestores/140-25976/000BB0A6-045B-47FF-AE4E-D8BF722E24FD/iPad17%2C1%2CiPad17%2C2%2CiPad17%2C3%2CiPad17%2C4_26.5.2_23F84_Restore.ipsw)
  Command: <code>shasum -a 256 &lt;ipsw&gt;; ipsw extract --kernel &lt;ipsw&gt;; ipsw kernel version &lt;kernelcache&gt;</code>. Revision: `759eb61b6b8d475de5b3d1b39e1de1f5294e8d9a`.
- `host`: [dyld cache iOS 26.5, 4261 images, 83 subcaches; 1208 SMSTART SM and 1287 SMSTART ZA in 11 subcaches. Sampled functions with names include \_sme\_sgemm, \_sme\_strsm and \*\_SME2.](https://updates.cdn-apple.com/2026SpringFCS/fullrestores/140-25976/000BB0A6-045B-47FF-AE4E-D8BF722E24FD/iPad17%2C1%2CiPad17%2C2%2CiPad17%2C3%2CiPad17%2C4_26.5.2_23F84_Restore.ipsw)
  Command: <code>ipsw extract --dyld -a arm64e &lt;ipsw&gt;; scan 4-byte aligned words for SMSTART SM (0xd503437f) and SMSTART ZA (0xd503457f)</code>. Revision: `759eb61b6b8d475de5b3d1b39e1de1f5294e8d9a`.
- `source`: [Updated XNU 12377 Prime X3 \(CPU 7\) scheduler patch: default edge-prime-cpu=7, lock-free 8-slot seqlock GPU render lease, Prime CPU 7 bound\_runq pinning for role &gt;= 3 GPU render threads \(drained safely in sched\_clutch and sched\_edge shutdown\), WindowServer \(role == 2\) A715 steering during active render, atomic per-CPU 2-bit role published from processor\_state\_update\_&\#123;from\_thread,idle&\#125;\(\) for safe takeover with SCHED\_STIR\_POT, and TH\_BUCKET\_SHARE\_DF/FG interactivity floor in sched\_clutch.c. Patch series applies cleanly across xnu-12377; concurrent seqlock verified under ASan/UBSan.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/patches/xnu-12377/sheng-edge-prime-cpu.patch)
- `host`: [27 patches on xnu-12377.121.6; mach.development.bcm2837 links, 19789128 bytes, arm64e MH\_EXECUTE with LC\_DYLD\_CHAINED\_FIXUPS \(pointer format 7\). The prelink step stops: the input is MH\_FILESET.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/configs/sheng_ipados26_defconfig)
  Command: <code>./unixnu defconfig sheng_ipados26_defconfig -D ../UniXNU-sheng; ./unixnu kernel -D ../UniXNU-sheng</code>. Revision: `4ed86f68213ed7dc83726987c2d3a78b7c16114a`.
- `host`: [298 entries, base 0xfffffe0007004000, 585131 fixups in pointer format 8, 0 symbols in every entry. For the 31 prelink roots \(30 with code, 7 kernel resources\): 1864 kernel targets, 47807 pointer sites, 42027 branch sites.](https://updates.cdn-apple.com/2026SpringFCS/fullrestores/140-25976/000BB0A6-045B-47FF-AE4E-D8BF722E24FD/iPad17%2C1%2CiPad17%2C2%2CiPad17%2C3%2CiPad17%2C4_26.5.2_23F84_Restore.ipsw)
  Command: <code>parse LC_FILESET_ENTRY, LC_DYLD_CHAINED_FIXUPS and kext __TEXT_EXEC branches of the decompressed kernelcache</code>. Revision: `4ed86f68213ed7dc83726987c2d3a78b7c16114a`.
- `source`: [The XNU patch records Mach receive waits for the selected thread and handles trapped PMU reads during profiling.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/patches/xnu-12377/sheng-main-thread-profile.patch)
- `device`: [iPadOS 27.0.1 \(24A446\): the app installs over USB, launches and stays usable, with no EXC\_GUARD or SIGBUS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/patches/xnu-12377/sheng-appsync-user-trust.patch)
  Command: <code>ideviceinstaller -i &lt;unsigned, decrypted arm64 IPA&gt;; launch the app; idevicesyslog</code>. Revision: `f188b857dd6443e6f81ccebd69d99a3d133585a1`.
- `device`: [On sheng, macOS 27.3 build 26C5035r booted and automatically logged into the unixnu admin account with UID 501.](https://github.com/rponeawa/UniXNU-sheng/blob/ef84485040ae364c91caeeed3a1a342a9b40d89d/reports/sheng-macos27-first-boot.json)
  Command: <code>scripts/run-sheng-unattended.sh sheng-macos27-inherited-prime.img 7500</code>. Revision: `c30fec292042b44537bf764468e6a15d658f21b6`.
- `host`: [The ordered XNU patch series supplies the board platform-sleep hook, bounded resume signaling and the power-manager enable gate. The full 8 GiB macOS kernel built and prelinked locally.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-sleep-wake.md)
  Command: <code>configured macOS kernel build, production ABI audits and existing diagnostic host checks</code>. Revision: `5d8fedb97a1834db292fdc8f2b09b95c2c9fdb2e`.
- `host`: [Driver and board host checks passed with ASan/UBSan, including scan channels, sleep-aware ages, current scan-result timestamps and association events. The exported ABI check preserves all 24 functions. The complete macOS kernel built and prelinked successfully.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/macos-wifi-wake.md)
  Command: <code>Existing driver lifecycle, cfg80211, supplicant, board scan, association and sleep checks</code>. Revision: `c8f9e6b939c84aa6517aca8f740435fe3d98d846`.
- `host`: [Added XNU PSCI CPU\_SUSPEND idle enter/resume hooks with timer migration and PoC cache cleaning of BootCpuData, CpuDataEntries, cpu\_ttep, and wake\_abstime before arm64\_platform\_sleep\_hook\(TRUE\), plus refined edge-ep-bg-keep in sheng-edge-prime-cpu.patch; all host checks PASS.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/patches/xnu-12377/sheng-psci-idle.patch)
  Command: <code>python3 scripts/check-sheng-sleep-host.py &amp;&amp; python3 scripts/check-cpufreq-snapshot-host.py &amp;&amp; python3 scripts/check-thermal-policy-host.py</code>. Revision: `28894cc75e8a8ea815b7ece6683a3bc674e0b14e`.
- `host`: [Temporary workaround for deterministic dyld arm64e slice offset 0x120000 initial-page CS mismatch on macOS 27.3 \(26C5035r\) so fsck/launchd can spawn while root cause is investigated. Logs once; all other binaries and pages keep full enforcement. Host patch check PASS; pending CI and device verification.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/patches/xnu-12377/sheng-tmp-dyld-initial-page-workaround.patch)
  Command: <code>git apply --check (base and +9 shifted) against xnu-12377.121.6 bsd/kern/mach_loader.c</code>. Revision: `5c0e2a72092df81cdc02ebf69f6d40a1204c8bd1`.
- `source`: [v1.2.0 pins xuliji/AppleKeyStoreState sheng-v1.2.0 at 3d704ec \(PR \#14 plus compile qualification\), enables aks-nopass-unlocked=1, and pins xuliji/ArmCpu sheng-v1.2.0 at 2194370. Keybag crypto and closed-boundary tests passed in the fork. First-unlock device acceptance pending.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/.gitmodules)
- `source`: [The XNU patch series now applies sheng-arm64-tlbirange.patch: FEAT\_TLBIRANGE is declared for the SM8550 Cortex-X3/A715/A710/A510 cores and the tlb-rmi assembler extension is enabled at the range TLBI inline asm sites. This replaces per-page/whole-process TLB invalidation for large ranges and madvise reference clearing; adapted from the OnePlus Pad 2 Pro v1.3.0 range-TLBI patch \(upstream PR \#419\). No USB or packaging behavior changes.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/patches/xnu-12377/sheng-arm64-tlbirange.patch)
- `source`: [Opt-in daemon E-core placement added as a device XNU patch from UniXNU core PR \#442: boot arg sched-daemon-ecore=0\|1\|2, default off, steers launchd daemon SHARE\_DF threads to the E pset \(level 2 also adaptive daemons\), leaves applications/higher QoS/drivers untouched. Applies cleanly to xnu-12377.121.6 with the local core patch state; no default boot argument or ABI change. Kernel build is verified by the package CI.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/patches/xnu-12377/arm64-daemon-ecore-pinning.patch)

## video {#video}

`implemented`

Components: `QcomIris`.

### Hardware and dependencies {#video-inputs}

- VPU firmware qcom/sm8550/sheng/vpu30\_4v.mbn of proprietary-files.txt.
- Linux iris sources at the revision drivers/QcomIris/tools/source-lock.json pins, for the buffer calculator and the HFI definitions; the 10-bit output and reference picture sizes follow the current mainline iris driver.
- The VideoToolbox paravirtualization host and transport of the UniXNU board family \(BSD-2-Clause-Patent\), adapted to this board's decoder device.

### Configuration {#video-configuration}

- The VPU is iris at 0xaa00000 with its own SMMU domain; the SoC kit supplies the video clock controller and the apps SMMU domain.
- VideoToolbox finds AppleVideoToolboxParavirtualizationDriver and sends its decoder sessions to the kernel host \(drivers/QcomIris/kernel/VtHost.cpp\), which decodes on the iris decoder device \(IrisMedia.cpp\), a stateful V4L2-shaped interface over the iris session.
- 8-bit streams decode to NV12 and 10-bit streams to P010, into the player's pixel buffers where their layout fits and into the host's own buffers otherwise.

### Procedure {#video-procedure}

- Run sh drivers/QcomIris/tools/check.sh \(the iris core, session, SMMU and decoder device host tests\) and python3 scripts/check-video-platform.py.
- Build the image, boot with log-video=1 and play H.264 and HEVC clips; read \[video\], \[video vt\] and \[video media\].

### Development findings {#video-findings}

- On macOS 27.3 the VPU powers on, loads its firmware and decodes H.264: a 1280x720 clip of 60 frames returned 60 pictures through VideoToolbox.
- HEVC decodes: a 3840x2160 10-bit stream \(the aerial wallpaper\) plays on the desktop. Three things were needed to start a session. The coded size is kept rounded up to the codec's block \(32 for HEVC, 16 for H.264\) as the firmware is told it, because the firmware sizes its internal buffers from that size and refused a co-located motion vector buffer sized for 2160 lines. The HEVC persist buffer holds 768 bytes of three-dimension user data for each of its 32 pictures, as the firmware's own driver sizes it. The partial data buffer is queued for no codec the decoder lists \(the firmware names it AV1 only\). vt-hevc=0 leaves the HEVC decoder unlisted.
- The decoder gives its pictures in decode order, each as soon as it is decoded, as the host VideoToolbox expects: the display delay controls \(enabled, delay 0\) set the firmware property HFI\_PROP\_DECODE\_ORDER\_OUTPUT \(0x0300015b, a u32 on the bitstream port; the number is entry 0x5b of the firmware decoder's property table, which the pinned iris header does not name\). In display order the firmware held pictures back until an idle drain, the host handed them over after the wallpaper extension had let its session go, and VideoToolbox's guest decoder aborted in the extension \(it takes its lock again when the last picture's handler releases the session\). vt-order=0 keeps display order.
- The boot log keeps the VideoToolbox host's last 64 diagnostic lines \(\[video vt log\]\).
- The VPU reads and writes memory past the CPU's caches: the decoder device flushes a bitstream before it is queued and new picture memory when it is first mapped, and the host flushes a picture buffer before it reads it.
- A 10-bit stream's reference pictures are sized as QC10C and its output as P010, as mainline does; the 10-bit 4K stream decodes on hardware. The pictures' colours have not been compared with a reference yet.
- With log-video=1 the firmware is told a debug level at init \(errors, fatal and high messages; it writes none otherwise\), and the boot log keeps its last four messages \(\[video fw\]\) and its error messages in full \(\[video fw error\], without its version lines\).
- The VPU's buffers are pageable memory that prepare\(\) wires. A 4K session needs 150 to 440 MiB of internal buffers \(50 MiB bitstream bin, 33 MiB of motion vectors per four pictures, 12.6 or 16.8 MiB per reference picture\); the system runs with tens of MiB free, a wired kernel allocation is refused at once there, and wiring waits for pages. The \[video alloc\] row shows a refused buffer \(pages, step, result\) and the physical address bits the VPU's table reaches \(36\). A start failure reaches the client with the session's own error number, which the last word of \[video media\] shows.
- HEVC decoder configuration retains complete parameter-set NAL units; reduced frame delivery is selected explicitly.
- Extracted drivers/QcomIris into the standalone UniXNU/QcomIris submodule with 4-tile AirPlay light-session budget and SurfaceRelease leak fix.
- Bumped drivers/QcomIris submodule to 3944d594347d \(QcomIris\#4 linear UBWC stride omission, AV1 TD order, macOS IOSurface release; QcomIris\#5 encoder 420f/HEVC Main10/B-frame fixes\).
- VideoProbe routes its power votes through QcomPMGR and its host checks pass.

### Completion criteria {#video-completion}

- H.264 and HEVC, 8 and 10 bits, decode on hardware; the aerial wallpaper plays from the HEVC decoder.

### Current limits {#video-limits}

- No encoder is offered.
- The pictures' colours have not been compared with a reference.

### Next action {#video-next_action}

- Compare decoded 10-bit pictures with a reference decoder.

### Evidence {#video-evidence}

- `device`: [\[video\] stage 6; \[video vt\] stage 2, 27 sessions, 60 frames handed over with pictures; \[video media\] 4808 sessions opened, 1 source change at 1280x720 8-bit, 60 bitstream buffers queued, 60 pictures returned, 4807 sessions failed with 0x01000005 \(HEVC\). No GPU hang in the run.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/BootLog.c)
  Command: <code>fastboot boot boot.img (log-video=1 diag=1); the test agent transcodes a 1280x720 H.264 clip with avconvert</code>. Revision: `9252d988c0b668bc1f68c3e482951c8b2b33abc1`.
- `host`: [The production VideoToolbox parameter-set parser accepts the complete 2416-byte HEVC configuration, including its SEI NAL, and rejects a truncated NAL under ASan and UBSan. The full-rate decoder delivery change compiles in the macOS arm64e kernel.](https://github.com/UniXNU/UniXNU-sheng/commit/9ea98e5b491c96883e5ea55659d8e0b9feb7ab33)
  Command: <code>python3 scripts/check-vt-parameters-host.py video-probe.mp4</code>. Revision: `9ea98e5b491c96883e5ea55659d8e0b9feb7ab33`.
- `host`: [On Apple M1 Pro, hardware decoding returns all 120 8-bit frames and all 12 3840x2160 10-bit frames without drops. Explicit NV12 and P010 outputs match FFmpeg at all 1880 and 1920 sampled components respectively.](https://github.com/UniXNU/UniXNU-sheng/commit/9a2ef561f225a440695f4304f608b62f90f208a3)
  Command: <code>video-probe video-probe.mp4 --require-hardware; video-probe video-probe-10bit.mp4 --require-hardware; python3 scripts/compare-video-probe.py FIXTURE VIDEO_LOG --sample INDEX</code>. Revision: `9a2ef561f225a440695f4304f608b62f90f208a3`.
- `host`: [Bumped drivers/QcomIris to 0fe88e30dcf171ba12861ab60216fb4f120dcad5 \(UniXNU/QcomIris\#1: 7 Gen2 HFI/session fixes, AV1 hardware decode, VP9/AV1 VideoToolbox wiring behind vt-vp9/vt-av1 default 1, and regression tests\) and added cleanToPoc\(\) after bzero\(\) in package/VideoProbe.cpp. All 10 QcomIris host test suites PASS. Host-verified only; awaiting on-device verification.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/VideoProbe.cpp)
  Command: <code>bash drivers/QcomIris/tools/check.sh</code>. Revision: `80f5551caab4f028bbdd38b1ee5640125166fe2b`.
- `host`: [Bumped drivers/QcomIris to 023b83fea6f9a2bac9fcf3ac013d525168aa9414 \(UniXNU/QcomIris\#2\): forward HFI\_PROP\_AV1\_FILM\_GRAIN\_PRESENT and HFI\_PROP\_AV1\_SUPER\_BLOCK\_ENABLED on the output port after SOURCE\_CHANGE, record SetStage cap value, reject unsupported encoder codecs before HFI\_CMD\_OPEN, allow AV1 display-delay \(decode-order\) control, reset parameterSetsSize for VP9, and skip duplicating in-band AV1 OBU\_SEQUENCE\_HEADER. All 11 ASan/UBSan host suites and 9/9 AV1 OBU parser tests PASS. Pending hardware retest for AV1.](https://github.com/UniXNU/QcomIris/commit/023b83fea6f9a2bac9fcf3ac013d525168aa9414)
  Command: <code>bash drivers/QcomIris/tools/check.sh</code>. Revision: `023b83fea6f9a2bac9fcf3ac013d525168aa9414`.
- `host`: [Bumped drivers/QcomIris to d037ff989b174053979275f0cb444811fa397c86 \(UniXNU/QcomIris\#3\): track HFI\_GEN2\_PICTURE\_NOSHOW separately from f-&gt;error and recycle non-display frames without dropping the shared timestamp in VtHost, fixing AV1/VP9 multi-frame temporal unit drops \(hl=2 25%, hl=1 48%\). All ASan/UBSan host suites PASS.](https://github.com/UniXNU/QcomIris/commit/d037ff989b174053979275f0cb444811fa397c86)
  Command: <code>sh drivers/QcomIris/tools/check.sh</code>. Revision: `d037ff989b174053979275f0cb444811fa397c86`.
- `source`: [VideoProbe and video-stack changes arrived on the earlier platform-sleep branch and are unchanged in v1.2.0. No video host check was rerun for this build.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/VideoProbe.cpp)
- `host`: [Bumped drivers/QcomIris from 3944d594347d to cba5d6ae65e3 \(3944d594 + UniXNU/QcomIris\#6 + \#8 + \#13 + the test-only af9201c fix\). \#6 keeps the device session across dfin flushes and pauses and resyncs a fresh session at a sync sample; \#8 returns HEVC Main/Main 10 decoder capabilities for dcap; \#13 retries refused or timed-out firmware init and wakes the init waiter. The pinned tree's own vthost\_host was already red at tests/vthost\_host.cpp:1170 after \#4 stopped sending HFI\_PROP\_UBWC\_STRIDE\_SCANLINE for linear output; af9201c drops that stale expectation. All QcomIris host suites PASS \(buffers, core, hfi, iova, mmu, session decoder+encoder, system, vpu, media, vthost 4 decode + 2 encode, direct iris-encoder\). Host-verified only; HEVC dcap, pause/restart and init-retry need on-device playback and session tests.](https://github.com/UniXNU/QcomIris/pull/6)
  Command: <code>ARM_SMMU_4K_DIR=&lt;ArmSmmu4K kit&gt; bash drivers/QcomIris/tools/check.sh</code>. Revision: `cba5d6ae65e3c154435d54fafb62e1c40ce202e9`.
- `host`: [The board VtHost checks against the new pin PASS: the IOSurface LRU/holder/Dfub host check and the HEVC parameter-set parser check \(complete 70-byte hvcC atom accepted, truncated NAL rejected\) both pass. The parameter check used a synthetic hvcC fixture, not a camera or media file.](https://github.com/UniXNU/QcomIris/pull/8)
  Command: <code>python3 scripts/check-vt-surface-cache-host.py &amp;&amp; python3 scripts/check-vt-parameters-host.py &lt;hvcC fixture&gt;</code>. Revision: `cba5d6ae65e3c154435d54fafb62e1c40ce202e9`.

## camera {#camera}

`implemented`

Components: `QcomCamera`.

### Hardware and dependencies {#camera-inputs}

- SM8550 Titan 780 CAMSS register maps, clocks, IRQs, and SMMU SIDs verified against upstream Linux \(sm8550.dtsi, gcc-sm8550.c, camcc-sm8550.c, i2c-qcom-cci.c, camss-csiphy-3ph-1-0.c, camss-csid-gen3.c, camss-vfe-gen3.c\).
- macOS 27.3 \(26C5035r\) IOUSBHostFamily ABI fixture scripts/usb-uvc-26C5035r.json \(SHA-256 d1003b5143ffd88439b4d45b6017f587171cfe6855660bed05370a2ea5db9fe9\).

### Configuration {#camera-configuration}

- drivers/QcomCamera is a submodule of https://github.com/UniXNU/QcomCamera \(commit e84684dd850a3c9e4bd5dd3c1ed680af861c92af\).
- On macOS 27.3, enabled by default \(cam=0 disables\) and started asynchronously after USB initialization in package/CameraProbe.cpp; other targets remain gated by cam=1.
- Pure-kernel Virtual UVC 1.1 host controller \(package/ShengVirtualUvc.cpp\) subclasses AppleUSBHostController and AppleUSBHostPort so built-in macOS UVCAssistant/cameracaptured expose probed sensors with zero userspace extensions or signing.
- package/BootWatchdogPolicy.c keeps com.apple.cameracaptured enabled on macOS 27.3 \(still disabled on non-macOS targets\).
- Uses shared active RPMh TCS 2 serialized under AppsSmmuLock without enabling RSC\_DRV\_IRQ\_ENABLE bit 2.

### Procedure {#camera-procedure}

- Run drivers/QcomCamera/tools/check.sh \(8 ASan/UBSan host tests including RAW10-&gt;YUY2 and grab\_yuy2, arm64e section placement, mainline register verification\).
- Run package/tests/sheng\_uvc\_host.cpp with ASan/UBSan and -Werror.
- Verify all 385 AppleUSBHostController and 343 AppleUSBHostPort PAC vtable slots with scripts/build-sheng-uvc.py against scripts/usb-uvc-26C5035r.json.
- Verify live rear/front capture in Photo Booth / FaceTime on sheng hardware.

### Development findings {#camera-findings}

- Supports rear S5KJN1 \(4080x2296 RAW10 GRBG -&gt; 1280x720 YUY2 @ 30fps, PID 0x8551\) and front OV32D40 \(3264x1836 RAW10 BGGR -&gt; 1280x720 YUY2 @ 30fps, PID 0x8550\), plus optional rear depth OV02B1B probe.
- Rear enumerates on port 1 and front on port 2 so front matches first in IOKit LIFO discovery as default systemPreferredCamera.
- Only physically probed sensors are published as virtual USB ports; HW start failures throttle retries to 500 ms and idle Bulk-IN closes sensors after 500 ms.
- Uses IOLockSleepDeadline/IOLockWakeup with zero busy-polling and zero per-frame logging.
- ShengVirtualUvc.late.o places 210 B in \_\_TEXT,\_\_const and 464 B in \_\_TEXT,\_\_cstring; QcomCamera tables stay in \_\_DATA,\_\_firmware \(0 B in \_\_TEXT,\_\_const\).
- f6f2ff8 fixed SCR0.CLIENTPD polarity, top-down exact-SID APPS\_SMMU bypass sharing cb\_idx 69 without TLBSYNC \(fixing SMR\[9\] synchronous external abort\), BCM TCS votes \(CN0=0x60004001, MM0=0x60800200, MM1=0x60000001\), and CSID\_LITE edge-rising INTIDs \(637/408\).
- e84684d switched per-frame cache maintenance from dc civac over full 11.2 MiB pool to dc ivac over sensor raw\_bytes using ctr\_el0 cache line size \(7.14 MiB for front OV32D40\).
- On branch feat/sheng-dpu4-latest, bumped drivers/QcomCamera to 8d4d131 \(PR \#1 BT.709 ISP color pipeline\) and set package/ShengUvcProto.h bMatrixCoefficients=1 \(BT.709\) with updated package/tests/sheng\_uvc\_host.cpp.

### Completion criteria {#camera-completion}

- Both sensors probe, stream RAW10 via VFE\_LITE/CSID\_LITE, debayer directly to 1280x720 YUY2, and deliver frames to macOS apps via pure-kernel Virtual UVC 1.1 on hardware.

### Current limits {#camera-limits}

- e84684d cache invalidation optimization and rear S5KJN1 switching await post-CI hardware re-check; f6f2ff8 was verified live in Photo Booth on sheng macOS 27.3 with zero crash.

### Next action {#camera-next_action}

- Run full macOS 16K package CI and re-verify e84684d live capture and rear/front switching on sheng hardware.

### Evidence {#camera-evidence}

- `host`: [All 8 ASan+UBSan+-Werror host test suites, freestanding arm64e compile and section checks \(\_\_TEXT,\_\_const = 0 B\), and verify-mainline.py passed.](https://github.com/UniXNU/QcomCamera/commit/e84684dd850a3c9e4bd5dd3c1ed680af861c92af)
  Command: <code>./tools/check.sh</code>. Revision: `e84684dd850a3c9e4bd5dd3c1ed680af861c92af`.
- `device`: [Both Rear and Front cameras enumerated via ShengVirtualUvcController; Photo Booth rendered live video cleanly with zero crash or reboot, and cooled cleanly after closing.](https://github.com/UniXNU/QcomCamera/commit/f6f2ff87e8e41bda66372098c305408bef988bb7)
  Command: <code>Photo Booth live test on sheng macOS 27.3 (26C5035r)</code>. Revision: `f6f2ff87e8e41bda66372098c305408bef988bb7`.
- `host`: [PASS sheng\_uvc\_host: validated UVC 1.1 182 B config descriptor tree, YUY2 GUID, 1280x720@30fps frame descriptor, UTF-16LE string descriptors, 34 B Probe/Commit defaults, 12 B payload headers, and 29-chunk Bulk-IN frame reassembly.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/sheng_uvc_host.cpp)
  Command: <code>clang++ -std=c++20 -O1 -g -Wall -Wextra -Werror -Wshadow -Wconversion -Wsign-conversion -fsanitize=address,undefined package/tests/sheng_uvc_host.cpp</code>. Revision: `e84684dd850a3c9e4bd5dd3c1ed680af861c92af`.
- `host`: [PASS PAC VERIFY: 385 AppleUSBHostController + 343 AppleUSBHostPort vtable slots signed with original 26C5035r diversities, 219 bindings, 4 data symbols, uvc-bindings.S/uvc-addresses.S assembled cleanly, llvm-objcopy globalized \_\_GLOBAL\_\_sub\_I\_ShengVirtualUvc.cpp, and CameraProbe.cpp + QcomCameraDarwin.cpp compiled cleanly against MacOSX.sdk Kernel headers.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-sheng-uvc.py)
  Command: <code>xcrun clang++ -target arm64e-apple-macos27.0 -mkernel -std=gnu++2b -Oz -Wall -Wextra -Werror package/ShengVirtualUvc.cpp + verify_uvc_object(scripts/usb-uvc-26C5035r.json)</code>. Revision: `e84684dd850a3c9e4bd5dd3c1ed680af861c92af`.

## rotation {#rotation}

`implemented`

### Hardware and dependencies {#rotation-inputs}

- SM8550 ADSP QSH SNS accelerometer stream \(existing SNS\_CLIENT\_SVC client\), the sheng native 3048x2032 landscape frame mapping calibrated by PR \#360, and macOS 27.3 SkyLight/MonitorPanel display rotation with public CGDisplayRotation read-back.

### Configuration {#rotation-configuration}

- als=2 enables the existing QSH ALS client; the 10 Hz accel stream is multiplexed on the same QRTR port and needs no extra service hook or board kernel argument \(orient=0 is a diagnostic opt-out\).
- ShengOrientFilter.h is the integer kernel front end \(unit normalisation, 4/8 low-pass, magnitude/flat gates, 196% quadrant hysteresis, 350/400 ms dwell\). ShengOrient.cpp publishes ShengOrient 0/90/180/270, ShengOrientSeq and diagnostics on the ShengOrient IOKit service and messages clients only on a committed change.
- ShengRotatePolicy.c is the user-space policy: 600 ms settle/dwell, 1000 ms minimum interval, cover-forced 0 once when attached to a flat tablet, rotation lock, 2 s read-back verification and 2-60 s backoff, manual-rotation adoption.
- sheng-rotated LaunchAgent runs in LoginWindow and Aqua, reads Locked from org.erhai.sheng-rotated, rotates with SkyLight SLSSetDisplayRotation first and MonitorPanel MPDisplay -setOrientation: as fallback, reads back CGDisplayRotation, and restores the point size/2x scale only if the pixel mode changed or MonitorPanel was used.
- ErhaiStatus control auto-rotate is a preference-toggle of org.erhai.sheng-rotated Locked \(invert true, notify org.erhai.sheng-rotated.prefs\); the profile shows it by default.
- Display path keeps DPU9 4-layer multi-layer scanout as the macOS default. The GopFramebuffer d2367f9 pin already contains PR \#31 capabilities; board.toml adds PR \#329's QuartzCore assembly-surface and CoreUI part=9 fixups and ADT partially-occluded-display=0. The local single-layer fallback retains IOMFBDisableFlip and pins RGB layers 1:1 for a dpu-layers=1 diagnostic build.

### Procedure {#rotation-procedure}

- Run /opt/homebrew/bin/python3.14 scripts/check-sheng-rotate-host.py, scripts/check-qsh-als-host.py, scripts/check-sheng-dpu9-frontend-host.py --gop drivers/GopFramebuffer --kit &lt;Sm8550Platform&gt;, scripts/check-sheng-boot-switch-host.py and scripts/check-keyboard-cover-host.py.
- Build the macOS image and confirm status-addon.json rotation\_agent, the payload addon entries Library/ErhaiStatus/sheng-rotated and Library/LaunchAgents/org.erhai.sheng-rotated.plist, and the agent CDHash in the owner trust cache.
- On sheng, run /Library/ErhaiStatus/sheng-rotated --probe; rotate by hand with --set 0/90/180/270; then remove a rotation with respect to orientation and confirm the LaunchAgent follows the accelerometer.

### Development findings {#rotation-findings}

- The accel stream reuses the hardware-tested PR \#360 orientation path on the existing QSH ALS client: a separate QRTR port, service hook, kernel boot argument or boot-time cost is avoided; the only new wake-up is the ShengOrient property notification.
- The policy is the portable part of the OPPO Pad Mini sm8750-rotated agent \(BSD-2-Clause-Patent\), with its touch-driver notification removed because sheng's built-in digitizer follows display rotation without extra input changes.
- At the default 800/1200 mg and 196% thresholds the first orientation commits after 400 ms or five samples, changes after a 350 ms dwell, and the agent then waits its 600 ms settle and 1000 ms minimum interval; flat and shake samples hold the shown orientation.
- Hardware acceptance is pending: no physical sheng tablet was available. The 4-layer default rotation path, the dpu-layers=1 fallback and the 30-144 Hz timing switch after rotation are not device-verified; PR \#360's hardware run used dpu-layers=1 with RGB/YUV scale 1, while this build keeps multi-layer default with PR \#329's fixups.

### Completion criteria {#rotation-completion}

- The kernel orientation publisher, LaunchAgent policy, display fixups and ErhaiStatus control are wired and host-verified; device acceptance remains to be recorded.

### Current limits {#rotation-limits}

- No device boot or hardware rotation was possible here. A dpu-layers=1 diagnostic build \(now rotation-capable with 1:1 RGB and retained IOMFBDisableFlip\) is the fallback if the default 4-layer path does not rotate; it disables multi-layer/video planes and must be documented as a tradeoff.
- The ErhaiStatus control is an auto-rotate lock, not a manual orientation menu; manual picks are made in System Settings &gt; Displays &gt; Rotation and the agent adopts them until the tablet turns to another orientation.
- MonitorPanel fallback was located and type-checked on the macOS host; SkyLight is the PR \#360 hardware-verified sheng setter. Login-window-session preference domain behavior follows the reference agent and is not device-tested here.

### Next action {#rotation-next_action}

- Flash boot\_a only and run the hardware acceptance steps in reports/v1.2.1-rotate.md; record orientation, touch, HiDPI/letterbox, refresh-rate switching, cover behavior, lock persistence and battery/thermal results.

### Evidence {#rotation-evidence}

- `source`: [Kernel accel orientation front end multiplexed onto the existing ALS QSH client; orientation filter and ShengOrient publication/sequence are host-tested by scripts/check-qsh-als-host.py \(PASS 475 checks\).](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengAls.c)
- `source`: [Portable policy host test PASS 136 checks under ASan/UBSan: settle/dwell, interval, cover-forced 0 once and contact bounce, read-back confirmation, refusal/unconfirmed backoff, manual adoption, lock, observing-only blocked deadlines, degree-to-edge mapping.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/tools/sheng-rotated/tests/policy_host.c)
- `source`: [PASS: policy test, agent arm64e build/sign/stage/report and --probe on the host, LaunchAgent plist, ErhaiStatus preference-toggle wiring, display fixup/Gop \#31/DPU9 fallback and wrapper trust/staging checks.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-sheng-rotate-host.py)
- `source`: [Design choices, tradeoffs, hardware acceptance steps and remaining risks for the rotation stack.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/reports/v1.2.1-rotate.md)
- `host`: [After the first v1.2.1 CI build failed on the IOService::getPlatform\(\) conversion, added &lt;IOKit/IOPlatformExpert.h&gt; \(the same header ShengBootSwitch.cpp uses\). Kernel syntax-only compile PASS; the fix commit is included in the rebuilt image.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengOrient.cpp)
  Command: <code>xcrun clang++ -target arm64e-apple-macos26.0 -mkernel -std=gnu++2b -fsyntax-only -isysroot $(xcrun --sdk macosx --show-sdk-path) -I &lt;Kernel.framework headers&gt; package/ShengOrient.cpp</code>. Revision: `fe0d958df57352d3fe6d289e32812700eb67a2b9`.
- `source`: [License metadata: original build/check scripts and org.erhai.sheng-rotated.plist are MIT; adapted rotation agent/policy and PR-derived ShengOrient files stay BSD-2-Clause-Patent. No rotation logic changed; host checks pass.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-sheng-rotate-agent.py)

## osk {#osk}

`host-verified`

### Hardware and dependencies {#osk-inputs}

- OnePlus Pad 2 Pro macOS v1.3.0 userland/osk stack: OskPolicy.h, erhai-osk.m, TouchKeyboard.m, TouchKeys.h, TouchPad.h, tests and plists \(BSD-2-Clause-Patent\).
- sheng KeyboardCover.cpp: ShengKeyboardCover publishes ShengCoverAttached and identifies as 0x15d9:0x00a3; its HID node persists across detach. ShengHidInput NativeHidInput publishes the built-in touch digitizer with touch-split=1 \(primary usage 0x0d/0x04, Built-In, product Offline touch digitizer\) and a Virtual-transport keyboard.
- Host macOS SDK \(xcrun clang/codesign\), 16 KiB owner trust cache from build-boot-runtime-sheng.py, and the addon prefixes Applications/Library already used by ErhaiStatus and sheng-rotated.

### Configuration {#osk-configuration}

- macOS 27.3 addon\_tools is \[build-display-override.py, build-sheng-rotate-agent.py, build-sheng-osk.py\]; build-sheng-osk.py signs both products at UNIXNU\_PAGE\_SIZE=16384 with SHENG\_OSK\_TARGET=arm64e-apple-macos14.0.
- The app is signed with com.apple.developer.hid.virtual.device, com.apple.private.SkyLight.accessibility.ui and com.apple.private.tcc.allow \[kTCCServiceAccessibility\]; the daemon with com.apple.private.accessibility.visuals. Both CDHashes go to the owner trust cache via the runtime wrapper.
- LaunchAgents org.erhai.sheng-osk and org.erhai.sheng-touchkeyboard run in LoginWindow and Aqua; sheng-osk lives at /Library/ErhaiStatus/sheng-osk and the palette InputMethodKit app at /Library/Input Methods/ShengTouchKeyboard.app. No kernel argument, text fixup, submodule or ABI change.

### Procedure {#osk-procedure}

- Run python3 scripts/check-sheng-osk-host.py, then the regression checks scripts/check-sheng-rotate-host.py, scripts/check-keyboard-cover-host.py, scripts/check-keyboard-service-host.py, scripts/check-log-formats.py and scripts/check-sheng-boot-switch-host.py.
- Build a private macOS image for the user's identity and preserved Data, flash only boot\_a, and do not Initialize. On the tablet run /Library/ErhaiStatus/sheng-osk --probe --stderr, then the app's --check-hid, --check-touch and --layout.
- Run the matrix in tools/sheng-osk/README.md: login window and lock screen with no keyboard and with the cover attached; Aqua icon/tap-to-raise/caret; cover attach/detach and external USB/BLE keyboards; touchpad; halves; 0/90/180/270 rotation and 30-144 Hz; sleep/wake; Touch ID coexistence.

### Development findings {#osk-findings}

- The reference userland stack ports without kernel changes: sheng's cover truth is ShengKeyboardCover ShengCoverAttached rather than erhai-keyboard-in-use, and the always-registered cover HID node is excluded from external keyboards by VID 0x15d9, PID 0x00a1-0x00a4. NativeHidInput's keyboard has transport Virtual and its digitizer, trackpad and ShengAlsHidService are Built-In, so they do not suppress the OSK.
- sheng's touch read uses the built-in NativeHidInput digitizer: primary usage Digitizer/Touch Screen and Built-In, with the combined Offline HID input probe service and generic primary-usage matching as fallbacks. The reference's Sm8750TouchScreen lookup is gone.
- SkyLight spaces, TISEnableInputSourceWithOptions and \_AXUIElementGetWindow are resolved by dlsym at run time; the public TISEnableInputSource and an optimistic window attribution are fallbacks. This avoids private framework links on the builder host while keeping the 27.3 tablet behavior.
- The reference's power+volume screenshot watcher \(ErhaiButtons/ScreenshotKeys.h\) is sheng's ShengButtons service \(area screenshot\): the desktop ShengTouchKeyboard injects Shift-Command-3 through its virtual keyboard and declines while CGSSessionScreenIsLocked, while sheng-osk toggles the locked-screen keyboard choice as the reference daemon does; scripts/check-sheng-osk-host.py now requires the sheng watcher and no reference ErhaiButtons lookups.
- Host evidence: the adapted policy/key/trackpad C++ tests pass under ASan/UBSan; the addon tool produces exactly two signed thin arm64e Mach-Os, both ad-hoc at 16 KiB pages; codesign reports the expected identifiers and restricted entitlements; the wrapper scans the rotation agent plus both OSK executables and validate\_osk\(\) accepts them only when both CDHashes are in the trust list; a stripped no-entitlement copy's --probe runs and reports ShengKeyboardCover/sheng-osk state.
- An ad-hoc signed binary carrying these restricted entitlements is SIGKILLed before main\(\) on a host Mac with no owner trust cache \(rc 137 in this session\); without entitlements IOHIDUserDeviceCreateWithProperties returns NULL. The reference's OSK relies on the custom trust cache making its CDHash trusted; sheng's owner trust cache and AMFI platform validation are the same mechanism, but tablet acceptance \(--check-hid\) remains unconfirmed.

### Completion criteria {#osk-completion}

- On the tablet with no hardware keyboard, the semitransparent keyboard appears at the native login window and lock screen and types into the password field; a finger raises it when suppressed and the hide key dismisses it.
- In Aqua, the menu-bar keyboard icon shows/hides it, a tap in a text field raises it, leaving the text lowers it, and the hardware cover/external-keyboard rules hide it again; typing on the real keyboard lowers it.
- Touchpad mode moves/clicks/scrolls, split halves and 0/90/180/270 rotation keep the panel and key hit-testing aligned with sheng's 4-layer rotation, and no new boot regression, args or addon failure appears.

### Current limits {#osk-limits}

- No tablet run yet: this is host-verified only. The virtual HID entitlement, TCC Accessibility/Input-Monitoring acceptance, the NativeHidInput digitizer read, InputMethodKit/TIS selection and the login/lock panel stacking must be confirmed with --check-hid, --check-touch and the matrix above.
- The menu-bar ErhaiStatus split/IconOnly controls and detached-cover typing history \(reference erhai-keyboard-in-use\) are not ported; sheng's cover rule is physical ShengCoverAttached only. The screenshot chord is host-verified in area screenshot and adds the kernel ShengButtons service; no tablet run exists for it.
- If the owner trust cache does not accept these restricted entitlements on sheng, AMFI kills the app and daemon. The fallback is the upstream \#360 kernel-backed ShengVkbdDevice route plus a trimmed companion, which needs a dedicated kernel extraction and hardware run; no kernel fallback is included here.

### Next action {#osk-next_action}

- Build a private dev image with the OSK addon tool, flash boot\_a only, and collect --probe/--check-hid/--check-touch output and the login/lock/touchpad matrix. If the gate fails, schedule the kernel VKBD extraction from PR \#360 in a separate dedicated build.

### Evidence {#osk-evidence}

- `source`: [Sheng adaptation of OskPolicy.h: cover classification uses ShengKeyboardCover 0x15d9:0x00a1-0x00a4 and ShengCoverAttached; notification names are org.erhai.sheng-osk.mode/seen; NativeHidInput Virtual and Built-In rules remain from the reference. Adapted pure-C tests cover the sheng IDs and notification names.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/tools/sheng-osk/OskPolicy.h)
- `source`: [Builds, signs and stages the policy daemon and palette keyboard app plus two LaunchAgents as an addon tool; report.json carries both CDHashes, identifiers, paths and entitlements. build-boot-runtime-sheng.py validate\_osk\(\) consumes that report and requires both CDHashes to be in the trust list.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/build-sheng-osk.py)
- `host`: [PASS sheng userland OSK: adapted policy \(ASan/UBSan\) and key/trackpad tests, signed/staged 16 KiB ad-hoc binaries with expected restricted entitlements and Info.plist/IME metadata, LaunchAgents, no-entitlement probe output, wrapper CDHash scan and validate\_osk\(\) \(including an untrusted-report rejection\), and 976/1000-byte args plus 7/32 fixups.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-sheng-osk-host.py)
  Command: <code>python3 scripts/check-sheng-osk-host.py</code>. Revision: `958fd5a794bf423f086bc421eba3030e8c7b47e9`.
- `host`: [PASS sheng userland OSK with the sheng ScreenshotKeys watcher: both products rebuilt/signed at 16 KiB ad-hoc with expected identifiers/entitlements, desktop Shift-Command-3 injection and locked-screen toggle statically checked, no-entitlement probe and wrapper validate\_osk\(\) checks, 976/1000 args and 7/32 fixups. Representative build-dependent CDHashes: daemon 68663f162ec76d6ea953e428f1a20e4cdf29578a, app 0e74ba0d0c314faf5c8656faafc15e5b1d15437d.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-sheng-osk-host.py)
  Command: <code>/opt/homebrew/bin/python3.14 scripts/check-sheng-osk-host.py</code>. Revision: `99f9825799e3a60ab7f5b82c2c647b05a5d4b1d3`.

## screenshot {#screenshot}

`host-verified`

### Hardware and dependencies {#screenshot-inputs}

- Reference v1.3.0 hardware screenshot chord: drivers/soc/input/ErhaiButtons/KeyCombo.h \(150 ms combine delay, the near key held back when first, screenshot at the first release, a 1500 ms held chord becomes the power long press, the far volume key ends it\) and userland/osk/ScreenshotKeys.h \(watches ErhaiButtons; TouchKeyboard.m injects Shift-Command-3 as four HID reports; erhai-osk.m toggles the system keyboard on the login window and lock screen\).
- sheng ButtonProbe.cpp raw report 2 levels: power = 1&lt;&lt;1, volume up = 1&lt;&lt;2, volume down = 1&lt;&lt;3. sm8550-xiaomi-sheng.dts maps PON RESIN to KEY\_VOLUMEDOWN and PM8550 GPIO6 to KEY\_VOLUMEUP, so the PON key beside power is reported as volume down here; the reference's PON RESIN key is volume up.
- macOS loginwindow's 350 ms power debounce, sheng's 420 ms short-press stretch, the locked-keybag direct sleepSystem\(\) and the dark-panel/sleep wake press in ButtonProbe.cpp.

### Configuration {#screenshot-configuration}

- ShengButtonCombo.h is a pure C++17 header \(no kernel headers, heap or floating point\). ButtonProbe.cpp calls update\(\) on the raw levels and at nextDeadlineMs\(\) \(150 ms near hold, 1500 ms long press\) beside the existing 420 ms power-stretch deadline; a completed chord withdraws power and the near key from report 2, cancels lockScreenPowerSleep and the stretch, and calls sheng\_buttons\_screenshot\_publish\(count\). A press that does not complete the chord keeps the existing power and volume handling; a wake press, dark panel, system sleep or missing service disables the chord.
- ShengButtons.cpp is a small IOService modeled on ShengOrient.cpp, started from SourceStorage in the macOS-only block after ShengBootSwitch and before ShengOrient; it sets ShengScreenshots and messages clients only on a completed chord. No kernel boot argument, text fixup, addon tool, submodule or ABI change.
- tools/sheng-osk/ScreenshotKeys.h watches IOServiceMatching\("ShengButtons"\) with kIOGeneralInterest and kIOMessageServicePropertyChange. ShengTouchKeyboard \(desktop, unlocked\) calls letGo, touch\_shortcut\(0x0a, 0x20, reports\) and sends four reports; sheng-osk toggles between ERHAI\_OSK\_SYSTEM and ERHAI\_OSK\_UP as the reference daemon does.

### Procedure {#screenshot-procedure}

- Run /opt/homebrew/bin/python3.14 scripts/check-screenshot-host.py, then scripts/check-sheng-osk-host.py, scripts/check-keyboard-cover-host.py, scripts/check-keyboard-service-host.py, scripts/check-sheng-boot-switch-host.py, scripts/check-sheng-sleep-host.py and scripts/check-log-formats.py; validate porting.toml with porting-record.py check --device . --base d811b39.
- Build a private macOS image with the existing OSK addon tool \(the chord adds no build product\), flash only boot\_a and run the hardware steps below.
- Hardware: with the keyboard detached, on the desktop with the OSK both up and down, short-press power and the volume key beside it once; check the screenshot and the ShengScreenshots count; check each key alone, power + the far volume key, the lock screen, a long hold and sleep/wake.

### Development findings {#screenshot-findings}

- The chord cannot be detected in userland alone: sheng's ButtonProbe already stretches short power presses to 420 ms and, on a locked screen, swallows power into sleepSystem\(\) on release. Detection on the raw levels before that handling is required to preserve wake/sleep and to avoid a screenshot when the press was a wake press.
- A power press that starts a chord is still reported at the press \(sheng has no Sm8750Policy to hold it back\); when the near key completes the chord within 150 ms, report 2 drops the power bit at once, so loginwindow sees less than its 350 ms debounce. A press that is not a chord is never withdrawn; only power + the near key can withhold power, and the far volume key ends a chord.
- The near key is sheng's PON RESIN key. sm8550-xiaomi-sheng.dts maps PON RESIN to KEY\_VOLUMEDOWN and PM8550 GPIO6 to KEY\_VOLUMEUP; the reference's PON RESIN key is volume up there. This is a board-layout inference: if the tablet's key beside power is volume up, change kKeyNearVolume in ShengButtonCombo.h to kKeyVolumeUp \(one constant, host tests updated\) before the hardware run.
- Timing and states are host-tested \(100 checks under ASan/UBSan\): both key orders, the 150 ms boundary, late near/power, near-only short pulse and held report, far volume ending the chord, the 1500 ms long press and disabled/reset. On the desktop a held chord is the power long press; on the locked screen the existing masked power press still sleeps on release \(no screenshot\). The host check also statically requires the power-withholding, locked-sleep cancellation and budget markers; kernel compile and tablet behavior remain unverified.
- The kernel still needs a real build: ButtonProbe.cpp now includes &lt;kern/clock.h&gt; and ShengButtonCombo.h and calls absolutetime\_to\_nanoseconds\(\); ShengButtons.cpp needs the same late-class preModLoad/postModLoad path as ShengOrient.cpp and its \_\_GLOBAL\_\_sub\_I\_ShengButtons.cpp initializer globalized by scripts/build-gop-legacy-display-27.py. No kernel headers or object link were available on this host.

### Completion criteria {#screenshot-completion}

- Host checks pass: chord state machine 100 checks; OSK rebuilt and signed with the ShengButtons watcher and desktop Shift-Command-3 injection; boot budgets stay 976/1000 args and 7/32 fixups.
- On the tablet with the OSK installed and the keyboard detached: one short power + near-volume chord on Aqua takes exactly one full-screen screenshot; power alone, either volume key alone and power + the far volume key keep their behavior; the locked-screen chord injects nothing and toggles the keyboard choice \(a held chord keeps the existing locked-screen power sleep\); on the desktop a chord held over 1.5 s is the power long press; sleep/wake and normal power/volume still work.

### Current limits {#screenshot-limits}

- Host-verified only: no kernel build, package run or tablet run was done. The host checks do not compile the new kernel code; CI must build the macOS kernel and the ShengButtons late class before hardware.
- The hardware key beside power is taken from the PON RESIN devicetree mapping; volume down is the assumption. The near volume key alone, pressed first, is held back up to 150 ms as the reference holds its near key, and a short tap is a down/up pulse; this is the intentional reference timing.
- If ShengTouchKeyboard is killed by AMFI/TCC or otherwise absent, a chord still withdraws power and publishes the count but no screenshot is taken; the existing OSK trust/HID gate applies. On a locked screen or in a dark/sleeping state no screenshot is injected \(reference behavior\).
- A chord interrupted by a system wake is reset; one ended by the far volume key while held returns all keys to the normal path. Timing around a simultaneous auto-dim/sleep entry was not hardware-tested.

### Next action {#screenshot-next_action}

- Run a CI macOS kernel build \(the first real compile of ButtonProbe.cpp and ShengButtons.cpp\), then the tablet matrix in tools/sheng-osk/README.md item 12 and plans/screenshot-result.md. Confirm the physical near-volume key first; if it is volume up, flip kKeyNearVolume and rerun the host check before the tablet run.

### Evidence {#screenshot-evidence}

- `source`: [Portable sheng chord state machine adapted from the reference KeyCombo.h; power = 1&lt;&lt;1, near volume = volume down \(PON RESIN\) = 1&lt;&lt;3; 150 ms combine delay, 1500 ms long press, short near press pulse, far volume ends the chord.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengButtonCombo.h)
- `source`: [Small IOService modeled on ShengOrient.cpp: publishes ShengScreenshots and messages clients only for a completed chord; no boot argument, client or ABI change.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ShengButtons.cpp)
- `host`: [PASS button combo \(100 checks\) under ASan/UBSan: both key orders, 150 ms boundary, late near/power, near-only short pulse and held report, far volume ending the chord, 1500 ms long press with power re-reported, disabled/reset, and holding state.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/tests/button_combo_host.cpp)
  Command: <code>c++ -std=c++17 -Wall -Wextra -Werror -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all -I package package/tests/button_combo_host.cpp &amp;&amp; ./button_combo_host</code>. Revision: `99f9825799e3a60ab7f5b82c2c647b05a5d4b1d3`.
- `host`: [PASS sheng screenshot chord: chord state machine 100 checks under ASan/UBSan, ButtonProbe/ShengButtons kernel wiring and macOS-only startup, OSK ShengButtons watch, desktop Shift-Command-3 injection, locked-screen toggle, 976/1000 args, 7/32 fixups and no screenshot boot argument.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-screenshot-host.py)
  Command: <code>/opt/homebrew/bin/python3.14 scripts/check-screenshot-host.py</code>. Revision: `99f9825799e3a60ab7f5b82c2c647b05a5d4b1d3`.
- `host`: [PASS sheng userland OSK with the sheng ScreenshotKeys watcher: both products rebuilt/signed at 16 KiB ad-hoc, the watcher/injection/toggle markers required, 976/1000 args and 7/32 fixups.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/scripts/check-sheng-osk-host.py)
  Command: <code>/opt/homebrew/bin/python3.14 scripts/check-sheng-osk-host.py</code>. Revision: `99f9825799e3a60ab7f5b82c2c647b05a5d4b1d3`.
- `source`: [Screenshot chord behavior, ShengScreenshots diagnostic and tablet matrix item 12.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/tools/sheng-osk/README.md)
- `host`: [Syntax-only compile PASS \(rc 0\) for both changed kernel TUs against the host macOS 27.3 SDK Kernel.framework headers. SDK headers omit XNU's clear\_wait, so the command includes a two-line shim declaring it; unmodified base ButtonProbe.cpp fails against the SDK alone for the same reason. This is not the build: the real 26C5035r XNU-tree compile, ShengButtons late-class link/registration and kernel boot remain CI steps.](https://github.com/xuliji/xiaomipad-6spro-macos/blob/2762623d01686276ebde9bd529b03110a47fca5b/package/ButtonProbe.cpp)
  Command: <code>xcrun clang++ -target arm64e-apple-macos27.0 -mkernel -std=gnu++17 -fsyntax-only -isysroot $(xcrun --sdk macosx --show-sdk-path) -I &lt;MacOSX.sdk&gt;/System/Library/Frameworks/Kernel.framework/Headers -I package -include &lt;shim declaring clear_wait&gt; -Wall -Wextra -Werror package/ButtonProbe.cpp package/ShengButtons.cpp</code>. Revision: `99f9825799e3a60ab7f5b82c2c647b05a5d4b1d3`.

</div>
