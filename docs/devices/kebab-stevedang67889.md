# OnePlus 8T \(stevedang67889\) \(chizuki67889\)

[chizuki67889/UniXNU-kebab](https://github.com/chizuki67889/UniXNU-kebab)

<div v-pre>

OnePlus 8T \(KB2000\). Firmware, boot menu, payload, DarwinBoot and UFS are verified on hardware. The normal-firmware image now boots to SpringBoard and is stable: the firmware live-UFS-link/SMMU fix is in uefi-kebab 09f91d4; the 16 KiB XNU kernel includes the ArmCpu IPI/display fix \(armcpu-spi-ipi=0\), the launchd disabled policy \(thermalmonitord/CommCenter\) and the panic-restart filter. The formerly open 3m37 reset is resolved; the final image analysis/16k-normal-fw-noreset-3edcb524-boot.img ran for over ten minutes without reset. IOWatchdog remains in service and the old watchdogd SIGTRAP experiment is historical. GPU/Metal, physical touch, Wi-Fi, audio and cellular remain missing. AppleKeyStoreState 25b0619 compatibility is handled; the final kernel is d0787ff9.... The last fix was verified on hardware on 2026-12-29.

Source record: [porting.toml](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/porting.toml), `a521d66f3bd7d9ce161fe38189bffc1132593551`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `device-verified` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |
| [cellular](#cellular) | `planned` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `AppleKeyStoreState`, `ShengUfs`, `RamBlock`, `GopFramebuffer`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- UniXNU format 2 device repository \(main\)
- UniXNU-sm8250-common SoC feed pinned in feeds.toml
- iPad7,1 17.7.11 21H461 donor IPSW

### Configuration {#configuration-configuration}

- board.toml schema\_version = 2
- components include ArmDTPlatform, ArmCpu, SoftwareAES, XnuPrelink and DarwinBoot
- kernel.prelink slide -0x1000000 against kernelcache f18b4df865405f2a287b84977d7aca745e056d656d9fc9df1662970ce2969de7
- kernel archives add build-arm-driver.py ArmDTPlatform and ArmCpu

### Procedure {#configuration-procedure}

- Clone UniXNU, UniXNU-kebab and UniXNU-sm8250-common as siblings
- Run ./unixnu fetch and ./unixnu defconfig kebab\_defconfig
- ./unixnu status --json reports the resolved pins

### Development findings {#configuration-findings}

- The 2026-12-23 sync pins upstream UniXNU \`6a8a3639b16b2bae452034e3701b03d8d9a4b111\` and \`uefi-kebab\` \`f3411f30e3674babe880b6a58a1402ee045d22dd\`; the local framework fork is \`2bcdaf2191b7b7d8296e4cbf5d6e30871937b1e7\` \(upstream merged, plus the Linux host fixes and the v2 boot-image dtb fix\). The fork carries the kebab platform, initrd handoff, SEC HOB, UFS PHY, Mu\_Basecore patch and the vendor UFSDxe experiment.
- 2026-12-19 hardware test: with the handset live device tree \(787,882 B, sha256 8ba6ed34...\) as the boot image firmware FDT, the new kernel + 3 MiB FD + uefi-chunks ramdisk image \(v-olddtb.img sha256 65d43b4e...\) reaches the UniXNU menu with the xnu entry. The same image with the 1,837-byte format-2 hardware.dtb \(format2-boot.img sha256 da0cf4d7...\) returns to fastboot; a build with the Mu-Silicium kebab tree \(912,906 B, sha256 1ec75ba9...\) also returns to fastboot. The boot image firmware FDT is a separate input from the ADT tree.
- The hardware tree follows format 2: \`dts/kebab.dts\` \(1.3 KiB\) includes \`UniXNU-sm8250-common/dts/sm8250.dtsi\` \(eight CPUs, PSCI, GICv3 at 0x17A00000/0x17A60000, UFS host at 0x01D84000\) and keeps the board model/compatible, the memory window \(0x80000000 + 0xC0000000\) and \`cont\_splash\_region@9c000000\`. \`\[payload.adt\]\` holds only the seed inputs and the DarwinBoot window; the common ADT generator builds the ADT from the compiled tree, the OS profile identity \(iPad7,1/J120/J120AP and the chosen certificate keys\) and the board \`\[adt.product\]\`/\`\[adt.buttons\]\`/\`\[adt.chosen\]\`/\`\[adt.defaults\]\` tables. The device ADT tool is removed.
- The repository carries the official packaging workflow \`.github/workflows/package.yml\` \(manual dispatch on \`macos-26\`, the seed in the \`UNIXNU\_UNIQUE\_CHIP\_ID\` secret, the UniXNU and uefi-kebab checkouts beside the device repository, the \`unixnu-bootimg-dtb.patch\` applied to the UniXNU checkout, artifacts \`boot.img\`, \`payload.img\`, \`kernel.macho\` and \`package.manifest.json\`\). \`\[package.defconfig\]\` maps the OS profile to \`kebab\_defconfig\`; \`\[firmware\] submodules\` lists the Mu-Silicium submodules the board needs; \`local.toml.example\` follows the template form; \`proprietary-files.txt\` carries the SHA-256 of every listed input. The SoC feed is pinned to the reviewed \`UniXNU-sm8250-common\` commit \`6ad591d2\` \(the kits directory and README build/verification sections\), and \`unixnu.lock\` records the same commit; \`unixnu.lock\` is owned by this area together with \`feeds.toml\`.
- The 2026-12-19 sync moved the framework to upstream UniXNU \`main\` \`d85c45e84d3f24dda380e03fcc55a92b5a17f526\` \(the fork was fast-forwarded to it\) and the firmware fork to \`fe6fb2bf281cf641c2860afb0919361c9ab998f0\` \(Mu-Silicium \`main\` \`01ab3b326166a2f04d505b655bea8e755560a3b2\` merged\). The framework pins ArmCpu \`1e2da726\`, ArmDTPlatform \`e8bd8d5\`, DarwinBoot \`f4fda813\`, XnuPrelink \`6f4a567b\` and the other component revisions in \`components.toml\`. \`docs/patches/darwinboot-kebab.patch\` is rebased to DarwinBoot \`f4fda813\` \(upstream now retries \`GetMap\` 16 times; the patch keeps the DRAM-base \`AllocateWindow\` preference and the 16 \`ExitBootServices\` retries\). \`docs/patches/unixnu-bootimg-dtb.patch\` still applies to the unchanged \`scripts/unixnu/bootimg.py\` because upstream main only appends the device tree to the kernel while the 8T ABL requires the header dtb field.
- The firmware step resolves its board patches from the firmware checkout: \`board.toml\` \`\[firmware\] patches\` applies \`Resources/MuPatches/mu-basecore-kebab.patch\` from \`uefi-kebab\` to the \`&\#123;edk2&\#125;\` \(Mu\_Basecore\) feed checkout before the build and reverts it afterwards. The \`Binaries/kebab\` files are published by upstream \`Project-Silicium/Device-Binaries\` \(the \`Binaries\` submodule\), not by this repository. \`.gitattributes\` marks \`\*.patch\` as binary \(\`-text\`\) so the CRLF context lines survive the commit and \`git apply\` still matches the CRLF edk2 files. \`\[bootimg\] dtb = "../device-tree/firmware.dtb"\` names the firmware FDT that the preflight copies from \`.cache/firmware/live.dtb\` after the SHA-256 check; \`dts/kebab.dts\` feeds only the common ADT generator.
- Until 2026-12-14 the firmware step needed the payload region to exist before EDK II resolved it: \`scripts/kebab-firmware-preflight.py\` wrote \`kebab-payload-mbr.img\` into the firmware workspace and the FDF mapped it at \`0x00300000\`. That path is retired: the payload is the boot image Android ramdisk published by \`UniXNURamDiskDxe\`, the FD is the 3 MiB FVMAIN only, and the preflight stages the firmware FDT from .cache/firmware/live.dtb and applies the DarwinBoot patch. The old obstacles \(no FFS file for 64 MiB, RamDiskDxe refusing the buffer, an MBR wrapper for PartitionDxe\) no longer apply.
- The format 2 builder exports an arm-io child only for device tree nodes that carry a unixnu,adt-name property, so an untagged tree yields an empty arm-io and the kernel has no interrupt controller.
- The boot image firmware FDT must be the handset own live device tree; the Mu-Silicium kebab tree now contains cont\_splash\_region@9c000000 and its alias, but a boot image built with it still returns to fastboot, so it is not used. The format-2 dts/kebab.dts is the ADT tree and is not appended to the boot image.
- Two inputs are not in any repository and must be captured per handset: the live device tree from /sys/firmware/fdt \(now the boot image firmware FDT, kept at .cache/firmware/live.dtb and read by the preflight\) and the donor IPSW members; proprietary-files.txt names them with hashes and consumers.
- Every change to a file an area owns has to update that area findings or evidence in the same commit; the catalog workflow fails otherwise and names the path.
- The device summary is what the generated page shows first, so it has to name the current stage rather than the first blocker found.
- The README and AGENTS status tables name the 2026-12-23 UFSDxe/host-list state and link docs/bring-up.md; they are updated with each hardware result.
- The shared ADT generator gained platform\_node\(\) for nested \[adt.\*\] nodes and reads unixnu,cluster-type \(E or P\) from a cpu node, so kebab's 1+3+4 clusters can be described without a device-side patch.
- The ADT generator emits a plain phandle property, while IOKit registers and looks up AAPL,phandle. Until the generator maps one to the other, no device tree node is reachable by phandle inside XNU.
- The board device\_tree \(dts/kebab.dts + sm8250.dtsi\) is the ADT source only; \[bootimg\] dtb names the separate firmware FDT ../device-tree/firmware.dtb, which the firmware preflight copies from the handset live tree at .cache/firmware/live.dtb after the SHA-256 check \(proprietary-files.txt; .cache/ is ignored and the build tree links it\).
- 2026-12-19 device test: the 2026-12-19 build boot.img \(sha f42cf528...\) with the handset live firmware FDT reaches the UniXNU menu on the KB2000 and its xnu entry launches the source-built kernel \(2d093b3c\) with XNU log output; the kernel reaches bsd\_init and vfs\_mountroot and loops on the UFS root \(KEBAB UFS: root unavailable: 22; bdswp: open failed 19 for dev 0x6000000; vfs\_mountroot: can't setup bdevp; cannot mount root, error = 19\); no panic is visible. Screenshot sha256 651f78c3....
- 2026-12-19 UEFI-stack/normal-path test: the default boot args now select the normal UTRL path \(no diagnostic flags, no kebabgcc, kebabfwlogfull=1\). With the UEFI stack firmware and kernel 251b7a17 the xnu entry still ends at KEBAB UFS: MARK\_PRE ringing slot 0 and the handset drops to 900E; stack binding/read is unconfirmed.
- 2026-12-20 upstream sync: the package workflow pins upstream UniXNU main f10b5e9b94ddc22e310d7289b1186e2e74b65da6 \(was d85c45e8...\) and uefi-kebab b271003aee0fed5895e68e5970793c1e9b53c1c4 \(was 35b4ab2\). Components move to ArmCpu 13a27d44, DarwinBoot 28bf7ae and XnuPrelink 53ff597; docs/patches/unixnu-bootimg-dtb.patch is rebased to f10b5e9 and docs/patches/darwinboot-kebab.patch still applies to 28bf7ae. The local framework fork chizuki67889/UniXNU is at 389c87d \(upstream f10b5e9 merged with the fork docs commits and the Linux host build fixes\). README, AGENTS and docs/patches/README.md are updated to these pins and the 2026-12-20 UFS status.
- 2026-12-20: docs/patches/mu-basecore-kebab.patch was refreshed to match the build-applied copy in uefi-kebab b271003 \(adds the \[KUFSERR\]/\[KUFSOK\] UFS diagnostics\).
- 2026-12-22 upstream sync: the package workflow pins upstream UniXNU 484b8a6 and uefi-kebab a707a02; the local framework fork is 745b26d. The merged gitlinks carry XnuPrelink c9082c97 and AppleKeyStoreState f08daaa; ArmCpu 13a27d44, ArmDTPlatform e8bd8d5 and DarwinBoot 28bf7ae are unchanged. docs/patches/unixnu-bootimg-dtb.patch still applies to upstream 484b8a6 and docs/patches/darwinboot-kebab.patch still applies to DarwinBoot 28bf7ae. feeds.toml and unixnu.lock override the edk2 feed from cfb93724 to mu\_basecore e6a6ed8 because Mu-Silicium's Common/Mu needs DEVICE\_STATE\_PLATFORM\_MODE\_8/9/10; the first synced firmware build failed in ColorBarDisplayDeviceStateLib.c and the build with e6a6ed8 produced FD c482a4ca. docs/patches/mu-basecore-kebab.patch is rebased to e6a6ed8 and the UEFI UFS-stack diagnostics were removed.
- 2026-12-22 boot configuration: board.toml/package/unixnu.toml keep kebabgcc=1 and add kebabbcm=1 for the kernel RPMh BCM vote; kebab233a is removed. The low-DMA parse fix exposed the device-mapped bzero/dc zva fault, and IDR2=0x5111 shows the ordinary DMA address is within the 36-bit SMMU range.
- 2026-12-22 kerneltest10: the kernel selected TCS1 \(TCS0 ctrl 0x1010000, cmden 0x3; TCS1 ctrl 0x10000, status 0x1, cmden 0x0\), left IRQ\_ENABLE at 0x1, and completed all six RPMh BCM votes \(SN7/SN0/SH0/MC0/ACV/SN11 done 1 cmdst 0x10101 status 0x1\). The first NOP still printed NOP\_WR DBR 0x1 and no line followed; the operator confirmed there is no NOP\_DONE or timeout. The DTB has two UFS bus paths, matching Linux ufs-ddr and cpu-ufs; the kernel voted ufs-ddr plus SN11 but not SH4/CN0 and used max/max for ACV.
- 2026-12-22 kerneltest11: the added cpu-ufs BCMs SH4/CN0 and ACV enable-mask encoding completed \(SH4/CN0 done 1; ACV value 0x60000008\). The first NOP still ended at NOP\_WR DBR 0x1 with no line below. The flash state now matches both Linux UFS paths; the remaining differences are host/request-list details \(both list bases, CFG2/clk\_req writes, BCM votes, AH8 idle timer, TUR-first\).
- 2026-12-23 host-state experiment: board.toml and package/unixnu.toml use \`kebabsmmu=0 kebabclkreq=0\` with no \`kebabbcm\`; the kernel always installs UTRLBA and UTMRLBA, clears the AH8 idle timer \(0x18=0\) and exposes \`kebabsmmu\`, \`kebabclkreq\` and \`kebabnonop\`. kerneltest14 \(kernel 45ada596, boot 51c9a076, FD 9cee0e4d\) read back both list bases as 0x206f30000/0x206f33000, showed ah8timer 0, kept the SMMU bypass mapping on with CFG2/BCM off, and still ended at NOP\_WR DBR 0x1. The 2026-12-23 firmware fork f3411f3 re-enables the vendor UFSDxe; TzDxeLA/PILDxe stay unbuilt after the kerneltest12 black screen.
- 2026-12-23 upstream sync: merged upstream UniXNU 6a8a363 \(optional extra ADT nodes, device: script paths, strictly opt-in device hooks, ArmDTPlatform 8491e98, XnuPrelink 0ac4483\) into the fork 2bcdaf2. The device configuration is unchanged; the package workflow pins upstream 6a8a363 and the bootimg dtb patch is rebased to it for header version 2 with append\_dtb.
- 2026-12-24 upstream sync: merged upstream UniXNU 0c125dc \(GopFramebuffer 06b3fbf for the 4-layer DPU frontend and ABI v2\) into the fork 46537e3. The device configuration is unchanged; docs/patches/unixnu-bootimg-dtb.patch still applies unchanged because scripts/unixnu/bootimg.py did not move.
- 2026-12-28 native 16K: CONFIG\_XNU\_ARM64\_16K\_PAGES=y in kebab\_defconfig and .config, prelink --page-size 16384, kernel.json page\_size 16384, boot log vm\_page\_bootstrap 191827 free pages. The source build reaches Data/SystemOS and SpringBoard. SMP=1 reports running=7 started=7/7.
- 2026-12-28 upstream sync: local UniXNU main a85ca9c merges fork/main 9b2aa09 and upstream origin/main 45d3308; submodules ArmCpu 3c8744fc, ArmDTPlatform 8491e986, DarwinBoot e27fa7b0, GopFramebuffer 9c23b508, NativeMetal 19d7e705 and AppleKeyStoreState 25b0619f were updated. uefi-kebab 236f272 already contains Mu-Silicium afbb34f and had no newer upstream. The hardware images were built before this sync.
- The board now has 44 active XNU patches covering native 16K, display/GOP, watchdog/bootstatus, Cryptex/PlugInKit, skip-setup, HID unlock, the panic-restart filter and launchd disabled policy, and the earlier UFS/USB work. New board sources include GopFramebufferR20, NativeLegacyDisplay, AppleKeyStoreState/key-events, SmGopDisplay, NativeHidInput/Sm8250TouchHid, SmUfsBootStatus and SmUfsWatchdog.
- 2026-12-29: upstream docs refresh 71222d6 \(kebab record 8a80469\) merged into local main 5253189. The AppleKeyStoreState submodule is 25b0619 while upstream components.toml still records f08daaa; NativeKeyStoreEvents.cpp changed from b639d5c0... to c12a09fb.... build-sm8250-key-events.py was updated and the kernel rebuilt successfully \(a1914227344dbc25a96da38dd7d99941d63440c7b63847c15261c0ec96cfd6f5, build log analysis/build-16k-upstream-sync-kernel-20261229.log\).

### Completion criteria {#configuration-completion}

- Every source pin resolves and the selected components have records; unixnu status reports the intended overrides.

### Current limits {#configuration-limits}

- The 2026-12-29 kernel rebuilt successfully with the synced AppleKeyStoreState 25b0619 and other upstream components; no new payload or boot image has been built or flashed.
- 2026-12-29 final: uefi-kebab 09f91d4 carries the normal-firmware UFS live-link fix; the board passes armcpu-spi-ipi=0 and the payload includes both the trust cache and Data seed. The 44-patch XNU series includes the panic-restart filter and launchd disabled policy. The final image analysis/16k-normal-fw-noreset-3edcb524-boot.img \(kernel d0787ff9..., firmware FD 267c9dfd...\) reached SpringBoard and ran for over ten minutes without reset; the delayed automatic reset is resolved.

### Next action {#configuration-next_action}

- Use analysis/16k-normal-fw-noreset-3edcb524-boot.img and kernel d0787ff9... as the current known-good baseline and validate future changes against it.
- Keep --trust-cache and --data-ramdisk in payload builds and armcpu-spi-ipi=0 in the boot arguments.

### Evidence {#configuration-evidence}

- `source`: [Format 2 board description with the SM8250 SoC feed and the five components above.](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/board.toml)
- `source`: [Thirteen areas with measured facts; python3 scripts/porting-record.py check --device ../UniXNU-kebab passes.](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/porting.toml)
- `device`: [The UEFI-stack diagnostic image \(boot.img fda9930..., kernel 2d093b3c...\) and the normal UTRL image \(boot.img f40dfe76..., kernel 251b7a17...\) boot the UniXNU menu; selecting xnu ends at MARK\_231\_PRE / MARK\_PRE followed by a 900E crash port. The UEFI stack binding/read success is unconfirmed.](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/docs/bring-up.md)
  Command: <code>fastboot flash boot_a out/kebab/ipados-17.7.11-21H461/kebab/boot/boot.img; fastboot reboot</code>. Revision: `f2e686a985e3531c03a934f3cbe554223993e732`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Mu-Silicium Platforms/OnePlus/kebabPkg
- Phone's own live device tree as the boot image DTB
- boot\_a, 96 MiB, header v2 with 4096-byte pages

### Configuration {#firmware-configuration}

- FD\_BASE 0x9FC00000, FD\_SIZE 0x4600000 \(3 MiB firmware volume plus a raw payload region at 0x00300000\)
- UFSDxe removed from DXE.inc; SEC disables the APSS watchdog at 0x17C10008
- ScmDxeLA and SdccDxe are included; TzDxeLA is commented out
- Framebuffer PCDs 1080x2400x32
- unixnu bootimg passes the live DTB; ABL refuses images without the splash region node

### Procedure {#firmware-procedure}

- Build firmware with ./unixnu build firmware -D ../UniXNU-kebab --uefi &lt;Mu-Silicium&gt;
- ./unixnu bootimg -D ../UniXNU-kebab --uefi &lt;Mu-Silicium&gt; --fd &lt;SILICIUM\_UEFI.fd&gt; --dtb &lt;live.dtb&gt; --ramdisk none
- fastboot flash boot\_a &lt;image&gt;; fastboot reboot

### Development findings {#firmware-findings}

- The payload moved to the standard initrd handoff: the FD is the 3 MiB FVMAIN only \(\`Resources/Configs/kebab.toml\` \`\[uefi\_fd\] size = 0x300000\`, matching the \`UEFI FD\` entry of \`MemoryMapLib\`\), and the payload FAT image is the boot image's Android ramdisk. \`UniXNURamDiskDxe\` publishes it from \`/chosen/linux,initrd-start\`; the SEC publishes the entry-argument HOB \(\`DAEE82E6-8090-4E72-BFB9-78C13CD4E359\`\) with the firmware FDT address, and its FD/stack cache maintenance is write-back-invalidate so the stored pointer survives. \`KebabRamDisk\` and the FDF payload region are removed.
- The 2026-12-19 sync moved the framework to upstream UniXNU \`main\` \`d85c45e84d3f24dda380e03fcc55a92b5a17f526\` \(the fork was fast-forwarded to it\) and the firmware fork to \`fe6fb2bf281cf641c2860afb0919361c9ab998f0\` \(Mu-Silicium \`main\` \`01ab3b326166a2f04d505b655bea8e755560a3b2\` merged\). The framework pins ArmCpu \`1e2da726\`, ArmDTPlatform \`e8bd8d5\`, DarwinBoot \`f4fda813\`, XnuPrelink \`6f4a567b\` and the other component revisions in \`components.toml\`. \`docs/patches/darwinboot-kebab.patch\` is rebased to DarwinBoot \`f4fda813\` \(upstream now retries \`GetMap\` 16 times; the patch keeps the DRAM-base \`AllocateWindow\` preference and the 16 \`ExitBootServices\` retries\). \`docs/patches/unixnu-bootimg-dtb.patch\` still applies to the unchanged \`scripts/unixnu/bootimg.py\` because upstream main only appends the device tree to the kernel while the 8T ABL requires the header dtb field.
- The Mu\_Basecore fixes the kebab boot needs are published as \`Resources/MuPatches/mu-basecore-kebab.patch\` in \`uefi-kebab\`: the ExitBootServices notification guard, the EBS checkpoint marks, the \`LockCapsuleInterface\` early return and the RamDisk.asl removal. A clean checkout plus that patch reproduces the firmware the phone runs. \`.gitattributes\` marks \`\*.patch\` as binary \(\`-text\`\) so the CRLF context lines survive the commit and \`git apply\` still matches the CRLF edk2 files.
- ABL hands the framebuffer over only when the boot image carries the phone's own device tree; the tree shipped with Mu-Silicium has no cont\_splash\_region@9c000000 and the panel stays black.
- A payload file inside the firmware volume is impossible: the FFS size field is 24 bits, so the 64 MiB payload is a raw FDF region instead.
- FrameBufferSerialPortLib handled newline and carriage return but ignored form feed, so DarwinBoot's clear screen did nothing and the left half of every log line was cut off.
- The payload builder injects the nodes XNU looks up by property \(gic with interrupt-controller master, a one-cell redistributor stride, virtual-timer-intid, a timer node, pram and the panic log size\); without them the kernel stops before PE\_init\_platform returns.
- KebabBootLog reads the 32 checkpoint bytes at 0xB9000010, prints the set list and clears the flags; CacheMaintenanceLib flushes the clear.
- The current firmware has SCM and SDCC but no UFS block device: UFSDxe is removed for the vendor assert, TzDxeLA is disabled and SdccDxe does not replace UFS.
- The 2026-12-19 upstream sync moved DarwinBoot from 59fcf5d to f4fda813. Upstream now retries GetMap 16 times and provides /chosen/darwinboot-memory-floor with the excluded-range window for macOS 27 profiles; the iPadOS 17 profile has no excluded-range window, so docs/patches/darwinboot-kebab.patch stays and was rebased \(DRAM-base AllocateWindow preference, 16 ExitBootServices retries\).
- The firmware preflight now also stages the boot image firmware FDT: it checks .cache/firmware/live.dtb against the sha256 in proprietary-files.txt and copies it to device-tree/firmware.dtb \(board \[bootimg\] dtb\). The Mu-Silicium kebab tree returns to fastboot as the boot image DTB.
- 2026-12-19 host build: the firmware step initialized the Mu-Silicium submodules at the synced pins, the rebased DarwinBoot patch applied, the preflight staged device-tree/firmware.dtb \(sha 8ba6ed34...\), and the EDK II build produced SILICIUM\_UEFI.fd sha 35b0360f... \(boot.json fd\_sha256\).
- 2026-12-19 device test: the firmware reaches the UniXNU menu with the staged live firmware FDT \(sha 8ba6ed34...\) and the xnu entry launches the kernel \(2d093b3c\); XNU log output appears on the panel. The the kernel reaches bsd\_init and vfs\_mountroot and loops on the UFS root \(KEBAB UFS: root unavailable: 22; bdswp: open failed 19 for dev 0x6000000; vfs\_mountroot: can't setup bdevp; cannot mount root, error = 19\); no panic is visible. Screenshot sha256 651f78c3....
- 2026-12-19 UEFI UFS stack: firmware fork 35b4ab2 adds QcomUfsDxe \(from GFander/kebab-UEFI\) and builds EDK2 UfsPassThruDxe/ScsiBusDxe/ScsiDiskDxe, with the failing vendor UFSDxe removed. FVMAIN.inf includes the stack; the menu boots, but the stack own bind/read success is unconfirmed and XNU still stops at MARK\_PRE -&gt; 900E.
- 2026-12-20 sync and diagnostics: uefi-kebab b271003 merges Mu-Silicium upstream 08e225d and carries QcomUfsDxe SkipLinkStartup=TRUE plus \[KUFSERR\]/\[KUFSOK\] milestone prints in Resources/MuPatches/mu-basecore-kebab.patch. Hardware: the stack installs and binds through platform callback phase 2; DME\_LINKSTARTUP completes UCCS but returns UIC result 0x1 \(FAILURE\) while HCS reports DP; adopting the existing link drops to 900E in the UEFI stage. The menu still boots.
- 2026-12-20: the docs/patches/mu-basecore-kebab.patch copy was refreshed from uefi-kebab b271003 so the reference in docs/patches/README.md matches the patch the build applies \(the copy had not been updated since 2026-12-14\).
- 2026-12-22 sync and build: Mu-Silicium upstream 96d84de merged as uefi-kebab a707a02. The kebab DSC/FDF no longer build QcomUfsDxe or EDK2 UfsPassThruDxe/ScsiBusDxe/ScsiDiskDxe; QcomUfsDxe is source-only and vendor UFSDxe stays disabled. KebabUfsClockDxe maps 0x0e0/0x4e0 through bypass context banks. Resources/MuPatches/mu-basecore-kebab.patch was rebased to Mu\_Basecore e6a6ed8 and the UFS diagnostics were removed; the Event.c group-event hunk is upstream. The device feeds.toml overrides edk2 to e6a6ed8; after supplying libuuid headers locally for BaseTools, the firmware built as FD c482a4ca. That FD has not been re-flashed.
- 2026-12-22 kerneltest9/kerneltest10 used firmware FD c482a4ca \(uefi-kebab a707a02\). The synced firmware reaches the kernel and lets all six RPMh BCM votes complete; the first UFS command still leaves DBR 0x1, so the remaining gap is in the kernel/interconnect/UFS data path, not the removed UEFI stack or the firmware PHY bring-up.
- 2026-12-22 kerneltest11 used firmware FD c482a4ca; all eight RPMh BCM votes completed, but the first UFS fetch still stalls. The remaining work is kernel host/list state, not the firmware stack or PHY supply.
- 2026-12-23 firmware direction: the vendor UFSDxe is re-enabled in uefi-kebab f3411f3. The UFSDxe-only FD 9cee0e4d reaches the kernel and exposes a host/SMMU/task-list baseline, whereas FD ab773f91 with TzDxeLA/PILDxe black-screened before the menu. The device boot args now skip the kernel SMMU mapping and CFG2 writes and leave BCM off; the first NOP still ends at DBR 0x1.
- 2026-12-23 sync: the vendor UFSDxe remains enabled in f3411f3; no new firmware upstream commits since 96d84de. The boot-image dtb patch is rebased to UniXNU 6a8a363 \(header version 2 with append\_dtb\).
- 2026-12-29: uefi-kebab 09f91d4 fixes normal-firmware UFS. KebabUfsClockDxe checks GDSC/AXI/AHB/HCE/HCS and skips RCG/PHY reset on a live link, leaving the SMMU mapping in place with the corrected 0x068/0x070 TLB flush. Normal FD 267c9dfd... reaches UFS root and userland; payload builds must include the trust cache and Data seed.

### Completion criteria {#firmware-completion}

- Firmware boots from boot\_a, the menu is rendered on the panel, the keys navigate it and the log is readable.

### Current limits {#firmware-limits}

- USB CDC-ACM console works, and the panel/firmware ring remain available. Normal firmware FD 267c9dfd... with uefi-kebab 09f91d4 reaches the kernel's UFS root and userland; the old first-fetch blocker is historical.
- Vendor UFSDxe is enabled and TzDxeLA/PILDxe are unbuilt. KebabUfsClockDxe preserves a live link \(skips RCG/PHY and refreshes the SMMU mapping\), so the normal firmware works with the kernel UFS path.

### Next action {#firmware-next_action}

- Keep uefi-kebab 09f91d4 and the live-link guard; do not reintroduce the old UFS stack experiments without new evidence.
- Keep the panel/firmware ring and USB CDC-ACM transports, and preserve the corrected SMMU TLB flush.

### Evidence {#firmware-evidence}

- `device`: [UniXNU menu on the KB2000 panel listing the payload entry, keys working, full firmware and DarwinBoot log readable.](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/docs/bring-up.md)
  Command: <code>fastboot flash boot_a out/darwin-boot.img; fastboot reboot</code>. Revision: `97f6fea12dae49a1bbc30ccd22c098b82b97dbe4`.
- `host`: [Firmware built with the rebased DarwinBoot patch and the staged live firmware FDT; SILICIUM\_UEFI.fd sha256 35b0360fea601c651cc040b585ccc951dbcc99698039e7f8d6e3581fe92ebfb3 \(boot.json fd\_sha256\).](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/docs/bring-up.md)
  Command: <code>scripts/package.sh --os 17 --uefi ../uefi-kebab</code>. Revision: `c161729e3340dc13790f8ad16160b56dd85d7622`.
- `device`: [The firmware reached the UniXNU menu with the staged live firmware FDT \(sha256 8ba6ed34...\) and the xnu entry launched the kernel \(2d093b3c...\). The kernel reaches bsd\_init and vfs\_mountroot and loops on the UFS root \(KEBAB UFS: root unavailable: 22; bdswp open failed 19; cannot mount root error 19\); no panic is visible. Screenshot sha256 651f78c3....](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/docs/bring-up.md)
  Command: <code>fastboot flash boot_a out/kebab/ipados-17.7.11-21H461/kebab/boot/boot.img; fastboot reboot</code>. Revision: `c161729e3340dc13790f8ad16160b56dd85d7622`.
- `device`: [Firmware 35b4ab2... adds QcomUfsDxe and EDK2 UfsPassThruDxe/ScsiBusDxe/ScsiDiskDxe and removes the vendor UFSDxe; FVMAIN contains the stack. The menu boots; XNU still stops at MARK\_PRE -&gt; 900E. The UEFI stack binding/read success is unconfirmed.](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/docs/bring-up.md)
  Command: <code>fastboot flash boot_a out/kebab/ipados-17.7.11-21H461/kebab/boot/boot.img; fastboot reboot</code>. Revision: `f2e686a985e3531c03a934f3cbe554223993e732`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Eight cores at MPIDR affinities 0x000 through 0x700
- PSCI method smc
- 19.2 MHz timebase

### Configuration {#cpu-configuration}

- cpus node with one cpu per affinity and state running/waiting
- timebase-frequency 0x124f800
- arm-io/gic interrupt-controller master, virtual-timer-intid 27

### Procedure {#cpu-procedure}

- Install the kernel entry probe with entry\_probe\_reset\_delay and a symbol to bisect
- Read the stage bars: blue is kernel entry with the MMU off, magenta is just before the MMU is on
- A reboot six seconds after the bars proves the probe point was reached
- Run scripts/patch-xnu-log-probe.py on a private kernel copy, build the payload and read the 32 flags in KebabBootLog

### Development findings {#cpu-findings}

- The kernel is entered and enables the MMU once ExitBootServices is allowed to finish; the timed reset after the MMU enable proves it.
- With PE\_create\_console replaced by a ret, the kernel completes PE\_init\_printf, PE\_init\_cpu, machine\_conf, vm\_mem\_bootstrap, console\_init, sched\_init and kernel\_thread\_create, and reaches the bootstrap thread with its first context switch.
- \_machine\_startup is four instructions and tail-branches into \_kernel\_bootstrap, so a probe placed after that call can never fire; earlier readings of it measured nothing.
- \_arm\_init calls PE\_init\_platform twice and kernel\_startup\_initialize\_upto is called once per init stage, so a probe needs entry\_probe\_reset\_occurrence when the call appears more than once.
- The kernel clears the screen when it creates the console, so a black panel after the stage bars does not mean the kernel died.
- The kernel removes its identity map in arm\_vm\_init and the physical aperture starts at gPhysBase. The ring is below both window configurations' kernel base, so the stub uses ml\_phys\_write\_byte, which maps the unmanaged page through the uncached CPU copy window instead of phystokv.
- A call-site stub can save x0-x8 and LR, call ml\_phys\_write\_byte, restore and tail-call the original callee, so arguments and return address are unchanged.
- The 32 calls between PE\_init\_iokit and the first bsd\_init locks name the gap: the last set byte is the call entered, and the next unset byte is the callee that did not return.
- The 4 GiB window loads the kernel at physical 0x20007C000 \(base A, measured by a temporary DarwinBoot colour band\). A one-stub BSS write at 0x7B281B0, dc cvac and PSCI reset reboots, but the next reader still sees no prefix, so normal DRAM does not carry the flag across the reset; pram 0x17F00FE0 is the persistent page.
- The 2026-10-29 checkpoints reach IOLibInit, OSlibkernInit, IOMachPortInitialize, the OSSymbol interners, OSSet::withObjects, interruptAccountingInit and the IOPlatformExpertDevice allocation on the boot CPU.
- cpus=1, and ret patches on ml\_wait\_max\_cpus, kperf\_init\_early and platform\_stall\_panic\_or\_spin, do not move the PE\_init\_iokit stall.
- 2026-12-29: ArmCpu PR \#15 defaulted armcpu-spi-ipi to 1, but SM8250's GIC-600 has an INTID limit of 959 and the hard-coded SPI range 1004+ is invalid. The board sets armcpu-spi-ipi=0; SMP=1 starts seven CPUs, logs sgi\_delta=1..9, and the first-display-frame reset is gone.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer and IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- All seven CPUs start with SMP=1 and the SGI IPI path works with armcpu-spi-ipi=0. Boot-CPU-only and \_machine\_conf states are historical.

### Next action {#cpu-next_action}

- Keep armcpu-spi-ipi=0 and validate future SMP/IPI changes on the seven-CPU baseline.

### Evidence {#cpu-evidence}

- `device`: [Reboot six seconds after the stage bars with the probe after the MMU enable; no reboot with the probe after \_machine\_conf, so the kernel reached \_machine\_startup and stopped inside it.](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/docs/bring-up.md)
  Command: <code>flash the reset-probe image and observe the panel</code>. Revision: `97f6fea12dae49a1bbc30ccd22c098b82b97dbe4`.
- `source`: [Resolves 32 call sites, verifies every original bl, places 80-byte stubs in \_\_TEXT\_EXEC padding and checks each branch.](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/scripts/patch-xnu-log-probe.py)

## Memory and DMA {#memory}

`implemented`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#memory-inputs}

- DRAM banks 0x80000000+0x39900000, 0xC0000000+0xC0000000 and 0x200000000+0x200000000
- DarwinBoot window request of 3 GiB

### Configuration {#memory-configuration}

- dram-base, dram-size and darwinboot-memory-size all 0xC0000000
- /memory node in dts/kebab.dts restricted to the 0xC0000000 window
- DarwinBoot skips conventional-memory runs below 0x40000000

### Procedure {#memory-procedure}

- Build the payload so the generated ADT carries the window, then boot and read the DarwinBoot log line with the kernel virtual and physical base

### Development findings {#memory-findings}

- The kernel first-fit allocated at 0x7D000 and faulted during relocation; loading above 0x40000000 moved it to DRAM.
- A 256 MiB window leaves too little room in arm\_vm\_init's early I/O page-table reservation for the 0x2300000-byte framebuffer region; only after the window became 3 GiB did the kernel reach the MMU enable and \_machine\_startup.
- The physical aperture starts at gPhysBase and maps upward, so the 0xB9000000 ring has no phystokv mapping. ml\_phys\_write\_data falls back to the uncached CPU copy window for this unmanaged page, which is how the stage-1 stub writes it.
- The 4 GiB test window put the kernel physical base at 0x20007C000, measured by a temporary DarwinBoot colour band; the 3 GiB build's 0xC007C000 is not the current local base.
- Normal DRAM does not carry the checkpoint flags across the reset: the 0xB9000010 ring, 0xC0001000/0x200001000 and a real \_\_DATA BSS page all lose the byte after a reboot. The pram page at 0x17F00FE0 is the reset-persistent page; UEFI must map it before it can read the flags.
- The ADT handed to the kernel is 13980 bytes with 21 nodes, 122 properties and maximum depth two, so a tree that small cannot make a walk loop; a stall inside IODeviceTreeAlloc would be a lock or a fault.
- SecureDTIsLockedDown\(\) is false because the ADT sits physically after the kernel, so arm\_vm\_prot\_init does not treat it as EXTRADATA; the tree stays mapped through the boot\_args window up to topOfKernelData.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine uses the documented cache policy.

### Current limits {#memory-limits}

- Only 3 GiB of the 12 GiB is handed to the kernel; no DMA or SMMU work is done yet.

### Next action {#memory-next_action}

- Widen the window or describe all three banks once the platform expert completes.

### Evidence {#memory-evidence}

- `device`: [DarwinBoot reports the kernel at physical 0xC007C000 inside the 3 GiB window, and the kernel reaches the MMU enable.](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/docs/bring-up.md)
  Command: <code>flash the entry-probe image and read the DarwinBoot physical base line</code>. Revision: `97f6fea12dae49a1bbc30ccd22c098b82b97dbe4`.

## Storage and root {#storage}

`device-verified`

Components: `VerifiedRoot`, `VirtioMmioBlock`.

### Hardware and dependencies {#storage-inputs}

- UFS host controller 0x1D84000
- root /kebab-ufs ADT node reg &lt;0x01d84000 0x30000&gt;
- userdata GPT partition on LUN 0

### Configuration {#storage-configuration}

- BSD bdevsw driver bsd/dev/kebab\_ufs.c added through bsd/conf/files; no IOKit IOBlockStorageDevice or VerifiedRoot
- boot args rd=ufsroot0 ufsroot=userdata rootrw=0
- read-only unless ufsrw=1
- polled UFSHCI legacy transfer list, one physically contiguous DMA allocation, 512-byte BSD sectors over 4 KiB device blocks

### Procedure {#storage-procedure}

- Apply patches/xnu/kebab-ufs-10063.patch and add /kebab-ufs with reg &lt;0x01d84000 0x30000&gt; to the ADT
- Build payload/firmware and flash boot\_a
- Read the KEBAB UFS and BSD root colour markers in the framebuffer logger

### Development findings {#storage-findings}

- 2026-12-14 hardware test: the format 2 boot image \(compressed uefi-chunks ramdisk at 0x01000000, DTB at 0x01f00000 with qcom,msm-id &lt;0x164 0x20001&gt;, qcom,board-id &lt;0x10008 0&gt;, oplus,dtsi\_no &lt;0x4d5d&gt;, oplus,pcb\_range &lt;0 0x38&gt; and vendor compatible strings\) is rejected by ABL with "The current image\(boot/recovery\) have been destroyed and can not boot". An identical variant with the full vendor DTB fails the same way, so the DTB content is not the trigger; a raw 64 MiB ramdisk at 0x01000000 or 0x02000000 also fails. The last booting images had no Android ramdisk, so the next isolation step is the new kernel with --ramdisk none.
- 2026-12-14 hardware test: the format 2 boot image \(compressed uefi-chunks ramdisk at 0x01000000, DTB at 0x01f00000 with qcom,msm-id &lt;0x164 0x20001&gt;, qcom,board-id &lt;0x10008 0&gt;, oplus,dtsi\_no &lt;0x4d5d&gt;, oplus,pcb\_range &lt;0 0x38&gt; and vendor compatible strings\) is rejected by ABL with "The current image\(boot/recovery\) have been destroyed and can not boot". An identical variant with the full vendor DTB fails the same way, so the DTB content is not the trigger; a raw 64 MiB ramdisk at 0x01000000 or 0x02000000 also fails. The last booting images had no Android ramdisk, so the next isolation step is the new kernel with --ramdisk none.
- 2026-12-14 hardware test: the format 2 boot image \(compressed uefi-chunks ramdisk at 0x01000000, DTB at 0x01f00000 with qcom,msm-id &lt;0x164 0x20001&gt;, qcom,board-id &lt;0x10008 0&gt;, oplus,dtsi\_no &lt;0x4d5d&gt;, oplus,pcb\_range &lt;0 0x38&gt; and vendor compatible strings\) is rejected by ABL with "The current image\(boot/recovery\) have been destroyed and can not boot". An identical variant with the full vendor DTB fails the same way, so the DTB content is not the trigger; a raw 64 MiB ramdisk at 0x01000000 or 0x02000000 also fails. The last booting images had no Android ramdisk, so the next isolation step is the new kernel with --ramdisk none.
- The BSD UFS driver finds its host through the format 2 ADT: \`10063-kebab-adt-ufshc.patch\` reads the \`/arm-io\` ranges base and \`/arm-io/ufshc\` reg \(offset 0x00D84000 + base 0x01000000 = 0x01D84000, size 0x30000\); the earlier root \`/kebab-ufs\` node is gone with the device ADT tool.
- The DTS declares one memory window, 0x80000000 + 0xC0000000, which the common generator turns into chosen \`dram-base\` 0x80000000 and \`dram-size\` 0xC0000000; DarwinBoot still places the kernel window at 0xC0000000.
- CPUs come from the SoC DTSI \`/cpus\`: four Cortex-A55 \(0x000-0x300\) and four Cortex-A77 \(0x400-0x700\), timebase 19200000, PSCI \`smc\`; the common ADT generator emits cpu0..cpu7 with the same reg/compatible values the earlier device ADT emitted. The board DTS no longer carries the 36k-line vendor tree.
- The UFS PHY, link and host were brought up on 2026-12-13. KebabUfsClockDxe runs the vendor QMP v4 sequence in firmware \(CFG1 PHY soft reset pulse, 76 + 45 calibration writes, SerDes start\) and the firmware log reports \`pcs raw 1 ready 1 at 0 ms\`, so the PCS locks on the first read; both calibration tables match the vendor \`phy-qcom-ufs-qmp-v4.h\` entry for entry.
- With the link up the host reports HCS 0x1cf with utrlrdy, utmrrdy and uicrdy set and err 0, UIC DME\_LINKSTARTUP returns IS 0x0, and the adopt path installs both request lists; the first doorbell then wedges the interconnect \(0x05C6/0x900E\), so the remaining blocker is the data path, not the PHY.
- The UFS stream ids 0x0e0 and 0x4e0 are detached by the firmware \(Kona PlatformSec calls ArmSmmuDetach with only the display streams\). KebabUfsClockDxe re-opens both as bypass \(SMR valid, S2CR type bypass\); the doorbell still wedges, so the detach is not the stall, but bypass is what an IOMMU-unaware kernel needs.
- XNU cannot write REG\_UFS\_CFG1 once the QSERDES PLL is reset \(the store never retires\) and cannot read phy+0x0d80 at all, so the kernel-side cold start is limited to the vendor sequence without the controller-side reset.
- UIC DME\_GET and DME\_SET cannot be used: from the firmware DXE they leave the engine unusable for the kernel, and from the kernel they panic. Only DME\_LINKSTARTUP \(0x16\) completes.
- The gap against upstream is the interconnect vote: mainline \`ufs\_qcom\_icc\_init\(\)\` votes the maximum bandwidth on the \`ufs-ddr\` path before initialising the controller and device, and this port has no RPMh/ICC capability.
- 2026-12-19 device test: the source-built upstream kernel \(2d093b3c\) with the format-2 ADT enters bsd\_init and vfs\_mountroot; the panel log reports KEBAB UFS HCS 0x1cf and root unavailable: 22, then the mountroot loop shows bdswp: open failed 19 for dev 0x6000000, vfs\_mountroot: can't setup bdevp and cannot mount root, error = 19. The UFS root remains unavailable; the ufs-ddr interconnect vote is still missing.
- 2026-12-19 UEFI-stack/normal-path test: the firmware fork EDK2 UFS stack and the normal XNU UTRL image \(251b7a17\) both still fail at the first doorbell, MARK\_PRE -&gt; 900E. The upstream-sync kernel \(2d093b3c\) had reached bsd\_init/vfs\_mountroot only when no doorbell was attempted. The UFS data path remains blocked; verify whether the UEFI stack binds before the ufs-ddr vote.
- 2026-12-20 stop-after-firmware-log test: image fwlogstop-60a05d38-boot.img booted the menu and stopped after the firmware log. The log shows \[KUFSUFS\] steps 1-7, QcomUfsDxe install \(skipHce=1 skipLink=0\), platform callback phase 0, 1 and 2, then UfsControllerInit: Device Detection Fails, Status = Device Error and Ufs Host Controller Initialization Error, Status = Device Error; there is no phase 3 and no UFS read. QcomUfsDxe and UfsPassThruDxe bind, but the stack fails in UfsDeviceDetection before PostLinkStartup; \[KUFSPHY\] still reports pcs ready at 0 ms in the same boot. Photos: wifi\_drop/17977678161663616455581683118764.jpg \(sha256 673b9275...\), wifi\_drop/17977677664067675706794863698604.jpg \(sha256 149e7565...\).
- 2026-12-20 UIC diagnostic test: image ufsdiag-42c156ba-boot.img \(FD ed4360ca\) printed \[KUFSERR\] UIC opcode 0x16 result 0x1 arg2 0x1 arg3 0x5 and DeviceDetection: linkstartup status Device Error. 0x16 is DME\_LINKSTARTUP; UCCS completes but UCMDARG2\[7:0\]=0x1 means UIC control command FAILURE, so EDK2 aborts before reading HCS/DP. The earlier note that DME\_LINKSTARTUP completes normally was based on UCCS only; UCMDARG2 was never checked. HCS still shows DP from KebabUfsClockDxe \(\[KUFSPHY\] hcs 10F\), so the link exists and the controller rejects a second startup. Photos: wifi\_drop/IMG\_20261220\_200527.jpg \(sha256 6e7dfbaa...\), IMG\_20261220\_200547.jpg \(13b1f7f9...\), IMG\_20261220\_200555.jpg \(169e971f...\). Follow-up: QcomUfsDxe SkipLinkStartup=TRUE and \[KUFSOK\] milestone prints in UfsPassThru.c/UfsPassThruHci.c, not yet flashed.
- 2026-12-21 SMMU/clock/ICE: firmware and kernel map 0x0e0/0x4e0 through bypass context banks \(slots 2/3, banks 73/72; CBAR=0x10000, CBA2R=1, SCTLR=0\); SMMU IDR2=0x5111 \(36-bit\), gfsr and syndrome are zero. CFG2 0x3f011300-&gt;0x3f0113ff, AH8 0-&gt;0x3c, GCC branches 0x221/0x1, roots 0x2, ICE ctrl=0/bist=0/bypass=0x80000000.
- 2026-12-21 doorbell: with the firmware SMMU-bank image kerneltest-d2010e3f the store retires \(MARK\_WR\), but DBR stays 0x1 and IS=0; kerneltest2 \(UEFI stack removed, DW7=0x01000000\), kerneltest3/6b \(kernel SMMU mapping, early before start lists\) and NOP-first kerneltest7b show the same. NOP first is not the differentiator.
- Low-DMA diagnostic: kebab233a was parsed after the DMA allocation; after the parse fix kerneltest6 entered the 0x94000000 window and hit the device-mapped bzero/dc zva data abort. IDR2=0x5111 accepts the high kernel DMA address \(36-bit\); the low window is not needed.
- 2026-12-21 RPMh BCM: the kernel maps cmd-db 0x80860000 \(magic 0x0c0330db\) and apps RSC drv-2 0x18220000, TCS offset 0xd00, and votes SN7/SN0/SH0/MC0/ACV/SN11 with value 0x60000000\|\(vote&lt;&lt;14\)\|vote. kerneltest8-bcm printed SN7 addr/levels then stalled at the TCS write; the code now selects an idle TCS0/TCS1, clears trigger then AMC enable in the U-Boot/Linux order and polls IRQ\_STATUS, but that build was cancelled before hardware test.
- 2026-12-22 kerneltest10: TCS0 is the firmware's busy path \(ctrl 0x1010000, cmden 0x3\); TCS1 \(ctrl 0x10000, status 1, cmden 0\) is selected. With IRQ\_ENABLE left at 0x1, SN7/SN0/SH0/MC0/ACV/SN11 all completed \(done 1 cmdst 0x10101 status 1 irq 0 ctrl 0\). NOP still ends at NOP\_WR DBR 0x1 with no NOP\_DONE or timeout, so the first UFS descriptor fetch remains blocked.
- 2026-12-22 path analysis: the live DTB's qcom,msm-bus,vectors-KBps has two paths matching Linux's ufs-ddr \(UFS master to EBI\) and cpu-ufs \(APSS to SLAVE\_UFS\_MEM\_CFG\). The kernel voted the ufs-ddr BCMs SN7/SN0/SH0/MC0/ACV plus SN11, but not the cpu-ufs BCMs SH4/CN0; ACV is an enable-mask BCM \(BIT\(3\)\) and should be sent as vote\_x=0, vote\_y=8, not max/max. This is the next difference to test.
- 2026-12-22 kerneltest11: all eight BCM votes completed, including the cpu-ufs path SH4/CN0 and ACV with its enable mask. NOP still left DBR 0x1. The remaining gap is host/request-list state: the 8 Pro production path sets both UTRLBA and UTMRLBA \(task list stopped\), does not vote BCM or write CFG2/clk\_req in the kernel, disarms the AH8 idle timer \(0x18=0\), and its working 8T reference sends TUR first with UTRD bit 24 set.
- 2026-12-23 UFS: the vendor UFSDxe is re-enabled in the firmware fork; UFSDxe-only reaches the kernel while TzDxeLA/PILDxe plus UFSDxe black-screens. The kernel now writes both list bases and clears AH8, but kerneltest14 still ends at NOP\_WR DBR 0x1. The remaining hypothesis is that the kernel SMMU bypass mapping overwrites the UFSDxe HALIOMMU domain or that NOP-first is wrong; kerneltest15 \(kebabsmmu=0, NOP-first\) and kerneltest16 \(kebabsmmu=0, kebabnonop=1\) are ready.
- 2026-12-24 re-read: K14 DMA is 34-bit 0x206f30000; the task base is 0x206f33000; SMMU IDR0 is 0x4c017e57; CFG2 is 0x3f011300. The AMFI allow3rdParty=false line shows other CPUs/console alive, so this is a single-CPU MMIO/poll wedge rather than a whole-NoC deadlock. KebabUfsClockDxe runs after UFSDxe and already writes the bypass bank mapping, so kebabsmmu=0/K15 is nearly a no-op.
- 2026-12-24 Experiment A \(image analysis/expA-tur-bit24-84e62e74-boot.img sha256 84e62e7487d43cb9277f4e9d5c1a355429cb3028a952ac8a74844631c7504e1a; kernel 45ada596...; firmware FD 9cee0e4d...; boot args kebabsmmu=0 kebabclkreq=0 kebab224mode=2 kebab225mode=2\): photo wifi\_drop/17981236766546824430739674749958.jpg shows HCE 0x1, HCS 0x10f, UTRLBA/UTMRBA 0x206f30000/0x206f33000 readback, TUR 225 req=2 act=2 DW0 0x11000000, and after the doorbell MARK\_WR, MARK\_DBR read DBR 0x1, MARK\_B read IS 0x0, MARK\_C barrier done DBR 0x1 IS 0x0, and smmu fault scr0 0x2d0406 gfsr 0x0 syn0 0x0 syn1 0x0 all returned; no MARK\_224\_TUR\_RETURN/timeout. The wedge is after MARK\_C in the while \(ufs\_rd\(REG\_UTRLDBR\) &amp; 1\) loop, with AMFI allow3rdParty=false printed afterwards. Hypothesis \#5 \(NOP-first / I bit\) is excluded.
- 2026-12-24 Experiment B high \(image analysis/expB-fwdump-high-b5cd8ebc-boot.img sha256 b5cd8ebc0bc7856693d734a57e2731d605a9d641e60f7639a3ca5eaedcdda9bc; dump-only firmware FD 1540999748f6717d32fc432e95ba65d25859f687179dc327d0ae62642032feed; kernel 5ecf4bac1ee3fd2ca06204e9e83c3dabac405c3eacd3738b1a9b89bd5106224c; boot args kebabsmmu=0 kebabclkreq=0 kebabwatch=1\): pre-takeover native UTRLBA 0x9a12f000/UTMRLBA 0x9a130000 \(high words 0\), HCE 0x1/HCS 0x10f, SMMU scr0 0x2d0406 \(CLIENTPD=0, GFRE=1, GFIE=1, USFCFG=1\), IDR0 0x4c017e57 IDR1 0x6000004a IDR2 0x5111, gfsr/gsyn0/gsyn1 0x0; no valid SMR matches 0x0e0 or 0x4e0 \(UFSDxe left the streams detached\). The kernel installed UTRLBA 0x206f30000/UTMRLBA 0x206f33000, then panicked before kernel\_thread\_start: kmem\_alloc\(..., 16777216, ...\): failed with 3 from the 16 MiB ml\_io\_map\(kebab\_fb\_pa, 0x1000000\) in kebab\_watch\_fb\_init. Ring/Watch-SMMU/Watch-UFS bar states and doorbell/DBR data were not reached; B low was not run. Photos: wifi\_drop/17981238213361459056645202364321.jpg and wifi\_drop/17981238503648922021813281595110.jpg.
- 2026-12-24 Experiment C images prepared \(0 firmware rebuild, 1 kernel rebuild\): kernel sha256 57833ba046e02d334474e7639d427bdc384f8894bac5deaeb1d68c3433dd4a74; high image analysis/expC-dumpfw-smmu1-high-9c94b4e6-boot.img sha256 9c94b4e6a683d1c754777cb265b27ce89d2dd6306e8a579226e0df2aff8b536b \(kebabsmmu=1 kebabclkreq=0 kebabwatch=1\); low image analysis/expC-dumpfw-smmu1-low-2d420371-boot.img sha256 2d42037114f31dd3960431ea2c562a80f78eb9a9b4eb3406ff7ed03b5ad0b5f7 \(same plus kebablowwin=1\). Both embed dump-only firmware FD 1540999748f6717d32fc432e95ba65d25859f687179dc327d0ae62642032feed \(extracted firmware volume SHA-256 matches\). High was later flashed; see the next finding; low remains unflashed. analysis/expB-fwdump-low-256dba11-boot.img is DO NOT FLASH.
- 2026-12-25 Experiment C high test: image analysis/expC-dumpfw-smmu1-high-9c94b4e6-boot.img \(sha256 9c94b4e6a683d1c754777cb265b27ce89d2dd6306e8a579226e0df2aff8b536b\) was flashed. It printed KEBAB WATCH: fb map and smmu banks 1/73 1/72 pages 128 with the kernel SMMU mapping active and no panic, but no observers started, heartbeat, DBR/IS or CB FSR/FAR followed and the visible bars did not move. The bounded wait loop would have printed observers started even with both start flags zero, so the main path stopped before that print; the result is outside the Experiment C decision matrix. The phone remains at this screen; expC low is unflashed.
- 2026-12-25 USB log path: added patches/xnu/10063-kebab-usb-prepare.patch \(four-patch XNU series\), built kernel sha256 47470102904a8bb7f717aecfe1b68014aeda04d1025e9952c96a842a393e6aa4 \(build log analysis/build-usbprepare-kernel-20261225.log, exit 0\), then packed boot image analysis/usbprepare-high-f3253c54-boot.img \(image sha256 f3253c543cbdb850290f94c3d23082ef08df1d78c627f7fb5d2cd3bb17930740, kernel args include kebabusb=1, FD 154099...; build log analysis/build-usbprepare-bootimg-20261225.log\). QcomUsbPrepare runs the SM8250 GDSC/USB-clock/reset/Femto-HS-PHY/device-mode sequence before kebab\_usb\_start touches DWC3/QSCRATCH when kebabusb=1. Nothing was flashed; hardware validation is pending.
- 2026-12-25 sync: the local UniXNU fork merged upstream ccd2dc1 \(GopFramebuffer c24022f\) and is at df9d72e; uefi-kebab merged Mu-Silicium afbb34f and is at 236f272. The Experiment C images were built before this sync \(local fork 46537e3, kernel 57833ba0, FD 154099\) and were not rebuilt; the bootimg patch still applies to upstream ccd2dc1.
- 2026-12-28: the source-built 16K kernel reaches userland; Data and SystemOS mount, and SpringBoard runs. The early Experiment A/B/C first-doorbell history and the UFS stream/BCM measurements remain above as chronology; they are no longer the active blocker.

### Completion criteria {#storage-completion}

- IOFindBSDRoot selects ufsroot0 and the root APFS volume mounts read-only from the userdata partition.

### Current limits {#storage-limits}

- UFS root/Data/SystemOS now work on hardware. The old first-doorbell and Experiment A/B/C limits above are historical.
- Normal firmware UFS and the delayed reset are verified fixed: uefi-kebab 09f91d4 with kernel d0787ff9... boots Data/SystemOS and runs for over ten minutes. The old automatic-reset entry is historical.

### Next action {#storage-next_action}

- Do not retry the retired UFS experiments; use the chronology above if the storage path regresses.

### Evidence {#storage-evidence}

- `source`: [Adds bsd/dev/kebab\_ufs.c, the bsd/conf/files entry and the rd=ufsroot0 hook in IOFindBSDRoot.](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/docs/patches/xnu-history/kebab-ufs-10063.patch)
- `device`: [Early kernel log appears, but the last line is the btlog vm-tag warning and no bsd\_init/IOFindBSDRoot/KEBAB UFS marker appears.](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/docs/bring-up.md)
  Command: <code>flash the old-fw kernel with GIC/FB/bring-up and rd=ufsroot0</code>. Revision: `fab2f0f31aa13fa3a86579611c5df8b5e93c174a`.
- `device`: [The source-built kernel reaches bsd\_init and vfs\_mountroot; the panel logs KEBAB UFS HCS 0x1cf, root unavailable: 22, bdswp: open failed 19 for dev 0x6000000 and cannot mount root, error = 19; the UFS root loop repeats without a visible panic.](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/docs/bring-up.md)
  Command: <code>fastboot flash boot_a out/kebab/ipados-17.7.11-21H461/kebab/boot/boot.img; fastboot reboot</code>. Revision: `c161729e3340dc13790f8ad16160b56dd85d7622`.
- `device`: [Normal UTRL image 251b7a17 with the UEFI UFS stack still ends at MARK\_PRE -&gt; 900E; the source kernel reached bsd\_init/vfs\_mountroot only when no ring was attempted. UFS root remains unavailable.](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/docs/bring-up.md)
  Command: <code>fastboot flash boot_a out/kebab/ipados-17.7.11-21H461/kebab/boot/boot.img; fastboot reboot</code>. Revision: `f2e686a985e3531c03a934f3cbe554223993e732`.

## Display {#display}

`device-verified`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#display-inputs}

- Samsung AMB655X panel oplus20828samsung\_amb655x\_1080\_2400\_cmd
- Framebuffer base 0x9C000000, 1080x2400, row 4320 bytes, 32 bpp

### Configuration {#display-configuration}

- PcdFrameBufferWidth 1080, PcdFrameBufferHeight 2400, PcdFrameBufferColorDepth 32
- DarwinEnter paints the hand-off band from the GOP base and flushes it from the data cache

### Procedure {#display-procedure}

- Read the DarwinBoot video line, then confirm the panel shows text at the expected coordinates

### Development findings {#display-findings}

- The stride used while drawing a glyph row must remain \(FB\_WIDTH - FONT\_WIDTH \* FontScale\) \* FB\_BPP; using a full scanline there shears every glyph.
- The framebuffer is a DSC command-mode panel; the firmware console renders correctly with the inherited GOP.
- PE\_create\_console blocks in ml\_io\_map\_wcomb while it maps the framebuffer, so the bring-up kernel replaces it with a ret; vcattach and vc\_progress\_initialize block on the same mapping and are patched the same way.
- initialize\_screen is the next call after PE\_init\_iokit in kernel\_bootstrap\_thread; it reaches the same framebuffer mapping that blocks PE\_create\_console, so it is the next checkpoint.
- 2026-12-28: the native 16K source build presents the Apple logo, lock screen and SpringBoard desktop through the CPU GOP path \(GopFramebufferR20/NativeLegacyDisplay\). Clearing video-base bit 0 in 10063-kebab-align-video-base.patch made the GOP surfaces valid; frames copy and retire at 1080x2400. The Adreno/Metal GPU path is still not implemented.

### Completion criteria {#display-completion}

- The kernel presents the boot logo and later the SpringBoard frame through the controller or GOP.

### Current limits {#display-limits}

- Only the CPU GOP path is verified; there is no Adreno/Metal renderer, so frame responsiveness is limited.
- The first-frame reset was fixed by armcpu-spi-ipi=0; frames copy/retire and TOUCH45 work. The GPU/Metal renderer is still missing.

### Next action {#display-next_action}

- Implement the Adreno/Metal path for GPU rendering while keeping the CPU GOP path as the known-good display fallback.

### Evidence {#display-evidence}

- `device`: [Menu, firmware log and DarwinBoot log render at 1080x2400 with correct geometry.](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/docs/bring-up.md)
  Command: <code>boot the firmware and read the panel</code>. Revision: `97f6fea12dae49a1bbc30ccd22c098b82b97dbe4`.

## Input {#input}

`device-verified`

### Hardware and dependencies {#input-inputs}

- Synaptics S3908 touch controller on i2c 0xa94000, address 0x4B, reset GPIO 38, IRQ GPIO 39
- Power and volume keys

### Configuration {#input-configuration}

- Volume and power keys drive the UniXNU menu

### Procedure {#input-procedure}

- Move the selection with the volume keys and confirm with the power key

### Development findings {#input-findings}

- The keys navigate the menu and start the payload, which is enough to drive the bring-up without touch.
- 2026-12-28: ADT home-button-type=2 makes SpringBoard use the swipe lockscreen. IOHIDFamily plus NativeHidInput/Sm8250TouchHid start, and the synthetic edge swipe produces reports and unlocks; the operator confirmed the desktop. A synthetic Home report alone was accepted by HID but did not unlock the original lockscreen.
- The synthetic swipe is not hardware touch: the Synaptics S3908 driver is still absent.

### Completion criteria {#input-completion}

- Touch reports contacts under the kernel and the menu is usable without the physical keys.

### Current limits {#input-limits}

- Only the UEFI keys and the synthetic HID swipe are verified; physical touch has no driver in firmware or kernel.
- The unlock path is ADT home-button-type=2 plus Sm8250TouchHid; do not rely on a synthetic Home button for the current iPadOS identity.

### Next action {#input-next_action}

- Port the S3908 touch driver for real touch; keep the synthetic HID swipe as the bring-up unlock path.

### Evidence {#input-evidence}

- `device`: [Menu selection and confirmation work with the physical keys.](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/docs/bring-up.md)
  Command: <code>boot the firmware and press volume and power</code>. Revision: `97f6fea12dae49a1bbc30ccd22c098b82b97dbe4`.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Adreno 650 with GMU firmware from the phone's own Android partitions

### Configuration {#gpu-configuration}

- No GPU driver is built or loaded

### Procedure {#gpu-procedure}

- Not started

### Development findings {#gpu-findings}

- No GPU work has been attempted; the bring-up stops before IOKit matching.

### Completion criteria {#gpu-completion}

- A Metal or OpenGL ES surface is presented through the available scanout path.

### Current limits {#gpu-limits}

- No GPU firmware is collected and no driver component exists.

### Next action {#gpu-next_action}

- Collect the Adreno firmware after the platform expert completes.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- WCN6855 Wi-Fi and Bluetooth combo

### Configuration {#network-configuration}

- No network driver is built or loaded

### Procedure {#network-procedure}

- Not started

### Development findings {#network-findings}

- No network work has been attempted.

### Completion criteria {#network-completion}

- Association, DHCP and packet transfer work under the kernel.

### Current limits {#network-limits}

- Firmware, calibration data and driver are all missing.

### Next action {#network-next_action}

- Defer until userspace starts.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- WCD9385 codec and the ADSP firmware

### Configuration {#audio-configuration}

- No audio driver is built or loaded

### Procedure {#audio-procedure}

- Not started

### Development findings {#audio-findings}

- No audio work has been attempted.

### Completion criteria {#audio-completion}

- Playback and capture work through the DSP.

### Current limits {#audio-limits}

- DSP firmware and driver are missing.

### Next action {#audio-next_action}

- Defer until userspace starts.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- PM8150 and PM8150B PMICs
- APSS watchdog at 0x17C10008

### Configuration {#power-configuration}

- SEC disables the APSS watchdog so a fault leaves the panel readable

### Procedure {#power-procedure}

- Not started beyond the watchdog disable

### Development findings {#power-findings}

- IOPMUPrimary boot-status and the software IOWatchdog deadline backend are registered after Data mount; RAM\_WATCHDOG logs original IOWatchdog/client and software deadline backend. Independent Qualcomm hardware WDT is not implemented.
- 2026-12-28 observation: the image reaches SpringBoard then returns to fastboot after about 3m37s with SMP=1 and 6m51s with SMP=0, without a panic line. kebabfastboot=1 arms the PON reason at boot, so any reset lands in fastboot; no host FASTBOOT\! command was active. Disabling IOWatchdog makes watchdogd exit with SIGTRAP \(crit=0x1\) and coredump fail after about a minute, so the service cannot be removed as a workaround.

### Completion criteria {#power-completion}

- Regulators, clocks and battery reporting match the board.

### Current limits {#power-limits}

- The 3m37 delayed reset is resolved \(panic filter plus launchd disabled policy\); IOWatchdog remains required and the old watchdogd SIGTRAP behavior is historical.
- Only the APSS watchdog disable and software watchdog/boot-status services exist; PMIC regulators, battery reporting and an independent hardware WDT are not implemented.

### Next action {#power-next_action}

- Keep IOWatchdog and the launchd disabled policy; reapply the panic filter and disabled policy after kernel rebuilds.
- If a new watchdog panic appears, use the now-flushed panic text rather than disabling IOWatchdog.

### Evidence {#power-evidence}

- `source`: [IOPMUPrimary and the software IOWatchdog backend are registered; the 2026-12-28 timed-reset and watchdogd SIGTRAP observations are recorded in the chronology.](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/docs/bring-up.md)

## Image assembly {#packaging}

`device-verified`

Components: `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#packaging-inputs}

- XNU built from source on a macOS runner against kernelcache f18b4df865405f2a287b84977d7aca745e056d656d9fc9df1662970ce2969de7
- iPadOS 17.7.11 21H461 userland image
- 64 MiB payload FAT image

### Configuration {#packaging-configuration}

- header\_version 2, pagesize 4096, kernel\_offset 0x8000, tags\_offset 0x100, dtb = ../device-tree/firmware.dtb \(firmware preflight from .cache/firmware/live.dtb\)
- payload as the boot image Android ramdisk, published by UniXNURamDiskDxe from /chosen/linux,initrd-start
- firmware FD = 3 MiB FVMAIN only; \[package\] boot\_partition\_bytes = 0x6000000
- kernel args -v keepsyms=1 kt\_fixed\_zones=120

### Procedure {#packaging-procedure}

- scripts/package.sh --os 17 --uefi ../uefi-kebab runs deps, preflight, patches, kernel, package, payload, firmware, pack and verify
- the pack step runs ./unixnu bootimg and verifies the gzip payload, firmware volume and appended DTB before flashing

### Development findings {#packaging-findings}

- 2026-12-19 hardware test: with the handset live device tree \(787,882 B, sha256 8ba6ed34...\) as the boot image firmware FDT, the new kernel + 3 MiB FD + uefi-chunks ramdisk image \(v-olddtb.img sha256 65d43b4e...\) reaches the UniXNU menu with the xnu entry. The same image with the 1,837-byte format-2 hardware.dtb \(format2-boot.img sha256 da0cf4d7...\) returns to fastboot; a build with the Mu-Silicium kebab tree \(912,906 B, sha256 1ec75ba9...\) also returns to fastboot. The 2026-12-14 conclusion that the DTB content was not the trigger is superseded.
- The old-fw images noBootLog247-S \(sha256 61eca754...\) and noBootLog251-A \(sha256 bead2a54...\) boot when flashed directly to boot\_a; the 2026-12-18 baseline failure on 247-S after set\_active was not reproduced by a direct flash. The OnePlus ABL marks a slot unbootable after a rejected boot attempt and fastboot set\_active a clears it.
- scripts/package.sh is the upstream templates/package.sh verbatim at UniXNU d85c45e8; the workflow pins UniXNU d85c45e8 and uefi-kebab 35b4ab26. The new template supports --page-size/--gpu-backend and runs a device scripts/extract-files.py when --vendor-source is given; kebab has no extract-files.py. The manual package workflow needs the proprietary inputs under .cache/firmware, including live.dtb.
- scripts/kebab-firmware-preflight.py checks .cache/firmware/live.dtb against the sha256 in proprietary-files.txt and copies it to ../device-tree/firmware.dtb, then applies the rebased DarwinBoot patch.
- \`cont\_splash\_region@9c000000\` \(0x2300000 bytes, \`label = "cont\_splash\_region"\`\) stays in the format-2 board DTS so the ADT keeps the framebuffer reservation \(the framebuffer itself is at 0x9C000000, 1080x2400, 32 bpp\); the boot image carries the handset live full tree instead of the rest of the vendor tree.
- \`scripts/package.sh\` runs the upstream main pipeline: the ADT comes from the common generator, the payload is packed as the boot image ramdisk, \`\[package\] boot\_partition\_bytes = 0x6000000\` bounds \`boot.img\` to \`boot\_a\`, and the preflight stages the firmware FDT from .cache/firmware/live.dtb and applies the DarwinBoot patch. \`patches/xnu/series\` lists the bring-up and \`/arm-io/ufshc\` patches; the 18 earlier patches are in \`docs/patches/xnu-history/\`.
- The repository carries the official packaging workflow \`.github/workflows/package.yml\` \(manual dispatch on \`macos-26\`, the seed in the \`UNIXNU\_UNIQUE\_CHIP\_ID\` secret, the UniXNU and uefi-kebab checkouts beside the device repository, the \`unixnu-bootimg-dtb.patch\` applied to the UniXNU checkout, artifacts \`boot.img\`, \`payload.img\`, \`kernel.macho\` and \`package.manifest.json\`\). \`\[package.defconfig\]\` maps the OS profile to \`kebab\_defconfig\`; \`\[firmware\] submodules\` lists the Mu-Silicium submodules the board needs; \`local.toml.example\` follows the template form; \`proprietary-files.txt\` carries the SHA-256 of every listed input.
- The 2026-12-19 sync moved the framework to upstream UniXNU \`main\` \`d85c45e84d3f24dda380e03fcc55a92b5a17f526\` \(the fork was fast-forwarded to it\) and the firmware fork to \`fe6fb2bf281cf641c2860afb0919361c9ab998f0\` \(Mu-Silicium \`main\` \`01ab3b326166a2f04d505b655bea8e755560a3b2\` merged\). The framework pins ArmCpu \`1e2da726\`, ArmDTPlatform \`e8bd8d5\`, DarwinBoot \`f4fda813\`, XnuPrelink \`6f4a567b\` and the other component revisions in \`components.toml\`. \`docs/patches/darwinboot-kebab.patch\` is rebased to DarwinBoot \`f4fda813\` \(upstream now retries \`GetMap\` 16 times; the patch keeps the DRAM-base \`AllocateWindow\` preference and the 16 \`ExitBootServices\` retries\). \`docs/patches/unixnu-bootimg-dtb.patch\` still applies to the unchanged \`scripts/unixnu/bootimg.py\` because upstream main only appends the device tree to the kernel while the 8T ABL requires the header dtb field.
- \`scripts/package.sh\` builds the images on the machine that owns the phone \(no CI packaging\): deps, preflight, patches, build, package, firmware, payload, bootimg. The firmware step applies \`board.toml\` \`\[firmware\] patches\` and runs the payload-region preflight; \`--check\` stops after patches. \`.gitattributes\` marks \`\*.patch\` as binary \(\`-text\`\) so the CRLF context lines survive the commit and \`git apply\` still matches the CRLF edk2 files. \`\[bootimg\] dtb = "../device-tree/firmware.dtb"\` names the firmware FDT that the preflight copies from \`.cache/firmware/live.dtb\` after the SHA-256 check; \`dts/kebab.dts\` feeds only the common ADT generator.
- The payload cannot be an FFS file, and RamDiskDxe refused the buffer with EFI\_INVALID\_PARAMETER, so KebabRamDisk publishes the region as a BlockIo device with a device path for PartitionDxe.
- unixnu bootimg needs the patched mkbootimg call that passes the DTB for header version 2.
- The payload builder now injects the device tree nodes XNU looks up by property, and scripts/patch-func-ret.py replaces a single kernel function with a ret when one call has to be skipped without a kernel rebuild.
- The exported firmware patch keeps every edited firmware file, including the two kebab drivers and the BootShim, so the tree can be rebuilt from the patch alone.
- The bring-up kernel is reproducible: the CI Mach-O with a ret in \_PE\_create\_console, \_vcattach, \_vc\_progress\_initialize and \_PE\_get\_default is sha256 db666dcf2b930fac1ed5da95accf2a4ed5f9e6c780ab7445284bbcbeedcc7d96, and the entry probe refuses to apply unless that base is un-probed.
- Historical: the payload FAT volume was wrapped in an MBR disk for the FDF region \(type 0x0c partition at LBA 2048, 1 MiB pad, scripts/pack-payload-mbr.py\); removed with the initrd payload path.
- Historical: the bring-up boot image used the trimmed live dump desktop-kebab.dtb \(sha256 8ba6ed34b8396102eac4d95769c56317aece50cf95b69cd3d98aa8353b27f293\); from 2026-12-14 the boot image DTB is compiled from dts/kebab.dts \(SoC DTSI + board\).
- The bring-up kernel grew to six ret patches on 2026-10-30: PE\_create\_console, vcattach, vc\_progress\_initialize, PE\_get\_default, initialize\_screen and kperf\_init\_early \(sha256 9531eef048f30eba31d159194260e19044fec25b9cd605cbbb2c82ca997d1461\).
- The 2026-10-30 evening bring-up kernel grew to eight ret patches: the six above plus vm\_commpage\_init and vm\_commpage\_text\_init \(sha256 63ac20f91988a04f96396408f1d0b1248784d805a5c2e0eee3632082cbef49f4\), used to bisect past the commpage stall.
- The 2026-10-31 bring-up kernel is kernel-bsd9: sixteen patches on top of the source build - ret for PE\_create\_console, vcattach, vc\_progress\_initialize, PE\_get\_default, initialize\_screen, kperf\_init\_early, vm\_commpage\_init, vm\_commpage\_text\_init, OSKextLog, OSKextRemoveKextBootstrap, machine\_lockdown, kernel\_list\_tests, kernel\_do\_post and PE\_lockdown\_iokit, mov x0,\#0 over the OSKext::copyKexts call in loadSecurityExtensions, and a nop over the ml\_set\_interrupts\_enabled\(1\) call in kernel\_bootstrap\_thread.
- The 2026-10-31 evening bring-up kernel is kernel-bsd11: kernel-bsd9 plus a ret for vm\_set\_restrictions and a mov x0,\#0; ret for kernel\_do\_post, whose return value kernel\_bootstrap\_thread checks with cbnz before the Assert path at 0xfffffff007984414.
- 2026-12-19 host build: scripts/package.sh --os 17 --uefi ../uefi-kebab with upstream UniXNU d85c45e8 \(device commit c161729e...\) and uefi-kebab fe6fb2bf completed: kernel.macho 2d093b3c... \(46,956,544 B\), payload.img 812bb10c... \(67,108,864 B\), boot.img f42cf528... \(10,326,016 B; firmware FDT sha 8ba6ed34..., FD sha 35b0360f...\). The manifest revisions list the synced component pins \(ArmCpu 1e2da726, ArmDTPlatform e8bd8d5, DarwinBoot f4fda813, XnuPrelink 6f4a567b, framework d85c45e8\).
- 2026-12-19 device test: the 2026-12-19 build boot.img \(sha f42cf528...\) on the KB2000 reaches the UniXNU menu; the xnu entry launches the source-built kernel \(2d093b3c...\) and XNU log output appears on the panel. The the kernel reaches bsd\_init and vfs\_mountroot and loops on the UFS root \(KEBAB UFS: root unavailable: 22; bdswp: open failed 19 for dev 0x6000000; vfs\_mountroot: can't setup bdevp; cannot mount root, error = 19\); no panic is visible. Screenshot sha256 651f78c3....
- 2026-12-19 UEFI-stack test: image ufs-stack-test-fda9930-boot.img \(kernel 2d093b3c, firmware FD b9b4c926, boot args with kebab225mode=2 kebab226d=1 kebab231s=1\) boots the menu; xnu ends at MARK\_231\_PRE -&gt; 900E.
- 2026-12-19 normal UFS path: added patches/xnu/10063-kebab-ufs-normal.patch \(default UTRL mode without diagnostic args, task-management list base left alone unless kebabutmrl=1, UTRD interrupt bit set for mode 2, kebabfwlogfull=1\). Image ufs-normal-test-f40dfe76-boot.img \(kernel 251b7a17, firmware FD 5a5a1777, no kebabgcc\) boots the menu; xnu ends at MARK\_PRE -&gt; 900E. The UEFI stack does not unblock the first doorbell.
- 2026-12-20 native build with the kebabfwlogstop diagnostic \(tested on hardware\): 10063-kebab-bringup.patch parses kebabfwlogstop=1 after the first firmware-log dump, reprints lines containing ufs/UFS as FWU\|, calls kebab\_log\_dump\_top\(\) and loops before the host reset; board.toml and package/unixnu.toml boot args include kebabfwlogstop=1. Image analysis/fwlogstop-60a05d38-boot.img \(boot 60a05d38, kernel.macho ef7154c3, firmware FD 40577d23, payload 07b53330\), log analysis/build-fwlogstop-20261220.log \(exit 0\). The firmware FD hash differs from the previous native build 03bb9ae9 although no UEFI source changed in between.
- 2026-12-20 firmware diagnostic build: Resources/MuPatches/mu-basecore-kebab.patch in uefi-kebab now adds \[KUFSERR\] DEBUG\_ERROR prints to UfsPassThruHci.c \(UIC UCRDY/UCCS wait failure, UIC result/arg2/arg3, HCS/IS at DeviceDetection\). Firmware-only build analysis/build-fwdiag-firmware-20261220.log \(exit 0\) produced FD ed4360ca; repacked boot image analysis/ufsdiag-42c156ba-boot.img \(sha 42c156ba, kernel.macho ef7154c3, payload 07b53330\).
- 2026-12-20 UIC diagnostic test: image ufsdiag-42c156ba-boot.img printed \[KUFSERR\] UIC opcode 0x16 result 0x1 arg2 0x1 arg3 0x5 and DeviceDetection: linkstartup status Device Error. DME\_LINKSTARTUP \(0x16\) returns UIC control-command FAILURE while HCS still shows DP=1; the kernel had only waited for UCCS and missed UCMDARG2. Photos: wifi\_drop/IMG\_20261220\_200527.jpg \(sha256 6e7dfbaa...\), IMG\_20261220\_200547.jpg \(13b1f7f9...\), IMG\_20261220\_200555.jpg \(169e971f...\). Next build sets SkipLinkStartup=TRUE and logs \[KUFSOK\] milestones.
- 2026-12-20 adopt-link firmware build: QcomUfsDxe sets SkipLinkStartup=TRUE; UfsPassThru.c/UfsPassThruHci.c log \[KUFSOK\] milestones \(controller init, NOP IN, device init, LUN mask, ExtScsiPassThru installed, skipped-detection HCS/IS/DP\) and \[KUFSERR\] finish-device-init failure. Firmware-only build analysis/build-adoptlink-firmware-20261220.log \(exit 0\) produced FD ee9bd00b; boot image analysis/adoptlink-c941e2b5-boot.img \(sha c941e2b5, kernel.macho ef7154c3, payload 07b53330\).
- 2026-12-20 adopt-link hardware test: the SkipLinkStartup=TRUE image adoptlink-c941e2b5-boot.img dropped to 900E during the UEFI stage; the kernel never reached kebabfwlogstop and no screen photo was captured, so the last \[KUFSOK\] milestone is unknown. The most likely halt is the first UTRL doorbell \(UfsExecNopCmds\), matching the kernel data-path wedge. boot\_a was restored to the safe fallback analysis/fallback-new-upstream-f42cf528-boot.img.
- 2026-12-20 upstream sync: the package workflow now pins UniXNU main f10b5e9... and uefi-kebab b271003...; docs/patches/unixnu-bootimg-dtb.patch is rebased to the new bootimg.py \(it applies cleanly\) and docs/patches/darwinboot-kebab.patch applies cleanly to the new DarwinBoot 28bf7ae pin. Component pins move to ArmCpu 13a27d44, ArmDTPlatform e8bd8d5, DarwinBoot 28bf7ae and XnuPrelink 53ff597; the local framework fork chizuki67889/UniXNU is at 389c87d.
- 2026-12-20 post-sync build: scripts/package.sh --check passed \(3 XNU patches\) and a full native build analysis/build-sync-20261220.log \(exit 0\) produced analysis/sync-7b1f10a7-boot.img \(boot 7b1f10a7, firmware FD 0d936747, payload a117ffa1\); kernel.macho stayed ef7154c3, so the component bumps did not change the linked kernel. Not flashed.
- 2026-12-20: docs/patches/mu-basecore-kebab.patch was refreshed to match Resources/MuPatches/mu-basecore-kebab.patch at uefi-kebab b271003 \(adds the \[KUFSERR\]/\[KUFSOK\] UFS diagnostics to the historical copy\).
- 2026-12-21/22 kernel and packaging: the workflow pins upstream UniXNU 484b8a6 and uefi-kebab a707a02; framework fork 745b26d; the edk2 feed is overridden to e6a6ed8. The XNU patches now carry SMMU bypass mapping, CFG2/AH8, NOP-first and the RPMh BCM vote. Firmware FD c482a4ca built. Images: kerneltest2 bbc75fd3, kerneltest3 17acc171, kerneltest4 ccd4713d, kerneltest5 f6cf30fa, kerneltest5b a2019937 \(kebab233a ineffective before the parse fix\), kerneltest6 dee0e434 \(low-DMA bzero panic\), kerneltest6b 79b3cafb, kerneltest7b-val ab3c4e07 \(NOP-first\), kerneltest8-bcm 2ec74189 \(first BCM attempt\). The 2026-12-22 build of the safer BCM kernel was cancelled before completion.
- 2026-12-22 kerneltest9 \(boot 1f084cca, kernel 7dc66c26, FD c482a4ca\) set IRQ\_ENABLE to 0x7 and stalled after the BCM prectrl; kerneltest10 \(boot 6eca5a74, kernel 5412ae9b, FD c482a4ca\) leaves IRQ\_ENABLE at 0x1 and completes all six BCM votes \(cmdst 0x10101, status 1\) but still stops at NOP\_WR DBR 0x1 with no line below. The no-IRQ TCS/poll patch is the change carried by this commit; the next patch will add SH4/CN0 and the ACV enable mask.
- 2026-12-22 kerneltest11: boot 3f8643a7, kernel 3efcc244, firmware FD c482a4ca. All eight BCM votes completed; NOP\_PRE/NOP\_WR printed with DBR 0x1 and no NOP\_DONE or timeout. The next patch targets the host/request-list state modeled on the working 8 Pro production path: install both UTRLBA and UTMRLBA, disarm the AH8 idle timer, and make CFG2/clk\_req and NOP-first selectable for comparison.
- 2026-12-23 kernel patch and images: the normal patch no longer gates UTMRLBA, so both list bases are unconditional; the bringup patch clears AH8 and adds the \`kebabsmmu\`/\`kebabclkreq\`/\`kebabnonop\` switches. kerneltest12/13/14 boot hashes are cc1bc061/e785bde4/51c9a076 \(kernels 3efcc244/3efcc244/45ada596\); kerneltest15 and kerneltest16 \(same kernel 45ada596\) are prepared and unflashed.
- 2026-12-23 sync: docs/patches/unixnu-bootimg-dtb.patch is rebased to upstream UniXNU 6a8a363 after upstream added header\_version&gt;=3 flags and append\_dtb support; it is scoped to header version 2 with append\_dtb. The build configuration is unchanged and the local framework fork is 2bcdaf2.

### Completion criteria {#packaging-completion}

- The boot image loads, the menu appears and the kernel is entered.

### Current limits {#packaging-limits}

- The current baseline is normal firmware 09f91d4 + kernel d0787ff9... + image 3edcb524...; it reaches SpringBoard and runs more than ten minutes without reset. The older kerneltest14/15/16 observations are historical.
- The XNU series now has 44 active entries; the panic-restart-filter and launchd-disabled patches are applied before payload packing. Each kernel rebuild still requires the watchdog-owner policy and the AppleARMCPU xpu patch.

### Next action {#packaging-next_action}

- Use image 3edcb524... and kernel d0787ff9... as the baseline; keep --trust-cache and --data-ramdisk in payload builds and armcpu-spi-ipi=0 in boot args.
- Run scripts/porting-record.py check after each kernel/patch change and add findings to the affected areas.

### Evidence {#packaging-evidence}

- `device`: [The image boots to the menu, the payload volume mounts and the kernel entry bar appears after the DarwinBoot hand-off.](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/docs/bring-up.md)
  Command: <code>fastboot flash boot_a out/probe-final-boot.img; fastboot reboot</code>. Revision: `97f6fea12dae49a1bbc30ccd22c098b82b97dbe4`.
- `source`: [Firmware preflight: applies docs/patches/darwinboot-kebab.patch to the DarwinBoot component \(idempotent\); the payload no longer needs a preflight, it is the boot image Android ramdisk.](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/scripts/kebab-firmware-preflight.py)
- `host`: [Build completed with upstream UniXNU d85c45e8 and uefi-kebab fe6fb2bf: kernel.macho 2d093b3c... \(46,956,544 B\), payload.img 812bb10c... \(67,108,864 B\), boot.img f42cf528... \(10,326,016 B; firmware FDT 8ba6ed34..., FD 35b0360f...\).](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/docs/bring-up.md)
  Command: <code>scripts/package.sh --os 17 --uefi ../uefi-kebab</code>. Revision: `c161729e3340dc13790f8ad16160b56dd85d7622`.
- `device`: [The KB2000 booted the 2026-12-19 build \(boot.img sha256 f42cf528..., kernel 2d093b3c...\) to the UniXNU menu; selecting the xnu entry started the kernel with the format-2 ADT. The kernel reaches bsd\_init and vfs\_mountroot and loops on the UFS root: KEBAB UFS: root unavailable: 22, bdswp: open failed 19 for dev 0x6000000, vfs\_mountroot: can't setup bdevp, cannot mount root, error = 19. No panic is visible. Screenshot sha256 651f78c3....](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/docs/bring-up.md)
  Command: <code>fastboot flash boot_a out/kebab/ipados-17.7.11-21H461/kebab/boot/boot.img; fastboot reboot</code>. Revision: `c161729e3340dc13790f8ad16160b56dd85d7622`.
- `device`: [Images fda9930... \(kernel 2d093b3c, diagnostic flags\) and f40dfe76... \(kernel 251b7a17, normal UTRL args\) boot the menu and reach XNU; both end at the first doorbell, MARK\_PRE -&gt; 900E. The UEFI stack does not unblock the first doorbell.](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/docs/bring-up.md)
  Command: <code>fastboot flash boot_a out/kebab/ipados-17.7.11-21H461/kebab/boot/boot.img; fastboot reboot</code>. Revision: `f2e686a985e3531c03a934f3cbe554223993e732`.

## Diagnostics {#diagnostics}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#diagnostics-inputs}

- Panel as the only output
- kernel entry probe and timed reset from patch-xnu-entry-probe.py

### Configuration {#diagnostics-configuration}

- DEBUG output routed to the framebuffer console
- entry\_probe\_reset\_delay with entry\_probe\_reset\_after and entry\_probe\_reset\_in selects the bisect point

### Procedure {#diagnostics-procedure}

- Build the payload with the probe, flash, boot and read the panel
- A reboot after the delay means the probe point was reached

### Development findings {#diagnostics-findings}

- The earlier XNU bring-up patches \(staging markers, timed resets, probe variants\) moved to \`docs/patches/xnu-history/\` and are out of the series; the active series is the bring-up patch plus the \`/arm-io/ufshc\` patch.
- The 2026-12-19 sync moved the framework to upstream UniXNU \`main\` \`d85c45e84d3f24dda380e03fcc55a92b5a17f526\` \(the fork was fast-forwarded to it\) and the firmware fork to \`fe6fb2bf281cf641c2860afb0919361c9ab998f0\` \(Mu-Silicium \`main\` \`01ab3b326166a2f04d505b655bea8e755560a3b2\` merged\). The framework pins ArmCpu \`1e2da726\`, ArmDTPlatform \`e8bd8d5\`, DarwinBoot \`f4fda813\`, XnuPrelink \`6f4a567b\` and the other component revisions in \`components.toml\`. \`docs/patches/darwinboot-kebab.patch\` is rebased to DarwinBoot \`f4fda813\` \(upstream now retries \`GetMap\` 16 times; the patch keeps the DRAM-base \`AllocateWindow\` preference and the 16 \`ExitBootServices\` retries\). \`docs/patches/unixnu-bootimg-dtb.patch\` still applies to the unchanged \`scripts/unixnu/bootimg.py\` because upstream main only appends the device tree to the kernel while the 8T ABL requires the header dtb field.
- kebabfwlogfull=1 prints keyword lines from the whole firmware ring, and kebabfwlogstop=1 \(added 2026-12-20 and tested on hardware, image fwlogstop-60a05d38-boot.img\) reprints the ufs/UFS lines as \`FWU\|\` and halts before any host reset or doorbell, so the panel shows the UEFI UFS-stack evidence. The \`\[KUFSUFS\]\` traces and platform-callback phases are DEBUG\_ERROR lines and reach the ring.
- The firmware-side diagnostics are the panel text log, the firmware log ring \(\`kebab\_fwlog=1\`\), the USB recorder \(\`usb225.py\`\) and the boot checkpoint ring. \`KebabRpmhDumpDxe\` was removed from the firmware working tree because it halts the board on purpose. \`.gitattributes\` marks \`\*.patch\` as binary \(\`-text\`\) so the CRLF context lines survive the commit and \`git apply\` still matches the CRLF edk2 files.
- Stage bars mark kernel entry and the point just before the MMU is on; a timed reset is the only signal available once the kernel runs without a console.
- A probe registered after the exit-boot-services notifications proved those notifications never returned; skipping them made the hand-off complete.
- Probes can mislead: an inline-assembly probe hardcoded to an identity mapping crashes after arm\_vm\_init closes that mapping and looks like a kernel hang.
- A checkpoint ring at 0xB9000000 and a BSS probe were tried. A one-stub BSS write + dc cvac + PSCI reset reboots, but the next reader still reads no prefix, so normal DRAM does not carry the flag across the reset; the 0xB9000010, 0xC0001000 and 0x200001000 probes behaved the same way.
- pram 0x17F00FE0 is the panic-log page that survives the reset. UEFI leaves it unmapped; a reader that adds it to the GCD and sets it uncached with gDS-&gt;AddMemorySpace and gDS-&gt;SetMemorySpaceAttributes was built, together with a one-stub ml\_phys\_write\_byte\(0x17F00FE0,1\) + reset image \(out/prammap-boot.img\).
- Do not clear the flag page from the firmware: pram may be read-only to UEFI and the kernel clears its own BSS. The prefix check must accept only the value 1, not any non-zero byte.
- debug=0x144 enables a branch that calls SecureDTLookupEntry on /chosen/iBoot and stalls before any IOKit code, so debug stays out of kernel\_args.
- The 2026-10-29 chain uses entry\_probe\_reset\_after and entry\_probe\_reset\_in on \_InitIOKit and IOPlatformExpertDevice::init: the patched bl performs the call, waits six seconds of the 19.2 MHz counter and issues PSCI SYSTEM\_RESET, so one flash answers exactly one question.
- 2026-10-30 bisection of IODeviceTreeAlloc: the checkpoint after IODeviceTreeAlloc did not fire, the one after the first child MakeReferenceTable fired, getRegistryRoot fired and IORegistryIterator::iterateOver fired, which left the interrupt-mapping loop as the stall.
- The device tree carried interrupts and interrupt-parent on the gic node. IODTFindInterruptParent resolves the phandle through gIODTPHandles, which AddPHandle fills only from AAPL,phandle; the ADT has none, so the parent was NULL and IODTGetICellCounts\(NULL\) dereferenced it. A CPU exception screen after repeated resets is the bootloader crash dump for that fault.
- Removing the gic interrupts property from dts/kebab.dts clears IODeviceTreeAlloc, InitIOKit and ConfigureIOKit; the kernel now reaches initialize\_screen in kernel\_bootstrap\_thread.
- kernel\_bootstrap\_thread calls PE\_init\_iokit, then initialize\_screen, vm\_commpage\_init, mac\_policy\_initmach, OSKextRemoveKextBootstrap, machine\_lockdown, kernel\_do\_post, PE\_lockdown\_iokit, vm\_set\_restrictions and kperf\_init\_early before bsd\_init.
- 2026-10-30, after the gic fix: the checkpoint after PE\_init\_iokit fired, and the one after ConfigureIOKit fired too, so InitIOKit and ConfigureIOKit both return.
- kernel\_bootstrap\_thread runs kernel\_startup\_initialize\_upto\(16\) \(THREAD\_CALL\) right after PE\_init\_iokit; that checkpoint fires. The next checkpoints - after initialize\_screen, mac\_policy\_initmach and vm\_commpage\_text\_init - do not, so the stall is in vm\_commpage\_init.
- vm\_commpage\_init calls commpage\_populate, whose first call is pmap\_create\_commpages; it is the current bisection target.
- vm\_commpage\_init calls commpage\_populate, whose first call is pmap\_create\_commpages. The checkpoint after pmap\_create\_commpages did not fire, and inside it the one after the second pmap\_enter\_options\_addr did not either, so the commpage pmap creation stops in its first half \(page allocation, pmap\_create\_options, ASID or the first enter\).
- Replacing vm\_commpage\_init and vm\_commpage\_text\_init with ret lets the boot continue; the next checkpoint after OSKextRemoveKextBootstrap still fails, so the stall moves into mac\_policy\_initmach, vnguard\_policy\_init, dtrace\_early\_init, sdt\_early\_init or OSKextRemoveKextBootstrap.
- The stall after the commpage is mac\_policy\_initmach: the checkpoints after vnguard\_policy\_init and dtrace\_early\_init never fire and the one after mac\_policy\_initmach does not either.
- mac\_policy\_initmach calls load\_security\_extensions\_function, which the libsa KLDBootstrap static constructor points at bootstrapLoadSecurityExtensions. That walks com.apple.\* kexts and calls OSKext::loadKextWithIdentifier for every kAppleSecurityExtension kext, so the boot is now inside prelinked kext loading \(AMFI and friends\) before PE\_lockdown\_iokit.
- Inside KLDBootstrap::loadSecurityExtensions the checkpoint after OSKext::copyKexts already fails, and the one after the first OSKext::loadKextWithIdentifier fails too, so the boot stops in OSKext::copyKexts itself.
- OSKext::copyKexts takes sKextLock with IORecursiveLockLock and then copies sKextsByID with copyCollection. Nothing else in this path runs, so either the lock is held by another thread \(deadlock\) or the kext registry is not usable at this point.
- The sKextLock acquisition inside OSKext::copyKexts returns, so the lock is fine and the stall is sKextsByID-&gt;copyCollection\(\).
- OSKext::initialize creates both sKextLock and sKextsByID and asserts them, and \_\_PRELINK\_INFO lists 38 bundle identifiers, so a valid registry of that size should copy instantly; the copy is most likely faulting on a corrupt entry recorded by readStartupExtensions rather than looping.
- Correction, 2026-10-31: OSKext::copyKexts has three callers - KLDBootstrap::loadSecurityExtensions, KLDBootstrap::loadKernelExternalComponents \(which runs inside InitIOKit\) and IOCatalogue::resetAndAddDrivers. The 2026-10-30 checkpoint inside copyKexts therefore fired during InitIOKit, not at mac\_policy\_initmach, and patching the whole function broke InitIOKit so every later checkpoint failed.
- With only the copyKexts call inside loadSecurityExtensions neutralised, the checkpoint after OSKextLog at the top of that function still does not fire, so the stop is at that log call or the jump into the bootstrap segment rather than in the kext registry copy.
- 2026-10-31 chain with kernel-bsd9: startup step 16, initialize\_screen, vm\_commpage\_init, vm\_commpage\_text\_init, mac\_policy\_initmach, vnguard\_policy\_init, dtrace\_early\_init, sdt\_early\_init, mbuf\_tag\_init all return; machine\_lockdown, kernel\_do\_post and PE\_lockdown\_iokit only return because they are patched out.
- The stop after that is vm\_set\_restrictions, whose argument is machine\_info.max\_cpus and whose body starts with assert\(num\_cpus &gt; 0\); machine\_conf derives the value from the topology max\_cpu\_id, so a zero there panics before kperf\_init\_early and bsd\_init.
- Checkpoints at or after ml\_set\_interrupts\_enabled\(1\) never fire unless that call is nop'd, which is why the earlier bisection reported contradictory results: with IRQs unmasked the checkpoint cave cannot complete its wait either.
- With kernel-bsd11 the checkpoint after kperf\_init\_early fires: the whole kernel\_bootstrap\_thread completes and bsd\_init is entered. The checkpoint after bsd\_init does not fire, so bsd\_init itself now holds the boot.
- A plain ret on kernel\_do\_post sent the boot to the Assert path at 0xfffffff007984414 because cbnz w0 tested a garbage return value; returning zero fixes it.
- Inside bsd\_init the boot stops in throttle\_init: the checkpoints after throttle\_init and after its first thread\_call\_allocate never fire, while the earlier bsd\_init calls \(platform\_stall\_panic\_or\_spin, whose stall value is disabled\) do not stall.
- throttle\_init first calls throttle\_init\_throttle\_window, which reads three kern.io\_throttle\_window\_tier\* defaults through PE\_get\_default. Restoring the real PE\_get\_default and replacing it with a clean mov x0,\#0; ret both leave the stop unchanged, so the PE\_get\_default bring-up patch is not what blocks it; the remaining suspects inside throttle\_init are its PE\_parse\_boot\_argn calls and the lck\_mtx\_init of each throttle lock.
- throttle\_init stops in thread\_call\_allocate, which does not reach zalloc but kalloc\_type\_impl\_internal, the typed allocator; setup itself is trivial, so the allocation is what blocks.
- bsd\_init's first printf also never returns: kprintf's disabled-output branch calls os\_log\_with\_args, and printf itself formats through console\_printbuf\_putc, which needs a console that PE\_create\_console and vcattach currently never create. Patching os\_log\_with\_args out is not enough; patching printf out moves the boot to kauth\_init, which then does not return either.
- The interrupt controller is not part of the kernel image: the symbols are ArmCpu::mapGic, ArmCpu::prepareGic and ArmCpu::enableGic in the prelinked AppleARMCPU kext. Without kext loading and IOKit matching there is no GIC, so the bring-up kernel has to keep IRQs masked, and every wait that needs an interrupt or a timer never returns.
- The devicetree generator added the arm-io window base to the GIC reg but pe\_arm\_map\_interrupt\_controller already maps soc\_phys + reg, so the GIC and timer landed at 0x2EA00000 instead of 0x17A00000. The injected reg now keeps the window offsets \(0xa00000, 0xa60000\) and the mapping resolves to the real addresses.
- Restoring the real PE\_lockdown\_iokit \(IOKit matching\) with the printf/os\_log/throttle stubs in place still does not return, so driver matching is the next thing to walk.
- PE\_lockdown\_iokit is zalloc\_iokit\_lockdown\(\) followed by a tail branch to StartIOKitMatching; StartIOKitMatching calls IOPlatformExpertDevice::startIOServiceMatching, which stops in IOWorkLoop::workLoop, whose first step is OSObject\_typed\_operator\_new - so the stop could never be about drivers: it is kalloc\_type\_impl\_internal.
- kalloc\_type\_impl\_internal ends in zalloc\_ext with the Z\_NOFAIL flag set, and Z\_NOFAIL retries forever; with one CPU, no interrupt controller and IRQs masked, a zone that cannot reach a page never returns. ArmCpu::start \(drivers/ArmCpu/ArmCpu.cpp\) is what would call prepareGic/mapGic/enableGic, so the GIC, the kext matching and the allocator are one dependency cycle.
- 2026-12-19: docs/patches/darwinboot-kebab.patch was rebased for upstream DarwinBoot f4fda813 \(GetMap 16 retries are upstream; the DRAM preference and ExitBootServices 16 retries remain\). The panel log, firmware log ring, USB recorder and checkpoint-ring channels are unchanged; the boot image firmware FDT is now staged from .cache/firmware/live.dtb.
- 2026-12-20: kebabfwlogstop=1 was built and tested: it dumps the firmware ring, reprints lines containing ufs/UFS as FWU\| and halts before the host reset; the UEFI patch adds \[KUFSERR\] \(UIC UCRDY/UCCS wait, UIC result/arg2/arg3, HCS/IS/DP\) and \[KUFSOK\] milestones \(controller init, NOP IN, device init, LUN mask, ExtScsiPassThru installed\). The panel log and firmware ring remain the only transports; the SkipLinkStartup build crashed to 900E before the kernel could print the ring. docs/patches/darwinboot-kebab.patch applies to DarwinBoot 28bf7ae and docs/patches/unixnu-bootimg-dtb.patch is rebased to upstream main f10b5e9.
- 2026-12-20: the docs/patches/mu-basecore-kebab.patch copy was refreshed to the uefi-kebab b271003 patch that the build applies, so the \[KUFSERR\]/\[KUFSOK\] diagnostic messages described here are visible in the device reference copy too.
- 2026-12-21/22 diagnostics: the kernel logs SMMU IDR2/SMR/S2CR/CBAR/CBA2R/SCTLR, global fault registers after the doorbell, CFG2/AH8, GCC branches, ICE bypass, NOP\_PRE/NOP\_WR/NOP\_DONE, and RPMh cmd-db/RSC/TCS lines. The SMMU fault read after MARK\_C showed gfsr=0; the first BCM log stopped after SN7 addr/levels before the vote line, with TCS control 0x01000000. kebab233a was parsed after allocation; after the fix the device-mapped window hit bzero/dc zva. The UEFI stack is removed, so its \[KUFSOK\]/\[KUFSERR\] prints no longer run.
- 2026-12-22 kerneltest9 vs kerneltest10 isolated the TCS hang: setting IRQ\_ENABLE to 0x7 made the BCM vote stall after prectrl; leaving it at 0x1, polling CMD\_STATUS/TCS idle, and printing armed/triggering/triggered let all six votes complete. The NOP still leaves DBR 0x1, and no NOP\_DONE or timeout line appears \(operator-confirmed\); the console is the only evidence beyond USB silence.
- 2026-12-22 kerneltest11 photos show SN7, SN0, SH0, MC0, ACV, SN11, SH4 and CN0 all done 1 cmdst 0x10101 status 0x1 irq 0x0 ctrl 0x0; ACV vote\_x 0x0 vote\_y 0x8. NOP\_WR still reads DBR 0x1 and the console has no line below it. The next build must add host/list diagnostics and compare the working reference path.
- 2026-12-23 photos: kerneltest12 black-screened before the menu; kerneltest13 shows the UFSDxe state but the kernel's UTMRLBA readback is 0x9a126000; kerneltest14 shows both bases read back as 0x206f30000/0x206f33000, ah8timer 0, and NOP\_WR DBR 0x1. kerneltest15/16 are prepared.
- 2026-12-23 sync: the bootimg patch rebase is build-only; no new hardware measurement. kerneltest15/16 remain prepared and unflashed.
- 2026-12-24 photo re-read: the kerneltest14 console prints \`\[Di\]sabling local signing due to allow3rdParty = false\` after NOP\_WR, so other CPUs and the framebuffer console are alive; the UFS polling context may be the only wedged CPU. Correct K14 values: DMA PA 0x206f30000, UTRLBA 0x206f30000, UTMRBA/readback 0x206f33000, SMMU IDR0 0x4c017e57, CFG2 0x3f011300.
- 2026-12-28: the USB CDC-ACM console is hardware-validated and carried all 2026-12-27/28 runs, including panic lines. kebabfastboot=1 arms the PM8150 PON FASTBOOT reason at boot and the console FASTBOOT\! command maps to panic\("KEBAB FASTBOOT\!"\); a real panic, userland reset or watchdog reset therefore lands in fastboot.
- Historical: the delayed reset capture ended with normal APFS/display lines and no panic line; IOWatchdog disable captured watchdogd SIGTRAP crit=0x1. This was fixed by the 2026-12-29 panic filter and launchd disabled policy.

### Completion criteria {#diagnostics-completion}

- A failed boot leaves enough on the panel or over a transport to identify the failed stage.

### Current limits {#diagnostics-limits}

- The panel, firmware log ring and USB CDC-ACM console are the verified transports; USB CDC-ACM is now the primary channel.
- The delayed reset is resolved: the panic filter preserves the panic text and the launchd disabled policy removes the thermalmonitord timeout. The console now flushes panic output before halt/restart.

### Next action {#diagnostics-next_action}

- Keep the panic-restart filter and the launchd disabled policy; use the flushed panic text for any future failure.

### Evidence {#diagnostics-evidence}

- `device`: [Seventeen exit-boot-services notifications, a hung notification phase and a passing hand-off after skipping them; kernel entry, MMU enable and \_machine\_startup all confirmed by bars and timed resets.](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/docs/bring-up.md)
  Command: <code>flash each bisect image and photograph the panel</code>. Revision: `97f6fea12dae49a1bbc30ccd22c098b82b97dbe4`.

## cellular {#cellular}

`planned`

### Hardware and dependencies {#cellular-inputs}

- Snapdragon X55 modem on SM8250, reached through QMI/QRTR; firmware and EFS/NV data live on the board storage
- No cellular component is selected in board.toml \[components\]

### Configuration {#cellular-configuration}

- No modem driver in the kernel configuration; CONFIG\_XNU\_\* keeps every mobile baseband interface off
- No modem transport, firmware partition or SIM inputs are listed in proprietary-files.txt yet

### Procedure {#cellular-procedure}

- Not started: no firmware load, QMI service probe or QRTR socket has been attempted on the device

### Development findings {#cellular-findings}

- The board.toml boot-image changes \(ramdisk\_compression, ramdisk\_offset, ramdisk\_max\_bytes\) and the DTS bootloader identification properties do not change the cellular inputs: no modem component, firmware or QMI/QRTR transport is selected yet.
- Cellular is outside the current scope: the port has not reached the baseband, so the modem stays in the state the bootloader leaves it in
- 2026-12-19: board.toml and proprietary-files.txt changed in the upstream sync and firmware FDT move \(the live DTB cache is now a build input\); no modem, firmware or driver state changed, and cellular stays planned.
- 2026-12-20: board.toml gained the kebabfwlogstop diagnostic boot argument and docs/bring-up.md the UFS firmware-log evidence; no modem component, firmware partition, QMI/QRTR transport or SIM input changed, and cellular stays planned.
- 2026-12-22: board.toml, feeds.toml and unixnu.lock changed for the upstream sync and the kernel UFS boot args \(kebabgcc=1, kebabbcm=1\); no modem component, firmware partition, QMI/QRTR transport or SIM input changed, and cellular stays planned.
- 2026-12-23 boot args: removed \`kebabbcm=1\`, added \`kebabsmmu=0 kebabclkreq=0\`; the kernel still installs both list bases and clears AH8. The latest flashed image \(kerneltest14\) stops at NOP\_WR DBR 0x1; the RPMh BCM votes remain proven when re-enabled.

### Completion criteria {#cellular-completion}

- Active once a cellular component is selected and a QMI/QRTR service answers on the device

### Current limits {#cellular-limits}

- No modem firmware, QMI/QRTR transport, SIM identity or data-session work has started
- Current boot args use kebabsmmu=0 kebabclkreq=0 with no BCM vote; the first NOP still stops at DBR 0x1.

### Next action {#cellular-next_action}

- Record the modem firmware files and partitions in proprietary-files.txt before selecting a cellular component
- No further board-argument change until the UFS first-command result.

### Evidence {#cellular-evidence}

- `source`: [The 2026-12-19 board.toml boot-argument change enables the normal UFS test and firmware-log scan; no modem, firmware or QMI/QRTR input changes, so cellular stays planned.](https://github.com/chizuki67889/UniXNU-kebab/blob/a521d66f3bd7d9ce161fe38189bffc1132593551/docs/bring-up.md)

</div>
