# Xiaomi Pad 5 Pro Wi-Fi \(M2105K81AC\) \(crystalWinter666\)

[crystalWinter666/UniXNU-elish](https://github.com/crystalWinter666/UniXNU-elish)

<div v-pre>

Xiaomi Pad 5 Pro Wi-Fi \(M2105K81AC\). Run85 reached the iPadOS 17.7.11 \(21H461\) lock screen and SpringBoard home screen from UFS boot\_b with Setup pre-completed in the writable APFS RAM seed. System and SystemOS remain read-only on UFS. Run84's RAM-booted NT36523 candidate responded to a physical bottom-to-top swipe on Hello with matching GPIO/SPI/HID diagnostics. Data persistence remains unverified.

Source record: [porting.toml](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/porting.toml), `244061c315de95bf7c3bb795de4d4f29a0832260`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `planned` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `planned` |
| [Memory and DMA](#memory) | `planned` |
| [Storage and root](#storage) | `planned` |
| [Display](#display) | `implemented` |
| [Input](#input) | `device-verified` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [cellular](#cellular) | `not-applicable` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `planned` |

## Configuration {#configuration}

`planned`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`, `QcomGeniSpi`.

### Hardware and dependencies {#configuration-inputs}

- Read-only Android identity: M2105K81AC/elish, SM8250-AC soc\_id 356 revision 2.1, CPUs 0-7, display 1600x2560; Linux MemTotal is 7775836 kB and is not a DRAM map.
- UniXNU profile ipados-17.7.11-21H461 selects iPad7,1/J120AP.

### Configuration {#configuration-configuration}

- board.toml identifies Wi-Fi elish and the target OS profile; feeds.toml and unixnu.lock contain matching pins for all nine declared Git sources.
- Stage 1 selects only ArmDTPlatform, ArmCpu, SoftwareAES, XnuPrelink and DarwinBoot; memory and UEFI readiness remain gated. The measured userdata geometry is recorded in \[userdata\].
- The complete kernel archive array retains the inherited build-mockfs-fixture.py after SoftwareAES bindings.
- package/LinkStubs.c defines the optional arm64\_platform\_sleep\_hook as null so static kernel linkers can resolve ArmCpu's weak import; platform sleep remains disabled by default.
- \[package\] unixnu points to the sibling UniXNU checkout, matching the package wrapper's relative-path contract.

### Procedure {#configuration-procedure}

- Ran elish\_defconfig, status --json, record validation, static preflight, tree assembly and release --check --no-deps; the patch plan contains 62 entries.
- On the current Linux host, scripts/check-elish.py --static-only passed and dtc -I dts -O dtb compiled the board DTS to /tmp/elish-check.dtb \(SHA-256 34e4b5d32942f829d1e44211cc7939b0265d25ff41dd4019f820939ee81d3293\).
- Ran ./scripts/package.sh --check --os ipados-17.7.11-21H461; dependencies, target IPSW inputs, defconfig, and all 62 patches resolved. The fetch normalized the generated unixnu.lock header without changing pinned commits.

### Development findings {#configuration-findings}

- The Wi-Fi elish target is distinct from 5G enuma. The sibling Format 2 draft had copied enuma's userdata geometry and an unverified DRAM size; those values are no longer used.
- The format2-device branch has an independent history in the core repository; CI uses the previous commit on that branch instead of comparing it with the unrelated core main branch.
- The package wrapper's ../UniXNU-elish default resolved back to this device checkout; it now names the core repository directory, ../UniXNU.
- A kernel build exposed that replacing inherited archive arrays also omitted build-mockfs-fixture.py; the XNU link required its generated archive because CONFIG\_XNU\_SOURCE\_MOCKFS is enabled.
- The Linux cctools ld64 final-link test rejected the ArmCpu weak import when unresolved; the device link-stub archive now provides a null pointer definition, leaving platform sleep off unless explicitly enabled.
- 2026-11-24: The board enables payload.adt.loader\_inputs=true. run04 proved FAT discovery/EBS with an older ADT; run05 rebuilt and read back the property but did not return USB, so the runtime input record is pending recovery. See reports/elish-loader-fat-initrd-20261124.md
- The device build selects RamBlock through bind-elish-ram-block.py and supplies a 4 GiB XNU window. The resulting 21H461 Restore boot reached Apple PID 1 in run28.
- The opt-in loader probe manifest now records the reset and clock prerequisites for UFSHCI queue snapshots. The normal board profile excludes the diagnostic.
- The board enables the XNU source-storage root audit and SystemOS union startup. The UFS driver supplies the verified-media callbacks. Run56 confirmed the UFS System root and Apple launchd PID 1. Restore retains its separate RamBlock path.
- board.toml sets \[payload\] boot\_menu\_theme to oc-like for local and CI builds. A build can override it with --boot-menu-theme.
- The archive list adds AppleKeyStoreState and the 21H461 GopFramebuffer archive recipe. The ADT sets display-scale=2 for the 1600x2560 panel.
- QcomGeniSpi is now selected through the board NT36523 recipe; the kernel boot option elish-touch=1 gates all touch hardware operations.
- Run81e uses the run79 local profile and appends the transport and opt-in HID archives. The original run80 ADT is copied unchanged; the touch hardware remains gated by elish-touch=1.

### Completion criteria {#configuration-completion}

- The selected components and patch order appear in status; all declared source commits match unixnu.lock; board, README and porting record identify the same target.

### Current limits {#configuration-limits}

- Run79 validates the Hello screen for the exact diagnostic image. Production prelink qualification fields remain false. Setup completion and Data persistence are untested.

### Next action {#configuration-next_action}

- Repeat the verified RAM Data boot in graphics mode and inspect the GOP display integration before adding other hardware drivers.

### Evidence {#configuration-evidence}

Collect evidence using the next action.

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- The stock ROM directory /root/repo/elish\_os1.0.2.0 contains 28 image files \(about 8.2 GB\). vendor.img is ext4 and its build.prop confirms Xiaomi/elish, M2105K81AC, Android 13 V816.0.2.0.TKYCNXM. Relevant image and installed-slot hashes are recorded in HANDOFF.md and the UEFI porting record.
- The supplied xbl.img SHA-256 is 9a3a3bb92e6cf478b227f70dd1bd140fde32982994a6c34a07bd314ea0acb72f. Its embedded uefiplat.cfg records the UEFI FD, stack, DXE heap and display reservation. The selected PlatConfigFileName is uefiplatLA.cfg, whose contents and lookup source remain unresolved. Details are in the UEFI Platforms/Xiaomi/elishPkg/PORTING.md and reports/elish-xbl-config-lookup-20261124.md.
- The XBL firmware volume contains candidate SimpleTextInOutSerial, DisplayDxe and UFSDxe modules. The extracted elish UFSDxe PE32 SHA-256 is ffeaed467f8251b7e30a45075da84a1c563e2bac7dc4be0f79f0ed49a88b8dc9 and matches alioth and pipa catalog copies. DisplayDxe SHA-256 is 6c6351c3c770d4f698e5e22097021fe8d20d35a8d4181df05676a48c4347f425. No candidate has been copied into the elish FD.
- The stock XBL EnvDxe PE32 hash 62e81b81dc507a5ecd2e9e2d732c3e642c7c107bcdd51a236bbc029800b645ed and SmemDxe PE32 hash 4ad21b61ab64d1d91403403c8ce23b60648a2fb29c781fe4a7cb5a3996d727aa match alioth and pipa catalog binaries. EnvDxe contains the RAM Partition protocol path. Android does not export the SMEM table or UEFI memory map through the available read-only interfaces.
- The elish UEFI checkout uses Mu-Silicium revision 66421cb7bb5694843aec8de1ca3d1de4c20cca38 and Mu\_Basecore revision cfb93724a06ff86ff5ba971413368a7809ee42a5. Its embedded memory map is static configuration evidence. Live FDT and RAM Partition entries agree on two DRAM banks. run04 and run06 captured successful final UEFI GetMemoryMap/ExitBootServices snapshots; run06 has 72 descriptors.
- Catalog UFSDxe DEPEX protocol GUIDs were statically traced to SmemDxe and SPMIDxe InstallMultipleProtocolInterfaces calls. The elish stock SmemDxe matches the catalog hash. The elish stock SPMI PE32 hash matches the catalog. Stock NpaDxe also matches and installs UFSDxe protocol GUID 79d6c870-725e-489e-a0a1-27e7a5d0cb35. XBL uefiplat.cfg sets EnableUfsIOC=0 and UfsSmmuConfigForOtherBootDev=1, matching elish ConfigurationMapLib. Runtime storage initialization remains unresolved. Full module comparison is in reports/elish-offline-audit-20261124.md.

### Configuration {#firmware-configuration}

- board.toml selects Platforms/Xiaomi/elishPkg/elish.dsc and Resources/Configs/elish.toml. The DSC/FDF include the elish memory/configuration maps, EnvDxe, SmemDxe, RamManagerDxe, optional ElishMemoryMapProbeDxe, UniXNU, DarwinBoot, UniXNURamDiskDxe, DiskIoDxe and FAT support.
- The current board sets ELISH\_MEMORY\_MAP\_PROBE=FALSE and ELISH\_LOADER\_PROBE=FALSE, and enables DEBUG-only ELISH\_RAMOOPS\_LOG. The elish FDF enables READ\_ENABLED\_CAP and READ\_STATUS on both firmware volumes so the DXE FVB can read them.
- The separate ElishLoaderProbeDxe uses direct ramoops writes and defaults to a 20-second timeout. With ELISH\_LOADER\_PROBE\_RUN\_KERNEL=TRUE it permits a diagnostic XNU checkpoint after successful ExitBootServices; the default probe captures the accepted map and warm-restarts without XNU.
- The separate ELISH\_LOADER\_PROBE\_SMMU=TRUE diagnostic reads IORT and SMMUv2 without modifying registers. Its run19 device capture found no IORT in the active ACPI configuration; SID 0x820 remains unattributed and UFS DMA is disabled.

### Procedure {#firmware-procedure}

- Parsed the XBL firmware volume read-only and recorded the UEFI FD, stack, DXE heap and display reservation in the elish UEFI package notes. Compared the XBL display reservation with the live FDT and identified a 1 MiB size difference.
- Read the active slot, XBL partition hashes and ROM-length prefixes over root ADB. The active slot is \_b, both slot pairs match, and the installed XBL/XBL config prefixes match the supplied ROM files byte-for-byte.
- Searched XBL FV PE32 sections for the RAM Partition protocol GUID. EnvDxe is the only match. Its PE32 hash matches catalog copies and its strings identify the SMEM memory-partition-table path. Android exports no debugfs or /dev/mem interface for reading that table.
- Initialized pinned Mu\_Basecore submodules and ran \`make -C BaseTools/Source/C -j8\`, then built the elish FD with \`./unixnu build firmware -D /root/repo/UniXNU-elish --uefi /root/repo/uefi-elish --edk2 /root/repo/uefi-elish/Mu\_Basecore -j 8\`. The 3 MiB FD build succeeded. Details are recorded in reports/elish-uefi-build-20261124.md.
- Built a firmware-only Android v3 probe image with \`./unixnu bootimg\`; its pack/unpack verification passed. It has an empty ramdisk and is not an iPadOS image. Added and compiled the optional ElishMemoryMapProbeDxe, then built a separate diagnostic image that prints the RAM Partition protocol and pre-application UEFI memory map to the framebuffer. Initial callback-based images were accepted by fastboot but produced no captured output.
- Installed hash-verified Ghidra 12.2 and Temurin JDK 25 outside the repositories, then analyzed xbl.img read-only with analyzeHeadless. The function and configuration findings are recorded in reports/elish-xbl-config-lookup-20261124.md.
- A screen capture showed two FV HOBs and successful FVB installation, followed by EFI\_ACCESS\_DENIED from GetFwVolHeader on both handles. FwVolBlockReadBlock returns this status when EFI\_FVB2\_READ\_STATUS is clear. Added READ\_ENABLED\_CAP=TRUE and READ\_STATUS=TRUE to both FV sections, rebuilt the 3 MiB FD, and verified attributes 0x000C0C06 and 0x00030C06. The corrected firmware-only Android v3 image was accepted by fastboot boot. The user reported reaching the installed system, and adb devices identified lineage\_elish. No partition write was run.
- Built separate 600-second probe images with synchronous DXE entry, APRIORI ordering and direct console output. The user later supplied four frames showing the Silicium title, 45-region MMU validation, successful platform HOB construction, DXE Core entry and memory-allocation HOB rows. The screenshots do not show the custom probe marker or its RAM Partition and GetMemoryMap output. The HOB rows and public pipa cross-check are transcribed in reports/elish-live-uefi-hob-observation-20261124.md.

### Development findings {#firmware-findings}

- The HII-order image reached the menu. Run04 subsequently confirms FAT config discovery and DarwinBoot EBS, superseding the earlier unknown handoff stage. XNU execution is unverified.
- The supplied stock image directory has no GPT/rawprogram layout file. The only raw-byte occurrence of uefiplatLA.cfg is the XBL reference; the vendor /firmware directory listing has no same-named file. No proprietary image has been copied into this repository.
- The XBL configuration display reservation is 0x9c000000+0x02400000. The live FDT reports 0x9c000000+0x02300000. The embedded PIL range is 0x86000000+0x0d200000, while the live FDT lists PIL and secure ranges from 0x86200000 through 0x92700000. The DBI Dump 0x9e400000+0x00f00000 is tagged NoHob/MMAP\_IO, while Linux /proc/iomem reports it as System RAM. The selected uefiplatLA.cfg and active UEFI map remain unresolved.
- EnvDxe is the only XBL FV PE32 containing the RAM Partition protocol GUID and matches the alioth/pipa catalog binary. The built FD includes EnvDxe, SmemDxe and RamManagerDxe. The Qualcomm RAM Partition entries and 47 pre-BDS descriptors were captured in the earlier ramoops run; run04 now also captures the accepted final ExitBootServices map. XNU memory ownership remains to be verified.
- The diagnostic FD is 3,145,728 bytes with SHA-256 8f797816d1b3ac59338c248a7ed17442d4f3878e5abc2fae80314811d6967548. The earlier 618,496-byte firmware-only image remains available with SHA-256 8b08c449b4af3a4ab13c07389a789c170a83d6c373b68dfe76dc959224fef349. The second DRAM bank endpoint was corrected to 0x280000000 from the live FDT, superseding earlier diagnostic-build hashes. The instrumented 622,592-byte Android v3 image has SHA-256 b2ccb5968d7cb30a462bf0f1c6deca84167ccb10c7f7a36782e07559c0fbf6d6. Both images have empty ramdisks. The instrumented image was accepted by fastboot, then the target disappeared from USB enumeration; no screen output was captured and no partition-write command was run. A rebuilt 120-second diagnostic image is 622592 bytes with SHA-256 f312ddfa2adacd2a48ef3d09e313765b668b1affe7e710426b3e3411fcd1e650 and has not yet been booted.
- After the diagnostic image produced no captured framebuffer output, the user directed that device detection attempts stop while offline work continues. The routine board firmware define now excludes ElishMemoryMapProbeDxe.
- Headless XBL analysis found FUN\_9fc107e0 requesting uefiplat.cfg through FUN\_9fc12890 and parsing Config, MemoryMap, RegisterMap, ConfigParameters and ChipIDConfig. FUN\_9fc10e14 stores ConfigParameters as key/value pairs. The embedded values name uefiplatLA.cfg and OsTypeString LA, while the consumer and source of that file remain unresolved.
- The first firmware trace identified missing READ\_STATUS bits in both generated FV headers as the cause of the DXE dispatcher failure. The permanent FDF correction is retained, and temporary Mu\_Basecore trace instrumentation has been removed. See reports/elish-dxe-fv-read-status-20261124.md.
- A fixed-FV RAM-only boot returned the device to its installed lineage\_elish system. The first memory-map probe used DEBUG\_INFO, which is filtered by the configured 0x8007EE0F debug mask. The rebuilt DEBUG\_ERROR probe output has not yet been observed.
- The user-provided screen frames identify Project Silicium for Xiaomi Xiaomi Pad 5 Pro Wi-Fi. They show MMU: 45 regions and map valid, SEC memory HOB completion, successful platform HOB construction, HOB list counts of 94 and 98, FV decompression, and DXE Core at 0x9b4c7000. The DXE Core HOB walk prints live allocation records including the 0x98900000-0x9bbfffff conventional DXE heap, the 0x9fc00000-0x9fefffff firmware volume, and the reserved 0xa0000000-0xafffffff kernel window. Full transcription, source correlation, image hashes and the public pipa map reference are in reports/elish-live-uefi-hob-observation-20261124.md.
- Two newly built 634,880-byte firmware-only Android v3 probes were accepted by fastboot while product was elish. The latest image, SHA-256 03b08a9f39c09038d2c4f57c5b0df0fbb754f6e23964d7a9c40507e2b5027cd0, has a 120-second hold after the probe display routine returns; Android ADB re-enumerated within 10 seconds. This does not establish whether the DXE driver ran or the platform Stall call advanced. The previously booted FDT probe property was absent from Android /chosen. No UEFI descriptors were captured and no partition was written. See reports/elish-memory-map-probe-20261124.md.
- Elish adapted the enuma warm-reset ramoops capture. A RAM-only boot recorded successful PcdDxe dispatch and reached CoreStartImage for EnvDxe; no return marker was captured. See reports/elish-uefi-ramoops-20261124.md.
- Enabling PcdBuildXblHobs restored the Info Blk HOB. On elish, EnvDxe then installed the RAM Partition protocol and dispatch advanced to the ConPlatformDxe HII assertion. HiiDatabaseDxe now precedes ConPlatformDxe in APRIORI. The HII-order image returned to fastboot after a RAM-only boot; USB storage enumeration after continue prevented log extraction.
- 2026-11-24: Run03 directly measured gzip vendor data before FAT at unaligned offset 0x11f0abb. Shared UniXNURamDiskDxe now preserves the full initrd disk and publishes a validated FAT32 suffix child; DarwinBoot validates the child and original raw parent. Run04 loaded config, selected xnu and accepted EBS with matching snapshot key, then intentionally reset without XNU execution. See reports/elish-loader-fat-initrd-20261124.md
- 2026-11-25 run18: Built and RAM-booted the post-VM marker image, then RAM-booted the pmsg readback image. The readback logged magic 0x4000 and complement 0, invalid; \_arm\_vm\_init return is unconfirmed. The readback console directly re-confirmed FAT payload, the 256 MiB window and ExitBootServices success, then stopped before XNU. See reports/elish-run18-run19-device-20261125.md.
- 2026-11-25 run19: The enhanced read-only probe found no IORT in the active ACPI configuration and read SID 0x820/mask 0x402/context bank 4 with S1 disabled. The SID remains unattributed to UFS. It captured successful ExitBootServices and stopped before XNU. See reports/elish-run18-run19-device-20261125.md and reports/elish-run19-iort-smmu-console-ramoops-20261125.txt.
- The read-only ElishLoaderProbeDxe integration and SMMU/IORT diagnostics were committed and pushed in the UEFI repository at crystalWinter666/uefi-elish revision d489a050255f90b9c011d25b95c15c1b12f382f0.
- The recorded run28 firmware entered DarwinBoot and handed off the 21H461 Restore payload in a RAM-only boot. The close-up shows green, blue, magenta and cyan checkpoints.
- Run35 extends the diagnostic-only UEFI hook with gated UFSHCI queue register reads. The DEBUG FD built successfully and remains untested on hardware.
- Run42 used the opt-in loader probe to read six OS/SystemOS layout samples after validating both GPTs. The probe stopped its queue and warm-restarted before DarwinBoot. Run56 used the separate firmware handoff that preserves the measured routes and leaves UFS commands to XNU.
- UniXNU selects the oc-like renderer from \[ui\].theme in the payload's EFI/UniXNU/unixnu.toml.
- Run80 reused run79's firmware and FDT. A normal reboot from Recovery loaded the installed Android v3 image from boot\_b and reached Setup Assistant on the internal panel.
- Run81e reuses the firmware carrier and FDT from run80; Android v3 readback matched the carrier byte-for-byte. The candidate does not provision QUP serial-engine firmware or reset the wrapper.
- The firmware-only ramoops viewer disables SEC ring initialization and reads the reserved console through DXE. The first viewer painted text, then PSCI reset loaded the installed image. The revised viewer uses validated PMIC warm-reset preparation with ring writes disabled.

### Completion criteria {#firmware-completion}

- The firmware enters UniXNU, publishes a validated framebuffer, exposes the initrd volume and preserves a measured memory map.

### Current limits {#firmware-limits}

- Run56 qualifies the firmware handoff for the tested warm-boot image through XNU UFS reads and PID 1. UFS cold initialization and full peripheral memory ownership remain unverified.

### Next action {#firmware-next_action}

- Preserve the measured UFS handoff in later RAM-only candidates and verify it separately if the firmware boot path changes.

### Evidence {#firmware-evidence}

- `source`: [The instrumented elish FD and 622,592-byte firmware-only Android v3 probe build successfully. A prior fastboot boot was accepted, then the target disappeared from USB enumeration. No framebuffer output was captured, so callback execution and reported memory remain unverified. Per the user's direction, device detection and diagnostic boot attempts are suspended while host work continues. Full build and historical result are in reports/elish-uefi-build-20261124.md.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-uefi-build-20261124.md)
- `host`: [Rebuilt the 3 MiB routine FD with ELISH\_MEMORY\_MAP\_PROBE=FALSE. FVMAIN.Fv.txt, FVMAIN.Fv.map and FVMAIN.inf contain no ElishMemoryMapProbeDxe entry. SHA-256 is 5c1cc81f58df5e255ea2e87e29169ae17e3f8aecbce464feb9ff16df13ba0b3e. No device operation was run.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-uefi-build-20261124.md)
  Command: <code>./unixnu build firmware -D /root/repo/UniXNU-elish --uefi /root/repo/uefi-elish --edk2 /root/repo/uefi-elish/Mu_Basecore -j 8</code>. Revision: `66421cb7bb5694843aec8de1ca3d1de4c20cca38`.
- `host`: [Ghidra analyzed the supplied XBL as AArch64 ELF and identified the uefiplat.cfg lookup and ConfigParameters handler. It did not locate the uefiplatLA.cfg consumer or file source.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-xbl-config-lookup-20261124.md)
  Command: <code>analyzeHeadless /tmp/elish-ghidra-projects ElishXbl -import /root/repo/elish_os1.0.2.0/xbl.img -postScript FindElishCfgReferences.java</code>. Revision: `208b47d20e87d3876fd862bb1f0ee0c17467b0c2`.
- `host`: [Built a routine 3 MiB FD with both FV read-status bits set and a separate 622,592-byte visible-output memory-map probe image. The probe PE32 contains the expected DEBUG\_ERROR output strings. The routine board setting remains ELISH\_MEMORY\_MAP\_PROBE=FALSE.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-dxe-fv-read-status-20261124.md)
  Command: <code>./unixnu build firmware -D /root/repo/UniXNU-elish --uefi /root/repo/uefi-elish --edk2 /root/repo/uefi-elish/Mu_Basecore -j 8</code>. Revision: `66421cb7bb5694843aec8de1ca3d1de4c20cca38`.
- `device`: [Fastboot accepted the corrected RAM-only image. The user reported reaching the installed system, and ADB enumeration identified lineage\_elish on M2105K81AC. No partition-write command was run.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-dxe-fv-read-status-20261124.md)
  Command: <code>fastboot -s ELISH_SERIAL boot /root/elish-build-20261123/UniXNU/out/elish/ipados-17.7.11-21H461/elish/boot/elish-dxe-fv-readable.img</code>. Revision: `66421cb7bb5694843aec8de1ca3d1de4c20cca38`.
- `device`: [Four user-provided screen frames show the elish Silicium title, successful 45-region MMU validation, HOB construction, DXE Core entry and runtime memory-allocation HOB rows. Source code and public pipa configuration cross-check the legible ranges. The custom probe marker, RAM Partition entries and full UEFI GetMemoryMap are absent.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-live-uefi-hob-observation-20261124.md)
  Command: <code>sha256sum /root/repo/IMG_3176(20261124-144243).PNG /root/repo/IMG_3177(20261124-144250).PNG /root/repo/IMG_3182(20261124-145145).PNG /root/repo/IMG_3183(20261124-145203).PNG</code>. Revision: `66421cb7bb5694843aec8de1ca3d1de4c20cca38`.
- `device`: [Warm reset and Android pstore export preserved the pre-return EnvDxe dispatch marker, with a successful PcdDxe dispatch earlier in the same log.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-uefi-ramoops-20261124.md)
  Command: <code>fastboot boot boot.img &amp;&amp; fastboot continue; adb root; adb exec-out cat /sys/fs/pstore/console-ramoops-0</code>. Revision: `66421cb7bb5694843aec8de1ca3d1de4c20cca38`.
- `device`: [Restoring Info Blk allowed EnvDxe to register RAM Partition and DXE to reach ConPlatformDxe, which asserted on missing HII String protocol.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-uefi-info-hob-20261124.md)
  Command: <code>fastboot boot boot.img &amp;&amp; fastboot continue; adb exec-out cat /sys/fs/pstore/console-ramoops-0</code>. Revision: `66421cb7bb5694843aec8de1ca3d1de4c20cca38`.
- `device`: [Working tree over recorded source baselines: FAT config, xnu entry, DarwinBoot request, 256 MiB window and EBS Success with accepted-snapshot=1. The probe reset before XNU. Log SHA-256 507186f7e5b12ccb5b32c45c31b761c752fa329ff3a9812b8ef08109a9ad1f97. run05 later did not return USB; its pstore is pending.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-loader-fat-initrd-20261124.md)
  Command: <code>adb reboot bootloader; fastboot getvar product; fastboot boot run04-fat-child/boot.img; fastboot boot backups/lineage-reader-boot.img; adb root; adb exec-out cat /sys/fs/pstore/console-ramoops-0</code>. Revision: `f03839d31a3f07e9e4b032fcf850ac0dfb9961a0`.

## CPU and interrupts {#cpu}

`planned`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Android reports CPUs 0-7 present. CPU topology, GICv3 and timer details come from the pinned SM8250 SoC source, not an elish XNU boot.

### Configuration {#cpu-configuration}

- ArmCpu is selected in stage 1; CPU nodes and interrupt handling are supplied by the SoC package.

### Procedure {#cpu-procedure}

- Build and boot only after memory and firmware inputs are verified; check each CPU entry and timer/IPI behavior separately.

### Development findings {#cpu-findings}

- Android reports the expected CPU count. The stage-1 DTS inherits the SM8250 CPU topology.
- Run28 reaches Apple PID 1 on the boot CPU. Run56 reaches PID 1 through the System boot path with the same CPU configuration. Neither capture records per-core bring-up.
- Run81e retains the run79 CPU configuration and the identical run80 ADT. The touch archive adds no CPU topology, affinity, timer or IPI settings.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- Secondary-core entry and per-core timer/IPI handling are unverified.

### Next action {#cpu-next_action}

- Capture secondary-core entry and per-core timer/IPI checkpoints separately.

### Evidence {#cpu-evidence}

- `device`: [Run72 used an ADT with four E and four P nodes on their original affinities. Its mobile lsd workqueue snapshot showed 4,349 fulfilled requests and zero pending requests.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run64-run65-gop-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run72-workqueue-admission/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.

## Memory and DMA {#memory}

`planned`

### Hardware and dependencies {#memory-inputs}

- Root ADB exported /sys/firmware/fdt \(845892 bytes, SHA-256 90cf1d5333e758f001a8e21ed4e78fc000ebf3b5502338f010435a2da292a663\). Its live memory node reports 0x80000000+0x3bb00000 and 0xc0000000+0x1c0000000. The FDT has 22 fixed and 12 dynamic reserved-memory children; the full list and /proc/iomem capture are in reports/elish-live-hardware-20261123.md. A follow-up root ADB check found no /sys/firmware/memmap, /sys/kernel/debug or /dev/mem interface, and no RAM Partition table information in pstore or dmesg. The live /soc/qcom,smem node is bound to qcom-smem and references no-map smem\_region@80900000 at 0x80900000+0x200000, but exports no SMEM nvmem device or /dev node.
- Recovery ADB on M2105K81AC/elish, serial ELISH\_SERIAL, ran as root on Linux 4.19.325-cip136-st20-perf-g6b34d2476532. Its FDT reports the same two DRAM banks; the raw FDT, /proc/iomem, /proc/meminfo and cmdline, hashes, and interpretation are recorded in reports/elish-recovery-memory-map-20261124.md.
- Core revision 71c5c6569bae6369c0e0f634df8b9bd5afc19139 requires one contiguous hardware memory range in scripts/unixnu/devicetree.py. The upstream iPadOS profile has no excluded-range consumer. Device patch elish-memory-excluded-ranges.patch adds that consumer to XNU 10063.141.1, and board.toml requests 16 excluded-range slots. The RAM Partition table and pre-BDS UEFI map have been captured. Run04 and run06 captured accepted final handoff maps; run06 has 72 descriptors. XNU use of the selected window remains unverified.

### Configuration {#memory-configuration}

- dts/elish.dts declares both root-ADB-measured DRAM banks. board.toml uses memory\_map=runtime-managed and payload.dram\_size=0x200000000. DarwinBoot obtains usable runs from the current UEFI map and the ADT reserves a 256 MiB owned window with 16 excluded-range slots for the target XNU consumer.
- The device XNU patch consumes /chosen/darwinboot-memory-excluded. The 64 MiB payload and Android v3 image now build on the host. Runtime descriptor values and the actual DarwinBoot allocation still require device confirmation.

### Procedure {#memory-procedure}

- Read /sys/firmware/fdt and /proc/iomem over root ADB, decoded both DRAM tuples and all reserved-memory children, and configured the measured banks in the DTS. The supplied firmware screenshots were then checked against the DXE Core HOB printer and the elish XBL-derived map. The full UEFI map and DarwinBoot allocation remain to be observed.
- Booted Recovery and read /sys/firmware/fdt, /proc/iomem, /proc/meminfo and /proc/cmdline through root ADB. Saved the raw captures and hashes in reports/elish-recovery-memory-map-20261124.md.
- Audited the pinned DarwinBoot AllocateWindow/AllocateSpan branches and the target XNU arm\_vm\_init consumer. Ran the DarwinBoot memory-window, ADT-window and loader-input host tests against their synthetic-map models.
- Added the XNU excluded-range consumer in the device patch series and built the full target kernel. Ran the normal device package check, production DarwinBoot Mach-O parser, and all 65 XnuPrelink tests.

### Development findings {#memory-findings}

- The ramoops probe recorded both Qualcomm RAM Partition banks and 47 pre-BDS UEFI DRAM descriptors. Both banks match the live Linux FDT. Run04 records the final accepted DarwinBoot map and selected 256 MiB XNU window; XNU use of that window remains unverified.
- The measured DRAM banks total 0x1fbb00000 bytes and are separated by a 0x4500000-byte gap. The DTS exposes both measured banks. The Recovery FDT independently reports the same tuples. Its /proc/iomem records Linux System RAM resource extents with nested reserved and kernel code/data ranges. This confirms the Linux Recovery view, not firmware ownership. The shared ADT generator describes a contiguous hardware envelope, while DarwinBoot uses the runtime UEFI map to select usable pages and reports firmware-owned exclusions to XNU. A spanning envelope includes the gap, so the hardware range and loader-managed window remain distinct.
- The upstream iPadOS profile has no consumer for darwinboot-memory-excluded. The device patch adds a target-XNU parser that validates, clips, page-aligns, sorts and merges ranges, protects the kernel early allocation region, excludes pages from pmap/VM accounting, and leaves those physmap ranges unmapped. The board requests the excluded-range table with 16 slots.
- The supplied frames show the runtime DXE Core memory-allocation HOB dump. Readable ranges include the conventional DXE heap 0x98900000-0x9bbfffff and reserved kernel window 0xa0000000-0xafffffff, matching named rows in the elish XBL-derived map and public pipa configuration. HOB allocation records do not expose the full GetMemoryMap or Qualcomm RAM Partition table. The HOB evidence and exact transcription are in reports/elish-live-uefi-hob-observation-20261124.md.
- A RAM-only image with the UniXNU entry bars and six-second post-MMU reset returned to Android about 17 seconds after fastboot enumeration, consistent with the menu timeout, XNU probe delay and Android return. No display or serial output was captured, so this is indirect evidence of reaching the post-MMU XNU stage. See reports/elish-xnu-entry-probe-20261124.md.
- The ramoops dispatch trace reaches the driver start call for EnvDxe, the candidate RAM Partition protocol provider. Its return status, RAM Partition table, and UEFI descriptors remain unobserved.
- EnvDxe installed the Qualcomm RAM Partition protocol on elish after the Info Blk HOB was restored. The host-built DEBUG map probe writes the protocol entries and pre-BDS UEFI descriptors to ramoops. The diagnostic image captured the pre-BDS map on elish. This earlier run captured the pre-BDS map; run04 subsequently captured the accepted ExitBootServices map.
- 2026-11-24: Run04 directly captured the accepted EBS map: key 0x3ee, 73 descriptors, window 0xc007c000+0x10000000, head 0x6040000 EfiLoaderCode and remaining bytes EfiConventionalMemory, zero exclusions. The composite initrd remains in the reserved low kernel range outside the window. XNU ownership and DMA are unverified. See reports/elish-loader-fat-initrd-20261124.md
- 2026-11-25 run09 close photo directly shows the blue XNU-entry and magenta pre-MMU bands after the green EBS band. This confirms XNU execution through the pre-MMU checkpoint, but does not confirm MMU enable or runtime memory ownership. The pmsg checkpoint was not recovered; see reports/elish-xnu-entry-visual-retest-20261125.md.
- 2026-11-25 run18 host checkpoint: after \`\_arm\_vm\_init\` returns, the diagnostic kernel writes a magic/complement pair to the reserved pmsg page \`0xb03ff000\` via \`\_ml\_phys\_write\`; the DXE readback image logs the marker and first 48 pmsg bytes. Both images build, but neither has run on the device, so MMU completion and memory ownership remain unverified. See reports/elish-run18-post-vm-pmsg-20261125.md.
- Run20 captured the accepted 4 GiB map at ExitBootServices, and run28 reached Apple PID 1 with a restore ramdisk and the same configured window size.
- Run33 ID2 encodes 36-bit apps-SMMU IAS, OAS and UBS. These capabilities do not identify a UFS mapping or establish reachability of XNU DMA buffers.
- The XNU UFS archive adopts the measured bypass routes, bounds its physically contiguous DMA arena below 4 GiB, and maintains dedicated cache lines for the descriptors and data. Run46 verified the arena at 0xD0132000 with seven known-block reads and unchanged SMMU fault status. Run56 passed the root digest bundle through a separate DarwinBoot RootPolicies extent.
- UniXNU reads the boot-menu theme from the payload configuration before DarwinBoot constructs the XNU memory handoff.
- Run79 reached Setup Assistant with the configured 4 GiB XNU window and 1 GiB logical RAM Data seed. Run80 reused the same kernel, ADT and seed. The Hello capture contains no new memory map or DMA measurements.
- Run81e keeps the run80 ADT and RAM Data seed. The touch path uses uncached MMIO and FIFO PIO, with no additional AP DMA ownership claim.
- Run10's host build record configures a firmware probe to stop after successful ExitBootServices without entering XNU; Run22 records a packaged after-MMU terminal checkpoint with hardware\_tested=false. These are build/configuration records, not device execution evidence.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine uses a documented, verified allocation and cache policy.

### Current limits {#memory-limits}

- UFS read DMA is verified for the tested arena and inherited routes. Ownership of other peripherals' buffers remains open.

### Next action {#memory-next_action}

- Verify the range and cache policy of each additional DMA engine before enabling it.

### Evidence {#memory-evidence}

- `host`: [The device series applies 63 patches. Target XNU and XnuPrelink build successfully, and the production DarwinBoot Mach-O parser accepts the 51,122,176-byte candidate. The board requests 16 excluded-range slots. XnuPrelink qualification remains false, and runtime memory ownership remains unverified.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-memory-handoff-xnu-backport-20261124.md)
  Command: <code>./unixnu build kernel -D /root/repo/UniXNU-elish --os ipados-17.7.11-21H461 -j 8</code>. Revision: `71c5c6569bae6369c0e0f634df8b9bd5afc19139`.
- `device`: [The user-provided screenshots show the validated 45-region PEI table, successful HOB construction, DXE Core entry and named live allocation HOBs. They confirm the first-bank firmware allocation regions but do not include the full UEFI memory map, RAM Partition ranges or the DarwinBoot allocation.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-live-uefi-hob-observation-20261124.md)
  Command: <code>sha256sum /root/repo/IMG_3176(20261124-144243).PNG /root/repo/IMG_3177(20261124-144250).PNG /root/repo/IMG_3182(20261124-145145).PNG /root/repo/IMG_3183(20261124-145203).PNG</code>. Revision: `66421cb7bb5694843aec8de1ca3d1de4c20cca38`.
- `device`: [Root Recovery ADB on M2105K81AC/elish, serial ELISH\_SERIAL, captured the Linux 4.19.325 FDT, /proc/iomem, /proc/meminfo and cmdline. The two FDT DRAM tuples match the configured banks. This establishes Linux-visible memory resources only; UEFI descriptors and RAM Partition entries remain unobserved.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-recovery-memory-map-20261124.md)
  Command: <code>adb -s ELISH_SERIAL shell 'id; uname -a; cat /proc/cmdline; cat /proc/meminfo; cat /proc/iomem' &amp;&amp; adb -s ELISH_SERIAL pull /sys/firmware/fdt reports/elish-recovery-fdt-20261124.dtb</code>. Revision: `208b47d20e87d3876fd862bb1f0ee0c17467b0c2`.
- `device`: [Working tree over recorded source baselines: FAT config, xnu entry, DarwinBoot request, 256 MiB window and EBS Success with accepted-snapshot=1. The probe reset before XNU. Log SHA-256 507186f7e5b12ccb5b32c45c31b761c752fa329ff3a9812b8ef08109a9ad1f97. run05 later did not return USB; its pstore is pending.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-loader-fat-initrd-20261124.md)
  Command: <code>adb reboot bootloader; fastboot getvar product; fastboot boot run04-fat-child/boot.img; fastboot boot backups/lineage-reader-boot.img; adb root; adb exec-out cat /sys/fs/pstore/console-ramoops-0</code>. Revision: `f03839d31a3f07e9e4b032fcf850ac0dfb9961a0`.
- `device`: [The user photo directly shows the green EBS, blue XNU-entry and magenta pre-MMU bands. XNU reached the pre-MMU checkpoint; the post-MMU stage and runtime memory ownership remain unverified.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-xnu-entry-visual-retest-20261125.md)
  Command: <code>fastboot -s 4bed07e4 flash boot_b run09/boot.img; fastboot reboot; fastboot -s 4bed07e4 flash boot_b backups/boot_b.img</code>. Revision: `71c5c6569bae6369c0e0f634df8b9bd5afc19139`.

## Storage and root {#storage}

`planned`

Components: `RamBlock`, `AppleKeyStoreState`.

### Hardware and dependencies {#storage-inputs}

- Read-only root ADB identifies UFS route 1d84000.ufshc and /dev/block/sda capacity 253461790720 bytes, with 4096-byte logical blocks and 61880320 LBAs. GPT partition 34 userdata spans inclusive LBAs 6619136–61870314 \(226308829184 bytes\); primary/backup headers and arrays pass CRC checks. See reports/elish-live-hardware-20261123.md.
- Android binds 1d84000.ufshc to ufshcd-qcom and exposes its controller, ICE and QMP v4 PHY resources, SPI 265, two lanes and nine clocks. Its FDT has no iommus property, which does not establish the UEFI or XNU DMA route. Runs 36–40 later verify inherited UEFI routes and bounded read DMA; XNU DMA ownership remains unverified.
- Stock vendor\_boot v3 and elish DTBO entry 12 identify UFS 0x1d84000+0x3000, ICE 0x1d90000+0x8000, QMP v4 PHY 0x1d87000+0xe00, SPI 265, two lanes, clock names and core reset. The stock UFS node has no iommus property. Hashes and extraction commands: reports/elish-stock-storage-audit-20261124.md.
- The supplied ROM directory has no GPT/rawprogram layout, and fastboot getvar did not respond; geometry came from the running device block node.
- The pinned UniXNU-sm8250-common package names Linux v6.6 revision 5b0764a53235d3c77e1ed674e836e1b3fe1a4b1f as its register source. It is a separate SoC baseline; hashes and clock/reset comparison: reports/elish-offline-audit-20261124.md.
- 2026-11-25 root ADB on Android 13 V816.0.2.0.TKYCNXM, kernel 4.19.325-cip136-st20-perf-g6b34d2476532 \(source 6b34d24765327d746074c8e53b5ad0d24a51acc7\), reports ufshcd-qcom, no UFS iommu\_group, and arm\_smmu disable\_bypass=Y. It records host/PHY reinitialization and Gear 1 one-lane SLOWAUTO to Gear 4 two-lane FAST. Capture: reports/elish-live-ufs-smmu-20261125.txt.
- 2026-11-26 Android kernel logs show apps-SMMU groups and attachments for other clients but no UFS consumer/group log entry. This does not prove UFS bypass or identify its UEFI route. Capture and command: reports/elish-ufs-active-firmware-20261125.md.

### Configuration {#storage-configuration}

- The 4 GiB XNU profile selects RamBlock and prelinks 21H461 IOStorageFamily and APFS. The Restore payload uses a packed APFS ramdisk and its own boot UUID.
- The elish-ufs-root=1 RAM-only payload enables the XNU read-only block service with firmware-owned PHY, link and clock state. It selects the System IOMedia UUID in /chosen/root-matching. The UFS handoff diagnostic build preserves the routes through SEC.

### Procedure {#storage-procedure}

- Read Android UFS capacity and GPT, validate both GPT CRCs and partition bounds against the live device.
- Build the host-only 21H461 userdata-root image and validate its manifest, embedded OS/SystemOS windows and System APFS UUID; this is not a device mount.
- With the verified elish identity, use RAM-only probes in order: bounded NOP, READ CAPACITY, known-block read, both GPT copies, then OS/SystemOS windows. Keep probes read-only and preserve a reader/recovery path.
- Integrate the board-qualified UFS transport and root publication in XNU; verify the System UUID and Apple launchd PID 1. Test Setup and Data persistence separately. Do not write a partition without a named target range and validated backup/recovery plan.

### Development findings {#storage-findings}

- The 9,382,658,048-byte userdata-root image contains the target IPSW OS/SystemOS windows and System APFS UUID 04769D26-2CA0-4825-B443-E2E5F88300F2; this is host evidence, not a device mount.
- ShengUfs is SM8550-scoped and its stream/clock inputs do not match elish. NativeUfs-alioth and the shared Kona IORT template are references only; their stream IDs and SM8550-derived GCC values are not transferable without elish evidence.
- Run06/run11 found only SMMU group4 valid \(SID 0x820, mask 0x402, CB4\) with no enabled S1 translation; live FDT identifies SID 0x820 as MDSS SDE, not UFS. Run32 read apps-SMMU sCR0=0x00270406 \(CLIENTPD=0, USFCFG=1\); ACPI still has no IORT and the UFS SMMU route remains unresolved.
- Run30 captured UEFI Kona GCC branch state and all 87 SMMU groups. Run31/run32 confirmed the UFS PHY GDSC powered, core/interface gates enabled, and HCI CAP/VER/IS/HCS/HCE 0x1587031F/0x300/0x400/0x10F/0x1. Kona GCC source defines active-high core BCR bit 0. Raw zero places that reset line in deasserted state. PHY/ICE registers were not read. See reports/elish-run30-ufs-clocks-console-ramoops-20261125.txt and reports/elish-run31-ufs-hci-20261125.md.
- Android reports UFS suspended and PHY/card GDSCs disabled in that separate runtime; it does not describe the UEFI handoff. UniXNU has not issued a UFS command or programmed UFS DMA. Run28 verifies only Restore-root Apple launchd PID 1; full System root, Setup and persistent Data remain unverified.
- Run33's active ACPI configuration has no IORT; only group4 SID 0x820/mask 0x402/CB4 is valid and belongs to MDSS SDE. The stock XBL-embedded IORT table has an invalid header checksum but maps UFS0 input IDs 0 and 0x10 to candidate stream IDs 0x4E0 and 0xE0 at SMMU node 0x30; these are not validated as live IDs. Run33 CB0–5 reads are recorded, while CB6–73 return high-bit nonzero SCTLR values that do not establish free/owned banks. Keep UFS commands and DMA disabled pending live route, context ownership, and complete DMA-range proof.
- Recovery ADB on active slot \_b exported xbl\_b, xbl\_config\_b, abl\_b, and imagefv\_b read-only; each active partition's prefix exactly matches its supplied ROM image. The active XBL contains literal EnableUfsIOC=0 and UfsSmmuConfigForOtherBootDev=1 strings, but their semantics do not establish live UFS DMA mode. Generic upstream SM8250 DTS declares candidate UFS SIDs 0xE0 and 0x4E0; the elish runtime FDT/ACPI still does not prove the route. Full hashes and commands are in reports/elish-ufs-active-firmware-20261125.md.
- Run35 adds passive transfer/task request-list base, run/stop and doorbell samples after checking core reset, power and clocks. Firmware and packaging checks passed. Queue ownership and DMA reachability remain unverified.
- The Recovery FDT and merged stock elish DTB place UFS SID candidates 0xE0 and 0x4E0 in the declared ANOC1 and ANOC2 TBU ranges respectively. The UFS interconnect vote uses the ANOC1 master. The TBU registers are outside the current UEFI SMMU MMIO descriptor. See reports/elish-ufs-active-firmware-20261125.md. Live route and DMA ownership remain unresolved.
- Run36 identified the inherited unshared UFS stream matches SID 0x4E0 to CB2 and SID 0xE0 to CB3 before Kona SEC detaches non-display clients. These match the active-slot XBL firmware ARIDs 0 and 0x10.
- Run37 sampled the idle UFS queues and allocated three contiguous pages below 4 GiB. Run38 fixed the Kona library flags and verified that both exact routes persist into DXE with stage-1 translation disabled and stage 2 bypassed. The bounded NOP probe rechecks routes and queue state before descriptor DMA.
- Run40 passed bounded NOP, READ CAPACITY\(10\), a known-block read and primary/backup GPT reads through an elish UFS data PRD at 0x9A71B000–0x9A720000. Capacity is 61,880,320 4 KiB blocks; all GPT CRCs and userdata bounds matched the Android baseline. The probe stopped before DarwinBoot, with queues idle, doorbell 0 and no new SMMU fault. See reports/elish-run40-ufs-gpt-20261126.md.
- The diagnostic --ufs-run-kernel mode selects SEC route retention and enters DarwinBoot without issuing UFS commands. Runs 43 and 44 reached the XNU UFS probe using this mode.
- Run42 used the qualified UEFI transport to sample six native LBAs from the planned manifest, OS and SystemOS windows. All CRCs matched the Android LUN and partition reads. The target image signatures are absent at those LBAs. Both GPT copies passed and the probe stopped its queue with unchanged SMMU faults before DarwinBoot.
- The XNU probe uses the elish run40 controller and SMMU observations to qualify inherited state, then adopts the idle transfer list with a single slot backed by XNU-owned, physically contiguous memory below 4 GiB. Only NOP, READ CAPACITY and READ\(10\) are constructed. The elish-ufs-probe=1 argument selects a terminal checkpoint after known-block reads and queue stop.
- Run43 reached the board-owned XNU UFS service. Its SMMU guard stopped before DMA allocation or queue takeover. The register diagnostic build reports the first MMIO mismatch and uses the UEFI reference access width for TTBR0.
- Run44 stopped at the sCR0 guard before allocating DMA or taking over the transfer list. The 32-bit read returned 0x00230406, as seen in run35 DXE and run36 SEC. It differed from run40 only at MemAttr bit 18. MTCFG was clear in both values. The next probe permits that bit to vary and still requires exact UFS route ownership, initial faults and idle queues.
- Run45 passed the exact SMMU route and queue guards, allocated XNU DMA pages, took over the transfer list, and stopped during READ CAPACITY submission or response validation. The list stopped with no change to SMMU fault status. Wire-layout comparison found that the diagnostic put Task Tag at byte 2 instead of byte 3, making the SCSI LUN 0x38 and comparing a reserved byte in NOP IN. The corrected probe validates the proper UPIU fields and logs command completion state.
- Run46 passed NOP, native LUN 0 capacity and all seven known-block CRCs using XNU-owned DMA at 0xD0132000. The queue stopped with unchanged SMMU fault status.
- Run47 passed both GPT capture checks and read userdata using the same XNU transport. It stopped at the missing SHNGROOT manifest with the queue stopped and fault status unchanged. The payload matches the target System UUID, and both linked IOStorageFamily vtables passed their ABI checks.
- Run48 disassembly exposed missing PSCI and counter instructions. Run49 corrected assembly delimiters and returned to fastboot automatically. Run50 used the firmware-prepared warm reset and recovered 80,997 bytes of console ramoops, including the XNU manifest guard and stopped queue state.
- Recovery root ADB on slot \_b exported the exact 9,382,658,048-byte userdata prefix while /data was offline. An independent whole-LUN read matched the complete SHA-256. Both GPT captures and the first block beyond the prefix remained byte-identical.
- Run50 Recovery preflight verified the current offline userdata prefix against the complete replacement backup SHA-256 fcc2fc25384f6e69d6deb2f33a5c3c30acf47e5b46ae0e102aea7922703e2b78. Both GPT captures and the first block after LBA 8909823 matched the run42 guards.
- Run51 verified the installed 21H461 prefix by independent cache-cleared whole-LUN readback and checked both GPT captures and the first block outside the write range. The screen shows BSD's post-mount root authentication panic before Apple launchd.
- The kernel build anchors both pinned IPSW window digest tables with a linked SHA-256. DarwinBoot supplies the tables through the ADT RootPolicies extent. The UFS service verifies CPU-owned 32 KiB chunks before delivery and binds root authorization to the actual read-only APFS device, target UUID and UFS provider.
- The first verified-read image, run52, reached the visual pre-MMU marker. The digest tables shifted \_\_TEXT\_EXEC by 0x8bc000. Run53 places the tables in \_\_LASTDATA\_CONST and restores the run51 \_\_TEXT\_EXEC start and size in the host-built image.
- Run54 verified the installed root layout and read the first and last native blocks of the candidate Data store at LUN 0 LBA 60,821,714–61,608,170. The CRC32 was c71c0011 at each boundary. The queue stopped and SMMU fault state was unchanged.
- Run54 records a backup and rollback procedure for the candidate Data window, including the 3,221,327,872-byte backup length, independent readback through the LUN and partition devices, and both adjacent-block guards. Recovery execution and write approval are pending.
- Run55 reached PID 1 dyld startup with the RootPolicies handoff. Camera frame 84 s shows initproc failed to start and a library load failure. Device returned to bootloader fastboot.
- Run56 enables CONFIG\_XNU\_OWNER\_UNION\_SYSTEMOS. At the PID 1 checkpoint XNU verified the read-only UFS System-root device /dev/disk3s1, APFS UUID 04769D26-2CA0-4825-B443-E2E5F88300F2, and its SystemOS union /dev/disk1s1. Apple launchd reached main as PID 1.
- Run57 reused the run56 kernel, ADT, RootPolicies and Apple trust cache and disabled the terminal checkpoint. The tablet showed a mount\[3\] exit panic and returned to bootloader fastboot. Run57 carried no Data seed.
- Run58 generated and checked a 1 GiB writable APFS Data seed from the 21H461 OS window, volume UUID 7D443C28-95AC-49F8-AF25-4FC12FBC93E5. The elish UFS provider now supplies SHA-384 identities derived from pinned SHNGROOT entries for the owner boot manifest. The packed seed and original RootPolicies passed FAT readback. The tablet reached the pre-MMU marker; no Data mount was observed.
- Run60 without the seed reported Data lookup errno 2. Run61 carried the same checked seed and returned to bootloader fastboot before the 240-second fallback, but its camera file did not capture the 135-second snapshot. The live Data mount remains unverified.
- Run62 verified /private/var on the read-write APFS RamBlock volume selected by UUID 7D443C28-95AC-49F8-AF25-4FC12FBC93E5, with launchd still running as PID 1 and SpringBoard present.
- Read-only inspection confirmed the run75 seed's /private/var/mobile/tmp was root-owned and mode 0755. Run76 changes that directory to 501:501 on a copy of the RAM seed, preserves the APFS volume UUID and verifies that Setup completion markers are absent.
- Run78 confirmed SessionSyncEngine traps after MKBEventsRegister returns null. Run79 selects the catalog AppleKeyStoreState component behind elish-aks=1 after the writable Data mount when /chosen/ephemeral-storage is set. The camera captured Hello with the same verified UFS inputs and 1 GiB RAM Data seed.
- Run80 installed the boot image on UFS LUN 4 LBA 393654–442805 and matched the full readback through both partition and LUN devices. Setup still uses the same volatile RAM Data seed. See reports/elish-run80-installed-hello-20261126.md.
- When supplied with --root-policies, the payload builder stages the digest bundle as EFI/UniXNU/Payloads/kernel.macho.vroot beside the selected kernel.
- Run81e retains the read-only UFS windows, RootPolicies and the writable RAM-only Data seed. ElishUfs starts the gated input thread after the Data mount report; its read/write policy is unchanged.
- Run85 marks Setup complete in a copy of the APFS RAM Data seed and verifies it after a read-only remount. Bootloader fastboot wrote the 192 MiB install image to boot\_b. The installed boot showed the lock screen and SpringBoard home screen.
- Run29's host record configures a read-only UFS/GCC clock-register probe and warm-restarts before DarwinBoot; it is not a device register observation. See reports/elish-run10-run22-run29-build-records-20261125.md.

### Completion criteria {#storage-completion}

- Controller and DMA facts match hardware; capacity/GPT and known reads are correct; OS/SystemOS mount; Data writes survive the specified restart and recovery checks.

### Current limits {#storage-limits}

- Run62 verified a volatile writable Data mount. Setup completion is untested.
- Data persistence is untested. Only the candidate window endpoints have been sampled. The elish UFS service exposes read-only OS and SystemOS windows.

### Next action {#storage-next_action}

- Keep the verified volume and RAM-only path for Setup interaction tests.
- Verify the candidate window backup, independent readback and rollback plan. Get approval for the exact write range before enabling writes. Confirm a synced marker survives restart on the same Data volume.

### Evidence {#storage-evidence}

- `host`: [Built and read-back verified the 8.74 GiB SHNGROOT host image from the pinned 21H461 IPSW. Verified the APFS System-role volume UUID against board.toml. The board configuration was an uncommitted working-tree input. The image has not been flashed or tested through elish UFS.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-userdata-build-20261124.md)
  Command: <code>./unixnu build userdata -D /root/repo/UniXNU-elish --os ipados-17.7.11-21H461 --ipsw /root/elish-build-20261123/UniXNU/.cache/firmware/iPad_Pro_HFR_17.7.11_21H461_Restore.ipsw</code>. Revision: `71c5c6569bae6369c0e0f634df8b9bd5afc19139`.
- `host`: [Parsed stock vendor\_boot v3, selected DTBO entry 12 by elish model and board ID, merged it into the Kona v2.1 base DTB, and recorded UFS/PHY resources. Compared the stock properties with the pinned ShengUfs source scope. No device access was run.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-stock-storage-audit-20261124.md)
  Command: <code>fdtoverlay -i /tmp/elish-stock-dtb-0.dtb -o /tmp/elish-stock-elish-merged.dtb /tmp/elish-stock-overlay-12.dtbo</code>. Revision: `2b6638be3e5630969e316dd1755065542fcee505`.
- `host`: [Parsed the stock vendor\_boot v3 DTB set, selected the elish overlay by board ID, reviewed UFS/PHY resources and compared official and community driver scope. No device command was run.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-stock-storage-audit-20261124.md)
  Command: <code>fdtoverlay -i /tmp/elish-stock-dtb-0.dtb -o /tmp/elish-stock-elish-merged.dtb /tmp/elish-stock-overlay-12.dtbo</code>. Revision: `336680c353e6c3f25d6b29284532c4fd16104f68`.
- `host`: [Reviewed NativeUfs-alioth source at the pinned revision. The SM8250 stream values are alioth-specific, the default remains 0x60, and the clock/reset/PHY inputs are not established for elish. No driver was enabled or integrated.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-offline-audit-20261124.md)
  Command: <code>git -C /tmp/elish-NativeUfs-alioth rev-parse HEAD &amp;&amp; rg -n 'SM8250|0xe0|0x4e0|qcom,ufshc|GCC|reset|QMP' /tmp/elish-NativeUfs-alioth</code>. Revision: `336680c353e6c3f25d6b29284532c4fd16104f68`.
- `host`: [Compared pinned Linux v6.6 SM8250 GCC and UFS PHY definitions with NativeUfs-alioth's GccUfs.h and the stock elish DT clock/reset specifiers. Several alioth register offsets differ from the SoC source, and the vendor overlay clock IDs do not directly match the upstream binding. No UFS code was enabled.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-offline-audit-20261124.md)
  Command: <code>sha256sum /tmp/elish-gcc-sm8250.c /tmp/elish-linux-qcom,gcc-sm8250.h /tmp/elish-linux-phy-qcom-qmp-ufs.c</code>. Revision: `166235ec2480ff0992627b7aafa15c65ce6b4efa`.
- `host`: [The elish stock UFSDxe PE32 exactly matches alioth and pipa catalog binaries. The shared catalog DEPEX protocol GUIDs were traced to SmemDxe and SPMIDxe InstallMultipleProtocolInterfaces calls. Elish SmemDxe, SPMI, NpaDxe and UFSDxe PE32 hashes match pipa/alioth catalog copies. NpaDxe installs the GUID queried by UFSDxe. Board initialization inputs remain open. Details and additional module hashes are in reports/elish-offline-audit-20261124.md.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-offline-audit-20261124.md)
  Command: <code>JAVA_HOME=/opt/jdk-25 PATH=/opt/jdk-25/bin:$PATH /opt/ghidra-12.2/ghidra_12.2_PUBLIC/support/analyzeHeadless /tmp/elish-ghidra-projects ElishUfs -import /root/repo/uefi-elish/Binaries/alioth/QcomPkg/Drivers/UFSDxe/UFSDxe.efi -import /root/repo/uefi-elish/Binaries/alioth/QcomPkg/Drivers/SmemDxe/SmemDxe.efi -import /root/repo/uefi-elish/Binaries/alioth/QcomPkg/Drivers/SPMIDxe/SPMIDxe.efi -overwrite -analysisTimeoutPerFile 180 -max-cpu 8 -scriptPath /tmp/elish-ghidra-scripts -postScript AuditUfsProtocols.java</code>. Revision: `66421cb7bb5694843aec8de1ca3d1de4c20cca38`.
- `host`: [Built the opt-in read-only SMMUv2 diagnostic image; build passed, device execution is pending.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-smmu-readonly-probe-20261125.md)
  Command: <code>python3 scripts/build-loader-probe.py --smmu-readonly --payload /root/elish-build-20261123/UniXNU/out/elish-resume/elish/ipados-17.7.11-21H461/elish/payload/payload.img --dtb /tmp/elish-uefi-probe.dtb --out /root/elish-build-20261123/UniXNU/out/elish-darwinboot-20261125/run06-smmu-readonly --clang-bin /usr/lib/llvm-21/bin --jobs 8</code>. Revision: `f03839d31a3f07e9e4b032fcf850ac0dfb9961a0`.
- `host`: [Ghidra corrected the UFS/SDCC protocol GUID, matched the stock elish HALIOMMUDxe provider to the catalogs, and confirmed that the provider resolves ARIDs through ACPI IORT. The live elish mapping and run11 SID owner remain unknown.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-ufs-uefi-arid-audit-20261125.md)
  Command: <code>Ghidra 12.2 analyzeHeadless with AuditGuidXrefs.java at 0x19248, 0x17268 and 0x9048; see report for full commands and module extraction.</code>. Revision: `4b3da68ea0aca815a80e8d1bad802dfec8d5c905`.
- `device`: [Read-only root ADB on elish confirms ufshcd-qcom, no UFS iommu\_group link, and arm\_smmu disable\_bypass=Y. dmesg reports host/PHY reinitialization and Gear 1 one lane SLOWAUTO followed by Gear 4 two-lane FAST. This does not identify the UFS stream or DMA path. Capture SHA-256: 95402cb216f86c2c576ddbfed47d97def68b7b64ffd53efe90fc406362c09e56.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-live-ufs-smmu-20261125.txt)
  Command: <code>adb -s 4bed07e4 shell cat /sys/module/arm_smmu/parameters/disable_bypass; adb -s 4bed07e4 shell readlink /sys/devices/platform/soc/1d84000.ufshc/driver; adb -s 4bed07e4 shell dmesg</code>. Revision: `4b3da68ea0aca815a80e8d1bad802dfec8d5c905`.
- `device`: [Run28 RAM-booted the 21H461 restore APFS root through RamBlock. The recording shows the cyan marker painted only after PID 1 successfully writes kern.initproc\_spawned=1. Apple launchd reached main. The full System root and persistent Data remain unverified.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-restore-root-20261125.md)
  Command: <code>fastboot -s 4bed07e4 boot /root/elish-build-20261123/UniXNU/out/elish-darwinboot-20261125/run28-restore-launchd-cyan/boot.img</code>. Revision: `24de4f60e84762378ce9b1e906b86827b1b2121c`.
- `device`: [Fastboot accepted run34 and USB disconnected. After manual fastboot entry, the verified reader stalled at Sending. The bootloader accepted bulk OUT bytes but returned no bulk IN response after host USB reset. No SMMU/UFS values were recovered.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run34-android-kernel-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot /root/elish-build-20261123/UniXNU/out/elish-darwinboot-20261125/run34-android-smmu-diagnostic/boot.img</code>. Revision: `6b34d24765327d746074c8e53b5ad0d24a51acc7`.
- `host`: [Built and packaged the passive UEFI UFS queue snapshot. Hardware execution is pending.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run35-ufs-queues-20261126.md)
  Command: <code>python3 scripts/build-loader-probe.py --ufs-clocks-readonly (full arguments in report)</code>. Revision: `f0b9d57f5088f80f7055e80599cb80a0d3877db3`.
- `host`: [Compared elish Recovery and stock TBU SID ranges and identified the UFS interconnect bandwidth-vote path. The live route and DMA ownership remain unresolved.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-ufs-active-firmware-20261125.md)
  Command: <code>fdtget -t x reports/elish-recovery-fdt-20261124.dtb /soc/apps-smmu@15000000/anoc_1_tbu@15185000 qcom,stream-id-range (full commands in report)</code>. Revision: `f0b9d57f5088f80f7055e80599cb80a0d3877db3`.
- `device`: [Captured both exact UFS stream matches, CB2 and CB3, before SEC detached the inherited routes.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run36-sec-smmu-20261126.md)
  Command: <code>python3 scripts/build-loader-probe.py --sec-smmu-readonly (full build and fastboot commands in report)</code>. Revision: `f0b9d57f5088f80f7055e80599cb80a0d3877db3`.
- `device`: [Run37 reached DXE and reserved three contiguous low pages. The Kona library flag was absent and DXE observed only the MDSS route.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run37-ufs-handoff-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run37-ufs-handoff-readonly/boot.img</code>. Revision: `d489a050255f90b9c011d25b95c15c1b12f382f0`.
- `device`: [Run38 carried SID 0x4E0 to CB2 and SID 0xE0 to CB3 through SEC into DXE, with both stages bypassed and a low DMA reservation. It issued zero UFS commands.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run38-ufs-handoff-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run38-ufs-handoff-library-flag/boot.img</code>. Revision: `d489a050255f90b9c011d25b95c15c1b12f382f0`.
- `device`: [RAM-only elish probe passed NOP, READ CAPACITY\(10\), known-block DMA read and primary/backup GPT CRC validation. Native LUN 0 reports 61,880,320 4096-byte blocks; userdata bounds match Android. It stopped before DarwinBoot and performed no partition writes.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run40-ufs-gpt-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot /root/elish-build-20261123/UniXNU/out/elish-darwinboot-20261125/run40-ufs-gpt/boot.img</code>. Revision: `f0b9d57f5088f80f7055e80599cb80a0d3877db3`.
- `device`: [Six planned userdata LBAs matched the Android baseline. SHNGROOT and APFS signatures were absent. Both GPT copies passed and the idle queue stopped before DarwinBoot.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run42-ufs-root-windows-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot /tmp/elish-run42-ufs-root-windows-rebuilt-20261126/boot.img</code>. Revision: `2561162a380f3570f5e9cb8360a74603e23bf691`.
- `device`: [The RAM-only probe reached ElishUfsProbe::start and stopped at the SMMU guard before DMA allocation and queue takeover.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run43-xnu-ufs-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot /tmp/elish-run43-xnu-ufs-20261126/boot/boot.img</code>. Revision: `2561162a380f3570f5e9cb8360a74603e23bf691`.
- `device`: [The RAM-only XNU probe stopped at sCR0=0x00230406 before DMA allocation. The only differing bit is in MemAttr and MTCFG is clear.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run44-xnu-ufs-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot /tmp/elish-run44-xnu-ufs-registers-20261126/boot/boot.img</code>. Revision: `2561162a380f3570f5e9cb8360a74603e23bf691`.
- `device`: [XNU qualified both routes, transferred the idle list to its own DMA pages, and stopped at READ CAPACITY. The queue stopped with unchanged SMMU fault state.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run45-xnu-ufs-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot /tmp/elish-run45-xnu-ufs-known-reads-20261126/boot/boot.img</code>. Revision: `2561162a380f3570f5e9cb8360a74603e23bf691`.
- `device`: [XNU-owned UFS DMA passed NOP, READ CAPACITY\(10\), and seven known-block CRCs. The queue stopped with unchanged SMMU faults.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run46-xnu-ufs-upiu-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot /tmp/elish-run46-xnu-ufs-upiu-20261126/boot/boot.img</code>. Revision: `2561162a380f3570f5e9cb8360a74603e23bf691`.
- `device`: [XNU qualified both GPT copies and rejected the absent SHNGROOT manifest before block publication. The queue stopped with unchanged SMMU faults. The user returned to fastboot manually.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run47-xnu-ufs-root-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot /tmp/elish-run47-xnu-ufs-root-20261126/boot/boot.img</code>. Revision: `2561162a380f3570f5e9cb8360a74603e23bf691`.
- `device`: [XNU stopped at the missing SHNGROOT guard with the UFS queue stopped and unchanged SMMU faults. Warm reboot returned to fastboot and the RAM-only reader exported the XNU ramoops record.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run50-xnu-system-checkpoint-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot /tmp/elish-run50-xnu-system-checkpoint-20261126/boot/boot.img, then RAM-boot the Lineage reader and export console-ramoops-0</code>. Revision: `2561162a380f3570f5e9cb8360a74603e23bf691`.
- `device`: [The installed image matched on complete independent readback. The RAM-only boot reached the post-mount BSD root authentication check, then reported a panic on screen and returned to fastboot.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run51-system-root-auth-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot /root/elish-build-20261123/UniXNU/out/elish-darwinboot-20261125/run51-xnu-system-installed/boot.img</code>. Revision: `2561162a380f3570f5e9cb8360a74603e23bf691`.
- `device`: [First kernel with both digest tables reached the pre-MMU mark on the camera. The ADB reader appeared unauthorized, so no later XNU stage was verified.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run52-verified-system-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot /root/elish-build-20261123/UniXNU/out/elish-darwinboot-20261125/run52-verified-system/boot.img</code>. Revision: `2561162a380f3570f5e9cb8360a74603e23bf691`.
- `device`: [Run53 with chunk tables in LASTDATA\_CONST reached the pre-MMU marker in the 80-second frame and returned to bootloader fastboot.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run53-verified-system-layout-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run53-verified-system-layout/boot.img</code>. Revision: `2561162a380f3570f5e9cb8360a74603e23bf691`.
- `device`: [XNU read both candidate Data window boundaries with CRC32 c71c0011, stopped the queue and observed unchanged SMMU faults.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run54-ufs-data-readonly-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run54-ufs-data-readonly/boot.img</code>. Revision: `2561162a380f3570f5e9cb8360a74603e23bf691`.
- `device`: [The RootPolicies build passed host checks and reached PID 1 dyld startup. At 84 s the screen showed initproc failed to start with a library load error.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run55-verified-system-handoff-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run55-verified-system-handoff/boot.img</code>. Revision: `2561162a380f3570f5e9cb8360a74603e23bf691`.
- `device`: [The framebuffer confirmed the full System APFS UUID and both verified mounts. Apple launchd reached main as PID 1, and the tablet returned to bootloader fastboot.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run56-verified-systemos-union-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run56-verified-systemos-union/boot.img</code>. Revision: `2561162a380f3570f5e9cb8360a74603e23bf691`.
- `device`: [With the PID 1 stop disabled, the camera recorded a mount\[3\] exit panic on the unseeded boot. The tablet returned to bootloader fastboot.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run57-pid1-continues-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run57-pid1-continues/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.
- `device`: [Bootloader fastboot accepted the seeded candidate. The continuation video still shows the pre-MMU marker at 170 seconds. The live Data mount is unverified.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run58-writable-ram-data-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run58-writable-ram-data/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.
- `device`: [Bootloader fastboot accepted the 1 GiB RAM Data candidate and returned in 157.65 seconds. The camera file ended at 124.58 seconds and showed the pre-MMU checkpoint as its last directly confirmed stage.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run61-userspace-snapshot-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run61-userspace-snapshot/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.
- `device`: [The kernel snapshot confirmed /private/var on the selected writable RAM APFS volume, launchd PID 1 and SpringBoard PID 26.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run62-data-springboard-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run62-earlier-snapshot/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.
- `device`: [The UFS boot\_b image bypassed Setup Assistant and showed the home screen at 410 seconds. Only boot\_b was flashed. The APFS Data seed remains volatile.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run85-skip-setup-20261127.md)
  Command: <code>fastboot -s 4bed07e4 flash boot_b boot_b-install.img &amp;&amp; fastboot -s 4bed07e4 reboot</code>. Revision: `b4d33c52cb746d6d7589a3cc569f99f239edf641`.

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- Root ADB reports DRM connector card0-DSI-1 connected at 1600x2560 and modes of 120, 60 and 30 Hz. The kernel identifies the active panel as \`xiaomi 42 02 0a video mode dual dsi cphy panel\`; its raw backlight has maximum value 2047. The live touch properties are panel\_vendor=S, panel\_display=B and touch\_vendor=4.
- The live FDT enables \`/soc/spi@990000/novatek@0\` as \`novatek,NVT-ts-spi\`, chip select 0, 19.2 MHz, TLMM IRQ GPIO 39. Android logs report a successful NT36523 firmware update from \`novatek\_nt36523\_k81a\_fw01.bin\`, version 0x1a, controller PID 5961. Full reads are recorded in reports/elish-live-hardware-20261123.md.

### Configuration {#display-configuration}

- GopFramebuffer has a board archive recipe for the 21H461 iPadOS Legacy ABI. It is enabled on diagnostic builds with CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY=y. The ADT sets display-scale to 2 for the 1600x2560 framebuffer.

### Procedure {#display-procedure}

- First inspect any firmware framebuffer without panel writes; identify the fitted panel before implementing display or backlight control.

### Development findings {#display-findings}

- Stock DTBO source distinguishes elish board ID 47 from enuma board ID 46. Root ADB and the runtime DRM/Novatek logs identify this unit's K81 42\_02\_0a panel and the active NT36523 fw01 image with PID 5961. The earlier static ROM-only inventory could not distinguish these variants.
- Run28 and run56 show the firmware framebuffer through the XNU checkpoint for Apple PID 1. The run56 capture contains the mounted System and SystemOS device names.
- Run63 without -v sampled backboardd PID 57 at 185 seconds. The recorded screen showed diagnostics through the snapshot and no native UI.
- Run64 sampled backboardd PID 57 and SpringBoard PID 27 concurrently with GOP stage 10 and five successful user client opens. The camera coverage cuts off the completed-frame count.
- Run81e retains GOP CPU-copy and the original display ADT. The touchscreen probe depends on the existing panel state but does not touch its reset, supplies or backlight.

### Completion criteria {#display-completion}

- A known frame has correct geometry and colors; presentation and brightness control work across repeated boots.

### Current limits {#display-limits}

- Run79 and run80 confirm that the CPU-copy path presents animated Hello on the internal panel. Brightness control and panel power transitions remain unverified.

### Next action {#display-next_action}

- Capture a physical swipe from Hello to the language selector.

### Evidence {#display-evidence}

- `device`: [185-second snapshot showed launchd PID 1 and backboardd PID 57. No native frame was captured.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run63-backboardd-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run63-graphics-console/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.
- `device`: [Run64 sampled GOP stage 10 with five successful user client opens. The screen capture does not include the completed-frame count or native UI.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run64-run65-gop-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run64-gop-cpu/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.
- `device`: [Run65 reached its diagnostic snapshot. Focus and framing prevent verification of the counters or native UI.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run64-run65-gop-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run65-gop-counters/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.
- `device`: [Run66 showed the Apple logo on the internal panel. Its snapshot showed backboardd=57, SpringBoard=26 and Setup=0. The top of the diagnostic was outside the camera frame.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run64-run65-gop-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run66-gop-copies/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.
- `device`: [Run67 held the Apple logo until the terminal snapshot. It recorded four IOSurface copies, four completed swaps, zero rejects, writable RAM Data, launchd PID 1, backboardd PID 57, SpringBoard PID 27, and no matching Setup PID.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run64-run65-gop-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run67-longer-ui-window/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.
- `device`: [Run68 captured SpringBoard waiting for the LaunchServices store through synchronous XPC and backboardd in CFRunLoop. The Apple logo persisted until the snapshot, which recorded four completed swaps and no Setup PID.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run64-run65-gop-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run68-userspace-stacks/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.
- `device`: [Run69 captured lsd PID 118 in a synchronous \_LSPreferences queue wait while initializing the LaunchServices database. Setup was absent at the snapshot and the internal panel showed the Apple logo before it.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run64-run65-gop-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run69-launchservices/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.
- `device`: [Run70 resolved mobile lsd PID 123's only non-parked thread to the preferences queue wait. The snapshot recorded writable RAM Data, four completed swaps and Setup=0. The internal panel showed the Apple logo before the snapshot.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run64-run65-gop-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run70-preferences-wait/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.
- `device`: [Run71 captured five pending workqueue requests in mobile lsd with one idle worker, no creator and delayed dispatch scheduled. The image contained an ADT without cluster types and selected the EDGE scheduler. Setup was absent at the snapshot.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run64-run65-gop-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run71-lsd-workqueue/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.
- `device`: [Run72 showed the Apple logo until the 360-second diagnostic. The sample recorded six GOP copies, six completed swaps, zero rejects, SpringBoard PID 26, backboardd PID 57 and Setup=0.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run64-run65-gop-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run72-workqueue-admission/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.
- `device`: [Run73 sampled SpringBoard PID 27 waiting for a synchronous BoardServices XPC reply while the mobile lsd workqueue had no pending requests. The panel showed the Apple logo and the sample recorded six completed swaps and Setup=0.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run64-run65-gop-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run73-springboard-stack/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.
- `device`: [Run74 resolved the SpringBoard synchronous XPC wait to CHSChronoServicesConnection subscribing to widget extensions during SBHIconManager initialization. The panel still showed the Apple logo, with six completed swaps and Setup=0.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run64-run65-gop-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run74-springboard-deep-stack/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.
- `device`: [Run75 showed chronod PID 98 and pkd PID 384. The first sampled chronod thread waited in the synchronous BoardServices proxy. No chronod workqueue requests were pending. Six GOP swaps completed and Setup=0.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run64-run65-gop-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run75-chronod/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.
- `device`: [Run76 used the corrected mobile/tmp ownership in RAM Data. At 360 seconds the internal panel still showed the Apple logo. The sample recorded writable Data, six completed swaps and Setup=0.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run64-run65-gop-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run76-mobile-tmp/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.
- `device`: [Run77 resolved the chronod sync wait into ActivityKit and counted 15 liveactivitiesd exits with latest wait status 0x5. The panel showed the Apple logo before the sample and Setup=0 at sampling.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run64-run65-gop-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run77-session-daemon/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.
- `device`: [Run78 recorded the first liveactivitiesd exception as ARM64 BRK \#1. The original SessionSyncEngine executed the trap after MKBEventsRegister returned null. Setup=0.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run64-run65-gop-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run78-session-breakpoint/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.
- `device`: [Run79 presented the original iPadOS 21H461 Hello screen on the internal panel. The camera records the animated greeting and Swipe up to open. Language selection, touch, Setup completion and the home screen were not verified.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run79-key-store-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run79-key-store/boot.img</code>. Revision: `16cedc7b8a9a417e3994e37f420dc6ec485a7da1`.
- `device`: [Run80 reached the original Hello screen from the installed boot\_b image. The panel still showed the animated greeting about 457 seconds after reboot.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run80-installed-hello-20261126.md)
  Command: <code>adb -s 4bed07e4 reboot</code>. Revision: `762cb40641600e4cc01833674f023f4158ff4e1c`.

## Input {#input}

`device-verified`

Components: `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- Root ADB reports NVTCapacitiveTouchScreen with ten slots, X 0–1599 and Y 0–2559, plus NVTCapacitivePen with X 0–12799, Y 0–20479, pressure 0–4095 and tilt -60..60. The live Novatek node uses SPI CS0 at 19.2 MHz and TLMM IRQ GPIO 39.
- Android dmesg reports NVT controller PID 5961, successful firmware update from \`novatek\_nt36523\_k81a\_fw01.bin\` and firmware version 0x1a. Measurements and commands are in reports/elish-live-hardware-20261123.md.

### Configuration {#input-configuration}

- The kernel archive selects QcomGeniSpi and an elish NT36523 adapter. elish-touch=1 enables it after initial RAM Data mount. The opt-in HID bridge uses the original 21H461 IOHIDFamily. Stock fw01 is extracted from the local factory boot image, not checked into the device repo.
- GPIO39 raw rising-edge status gates reads of the full 79-byte elish event. The first 65 bytes hold the checksummed finger data. RAM-only snapshot diagnostics include the GPIO latch count and the first rejected packet's reason and bytes.

### Procedure {#input-procedure}

- Verify preloaded SE4 SPI mode and FIFO, then NT36523 PID 5961/fw01 or a successful SRAM download. Capture physical down, move and lift in portrait, plus HID attachment and report diagnostics. On original Setup Assistant record one continuous take of Hello, bottom-edge swipe, language list and a language tap.

### Development findings {#input-findings}

- Run80 reached the Setup Assistant swipe prompt with no touch driver. The QUP0 SE4, TLMM and panel dependencies were checked against Recovery FDT and pinned MiCode source. The local factory boot image contains the exact fw01. No panel rail/reset, persistent touch flash, AP DMA, or CPU IRQ programming is used by the first probe.
- Run81e passed linked checks on the original IOHIDFamily, 52 private bindings, 207 vtable slots and deferred initialization. Its physical bottom-up attempts produced no response; run83 then captured 40 rejected frames with no SPI errors.
- A firmware-only readback captured touch stage 2 before SE4 access. Kona defines hardware gating at bit 1 of the wrapper 0 slave AHB CBCR. The revised driver follows the stock halt-check rule, checks the vote register and captures it plus the three CBCRs.
- Run84's same-image physical bottom-to-top swipe produced visible Hello UI response. The viewer recovered stage 7, 85 GPIO IRQ edges, 85 reads, zero SPI errors and bad frames, and HID stage 5 with match=1 and 85 reports. The device returned to verified bootloader fastboot; language selection and a physical tap remain unverified.
- scripts/capture-elish-touch.sh accepts ELISH\_CAMERA\_STREAM\_URL as an FFmpeg input with a 5-second read/write timeout; V4L2 remains the default input.

### Completion criteria {#input-completion}

- A physical bottom-to-top swipe on Hello produces visible Setup Assistant feedback; GPIO/SPI/HID counters match with no invalid frames, and stable IDs/releases pass the host harness. A physical language-selection tap remains the next device acceptance step.

### Current limits {#input-limits}

- Physical language tap and Setup continuation remain unverified. Pen, buttons, resume and arbitrary panel variants are outside this milestone.

### Next action {#input-next_action}

- Record a physical language-selection tap and the resulting Setup transition, then verify Setup completion separately.

### Evidence {#input-evidence}

- `host`: [Packet harness passed stable ID, lift, direction, bounds and checksum cases. Pinned cascade fw01 extraction and input range checks passed.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run81-touch-20261126.md)
  Command: <code>c++ -std=c++17 -Wall -Wextra -Werror scripts/test-elish-touch.cpp -o /tmp/test-elish-touch &amp;&amp; /tmp/test-elish-touch</code>. Revision: `9c24ae8f3acf74ea77aa0eaf47c3a5216d726ed2`.
- `host`: [Run82 snapshot built and passed final FAT and linked HID readback \(original IOHIDFamily and 207 linked slots\). Boot image SHA-256 e512ff04491963cfaedd0603d74dc489909076292c17254f4ed827b9e5f7f09d. Device execution pending.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run81-touch-20261126.md)
  Command: <code>bash scripts/build-elish-touch-candidate.sh "$BASE" "$OUT" hid</code>. Revision: `9c24ae8f3acf74ea77aa0eaf47c3a5216d726ed2`.
- `device`: [Working-tree candidate reached original Hello. The continuous recording shows bottom-up gestures without opening the language list. No successful language tap.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run81-touch-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run81e-touch-hid/boot.img</code>. Revision: `9c24ae8f3acf74ea77aa0eaf47c3a5216d726ed2`.
- `device`: [Run83 reached Hello and matched IOHIDEventDriver. Snapshot showed 40 completed reads and 40 rejected frames with no SPI errors. It returned to bootloader fastboot.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run81-touch-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run83-touch-clock.zvLfo4/image/boot.img</code>. Revision: `9c24ae8f3acf74ea77aa0eaf47c3a5216d726ed2`.
- `device`: [Run84 reached Hello and returned to bootloader fastboot after an idle run. The enlarged firmware viewer recovered scanning stage 7 and IOHIDEventDriver match, with zero edge, SPI event-read and HID report counters. Physical gestures were not attempted during this run.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run81-touch-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run84-touch-event.3eD31w/image/boot.img</code>. Revision: `9c24ae8f3acf74ea77aa0eaf47c3a5216d726ed2`.
- `device`: [A subsequent physical bottom-to-top Hello swipe produced visible UI response. The viewer recovered stage 7, 85 GPIO IRQ edges, 85 reads, zero SPI errors/bad frames, and HID stage 5 match=1 with 85 reports. The device returned to verified bootloader fastboot. Camera duration 178.6 s; video SHA-256 476ae25e6e5aa8fa19b821015c5f7e61a13618e4a7664d2834cad9f6868942e5.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-run81-touch-20261126.md)
  Command: <code>fastboot -s 4bed07e4 boot run84-touch-event.3eD31w/image/boot.img</code>. Revision: `83851295de8173e77d7dad53c395a36885e2f2bb`.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- SM8250-AC is the Adreno 650 platform; the pinned SoC package is a candidate source for A650 GMU support.

### Configuration {#gpu-configuration}

- No GPU component is selected in stage 1. Do not use the Adreno 740/SM8550 kit.

### Procedure {#gpu-procedure}

- Defer GPU work until storage, display, memory ownership, firmware and SMMU paths are stable.

### Development findings {#gpu-findings}

- The stage-1 component set leaves the Adreno 650 GPU path disabled. The diagnostic framebuffer uses firmware display output.
- Run79 and run80 presented Hello using the GopFramebuffer CPU-copy path with no Adreno 650 component selected.
- Run81e keeps the GOP framebuffer configuration and selects no Adreno component; no GPU result is inferred from the touch candidate.

### Completion criteria {#gpu-completion}

- GPU submissions, memory mapping, fences and a known Metal-rendered image pass on hardware.

### Current limits {#gpu-limits}

- No GPU firmware, power policy or XNU/Metal execution has been validated on elish.

### Next action {#gpu-next_action}

- Keep GPU disabled until the earlier bring-up stages are verified.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- The target is the Wi-Fi SKU. The stock SoC DTB contains a qca6390-compatible CNSS node; the exact live Wi-Fi firmware and operating path remain to be confirmed.

### Configuration {#network-configuration}

- No wireless component or firmware is selected in stage 1.

### Procedure {#network-procedure}

- Identify the active Wi-Fi/BT hardware and firmware, then test scanning, association, traffic and Bluetooth separately.

### Development findings {#network-findings}

- The stage-1 device tree inherits SoC declarations. Wi-Fi transport and firmware remain to be verified on this board.
- The Setup Assistant boot adds RAM Data, AppleKeyStoreState and GOP presentation while the board component list still omits Wi-Fi and Bluetooth. The Hello test did not reach network selection.
- The run81e touchscreen archives add no Wi-Fi or Bluetooth selection and do not test either subsystem.

### Completion criteria {#network-completion}

- Wi-Fi association and sustained traffic pass; Bluetooth pairing and data transfer are separately verified.

### Current limits {#network-limits}

- The candidate DT node does not establish a working UniXNU driver or identify every wireless firmware input.

### Next action {#network-next_action}

- Confirm the active Wi-Fi/BT devices and firmware ownership from the target configuration.

### Evidence {#network-evidence}

Collect evidence using the next action.

## cellular {#cellular}

`not-applicable`

### Hardware and dependencies {#cellular-inputs}

- M2105K81AC is the Xiaomi Pad 5 Pro Wi-Fi SKU.

### Configuration {#cellular-configuration}

- No cellular modem, SIM, baseband firmware or cellular data path is configured.

### Procedure {#cellular-procedure}

- Do not import enuma/5G modem support into the elish Wi-Fi port.

### Development findings {#cellular-findings}

- The measured M2105K81AC hardware is the Wi-Fi elish SKU. The board configuration and component selection omit the enuma modem and baseband paths.
- The Setup Assistant component additions in board.toml are GopFramebuffer and AppleKeyStoreState. Neither selects a modem or baseband component.
- QcomGeniSpi in run81e serves the NT36523 and adds no enuma modem or baseband configuration.

### Completion criteria {#cellular-completion}

- Not applicable to the Wi-Fi SKU.

### Current limits {#cellular-limits}

- Cellular/baseband support is out of scope for this device repository.

### Next action {#cellular-next_action}

- None.

### Evidence {#cellular-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- The stock SoC DTB contains Kona audio/DSP data; public elish DTS candidates include CS35L41 amplifiers. Active codecs and firmware remain to be confirmed against the selected overlay.

### Configuration {#audio-configuration}

- No audio or DSP component is selected in stage 1.

### Procedure {#audio-procedure}

- Inventory firmware and codec routes, then verify playback, capture, route changes and shutdown/restart behavior.

### Development findings {#audio-findings}

- The stage-1 DTS inherits stock-derived SoC audio declarations. No audio component is selected and codec operation is pending.
- The Setup Assistant boot adds GOP presentation. The board still selects no audio or DSP driver, and the Hello capture provides display evidence only.
- The run81e touch archives add no audio or DSP path; no new playback or capture test was run.

### Completion criteria {#audio-completion}

- Each declared route handles the selected formats through playback or capture and stops cleanly.

### Current limits {#audio-limits}

- No audio/DSP operation has been tested on elish.

### Next action {#audio-next_action}

- Resolve the active audio overlay and firmware dependencies after boot and storage basics.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- A PMGR bridge and command-line setting exist in the draft, based on a same-family implementation; no elish power behavior has been verified.

### Configuration {#power-configuration}

- CONFIG\_XNU\_SHENG\_PMGR and the sheng-pmgr argument are stage-1 candidates and must be reviewed against the pinned profile and elish runtime.

### Procedure {#power-procedure}

- Review the bridge and boot argument before an authorized boot; implement battery, charging, thermal and sleep behavior only from measured evidence.

### Development findings {#power-findings}

- The stage-1 PMGR bridge provides lifecycle publication. Battery, charger, thermal and suspend control remain to be implemented.
- Run79 returned to bootloader fastboot through the diagnostic warm reset. Run80 retained the warm-reset option and omitted both timer arguments. The camera recorded Setup beyond run79's reset time. The board-specific arm64\_platform\_sleep\_hook remains null.
- Run81e used the 600-second warm-return option and returned to bootloader 619 seconds after Booting OKAY. Later touch candidates default to 420 seconds at the owner's request. Panel power sequencing and sleep hooks are unchanged.

### Completion criteria {#power-completion}

- Battery/charging readings match observations and each claimed sleep/resume transition restores dependent peripherals.

### Current limits {#power-limits}

- Battery, charging, thermal policy and sleep/resume are untested.

### Next action {#power-next_action}

- Review the inherited PMGR bridge and validate basic platform stability before adding power controls.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`device-verified`

Components: `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#packaging-inputs}

- Target profile is iPadOS 17.7.11/21H461. The cached IPSW SHA-256 is c84ad24b6981a859eec499b1802be9ac593acfd3dc0a185a76d06e4d767a1451. The supplied stock boot and vendor\_boot use Android header v3; their hashes are recorded in HANDOFF.md. The generated Android v3 image was accepted by elish bootloader through RAM-only fastboot boot.
- A nonzero 8-hex software identity seed was generated and stored as \`unique\_chip\_id\` in the git-ignored \`/root/elish-build-20261123/UniXNU/unixnu.local.toml\` with mode 0600. The value is omitted from tracked files and logs and must stay stable for subsequent builds.

### Configuration {#packaging-configuration}

- The shared packaging command now builds the iPadOS payload and Android v3 boot image from the runtime-managed board configuration. Build metadata continues to mark hardware testing false.

### Procedure {#packaging-procedure}

- Ran \`./unixnu build kernel -D /root/repo/UniXNU-elish --os ipados-17.7.11-21H461\` on Linux; XNU compile and XnuPrelink completed. Ran \`./scripts/package.sh --check --os ipados-17.7.11-21H461\`; dependency, IPSW-input, defconfig and 62-patch checks completed. The package wrapper was run with a temporary sibling symlink to the core checkout because the current workspace directories are not adjacent.
- Added support in core scripts/unixnu/bootimg.py for the documented boot\_image\_kernel.kernel\_compression and append\_dtb settings. Ran scripts/unixnu/test\_bootimg.py and scripts/unixnu/test\_boot\_template.py on the core worktree based on revision 71c5c6569bae6369c0e0f634df8b9bd5afc19139. These core changes are uncommitted.
- The firmware-only probe image and its hash are recorded in the firmware area. Capture the UEFI runtime memory map before preparing an iPadOS payload; device-side probe execution remains pending.
- Recreated and retained /root/repo/UniXNU as a symlink to the core checkout. The normal device-repository entrypoint scripts/package.sh --check --os ipados-17.7.11-21H461 passed and resolved 62 patches without building a payload or final image.
- Ran ./scripts/package.sh --no-deps --os ipados-17.7.11-21H461 --uefi /root/repo/uefi-elish. The build resolved 63 patches and rebuilt XNU, payload, firmware and the Android v3 image.
- Ran the boot-image round-trip verifier, bootimg and boot-template tests, all 65 XnuPrelink tests, the production DarwinBoot Mach-O parser test and the 14-area porting-record check.
- Ran \`fastboot -s ELISH\_SERIAL boot .../boot.img\` on the authorized elish. The bootloader accepted the 67,727,360-byte image. Android ADB reappeared about five seconds later, with no captured UEFI, DarwinBoot or XNU output. Full hashes and qualification limits are in reports/elish-ipados-host-image-20261124.md.

### Development findings {#packaging-findings}

- The published package workflow uses the pinned elish firmware and applies the device build support patch to the pinned public UniXNU revision. Boot image and boot template host tests passed with that patch applied.
- The host build produced kernel.macho at /root/elish-build-20261123/UniXNU/out/elish/ipados-17.7.11-21H461/elish/kernel/kernel.macho \(51,122,176 bytes, SHA-256 7ab7c4c90647e17ae1a301117fc3e067616431a17b164a5ef01b0867603605b2\). Its kernel.json records instruction\_relocation\_complete=false, register\_dataflow\_qualified=false, runtime\_qualified=false, abi\_qualified=false and loadable=false. These qualifications remain false and the candidate is experimental.
- scripts/package.sh has its executable bit set. The configured sibling core path is provided by /root/repo/UniXNU, a symlink to the current core checkout, so scripts/package.sh works from the device repository.
- The core boot-image builder now honors the device configuration's kernel compression and optional DTB append settings and verifies both choices by round trip.
- The 64 MiB iPadOS payload and 67,727,360-byte Android v3 boot image pass the host unpack-and-compare check. Fastboot accepted the current image, verifying transport format and size. Android reappeared about five seconds later, so iPadOS startup has not been verified.
- The current prelink candidate has 260779 inventoried PC-relative encodings, 69294 pointer bindings and 119 extents, but all relocation, register-dataflow, ABI, runtime and loadability qualification fields remain false. At the pinned core revision the emitters set these fields false by design; report edits do not supply the missing proof.
- Both the target IPSW kernelcache.decompressed and the current kernel.macho candidate are Mach-O MH\_EXECUTE. The XnuPrelink file-set emitter requires MH\_FILESET input and does not cover this target path. The current ordinary emitter still leaves instruction relocation, register-dataflow, ABI, runtime and loadability qualification false.
- 2026-11-24: Run04 image 8ef2e0a78c37171b74d50601703aa94b2f8ec7ed7a1aed00fbb0aebfb2bb33e7 reached EBS without XNU execution. Run05 terminal before-mmu image 14c3bf7d50c7e5fb35151d312efa144bdaf648a557fcaf098c2044193b191b32 was fastboot accepted at 23:25:18 CST but did not re-enumerate within 120 seconds; no partition was written. See reports/elish-loader-fat-initrd-20261124.md
- The run28 Android v3 image was read back to verify its kernel, restore APFS image and trust cache. Bootloader fastboot accepted the image and Apple Restore reached PID 1.
- Run35 completed the board preflight, DEBUG FD build and Android boot-image packaging using the run28 payload.
- UNIXNU\_ELISH\_ROOT\_IMAGE provides the pinned host userdata image. The build links the digest bundle's SHA-256 into XNU and passes the bundle to DarwinBoot with --root-policies. Run56 passed FAT readback and reached PID 1 from the unchanged SHNGROOT v1 layout.
- Local builds and package CI pin UniXNU at e7bddb9a7eecdcf81f36da9fa38bd9d4d3f155c2. The build support patch retains --root-policies alongside the upstream --boot-menu-theme option. The elish board selects oc-like by default. The Adreno 740 runtime and kernel ABI updates apply to boards that select that GPU stack.
- Run79 built and checked the AppleKeyStoreState and 21H461 GOP archives. For the installed run80 image, FAT and Android v3 readback verified that the only payload file change was the boot argument list. The kernel, ADT, RootPolicies, trust cache and RAM Data seed were reused.
- Run81e copies the run80 FAT and changes only the patched kernel and arguments. Readback matches the firmware carrier, ADT, RootPolicies, trust cache and RAM Data; the 67756032-byte Android v3 image was accepted by fastboot boot.
- The snapshot candidate extracts its FD from the verified run80 Android v3 carrier and pins both against run79, so a separate firmware diagnostics build can share the UEFI checkout.
- Run85 packs the Linux-prepared APFS Data seed into the verified Run84 FAT payload and removes the RAM-test deadline and snapshot options for the installed build. FAT readback verifies the seed and the retained boot inputs.

### Completion criteria {#packaging-completion}

- Kernel/prelink and firmware build; payload/ADT are internally consistent; image format and size are accepted by the bootloader in an authorized test.

### Current limits {#packaging-limits}

- Run56 proves one exact RAM-only boot image through the full System root and PID 1. The generic prelink qualification and host-generated hardware\_tested fields do not record that device result. The new core pin needs a separate firmware build and device boot.

### Next action {#packaging-next_action}

- Use the same verified root payload path when preparing a writable Data seed for the RAM-only Setup candidate.

### Evidence {#packaging-evidence}

- `host`: [XnuPrelink's 65 host tests passed. Source review confirms relocation, register dataflow, ABI, runtime and loadability remain unqualified.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-offline-audit-20261124.md)
  Command: <code>python3 -m unittest discover -s kits/XnuPrelink -p 'test_*.py'</code>. Revision: `71c5c6569bae6369c0e0f634df8b9bd5afc19139`.
- `host`: [The generated kernel passes DarwinBoot's production Mach-O parser, including LC\_UNIXTHREAD entry and the loader-window bounds.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-offline-audit-20261124.md)
  Command: <code>python3 drivers/DarwinBoot/Test/test-kernel-parser.py out/elish/ipados-17.7.11-21H461/elish/kernel/kernel.macho</code>. Revision: `71c5c6569bae6369c0e0f634df8b9bd5afc19139`.
- `host`: [The current package command built and verified the 64 MiB payload and 67,727,360-byte Android v3 image. Kernel metadata still has loadable=false and hardware\_tested=false.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-ipados-host-image-20261124.md)
  Command: <code>./scripts/package.sh --no-deps --os ipados-17.7.11-21H461 --uefi /root/repo/uefi-elish</code>. Revision: `71c5c6569bae6369c0e0f634df8b9bd5afc19139`.
- `device`: [Elish bootloader accepted the RAM-only image. Android USB enumeration returned about five seconds later without captured UEFI, DarwinBoot or XNU output.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-ipados-host-image-20261124.md)
  Command: <code>fastboot -s ELISH_SERIAL boot /root/elish-build-20261123/UniXNU/out/elish/ipados-17.7.11-21H461/elish/boot/boot.img</code>. Revision: `208b47d20e87d3876fd862bb1f0ee0c17467b0c2`.
- `device`: [Working tree over recorded source baselines: FAT config, xnu entry, DarwinBoot request, 256 MiB window and EBS Success with accepted-snapshot=1. The probe reset before XNU. Log SHA-256 507186f7e5b12ccb5b32c45c31b761c752fa329ff3a9812b8ef08109a9ad1f97. run05 later did not return USB; its pstore is pending.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-loader-fat-initrd-20261124.md)
  Command: <code>adb reboot bootloader; fastboot getvar product; fastboot boot run04-fat-child/boot.img; fastboot boot backups/lineage-reader-boot.img; adb root; adb exec-out cat /sys/fs/pstore/console-ramoops-0</code>. Revision: `f03839d31a3f07e9e4b032fcf850ac0dfb9961a0`.

## Diagnostics {#diagnostics}

`planned`

### Hardware and dependencies {#diagnostics-inputs}

- UEFI screen output is captured in four user-provided frames. One RAM-only entry-probe run has indirect USB timing consistent with the post-MMU XNU checkpoint, but no screen recording or serial log was captured. ADB authorization was unavailable after that run. Root Recovery ADB is now available and its Linux memory-map evidence is recorded separately in reports/elish-recovery-memory-map-20261124.md.
- Run09 was flashed to the backed-up active boot\_b slot and then restored. The user photo shows the EBS, XNU-entry and pre-MMU bands. Root ADB from the verified LineageOS reader found no pstore files, including no ELISH\_XNU\_ENTRY\_PMSG marker. Commands, hashes and limits are in reports/elish-xnu-entry-visual-retest-20261125.md.

### Configuration {#diagnostics-configuration}

- check-elish.py validates static board inputs and the runtime-managed memory, userdata GPT and UEFI readiness required by the package build.

### Procedure {#diagnostics-procedure}

- Keep build output, image hashes, source revisions and any authorized boot observations with the corresponding porting record entry.

### Development findings {#diagnostics-findings}

- A successful warm reset followed by fastboot continue and root ADB yielded a 21189-byte pstore capture of the pre-BDS memory probe. The HII-order image reached the menu and later returned through USB mass storage with no readable pstore.
- The preflight has a static-only mode for host validation and a strict default mode for build gating.
- The original full image and FDT memory-map probe were accepted by RAM-only fastboot boot and returned to Android without captured UEFI, DarwinBoot or XNU output. The later XNU entry image enabled blue and magenta entry bars and a six-second stage-3 reset after MMU enable. USB returned to Android about 17 seconds after fastboot enumeration, consistent with the configured three-second menu timeout and probe delay. This suggests the post-MMU probe ran, but no screen or serial evidence confirms it. The command, image hash and timing are in reports/elish-xnu-entry-probe-20261124.md.
- Root Recovery ADB now provides a Linux 4.19.325 FDT and /proc/iomem capture for the two DRAM banks. These establish the Recovery kernel's resource view. The UEFI GetMemoryMap descriptors, Qualcomm RAM Partition entries and final ExitBootServices map remain unobserved. See reports/elish-recovery-memory-map-20261124.md.
- A device trace captured two FV HOBs, successful FVB installation, and EFI\_ACCESS\_DENIED from GetFwVolHeader on both handles. The FDF now sets READ\_ENABLED\_CAP and READ\_STATUS on both firmware volumes. The memory-map probe uses DEBUG\_ERROR because DEBUG\_INFO is filtered by the elish 0x8007EE0F debug mask.
- The user-provided frames show the Project Silicium elish title, validated 45-region MMU setup, successful PEI HOB construction, DXE Core entry and its Memory Allocation HOB dump. They do not show the custom probe marker or its RAM Partition/GetMemoryMap output. See reports/elish-live-uefi-hob-observation-20261124.md.
- Elish adapted the enuma warm-reset ramoops capture. A RAM-only boot recorded successful PcdDxe dispatch and reached CoreStartImage for EnvDxe; no return marker was captured. See reports/elish-uefi-ramoops-20261124.md.
- The device exported a 14317-byte ramoops log after the Info Blk repair. It confirms RAM Partition protocol installation and a later missing HII String protocol assertion in ConPlatformDxe. The follow-up run with corrected HII ordering reached Android USB mass-storage mode after fastboot continue, with no readable pstore.
- 2026-11-24: Recovery after run03/run04 used fastboot boot of the backed-up LineageOS reader, followed by adb root/pstore export. Do not use fastboot continue, which led to mass storage or shutdown. Wait for actual enumeration, allowing 120 seconds; the loader probe timeout itself is 20 seconds. Run05 probing stopped after that deadline; the user was asked to reboot directly into root ADB. See reports/elish-loader-fat-initrd-20261124.md
- 2026-11-25: The user photo shows DarwinBoot's green handoff band, 256 MiB window and entry-register output; EBS is confirmed, but no blue/magenta entry band or XNU checkpoint is visible. The source image identity is unknown. A six-second entry-reset image was accepted by fastboot and Android ADB returned as lineage\_elish; root ADB found an empty pstore, with the user's visual observation of colored bars still pending. See reports/elish-xnu-entry-retest-20261125.md.
- 2026-11-25 run07: fastboot accepted the 67,751,936-byte entry-checkpoint image \(SHA-256 38b548e03d2a0156f443e010cfdecca2becd7bc745f911a56dbb99e1b99c1e37\). The terminal XNU patch appends its ramoops marker only when SCTLR\_EL1.M=0 and ring metadata is valid; without a recovered pstore the marker and XNU entry are unconfirmed. USB disconnect/re-enumeration is inconclusive. The user currently reports fastboot, while the latest host snapshot enumerated no tablet. See reports/elish-xnu-entry-checkpoint-20261125.md.
- Offline audit compared Linux v4.19 persistent\_ram\_buffer and the elish RamLogWrite implementation. A marker can be appended only while the ring is unwrapped with enough contiguous space. The run07 writer missed the exact-capacity wrap of start; scripts/patch-xnu-ramoops-checkpoint.py now wraps it. A temporary kernel copy assembled to 276 bytes \(SHA-256 0ad2ca17724f66adf25afd473008e9c47842c2b00d55d8b1ec79ba6c40b9086f\); run08 was then built offline with the corrected writer: the 64 MiB payload SHA-256 is ab5b2b00fc2fa592bf71434e01c93fd793ff48d6c13aa763a45ecdaae297ac1d and the 67,751,936-byte boot image SHA-256 is 9cd0577439a5f143ff11d81cdaa6aece79da01a25cfd5cfdf67ddea0a7a5075a. It was later RAM-booted; root ADB recovered no pstore files and reported an invalid deflate size, so the checkpoint remains unconfirmed. See reports/elish-xnu-entry-checkpoint-run08-20261125.md.
- 2026-11-25 run09: the close photo directly shows DarwinBoot green EBS, XNU stage-1 blue and stage-2 magenta pre-MMU bands, confirming XNU execution through the pre-MMU checkpoint. The image includes a six-second post-MMU PSCI reset, but fastboot return does not independently prove that stage. The configured pmsg marker was absent from the empty pstore. The original boot\_b backup was restored and the reader returned root LineageOS ADB. See reports/elish-xnu-entry-visual-retest-20261125.md.
- 2026-11-25 run18: built a separate post-VM marker kernel and DEBUG-only pmsg readback image. The kernel writes magic/complement at 0xb03ff000 only after \`\_arm\_vm\_init\` returns; the UEFI probe reads it before its EBS stop. Both images are host-built and untested on elish; the current direct stage remains pre-MMU. See reports/elish-run18-post-vm-pmsg-20261125.md.
- The after-mmu ramoops checkpoint assembled on a copy of the 21H461 build. Run28 used the separate launchd checkpoint and recorded the cyan band both on the host camera and in the user close-up.
- Run34 was accepted by fastboot and then disappeared from USB. The verified reader never reached download and no kernel log was recovered. Its built-in Android drivers could modify SMMU and UFS state before PID 1, so the image is retired. Run35 uses the passive UEFI path.
- Run51 returned to bootloader fastboot about 20 seconds after boot. The camera recorded the BSD root authentication panic and Recovery pstore was empty.
- Run52's verified Lineage reader was recovered from boot\_b by a read-only ADB export and matched the historical SHA-256. Its RAM-only boot yielded unauthorized ADB and no ramoops capture.
- Run56 used bootloader fastboot and a camera. The recorded PID 1 checkpoint confirms both verified APFS mounts and Apple launchd main. The tablet warm-restarted to bootloader fastboot.
- Run57 captured the mount\[3\] exit panic after allowing PID 1 to continue. USB returned to bootloader fastboot in 88.33 seconds. The exit status is outside the camera frame. See reports/elish-run57-pid1-continues-20261126.md.
- Run58 showed the pre-MMU marker at 220 seconds into the continuation video and re-enumerated in bootloader fastboot 257 seconds after Booting OKAY. Run59 with the same packed seed and the earlier kernel reproduced the mount\[3\] exit. See reports/elish-run58-writable-ram-data-20261126.md.
- The opt-in elish-userspace-snapshot deadline records the verified boot Data mount and current PIDs of launchd, backboardd, SpringBoard and Setup on the panic screen before the RAM-only reset deadline.
- Run61 returned in 157.65 seconds, with the camera file ending at 124.58 seconds. The RAM-only reader booted after host USB reauthorization, then enumerated with an unauthorized ADB transport. No ramoops was retrieved. Run62 changes only the snapshot argument from 135 to 95 seconds and passed FAT readback.
- Run62 segmented H.264 capture preserved the 95-second snapshot. Its sample found launchd=1 main=1, SpringBoard=26, backboardd=0 and Setup=0. The bootloader re-enumerated 117.49 seconds after launch.
- Run63 removed -v and moved the snapshot to 185 seconds while all other FAT payload files matched run62. The snapshot found launchd=1 main=1, backboardd=57, SpringBoard=0 and Setup=0. The bootloader re-enumerated 207.84 seconds after launch.
- Run64 returned to verified bootloader fastboot 207.85 seconds after launch. Run65 passed build and readback. Its first download timed out. After USB re-enumeration a direct libusb probe sent all 14 bytes of getvar:product, followed by a four-second bulk IN timeout with zero bytes. See reports/elish-run64-run65-gop-20261126.md.
- A physical cable reconnect changed the tablet USB device number from 016 to 017. Fastboot 37.0.3 still timed out on getvar product, so the run65 capture stopped at device identity verification.
- After manual re-entry into bootloader, run65 passed all identity checks, booted from RAM and returned to verified fastboot about 253 seconds after Booting OKAY. Segment 024 captures the diagnostic with unreadable counters.
- Run66 returned to verified bootloader fastboot after 253 seconds. The repositioned camera captured the Apple logo, launchd, backboardd and SpringBoard readings. The upper GOP rows were outside the frame.
- Run79 first stalled in fastboot Sending with the device still enumerated. The retry revalidated all four identity fields and succeeded. It captured Hello on video and returned to verified bootloader fastboot after 382.55 seconds. See reports/elish-run79-key-store-20261126.md.
- Run80's installed image and original boot\_b backup each matched an independent full LUN read. Recovery rebooted normally and the camera captured the Hello screen through the previous reset window. See reports/elish-run80-installed-hello-20261126.md.
- Run81e adds a continuous camera capture with hash and identity checks before RAM boot. The continuous 623-second recording shows the pre-MMU bands, Apple logo, original Hello and physical gesture attempts without opening the language list. A fresh verified fastboot enumeration followed at 19:31:00 CST. No partition write or fastboot continue was issued.
- The initial firmware-only viewer showed three text lines too small to read in the camera capture. The viewer reset through PSCI and the next frame showed the installed image's XNU entry markers. The touch candidate now carries its own deadline screen as a second capture route. The corrected viewer recognizes XNU timestamps and uses the PMIC warm return.
- scripts/capture-elish-touch.sh accepts ELISH\_CAMERA\_STREAM\_URL for FFmpeg capture while retaining V4L2 as the default camera source.

### Completion criteria {#diagnostics-completion}

- Every claimed milestone has a reproducible command, matching source/image revision and accessible result.

### Current limits {#diagnostics-limits}

- Run79 confirms the original Hello screen. The terminal snapshot counters could not be read from the camera. Setup completion and persistent Data are untested. Production prelink qualification flags remain false.

### Next action {#diagnostics-next_action}

- Verify all four bootloader identity fields before the next RAM-only boot and check camera framing before recording.

### Evidence {#diagnostics-evidence}

- `host`: [scripts/check-elish.py --static-only passed. Runtime memory ownership remains unverified.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-offline-audit-20261124.md)
  Command: <code>python3 scripts/check-elish.py --static-only</code>. Revision: `71c5c6569bae6369c0e0f634df8b9bd5afc19139`.
- `host`: [Built the routine FD with the FVB read-status fix and a separate diagnostic memory-map DXE. The diagnostic image contains no iPadOS payload.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-dxe-fv-read-status-20261124.md)
  Command: <code>./unixnu build firmware -D /root/repo/UniXNU-elish --uefi /root/repo/uefi-elish --edk2 /root/repo/uefi-elish/Mu_Basecore -j 8</code>. Revision: `66421cb7bb5694843aec8de1ca3d1de4c20cca38`.
- `device`: [Fastboot accepted the iPadOS image and the FDT memory-map probe. Android USB returned after each boot. The probe FDT property could not be read after ADB authorization was lost.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-ipados-host-image-20261124.md)
  Command: <code>fastboot -s ELISH_SERIAL boot /root/elish-build-20261123/UniXNU/out/elish/ipados-17.7.11-21H461/elish/boot/diagnostics/elish-memory-map-fdt-probe.img</code>. Revision: `208b47d20e87d3876fd862bb1f0ee0c17467b0c2`.
- `device`: [Fastboot accepted the 67,727,360-byte RAM-only entry-probe image. Android USB returned about 17 seconds after fastboot enumeration, consistent with the configured menu timeout and six-second post-MMU reset. This is indirect evidence only because no screen or serial output was captured. ADB returned unauthorized. No partition was written.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-xnu-entry-probe-20261124.md)
  Command: <code>fastboot -s ELISH_SERIAL boot /root/elish-build-20261123/UniXNU/out/elish/ipados-17.7.11-21H461/elish/boot/diagnostics/elish-xnu-entry-reset.img</code>. Revision: `208b47d20e87d3876fd862bb1f0ee0c17467b0c2`.
- `device`: [Fastboot getvar confirmed product elish. Fastboot accepted the current 67,727,360-byte image, then ADB identified stock Android 13 V816.0.2.0.TKYCNXM. No UEFI/DarwinBoot/XNU logs were captured, and Android shell could not read pstore.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-ipados-host-image-20261124.md)
  Command: <code>fastboot -s ELISH_SERIAL getvar product &amp;&amp; fastboot -s ELISH_SERIAL boot /root/elish-build-20261123/UniXNU/out/elish/ipados-17.7.11-21H461/elish/boot/boot.img</code>. Revision: `208b47d20e87d3876fd862bb1f0ee0c17467b0c2`.
- `device`: [Fastboot accepted elish-xnu-arm-vm-return.img and Android USB returned. Host USB logs show a disconnect at 20:09:13 and Android enumeration at 20:09:26. This timing is indirect and does not confirm the \_arm\_vm\_init return marker.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-xnu-entry-probe-20261124.md)
  Command: <code>fastboot -s ELISH_SERIAL boot /root/elish-build-20261123/UniXNU/out/elish/ipados-17.7.11-21H461/elish/boot/diagnostics/elish-xnu-arm-vm-return.img</code>. Revision: `208b47d20e87d3876fd862bb1f0ee0c17467b0c2`.
- `device`: [Working tree over recorded source baselines: FAT config, xnu entry, DarwinBoot request, 256 MiB window and EBS Success with accepted-snapshot=1. The probe reset before XNU. Log SHA-256 507186f7e5b12ccb5b32c45c31b761c752fa329ff3a9812b8ef08109a9ad1f97. run05 later did not return USB; its pstore is pending.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-loader-fat-initrd-20261124.md)
  Command: <code>adb reboot bootloader; fastboot getvar product; fastboot boot run04-fat-child/boot.img; fastboot boot backups/lineage-reader-boot.img; adb root; adb exec-out cat /sys/fs/pstore/console-ramoops-0</code>. Revision: `f03839d31a3f07e9e4b032fcf850ac0dfb9961a0`.
- `device`: [Fastboot product was elish and accepted the six-second entry-reset image; ADB returned as lineage\_elish. Root pstore was empty. No visual confirmation of XNU entry or MMU enable is recorded.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-xnu-entry-retest-20261125.md)
  Command: <code>fastboot -s 4bed07e4 getvar product &amp;&amp; fastboot -s 4bed07e4 boot /root/elish-build-20261123/UniXNU/out/elish/ipados-17.7.11-21H461/elish/boot/diagnostics/elish-xnu-entry-reset.img &amp;&amp; adb -s 4bed07e4 root &amp;&amp; adb -s 4bed07e4 shell ls -l /sys/fs/pstore</code>. Revision: `71c5c6569bae6369c0e0f634df8b9bd5afc19139`.
- `device`: [Fastboot 37.0.3 verified product=elish and accepted the corrected run08 image RAM-only. The user photo shows the green ExitBootServices handoff. Root ADB found an empty pstore and Invalid compression size for deflate: 0; no XNU entry marker was recovered, so entry remains unconfirmed.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-xnu-entry-checkpoint-run08-20261125.md)
  Command: <code>fastboot -s 4bed07e4 getvar product &amp;&amp; fastboot -s 4bed07e4 boot run08-xnu-entry-checkpoint-corrected/boot.img &amp;&amp; fastboot -s 4bed07e4 boot backups/lineage-reader-boot.img &amp;&amp; adb -s 4bed07e4 root &amp;&amp; adb -s 4bed07e4 shell ls -la /sys/fs/pstore</code>. Revision: `4b3da68ea0aca815a80e8d1bad802dfec8d5c905`.
- `device`: [Fastboot 37.0.3 verified product=elish and flashed run09 to active boot\_b successfully. The user photo directly shows the green EBS, blue XNU-entry and magenta pre-MMU bands. The pmsg marker was not recovered from root reader ADB; original boot\_b was restored successfully.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-xnu-entry-visual-retest-20261125.md)
  Command: <code>fastboot -s 4bed07e4 flash boot_b run09/boot.img; fastboot reboot; fastboot -s 4bed07e4 flash boot_b backups/boot_b.img; fastboot -s 4bed07e4 boot backups/lineage-reader-boot.img; adb -s 4bed07e4 root; adb -s 4bed07e4 shell ls -la /sys/fs/pstore</code>. Revision: `71c5c6569bae6369c0e0f634df8b9bd5afc19139`.
- `device`: [Run28 RAM-booted the 21H461 restore APFS root through RamBlock. The recording shows the cyan marker painted only after PID 1 successfully writes kern.initproc\_spawned=1. Apple launchd reached main. The full System root and persistent Data remain unverified.](https://github.com/crystalWinter666/UniXNU-elish/blob/244061c315de95bf7c3bb795de4d4f29a0832260/reports/elish-restore-root-20261125.md)
  Command: <code>fastboot -s 4bed07e4 boot /root/elish-build-20261123/UniXNU/out/elish-darwinboot-20261125/run28-restore-launchd-cyan/boot.img</code>. Revision: `24de4f60e84762378ce9b1e906b86827b1b2121c`.

</div>
