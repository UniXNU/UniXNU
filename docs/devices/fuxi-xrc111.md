# Xiaomi 13 \(XRC111\)

[XRC111/unixnu-fuxi](https://github.com/XRC111/unixnu-fuxi)

<div v-pre>

Xiaomi 13 \(fuxi\). Board files from the UniXNU device template, the FTM5 touch driver and its staged kernel probe; CI builds the kernel, the payload, the DEBUG firmware and the fastboot boot image. On 2026-11-02 the image boots on the device to bsd\_init \(e901139\), and the touch probe's stage 3 reads the controller's chip id 36 40 there. With the PMGR bridge \(484a650\) the kernel runs on to the root device wait, and stage 4 reports real touches, with polling and with the interrupt. On 2026-11-13 a second unit \(XRC111, 8 GiB, HyperOS 4.0.0.12\) reproduced the whole chain with the CI image of ed31173 in one boot: the HyperOS 4.0 ABL takes the v0 container, all seven secondary cores run with timer interrupts and IPIs on every core, a real tap reports through the interrupt into HID, and the restore ramdisk's userland runs \(evidence/2026-11-13-first-boot.md\).

Source record: [porting.toml](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/porting.toml), `7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `host-verified` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `host-verified` |
| [Input](#input) | `host-verified` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `implemented` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- UniXNU examples/device template \(SM8550, iPadOS 17.7.11 profile\).
- UniXNU-sm8550-common at 23b2049fcd9e30356161def84231334fb55ecca9.

### Configuration {#configuration-configuration}

- board.toml: name fuxi, kit fuxi, soc\_source sm8550, os\_profile ipados-17.7.11-21H461, device\_tree.source device:dts/fuxi.dts.
- configs/fuxi\_defconfig: the template options, CONFIG\_XNU\_NATIVE\_ADRENO off \(the SoC fragment turns it on\), and CONFIG\_XNU\_EXTRA\_LD\_ARCHIVES for the touch archive and the force-loaded HID archive. The arch fragment sets CONFIG\_XNU\_BUILD\_ARCHIVES, CONFIG\_XNU\_NATIVE\_AES, CONFIG\_XNU\_NATIVE\_ARCH\_TIMER and CONFIG\_XNU\_NATIVE\_PAN; the OS fragment sets CONFIG\_XNU\_SOURCE\_MOCKFS.
- \[kernel\] archives in build order: corecrypto \(plain and namespaced\), ArmDTPlatform, ArmCpu, SoftwareAES and its bindings, libpthread, the mockfs fixture, build-fuxi-platform-power.py, build-fuxi-hid-input.py, build-fuxi-ram-block.py, build-fuxi-touch.py.

### Procedure {#configuration-procedure}

- ./unixnu defconfig fuxi\_defconfig -D ../unixnu-fuxi
- ./unixnu status --json
- ./unixnu build kernel

### Development findings {#configuration-findings}

- README.md now records the launchd breakthrough: root mode mounts the OS window, the ROOTAUTH gate is passed, and initproc fails on a missing libSystem.B.dylib because the dyld shared cache lives in a volume that is not mounted yet. It also explains why the root-seal change is an archive step rather than a patch, and documents the read-only root-layout probe.
- README.md documents the display handoff: the firmware publishes FB\_HANDOFF at the end of the display reserved region and stamps the magic last, the probe reads that record instead of trusting the console descriptor, and facts/display\_inputs.json records which mainline sources the register offsets are checked against \(four of the seven files agree with the hashes UniXNU-sheng pins\).
- board.toml now carries the display handoff arguments: fuxi-display=1, and fuxi-display-base / fuxi-display-size naming the display reserved region \(the tree cont\_splash\_region, 0xb8000000 + 0x2b00000\). The probe reads the firmware FB\_HANDOFF record at the end of that region instead of trusting the console descriptor, and PE\_parse\_boot\_argn accepts 0x hexadecimal, so the arguments parse exactly as written.
- README.md describes the storage line as it now stands: root mode mounted the OS window and the boot stopped at the Apple-seal gate in bsd\_init, the rd argument cannot skip that gate without also breaking the root-device match, and fuxi-owner-root-auth.patch lowers only the seal check while NativeUfs still authenticates every block against the owner policy. It also documents the display line: the engine and panel values, and that the present code is a read-only probe.
- Both workflows pin a fixed concurrency group. Including github.run\_id in the group made every run its own group, so the setting never restrained anything and two builds once downloaded the 8 GiB IPSW windows at the same time; build.yml now cancels the older run on a new commit and the hand-started image workflow queues instead.
- README.md describes the storage line as it actually stands: the probe mode and the root mode are different code paths, the partition carries the two .vroot tables as manifest version 2 data objects, and the ABL refuses any boot image larger than the 192 MiB boot\_a partition \(a refused boot marks the slot unbootable, which fastboot set\_active a clears\).
- The signed policies are header-only. kits/VerifiedRoot/tools/manifest.py writes a 160-byte header and a 384-byte RSA-3072 signature followed by one SHA-256 per 4 KiB block, and the two windows of iPadOS 17.7.11 come to 1,483,785 + 806,400 blocks, so the inline tables are 73,285,920 bytes that do not compress. Carried in the kernel they took boot.img to 203.6 MiB and the fuxi ABL refused the image: fastboot boot answers Failed to load/authenticate boot image: Load Error for anything larger than the 192 MiB boot\_a partition, and after that refusal the bootloader marked slot a unbootable, which fastboot set\_active a clears. scripts/build-fuxi-root-policy.py therefore writes a 544-byte envelope as manifest.bin and the table as the root-image data object window.vroot, which NativeUfs loads itself: it takes the block count from header offset 32 when manifestBytes equals VR\_HEADER\_BYTES plus VR\_SIGNATURE\_BYTES and reads the object named after the manifest window. That returns boot.img to about 138 MiB, the size that already booted. The archive step still needs bsd\_init.o.json from a completed unixnu build kernel, so the image-only run passes --no-archive.
- The dual-system partition needed a GPT entry the 32-entry fuxi table did not have. The header already reserves 16 KiB for the entry array \(UsableLBA starts at 6, the backup array ends before the backup header\), which is the UEFI layout for 128 entries, so scripts/dual\_sys-gpt-entry-growth.patch grows NumberOfPartitionEntries 32 to 128 inside that space, zero-pads the array and recomputes both CRCs while every existing entry, both usable bounds and the protective MBR stay byte-identical. Verified against the official parser before the device was written.
- ci/build.yml caches unixnu/out/ipsw \(key ipsw-21H461-os-systemos-v1\) because the policy step hashes both windows and a rebuild otherwise spends half an hour re-downloading 8 GiB. The cache is saved only when the kernel step succeeded, so a broken download never becomes the cached copy later runs trust. The fetch step tests with an if rather than a failing glob, because the workflows run under set -e and an empty ls in a command substitution aborts the step before the else branch.
- scripts/build-arm-driver.py keeps a weak no-op boot\_progress\_poll in the ShengUfs archive: NativeUfs calls it on every window read and a weak reference still needs a definition in a static link, while the verified-root probe archive does not carry one \(run 43569614520 failed on exactly that symbol once the policy stub was removed\).
- scripts/build-fuxi-root-policy.py signs the two Windows of the unixnu image with an owner RSA-3072 key \(kits/VerifiedRoot/tools/manifest.py\) and builds build/verified-root-os-xnu-bundle/libVerifiedRootProbe.a, which CONFIG\_XNU\_EXTRA\_LD\_ARCHIVES puts on the kernel link line; the device override no longer generates a policy stub, because defining those symbols twice is a duplicate symbol. The script needs the IPSW disk images \(UNIXNU\_IPSW\_DIR, exported by ci/build.yml after ./unixnu ipsw fetch OS "Cryptex1,SystemOS"\), and the archive carries \~70 MB of block hashes, so the prelinked kernel grows accordingly.
- scripts/build-arm-driver.py also substitutes the root partition name for the ShengUfs build: ShengUfs 99d8bcd hardcodes static const char wanted\[\] = "userdata" in RootLayout.h and has no build switch \(upstream main is identical\), so the build rewrites that one line to "unixnu" in the throwaway tree, which is how the aston port handles its vendored copy. The match is exact and the build fails loudly if a revision rewords it. This board was given a 32 GiB unixnu partition by evidence/2026-11-14-dual-system-partition.md, so native-ufs-probe=10 now reports that partition instead of userdata.
- scripts/build-arm-driver.py \(the device override\) generates verified-policy.cpp for the ShengUfs build: an empty policy row &\#123;&\#123;nullptr, 0&\#125;&\#125;, a zero count, an all-zero key and refusing vr\_\* entry points, so configureVerification disables verification instead of linking a signed bundle. The const definitions carry extern declarations: at namespace scope a const has internal linkage in C++, and without the externs the link failed on \_verified\_root\_key and \_vr\_xnu\_crypto \(run 43553985265\). The used attribute keeps the unreferenced-in-TU key and crypto table in the object.
- CI \(.github/workflows/build.yml\) pins OddlyLabs/UniXNU and OddlyLabs/uefi-fuxi at full revisions; after merging upstream into either fork, update UNIXNU\_REF or UEFI\_REF and let the image job run again.
- The image job installs Homebrew's openssl@3 itself rather than relying on the runner image: the encryption step uses OpenSSL 3 \(PBKDF2 for the image, RSA-OAEP with SHA-256 for its key\).
- configs/fuxi\_defconfig sets CONFIG\_XNU\_DT\_PANIC\_REGION. The template and the arch, SoC and OS fragments leave it off, and then the BCM2837 target uses its fixed panic log address \(see memory\); every other SM8550 defconfig in reach \(UniXNU-sheng, Kerfand, MinecraftVM\) sets it. On the device the kernel with it passes PE\_create\_console and reaches bsd\_init \(evidence/2026-11-02-first-boot.md\). The kernel check of the image job fails if PE\_create\_console mentions 0x3c0f.
- CI pins uefi-fuxi c5793bc2 since the memory map fix for this 12 GB unit \(see firmware and memory\).
- configs/fuxi\_defconfig sets CONFIG\_XNU\_SHENG\_PMGR and board.toml adds build-fuxi-platform-power.py to the archives and sheng-pmgr=2 to the boot arguments, as UniXNU-sheng and the community fuxi ports do: AMFI needs an ApplePMGRNub \(see power\).
- The image job also uploads the unpatched prelinked kernel \(gzip\) and payload.json, the kernel encrypted with the image key, so payload variants such as entry-probe images are built without macOS.
- The host tests byte-compile scripts/\*.py and ci/\*.py and parse ci/decrypt-boot-image.sh with bash -n, so the image tools are checked on every push.
- The merged configuration is the arch, SoC and OS fragments followed by the defconfig; the archive list has to cover every archive the merged options require, not only those of the template defconfig.
- CONFIG\_XNU\_SOURCE\_MOCKFS \(OS fragment\) makes vfs\_conf.o reference mockfs, so the link needs build/mockfs-fixture/libmockfs\_fixture.a: the first CI kernel build at 450f518 applied all 62 patches and built every listed archive, then stopped at that missing archive.
- ArmCpu needs the source corecrypto provider, so corecrypto is built before the components, as in UniXNU-sheng.
- board.toml's kernel\_args start the secondary cores \(sheng-smp=1 armcpu-spi-ipi=1 armcpu-self-ipi=1, the arguments of image s3-selfipi\) and run the touch probe to stage 4 with the HID digitizer \(fuxi-touch=4 fuxi-touch-hid=1 fuxi-touch-panic=2\), so the CI image waits for a touch and otherwise ends in the root device wait.
- fuxi\_defconfig sets CONFIG\_XNU\_NATIVE\_RAM\_BLOCK=y. Without CONFIG\_XNU\_SOURCE\_STORAGE the kernel build script requires CONFIG\_XNU\_NATIVE\_AES \(set by the arch fragment\) and force-loads build/ram-block/libRamBlock.a; the owner Data code of patches/xnu/offline-owner-systemos-mount.patch stays out, since CONFIG\_XNU\_OWNER\_DATA\_MOUNT is not set.
- board.toml's kernel\_args add sheng-touch-hid=1, which NativeHidInput reads to give its default device the digitizer collection.
- board.toml kernel\_args carry fuxi-root-check=2 as of 2026-11-21 \(was 1\): the probe runs in bsd\_init and the boot continues past it to initproc failed to start, so with a verbose kernel the FuxiRoot lines are already gone from the panel when it stops. mode 2 logs the same report and then panics with the summary, which is what stays visible. The argument belongs to configuration even though the code it turns on belongs to storage.
- board.toml uses native-ufs-probe=12 rather than native-ufs-root=1 for the 2026-11-21 media diagnostic: NativeUfs::start sets probe and returns before the root-mode branch whenever a probe number is present, so the two arguments cannot both be given. Probe 12 calls the same startRoot root mode calls and then panics with the IOMedia list, which is the observation this boot needs.
- The build workflow now hands the payload a real Data seed instead of the restore ramdisk \(2026-11-21\): the payload step already passed --data-ramdisk, but the variable named the restore ramdisk, which exists so the RAM block has a disk behind it and is not the volume launchd puts /private/var on. A Make the Data seed step builds a 5 GiB APFS container first.
- board.toml now turns on the Data store \(2026-11-21\): \[payload.adt\] persistent\_data = true keeps the store across boots, because devicetree.py otherwise writes ephemeral-storage = 1 into /chosen whenever a seed is present. The XNU arguments gained -apfs\_shared\_datavolume, which is what makes APFS expose the shared Data volume that carries the dyld cache, and sheng-data-persist=2, which opens the store write window where 1 only validates it. native-ufs-probe=12 is gone again: NativeUfs::start returns as soon as a probe number is set, so root mode cannot run beside it.
- A Data seed without Setup preferences reaches the Hello pages, not the home screen \(2026-11-21\): seed-data-skip-setup.py writes the purplebuddy, springboard and migration preferences \(SetupDone, SetupFinishedAllSteps, SetupVersion 11, BKNoWatchdogs, LastSystemVersion\) and creates the /private/var/containers directories that live on the data volume. board.toml therefore names it as \[payload\] skip\_setup\_tool and the payload step passes --skip-setup, because an empty container alone boots into Setup.
- hdiutil create -fs APFS and the following attach do not agree \(2026-11-21\): the first seed step failed on the runner with hdiutil attach failed - image not recognized for a -type SPARSE -fs APFS image. The working sequence is two steps: create an empty UDRW UDIF image, attach it without -mount, run newfs\_apfs on the device, then dd the raw character device. run\(\) echoes each command, so a later failure names the invocation instead of reporting only that hdiutil failed.
- board.toml builds and calls the scanout filler \(2026-11-21\): build-fuxi-display-fill.py compiles package/FuxiDisplayFill.cpp with the recorded XNU flags, build-fuxi-display-fill-call.py inserts the call after fuxi\_display\_probe\(\) in bsd\_init \(the anchor the display patch provides\), and CONFIG\_XNU\_EXTRA\_LD\_ARCHIVES links libFuxiDisplayFill.a after libFuxiDisplay.a. The boot argument fuxi-display-fill=2 keeps it off unless the argument is present.

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.

### Current limits {#configuration-limits}

- unixnu.lock is not committed yet.

### Next action {#configuration-next_action}

- Run ./unixnu fetch and commit unixnu.lock.

### Evidence {#configuration-evidence}

- `source`: [Board selection and archive order](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/board.toml)
- `host`: [All sources resolved, 62 patches applied, nine archives built, kernel linked and prelinked](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41261795785)
  Command: <code>./unixnu defconfig fuxi_defconfig; ./unixnu build kernel</code>. Revision: `8b4c03f69fc15878d7ee92c0f157215fa235d78d`.
- `device`: [with fuxi-root-check=1 the boot reached initproc failed to start exactly as it had before and the FuxiRoot lines were not on the panel, because they had scrolled away; the mode=2 build is what makes the summary survive the stop, and it is the one committed here](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-21-root-image-dissected.md)
  Command: <code>fastboot boot of the run 44886794079 image (sha256 cb456c8f..., 15bdc0b) with board.toml kernel_args ending in fuxi-root-check=1, then the same build with 2</code>. Revision: `5c5429f9898552b2ae943f59295e63421d3fb437`.
- `source`: [board.toml carries native-ufs-probe=12 instead of native-ufs-root=1 for this diagnostic boot: NativeUfs::start returns as soon as a probe number is set, and probe 12 runs the same startRoot that root mode uses before panicking with every IOMedia it can see](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-21-root-image-dissected.md)
- `source`: [the image job builds a real Data seed with scripts/make-data-seed.py --gib 5 and points UNIXNU\_DATA\_RAMDISK at it before the payload step](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/.github/workflows/build.yml)
- `source`: [board.toml sets \[payload.adt\] persistent\_data = true and adds native-ufs-root=1, -apfs\_shared\_datavolume and sheng-data-persist=2 to the XNU arguments](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-21-os-volume-and-data-seed.md)
- `source`: [the Make the Data seed step and the payload step now pass --skip-setup, and board.toml names skip\_setup\_tool; the seed step failed once on the runner with hdiutil attach image not recognized before the two-step create/attach/newfs\_apfs sequence replaced the single -fs create](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/.github/workflows/build.yml)
- `source`: [board.toml \[kernel\] archives gains build-fuxi-display-fill.py and build-fuxi-display-fill-call.py, kernel\_args gains fuxi-display-fill=2, and fuxi\_defconfig links libFuxiDisplayFill.a](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/board.toml)

## Firmware and boot {#firmware}

`host-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- OddlyLabs/uefi-fuxi, branch fuxi: a fork of UniXNU/uefi-sheng \(the official Mu-Silicium fork for UniXNU\) with the nine fuxi bring-up commits of matejkoo217/uefi-fuxi cherry-picked \(authors kept, cherry-pick -x\); its fuxiPkg derives from Silicium's SM8550 nuwa \(Xiaomi 13 Pro\).
- fastboot boot of the image \(temporary, nothing is written to the device\).

### Configuration {#firmware-configuration}

- board.toml \[firmware\]: config fuxi, dsc Platforms/Xiaomi/fuxiPkg/fuxi.dsc, fd Build/fuxiPkg/&\#123;target&\#125;\_CLANGPDB/FV/SILICIUM\_UEFI.fd, and the submodules, edk2 patch and package path list of UniXNU-sheng's \[firmware\].
- fuxi.dsc: FUXI\_VENDOR\_HW = 0 \(Mu drivers only; the previous stage keeps the panel scanning out\), framebuffer 1080x2400x32, DDR base 0x80000000, the UniXNU menu, UniXNUDxe, DarwinBoot, DiskIo, Partition and FAT; FuxiBootMemoryDxe publishes the payload volume the shim hands over.

### Procedure {#firmware-procedure}

- ./unixnu build firmware --uefi ../uefi-fuxi --target DEBUG \(CI: the image job of .github/workflows/build.yml\).

### Development findings {#firmware-findings}

- UniXNU provides the boot menu \(UniXNUPkg\) and the XNU loader \(DarwinBoot\) as UEFI modules; the board firmware that runs them on the phone is a Mu-Silicium platform, and upstream Mu-Silicium has no fuxi platform.
- Measured on hardware in matejkoo217/uefi-fuxi: with text offset 0 in the shim's ARM64 header the ABL loads the image and the firmware's DEBUG console prints on the panel; with the firmware address there the ABL answers Load Error.
- The firmware's FdtBlob \(sm8550-xiaomi-fuxi.dtb, model 8550 fuxi, msm-id 0x207, board-id 0x10008\) carries the root properties the ABL selects an appended DTB by; the DTB merged from OS3.0.309 keeps the base DTB's board-id 0 and is not used for the boot image.
- fuxiPkg Include/RAW.inc listed the vendor raw files SecParti.cfg, uefipil.cfg and QcomChargerCfg.cfg outside the FUXI\_VENDOR\_HW gate, so the first firmware build in CI \(run 41268231266 at 72300f2\) stopped at the missing Binaries/nuwa/RawFiles/SecParti.cfg; uefi-fuxi 87554bf9 gates them with their drivers.
- With FUXI\_VENDOR\_HW = 0 the volume holds UniXNU, UniXNUDxe, DarwinBoot, FuxiBootMemoryDxe, SimpleFbDxe, FAT, PartitionDxe and DiskIoDxe. FuxiGopLogDxe and FuxiDisplayDepexDxe are compiled but enter the volume only with USE\_CUSTOM\_DISPLAY\_DRIVER = 1.
- On the device \(2026-11-02, image 931ac958 of run 41273003819\): the ABL accepts the v0 image \(fastboot boot answers OKAY\), the DEBUG firmware log appears on the panel, the UniXNU entry starts DarwinBoot, and DarwinBoot exits boot services and paints its green band. The log ends with SecurityLock LockCapsuleInterface, the normal exit-boot-services message; the DARWINBOOT lines above it are covered by the bands.
- DarwinBoot's hand-off page \(photographed on 2026-11-02\): kernel va 0xFFFFFFF00427C000 at pa 0x8C007C000 \(the start of the 0x8C0000000 run, 2 MiB aligned, plus the kernel's offset in its 2 MiB block\), window 0x130000000, video 0xB8000000 1080x2400 with 4320-byte rows at 32 bpp, EL1, PARange 2 \(40-bit\).
- uefi-fuxi c5793bc2 narrows the high DRAM rows of fuxiPkg to RAM on both the 8 GB unit the map came from and this 12 GB unit: 0x880000000 + 0x39D00000 and 0x8C0000000 + 0x140000000. Nothing from 0x8B9D00000 to 0x8C0000000 is listed, not even the 28 MiB that is RAM on both, because it borders holes that move with the DDR size. The rows stay static: clipping them against the ABL's /memory node would take an FDT parser in the shared SiliciumPkg SEC path. The change reaches 46 of the 54 FVMAIN modules, because SerialPortLib \(FrameBufferSerialPortLib\) finds its region through MemoryMapHelperLib and so links the table: exactly those 46 differ, and all 5859 changed .text instructions differ in immediates only. Booted on the device \(run 41401828450, image m1-touch\): no change in behavior.
- The firmware of run 41378843724 \(the same code as 627fe52a\) hands over a kernel that reaches bsd\_init and draws its panic screen on the framebuffer DarwinBoot passes \(e901139\).

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- The high DRAM rows cover the two measured units \(8 GB and 12 GB\); another unit has to be compared with its /proc/iomem. Reservations after the hand-off are not checked.

### Next action {#firmware-next_action}

- Check the reservations after the hand-off \(see memory\).

### Evidence {#firmware-evidence}

- `source`: [Firmware fork with the fuxi platform](https://github.com/OddlyLabs/uefi-fuxi/tree/fuxi)
- `device`: [ABL Sending OKAY, Booting OKAY \(product fuxi, unlocked, slot a\); panel: DEBUG firmware log, then the DarwinBoot green band](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41273003819)
  Command: <code>fastboot boot boot.img</code>. Revision: `2bbd3993e97081db16d8ecc00c58c78f53200b8e`.
- `device`: [The HyperOS 4.0 ABL accepts the v0 image \(Sending OKAY 5.3 s, Booting OKAY\): firmware log, UniXNU menu, DarwinBoot hand-off; the log ends with SecurityLock LockCapsuleInterface as in the 2026-11-02 record](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-13-first-boot.md)
  Command: <code>fastboot boot of the run 43220330720 image (SHA-256 f4813a48cb7ca90dfb95e95c9b1894a67fbbea27302c4292bce67a80d9d9dacb), from running Android through adb reboot bootloader on the second unit (8 GiB, HyperOS 4.0.0.12.XMCCNXM, slot a)</code>. Revision: `ed31173e88e730e37e93aa8ec30f59f3602d7e76`.
- `host`: [DEBUG SILICIUM\_UEFI.fd built at 0x300000 bytes with the UniXNU menu, UniXNUDxe, DarwinBoot and FuxiBootMemoryDxe in the volume](https://github.com/OddlyLabs/uefi-fuxi/commit/87554bf90a6f5707ceeb3720b3dc507de914db94)
  Command: <code>./unixnu build firmware --uefi ../uefi-fuxi --target DEBUG (Ubuntu 26.04, clang 21.1.8, uefi-fuxi 87554bf90a6f5707ceeb3720b3dc507de914db94, UniXNU 6ae4c252937ae1920ab68eaded10fc78447e0194)</code>. Revision: `72300f2b07ccee230e07caa7b31f5af269b4f942`.
- `host`: [DEBUG firmware from uefi-fuxi 87554bf9 built on macOS 26 at 0x300000 bytes \(fd\_sha256 627fe52af360...\) and packed into the boot image](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41273003819)
  Command: <code>./unixnu build firmware --uefi ../uefi-fuxi --target DEBUG</code>. Revision: `2bbd3993e97081db16d8ecc00c58c78f53200b8e`.
- `device`: [Firmware log, UniXNU entry, DarwinBoot hand-off \(kernel pa 0x8C007C000, window 0x130000000, video 0xB8000000 1080x2400\); the kernel reaches bsd\_init and its panic screen draws on that framebuffer](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of the run 41378843724 image (SHA-256 e360c41aa4057d27)</code>. Revision: `e90113974b1186120e4eb4c3f77bfb8d909934bf`.
- `device`: [Firmware with the corrected map: DarwinBoot hands over, the kernel reaches its touch report; no reset](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image m1-touch (SHA-256 be38300f17d03ca1): uefi-fuxi c5793bc2, fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `740711055534bd48f056f25d7bbc2673b1f57044`.

## CPU and interrupts {#cpu}

`implemented`

### Hardware and dependencies {#cpu-inputs}

- CPU layout and GIC ranges of SM8550 v2 \(soc\_id 519\) from the stock device tree.

### Configuration {#cpu-configuration}

- The template ArmCpu and ArmDTPlatform selection.

### Procedure {#cpu-procedure}

- Boot to the XNU entry checkpoint and record the enabled CPUs.
- Boot with sheng-smp=1 armcpu-spi-ipi=1 armcpu-diagnostics=1 and fuxi-touch=4 fuxi-touch-panic=2, then read the two SMP rows of the touch report \(package/FuxiTouchProbe.cpp smpText\): per secondary core the ArmCpu step \(7 = running\), failure code and CPU\_ON result, the scheduler's processor count, and the timer interrupts and IPIs each core took.

### Development findings {#cpu-findings}

- On the device the boot CPU runs the XNU entry with the MMU off \(blue band\) and reaches the instruction before the MMU enable \(magenta band\). The image has no reset probe, so nothing marks later progress; no XNU console text and no panic screen appear, and the phone stays off USB. The stop therefore lies between the MMU enable and PE\_init\_printf in arm\_init, the first point that can draw \(xnu d8b80295 arm\_init order: Apple register setup, DT init, ml\_parse\_cpu\_topology, thread and CPU bootstrap, arm\_vm\_init, serial\_init, PE\_create\_console, PE\_init\_printf\).
- Entry-probe resets located the stop \(2026-11-02\): the kernel reaches the MMU enable, arm\_init, cpu\_data\_init, PE\_init\_platform and configure\_misc\_apple\_regs, and never returns from ml\_parse\_cpu\_topology. The ADT gives cpu0-2 cluster-type E and cpu3-7 P \(dts/fuxi.dts, copied from sheng\), so the parser builds two clusters, while BCM2837 keeps MAX\_CPU\_CLUSTERS 1 \(sm8550-common raises only MAX\_CPUS to 8\); the DEVELOPMENT kernel asserts cluster\_id &lt; MAX\_CPU\_CLUSTERS and panics before any console exists. UniXNU-sheng carries the fix as its board patch zzyf-sheng-amp.patch \(\_\_ARM\_AMP\_\_, MAX\_CPU\_CLUSTERS 2, Edge scheduler defaults without a performance controller\); fuxi now carries it unchanged.
- With the AMP patch \(65c4f4e\) the reset probes after ml\_parse\_cpu\_topology, thread\_bootstrap, cpu\_bootstrap, rtclock\_early\_init, kernel\_startup\_bootstrap, timer\_call\_init, cpu\_init, processor\_bootstrap, arm\_vm\_init, serial\_init, kernel\_startup\_initialize\_upto and PE\_create\_console all rebooted the phone. The probe after PE\_init\_printf, the next call, did not \(one run\), and the official image stayed on the bands with no kernel text and no panic screen. The cause was PE\_create\_console's access to the Raspberry Pi panic log address \(see memory\): with CONFIG\_XNU\_DT\_PANIC\_REGION and no other kernel change \(e901139\) the boot reaches bsd\_init. Why the probe after PE\_create\_console still reset is not explained; an asynchronous fault would fit.
- On e901139 the boot CPU runs arm\_init to machine\_startup and on to bsd\_init. Kernel threads, IOSleep, IOMalloc and IODeviceMemory mappings work: the touch probe uses them, and its panic frames are touchThread and Call\_continuation. Only the boot CPU runs: sheng-smp is not set, so ArmCpu does not start the other seven cores.
- With the PMGR bridge \(484a650\) the boot CPU keeps running past bsd\_init: image p1-pmgr ends in the root device wait, and in p3-poll the touch thread's sleeps and SPI transfers ran 3531 times before the tap.
- Two community fuxi kernels get past this point on the same SoC with the same dram-size and window size: mouse233 \(iPadOS 17.7.11, own firmware with a USB RAM receiver\) and Kerfand \(iOS 16.7.16, the same payload-in-image layout\). Both build the sheng kit; this board builds the template components ArmDTPlatform and ArmCpu.
- The payload's ADT \(image m1-touch\) has what CPU\_ON needs: eight cpu nodes with reg 0x000 to 0x700 \(MPIDR affinity\), cpu0 running and cpu1-7 waiting, three cortex-a510 in cluster E and two cortex-a715, two cortex-a710 and one cortex-x3 in cluster P; /psci has method smc. UniXNU-sheng boots the same SoC with sheng-smp=1 armcpu-spi-ipi=1. No screen showed ArmCpu's secondary-core variables until the SMP rows of the touch report, so an image with only the arguments changed shows whether the boot survives, not which cores run.
- Device \(680a818, images s2-smp and s3-selfipi\): with sheng-smp=1 armcpu-spi-ipi=1 all seven secondary cores start. CPU\_ON over smc returns 0 for each, each core enters initCPU with its own MPIDR, finds its redistributor and runs \(step 7\), the scheduler counts eight processors \(processor\_avail\_count 8\), and the probe's thread reported from core 3 and from core 4.
- Without armcpu-self-ipi=1 the kernel sends no IPI at all \(s2-smp: 0 sent, 0 taken\): xnu-10063 starts every core with SIGPdisabled in cpu\_signal, cpu\_signal\_internal skips a core while it is set, and only a handled IPI clears it. With armcpu-self-ipi=1 each core sends itself one IPI from initCPU, the self-IPI XNU expects from PE\_cpu\_machine\_init \(comment in osfmk/kern/machine.c\), and IPIs go through \(s3-selfipi: 85 sent, every core took its own, cores 3 and 4 took 28 and 51\). Cores 1 and 2 \(cluster E\) took no timer interrupt in either boot, and core 6 none in s3-selfipi.
- SGIs do not arrive on fuxi \(2026-11-03, image h3-sgi\): without armcpu-spi-ipi=1 the eight self-IPIs went out through ICC\_SGI1R\_EL1 and none was taken \(ipi8/0\), as UniXNU-sheng records for sheng, so armcpu-spi-ipi=1 is required.
- One boot of six with sheng-smp=1 \(image h2-edge, by the order of the photographs\) started no secondary core: CPU\_ON returned 0 for all seven, none entered initCPU, and the scheduler ran on core 0 alone. armcpu-edge=1 is read only after processor\_start returns, so it cannot hold a core before initCPU; the cause is unknown.
- Two more SMP boots \(11db5c0, h4-hid and h5-edge\) started all seven cores, so they failed to start once in nine boots. armcpu-edge=1 did not put work on cores 1 and 2 in a probe boot; with user space running \(r3-ramblock\) core 1 took timer interrupts and IPIs reached every core.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- Hardware inputs are not recorded in dts/fuxi.dts beyond the SoC DTSI.
- Cores 1 and 2 have not been seen taking a timer interrupt. The SMP boots end in the probe's panic within about a minute, so longer SMP runs are not tested. In one boot of nine no secondary core reached initCPU after a successful CPU\_ON.

### Next action {#cpu-next_action}

- Record whether the secondary cores fail to start again; armcpu-edge=1 \(h5-edge\) changed nothing for cores 1 and 2. Find out whether cores 1 and 2 ever run work \(board.toml passes sheng-smp=1 armcpu-spi-ipi=1 armcpu-self-ipi=1 since the HID change\); armcpu-edge=1 makes ArmCpu call ml\_cpu\_init\_completed, so the Edge scheduler sets up its cluster matrix.

### Evidence {#cpu-evidence}

- `device`: [Blue band \(XNU entry, MMU off\) and magenta band \(before the MMU enable\) appear; nothing after them](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41273003819)
  Command: <code>fastboot boot boot.img</code>. Revision: `2bbd3993e97081db16d8ecc00c58c78f53200b8e`.
- `device`: [Reset 6 s after the MMU enable and after arm\_set\_kernel\_tbi, cpu\_data\_init, PE\_init\_platform and configure\_misc\_apple\_regs in arm\_init \(the phone rebooted to the system each time\); no reset after ml\_parse\_cpu\_topology, processor\_bootstrap, set\_mmu\_ttb or arm\_vm\_init](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41363175206)
  Command: <code>fastboot boot of entry-probe reset images (local payloads from the run 41363175206 kernel, firmware 627fe52a)</code>. Revision: `12f9f38d63e4642d335583e159603cfcea2c3744`.
- `device`: [Reset after ml\_parse\_cpu\_topology through PE\_create\_console \(12 images\); no reset after PE\_init\_printf \(one run\); official image: panel photograph shows the three bands and the end of the firmware log, no kernel text, no panic screen, no USB device for 5 min](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41372182658)
  Command: <code>fastboot boot of entry-probe reset images and of the official image (run 41372182658, AMP patch)</code>. Revision: `65c4f4e4c59f08e81b6790fe75d4c3eaaf04e794`.
- `device`: [The boot CPU reaches bsd\_init; the touch probe's kernel thread runs and panics with its report \(frames touchThread, Call\_continuation\)](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of the run 41378843724 image (SHA-256 e360c41aa4057d27)</code>. Revision: `e90113974b1186120e4eb4c3f77bfb8d909934bf`.
- `device`: [The boot survives with the secondary cores started: touch report as before \(rows 1 to 3 and frames as in m1-touch\), no reset in 240 s; free pages 383 below m1-touch](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image s1-smp (SHA-256 281e450dddc9dea5): sheng-smp=1 armcpu-spi-ipi=1 armcpu-diagnostics=1 fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `740711055534bd48f056f25d7bbc2673b1f57044`.
- `device`: [SMP run7 c1 b0 cpu3 av8 st7777777 f0000000 psci0,0,0,0,0,0,0 ipi0/0; timer interrupts per core 76/0/0/677/679/226/200/228, no IPI on any core](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image s2-smp (SHA-256 6ca28d294bb2b318): sheng-smp=1 armcpu-spi-ipi=1 armcpu-diagnostics=1 fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `680a818ff5efbd920d03dbedd87963d5c6116fbc`.
- `device`: [SMP run7 c1 b0 cpu4 av8 st7777777 f0000000 psci0,0,0,0,0,0,0 ipi85/84; timer interrupts per core 76/0/0/2006/6/5/0/2, IPIs per core 1/1/1/28/51/1/1/1](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image s3-selfipi (SHA-256 ff832779a415c262): sheng-smp=1 armcpu-spi-ipi=1 armcpu-self-ipi=1 fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `680a818ff5efbd920d03dbedd87963d5c6116fbc`.
- `device`: [SMP run0 av1 st4444444 psci0,0,0,0,0,0,0 ipi1/1: CPU\_ON succeeded for all seven cores and none entered initCPU](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image h2-edge (SHA-256 65d0dbc3039bec62): sheng-smp=1 armcpu-spi-ipi=1 armcpu-self-ipi=1 fuxi-touch=4 fuxi-touch-hid=1 fuxi-touch-panic=2 armcpu-edge=1</code>. Revision: `22579b483fd9f982aef8883f14932208a7953700`.
- `device`: [SMP run7 av8 st7777777 ipi8/0, IPIs per core all 0: the self-IPIs sent as SGIs never arrived](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image h3-sgi (SHA-256 b7064ed8aff71697): sheng-smp=1 armcpu-self-ipi=1 fuxi-touch=4 fuxi-touch-hid=1 fuxi-touch-panic=2</code>. Revision: `22579b483fd9f982aef8883f14932208a7953700`.
- `device`: [SMP run7 av8 st7777777; timer interrupts per core 73/0/0/2031/11/12/4/2: cores 1 and 2 idle; HID rep40/0](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image h5-edge (SHA-256 c2a3653351ae6384): fuxi-touch=4 fuxi-touch-hid=1 sheng-touch-hid=1 fuxi-touch-panic=2 armcpu-edge=1</code>. Revision: `11db5c00e84246681b9c9c06582d4eb31fb6ae26`.
- `device`: [SMP run7 c1 b0 cpu5 av8 st7777777 f0000000 psci0,0,0,0,0,0,0 ipi5453/5458; timer interrupts per core 10/2/2/53265/25908/1074/2881/23 and IPIs per core 32/6/1/527/3820/1046/21/6: all seven secondary cores running with timer interrupts and IPIs on every core, including cores 1 and 2, without armcpu-diagnostics or armcpu-edge](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-13-first-boot.md)
  Command: <code>fastboot boot of the run 43220330720 image (SHA-256 f4813a48...) with the board.toml arguments, on the second unit (8 GiB, HyperOS 4.0.0.12)</code>. Revision: `ed31173e88e730e37e93aa8ec30f59f3602d7e76`.

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- DRAM and reserved-memory nodes of the stock device tree; the apps SMMU at 0x15000000.

### Configuration {#memory-configuration}

- dts/fuxi.dts includes sm8550.dtsi and sets model and compatible; package/SmmuBypass.h is the UniXNU-sheng pass-through stream helper the touch probe uses for stream 0xa3.

### Procedure {#memory-procedure}

- Fill the memory map from the stock device tree and the firmware's memory map.

### Development findings {#memory-findings}

- fuxi and sheng share the touch engine's SMMU stream \(0xa3\).
- The kernel at 65c4f4e had no CONFIG\_XNU\_DT\_PANIC\_REGION, so PE\_create\_console \(check\_for\_panic\_log, xnu d8b80295 pexpert/arm/pe\_init.c\) mapped BCM2837's PLATFORM\_PANIC\_LOG\_PADDR 0x3C0FC000 write-combined, read a word there and called bzero for 16 KiB, before initialize\_screen \(disassembly of the CI kernel\). No RAM range in /proc/iomem and no node of the live device tree covers that address; the nearest nodes are the NSP interconnect at 0x320C0000 and the CDSP at 0x32300000. Three boots ran this code on 2026-11-02 \(probes a2-console and b11-createcons, and the official image\); after each of them the phone booted Android normally \(checked after the third: boot completed, /data mounted\). With CONFIG\_XNU\_DT\_PANIC\_REGION, the only kernel change, the boot reaches bsd\_init \(e901139\), so this access stopped the earlier boots. Whether it faults, hangs or is ignored was not measured.
- At the touch probe's panic the kernel manages 0x127068 pages \(4.61 GiB\) with 0x125ccd free \(vm\_page\_pages, vm\_page\_free\_count\): the 4.75 GiB window minus the kernel image and boot data.
- This unit has 12 GB and its /memory node differs from the firmware map \(from an 8 GB unit\): in the map 0x8B9D00000 + 2 MiB and 0x8BBD00000 up to 0x8BD300000 are conventional memory, but on this phone they are not RAM. UniXNU-sheng records a synchronous external abort from touching such a range at 0x8BB300000, so these holes differ per unit. uefi-fuxi c5793bc2 removes them from the map \(see firmware\). The window DarwinBoot takes \(0x8C007C000 + 0x130000000\) is inside the /memory node of this phone. Live data: /proc/iomem and /sys/firmware/fdt read with root on OS4.0.0.32.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- The DTS memory map is the SoC default.

### Next action {#memory-next_action}

- Account for the hand-off regions XNU maps against the firmware's reservations.

### Evidence {#memory-evidence}

- `device`: [With CONFIG\_XNU\_DT\_PANIC\_REGION the kernel passes PE\_create\_console and reaches bsd\_init; vm\_page\_pages 0x127068 and vm\_page\_free\_count 0x125ccd at the panic](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of the run 41378843724 image (SHA-256 e360c41aa4057d27)</code>. Revision: `e90113974b1186120e4eb4c3f77bfb8d909934bf`.
- `device`: [Kernel on the corrected map: vm\_page\_pages 0x12705b and vm\_page\_free\_count 0x125c40, the same as the third t4b-touch boot \(old map, same arguments\); no reset](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image m1-touch (SHA-256 be38300f17d03ca1): uefi-fuxi c5793bc2, fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `740711055534bd48f056f25d7bbc2673b1f57044`.

## Storage and root {#storage}

`implemented`

Components: `ShengUfs`, `VirtioMmioBlock`, `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- UFS host of SM8550; the GPT of LUN 0 \(userdata\) on the device.

### Configuration {#storage-configuration}

- CONFIG\_XNU\_NATIVE\_UFS=y \(the board's own change of 2026-11-14\): ShengUfs's NativeUfs at 99d8bcd, built by its component recipe \(build-arm-driver.py ShengUfs\), with its catalog dependencies VirtioMmioBlock and VerifiedRoot resolving automatically. NativeUfs is default-off at run time: no MMIO is touched unless a native-ufs-probe or native-ufs-root boot argument asks for it. The first image runs native-ufs-probe=9, the read-only GPT survey.
- The VerifiedRoot symbols NativeUfs references at link time \(verified\_root\_policies, verified\_root\_policy\_count, verified\_root\_key, vr\_xnu\_crypto, and the weak vr\_open/vr\_open\_header/vr\_verify\_block\) come from the device override of scripts/build-arm-driver.py: for the ShengUfs component it writes a verified-policy.cpp into build/sheng-ufs and archives it next to NativeUfs.o, with an empty policy row, a zero count, an all-zero key and refusing entry points. configureVerification returns on the zero count before it reads the key, so root verification is disabled rather than approximated, and the probes never reach that path. The definitions need extern declarations \(a namespace-scope const has internal linkage in C++, which left \_verified\_root\_key and \_vr\_xnu\_crypto undefined at link in run 43553985265\) and the used attribute \(the key and crypto table are not referenced inside their own translation unit\).
- CONFIG\_XNU\_NATIVE\_RAM\_BLOCK=y: UniXNU RamBlock's NativeRamBlock \(package/NativeRamBlock.cpp and its headers, unchanged copies of RamBlock 4be2d7e\) built by scripts/build-fuxi-ram-block.py with the IOBlockStorageDevice addresses of scripts/fuxi\_storage\_abi.py; the native personality starts it, and it publishes a RAM disk from the loader as a block device. package/FuxiRamBlockStore.cpp answers its persistent-store hooks with no store.
- package/FuxiRamBlockStore.cpp: with the storage driver linked, NativeUfs defines the persistent-store hooks \(native\_ufs\_store\_\*\) strongly, so the no-op definitions this file carried for the storage-less build are weak; the strong definitions win and the same object serves a future build without the driver.

### Procedure {#storage-procedure}

- Select a UFS component after the firmware boots.

### Development findings {#storage-findings}

- sys/namei.h declares namei and nameidone without C linkage, so compiling FuxiRootCheck.cpp as C++ produced the mangled names namei\(nameidata\*\) and nameidone\(nameidata\*\); the linker reported them as undefined and pointed at \_namei in vfs\_lookup.o. Redeclaring them as C functions collided with the header, so the two entry points are now named through an asm label: fuxi\_namei is declared with asm\(\_namei\) and fuxi\_nameidone with asm\(\_nameidone\), which pins the emitted symbol whatever the header said.
- namei and nameidone are already declared with C linkage in sys/namei.h, so the second attempt to declare them in FuxiRootCheck.cpp failed with a language-linkage conflict and an ambiguous call; only rootvnode is declared locally now.
- FuxiRootCheck.cpp calls namei and nameidone, which are C symbols in XNU; the recipe compiles it as C++, so without extern C declarations the linker saw C++ mangled namei\(nameidata\*\) and nameidone\(nameidata\*\) instead of the kernels \_namei and \_nameidone. The extern block now declares all three with C linkage.
- package/FuxiRootCheck.cpp needed an explicit extern for rootvnode: the headers it includes under the XNU recipe do not export that symbol, and the first build failed with use of undeclared identifier rootvnode. The extern is inside extern C so it matches the definition in bsd\_init.
- Root mode reached launchd on 2026-11-14: the panic screen shows initproc failed to start with Library not loaded /usr/lib/libSystem.B.dylib and no dyld cache, so the root volume mounts and the loader runs; what is missing is the dyld shared cache, which on iPadOS 17 lives in the SystemOS cryptex that has not been mounted. package/FuxiRootCheck.cpp reports which of the deciding paths exist after root is mounted, so the next mount decision comes from observation.
- scripts/build-fuxi-root-auth.py replaces the ROOTAUTH panic with a report line. Its first version looked for the ioctl and the panic as one block and gave up in CI with 'the ROOTAUTH block is not where it was'; matching the panic line by its own leading indentation, and requiring the ioctl within the preceding four thousand characters, is both narrower and independent of how the surrounding lines are laid out.
- Root mode reached bsd\_init on 2026-11-14 and mounted the OS window: the panic screen shows rootvp not authenticated after mounting @bsd\_init.c:1107, which is the line after vfs\_mountroot\(\) and VFS\_ROOT\(\) succeeded. So NativeUfs publishes the window, the kernel resolves it and mounts it; what fails is APFS answering FSIOC\_KERNEL\_ROOTAUTH, because the volume is sealed by the owner VerifiedRoot policy rather than by Apple Image4. This is the first boot in the port that reached root publication at all.
- patches/xnu/fuxi-owner-root-auth.patch keeps the boot going when FSIOC\_KERNEL\_ROOTAUTH fails: it replaces the panic with a message. The gate it removes only asks whether APFS recognises an Apple seal; it does not decide whether the data was checked, because NativeUfs authenticates every 4 KiB block against the owner policy before it publishes the window, so a read of anything the owner did not sign still fails. bsd\_rooted\_ramdisk\(\) was the other candidate, since it only compares the first three characters of the rd argument, but rd also feeds the root-device match in IOKitBSDInit.cpp: mdevlookup needs the argument to be exactly three characters, while IOBSDNameMatching would then wait for an md0-ramblock device that does not exist, so skipping the gate through rd would have broken the mount instead of only the check.
- The driver now runs in root mode: native-ufs-root=1 replaces native-ufs-probe=11, the RAM-disk root argument is gone, and root\_match\_volume\_uuid names the OS window \(04769D26-2CA0-4825-B443-E2E5F88300F2\), so the volume the driver publishes is the one the kernel asks for. The image on the unixnu partition now carries the two hash tables as manifest version 2 data objects \(OS.vroot 47481120 bytes at 0x22f400000, SystemOS.vroot 25804800 bytes at 0x232200000, both block\_size 4096 flags 3\), which is what readPolicyTable looks for by name. This is the first configuration that reaches configureVerification with header-only policies in the kernel; every earlier run only proved the window reads.
- scripts/build-fuxi-root-policy.py works on the UniXNU build tree, not on the device repository it lives in: kits/VerifiedRoot/tools/manifest.py, scripts/build-verified-root-probe.py and build/ all belong to the tree the driver assembles at out/&lt;device&gt;/&lt;profile&gt;/&lt;config&gt;/tree. Run straight from the device repository the script resolved its root to the repository and failed with FileNotFoundError on kits/VerifiedRoot/tools/manifest.py, so it now takes --tree or the UNIXNU\_TREE variable, and the image workflow assembles the tree with unixnu tree \(which needs no kernel build\) before signing.
- The policies the kernel links are header-only. A full envelope carries one SHA-256 per 4 KiB block inline \(73,285,920 bytes for the two windows, incompressible\), which took boot.img to 203.6 MiB and the ABL refused it, because fastboot boot will not accept an image larger than the 192 MiB boot\_a partition. scripts/build-fuxi-root-policy.py therefore writes manifest.bin as the 544-byte envelope and the table as the root-image data object window.vroot; NativeUfs notices manifestBytes equals VR\_HEADER\_BYTES plus VR\_SIGNATURE\_BYTES, reads the block count from header offset 32 and loads the table from the object named after the manifest window, so the image grows by the bytes the kernel no longer carries. The two halves must come from one signing run or the key, the volume UUID and the table disagree.
- A refused fastboot boot left slot a marked unbootable \(slot-unbootable:a:yes\), so every reboot returned to the bootloader. fastboot set\_active a clears it without touching the partitions, and the system then booted with /data unchanged.
- Other fuxi ports report the UFS controller hand-off from the firmware as usable; not reproduced here.
- RAM root paths \(2026-11-03\): handed over as md0 \(rd=md0\), a RAM disk is a BSD device without IOMedia, so nothing loads APFS, and mockfs, which the OS fragment enables and which accepts any device, is asked before any kext filesystem \(devfs, nullfs, bindfs, mockfs and routefs come first in xnu-10063's list\). Through NativeRamBlock the disk is an IOMedia: APFS attaches, publishes its volumes, and the root can be chosen by volume UUID \(payload.adt.root\_match\_volume\_uuid\), as sheng roots on UFS. APFS, IOStorageFamily and the HID kexts are prelinked in the fuxi kernel.
- UniXNU binds NativeRamBlock through build/storage-abi/interface-audit.json, which needs a research candidate kernel and a gdb observation that CI does not have. IOBlockStorageDevice sits at the addresses UniXNU's marble-milacy port records: vtable 0xfffffff005cb44c0 \(address point +16, 190 slots, 14 pure\), metaclass 0xfffffff006add1d0, constructor 0xfffffff00496ed98, D2 0xfffffff00496edb8, with D1 and D0 brk traps; the prelinker bound the family to this kernel's IOService constructor and destructor.
- Device \(22579b4, image r2-ramblock\): the restore ramdisk mounts as root through NativeRamBlock. DarwinBoot hands over the packed disk, APFS attaches to the whole disk, IOFindBSDRoot finds the volume by UUID and vfs\_mountroot mounts it; the managed pages drop by the disk's 129.6 MiB. bsd\_init then panics with rootvp not authenticated after mounting: a non-macOS boot requires a sealed root unless bsd\_rooted\_ramdisk\(\), which tests the rd boot argument for the prefix md0. rd=md0-ramblock marks the RAM-disk root and leaves IOFindBSDRoot on the UUID match \(its md path needs exactly three characters\).
- User space from the restore ramdisk \(11db5c0, image r3-ramblock\): with rd=md0-ramblock bsd\_init skips the sealed-root check, and launchd \(pid 1\), restored\_external \(pid 3\) and mount\_tmpfs \(pid 4\) run from the ramdisk's APFS volume on /dev/disk1s1, trusted by the restore trust cache. The full OS \(OS and SystemOS images, about 7.9 GiB\) does not fit a fastboot payload; it needs another delivery, a USB receiver in the firmware \(as mouse233's port has\) or a UFS driver.
- Root image layout \(2026-11-21, run 44886794079\): the OS window is a GPT disk, not an APFS container. Sector 1 is EFI PART with 128 entries of 128 bytes and one partition of type 7C3457EF-0000-11AA-AA11-00306543ECAC at LBA 34..11870241, so the volume that becomes the root is reached through a partition map and nx\_magic at the window start is 0.
- The dyld shared cache is in the SystemOS window, not the OS window \(2026-11-21\): scanning both windows finds 0 occurrences of dyld\_shared\_cache and no dyld\_v1 mapping header in OS, and 253 occurrences in SystemOS including dyld\_shared\_cache\_arm64.01 through .52, dyld\_shared\_cache\_arm64.32.dylddata, dyld\_shared\_cache\_arm64.34.dyldlinkedit and dyld\_shared\_cache\_arm64.symbols; libSystem.B.dylib appears 4 times in OS and 3345 times in SystemOS. The fix is to mount the second volume, not to change the loader path.
- Apple mounts a cryptex by file descriptor, not by path \(2026-11-21\): secure\_boot\_cryptex\_args in bsd/sys/\_types/\_graftdmg\_un.h carries sbc\_authentic\_manifest\_fd, sbc\_user\_manifest\_fd and sbc\_payload\_fd, and CRYPTEX1\_AUTH\_ENV\_GENERIC and CRYPTEX\_AUTH\_PDI\_NONCE appear in the open-source tree only as declarations in bsd/sys/mount.h. No open function mounts a cryptex from a device path, so a kernel-side mount has to call kernel\_mount or mount\_common in bsd/vfs/vfs\_syscalls.c directly, and the second window has to be a block device the APFS component accepts.
- The root-check report scrolls off the panel on a verbose boot \(2026-11-21\): the probe runs in bsd\_init after set\_rootvnode and the boot then reaches initproc failed to start, which is later, so the FuxiRoot lines are in the serial log by the time the panel stops. fuxi-root-check=2 panics with the summary so the text stays visible, and the probe also prints the mounted volume name, its filesystem type and rootdevice.
- bsd/vfs/vfs\_mount\_at\_path refuses every filesystem except lifs and nfs, so it is not the entry point a second mount can use; kernel\_mount is the private in-kernel spi that the mount and fmount syscalls both route through, and it takes a path plus KERNEL\_MOUNT\_NOAUTH for the no-authentication case.
- struct mount and struct vnode are opaque to a kext, so a probe cannot read mnt\_stat or v\_mount \(2026-11-21\): the kernel link failed with member access into incomplete type at both lines. The mount is described instead through vnode\_mount\(\) and vfs\_get\_statfs64\(\), both declared in bsd/sys/mount.h and exported in config/Private.exports; statfs64 carries f\_mntfromname, f\_fstypename and f\_mntonname, so no private header is needed and no member is named.
- The root-check call site has to be after set\_rootvnode, not next to the display probe \(2026-11-21\): bsd\_init calls vfs\_mountroot at line 891 and set\_rootvnode at 924, while the display probe block is at 697, so a probe placed there sees rootvnode still NULL, logs one line into the verbose log and returns. The archive step now matches the anchor statement init\_rootvnode = NULLVP; \(exactly once in the upstream file\) and inserts the call after it and before the ROOTAUTH gate, and a missing rootvnode at the call site panics under fuxi-root-check=2 so a wrong placement is loud instead of looking like a probe that never ran.
- The root-check report reached the panel for the first time on 2026-11-21 \(run 44893349861, 5b95bfa\): "fuxi-root-check: 5/10 paths present, root device disk5s1". disk5s1 confirms the offline reading of the shipped image from the device side, because the OS window is a GPT disk and the volume that gets mounted is its first partition, not the window itself. Five of the ten probe paths resolve and five do not. The per-path lines are written to the serial log only, so a report whose detail matters has to put the detail in the panic line: the ten answers now travel as a bit vector, bit 9 for the first probe path.
- The SystemOS window is meant to be published before the OS window \(2026-11-21\): ShengUfs ufsBuildRootPlan orders SystemOS first and OS last because the volume lookup that follows the root mount resolves SystemOS by UUID, and NativeUfsBlock::configureVerification refuses to publish a window unless one signed policy has an image size equal to that window. So a missing dyld cache has two possible causes that look identical from userspace, an unpublished SystemOS window or a published one nothing mounted, and native-ufs-probe=12 separates them by listing every IOMedia with its BSD name, Content, Size and UUID.
- Apple grafts a cryptex by file descriptor and refuses a cross-volume graft \(2026-11-21\): kernel graftdmg needs the com.apple.private.vfs.graftdmg entitlement, takes sbc\_authentic\_manifest\_fd and sbc\_payload\_fd, and graft\_secureboot\_cryptex returns EXDEV when cryptex\_vp-&gt;v\_mount differs from mounton\_vp-&gt;v\_mount; the real verification is VNOP\_IOCTL\(cryptex\_vp, FSIOC\_GRAFT\_FS\) into APFS. A boot of an owner-sealed root that has no entitlement cannot call that path, and a design that keeps SystemOS as a separate window also fails the same-volume test, so mounting the SystemOS container as a volume of its own is the route that does not depend on either.
- The Data volume is the missing half, not a second mount of the SystemOS window \(2026-11-21\): Kerfand/UniXNU-Fuxi-Arm64e-iOS17 boots the same iPadOS 21H461 image on the same board to the home screen with root\_match\_volume\_uuid 04769D26 unchanged, and its board.toml differs from this one by persistent\_data = true, ipad\_identity = true, -apfs\_shared\_datavolume, offline-apfs-load=1 and sheng-data-persist=2. UniXNU documents -apfs\_shared\_datavolume as the APFS shared Data volume, and on iPadOS the System and Data volumes share one container, so the dyld cache arrives with the Data volume. Mounting the SystemOS window separately is therefore not what the working port does, and the probe result \(Cryptexes present, Cryptexes/OS absent\) is consistent with that: what is missing is the Data half of the container, not a graft of the cryptex window.
- The reference port records why a small payload window stalls after launchd: its board.toml notes that a 320 MiB low window did boot into launchd but left about 32 MiB free, after which jetsam kept killing SpringBoard and powerd, which is why it now asks for 0x130000000 bytes. The same note says the platform seed is not stored in any repository, which matches this repository keeping unique\_chip\_id = required.
- The OS window is one APFS container with one volume \(2026-11-21\): NXSB sits at window + 0x4400 with block\_size 4096 and block\_count 1483776 \(the whole 5.66 GiB window\), and a scan of that container finds a single volume superblock, name Update21H461.J120J121J207J208OS, uuid 04769D26-2CA0-4825-B443-E2E5F88300F2, role 1. The uuid equals root\_match\_volume\_uuid byte for byte, and the absence of a second volume is why the window carries no dyld cache.
- The Data volume is a payload input, not a mount \(2026-11-21\): docs/zh/concepts/userdata.md states the writable Data volume is independent of the userdata image and comes from the Data ramdisk seed in the payload. The step this port has never taken is ./unixnu build payload --data-ramdisk data.img, with the seed grown by scripts/seed-data-grow.py --gib N, which needs hdiutil and diskutil and therefore a macOS host; the seed is a .cdr raw APFS container that no repository here carries.
- Two reference-port keys cannot be copied as they stand \(2026-11-21\): ipad\_identity is only consumed by the older payload.py shell path calling make-adt.py --ipad-identity, while this board is schema\_version 2 and its ADT comes from devicetree.py, which never reads the key; and persistent\_data is only read when a Data seed is present, so it is inert without --data-ramdisk. devicetree.py writes ephemeral-storage = 1 into /chosen whenever a seed is present and persistent\_data is not set, which is the switch that makes the store throwaway.
- The Data seed can be produced on the build host instead of requiring a Mac with an existing seed \(2026-11-21\): scripts/make-data-seed.py formats a fresh APFS container and reads its bytes back. On macOS it uses hdiutil create -fs APFS plus a dd of /dev/r&lt;disk&gt;; converting to UDRO and cutting the file does not work because a UDRO file is a UDIF wrapper with a trailer, not the container. mkapfs is the Linux option but includes &lt;linux/fs.h&gt;.
- The Data size for the 32 GiB unixnu window is 5 GiB, not the reference port 48 GiB \(2026-11-21\): the window holds the 8.81 GiB root image, the store header and bitmap, a 1024-block guard and the 1 GiB log reserve, which leaves 6.19 GiB, and the kernel refuses a seed whose store window does not fit the real partition. The reference port can ask for 48 GiB because it keeps the whole stock userdata partition.

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory.

### Current limits {#storage-limits}

- Probe mode only: the driver adopts the controller and reads the GPT, the root manifest and both windows, then panics with its report. Nothing is published and no root volume mounts.
- Root publication needs the owner-signed VerifiedRoot policy of each window: configureVerification refuses a zero policy count, so the empty stub this board used until now cannot publish. scripts/build-fuxi-root-policy.py signs the windows, but the archive is not linked and verified on the device yet.
- The partition name and the window layout are the board's own; Android still boots from its own userdata, so any mistake here only affects the unixnu partition.

### Next action {#storage-next_action}

- Build the unixnu root image: board.toml \[userdata\] names the partition and its IPSW windows, and .github/workflows/userdata-image.yml runs the dry run first \(window sizes against the 32 GiB capacity\) before building and encrypting it.
- Replace the bring-up platform seed with this unit's own value, and decide where the signed policy bundle comes from \(the aston and yigezhong011-ops ports each build one\); root publication stays gated until then.

### Evidence {#storage-evidence}

- `device`: [FAILED \(remote: Failed to load/authenticate boot image: Load Error\): the ABL refuses any boot image larger than the 192 MiB boot\_a partition even for fastboot boot, and the refusal left slot-unbootable:a:yes so every reboot returned to the bootloader; fastboot set\_active a cleared it and the system booted with /data unchanged](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-14-header-only-policy.md)
  Command: <code>fastboot boot of the run 43574268395 image (213508096 bytes) against the flashed root image</code>. Revision: `f36001de1b8d93b25c32a36467f27b5361736084`.
- `host`: [userdata-root.img 9457106944 bytes; OS.vroot 47481120 bytes at 0x22f400000 \(1483785 blocks\) and SystemOS.vroot 25804800 bytes at 0x232200000 \(806400 blocks\) recorded as manifest version 2 data objects, which is the shape NativeUfs reads for a header-only policy](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-14-ufs-root-windows.md)
  Command: <code>run 43579306488 of the userdata image workflow: unixnu tree, then build-fuxi-root-policy.py --tree ... --no-archive, then build userdata with the two .vroot objects</code>. Revision: `63adc123c7969510e2ca7679b4bfc6689cd9854b`.
- `host`: [IOStorageFamily contract: instructions, IOService bindings, metaclass and 190-slot vtable as pinned](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/ci/check-ram-block-bindings.py)
  Command: <code>python3 ci/check-ram-block-bindings.py &lt;prelinked kernel of run 41439604891&gt; --contract-only</code>. Revision: `99ddb33136e2183ec2604e3ca5013ca685987d5c`.
- `device`: [rootvp not authenticated after mounting: the restore ramdisk volume was found by UUID and mounted as root, then refused as not sealed](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image r2-ramblock (SHA-256 25026daa23badab2): sheng-smp=1 armcpu-spi-ipi=1 armcpu-self-ipi=1 fuxi-touch=4 fuxi-touch-hid=1 fuxi-touch-panic=2, packed restore ramdisk, restore trust cache, root_match_volume_uuid 9071148B-B025-402D-AD7A-48464D8B5FFF</code>. Revision: `22579b483fd9f982aef8883f14932208a7953700`.
- `device`: [SYS root apfs /dev/disk1s1 1:launchd 3:restored\_externa 4:mount\_tmpfs n3: the restore ramdisk's user space runs](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image r3-ramblock (SHA-256 cd5a110268c79ce7): fuxi-touch=4 fuxi-touch-panic=2 rd=md0-ramblock, packed restore ramdisk, restore trust cache, root_match_volume_uuid 9071148B-B025-402D-AD7A-48464D8B5FFF</code>. Revision: `11db5c00e84246681b9c9c06582d4eb31fb6ae26`.
- `device`: [SYS root apfs /dev/disk1s1 1:launchd 3:restored\_externa 4:mount\_tmpfs n3: the restore ramdisk's user space runs on this unit too, in the same boot as the SMP and HID reports](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-13-first-boot.md)
  Command: <code>fastboot boot of the run 43220330720 image (SHA-256 f4813a48...) on the second unit (8 GiB, HyperOS 4.0.0.12): same image layout as r3-ramblock (payload in the boot image, rd=md0-ramblock)</code>. Revision: `ed31173e88e730e37e93aa8ec30f59f3602d7e76`.
- `device`: [userdata LBA 3110976..53461759 \(192.073 GiB, F2FS 58739639 -&gt; 50350519 blocks\), unixnu LBA 53461760..61850367 \(32.000 GiB, GPT index 33, sda33, unformatted\); verify PASS; HyperOS boots with sys.boot\_completed=1 and the files readable; the first apply stopped safely at the /sdcard mount of the decrypted dm-8 mapping with the GPT still original](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-14-dual-system-partition.md)
  Command: <code>TWRP 3.7.1_12-Xiaomi13_v9.0_A15 adb root, scripts/dual_sys/partition.py plan+apply --size-gib 32 with the GPT entry-growth patch and an aarch64 static f2fs-shrink built in CI</code>. Revision: `4a37ca44a94a9e5b6ea6c784fc2bfa0cc36076c1`.
- `device`: [NATIVE\_UFS root check: userdata first=32fc300 last=3afc2ff \(the unixnu bounds, not userdata 2f7840..32fc2ff\), block0 magic 00000000 extmagic=0000 ext4magic=0000, manifest status=1 windows=0: the driver matches and reads the new partition read-only, with nothing flashed in it yet](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-14-ufs-unixnu-root-check.md)
  Command: <code>fastboot boot of the run 43558937264 image (SHA-256 251959f4f326e1f25d9a503fca2ef18418ae1a135b560a7708923a4fd42959fd): native-ufs-probe=10 with ShengUfs built against the unixnu GPT name</code>. Revision: `b152354a76172e5961a7527c0f890ab5d9734913`.
- `device`: [NATIVE\_UFS root windows: manifest status=0 windows=2, w0 OS off=100000 size=16a408600 gpt=EFI/PART read=1, w1 SystemOS off=16a600000 size=c4e00000 read=1, and the window SHA-256 prefixes match the image report \(e5634d04..., b4908cde...\): partition, manifest, window placement and transport reads all agree with Apple's original images](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-14-ufs-root-windows.md)
  Command: <code>fastboot boot of the run 43567192243 image with native-ufs-probe=11 against the flashed userdata-root.img (8.74 GiB, sha256 fd43ee70...) in the unixnu partition</code>. Revision: `e445536cd0034105b654ba19a7a05d0766e424dd`.
- `device`: [NATIVE\_UFS gpt LUN0 hdr crc=9d75afb8 ents crc=2180240d cnt=32 cur=1 backup=3afc3ff usable=6..3afc3fa: the controller was adopted without a reset, LUN 0 reports 4096-byte blocks and the full stock GPT was read; super b7840-2f783f and userdata 2f7840-3afc3fa match kkkpc's 12+256 values exactly on this 8+256 unit](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-14-ufs-gpt.md)
  Command: <code>fastboot boot of the run 43555808433 image (SHA-256 d4b145c54edeaf03be62d512042adc5b6ee53ee2ec47fd28c3437e5455cf3ab14): board.toml kernel_args with native-ufs-probe=9, ShengUfs 99d8bcd, empty-policy VerifiedRoot stub, on the second unit (8 GiB, HyperOS 4.0.0.12)</code>. Revision: `c02e43220d8753c8da0a7988f40e71ee07839629`.
- `host`: [the OS window is a GPT disk \(EFI PART, 128 entries of 128 bytes, one APFS partition 7C3457EF at LBA 34..11870241\) with 0 dyld\_shared\_cache strings and no dyld\_v1 header; the SystemOS window is a bare APFS container \(NXSB, 806400 blocks of 4096\) with 253, covering dyld\_shared\_cache\_arm64.01..52, .dylddata, .dyldlinkedit and .symbols. The loader message is accurate about the mounted volume: the cache is in the volume nothing mounts](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-21-root-image-dissected.md)
  Command: <code>node scripts/probe-apfs.mjs and scripts/probe-gpt.mjs over userdata-root.img (sha256 f7c29dc9...), plus a fastboot boot of the run 44886794079 image (sha256 cb456c8f...) that reached the same initproc abort</code>. Revision: `15bdc0b001195573eff5e5744df6607970af05a9`.
- `host`: [failed with member access into incomplete type struct mount at the mnt\_stat line and struct vnode at the rootvnode-&gt;v\_mount line, twice: the headers a kext may include declare both opaque, so reading a member cannot compile. The report now goes through vnode\_mount\(\) and vfs\_get\_statfs64\(\), which are declared in bsd/sys/mount.h, are listed in config/Private.exports, and take the pointers without this translation unit naming a member; statfs64 already carries the device name, the filesystem name and the mount point](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-21-root-image-dissected.md)
  Command: <code>fuxi boot image job of run 44889731117 (5c5429f): the kernel link of FuxiRootCheck.cpp</code>. Revision: `953a16eb6c37be7ae60ea041c7bcd57274276d16`.
- `device`: [the panel stopped on initproc failed to start with no FuxiRoot line and no fuxi-root-check panic, while the frames addresses differed from the previous image \(079a9904 -&gt; 079a99b4, 07a01780 -&gt; 07a01830\), so the kernel really was the new one and the probe returned early: the call was placed next to the display probe, which runs near the top of bsd\_init, and vfs\_mountroot is 194 lines later, so rootvnode was still NULL there](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-21-root-image-dissected.md)
  Command: <code>fastboot boot of the run 44890828144 image (fuxi-root-check=2, 953a16e) on the second unit</code>. Revision: `f30484bb8a6a22749643c357077c152311ff5e7d`.
- `device`: [the panel read "fuxi-root-check: 5/10 paths present, root device disk5s1 @FuxiRootCheck.cpp:150". Two facts: the call site sees a root vnode, so the placement is right, and the volume that answered is disk5s1, the first partition of a GPT disk, which is exactly the offline reading of the OS window \(EFI PART, one APFS partition at LBA 34..11870241\). Five of the ten probe paths exist on the mounted volume and five do not; the per-path lines went to the serial log, so the run changed the report to carry the ten answers as a bit vector inside the panic line](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-21-root-image-dissected.md)
  Command: <code>fastboot boot of the run 44893349861 image (fuxi-root-check=2, 5b95bfa) on the second unit; the probe now runs after set_rootvnode</code>. Revision: `f30484bb8a6a22749643c357077c152311ff5e7d`.
- `source`: [ShengUfs NativeUfs.cpp publishes each root window through IOStorageFamily as its own IOMedia, ordered SystemOS first and OS last \(ufsBuildRootPlan\), because the owner-trust code resolves the SystemOS volume by UUID right after the root is mounted. A window whose configureVerification finds no policy whose signed image size equals its own is never published at all, which is the case a media report has to tell apart from a published volume that simply never got mounted](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-21-root-image-dissected.md)
- `source`: [that port boots the same iPadOS 21H461 image on the same board to the home screen with root\_match\_volume\_uuid 04769D26 unchanged and the same OS plus Cryptex1,SystemOS windows, and its extra arguments are -apfs\_shared\_datavolume, offline-apfs-load=1, sheng-data-persist=2 with \[payload.adt\] persistent\_data = true and ipad\_identity = true. The UniXNU argument table calls -apfs\_shared\_datavolume the APFS shared Data volume, which means the System and Data volumes are one container: opening the Data volume brings the System volume and its dyld cache](https://github.com/Kerfand/UniXNU-Fuxi-Arm64e-iOS17)
  Command: <code>read Kerfand/UniXNU-Fuxi-Arm64e-iOS17 device/board.toml at 0ed4fea, and UniXNU docs/zh/xnu/boot-arguments.md</code>. Revision: `8d42a304c03558f33c12160aa3f62165a84a7c8d`.
- `host`: [the OS window holds one APFS container \(NXSB at window +0x4400, 4096 x 1483776 = 5.66 GiB\) with exactly one volume: name Update21H461.J120J121J207J208OS, uuid 04769d26-2ca0-4825-b443-e2e5f88300f2, role 1. That uuid is the root\_match\_volume\_uuid byte for byte, and there is no Data volume in the container, which is why the window holds no dyld cache at all](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-21-os-volume-and-data-seed.md)
  Command: <code>node scripts/probe-apfs-volumes.mjs over userdata-root.img (sha256 f7c29dc9...)</code>. Revision: `1636f825330b8a4132f405e1b1ae11383c70bc7c`.
- `host`: [the repository packer handles a real container \(64 MiB of the OS window packs to 43.4 MiB in 10 extents\) and a 5 GiB container holding 8 MiB of metadata packs to 8.0 MiB in one extent, far under the 256 MiB DBRDISK1 limit, so a Data seed of several GiB still travels in the payload](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-21-os-volume-and-data-seed.md)
  Command: <code>node: pack-data-ramdisk.pack and check over a real APFS container (the OS window of userdata-root.img, NXSB at offset 32) and over a synthetic 5 GiB container</code>. Revision: `6b7c7cd06a88a80d68c2df02eda1557eb27ac649`.

## Display {#display}

`host-verified`

### Hardware and dependencies {#display-inputs}

- Panel xiaomi m3 38 0c 0a \(Samsung DDIC by its command set\), 1080x2400, DSI0 command mode with DSC 8 bpp, slices 540x40, 1.1 GHz.
- Splash framebuffer 0xb8000000 \(0x2b00000\), 32 bpp, stride 1080 pixels, the same region as sheng.

### Configuration {#display-configuration}

- package/FuxiPanelBoard.h holds the panel and controller constants with their sources; no display component is selected.

### Procedure {#display-procedure}

- First stage: keep the firmware framebuffer \(GopFramebuffer route\), as sheng does.

### Development findings {#display-findings}

- The probe reads the FB\_HANDOFF record the firmware publishes, not the console descriptor: uefi-fuxi FrameBufferHandoff.h puts a 24-byte record \(magic FBGO, width, height, pitch, base\) at Display Reserved + length - 0x40 and stamps the magic last. The device tree cont\_splash\_region is 0xb8000000 + 0x2b00000, so the record is at 0xbaafffc0; both numbers go in as fuxi-display-base and fuxi-display-size so the probe does not walk the memory map. PE\_parse\_boot\_argn accepts 0x hexadecimal \(getval sets radix 16 on a 0x prefix\), so the arguments parse as given.
- facts/display\_engine\_facts.json records the SM8550 display engine as this device exposes it, read from the live tree: the MDP windows \(0xae00000+0x84000 plus three more\), IRQ 83, and the block offsets the driver uses \(sde-off 0x1000, ctl0 0x16000, mixer0 0x45000, intf1 0x36000, vig0 0x5000, dsc 0x81000, cdm 0x7a200, vbif, uidle\), the DSC enc/ctl offsets and pair masks, UBWC version 0x40000002, the linewidth and bandwidth limits, and the DSI controller and PHY windows.
- The same file records what the stock Android system actually programmed, read over adb root while the panel was live: msm\_drm with qcom,sde-kms, connector card0-DSI-1 connected and enabled, modes 1080x2400x60cmd, x120cmd and x90cmd, each frame rate with its vsync offset and presentation deadline, density 440 dpi at 413.755x413.849, rounded-corner radius 118 px, the top-centre cutout, backlight panel0-backlight with max 4095 matching qcom,mdss-dsi-bl-max-level and default 0.07496, HDR types 1-4 at 420 nits, and the regulator and interconnect suppliers the MDP depends on. That is stronger than the tree alone: the tree says what the panel can do, this says what the driver chose. It does not give register values \(this build exports no clk\_summary or SDE debug nodes and has no /dev/mem\).
- package/FuxiDisplayProbe.cpp is the first display code and is read-only on purpose: the full XNU display contract needs the prelinked candidates of the target OS build, which this port does not have, so the probe takes the scanout the firmware handed over through PE\_current\_console and reports its geometry, stride, depth and base, then at fuxi-display=2 reads the pipe state the stock kernel left. It runs from bsd\_init next to the touch probe \(patches/xnu/fuxi-display-probe.patch\), compiles through the same recorded XNU flags \(scripts/build-fuxi-display.py\), and stays silent unless fuxi-display is set.
- 73 DSI command sequences of the panel are decoded in facts/panel\_cmds\_\*.txt.
- The PPS in the on-command gives pic\_height 2520 while the timing and page address give 2400; unresolved.
- The scanout can be painted without subclassing the Apple display class \(2026-11-21\): package/FuxiDisplayFill.cpp maps the buffer the FB\_HANDOFF record names and writes it, so making the panel change needs neither IOMobileFramebufferLegacy nor a prelinked candidate of the OS build. It fills a checkerboard and can animate a bar \(fuxi-display-fill=1 and 2\), and the same mapping discipline applies as everywhere else in this port: IODeviceMemory plus kIOMapInhibitCache, never a dereferenced physical address.
- The reference port disables the original display provider outright \(2026-11-21\): its fuxi\_full\_defconfig sets CONFIG\_XNU\_NATIVE\_MOBILE\_DISPLAY=n together with CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY=y and CONFIG\_XNU\_BOOT\_PROGRESS=y, which is a different route from subclassing the original class. Its NativeLegacyDisplay still needs OriginalLegacyFramebufferABI.h with hard-coded original addresses, so that path stays closed here until a matching prelink candidate exists, but writing the scanout does not.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- No device evidence for display.

### Next action {#display-next_action}

- Read the framebuffer the firmware publishes on fuxi \(address, stride, format\).

### Evidence {#display-evidence}

- `host`: [MDP windows, block offsets, DSC enc/ctl and the DSI controller and PHY windows extracted; the panel values agree with facts/panel\_facts.json](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/facts/display_engine_facts.json)
  Command: <code>read facts/display_engine_facts.json back out of the live tree and compare with the panel facts</code>. Revision: `ca7372f16bc70a51ab12194daa2fdb983eafd895`.
- `device`: [msm\_drm / qcom,sde-kms, connector connected and enabled, modes 1080x2400x&\#123;60,120,90&\#125;cmd, backlight max 4095 \(matches qcom,mdss-dsi-bl-max-level\), density 440 dpi, HDR types 1-4 at 420 nits](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/facts/display_engine_facts.json)
  Command: <code>adb shell on the stock Android system with the panel live: /sys/class/drm/card0-DSI-1/&#123;modes,status,enabled&#125;, /sys/class/backlight/panel0-backlight, dumpsys display</code>. Revision: `ca7372f16bc70a51ab12194daa2fdb983eafd895`.
- `source`: [Panel facts with sources \(section 3\)](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/fuxi_touch_panel_porting.md)
- `source`: [package/FuxiDisplayFill.cpp writes the scanout the firmware hands over, and scripts/build-fuxi-display-fill.py plus build-fuxi-display-fill-call.py build and call it](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-21-os-volume-and-data-seed.md)

## Input {#input}

`host-verified`

Components: `QcomGeniSpi`, `FuxiFtsTouch`.

### Hardware and dependencies {#input-inputs}

- Stock device tree \(OS3.0.309 vendor\_boot DTB\[2\] with dtbo\[4\], merged with fdtoverlay\): /soc/qcom,qupv3\_1\_geni\_se@ac0000/spi@a90000/fts@0, compatible st,spi, 12 MHz, SPI mode 0.
- Controller ST FingerTip FTM5, chip id 36 40, firmware 53.42 kept in its own flash \(/proc/tp\_fw\_version on Android\), tp-vendor 0x38.
- Bus QUP1 SE4 at 0xa90000, wrapper 0xac0000, SMMU stream 0xa3; pins 44-47 \(qup1\_se4\); interrupt GPIO 25 \(active low, TLMM summary SPI 208\); reset GPIO 24.
- Rails vdd ldob12 1.8 V \(RPMh 0x40900\) and avdd ldom6 3.2 V \(RPMh 0x41b00\), measured with root on Android; their only consumer is spi0.0.

### Configuration {#input-configuration}

- board.toml \[components\] selects QcomGeniSpi and FuxiFtsTouch; \[kernel\] archives runs scripts/build-fuxi-touch.py.
- configs/fuxi\_defconfig links build/fuxi-touch/libFuxiTouch.a through CONFIG\_XNU\_EXTRA\_LD\_ARCHIVES; patches/xnu/fuxi-touch-probe.patch calls native\_touch\_probe\(\) from bsd\_init after IOKitInitializeTime\(\).
- Boot arguments: fuxi-touch=1..4, fuxi-touch-panic=1 or 2, fuxi-touch-hid=1, fuxi-touch-hz, fuxi-touch-power, fuxi-touch-tcs, fuxi-touch-poll, fuxi-touch-map. board.toml sets fuxi-touch=4 fuxi-touch-hid=1 sheng-touch-hid=1 fuxi-touch-panic=2.
- The HID digitizer: package/NativeHidInput.cpp, an unchanged copy of UniXNU ShengHidInput 71a40e7, built by scripts/build-fuxi-hid-input.py with the kernelcache addresses of scripts/fuxi\_hid\_abi.py and force-loaded by fuxi\_defconfig. package/FuxiHidProbe.cpp, in the touch archive, loads IOHIDFamily and IOHIDEventDriver, waits for IOHIDResource, registers NativeHidInput's metaclass and starts the touch-only device; the touch probe calls it once sensing runs.

### Procedure {#input-procedure}

- Stage 1: snapshot of the QUP clocks, the pins and the two rails in the command database.
- Stage 2: RPMh votes vdd then avdd in active TCS 2 of apps RSC DRV2 \(tcs-offset 0xd00\), wait 3 ms, vote the QUP clocks, configure the pins.
- Stage 3: GENI SPI at 12 MHz; reset low 10 ms; wait for event 03 \(2 ms polls, 100 ms, three tries, then the ICR 4-wire fallback and the chip id\); read the chip id.
- Stage 4: A0 00 00, 50 ms, A0 00 01; falling-edge interrupt; drain the FIFO; publish contacts in the ShengHidInput ABI.
- Host: run the FuxiFtsTouch tests and tests/board\_test.c \(README\).

### Development findings {#input-findings}

- The fts\_spi driver dispatches events on the high nibble of byte 0, whose bits 2-3 carry the top of the major axis, so 0x13 to 0x1F are all enter events.
- Coordinates are ten times the panel pixels \(fts,support-super-resolution\): 0..10800 x 0..24000; the probe maps them to the 30480 x 20320 range that ShengHidInput scales from.
- Both touch rails stay on while Android runs, also with the screen off, and carry no boot-on property, so the probe votes them before it touches the controller.
- Stage 3 on the device \(e901139, evidence/2026-11-02-first-boot.md\): the command database gives ldob12 0x40900 and ldom6 0x41b00, the RPMh request in TCS 2 returns 0 \(done bit not seen within 10 ms\), the QUP branches run, pins 44-47 read 0x85 0x85 0x85 0x87 \(function 1, 6 mA, CS pulled up\), the reset pin is driven high, GENI is QUP 3.9 at exactly 12 MHz, the controller answers the first reset with CONTROLLER\_READY \(03 00 00\) and reads chip id 36 40, and no SPI transfer failed.
- Stage 4 in polling mode on the device \(484a650, image p3-poll, fuxi-touch-poll=1\): sensing starts \(status 0\), 3531 FIFO reads bring 12 events, one tap gives 1 enter, 8 moves and 1 leave, with no error event, no re-arm and no failed transfer. The last position is 2885,18595 in the raw range 0..10800 x 0..24000 \(pixel 288,1859\). The owner was asked to tap the lower left: y is above the short-axis range, so the axes are not swapped, and small x with large y means neither is mirrored; the two interrupt-mode taps read there too \(not a calibration\).
- Stage 4 with the interrupt armed works on the device \(484a650\): image t4c-diag \(with armcpu-diagnostics=1\) reads in1 mv9 up1 at 1295,16685 with irq11/0 and rd12, and the second run of t4b-touch reads in1 mv8 up1 at 1635,19935 with irq10/0 and rd11: one interrupt per touch event, none spurious, against 3531 FIFO reads in polling mode. The path is sheng's except for the edge \(fuxi falling, sheng rising\).
- Two contacts on the device \(484a650, third run of t4b-touch\): pressing with two fingers and lifting one reads in2 mv539 up1 c1, with the remaining contact at 3095,15215, irq290/0 and rd291: an interrupt brings about two events, because the probe drains the FIFO in one read.
- Unexplained reset: the first run of t4b-touch reset the phone by itself within seconds of the kernel starting \(the owner saw the bands, then a restart; Android up 65 s after the boot command, no panic screen\). The same bytes ran to the touch report twice afterwards, one of those started from running Android through adb reboot bootloader, and armcpu-diagnostics=1 reported nothing in t4c-diag. So it is intermittent, one of fourteen boots with the bridge and the interrupt armed, and the cause is unknown. That first run is the only one that entered fastboot by hand after Android: one sample, not a cause.
- On a boot with sheng-smp=1 the touch interrupt stays on the boot CPU \(armcpu\_spi\_attach routes an SPI to the boot affinity\) while the probe's thread may run on any core, so its wakeup can cross cores through an IPI. The report then ends with two SMP rows after the four FTS rows \(see cpu and diagnostics\).
- With all eight cores running \(s1-smp, s2-smp, s3-selfipi\) the touch path works unchanged: irq43/0, irq86/0 and irq8/0, no spurious interrupt, no error event and no failed transfer, while the interrupt stays routed to core 0 and the probe's thread ran on core 3 or 4.
- The RPMh votes are needed \(680a818, image p4-power0, fastboot entered by hand from a panic screen\): with fuxi-touch-power=0 only the two rail votes are skipped, and the controller never answers. No ready event after three resets and the 4-wire fallback \(FTS\_ERR\_CHIP\), chip id 00 00, while no transfer failed; with the votes every boot reads 36 40.
- ShengHidInput is not selected as a catalog component: that would pull in its catalog dependency ShengNovatekTouch, and UniXNU's build-sheng-hid-input.py reads a prelinked reference candidate that only an earlier sheng build leaves. fuxi builds the unchanged source with its own script, as it does the PMGR bridge. IOHIDFamily sits at the same addresses in the fuxi kernel as in UniXNU's reference: the pinned constructor, handleStart and handleReport instructions match, getMetaClass returns the bound metaclass, and IOHIDDevice overrides the same 18 IOService slots, with its 56 own slots in the kext.
- The touch archive also holds FuxiSysProbe.cpp, whose SYS row follows the SMP and HID rows of the panic message; it is empty until a root is mounted, so the reports of the earlier boots are unchanged.
- HID on the device \(22579b4, images h2-edge and h3-sgi\): IOHIDFamily and IOHIDEventDriver load, IOHIDDevice has 208 bytes, IOHIDResource is found, NativeHidInput's metaclass registers and the touch-only device starts, but no IOHIDEventDriver attaches below it, so no report is sent. NativeHidInput's comments name sheng's default device \(keyboard collection first, digitizer second\) as the arrangement whose event driver attaches on hardware; FuxiHidProbe.cpp now creates that one, which needs sheng-touch-hid=1 for its digitizer.
- HID reports reach IOHIDFamily \(11db5c0, images h4-hid and h5-edge\): an IOHIDEventDriver attaches to sheng's default device, every published contact set goes out as a digitizer report without error \(68 and 40\), and NativeHidInput's edge wrapper is installed on the event driver.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- One boot of stage 4 reset the phone for an unknown reason \(see findings\). Unverified: whether the done bit latches without the TCS interrupt, stable contact IDs over longer gestures, and the HID orientation on a portrait panel. HID reports reach IOHIDFamily on the device; no user-space consumer has read them yet.
- GENI has no setting for the 10 us chip-select hold the vendor driver uses \(SPI\_DELAY\_CS\).

### Next action {#input-next_action}

- Check the HID orientation and contact identifiers once backboardd reads the reports, which needs a display path; the buttons need a driver. If a reset happens again, record how the phone reached fastboot and what ran before it.

### Evidence {#input-evidence}

- `source`: [FTM5 protocol and contact tracking with host tests](https://github.com/OddlyLabs/FuxiFtsTouch)
- `source`: [Staged board probe](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/package/FuxiTouchProbe.cpp)
- `source`: [Touch facts with sources and the Android measurements \(sections 2 and 6\)](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/fuxi_touch_panel_porting.md)
- `device`: [Stage 3 report on the panic screen: reset status 0 after 1 attempt, last event 03 00 00 \(ready\), chip id 36 40, SPI at 12000000 Hz, no transfer error](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of the run 41378843724 image (SHA-256 e360c41aa4057d27)</code>. Revision: `e90113974b1186120e4eb4c3f77bfb8d909934bf`.
- `device`: [Stage 4 report on the panic screen: in1 mv8 up1, position 2885,18595, no error, no failed transfer](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image p3-poll (SHA-256 d17cc5498a404abd): fuxi-touch=4 fuxi-touch-poll=1 fuxi-touch-panic=2</code>. Revision: `484a6508b6b37c780500a9742f2e2b4cee3cd4a7`.
- `device`: [The phone reset by itself after the bands; Android up 65 s after the boot command; no report](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image t4b-touch (SHA-256 ca080270f58e179c): fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `484a6508b6b37c780500a9742f2e2b4cee3cd4a7`.
- `device`: [Stage 4 report with the interrupt: in1 mv9 up1, position 1295,16685, irq11/0, rd12, no error, no failed transfer](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image t4c-diag (SHA-256 dd04ebd82e680c5f): fuxi-touch=4 fuxi-touch-panic=2 armcpu-diagnostics=1</code>. Revision: `484a6508b6b37c780500a9742f2e2b4cee3cd4a7`.
- `device`: [Stage 4 report with the interrupt: in1 mv8 up1, position 1635,19935, irq10/0, rd11, no error, no failed transfer; no reset this time](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>second fastboot boot of image t4b-touch (SHA-256 ca080270f58e179c): fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `484a6508b6b37c780500a9742f2e2b4cee3cd4a7`.
- `device`: [Two fingers, one lifted: in2 mv539 up1 c1 at 3095,15215, irq290/0, rd291, no error, no failed transfer; no reset](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>third fastboot boot of image t4b-touch (SHA-256 ca080270f58e179c), from running Android through adb reboot bootloader</code>. Revision: `484a6508b6b37c780500a9742f2e2b4cee3cd4a7`.
- `device`: [Two fingers, one lifted: in2 mv221 up1 c1 at 3575,13965, irq113/0, rd114, no error, no failed transfer; no reset](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image m1-touch (SHA-256 be38300f17d03ca1): uefi-fuxi c5793bc2, fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `740711055534bd48f056f25d7bbc2673b1f57044`.
- `device`: [Two fingers, one lifted: in2 mv80 up1 c1 at 4095,17295, irq43/0, rd44, no error, no failed transfer; no reset](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image s1-smp (SHA-256 281e450dddc9dea5): sheng-smp=1 armcpu-spi-ipi=1 armcpu-diagnostics=1 fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `740711055534bd48f056f25d7bbc2673b1f57044`.
- `device`: [Two fingers, one lifted, all cores running: in2 mv167 up1 c1 at 7495,11165, irq86/0, rd87, no error; the probe reported from core 3](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image s2-smp (SHA-256 6ca28d294bb2b318): sheng-smp=1 armcpu-spi-ipi=1 armcpu-diagnostics=1 fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `680a818ff5efbd920d03dbedd87963d5c6116fbc`.
- `device`: [One tap, all cores running with IPIs: in1 mv6 up1 at 3665,16785, irq8/0, rd9, no error; the probe reported from core 4](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image s3-selfipi (SHA-256 ff832779a415c262): sheng-smp=1 armcpu-spi-ipi=1 armcpu-self-ipi=1 fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `680a818ff5efbd920d03dbedd87963d5c6116fbc`.
- `device`: [Stage 2 of 4, error -19 at step 7: reset -19 after 3 tries and the 4-wire fallback, chip id 00 00, no ready event, no failed transfer](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image p4-power0 (SHA-256 a2c0581f2ea1cacb): fuxi-touch=4 fuxi-touch-panic=2 fuxi-touch-power=0</code>. Revision: `680a818ff5efbd920d03dbedd87963d5c6116fbc`.
- `host`: [IOHIDFamily contract: instructions, metaclass, 207-slot vtable and IOService bindings as pinned](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/ci/check-hid-bindings.py)
  Command: <code>python3 ci/check-hid-bindings.py &lt;prelinked kernel of run 41419783238&gt; --contract-only</code>. Revision: `680a818ff5efbd920d03dbedd87963d5c6116fbc`.
- `host`: [The HID archive, its bindings and FuxiHidProbe.cpp link; the only undefined symbol is \_native\_buttons\_set\_sink, NativeHidInput's weak import for the combined device's buttons, which a static kernel link still needs defined. FuxiHidProbe.cpp now defines it and never calls the sink.](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41437861526)
  Command: <code>CI build of the kernel (run 41437861526)</code>. Revision: `9a04dd78c087b9a7e5a3a87452e9149603e99107`.
- `device`: [HID st6 fam0 evd0 sz208 res1 meta0 dev4 drv0 up1 rep0: the touch-only device started, no event driver attached, no report](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image h2-edge (SHA-256 65d0dbc3039bec62): sheng-smp=1 armcpu-spi-ipi=1 armcpu-self-ipi=1 fuxi-touch=4 fuxi-touch-hid=1 fuxi-touch-panic=2 armcpu-edge=1</code>. Revision: `22579b483fd9f982aef8883f14932208a7953700`.
- `device`: [HID as in h2-edge \(drv0, rep0\); touch path unchanged: irq383/0, no error](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image h3-sgi (SHA-256 b7064ed8aff71697): sheng-smp=1 armcpu-self-ipi=1 fuxi-touch=4 fuxi-touch-hid=1 fuxi-touch-panic=2</code>. Revision: `22579b483fd9f982aef8883f14932208a7953700`.
- `device`: [HID drv1 tk10/1 rep68/0 edge1, FTS hid68: the event driver attached and all 68 contact sets went out as HID reports](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image h4-hid (SHA-256 10955c46c71c7b35): fuxi-touch=4 fuxi-touch-hid=1 sheng-touch-hid=1 fuxi-touch-panic=2</code>. Revision: `11db5c00e84246681b9c9c06582d4eb31fb6ae26`.
- `device`: [FTS id3640 rc0 rst0/1 with the rails on \(vdd40900 avdd41b00, tcs2\); one tap through the interrupt: in1 mv53 up1 er0/00 rdy0 c0 6319,15011 irq55/0 rd56, no transfer error; HID st6 dev4 drv1 up1 tk340/1 rep44/0 edge1; the 44 contact sets went out as HID reports](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-13-first-boot.md)
  Command: <code>fastboot boot of the run 43220330720 image (SHA-256 f4813a48...), one tap on the second unit (8 GiB, HyperOS 4.0.0.12)</code>. Revision: `ed31173e88e730e37e93aa8ec30f59f3602d7e76`.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Adreno 740 of SM8550, the same GPU as sheng.

### Configuration {#gpu-configuration}

- CONFIG\_XNU\_NATIVE\_ADRENO is not set.

### Procedure {#gpu-procedure}

- Reuse the sheng GPU components after display and storage work.

### Development findings {#gpu-findings}

- scripts/pull-fuxi-gpu-firmware.sh reads the Adreno 740 ZAP shader of this phone from the vendor directory: a740\_zap.mdt plus .b00-.b02, world readable and without root. scripts/squash-mdt.py joins the three segments into a 12088-byte 32-bit ELF that scripts/data/fuxi-gpu-inputs.json pins at sha256 d7b9ec43. That is the same size the OnePlus Ace 3 port pins for its own ZAP, so the shader is the shared A740 one and only the vendor signature differs. The ZAP is the only board-owned GPU input because TrustZone \(PAS\) authenticates it, so no other device image can stand in; GMU and SQE stay the shared SM8550 images.
- facts/gpu\_memory\_facts.json records what the live device tree says about the GPU path: the kgsl-3d0 register windows \(0x3d00000 plus the dbgc/rscc/isense/cx\_misc/qdss windows\), interrupt 300, the DDR bus table, the pwrlevel bins, and the reserved-memory carveout gpu\_micro\_code\_region@9b09a000 \(8 KiB\) that the ZAP image is loaded into. The whole tree was decompiled from /sys/firmware/fdt with \_unixnu/fdt2dts.py; the .dts stays out of the repository because the same values are already summarised here.
- No fuxi GPU observation yet.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- Not started.

### Next action {#gpu-next_action}

- None before the first boot.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- The Wi-Fi chip of the board, from the stock device tree.

### Configuration {#network-configuration}

- No network component is selected.

### Procedure {#network-procedure}

- Identify the Wi-Fi chip and its bus.

### Development findings {#network-findings}

- No fuxi network observation yet.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### Current limits {#network-limits}

- Not started.

### Next action {#network-next_action}

- None before the first boot.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- The audio DSP and codec of the board.

### Configuration {#audio-configuration}

- No audio component is selected.

### Procedure {#audio-procedure}

- Identify the codec and amplifiers from the stock device tree.

### Development findings {#audio-findings}

- No fuxi audio observation yet.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- Not started.

### Next action {#audio-next_action}

- None before the first boot.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- RPMh command database \(/sys/kernel/debug/cmd-db on Android\) and the regulator summary with the screen on and off.

### Configuration {#power-configuration}

- package/QcomRpmh.c and QcomRpmh.h are the UniXNU-sheng RPMh helpers; the touch probe uses them for its two rails.
- PMGR bridge for AMFI: package/ShengPlatformPower.cpp is an unchanged copy of UniXNU-sheng's \(08cde20\); scripts/build-fuxi-platform-power.py builds it into build/sheng-platform-power/libShengPlatformPower.a, which build-xnu-4k-baseline.sh force-loads with CONFIG\_XNU\_SHENG\_PMGR=y; the SoC patch sheng-platform-power.patch calls sheng\_pmgr\_run\(\) in bsd\_init after bsd\_bufferinit, and the boot argument sheng-pmgr=2 makes it publish the original ApplePMGRNub with a ShengPlatformPower provider.

### Procedure {#power-procedure}

- Record each rail a driver needs from the command database and the regulator summary.
- PMGR bridge: ci/check-pmgr-bridge.py checks the linked kernel \(the image job runs it after the prelink\).

### Development findings {#power-findings}

- Panel rails vci 3.0 V, vddio 1.8 V and vddd 1.5 V are off while the screen is off; the touch rails stay on.
- Without a PMGR the boot panics with 'AMFI: No PMGR?' at ConfigurationSettings.cpp:235 \(2026-11-02, the first stage 4 image\): AMFI, prelinked unchanged, waits for an ApplePMGRNub service from a thread call. Stage 3 images never showed it because the touch probe panics first, within a second of bsd\_init.
- What AMFI does with the nub \(UniXNU scripts/audit-amfi-pmgr-contract.py, checked in this kernel by ci/check-pmgr-bridge.py\): it reads through the nub, ORs in bit 2 and writes the value back; the nub dispatches to the provider at nub+0x88, slots 320 and 321, and ApplePMGR's own implementations return 0xffffffff and do nothing, as the iPad's AppleT8011PMGR does. No power hardware is involved.
- UniXNU-sheng's build script checks the provider table against a prelinked candidate left by an earlier local build, which a fresh CI tree lacks \(Kerfand published such a kernel as a release asset, which this repository does not do: it holds Apple's kernelcache\). scripts/build-fuxi-platform-power.py keeps every object check and binds slots 320 and 321 to the audited addresses; ci/check-pmgr-bridge.py checks the provider table, the instruction contract and the bsd\_init call in the kernel that ships.
- On the device the bridge satisfies AMFI \(484a650, image p1-pmgr, no touch probe\): the boot passes the old panic and ends in the root device wait \(60 s in the source, not measured\) with Failed to mount root device, the expected end for a payload without a root volume. No unimplemented-operation panic appeared on the way.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- Only the touch rails are used.
- The PMGR bridge is not power management: every power operation of ShengPlatformPower panics \(ShengPlatformPower: unimplemented operation N\), so anything that asks the PMGR for CPU, clock or sleep control stops the boot with that message.

### Next action {#power-next_action}

- None for the bridge. Record the operation number if a ShengPlatformPower panic ever appears; the next power work is the panel rails, when a display driver needs them.

### Evidence {#power-evidence}

- `device`: [Panic screen: AMFI: No PMGR? at ConfigurationSettings.cpp:235, from a thread call; no touch report](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of the stage 4 image t4-touch (SHA-256 a43145873cbdfd7e): the run 41378843724 kernel with fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `d7aaf7d94f7ef6ec44abab4f60f61013a969e374`.
- `source`: [UniXNU-sheng PMGR bridge, unchanged](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/package/ShengPlatformPower.cpp)
- `device`: [Panel: Failed to mount root device at IOKitBSDInit.cpp:984 \(frames IOFindBSDRoot, bsd\_init, kernel\_bootstrap\_thread\); no reset](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image p1-pmgr (SHA-256 cba346b63087500c): sheng-pmgr=2 without the touch probe</code>. Revision: `484a6508b6b37c780500a9742f2e2b4cee3cd4a7`.

## Image assembly {#packaging}

`device-verified`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- The iPadOS 17.7.11 restore image of the OS profile \(members fetched with range requests\), a platform seed, the firmware volume, the firmware's FdtBlob.

### Configuration {#packaging-configuration}

- patches/xnu/series applies zzyf-sheng-amp.patch \(unchanged from UniXNU-sheng 08cde20\) and fuxi-touch-probe.patch after the arch, SoC and OS series.
- \[payload\] kernel\_args set the touch probe stage and its panic report; panic\_screen = true; \[payload.adt\] owned\_memory\_size 0x130000000.
- \[bootimg\] payload = "image" and \[bootimg.image\]: header v0 \(fuxi-legacy.toml's container\), text\_offset 0. The options are in OddlyLabs/UniXNU branch fuxi \(scripts/unixnu/bootimg.py\).

### Procedure {#packaging-procedure}

- ./unixnu build kernel; ./unixnu build payload --uefi ../uefi-fuxi --unique-chip-id &lt;seed&gt;; ./unixnu build firmware --uefi ../uefi-fuxi --target DEBUG; ./unixnu bootimg --uefi ../uefi-fuxi --target DEBUG --dtb &lt;FdtBlob&gt;.
- CI encrypts boot.img to ci/boot-image-recipient.pem; ci/decrypt-boot-image.sh decrypts it with the owner's private key.
- Probe variants: probe keys in \[payload\] of a scratch copy of board.toml, ./unixnu build payload --kernel &lt;decrypted kernel.macho&gt;, ./unixnu bootimg --fd &lt;firmware volume from check-boot-image.py --fd-out&gt; \(README, probe images\).

### Development findings {#packaging-findings}

- patches/xnu/fuxi-owner-root-auth.patch was removed once the edit became an archive step; the series now carries only the touch and display probes, and the root-seal change lives in scripts/build-fuxi-root-auth.py, which board.toml runs first in the archive chain.
- The root-seal edit is an archive step, not a patch. kernel.py applies the patch series before it runs \[kernel\] archives, so scripts/build-fuxi-root-auth.py sees the file the series produced and matches the ROOTAUTH panic statement itself instead of a line number. Two earlier attempts as a patch failed in CI \(patch failed at bsd\_init.c:943, then at :957\) because the touch and display probes both edit that function. The script is idempotent, refuses to run if the statement moved, and leaves the brace balance unchanged.
- The board patch series is applied in order by the driver, so every patch after the first has to be generated against the state the earlier ones leave. fuxi-owner-root-auth.patch was first computed from a pristine bsd\_init.c and failed in CI with "patch does not apply at bsd\_init.c:943" because fuxi-display-probe.patch inserts its call earlier in the same function. Both are now generated from the post-predecessor file and verified by applying the whole series in order on a clean tree.
- fuxi-touch-probe.patch keeps only original XNU lines as context, so changes to the shared series around it do not break it.
- Measured on hardware in matejkoo217/uefi-fuxi: the ABL's fastboot boot refuses a header v4 image \(Invalid Parameter\), so the fastboot image uses the v0 container; and the ABL keeps the boot image ramdisk in vendor\_boot, so the payload follows the firmware volume and the image size at header offset 0x10 covers it \(Kerfand: 0x0C300200 for a 192 MiB payload\).
- The first kernel build in CI at 8b4c03f linked and prelinked; bsd\_init calls native\_touch\_probe in the linked kernel.
- The CI image at 2bbd399 advertises image size 0x0C300200 \(shim 0x200, firmware 0x300000, payload 0xC000000\), the value Kerfand measured for a booting 192 MiB payload. gzip brings the whole image to 11.1 MiB because the payload volume is mostly free space.
- The payload's ADT has dram-size 0x80000000 and darwinboot-memory-size 0x130000000, the values of UniXNU-sheng and of both community fuxi ports.
- zzyf-sheng-amp.patch belongs with the E/P cluster types of dts/fuxi.dts: without it the kernel panics in ml\_parse\_cpu\_topology \(see cpu\). Both boards pin sm8550-common 23b2049, so the patch context is the same.
- On the device \(e901139\) the ABL accepts the v0 image, the firmware finds the payload after its volume, the UniXNU menu reads EFI/UniXNU/unixnu.toml from it, and DarwinBoot loads kernel.macho and its ADT: the kernel reaches bsd\_init.
- Probe variants reuse the tested firmware: ci/check-boot-image.py --fd-out writes the firmware volume of a checked image \(627fe52a for run 41273003819\), and ci/decrypt-boot-image.sh writes the unpatched kernel next to the image when the artifact carries it.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- The platform seed in CI is a fixed bring-up value, not the phone's own; replace it before booting to userland.
- Only the path to bsd\_init is exercised: the payload carries no root volume and no Data seed yet.

### Next action {#packaging-next_action}

- Before a payload carries user data, replace the bring-up platform seed with the phone's own \(--unique-chip-id\).

### Evidence {#packaging-evidence}

- `host`: [Kernel linked and prelinked; bsd\_init calls \_native\_touch\_probe](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41261795785)
  Command: <code>./unixnu build kernel --device fuxi</code>. Revision: `8b4c03f69fc15878d7ee92c0f157215fa235d78d`.
- `host`: [boot.img v0, 11677696 bytes \(sha256 931ac9582632...\), uploaded encrypted; decrypted with ci/decrypt-boot-image.sh, ci/check-boot-image.py passes: text offset 0, firmware and 192 MiB FUXIESP payload in the kernel image, FdtBlob appended, kernel.macho with the touch probe, its ADT and the boot arguments of board.toml](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41273003819)
  Command: <code>./unixnu build payload --uefi ../uefi-fuxi --unique-chip-id 0x0123456789abcdef; ./unixnu bootimg --uefi ../uefi-fuxi --target DEBUG --dtb &lt;FdtBlob&gt;</code>. Revision: `2bbd3993e97081db16d8ecc00c58c78f53200b8e`.
- `device`: [The image boots: ABL OKAY, firmware and UniXNU menu, DarwinBoot loads kernel.macho and kernel.macho.adt from the payload, the kernel reaches bsd\_init and shows the touch probe report](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of the run 41378843724 image (SHA-256 e360c41aa4057d27)</code>. Revision: `e90113974b1186120e4eb4c3f77bfb8d909934bf`.
- `device`: [The full chain \(kernel, payload with the restore ramdisk and restore trust cache, DEBUG firmware, v0 boot image\) works on a second unit from a newer HyperOS base in one boot: SMP, touch, HID and the ramdisk root all reported in the same run](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-13-first-boot.md)
  Command: <code>fastboot boot of the run 43220330720 image (SHA-256 f4813a48cb7ca90dfb95e95c9b1894a67fbbea27302c4292bce67a80d9d9dacb), built by XRC111/unixnu-fuxi at ed31173 (only ci/boot-image-recipient.pem replaced), decrypted with the owner's key and verified against boot.json before booting; second unit (8 GiB, HyperOS 4.0.0.12)</code>. Revision: `ed31173e88e730e37e93aa8ec30f59f3602d7e76`.

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- The panic screen of the payload \(panic\_screen = true\) while no display driver runs.

### Configuration {#diagnostics-configuration}

- fuxi-touch-panic=1 ends the boot with a panic whose message is the probe's four diagnostic rows; the rows are also printed to the kernel log at each stage.

### Procedure {#diagnostics-procedure}

- Photograph the panic screen and compare the FTS rows with fuxi\_touch\_panel\_porting.md section 7.2.
- On a boot with sheng-smp=1 also transcribe the two SMP rows \(fuxi\_touch\_panel\_porting.md section 7.2\).
- Several images per sitting: after photographing a report the owner holds power and volume down, and the next image is booted from fastboot; the photographs are sent together.

### Development findings {#diagnostics-findings}

- The other fuxi ports read their results from panic screen photographs as well.
- The DEBUG firmware prints its log on the panel before the handoff \(matejkoo217/uefi-fuxi\), the only console before the touch report.
- The earlier ci/ scripts compiled the probe inside a UniXNU-sheng build; the fuxi kernel build replaces them.
- ci/check-boot-image.py checks a decrypted image before fastboot boot against boot.json, board.toml and the firmware checkout: container and load addresses, the shim header, the firmware volume, the payload files, the ADT root and /chosen values, and the boot arguments.
- The panic screen draws through the kernel's frame buffer mapping in vinfo, which initialize\_screen sets at the end of PE\_create\_console, so a panic before that leaves the panel as it was. A reset probe cannot tell its own reset from one caused by the code it wraps.
- The entry probe bands work on this panel: DarwinBoot's green band and the probe's blue and magenta bands appear in order, each 1/16 of the screen height, so the probe's use of the boot-args video geometry is right for fuxi.
- ci/decrypt-boot-image.sh also decrypts the kernel \(kernel.macho.gz.enc\) when the artifact carries it.
- ci/check-pmgr-bridge.py reads the prelinked kernel without tools \(Mach-O segments and symbol table in Python\); with --contract-only it checks only the AMFI -&gt; PMGR contract, which passes on the e901139 kernel.
- The panic screen draws the touch report on fuxi: the probe's four rows, the panic frames and the page counters, below the green and blue bands \(it paints over the magenta band\).
- With sheng-smp=1 the touch report ends with two SMP rows \(package/FuxiTouchProbe.cpp smpText\) built from ArmCpu's secondary-core variables, which the probe references weakly as it does armcpu\_spi\_attach \(no rows without ArmCpu\); without sheng-smp the message is as before. Locally the rows compile without warnings under the probe's -Wall -Wextra -Werror \(clang 21, arm64-apple-ios17\), and every ArmCpu symbol is a weak reference; the CI kernel build is the check that counts.
- The SMP rows read on the panel \(s2-smp, s3-selfipi\). ArmCpu increments its shared IPI totals from several cores without atomics: in s3-selfipi the per-core counts add up to 85 while the total taken reads 84, so the per-core counts are the ones to use.
- ci/check-hid-bindings.py checks the HID bindings in the prelinked kernel: the IOHIDFamily instructions UniXNU pins, getMetaClass's metaclass, IOHIDDevice's 207-slot vtable with its 56 own slots at the bound addresses, and NativeHidInput's vtable, of which only its ten own slots may differ; --contract-only checks the family alone. With fuxi-touch-hid=1 the touch report ends with a HID row \(FuxiHidProbe.cpp fuxi\_hid\_row\), and the run ends only at a lift after the HID start has settled \(device and event driver up, a step failed, or 20 s\), so an early tap needs a second one.
- The touch report ends with a SYS row once a root is mounted \(package/FuxiSysProbe.cpp fuxi\_sys\_row\): the root's filesystem type and the device it came from, the first six processes by pid with their names, and the number of processes. ci/check-ram-block-bindings.py checks the RAM block bindings after the link, as check-hid-bindings.py does for HID.
- With HID requested, a tap before the HID start settles does not end the run, so the owner has to tap again after about 20 s: in h1-hid the only tap came early and the root device wait ended the boot first.
- The SYS row reads on the panel \(r3-ramblock\): the root's filesystem and device, the first processes by pid with their names \(cut at 16 characters, as proc\_name gives them\) and their number.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- Device records are panel photographs, transcribed in evidence/2026-11-02-first-boot.md; the photographs stay with the owner. No kernel log is kept: there is no serial console, and the ADT has no /pram node, so no panic region survives the reset.

### Next action {#diagnostics-next_action}

- Replace the panel photographs with a kernel log once a storage or USB path exists.

### Evidence {#diagnostics-evidence}

- `source`: [Panic report and kernel log rows](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/package/FuxiTouchProbe.cpp)
- `device`: [Panel photograph: green, blue and magenta bands, then the end of the firmware log; no kernel text or panic screen; no USB device for 2.5 min](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41273003819)
  Command: <code>fastboot boot boot.img</code>. Revision: `2bbd3993e97081db16d8ecc00c58c78f53200b8e`.
- `host`: [The image artifact decrypts with the owner's key \(sha256 matches boot.img.sha256\) and every check passes; a tampered boot.json fails two checks](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41273003819)
  Command: <code>bash ci/decrypt-boot-image.sh &lt;key&gt; &lt;artifact&gt;; python3 ci/check-boot-image.py boot.img boot.json ../uefi-fuxi</code>. Revision: `2bbd3993e97081db16d8ecc00c58c78f53200b8e`.
- `device`: [Reset probes located the two stops \(table in the evidence file\); the panic screen shows the touch report](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of 22 reset-probe images and the run 41372182658 and 41378843724 images</code>. Revision: `e90113974b1186120e4eb4c3f77bfb8d909934bf`.
- `device`: [The panic screen shows the two SMP rows after the four FTS rows, followed by the source line, the frames and the page counters](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image s2-smp (SHA-256 6ca28d294bb2b318): sheng-smp=1 armcpu-spi-ipi=1 armcpu-diagnostics=1 fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `680a818ff5efbd920d03dbedd87963d5c6116fbc`.
- `host`: [IOHIDFamily contract: instructions, metaclass, 207-slot vtable and IOService bindings as pinned](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/ci/check-hid-bindings.py)
  Command: <code>python3 ci/check-hid-bindings.py &lt;prelinked kernel of run 41419783238&gt; --contract-only</code>. Revision: `680a818ff5efbd920d03dbedd87963d5c6116fbc`.
- `host`: [The HID archive, its bindings and FuxiHidProbe.cpp link; the only undefined symbol is \_native\_buttons\_set\_sink, NativeHidInput's weak import for the combined device's buttons, which a static kernel link still needs defined. FuxiHidProbe.cpp now defines it and never calls the sink.](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41437861526)
  Command: <code>CI build of the kernel (run 41437861526)</code>. Revision: `9a04dd78c087b9a7e5a3a87452e9149603e99107`.
- `host`: [IOStorageFamily contract: instructions, IOService bindings, metaclass and 190-slot vtable as pinned](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/ci/check-ram-block-bindings.py)
  Command: <code>python3 ci/check-ram-block-bindings.py &lt;prelinked kernel of run 41439604891&gt; --contract-only</code>. Revision: `99ddb33136e2183ec2604e3ca5013ca685987d5c`.
- `device`: [Failed to mount root device: the tap came before the HID start settled, and the root wait ran out before another](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image h1-hid (SHA-256 fcc0fd7fc4d10f8f): sheng-smp=1 armcpu-spi-ipi=1 armcpu-self-ipi=1 fuxi-touch=4 fuxi-touch-hid=1 fuxi-touch-panic=2</code>. Revision: `22579b483fd9f982aef8883f14932208a7953700`.
- `device`: [SYS root apfs /dev/disk1s1 1:launchd 3:restored\_externa 4:mount\_tmpfs n3: the restore ramdisk's user space runs](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image r3-ramblock (SHA-256 cd5a110268c79ce7): fuxi-touch=4 fuxi-touch-panic=2 rd=md0-ramblock, packed restore ramdisk, restore trust cache, root_match_volume_uuid 9071148B-B025-402D-AD7A-48464D8B5FFF</code>. Revision: `11db5c00e84246681b9c9c06582d4eb31fb6ae26`.
- `device`: [Panic screen photograph transcribed in evidence/2026-11-13-first-boot.md: the full report \(four FTS rows, two SMP rows, HID row, SYS row, frames, page counters\) drawn below the green and blue bands, over the magenta band](https://github.com/XRC111/unixnu-fuxi/blob/7fd39c412daa00f9ad6b90d6c3d0cbef36ce2eb0/evidence/2026-11-13-first-boot.md)
  Command: <code>fastboot boot of the run 43220330720 image (SHA-256 f4813a48...) on the second unit (8 GiB, HyperOS 4.0.0.12)</code>. Revision: `ed31173e88e730e37e93aa8ec30f59f3602d7e76`.

</div>
