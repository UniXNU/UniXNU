# Xiaomi 13 \(mpcnature\)

[mpcnature/unixnu-fuxi](https://github.com/mpcnature/unixnu-fuxi)

<div v-pre>

Xiaomi 13 \(fuxi, SM8550 v2\): draft port to the arm64e iPadOS 27 and macOS 27 profiles. The boot chain reaches the UniXNU menu on hardware with no kernel payload; profile and kernel work remain planned.

Source record: [porting.toml](https://github.com/mpcnature/unixnu-fuxi/blob/9c8116081e7ad3a1d76cadbed00d58a3e6ad389b/porting.toml), `9c8116081e7ad3a1d76cadbed00d58a3e6ad389b`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `planned` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `planned` |
| [Memory and DMA](#memory) | `device-verified` |
| [Storage and root](#storage) | `planned` |
| [Display](#display) | `planned` |
| [Input](#input) | `planned` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [bluetooth](#bluetooth) | `planned` |
| [usb](#usb) | `planned` |
| [cellular](#cellular) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `planned` |
| [Diagnostics](#diagnostics) | `planned` |
| [arm64e-os](#arm64e-os) | `planned` |

## Configuration {#configuration}

`planned`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- Stock kernel source and device tree for fuxi \(SM8550 v2, soc\_id 519\).
- The arm64e OS profiles in UniXNU: ipados-27.0.1-24A446 and macos-27.3-26C5035r.
- The fuxi fork's component catalog, which is the only catalog that carries FuxiFtsTouch and the fuxi boot-image options.

### Configuration {#configuration-configuration}

- \[board\] os\_profile = ipados-27.0.1-24A446, example = true.
- \[package.defconfig\] maps the two 27 profiles to fuxi\_ipados27\_defconfig and fuxi\_macos\_defconfig.
- \[kernel\] patch\_series uses the soc: and device: xnu-12377 series, as both 27 profiles do.
- \[os\_overrides."macos-27.3-26C5035r"\] replaces components, kernel archives, payload size, kernel arguments, ADT identity and runtime inputs.

### Procedure {#configuration-procedure}

- ./unixnu defconfig fuxi\_ipados27\_defconfig -D ../unixnu-fuxi
- ./unixnu status --json \(expect unresolved sources: FuxiFtsTouch, the 27 board scripts, the arm64e patch series\)

### Development findings {#configuration-findings}

- The 27 generation has no arm64 fallback: iOS and iPadOS 27 are arm64e only, which needs FEAT\_PAuth with address and generic keys on every enabled CPU and a hypervisor that leaves PAC usable \(docs/porting/arm64e\). SM8550 is a v9-class SoC and sheng runs the same profiles, but the requirement checks have not been run on fuxi.
- UniXNU has no iPhone iOS 27 profile. The only 27-generation profile is iPadOS 27.0.1 24A446 \(iPad17,3, chip\_id 33090\). Targeting "iOS 27" on a phone therefore means this iPadOS userland until an ios-27 profile is authored \(docs/GAPS.md G1\).
- The fuxi iPadOS 17 port pinned UniXNU-sm8550-common at 23b2049; the 26/27 series live under that repository's patches/xnu-12377, which is why feeds.toml pins 2dc650c instead.
- The two target profiles live in different trees \(docs/TREES.md\): the fuxi fork has the iPadOS 27 profile, FuxiFtsTouch and the text\_offset / payload = "image" boot-image options but no macOS profile; upstream has the macOS profile and the QcomBaseband/QcomDwc3/QcaBluetooth components but neither FuxiFtsTouch nor those options. One board serving both profiles needs the reconciliation described there.
- Both sheng 27 defconfigs are byte-identical apart from the Data volume UUID, so the macOS and iPadOS 27 kernel feature sets are the same; the difference is in the payload, ADT and userland.
- Every cross-repository reference in board.toml resolves against the pinned trees: 76 references \(config fragments, patch series, DTS labels of both profiles, archive scripts, component ids\) resolve against UniXNU 8542980 and UniXNU-sm8550-common 2dc650c, with FuxiFtsTouch supplied by patches/upstream/0002. Two namespaces needed care: os: is profile-relative, so the macOS override resolves under profiles/os/macos-27.3-26C5035r while the board default is ipados-27.0.1-24A446; and firmware.dsc resolves inside the uefi-fuxi checkout, which is not one of the three trees \(scripts/audit-references.py\).
- The iPhone 17 \(iPhone18,3\) iOS 27.0.1 24A446 IPSW is the same OS build as ipados-27.0.1-24A446. Its BuildManifest gives chip\_id 33104, board\_id 8, DeviceClass v57ap and kernelcache.release.v57 raw member sha256 594bb83a240f165b2f7494e442287c4957ac60b45034588cbffaf8bc7b88ae8f; the LZFSE payloads decode to a DeviceTree with target-type V57, target-sub-type V57AP, compatible V57AP and model iPhone18,3, and to a thin arm64e MH\_FILESET kernelcache of 78,135,296 bytes with sha256 349c4692a6a85df0d396681f28d2d48dc04b95c6d60df0f94d84501e3d0c57e3; scripts/new-os-profile.py generated a draft ios-27.0.1-24A446 profile with that prelink pin; the same-build iPadOS kernelcache reproduces the reference pin 38e6d9fa5f789b8228f4617ef4c6d2a3fd8ab564abdc9b62920f1db53fc1780a and carries the AMFI offset 0xe7ec into the iPhone \_\_TEXT\_EXEC, giving early\_security\_init 0xfffffe00092329cc; both filesets share the \_\_TEXT base 0xfffffe0007004000, so the slide -0x1000000 is carried pending the prelink; all 31 copied roots occur in the decoded kernelcache; only the four root window digests/UUIDs remain REQUIRED; the SystemVolume/Cryptex1,SystemVolume .root\_hash members are IM4P isys/cssy root hashes \(iPad cross-check 1c4f857c.../26585a68...\) and are not the profile's os\_image\_sha256/systemos\_image\_sha256 \(8a12.../d5b4...\), and decrypting the AEA windows and the dyld\_shared\_cache audit need macOS /usr/bin/aea, which this host lacks; the iOS profile resolves under the pinned UniXNU status \(exit 0\) with the prelink pin/slide/AMFI values, and board.toml's iOS override selects os:configs/ios.config, leaving the unfetched source modules as the status work list \(docs/G1-IPSW.md\).
- The first iOS 27 CI build \(run 48081139055, head 3dd41d5\) stopped before the link: the build driver requires \[kernel\] archives for every kernel-stage component, and the trimmed archive list no longer covers SoftwareAES, AppleKeyStoreState, ShengUfs, RamBlock, Adreno740 and VirtioMmioBlock. The iOS override now selects only ArmDTPlatform/ArmCpu/XnuPrelink/DarwinBoot; the dropped components return with storage/GPU/display work.
- The second iOS 27 CI build \(run 48083166760, head ea12814\) passed the component/archive check and applied all 27 patches, then stopped in build-xnu-4k-baseline.sh's PY\_DATA\_UUID: the profile's \[root\] systemos\_volume\_uuid/os\_volume\_uuid are REQUIRED, and kernel.py passes the literal 'REQUIRED' as an env UUID, which uuid.UUID rejects. CONFIG\_XNU\_OWNER\_\* is off, so the CI build copy now clears the two UUIDs for the storage-disabled first kernel; the real values remain REQUIRED for the AEA/storage stage.
- The third iOS 27 CI build \(run 48090840003, head e7b4282\) got the storage-disabled kernel to the link: the bootstrap link reported \_corecrypto\_kext\_start, \_native\_legacy\_display\_probe/late\_probe and \_sheng\_pmgr\_run undefined, and the real link stopped at the missing ADRENO\_ARCHIVE file check. configs/ios.config now disables CONFIG\_XNU\_NATIVE\_ADRENO, CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY and CONFIG\_XNU\_SHENG\_PMGR, and board.toml sets \[adt.defaults.u32\] vmm-present=1 for AMFI; those drivers return with G4/G7/power.
- Run 48094987978 \(head 8293f7d\) still stopped at ADRENO\_ARCHIVE: the os:configs/ios.config '\# ... is not set' lines did not override the board defconfig's CONFIG\_XNU\_NATIVE\_ADRENO=y. The iOS build now uses configs/fuxi\_ios27\_defconfig with CONFIG\_XNU\_NATIVE\_ADRENO/LEGACY\_DISPLAY/SHENG\_PMGR not set, selected by \[os\_overrides."ios-27.0.1-24A446".kernel\].defconfig and the CI Resolve step.
- Run 48104533733 \(head e011d34\) with the boot-chain skipped still had its build job canceled after \~15 minutes queued: runner\_name empty, no job log, no new run. The workflow concurrency is now non-cancelling \(event/profile group, cancel-in-progress false\); if this repeats, the remaining cause is the account's macOS runner capacity/billing, not the workflow.
- Run 48107967249 \(head 7e65543\) let the build job start and compile the full tree; the bootstrap link's \_corecrypto\_kext\_start was the expected pre-archive pass, and the real link failed with clang++ 'no such file or directory: 0' because CONFIG\_XNU\_EXTRA\_LD\_ARCHIVES was not set and build-xnu-4k-baseline.sh appended the literal 0 to LD\_KERNEL\_ARCHIVES. Both defconfigs now set CONFIG\_XNU\_EXTRA\_LD\_ARCHIVES to the empty string.
- Run 48114005816 \(head 680fe2a\) got past the 0/corecrypto link and left one undefined symbol: \_arm64\_platform\_sleep\_hook referenced by ArmCpu::start. The iOS defconfig now sets CONFIG\_XNU\_ARMVIRT\_PLATFORM=y, the iOS components include ArmVirtPlatform and \[kernel\].archives builds it, supplying the platform sleep hook.
- Run 48116802887 \(head ea8cbce\) still had \_arm64\_platform\_sleep\_hook undefined after ArmVirtPlatform was built and linked. The real cause is the tree: upstream UniXNU 8542980's ArmCpu is 5f3702 with ArmCpuSleep.h, while the fuxi fork's catalog pins ArmCpu 93a5030, which predates the hook. The iOS build now checks out OddlyLabs/UniXNU branch fuxi \(the fuxi tree, G11\), skips the upstream patches, and deselects ArmVirtPlatform; the fork's older ArmCpu links without the hook.
- Run 48300417362 \(head c88c71e\) used the fuxi fork and the kernel compiled and linked with ArmCpu 93a5030. The prelink then failed with 'Incomplete pairing: 1964 unresolved references' because the iOS profile lacked the reference iPadOS 27 \[kernel.prelink\].extra\_args \(--fileset-reference and --allow-missing\) and the build-fileset-release-reference.py --lto archive. Both are now added; the checks job also uses the input unixnu repository/ref instead of cloning upstream and checking out fuxi.
- Run 48306255723's build job was not started: GitHub reported 'The job was not started because recent account payments have failed or your spending limit needs to be increased', with runner\_name empty and no steps \(5 s\). The fork + fileset prelink fix is untested until the macOS minutes/spending limit is fixed or docs/LOCAL-MAC-HANDOFF.md is used.

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.

### Current limits {#configuration-limits}

- The board is marked example = true, so the build driver refuses to produce an image.
- The \[kernel\] archive list contains only archives that exist; the 27-specific board scripts are missing \(G4-G7\).
- No arm64e requirement check has been run on fuxi hardware \(G3\).
- No single checkout resolves both profiles yet \(G11\).

### Next action {#configuration-next_action}

- Run the arm64e requirement checks on the device \(ID\_AA64ISAR1\_EL1/ID\_AA64ISAR2\_EL1, writable APIAKey/APIBKey/APDAKey/APDBKey/APGAKey, PACIA/AUTIA at EL1 and EL0\) and record the results here before any 27 image is built.

### Evidence {#configuration-evidence}

- `source`: [States that iOS and iPadOS 27 are arm64e only, lists the four requirement checks, and lists sheng as the only SM8550 device on the 27 profiles.](https://unixnu.com/porting/arm64e)
- `source`: [The fuxi iPadOS 17 board file: SM8550, kit fuxi, sm8550 source pin, the four fuxi boot arguments and the 0x130000000 DarwinBoot window.](https://github.com/OddlyLabs/unixnu-fuxi/blob/78f30b651c0ca6ea325682832bb25767523212f5/board.toml)
- `source`: [The macOS 27 override this board's macOS section is derived from, including the ADT identity \(chip\_id 6050\) and the runtime table.](https://github.com/UniXNU/UniXNU-sheng/blob/c8f92b208068eeaa4cd2b0f592671f04ee70076e/board.toml)
- `source`: [Resolves all 76 cross-repository references of this board against UniXNU 8542980 and UniXNU-sm8550-common 2dc650c; run by the CI checks job.](https://github.com/mpcnature/unixnu-fuxi/blob/9c8116081e7ad3a1d76cadbed00d58a3e6ad389b/scripts/audit-references.py)
- `host`: [Read ProductVersion 27.0.1 / build 24A446 from the manifest's top level, chip\_id 33104 \(0x8150\), board\_id 8 \(0x08\), DeviceClass v57ap, kernelcache.release.v57 raw member sha256 594bb83a240f165b2f7494e442287c4957ac60b45034588cbffaf8bc7b88ae8f; the scaffold left the prelink kernelcache pin, slide, early\_security\_init and four root-window fields REQUIRED.](https://github.com/mpcnature/unixnu-fuxi/blob/9c8116081e7ad3a1d76cadbed00d58a3e6ad389b/docs/G1-IPSW.md)
  Command: <code>python3 scripts/new-os-profile.py --ipsw iPhone18,3_27.0.1_24A446_Restore.ipsw --inspect</code>. Revision: `d212a4e7669183188188eafc21ac5111ab80c135`.
- `host`: [The decoded kernelcache is a thin arm64e MH\_FILESET, 78,135,296 bytes, sha256 349c4692a6a85df0d396681f28d2d48dc04b95c6d60df0f94d84501e3d0c57e3; the decoded DeviceTree gives target-type V57, target-sub-type V57AP, compatible V57AP and model iPhone18,3. The raw IM4P member hash is 594bb83a240f165b2f7494e442287c4957ac60b45034588cbffaf8bc7b88ae8f. All 31 copied roots occur in the decoded kernelcache. The MH\_FILESET has no LC\_SYMTAB; early\_security\_init was derived from the same-build iPadOS kext in the next entry.](https://github.com/mpcnature/unixnu-fuxi/blob/9c8116081e7ad3a1d76cadbed00d58a3e6ad389b/docs/G1-IPSW.md)
  Command: <code>python3 scripts/ipsw-payload.py --ipsw iPhone18,3_27.0.1_24A446_Restore.ipsw --member kernelcache.release.v57 --out kernelcache.lzfse &amp;&amp; lzfse -decode -i kernelcache.lzfse -o kernelcache.bin &amp;&amp; sha256sum kernelcache.bin</code>. Revision: `f2c79d0c55e4e1aa1cdd09f7ee05047c6640b5d2`.
- `host`: [Read only the iPadOS 27.0.1 kernelcache member through HTTP Range; its decoded sha256 38e6d9fa5f789b8228f4617ef4c6d2a3fd8ab564abdc9b62920f1db53fc1780a matches the reference pin. The reference early\_security\_init 0xfffffe00092551ac is +0xe7ec in the iPad AMFI \_\_TEXT\_EXEC base 0xfffffe00092469c0; the iPhone AMFI \_\_TEXT\_EXEC base 0xfffffe00092241e0 gives 0xfffffe00092329cc. Both filesets share \_\_TEXT 0xfffffe0007004000, so slide -0x1000000 is carried.](https://github.com/mpcnature/unixnu-fuxi/blob/9c8116081e7ad3a1d76cadbed00d58a3e6ad389b/docs/G1-IPSW.md)
  Command: <code>python3 ~/tools/remote-ipsw-amfi.py &amp;&amp; python3 ~/tools/amfi-offset.py</code>. Revision: `242fe23f64b28cac0f9f85ae5655415d8433cd75`.
- `host`: [Exit 0: the profile merged with kernelcache pin 349c4692a6a85df0d396681f28d2d48dc04b95c6d60df0f94d84501e3d0c57e3, slide -0x1000000, early\_security\_init com.apple.driver.AppleMobileFileIntegrity=0xfffffe00092329cc and ADT V57/V57AP; after the board override the config fragment is os:configs/ios.config. Status work list: ShengUfs, xnu, edk2, libdispatch, libplatform, libpthread, AvailabilityVersions, IOStorageFamily, corecrypto-2023.](https://github.com/mpcnature/unixnu-fuxi/blob/9c8116081e7ad3a1d76cadbed00d58a3e6ad389b/docs/G1-PROFILE/README.md)
  Command: <code>python3 unixnu status --json --os ios-27.0.1-24A446 -D ~/unixnu-fuxi --local-module soc:sm8550=&lt;UniXNU-sm8550-common-2dc650c&gt; (pinned snapshot 8542980)</code>. Revision: `773c95abe5db7d132cd7070aea80e2bb899a9bcf`.
- `host`: [Boot chain job green; build job stopped at 'unixnu: \[kernel\] archives needs component entries for: Adreno740, AppleKeyStoreState, RamBlock, ShengUfs, SoftwareAES, VirtioMmioBlock'; the payload/firmware/bootimg steps were skipped. The iOS component override now trims to ArmDTPlatform/ArmCpu/XnuPrelink/DarwinBoot.](https://github.com/mpcnature/unixnu-fuxi/actions/runs/48081139055)
  Command: <code>gh workflow run build.yml -f profile=ios27 -f run_27_build=true -f build_baseline=false -f upload_image=true</code>. Revision: `3dd41d5824aa269415dd3d7154b58458aabed75f`.
- `host`: [Checks and boot chain green; build kernel passed the archive check, applied the 27 patches and prepare-xnu-source, then failed at PY\_DATA\_UUID with 'Set XNU\_OWNER\_CACHE\_VOLUME\_UUID to the SystemOS volume UUID of the signed policy' because \[root\] systemos\_volume\_uuid was 'REQUIRED'; payload/firmware/bootimg skipped.](https://github.com/mpcnature/unixnu-fuxi/actions/runs/48083166760)
  Command: <code>gh workflow run build.yml -f profile=ios27 -f run_27_build=true -f build_baseline=false -f upload_image=true</code>. Revision: `ea128140b310bd52b1def95ca9c0948d54c87fb2`.
- `host`: [Checks and boot chain green; build kernel compiled the tree and reached the link: undefined \_corecrypto\_kext\_start, \_native\_legacy\_display\_probe/late\_probe and \_sheng\_pmgr\_run, then build-xnu-4k-baseline.sh line 796 failed the missing ADRENO\_ARCHIVE file check; payload/firmware/bootimg skipped.](https://github.com/mpcnature/unixnu-fuxi/actions/runs/48090840003)
  Command: <code>gh workflow run build.yml -f profile=ios27 -f run_27_build=true -f build_baseline=false -f upload_image=true</code>. Revision: `e7b4282bcdbe78652d80321e5d01e2123c1d9ce6`.
- `host`: [Checks and boot chain green; build kernel stopped at build-xnu-4k-baseline.sh line 796 ADRENO\_ARCHIVE despite the ios.config not-set lines; the 57 KB log artifact's kernel.log shows that failure. The iOS defconfig now unsets the driver.](https://github.com/mpcnature/unixnu-fuxi/actions/runs/48094987978)
  Command: <code>gh workflow run build.yml -f profile=ios27 -f run_27_build=true -f build_baseline=false -f upload_image=true</code>. Revision: `8293f7dffd23dafb70ad7c91b22e86d3aa8c77c0`.
- `host`: [Checks success; boot-chain skipped; build job queued 16:19:44-16:34:46 then cancelled with runner\_name empty and no job log. No new run. The workflow concurrency is now non-cancelling.](https://github.com/mpcnature/unixnu-fuxi/actions/runs/48104533733)
  Command: <code>gh workflow run build.yml -f profile=ios27 -f run_27_build=true -f build_baseline=false -f run_boot_chain=false -f upload_image=true</code>. Revision: `e011d34b02aa68ff3fbafd0050f00b43c79857f2`.
- `host`: [Checks success; the build job ran and failed at the real XNU link with clang++: no such file or directory: '0'. The kernel.log shows the expected pre-archive \_corecrypto\_kext\_start bootstrap failure and then KERNEL\_EXTRA\_ARCHIVES receiving the literal 0 from the unset CONFIG\_XNU\_EXTRA\_LD\_ARCHIVES. Both defconfigs now set it to the empty string.](https://github.com/mpcnature/unixnu-fuxi/actions/runs/48107967249)
  Command: <code>gh workflow run build.yml -f profile=ios27 -f run_27_build=true -f build_baseline=false -f run_boot_chain=false -f upload_image=true</code>. Revision: `7e655436aa4d3a69acdf68af06c6f10ef34ca0c7`.
- `host`: [Checks success; build kernel compiled and linked past the 0/corecrypto errors; the real link failed only on \_arm64\_platform\_sleep\_hook from ArmCpu. The iOS build now selects ArmVirtPlatform and CONFIG\_XNU\_ARMVIRT\_PLATFORM=y.](https://github.com/mpcnature/unixnu-fuxi/actions/runs/48114005816)
  Command: <code>gh workflow run build.yml -f profile=ios27 -f run_27_build=true -f build_baseline=false -f run_boot_chain=false -f upload_image=true</code>. Revision: `680fe2a8a12a32d8de442e4b092d6a0cad993525`.
- `host`: [Checks success; build kernel compiled and linked ArmVirtPlatform, but \_arm64\_platform\_sleep\_hook remained undefined. Upstream ArmCpu 5f3702 references it; the fuxi fork's ArmCpu 93a5030 predates it. The iOS build now checks out OddlyLabs/UniXNU branch fuxi and deselects ArmVirtPlatform.](https://github.com/mpcnature/unixnu-fuxi/actions/runs/48116802887)
  Command: <code>gh workflow run build.yml -f profile=ios27 -f run_27_build=true -f build_baseline=false -f run_boot_chain=false -f upload_image=true</code>. Revision: `ea8cbcee4cf259bcb6a055252f5d537e8a2dc4ed`.
- `host`: [The fuxi fork kernel compiled and linked with ArmCpu 93a5030. The prelink failed with Incomplete pairing: 1964 unresolved references because \[kernel.prelink\].extra\_args \(--fileset-reference/--allow-missing\) and the fileset-reference archive were missing. The iOS profile now carries both; the checks job clones the input repository/ref.](https://github.com/mpcnature/unixnu-fuxi/actions/runs/48300417362)
  Command: <code>gh workflow run build.yml -f profile=ios27 -f run_27_build=true -f build_baseline=false -f run_boot_chain=false -f unixnu_repository=OddlyLabs/UniXNU -f unixnu_ref=fuxi -f upload_image=true</code>. Revision: `c88c71e0729ab58bf6b552664de2d8723e28b120`.
- `host`: [Build job was not started: 'The job was not started because recent account payments have failed or your spending limit needs to be increased'. runner\_name empty, no steps, 5 s; the code is not implicated.](https://github.com/mpcnature/unixnu-fuxi/actions/runs/48306255723)
  Command: <code>gh run view 48306255723</code>. Revision: `81e6219c2db3b5b7385f9ee02bda3c98a0669c70`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- OddlyLabs/uefi-fuxi \(branch fuxi\): UniXNU/uefi-sheng with the fuxi commits of matejkoo217/uefi-fuxi, deriving from Silicium's SM8550 nuwa platform.
- The fuxi ABL's fastboot constraints, measured on hardware in the fuxi iPadOS 17 port.

### Configuration {#firmware-configuration}

- \[firmware\] config fuxi, dsc Platforms/Xiaomi/fuxiPkg/fuxi.dsc, fd Build/fuxiPkg/&\#123;target&\#125;\_CLANGPDB/FV/SILICIUM\_UEFI.fd.
- \[bootimg.image\] header\_version 0, text\_offset 0, kernel\_offset 0x8000, tags\_offset 0x1e00000, pagesize 4096.
- \[payload\] volume FUXIESP, loader firmware, payload after the firmware volume \(FuxiBootMemoryDxe publishes it\).

### Procedure {#firmware-procedure}

- ./unixnu build firmware --uefi ../uefi-fuxi --target DEBUG
- ./unixnu bootimg
- fastboot boot boot.img \(temporary: nothing is written to the device\)

### Development findings {#firmware-findings}

- On hardware \(owner's fuxi, 2026-12-07\) the ABL accepted boot.img sha256 2ea7764ceba2006e5105b26bf4e3a923b95f9e2af5ea60116bb3fbbc5ef225a6, started it with fastboot boot, and the UniXNU menu was drawn on the panel: BootShim handed over, the firmware initialised the panel, the memory map and input. Nothing was written to any partition. The first attempt failed because the phone was in fastbootd, which answers 'Unrecognized command boot'; the bootloader implements it. The entry selection, the DarwinBoot band and the hand-off page were not observed yet, and the image carries no payload \(evidence/2026-12-07-boot-chain-menu.md\).
- The boot chain now builds in CI: run 47344215703 at head c6f3339b built SILICIUM\_UEFI.fd and a 1,929,216-byte boot.img \(ANDROID\! v0, kernel\_size 1,922,488, kernel\_addr 0x8000 = base 0 + kernel\_offset, tags 0x1e00000, page 4096, ramdisk 0, image sha256 2ea7764ceba2006e5105b26bf4e3a923b95f9e2af5ea60116bb3fbbc5ef225a6, fd sha256 b7d66bf956674c9b465b573a1701df0370db12a2bee32592d659c47a3c6e88da, dtb sha256 64ec3f8394f75e111b019efc7a3d7a21abcc746a034573b762ec237c208f9911\). The patched bootimg emitted text\_offset 0 and payload\_carrier ramdisk with payload\_bytes 0, which is the kernel-less image this stage wants. It has never been fastboot-booted: the ABL, the panel and the hand-off page are still unobserved on hardware.
- The fuxi ABL refuses a header v4 image on fastboot boot \("Failed to load/authenticate boot image: Invalid Parameter"\) and refuses an ARM64 header that asks for the firmware address \("Load Error"\); the working container is v0 with text offset 0 \(fuxi iPadOS 17 record, firmware area\).
- Upstream Mu-Silicium has no fuxi platform and upstream UniXNU has none of the fuxi boot-image options, so both forks are required inputs, not conveniences.
- The firmware's FdtBlob \(sm8550-xiaomi-fuxi.dtb, model 8550 fuxi, msm-id 0x207, board-id 0x10008\) carries the root properties the ABL uses to select an appended DTB; the DTB merged from OS3.0.309 keeps board-id 0 and is not used for the boot image \(same record\).

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- Not observed yet: entry selection, DarwinBoot band, hand-off page values \(kernel pa, window, video base, EL1, PARange\). The device product string and a panel photograph are still missing from the evidence.
- The menu was observed on hardware, but entry selection, the DarwinBoot band and the hand-off page remain unobserved; the image carries no payload, so every entry reports no OS \(evidence/2026-12-07-boot-chain-menu.md\).
- No firmware build was attempted from this repository.
- The fuxi firmware checkout is a fork of a fork and is not pinned by this repository yet; board.toml names paths but no revision \(G11\).

### Next action {#firmware-next_action}

- Pin OddlyLabs/uefi-fuxi and OddlyLabs/UniXNU at full revisions in the build workflow, build the DEBUG firmware on a macOS host with LLVM 22, and record the fastboot result.

### Evidence {#firmware-evidence}

- `device`: [ABL loaded the image and the UniXNU menu appeared on the panel; image 2ea7764c, firmware fd b7d66bf9. fastbootd had refused the same command with Unrecognized command boot.](https://github.com/mpcnature/unixnu-fuxi/blob/9c8116081e7ad3a1d76cadbed00d58a3e6ad389b/evidence/2026-12-07-boot-chain-menu.md)
  Command: <code>fastboot boot boot.img (after fastboot reboot bootloader from fastbootd)</code>. Revision: `c6f3339b25456959cc6f10f098e5bbe30f8d3c7a`.
- `host`: [Firmware and a kernel-less boot image built: boot.img 1,929,216 bytes, v0 header, text\_offset 0, ramdisk 0, sha256 2ea7764ceba2006e5105b26bf4e3a923b95f9e2af5ea60116bb3fbbc5ef225a6; artifact fuxi-boot-chain-1](https://github.com/mpcnature/unixnu-fuxi/actions/runs/47344215703)
  Command: <code>gh workflow run build.yml -f profile=ipados27 -f build_baseline=true -f run_27_build=false (boot-chain job: preflight, build firmware, bootimg --no-payload)</code>. Revision: `c6f3339b25456959cc6f10f098e5bbe30f8d3c7a`.
- `source`: [Required firmware integration: UniXNU, DarwinBoot and payload filesystem support in the DSC and FDF.](https://unixnu.com/porting/uefi-firmware)
- `source`: [The v0 boot-image geometry and the reason for each value, measured on fuxi hardware.](https://github.com/OddlyLabs/unixnu-fuxi/blob/78f30b651c0ca6ea325682832bb25767523212f5/board.toml)

## CPU and interrupts {#cpu}

`planned`

Components: `ArmCpu`, `ArmDTPlatform`.

### Hardware and dependencies {#cpu-inputs}

- SM8550 v2 CPU layout: 3x Cortex-A510 \(cluster E\), 2x A715 + 2x A710 + 1x X3 \(cluster P\), MPIDR 0x000-0x700.
- GICv3 ranges and the PSCI conduit from the stock device tree.
- The arm64e patch series of UniXNU-sm8550-common \(patches/xnu-12377\).

### Configuration {#cpu-configuration}

- \[payload.adt\] chip\_id 207, owned\_memory\_size 0x130000000.
- kernel\_args include sheng-pmgr=2, sheng-smp=1, armcpu-spi-ipi=1, armcpu-self-ipi=1.

### Procedure {#cpu-procedure}

- Boot to the XNU entry checkpoint, then to the touch report, and read the SMP rows: per-core ArmCpu step, CPU\_ON result, processor\_avail\_count, timer interrupts and IPIs.

### Development findings {#cpu-findings}

- On the iPadOS 17 series the DEVELOPMENT kernel asserted in ml\_parse\_cpu\_topology because BCM2837 keeps MAX\_CPU\_CLUSTERS 1 while fuxi's DTS reports two clusters; UniXNU-sheng's zzyf-sheng-amp.patch \(\_ARM\_AMP\_, MAX\_CPU\_CLUSTERS 2\) fixed it on fuxi \(fuxi iPadOS 17 record, cpu area\). The patch belongs to the xnu-10063 series and does not apply to xnu-12377: it must be ported \(G3\).
- With sheng-smp=1 and armcpu-spi-ipi=1 all seven secondary cores start, each enters initCPU and the scheduler counts eight processors; without armcpu-self-ipi=1 no IPI is taken because XNU signals a core only after that core handled one IPI \(same record\).
- SGIs never arrived on fuxi: eight self-IPIs sent through ICC\_SGI1R\_EL1 were all lost, so armcpu-spi-ipi=1 is required \(same record\).

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- Cores 1 and 2 \(cluster E\) were never seen taking a timer interrupt on fuxi, and one boot in nine started no secondary core at all \(fuxi iPadOS 17 record limits\).
- No arm64e SMP run exists on fuxi.

### Next action {#cpu-next_action}

- Port the AMP/MAX\_CPU\_CLUSTERS patch to the xnu-12377 series and run the SMP probe on the 27 kernel; record timer and IPI counts per core.

### Evidence {#cpu-evidence}

- `source`: [PAC requirements and the note that every driver must work for 17/27 and arm64/arm64e with --os as the only difference.](https://unixnu.com/porting/arm64e)
- `source`: [The SMP/IPI and cluster findings summarised here, with their device evidence entries.](https://github.com/OddlyLabs/unixnu-fuxi/blob/78f30b651c0ca6ea325682832bb25767523212f5/porting.toml)

## Memory and DMA {#memory}

`device-verified`

Components: `ArmDTPlatform`, `ArmSmmu4K`.

### Hardware and dependencies {#memory-inputs}

- The measured /memory and /reserved-memory of the actual unit \(this is the 12 GB unit; the 8 GB unit's high row differs\).
- The firmware memory map from uefi-fuxi's fuxiPkg, and the DarwinBoot hand-off page.

### Configuration {#memory-configuration}

- \[payload.adt\] owned\_memory\_size = 0x130000000 \(4.75 GiB window; mouse233's fuxi port value, inside either reading\).
- macOS override: owned\_memory\_excluded\_ranges 64, loader\_inputs true, owned\_memory\_outside\_ranges 64, owned\_memory\_outside\_reserved \["0xd0000000:0x10000"\]; owned\_memory\_size stays REQUIRED until the firmware hand-off.
- dts/fuxi.dts /memory now carries the measured 12 GB map: nine stock pairs, 0x8C0000000+0xC0000000 and 0x980000000+0x180000000 contiguous \(9 GiB System RAM, 8.663 GiB usable after the high\_reserved node\); the zero-size 0xd8800000 pair is omitted.

### Procedure {#memory-procedure}

- Compare the DTS /memory and /reserved-memory with /proc/iomem of the same unit, then with the firmware's memory map, then with the ADT DarwinBoot hands over.

### Development findings {#memory-findings}

- The 12 GB unit \(Android 16 OS3.0.310.0.WMCCNXM, 2026-12-08\) reports /proc/iomem System RAM 8c0000000-affffefff and /proc/device-tree/memory rows 0x8C0000000+0xC0000000 and 0x980000000+0x180000000: the System RAM line spans 9.00 GiB but has a 0.337 GiB reserved tail from 0xAEA700000, leaving an 8.663 GiB usable hole-free hardware run at 0x8C0000000 \(evidence/2026-12-08-fuxi-memory.md\). That is hardware: uefi-fuxi's FuxiBootMemoryDxe ADD\_BELOW SIZE\_4GB caps unclaimed additions, so the firmware-visible high row remains the 17 port's 5 GiB.
- That contradicts the 17 port's 12 GB row 0x8C0000000+0x140000000 \(5 GiB\), which came from the firmware map. Android's map does not show the reservation that produced it; the UEFI firmware map and the DarwinBoot hand-off page remain the authority for the window.
- DarwinBoot's hand-off page on fuxi reports kernel va 0xFFFFFFF00427C000 at pa 0x8C007C000, a 0x130000000 window, video 0xB8000000 at 1080x2400, EL1, PARange 2 \(40-bit\) \(17 port\). The iPadOS 4.75 GiB window stays inside the measured run.
- The macOS profile needs 6 GiB \(0x180000000\). The 6 GiB macOS window is not available from the current firmware: the hardware map's 8.663 GiB run is above the FuxiBootMemoryDxe ADD\_BELOW SIZE\_4GB cap, and the 17 port's 5 GiB is what the firmware sees. A firmware change \(raise ADD\_BELOW/install the high row\) or a previous-stage map is required; owned\_memory\_size stays REQUIRED.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- The committed map is Android's /proc/iomem and the stock DTS, not the UEFI firmware map; FuxiBootMemoryDxe's ADD\_BELOW SIZE\_4GB cap means the 8.663 GiB hardware run is not added as firmware memory above 4 GiB.
- The 8 GB unit differs \(0x880000000+0x39D00000 high row\) and was not measured here.
- The low /reserved-memory nodes are not yet copied into dts/fuxi.dts; the high run has none.
- The macOS window requirement is unresolved pending the hand-off page.

### Next action {#memory-next_action}

- Capture the DarwinBoot hand-off page from the boot-chain image \(kernel pa, window, video base, EL1, PARange\) and the ADT /chosen/memory-map; if it reports &gt;= 6 GiB, set the macOS owned\_memory\_size, otherwise raise ADD\_BELOW/install the high row in uefi-fuxi first and re-measure.

### Evidence {#memory-evidence}

- `source`: [Platform and memory adaptation: DMA, SMMU ownership and the handoff regions XNU receives.](https://unixnu.com/porting/platform)
- `source`: [The window arithmetic from the measured rows, the tool that repeats it and the capture procedure that replaces the estimate.](https://github.com/mpcnature/unixnu-fuxi/blob/9c8116081e7ad3a1d76cadbed00d58a3e6ad389b/docs/MEMORY-FUXI.md)
- `device`: [12 GB unit, Android 16 OS3.0.310.0.WMCCNXM: System RAM 8c0000000-affffefff; stock memory rows 0x8C0000000+0xC0000000 and 0x980000000+0x180000000 contiguous; window-candidates reports 9.00 GiB; the iomem reserved tail from 0xAEA700000 leaves 8.663 GiB usable. uefi-fuxi's FuxiBootMemoryDxe ADD\_BELOW SIZE\_4GB caps high additions, so the firmware-visible row is the 17 port's 5 GiB; the hand-off page still has to confirm the DarwinBoot window.](https://github.com/mpcnature/unixnu-fuxi/blob/9c8116081e7ad3a1d76cadbed00d58a3e6ad389b/evidence/2026-12-08-fuxi-memory.md)
  Command: <code>su -c 'cat /proc/iomem' and su -c 'od -An -tx1 /proc/device-tree/memory/reg' on the fuxi unit</code>. Revision: `22f451e00a61df721d3b6719e76da4a769a98abc`.

## Storage and root {#storage}

`planned`

Components: `ShengUfs`, `RamBlock`, `VerifiedRoot`, `VirtioMmioBlock`.

### Hardware and dependencies {#storage-inputs}

- UFS host/PHY registers, clocks, resets, regulators and the SMMU stream ID for fuxi's UFS LUN.
- The unit's GPT: partition names, first/last LBA and the userdata range.
- For macOS: the three window images, their &lt;window&gt;.vroot hash tables in userdata, and a decision on the owner anchor \(reuse the profile policies or regenerate\).

### Configuration {#storage-configuration}

- CONFIG\_XNU\_NATIVE\_RAM\_BLOCK=y in both defconfigs.
- CONFIG\_XNU\_SOURCE\_STORAGE and CONFIG\_XNU\_OWNER\_\* are not set \(G6\).
- ShengUfs is selected as a component; CONFIG\_XNU\_NATIVE\_UFS is not set.
- \[userdata\] first\_lba = 3110976, last\_lba = 124331002, lba\_bytes = 4096 \(GPT, 2026-12-08\); \[payload.runtime\] data\_gib = 400.

### Procedure {#storage-procedure}

- ./unixnu build userdata --os macos-27 --dry-run \(capacity\), then the real build; flash userdata only after the storage path reads correct blocks.

### Development findings {#storage-findings}

- The 27 kernel build now reaches the link and stops at a storage gate, not at a missing script: CI run 47830148892 \(head 6af5eb4\) compiled libfirehose as arm64e and then failed with 'NativeRamBlock requires the qualified original storage/AES prelink closure'. CONFIG\_XNU\_NATIVE\_RAM\_BLOCK=y is a 17-generation path: on the arm64e profiles the kernel refuses to link the RAM block without the original IOStorageFamily and SoftwareAES prelink closure, i.e. the source-storage route in docs/STORAGE-FUXI.md, not a RAM-disk shortcut.
- The signed policies both 27 profiles use are OS-build artifacts, not board artifacts: scripts/policies/&lt;profile&gt;/&lt;window&gt;/ in the sheng repository carries manifest.header.bin \(544 B\), trusted-key.bin \(395 B\) and verification.json whose image\_sha256 and volume\_uuid equal the profile's \[root\] entries \(checked for OS/SystemOS of 24A446 and OS/SystemOS/App of 26C5035r\). Any board carrying those window images verifies against those headers; the cost of reuse is that the kernel embeds the same 395-byte owner anchor. Regenerating with a fuxi anchor needs make-root-policies.py, the window images and a macOS host with OpenSSL 3 \(docs/STORAGE-FUXI.md\).
- The macOS build needs -include macos-target.h with TARGET\_OS\_OSX 1: the kernel keeps the iOS target triple, and the macOS IOStorageFamily carries three more members, so without it every later IOBlockStorageDevice vtable slot sits 3 slots early and the original IOBlockStorageDriver fails PAC on its calls \(scripts/build-sheng-source-storage.py:194-202\).
- The fuxi iPadOS 17 port reached the root-device wait and no further: with CONFIG\_XNU\_SOURCE\_STORAGE off, its kernel build script force-loads the RAM block and the owner-Data code of offline-owner-systemos-mount.patch stays out \(fuxi iPadOS 17 record, configuration area\).
- sheng's macOS boot presents OS, SystemOS and App as three verified windows. The signed headers are per profile and reusable, but the board must still link the runtime archive and place each window's hash table in userdata as &lt;window&gt;.vroot, and the window images must hash to the profile digests \(docs/STORAGE-FUXI.md\).
- ShengUfs is declared with os\_abi ipados-17.7.11-21H461 and macos-27.3-26C5035r in the catalog; the iPadOS 27 pairing is untested.
- The 28 board sources the archive recipe compiles are imported from UniXNU-sheng c8f92b2 with pinned SHA-256 and a closed include set \(docs/PACKAGE-SOURCES.md, package/PROVENANCE.md\). Portability audit: the four boot/log sources reference board symbols only through \_\_attribute\_\_\(\(weak\_import\)\) plus null tests \(BootLog.c 304, BootDiagExport.c 25, BootLatencyTrace.c 5, BootUiTraceProbe.c 1, zero strong\), and the strong imports of SourceStorage.cpp/SourceRootPolicies.cpp/SourceRootBinding.cpp are the archive's own API \(native\_ufs\_\*, native\_source\_\*, native\_verified\_block\_\*\), not sheng hardware.
- WifiFirmware.c and BluetoothFirmware.c take a strong dependency on volatile int native\_gpu\_addon\_stage and gate their reads on it. That symbol has no definition in this repository, in UniXNU or in UniXNU-sheng: all seven occurrences are references, so it belongs to the GPU-addon staging path. The first link that includes these two files fails on it.
- Nothing in package/ has been compiled: no Xcode and no kernel tree on this host, so the 27 compile records and headers are untested against these sources.
- The 12 GB unit's GPT \(4 KiB logical sectors\) gives userdata 3,110,976..124,331,002 = 496,517,230,592 bytes \(462.4 GiB\), with super 751,680..3,110,975 \(9 GiB\) and metadata 16,384..32,767 \(64 MiB\); data\_gib is set to 400, leaving \~46 GiB for the 16.26 GiB root set and margin \(evidence/2026-12-08-fuxi-storage.md\).

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory.
- Reads: SCSI capacity, GPT and known blocks are correct; OS/SystemOS windows stay within userdata.
- Root: the configured volume mounts and launchd starts. Persistence: writes survive reboot within the allocated Data region.

### Current limits {#storage-limits}

- The kernel cannot be linked with CONFIG\_XNU\_NATIVE\_RAM\_BLOCK on the 27 profile until that closure exists; dropping the option and booting to the root-device wait is the untested alternative.
- The GPT/userdata range is measured on Android, but no storage read has been attempted on fuxi with any UniXNU profile, and the userdata dry-run has not run.
- No fuxi build has run, so the policy reuse or regeneration decision is unmade \(docs/STORAGE-FUXI.md S3\).
- The board package sources the source-storage archive links \(SourceStorage.cpp, SourceRootPolicies.cpp, SourceRootBinding.cpp and the 27-only Boot\*/firmware sources\) are imported with SHA-256 pins but have not been compiled \(docs/PACKAGE-SOURCES.md\).

### Next action {#storage-next_action}

- Run ./unixnu build userdata --os macos-27 --dry-run against data\_gib 400 \(S2/S4\), then compile the imported archive and resolve native\_gpu\_addon\_stage \(S1\) and decide the owner anchor \(S3\).

### Evidence {#storage-evidence}

- `source`: [UFS host, PHY, clocks, resets, power, SMMU stream, DMA, LUN and root requirements.](https://unixnu.com/porting/ufs)
- `source`: [The three-window macOS userdata layout, the Data seed and the signed root policy requirement.](https://unixnu.com/porting/macos)
- `source`: [The archive recipe: policy verification fields, the VROOTB01 bundle, the board source list and the macOS TARGET\_OS\_OSX include.](https://github.com/UniXNU/UniXNU/blob/8542980d02b4d2cc5c32ee3542de1760b2562aac/scripts/build-sheng-source-storage.py)
- `source`: [How a window is signed and verified, and which files a policy directory holds.](https://github.com/UniXNU/UniXNU/blob/8542980d02b4d2cc5c32ee3542de1760b2562aac/scripts/make-root-policies.py)
- `source`: [The imported source set, the SHA-256 pin, the include-closure check and the weak/strong portability audit of these 28 files.](https://github.com/mpcnature/unixnu-fuxi/blob/9c8116081e7ad3a1d76cadbed00d58a3e6ad389b/docs/PACKAGE-SOURCES.md)
- `device`: [Logical sector 4096; userdata 3,110,976..124,331,002 = 496,517,230,592 bytes \(462.4 GiB\); super 751,680..3,110,975 \(9 GiB\); metadata 16,384..32,767 \(64 MiB\). data\_gib set to 400; the dry-run is pending.](https://github.com/mpcnature/unixnu-fuxi/blob/9c8116081e7ad3a1d76cadbed00d58a3e6ad389b/evidence/2026-12-08-fuxi-storage.md)
  Command: <code>su -c 'blockdev --getss /dev/block/sda; blockdev --getsize64 /dev/block/by-name/userdata; dd if=/dev/block/sda bs=4096 count=34'; GPT parsed on the fuxi unit</code>. Revision: `80ed4050a6417a82dcc5398e504cefcc52505ce4`.

## Display {#display}

`planned`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- Panel timing and command tables \(fuxi panel: 1080x2400, 32 bpp, 4320-byte rows\) from the stock DTS and the fuxi facts directory.
- The firmware framebuffer address 0xB8000000 and the splash\_region reservation.

### Configuration {#display-configuration}

- CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY=y.
- kernel\_args carry no display argument yet; the first bring-up uses the firmware framebuffer only.

### Procedure {#display-procedure}

- Build with GopFramebuffer, boot, and confirm the firmware's framebuffer is repainted by the kernel console \(vc-text=1 on macOS\).

### Development findings {#display-findings}

- On fuxi the firmware already publishes a working framebuffer: the DEBUG firmware log and DarwinBoot's bands appear on the panel, and the kernel's panic screen drew on the framebuffer DarwinBoot passed \(fuxi iPadOS 17 record, firmware area\).
- The fuxi iPadOS 17 port marked display planned: it had no panel driver, only the firmware framebuffer. The 27 display step is not a display-only script: build-gop-legacy-display-27.py is a 61 KB board build driver compiling 16 board sources \(display, USB, Ethernet, sleep, HID, keyboard cover, video, ADSP firmware, Bluetooth probe, Wn8030.c\), so fuxi needs its own driver with a per-subsystem source list rather than a copy.
- macOS additionally needs WindowServer to present 8-bit BGRA through direct scanout; sheng does that with a signed-text fixup in the dyld shared cache, carried here unchanged \(G9\).

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- No panel driver, no brightness control and no userland presentation on fuxi.
- The 27 display wrapper script is missing.

### Next action {#display-next_action}

- Port the 27 display wrapper and the panel command tables from the fuxi facts directory, then verify a full-screen red frame from userland.

### Evidence {#display-evidence}

- `source`: [Display adaptation: GOP framebuffer, timing probe, backlight and presentation.](https://unixnu.com/porting/display)

## Input {#input}

`planned`

Components: `ShengHidInput`, `ShengNovatekTouch`, `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- ST FTS \(FTM5\) controller over GENI SPI4 at 0xa90000, SPI 12 MHz, GPIO44-47, interrupt GPIO25, reset GPIO24, avdd PM8010 LDO6.
- The controller's report format and the touch facts captured by the 17 port.

### Configuration {#input-configuration}

- CONFIG\_XNU\_EXTRA\_LD\_ARCHIVES force-loads libFuxiTouch.a and libShengHidInput.a.
- kernel\_args: fuxi-touch=4, fuxi-touch-hid=1, sheng-touch-hid=1, fuxi-touch-panic=2 \(17 bring-up values; not yet carried into the 27 argument list\).

### Procedure {#input-procedure}

- Boot the probe, read the chip id row, tap the panel and read the contact rows; then repeat with the HID device enabled.

### Development findings {#input-findings}

- On fuxi the probe's stage 3 read the controller chip id 36 40 on hardware, and stage 4 reported real touches both by polling and by interrupt \(fuxi iPadOS 17 record, input area\).
- FuxiFtsTouch exists only in the fuxi fork's catalog; upstream UniXNU has neither the component nor its archive recipe \(G5\).
- The 17 touch probe is entered from bsd\_init through fuxi-touch-probe.patch, which is written against the xnu-10063 series.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- No 27 build of either archive.
- The probe patch is not ported to xnu-12377.

### Next action {#input-next_action}

- Port FuxiFtsTouch and the probe patch to the 27 series, then re-run stage 3 and 4.

### Evidence {#input-evidence}

- `source`: [Input adaptation: bus, sensor protocol, pins, interrupts, firmware and contact mapping.](https://unixnu.com/porting/input)

## GPU {#gpu}

`planned`

Components: `Adreno740`, `AdrenoMetal`, `AdrenoPM4`, `AdrenoFirmware`, `Sm8550Platform`.

### Hardware and dependencies {#gpu-inputs}

- Adreno 740 \(A740\) GPU and GMU registers, GPU SMMU stream IDs, GMU votes and the signed ZAP/SQE firmware for this chip.
- Metal plugin build for the macOS profile \(bundle with its executable in Contents/MacOS\).

### Configuration {#gpu-configuration}

- CONFIG\_XNU\_NATIVE\_ADRENO=y.
- components include Adreno740 and AdrenoMetal; the macOS override adds gpu-addon=1 and gpu\_addon = true so the kernel writes the plugin to /Library/GPUBundles.

### Procedure {#gpu-procedure}

- Build the GPU kits, boot with gpu-metal=1, render a known frame and read the fence/PM4 completion rows.

### Development findings {#gpu-findings}

- The fuxi iPadOS 17 port marked GPU planned: the SoC fragment enables the Adreno driver but fuxi\_defconfig leaves CONFIG\_XNU\_NATIVE\_ADRENO off \(fuxi iPadOS 17 record, configuration area\).
- The three prepare-\* generators derive their register, vote and SMMU tables from SHA-pinned a6xx\_gmu.c/a6xx\_gpu.c/a6xx\_catalog.c plus one board JSON \(sheng-platform.json\). The generator logic is board-independent; the OPP table, GMU votes and SMMU stream IDs in that JSON are board input, and none of fuxi's are recorded here.
- The 27 recipe's twelve script commands split six shared and six board \(scripts/audit-board-scripts.py\). The shared ones need no fork: fetch-adreno-inputs.py \(SHA-pinned Qualcomm Adreno source and firmware, GH\_TOKEN\) and build-adreno740-accelerator.py. The board ones are fetch-sheng-dts.py, prepare-sheng-gmu.py, prepare-sheng-gmu-votes.py, prepare-sheng-gpu-smmu.py, build-adreno740-kits.py and the 61 KB build-gop-legacy-display-27.py; fuxi has none of them \(G4, docs/GPU-DISPLAY-FUXI.md\).
- The signed ZAP firmware is board input; proprietary-files.txt lists it as still missing.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- No GPU driver, firmware or Metal plugin on fuxi.
- Five board scripts are missing.

### Next action {#gpu-next_action}

- Take the A740 firmware from the unit, port the five GPU recipes, and record one completed submission before attempting Metal.

### Evidence {#gpu-evidence}

- `source`: [GPU adaptation: generation, firmware, votes, SMMU, submission, fences and the Metal frontend ABI.](https://unixnu.com/porting/gpu)
- `source`: [The measured shared/board split of the 27 script commands, each board script's input contract and the D1-D6 task list.](https://github.com/mpcnature/unixnu-fuxi/blob/9c8116081e7ad3a1d76cadbed00d58a3e6ad389b/docs/GPU-DISPLAY-FUXI.md)

## Network {#network}

`planned`

Components: `Ath12kWifi`.

### Hardware and dependencies {#network-inputs}

- WCN7850 \(ath12k\) over PCIe/MHI: PCIe window, MHI channels, firmware board-2.bin and firmware-2.bin, regulatory board data.
- The macOS supplicant build \(target macos27\).

### Configuration {#network-configuration}

- Ath12kWifi is not in the base component list; the macOS override lists it only through the runtime wifi\_target. Adding it needs its firmware staged \(proprietary-files.txt\).

### Procedure {#network-procedure}

- Enumerate the PCIe device, boot MHI firmware, scan, associate, then run sustained traffic.

### Development findings {#network-findings}

- The fuxi iPadOS 17 port marked network planned and had no Wi-Fi component at all \(fuxi iPadOS 17 record\).
- macOS needs en0 as an IOEthernetController and WindowServer waits on the TimeSync clock that takes its identifier from en0's address \(docs/porting/macos\), so Wi-Fi is not optional for a macOS desktop.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### Current limits {#network-limits}

- Nothing implemented; the firmware inputs are not extracted.

### Next action {#network-next_action}

- Extract the WCN7850 firmware from the unit, add Ath12kWifi to both profiles, and verify scan results before association.

### Evidence {#network-evidence}

- `source`: [Wi-Fi adaptation: bus, firmware, interrupts, DMA, OS interface and association.](https://unixnu.com/porting/network)

## bluetooth {#bluetooth}

`planned`

Components: `QcaBluetooth`.

### Hardware and dependencies {#bluetooth-inputs}

- WCN7850 Bluetooth over UART with GENI DMA and UART.SK; the patched daemon, BlueTool and the capability library for the macOS profile.

### Configuration {#bluetooth-configuration}

- QcaBluetooth is listed in the macOS override components; the runtime bluetooth\_target is macos27.

### Procedure {#bluetooth-procedure}

- Open /dev/cu.BLTH, start the daemon, pair a device and transfer a file.

### Development findings {#bluetooth-findings}

- The catalog declares QcaBluetooth for ipados-27.0.1-24A446 and macos-27.3-26C5035r, i.e. the 27-era ABI already exists.
- sheng's macOS Bluetooth runs the daemon from the addon's sbin \(shown over /usr/sbin\) with the capability library in its lib \(docs/porting/macos\).

### Completion criteria {#bluetooth-completion}

- The daemon opens the serial device, the controller is initialized, and a pairing completes.

### Current limits {#bluetooth-limits}

- No fuxi UART/GENI wiring recorded yet.
- No userspace build.

### Next action {#bluetooth-next_action}

- Record the Bluetooth UART, its GENI instance and the GPIOs from the stock DTS, then build the userspace for macos27.

### Evidence {#bluetooth-evidence}

- `source`: [Bluetooth adaptation: Linux initialization, GENI DMA, UART.SK and BlueTool.](https://unixnu.com/porting/bluetooth)

## usb {#usb}

`planned`

Components: `QcomDwc3`.

### Hardware and dependencies {#usb-inputs}

- DWC3 controller instance, QMP/eUSB2 PHY, UCSI and the SMMU stream for the USB controller.
- A USB role switch that survives the handoff \(device mode is what the bring-up log needs\).

### Configuration {#usb-configuration}

- The macOS override kernel\_args carry usb=1; QcomDwc3 declares ipados-27.0.1-24A446.

### Procedure {#usb-procedure}

- Boot in device mode, confirm enumeration on the host, then read the kernel log over the USB console.

### Development findings {#usb-findings}

- sheng declares usb device-verified on the 27 generation, so the 27-era USB class bindings exist; fuxi's DWC3 instance and PHY are unrecorded.
- A USB console is the cheapest log transport for the first 27 boots, where the panel may still show only the firmware.

### Completion criteria {#usb-completion}

- The device enumerates, the console works, and host-mode storage/HID enumeration works afterwards.

### Current limits {#usb-limits}

- No fuxi USB input recorded.
- Not selected in the base component list.

### Next action {#usb-next_action}

- Add QcomDwc3 with the fuxi DWC3/PHY values and verify enumeration before the first userland attempt.

### Evidence {#usb-evidence}

- `source`: [USB adaptation: XDCI/XHCI, UCSI, eUSB2 and QMP PHY.](https://unixnu.com/porting/usb)

## cellular {#cellular}

`planned`

Components: `QcomBaseband`.

### Hardware and dependencies {#cellular-inputs}

- SM8550 modem: MBA/MPSS images, modem partition layout, FSG/EFS/NV storage, SMP2P/GLINK/QRTR transport, IPA v5.x/GSI configuration, SMMU streams and modem rails/clocks.
- The Apple side: ABM/BBUpdater firmware \(.bbfw\) and the baseband ADT nodes the selected IPSW expects.
- A SIM with an active data plan for the data checks.

### Configuration {#cellular-configuration}

- QcomBaseband is NOT in either component list yet: its catalog entry declares os\_abi "ipados-17.7.11-21H461 AppleBaseband IOUserClient", and its only worked example is Qualcomm SC7180 with IPA v4.2 \(docs/porting/baseband\).
- When the SM8550 adapter exists, the normal archive command is component:QcomBaseband with a board IPA adapter, plus a cellular area in the ADT \(/chosen/&lt;board&gt;-baseband, /baseband, baseband-chipset\).

### Procedure {#cellular-procedure}

- 1. Boot the modem and establish QMI over GLINK/QRTR.
- 2. Publish AppleBaseband, AppleBasebandPCIControl and one AppleBasebandPCIInterface per channel \(pbl, sahara, qmux1, qmux2\).
- 3. Read EF\_ICCID and EF\_IMSI and publish activation TLVs 0x42/0x43.
- 4. Start the data path: IPA/GSI, WDS/QMAP mux, pdp\_ip0..3.

### Development findings {#cellular-findings}

- The reference implementation connects iOS's ABM, BBUpdater and CommCenter to a Qualcomm modem through a QMUX/QRTR bridge, and replaces the Apple PCIe baseband class names over that transport \(docs/porting/baseband\). Its example targets SC7180, IPA v4.2 and iOS 17 \(21H461\), not SM8550 and not 27.
- SM8550's modem path is a different data engine \(IPA v5.x\) than the v4.2 example, so coachz\_ipa\_config.c, coachz\_gsi.c and coachz\_modem.c cannot be reused as-is; the bridge and the Apple ABI layers can.
- The 27 ABI is unverified for the baseband classes: the catalog records the AppleBaseband IOUserClient only for ipados-17.7.11, and UserClient selectors, argument sizes and asynchronous completion shapes are exactly what changed between generations.
- Qualcomm modem images, EFS/NV contents and the Apple .bbfw are three separate inputs; none is extracted for this unit.
- A modem that is only half-bridged is worse than none: CommCenter resets the baseband when PRI/GRI segments are not acknowledged, which is why the reference acknowledges BSP 0xa000/SetConfig 0xe00d and answers 0xa001 with the next segment number.

### Completion criteria {#cellular-completion}

- Modem boot and QMI service discovery; SIM identity \(ICCID/IMSI\) over QMI; CommCenter talks to the modem and reads the SIM; network registration \(NAS\) and PDP attachment; IPv4 data through pdp\_ip0; then reset, flight mode and eSIM as separate checkpoints.

### Current limits {#cellular-limits}

- No SM8550 IPA adapter, no QMUX/QRTR transport for fuxi, no 27 ABI bindings, no firmware extracted.
- This is the largest single block of work in the port and it is blocked behind storage, USB and the 27 userland: none of the baseband checkpoints can be observed before launchd runs.

### Next action {#cellular-next_action}

- First measure the modem's transport on fuxi: read the stock DTS for the MPSS/MBA reserved regions, SMEM/SMP2P, GLINK/QRTR and the IPA instance, and capture the modem boot log from Android. Then write the SM8550 IPA/GSI adapter against IPA v5.x and keep the QcomBaseband bridge layers unchanged.

### Evidence {#cellular-evidence}

- `source`: [The full baseband adaptation guide: layers, modem startup, the iOS bridge, the data path and the Coachz reference's verified scope.](https://unixnu.com/porting/baseband)
- `source`: [QcomBaseband's catalog entry: os\_abi "ipados-17.7.11-21H461 AppleBaseband IOUserClient".](https://github.com/UniXNU/UniXNU/blob/8542980d02b4d2cc5c32ee3542de1760b2562aac/components.toml)
- `source`: [The bridge entry points and the two board data hooks whose signatures docs/BASEBAND-FUXI.md fixes for the fuxi adapter.](https://github.com/UniXNU/QcomBaseband/blob/dd0199cf3300764ed52b23f4a47761f91fab21a2/baseband/QcomBaseband.h)

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- ADSP firmware \(adsp.mbn, adspsqnsys.img\), GPR/GLINK transport, codec \(WCD939x class\) registers, clock and macro configuration, soundwire or I2S wiring from the stock DTS.
- macOS: an audio server plug-in built as a driver bundle in /Library/Audio/Plug-Ins/HAL.

### Configuration {#audio-configuration}

- Not in either component list. The macOS override sets audio\_target arm64e-apple-macos27.0, which only matters once a plug-in exists.

### Procedure {#audio-procedure}

- Boot the ADSP, enumerate the codec, then play and capture a known tone with the route declared in the DTS.

### Development findings {#audio-findings}

- sheng runs adsp=2 and audio=12 on the 27 generation with the same SoC class; fuxi's codec and speaker amplifier wiring differ from sheng's tablet.
- Audio is deliberately late in the sequence: it needs storage, interrupts and the platform power path already working.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- Nothing implemented; ADSP firmware not extracted.

### Next action {#audio-next_action}

- Record the codec, amplifiers, clock sources and ADSP reserved memory from the stock DTS before writing any driver.

### Evidence {#audio-evidence}

- `source`: [DSP, audio and power adaptation: ADSP, codec routes, clocks and firmware services.](https://unixnu.com/porting/power)

## Power {#power}

`planned`

Components: `Sm8550Platform`.

### Hardware and dependencies {#power-inputs}

- PM8550/PM8010/PMK8550 regulator, clock and RPMh resources; battery fuel gauge and charger; the QMP handshake for the ADSP/CDSP/MPSS subsystems.

### Configuration {#power-configuration}

- CONFIG\_XNU\_SHENG\_PMGR=y publishes the PMGR bridge AMFI waits for; kernel\_args carry sheng-pmgr=2.

### Procedure {#power-procedure}

- Read the fuel gauge and charger state, run one CPU frequency transition, then attempt a sleep/resume cycle.

### Development findings {#power-findings}

- On fuxi the PMGR bridge is what let the kernel run past bsd\_init: without it AMFI panics with "AMFI: No PMGR?" a few seconds in, and with it the boot ends in the root device wait \(fuxi iPadOS 17 record, power area\).
- That bridge is not power management: its power operations stop with a panic \(same record\).
- sheng's 27 recipe avoids the AMFI wait differently, by reporting a virtual platform in the ADT \(vmm-present = 1\). Both routes exist; this draft keeps the bridge \(G3\).

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- No battery, charger, CPU-frequency or thermal path on fuxi.
- The secondaries' cluster-E timer interrupt gap may be a power/clock issue and is unresolved.

### Next action {#power-next_action}

- Decide the AMFI route \(bridge vs vmm-present\) at the first 27 boot, then add the fuel gauge and one CPU frequency step.

### Evidence {#power-evidence}

- `source`: [DSP and power adaptation: regulators, battery units, firmware ownership and transitions.](https://unixnu.com/porting/power)

## Image assembly {#packaging}

`planned`

Components: `DarwinBoot`.

### Hardware and dependencies {#packaging-inputs}

- A macOS host with Xcode 26.6, LLVM/LLD 22, Python 3.14, and the IPSWs the two profiles pin.
- The board's platform seed \(UNIXNU\_UNIQUE\_CHIP\_ID\), which is not in any repository.
- For macOS: the Data seed, made once as root from the system volume.

### Configuration {#packaging-configuration}

- \[payload\] size\_mib 256; \[bootimg.image\] v0 geometry; \[os\_overrides."macos-27.3-26C5035r".bootimg\] max\_image\_bytes 202375168.
- scripts/package.sh is the unmodified template script; it reads \[package\] and runs unixnu release.

### Procedure {#packaging-procedure}

- scripts/package.sh --check --os 27
- scripts/package.sh --os macos-27 --uefi ../uefi-fuxi
- fastboot boot out/&lt;device&gt;/&lt;profile&gt;/&lt;config&gt;/boot.img

### Development findings {#packaging-findings}

- sheng's macOS image is 256 MiB of logical payload with chunk compression and fits the 193 MiB boot-image limit it has to respect; fuxi's v0 container has a different limit and none of this has been measured here.
- The macOS seed must be new and its volume UUID is bound into the kernel build; a payload built with a seed whose UUID differs stops and asks for a kernel build \(docs/porting/macos\).

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- The boot chain builds in CI, but no full kernel/payload build has run: this host has no Xcode, no ld64 and no macOS SDK.
- The build path is a GitHub Actions workflow \(.github/workflows/build.yml, docs/CI.md\): its boot-chain job has run \(47344215703\), but the 27 kernel job is expected to fail until G4/G5/G7 close; its lint is not a YAML parse.
- The archive lists are incomplete by design, so the first build will stop at a missing archive.

### Next action {#packaging-next_action}

- Run the check stage on a macOS host and treat its first error as the start of the real work list.

### Evidence {#packaging-evidence}

- `source`: [The packaging script contract: every input comes from board.toml, the script itself is shared.](https://unixnu.com/porting/packaging)

## Diagnostics {#diagnostics}

`planned`

### Hardware and dependencies {#diagnostics-inputs}

- A log transport that survives the kernel handoff: the firmware log exporter, the panel, or USB.

### Configuration {#diagnostics-configuration}

- \[payload\] panic\_screen = true; kernel\_args keep -v, serial=3, debug=0x14e and kt\_fixed\_zones=120 \(the 17 bring-up set, verified to produce a readable panic screen on fuxi\).

### Procedure {#diagnostics-procedure}

- Record the last completed checkpoint after every boot: firmware menu, DarwinBoot hand-off, XNU entry, bsd\_init, launchd.

### Development findings {#diagnostics-findings}

- The fuxi iPadOS 17 port located two separate early stalls with entry-probe reset images that rebooted at chosen points in arm\_init; that technique needs no console and is the reason the record can name the failing call \(fuxi iPadOS 17 record, cpu area\).
- Its panic screen draws on the framebuffer DarwinBoot passes, which makes panic\_screen = true the cheapest readout on this board.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- No device is attached to this host; no log exists for any 27 image.
- unixnu.lock cannot be generated without resolving sources.

### Next action {#diagnostics-next_action}

- Run the eight checkpoints of docs/BRINGUP-CHECKLIST.md in order, stop at the first one that fails, and commit that stage's evidence file \(scripts/check-evidence.py validates the entry before it goes into this record\).

### Evidence {#diagnostics-evidence}

- `source`: [Log transport, persistent capture and the firmware log exporter.](https://unixnu.com/porting/log-capture)
- `source`: [The eight checkpoints with their pass conditions, capture steps, failure actions and the record entry each one produces.](https://github.com/mpcnature/unixnu-fuxi/blob/9c8116081e7ad3a1d76cadbed00d58a3e6ad389b/docs/BRINGUP-CHECKLIST.md)

## arm64e-os {#arm64e-os}

`planned`

Components: `XnuPrelink`, `DarwinBoot`, `SoftwareAES`, `AppleKeyStoreState`.

### Hardware and dependencies {#arm64e-os-inputs}

- PAC capability of every enabled fuxi CPU, and a hypervisor that does not trap the key registers \(HCR\_EL2.APK/API clear\).
- The ipados-27.0.1-24A446 profile: XNU 12377.121.6, prelink slide -0x1000000, the fileset reference build.
- For macOS, the same XNU built with XNU\_TARGET\_OS\_OSX and the macOS patch series.

### Configuration {#arm64e-os-configuration}

- os\_profile = ipados-27.0.1-24A446 \(arm64e\); the macOS override selects macos-27.3-26C5035r and os:configs/macos.config.
- CONFIG\_XNU\_KERNEL\_CHAINED\_FIXUPS=y in both defconfigs.

### Procedure {#arm64e-os-procedure}

- Check ID\_AA64ISAR1\_EL1 \(APA/API, GPA/GPI\) or ID\_AA64ISAR2\_EL1 \(APA3/GPA3\), write the five key registers at EL1, and run PACIA/AUTIA on every core. Record the values in this area.

### Development findings {#arm64e-os-findings}

- An arm64e image needs FEAT\_PAuth with address and generic keys, EL1 key-register writes that do not trap, PAC instructions that do not trap at EL1 or EL0, a listed SoC support and 4 KiB stage 1 translation \(docs/porting/arm64e\). fuxi is not on the supported-device list; sheng is, on the same SoC, which is evidence about the SoC and not about this board.
- The arm64e prelink links the original arm64e kexts of the target kernelcache: the iPadOS 27 kernelcache is an MH\_FILESET with stripped symbols whose kext code branches directly into the kernel, while the macOS 27.3 kernelcache keeps its symbols and stays at its linked addresses \(same page\).
- sheng's arm64e area is itself only planned in its published record: even the reference board has not closed this area.
- On the unit \(Android 16 OS3.0.310.0.WMCCNXM\), /proc/cpuinfo advertises paca pacg and the boot state reports verifiedbootstate=green, flash.locked=1, veritymode=enforcing. paca/pacg is a partial hint, not the G3 test \(Gunyah may mask the ID registers\); the lock state conflicts with the 2026-12-07 fastboot boot and needs fastboot getvar unlocked \(evidence/2026-12-08-fuxi-storage.md\).
- The EL0 ID read on the unit \(2026-12-08\) gives ID\_AA64ISAR1\_EL1 0x0010101101211052 \(APA 2, API 5, GPI 1, GPA 2\) and ID\_AA64ISAR2\_EL1 0; all four PAC fields are nonzero. The view is sanitized \(PFR0 EL2/EL3 0, MMFR0 PARange 0 while DarwinBoot reported PARange 2\), so this is a hint, not the EL1 key/PACIA test \(evidence/2026-12-08-fuxi-el0-idregs.md\).

### Completion criteria {#arm64e-os-completion}

- Every requirement check passes on every enabled CPU, both profiles build, and an arm64e userland reaches launchd.

### Current limits {#arm64e-os-limits}

- No EL1 key-register or PACIA/AUTIA check has run on fuxi; the EL0 ID read \(ISAR1 0x0010101101211052\) and /proc/cpuinfo's paca/pacg are hints only, and the guest view is sanitized.
- No ios-27 profile exists in UniXNU yet \(a staged draft is in docs/G1-PROFILE/, G1\).
- The PAC key handling is shared by all processes on this generation, so it does not isolate them; that is a known property of the method, not a fuxi bug.

### Next action {#arm64e-os-next_action}

- The EL0 ID read is done \(ISAR1 0x0010101101211052; evidence/2026-12-08-fuxi-el0-idregs.md\). Run the remaining EL1 checks \(five key-register writes, PACIA/AUTIA, HCR\_EL2.APK/API\) with package/El1Probe.c on the payload; they decide whether the rest of this port is possible at all. The probe cross-compiles clean for aarch64-none-elf with clang 19.1.5 and -Werror, and its disassembly writes all ten PAC key halves plus paciza/autiza; compiling it caught that S3\_0\_C2\_C1\_0/1 are the two halves of APIAKey rather than two keys. What remains is the device run and the wiring into the board package \(docs/P1-ARM64E-PROBE.md\).

### Evidence {#arm64e-os-evidence}

- `source`: [Requirements, supported devices, profile layout, PAC programming and the per-OS facts for the 27 profiles.](https://unixnu.com/porting/arm64e)
- `device`: [Features include paca pacg; verifiedbootstate green, flash.locked 1, veritymode enforcing. Partial PAC hint only; the EL1 key-register/PACIA checks and the bootloader unlock state are still unread.](https://github.com/mpcnature/unixnu-fuxi/blob/9c8116081e7ad3a1d76cadbed00d58a3e6ad389b/evidence/2026-12-08-fuxi-storage.md)
  Command: <code>su -c 'grep -m1 "^Features" /proc/cpuinfo'; getprop ro.boot.verifiedbootstate; getprop ro.boot.flash.locked; getprop ro.boot.veritymode (on the fuxi unit)</code>. Revision: `80ed4050a6417a82dcc5398e504cefcc52505ce4`.
- `device`: [ID\_AA64ISAR1\_EL1 0x0010101101211052 \(APA 2, API 5, GPI 1, GPA 2\), ISAR2 0, PFR0 0x0001000000110011, MMFR0 0x00000111ff000000, CTR\_EL0 0x000000049444c004; no register trapped. A hint, not the EL1 key/PACIA test.](https://github.com/mpcnature/unixnu-fuxi/blob/9c8116081e7ad3a1d76cadbed00d58a3e6ad389b/evidence/2026-12-08-fuxi-el0-idregs.md)
  Command: <code>clang -O1 -o idreg idreg.c &amp;&amp; ./idreg (EL0 mrs with a SIGILL handler) on the fuxi unit</code>. Revision: `fd235584932a83942923221281191ac3ff609194`.

</div>
