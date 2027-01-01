# Xiaomi Mi 10 Pro \(cmi\) / SM8250

[wangjiaxue001/UniXNU-cmi](https://github.com/wangjiaxue001/UniXNU-cmi)

<div v-pre>

Xiaomi Mi 10 Pro \(cmi\), SM8250, 8 GB SKU. The board firmware builds and runs on the handset: the UniXNU menu lists the device, the volume keys work, DarwinBoot validates the payload and exits boot services, and the kernel executes with the MMU on. The kernel then panics inside PE\_init\_iokit and still has no output path of its own \(no exposed UART, framebuffer not mapped in kernel address space\). No storage, display or input driver is implemented yet.

Source record: [porting.toml](https://github.com/wangjiaxue001/UniXNU-cmi/blob/504c4c04cb16d90f3c521fed34dae3e8b6b542b1/porting.toml), `504c4c04cb16d90f3c521fed34dae3e8b6b542b1`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `planned` |
| [Display](#display) | `planned` |
| [Input](#input) | `planned` |
| [GPU](#gpu) | `not-applicable` |
| [Network](#network) | `planned` |
| [cellular](#cellular) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`host-verified`

### Hardware and dependencies {#configuration-inputs}

- Format 2 device config derived from examples/device/board.toml, not from umi \(format 1, standalone repository\).
- SoC source is UniXNU-sm8250-common, pinned in feeds.toml at 3f6034d21b4e5f6830c76ca4da4fe3b6fc0125fa.
- OS profile ipados-17.7.11-21H461 exists in the UniXNU tree and is shared with umi.
- Budget: the cmi boot partition is a 128 MiB image \(the stock boot.img is exactly that\), which caps \[payload\] size\_mib at 64 once the 51,892,224-byte kernel.macho and the trust cache are inside the same ramdisk.

### Configuration {#configuration-configuration}

- board.toml: schema\_version = 2, board.name=cmi, board.soc=SM8250, board.soc\_source=sm8250, board.kit=cmi.
- kernel.defconfig=cmi\_defconfig; config\_fragments and patch\_series follow the template layer order arch, soc, os, device.
- Arrays replace inherited values, so every fragment and series entry is listed explicitly.
- \[payload\] size\_mib = 64, loader = firmware, kernel\_args = -v serial=3 keepsyms=1 kt\_fixed\_zones=120 \(the umi set for this SoC\).
- \[payload\] panic\_screen = true with the entry probe left at stages 1-2 only \(no entry\_probe\_reset\_delay\): panic\(\) and panic\_trap\_to\_debugger both branch into the \_\_text tail renderer, which paints the panic text on the boot-args framebuffer and parks.
- \[adt\] carries product.model, defaults.vmm-present = 1, defaults.sleep-disabled = 1 and chosen.kernel-ctrr-to-be-enabled = 0.

### Procedure {#configuration-procedure}

- Validated board.toml parses with tomllib: schema\_version 2, dram\_size 0x1fbb00000, payload.adt.chip\_id 164 \(hex\).
- The package workflow consumes it end to end: scripts/package.sh --os 17 --uefi ../uefi-cmi runs fetch, tree, firmware, kernel and images from this file alone.

### Development findings {#configuration-findings}

- payload.adt.chip\_id is parsed as hexadecimal by scripts/unixnu/devicetree.py \(int\(str\(chip\_id\), 16\)\); the template value 207 means 0x207, so cmi uses 164 = 0x164.
- board.example must stay unset: build and bootimg reject example repositories.
- scripts/unixnu/feeds.py resolve\_soc\(\) looks up the feed by \(kind = "soc", name = board.soc\_source\) and raises "soc source sm8250 needs a pinned commit" when neither feeds.toml nor unixnu.lock carries one, so the pin is a build input, not documentation.
- The paths of this area also cover .github/\*\*: scripts/porting-record.py check --base compares every non-Markdown path with the area patterns, and an unowned path fails with "add its owner area and paths". Every area that owns a changed path must also touch its own findings or evidence in the same commit; patches/\*\* belongs to both firmware and packaging, board.toml and configs/\*\* to configuration.
- .github/workflows/porting-record.yml only calls UniXNU/UniXNU/.github/workflows/porting-record.yml@main, so the checks that run here are the upstream ones: python3 tools/scripts/porting-record.py check --device device --base &lt;before&gt;.
- board.toml \[firmware\] packages must list every PACKAGES\_PATH root the DSC chain includes, and \[firmware.defines\] mirrors the research-build switch set of the reference device umi \(ENABLE\_SECUREBOOT, MEMORY\_PROTECTION, SHIP\_MODE, DEVICE\_MODEL, BUILDID\_STRING\). Both lists are now exercised by every firmware and package run rather than being untested intent.
- scripts/unixnu/util.py clang\_bin\(\) symlinks clang, lld-link, llvm-lib and llvm-rc into CLANG\_BIN and raises "not found on PATH" for the first one missing, so the firmware job must provide unversioned names for all four; the workflow creates them from /usr/lib/llvm-\*/bin when the distribution only ships versioned binaries.
- The firmware job runs fetch, tree and firmware as separate steps so a failure is attributable to source fetching, tree assembly or the EDK2 build without reading step logs.
- Actions logs cannot be downloaded without authentication even on a public repository \(403\), but check-run annotations can be read anonymously; the firmware job therefore emits the tail of its build logs with ::error::, and also force-pushes the complete transcript to the ci-logs branch, so a failure is readable without a token. The same trick publishes a successful build: the FD and its sha256 go to the fd branch, because the artifact download endpoint needs authentication even for a public repository.
- The first package with \[payload\] size\_mib = 192 produced a 201,752,576-byte boot image, which cannot be flashed into a 128 MiB partition; 64 MiB keeps kernel, payload and trust cache inside it, and kernel.macho measures 51,892,224 bytes, so the margin is comfortable.
- reAAAq/UniXNU-umi runs the same SM8250 SoC: its \[payload\] also uses size\_mib = 64 with keepsyms=1 and kt\_fixed\_zones=120, its \[payload.adt\] chip\_id 0x164 matches this device's qcom,msm-id, and its userdata geometry \(first\_lba 0x2c0000, lba\_bytes 4096\) differs from cmi only in last\_lba \(0x3b51ffa vs 0x3b4b7fa\).
- board.toml gained an \[adt\] table on 2026-11-27. scripts/unixnu/devicetree.py reads the top-level adt table and always emits /defaults, /options and /product, so without values those nodes exist but are empty. The values follow UniXNU-sheng: defaults.vmm-present = 1 because there is no Apple PMGR or SEP, so AMFI must not wait for an ApplePMGRNub, and chosen.kernel-ctrr-to-be-enabled = 0 because this SoC has no CTRR. The empty ADT was one candidate for the early stop; filling it changed nothing, so it is excluded rather than explained.
- panic\_screen = true as of 2026-11-28: with stage 3/4 disabled the panic cave starts right after the stage-2 cave, so the 0xa1f-byte renderer fits the padding. The 2026-11-06 handset image \(package run 42197631375, head 948ba01\) predates the panic\_screen switch entirely, so 'no panic text seen then' never tested this path. Reading the panic text, not the reset watchdog, is now the diagnosis signal: a wedged kernel returns to fastboot through the watchdog after 40-100 s, which is indistinguishable from a probe reset \(control experiment, boot-never.img\).
- The entry probe is now the board's only kernel-side visibility, so board.toml controls it directly: entry\_probe\_reset\_delay = 10 switches the payload step from patch-xnu-entry-probe.py --no-reset to --reset-delay 10 and adds stage 3, which resets the SoC through PSCI ten seconds after the MMU is on. With the shipped values the handset therefore always reboots about ten seconds after the kernel starts, and that reboot is the signal, not a crash.
- panic\_screen had to be switched off in the same change: patch-xnu-entry-probe.py places the panic screen in the padding right after the last enabled stage cave, so enabling stage 3 left 0x9d0 bytes while the panic screen is 0xa1f bytes \("panic screen is 0xa1f bytes at 0xfffffff0073ec620, the padding ends at 0xfffffff0073ecff0"\). It would paint nothing anyway: without a display component or framebuffer node the kernel has no vinfo screen to paint on.
- ShengUfs was selected on 2026-11-06 and reverted the same day: the kernel link failed on verified-root, boot-progress and IOBlockStorageDevice symbols, so \[components\] include is back to the five-component baseline with no \[kernel\] archives \(letting the build derive it\) and no native-ufs-root=1. What survives the revert is selection-independent: the \[userdata\] geometry and umi's cpu\_regs stay, and dts/cmi.dts keeps the extra compatible.
- Three tooling rules were learned the hard way and are worth keeping: an explicit \[kernel\] archives list replaces the derived one and must reproduce it in full \("unixnu: \[kernel\] archives needs component entries for: ArmCpu, ArmDTPlatform, SoftwareAES", then test -f "$CRYPTO\_ARCHIVE" failed, because build-corecrypto-14.py, its --namespace pass and build-libpthread-kernel.py are derived entries too\); porting-record expands the dependency closure of \[components\] include \("components without an area: \['VerifiedRoot', 'VirtioMmioBlock'\]"\); and a changed file's owner area must update its findings in the same commit \("board.toml: update configuration findings or evidence with this change"\).

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component belongs to an area; status shows intended overrides and patch order.

### Current limits {#configuration-limits}

- The SoC repository is private, so the pinned commit cannot be fetched or reviewed from a host without credentials; the pin is only as good as that push.
- No UniXNU checkout exists on this host, so ./unixnu defconfig, fetch and status have never run locally against board.toml; they only run inside the workflows.
- board.toml still points the entry probe at \_mac\_policy\_initmach, a checkpoint the kernel never reaches; the effective signal on the handset is the stage-3 reset, and the deeper bisection is done with the cave probes described under diagnostics instead of through board.toml.

### Next action {#configuration-next_action}

- Keep the entry probe as the default safety net, and move the bisection settings out of board.toml once the kernel reaches a console: they exist only because the handset cannot show a kernel message.

### Evidence {#configuration-evidence}

- `host`: [The package workflow read this board.toml and the pinned feeds, fetched and assembled the tree, and built firmware, kernel and payload from them: kernel.macho 51,892,224 B, payload.img 67,108,864 B and a boot.img in the UniXNU output tree. Every earlier configuration change in this area has the same shape of evidence, so the file resolves and builds end to end rather than merely parsing.](https://github.com/wangjiaxue001/UniXNU-cmi/actions/runs/46000747605)
  Command: <code>scripts/package.sh --os 17 --uefi ../uefi-cmi</code>. Revision: `e4aecc88898d4e81ef4231850663f7bb405001f0`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Android boot image: 4096-byte pages, tags at 0x100 \(Xiaomi SM8250 convention, confirmed by parsing the stock header: page\_size at 0x24, header\_version at 0x28\).
- Identity: qcom,msm-id 0x164 with SoC revision 0x00020001, qcom,board-id 0x24.
- Splash handoff region: cont\_splash\_region 0x9c000000 size 0x2300000, taken from the device device tree; this is the surface both the firmware and DarwinBoot draw on.
- UEFI FD at 0x9FC00000 size 0x00300000 and UEFI stack at 0x9FF90000 size 0x40000, from the uefiplat.cfg embedded in xbl.
- Reference firmware package uefi-umi/Platforms/Xiaomi/umiPkg: Application/, Drivers/, Include/, Library/, umi.dec, umi.dsc, umi.fdf. Its DSC includes KonaPkg/KonaPkg.dsc.inc, so the SM8250 SoC layer is shared and only board PCDs and board drivers need changing.

### Configuration {#firmware-configuration}

- \[\[bootimg.dtb\_node\]\] adds /reserved-memory/splash\_region with label cont\_splash\_region for the stock bootloader.
- firmware.config=cmi, dsc=Platforms/Xiaomi/cmiPkg/cmi.dsc, fd=Build/cmiPkg/&\#123;target&\#125;\_CLANGPDB/FV/SILICIUM\_UEFI.fd.
- cmiPkg/Include/&\#123;APRIORI.inc,DXE.inc,RAW.inc,Library/\*.h&\#125; carry the driver order: Fat, UniXNURamDiskDxe, InheritedFbDxe, UmiButtonsDxe, ConPlatform, ConSplitter, GraphicsConsoleDxe, UniXNUDxe, DarwinBoot and BdsDxe last.

### Procedure {#firmware-procedure}

- Compile the board DTS with dtc -I dts -O dtb -i &lt;soc dts dir&gt;; apply bootimg.dtb\_node with fdtput via ./unixnu bootimg.
- Flash with fastboot flash boot &lt;repacked image&gt;; fastboot boot refuses unsigned images on this handset.

### Development findings {#firmware-findings}

- cmiPkg is a line-for-line derivative of Platforms/Xiaomi/umiPkg: same \!include KonaPkg/KonaPkg.dsc.inc, same library and driver list; only the SMBIOS PCDs, the stack base and the CCD flags differ.
- scripts/unixnu/firmware.py runs "build -p &lt;firmware.dsc&gt; -a AARCH64 -b &lt;target&gt; -t CLANGPDB", then requires the file named by firmware.fd to exist and to be exactly uefi\_fd.size bytes from Resources/Configs/cmi.toml \(0x00300000 here\); a base value in the config is only passed to the build as -D FD\_BASE.
- package.edk2\_dir\(\) raises "no edk2 tree: pass --edk2 DIR \(a Mu\_Basecore checkout\)" when neither --edk2/UNIXNU\_EDK2 nor a fetched refer edk2 module is present, and it then requires MdePkg/MdePkg.dec; Mu\_Basecore is a submodule of uefi-umi, so a recursive checkout provides it.
- The DSC chain needs PACKAGES\_PATH entries that resolve KonaPkg and QcomPkg \(Silicon/Qualcomm\), umiPkg INFs and the FLASH\_DEFINITION cmiPkg/cmi.fdf \(Platforms/Xiaomi\) and Silicium packages \(Silicon/Silicium\); board.toml \[firmware\] packages lists those roots. The FD is written to &lt;uefi&gt;/Build/cmiPkg/&lt;target&gt;\_CLANGPDB/FV/, not to the UniXNU output tree, because the DSC sets OUTPUT\_DIRECTORY = Build/cmiPkg.
- The first successful firmware build needed three fixes together: the PACKAGES\_PATH roots, --edk2 pointing at the Mu\_Basecore submodule, and a cmiPkg Include tree \(APRIORI.inc, DXE.inc, RAW.inc plus the UmiSpmiLib and UmiRpmhLib headers\) that cmi.fdf and cmi.dec reference but the package did not have.
- This handset refuses fastboot boot for an unsigned image: ABL answers "Failed to load/authenticate boot image: Load Error" and stays in fastboot with the backlight on. Header version 0 and 1, with and without an appended device tree, fail identically, so the rejection is authentication rather than image layout.
- fastboot flash boot is not unconditional either: the image must carry the stock metadata shape. The package artifact \(header version 1, dtb appended to the kernel\) makes the phone return to fastboot within seconds, while the same kernel and payload repacked as header version 2 with the stock dtb section \(1,613,904 B\), tags 0x100 and os\_version 0x1a000182 is accepted. The working image is 69,152,768 B.
- GOP and ConIn must exist before BdsDxe runs: BDS registers the console variables and connects the consoles in its BeforeConsole phase, so InheritedFbDxe and UmiButtonsDxe listed after BdsDxe in the APRIORI table are never bound by GraphicsConsoleDxe and UniXNU.efi starts headless. Reordering the APRIORI and DXE lists so they precede BdsDxe is what made UniXNU.efi start and draw its own menu.
- The package payload must be published by UniXNUPkg/Driver/UniXNURamDiskDxe, the module docs/zh/porting/uefi-firmware.md names: umi's bring-up driver UmiRamPayloadDxe rejected the 64 MiB package volume \(its check demanded Sectors\*512 to equal the span exactly\), and the menu fell back to its built-in configuration with "no boot entry found". Replacing it in cmi.dsc, DXE.inc and APRIORI.inc made the menu list the Mi 10 Pro entry again.
- UniXNU reads its configuration from \\EFI\\UniXNU\\unixnu.toml \(PcdUniXNUConfigPath\), so a FAT payload volume needs a VFAT long-name entry: an 8.3 name such as UNIXNU.TOM cannot match a four-character extension, and the firmware then falls back to its built-in action-only menu.
- cmi.fdf includes Include/DXE.inc, so an INF listed in both places is emitted twice and GenFv aborts with "the Nth file and Mth file have the same file GUID"; APRIORI.inc is a priority list and may repeat an INF that DXE.inc or the FDF already lists.
- With the order fixed the handset reaches the whole documented chain. The screen shows the UniXNU menu with the Mi 10 Pro entry and the config path, the volume keys move the selection, choosing the entry prints DarwinBoot's ARM64 mapping \(va=0xFFFFFFF00427C000 pa=0xC007C000 args=0xC417C000, display base 0x9C000000, row 4320, 1080x2340x32\), the command line and "inputs validated; exiting boot services" - which also proves the ADT carries every placeholder DarwinBoot requires.
- cmiPkg has no panel init and no backlight control: it relies on the panel the stock bootloader left scanning, so the framebuffer at 0x9c000000 keeps updating and can be written by the firmware, by DarwinBoot and by a kernel probe. That is why 2026-11-27 could read kernel progress from the screen at all.
- The board briefly carried its own kernel progress implementation \(kits/cmi/CmiKlog.c, scripts/build-cmi-klog.py and a hand-edited copy of zzz-boot-progress.patch\). It is removed: format 2 already exposes \[payload\] panic\_screen, and reAAAq/UniXNU-umi ships a complete SM8250 boot-progress package, so a second implementation only adds surface area to maintain.
- The arm\_init panic probe was withdrawn the same evening it was written, and it answered nothing. The first revision died in git apply \("corrupt patch ...:16": blank context lines need a leading space\), the corrected diff applied and arm\_init.c compiled without a single warning, and the build then failed at a make target the baseline never reaches \("LDFILELIST bsd", then Error 2\) with no compiler diagnostic anywhere in the step log. Its premise was also wrong: panic\(\) runs after the MMU is on, where vinfo has no framebuffer, so the probe could not have painted anything.

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- The kernel handoff is confirmed, but the kernel's own output path is not: no UART is exposed and no video console exists, so everything after ExitBootServices is invisible unless a probe draws on the splash region \(see diagnostics\).
- cmiPkg does not bring the panel up itself: backlight, DSI init and mode setting are still the stock bootloader's. A cold panel that ABL leaves dark would leave this firmware blind.
- Memory-reservation preservation is not verified: only splash\_region is declared with no-map, and the other 21 reserved regions are described but not enforced.
- The build needs uefi-umi at 030effd or newer: earlier revisions have no cmiPkg/Include tree, so the \!include lines of cmi.fdf fail.

### Next action {#firmware-next_action}

- None on the firmware side: the remaining boot failures are kernel-side. Revisit only when the kernel needs a different framebuffer handoff than the splash region DarwinBoot already passes.

### Evidence {#firmware-evidence}

- `host`: [The firmware step completed in 58 s and wrote uefi-cmi/Build/cmiPkg/DEBUG\_CLANGPDB/FV/SILICIUM\_UEFI.fd; the follow-up size check passed against uefi\_fd.size 0x00300000, and the uploaded cmi-uefi-fd artifact is 412840 bytes compressed. Nothing was booted by this run.](https://github.com/wangjiaxue001/UniXNU-cmi/actions/runs/42015025767)
  Command: <code>./unixnu firmware -D ../UniXNU-cmi --uefi ../uefi-cmi --edk2 ../uefi-cmi/Mu_Basecore</code>. Revision: `c245f21cbf3e135e0d6d629b09159116101e5232`.
- `device`: [On the handset the repacked image boots: the DXE log and the UniXNU menu appear \(Mi 10 Pro entry, config label, volume keys move the selection\), and choosing the entry prints DarwinBoot's ARM64 mapping and ends with "inputs validated; exiting boot services". The kernel then runs, which is the boundary between this area and diagnostics.](https://github.com/wangjiaxue001/UniXNU-cmi/actions/runs/46000747605)
  Command: <code>python tools\repack_boot_v2.py &lt;package boot.img&gt; &lt;payload.img&gt; -o boot-stocklike.img; fastboot flash boot boot-stocklike.img; fastboot reboot</code>. Revision: `e4aecc88898d4e81ef4231850663f7bb405001f0`.

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmCpu`, `ArmDTPlatform`.

### Hardware and dependencies {#cpu-inputs}

- 8 CPUs, compatible qcom,kryo, MPIDR affinity 0x0, 0x100, 0x200, 0x300, 0x400, 0x500, 0x600, 0x700 \(device DT /cpus/cpu@N\).
- GICD 0x17a00000 size 0x10000; GICR 0x17a60000 size 0x100000; redistributor-stride 0x20000 \(device DT\).
- PSCI method smc \(device DT /psci\).

### Configuration {#cpu-configuration}

- dts/sm8250.dtsi declares /cpus with timebase-frequency, /psci, and the GIC node with unixnu,adt-name = "intc" and phandle 1.
- Each CPU carries unixnu,cluster-type: cpu@0-300 are "E" and cpu@400-700 are "P", derived from the measured capacity-dmips-mhz values 0x1c0 versus 0x3fe-0x400.
- The interrupt-controller at 0x0b220000 is qcom,kona-pdc, not GICR, and is deliberately not exported yet.

### Procedure {#cpu-procedure}

- dtc compiles the tree; check\_adt.py confirms 8 CPUs, timebase-frequency present, psci method valid, phandle unique.

### Development findings {#cpu-findings}

- timebase-frequency is absent from the vendor device tree; 19200000 is the SM8250 architectural timer constant and is still unverified on hardware.
- \#address-cells is not in the ADT property whitelist and was dropped from the GIC node.
- The boot CPU path works on the handset: the kernel reaches arm\_init, finishes arm\_vm\_init and processor\_bootstrap, and a PSCI SYSTEM\_RESET issued from patched kernel code after processor\_bootstrap really reboots the phone, so the XNU view of the CPU and of the PSCI conduit is usable.
- Only the boot CPU has been exercised. arm\_init publishes the secondary entry and starts the platform expert, but secondary CPU bring-up happens later in the boot, which the kernel never reaches, so nothing is known about CPUs 1-7 or about timer and IPI delivery on this board.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- Timer frequency and IPI delivery unmeasured: the kernel panics before processor startup, so no clock tick has been observed.
- No dynamic voltage or frequency control: no cpufreq node and no CpuFreq package.

### Next action {#cpu-next_action}

- Once the kernel boots past PE\_init\_iokit, read the arch timer frequency from a kernel log and either confirm or correct timebase-frequency; then exercise secondary CPU start.

### Evidence {#cpu-evidence}

- `device`: [The probe branches to a cave that issues PSCI SYSTEM\_RESET \(0x84000009\) as soon as processor\_bootstrap returns, and the phone rebooted, so both the call and the SMC conduit work. The same tool with the checkpoint one call earlier \(\_arm\_vm\_init\) also rebooted, which pins the failure later than the whole of arm\_init.](https://github.com/wangjiaxue001/UniXNU-cmi/actions/runs/46000747605)
  Command: <code>python tools\_local_probe.py --run 46000747605 --symbol _processor_bootstrap --after-call; fastboot flash boot dist\boot-after-processor.img</code>. Revision: `e4aecc88898d4e81ef4231850663f7bb405001f0`.

## Memory and DMA {#memory}

`implemented`

Components: `SoftwareAES`.

### Hardware and dependencies {#memory-inputs}

- Three DRAM banks: 0x80000000+0x3bb00000, 0xc0000000+0xc0000000, 0x180000000+0x100000000.
- Bank sum 0x1fbb00000 \(7.93 GiB\); a 0x4500000 \(69 MiB\) hole sits at 0xbbb00000..0xc0000000.
- 22 reserved-memory regions with base and size read from the device tree, including cont\_splash\_region, dfps\_data\_region and disp\_rdump\_region.
- Display surface handed over at 0x9c000000, 1080x2340, stride 4320 bytes \(DarwinBoot's own report\).

### Configuration {#memory-configuration}

- cmi.dts declares exactly one enabled memory node with one reg range: base 0x80000000, size 0x1fbb00000.
- payload.dram\_size in board.toml equals that size; the ADT generator rejects any difference.

### Procedure {#memory-procedure}

- dtc compiles the tree; check\_adt.py verifies one memory node, single range and exact dram\_size equality.
- Write probes verify what the kernel can actually reach: a store to an address from kernel code, and ml\_io\_map for memory the kernel has not mapped itself.

### Development findings {#memory-findings}

- The ADT generator requires one contiguous DRAM range, so the three banks are expressed as their sum rather than the 0x200000000 span; the hole is not declared as DRAM.
- arm\_vm\_init completes on the handset with that single-range description, so the physical map and dram\_size are accepted by the kernel rather than being a mere generator prerequisite.
- reserved-memory no-map and reusable attributes are not set: they were not measured, and they decide whether the kernel may allocate those ranges.
- The display surface is not mapped in kernel address space: a store to 0x9c000000 from patched kernel code at the \_InitIOKit entry faults \(the phone stops instead of taking the reset the control probe takes\), while the same code with only the reset stub reboots. So the boot arguments pass a surface address the kernel never maps.
- PE\_state lives in \_\_DATA\_CONST, which is mapped read-only: writing PE\_state.video to point the kernel at the splash region faults as well. A PE\_Video has to be built on the stack and the kernel told to map the surface itself.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- no-map/reusable per region unknown; SMMU ownership and DMA bit width not inventoried.
- No mapping exists for the splash region in kernel VA, which is what blocks every kernel-side output path.

### Next action {#memory-next_action}

- Decide per reserved region whether it is no-map, starting with the display and firmware regions, and record the DMA/SMMU ownership before any storage work.

### Evidence {#memory-evidence}

- `device`: [A PSCI reset cave placed after the arm\_vm\_init call reboots the phone, so the early VM setup completes with the board's single DRAM range. A later probe that stores to 0x9c000000 from the same kind of cave stops instead, which is the measurement that the display surface is not mapped.](https://github.com/wangjiaxue001/UniXNU-cmi/actions/runs/46000747605)
  Command: <code>python tools\_local_probe.py --run 46000747605 --symbol _arm_vm_init --after-call; fastboot flash boot dist\boot-after-armvminit.img</code>. Revision: `e4aecc88898d4e81ef4231850663f7bb405001f0`.

## Storage and root {#storage}

`planned`

### Hardware and dependencies {#storage-inputs}

- UFS host: compatible qcom,ufshc, reg 0x1d84000+0x3000 and 0x1d90000+0x8000 \(ICE\), interrupt SPI 0x109 level-high, lanes-per-direction 2.
- userdata GPT entry: first\_lba 0x2C0000, last\_lba 0x3B4B7FA, lba\_bytes 4096 \(measured on this handset, 226.18 GiB\).
- Device storage: sda 254.7 GB with super 8.5 GiB of dynamic partitions.

### Configuration {#storage-configuration}

- dts/sm8250.dtsi defines ufs \(label ufs, unixnu,adt-name ufshc, interrupt-parent &lt;&amp;intc&gt;\) and ufsphy \(0x1d87000, qcom,ufs-phy-qmp-v4\); both default to disabled.
- dts/cmi.dts enables them with status = "okay" and adds "qcom,sm8250-ufshc" to the &amp;ufs compatible list after the stock "qcom,ufshc"; the extra value exists only so the ShengUfs personality \(rewritten by scripts/build-cmi-ufs.py\) can bind.
- board.toml does not select ShengUfs. The selection, \[kernel\] archives and native-ufs-root=1 were tried on 2026-11-06 and reverted the same day after the kernel link failed; what stays is independent of the selection \(\[userdata\] geometry and the umi cpu\_regs\), and dts/cmi.dts keeps the extra compatible for the day it returns.

### Procedure {#storage-procedure}

- GPT was read by dumping 8 sectors of /dev/block/sda and parsing the header on the host, because TWRP ships no sgdisk, parted or fdisk.

### Development findings {#storage-findings}

- scripts/build-cmi-ufs.py rewrites the fetched ShengUfs copy for SM8250: GCC\_UFS\_PHY\_AXI\_ENABLE 0x77018 -&gt; 0x77010, GCC\_UFS\_PHY\_AHB\_ENABLE 0x77024 -&gt; 0x77018, compatible qcom,sm8550-ufshc -&gt; qcom,sm8250-ufshc, GDSCR 0x77004 unchanged. Verified on the host against the real GccUfs.h and NativeUfs.cpp, and the CI log shows the recipe executing from &lt;tree&gt;/scripts/ during the kernel build.
- Selecting ShengUfs does not link on this revision. scripts/build-arm-driver.py compiles NativeUfs with -DNATIVE\_VERIFIED\_BLOCK=1 -DNATIVE\_VERIFIED\_BLOCK\_MULTI\_POLICY=1 unconditionally, so libShengUfs.a references verified\_root\_key, verified\_root\_policies, verified\_root\_policy\_count, vr\_open, vr\_verify\_block and vr\_xnu\_crypto; NativeUfsBlock also derives from IOBlockStorageDevice and calls boot\_progress\_poll. The 2026-11-06 link failed on exactly those symbols.
- The bookkeeping is settled for when that stack exists: an explicit \[kernel\] archives list replaces the derived one, so it must carry build-corecrypto-14.py, build-corecrypto-14.py --namespace, component:ArmDTPlatform, component:ArmCpu, component:SoftwareAES, build-cmi-ufs.py immediately before component:ShengUfs, and build-libpthread-kernel.py. porting-record also expands the dependency closure of \[components\] include, so selecting ShengUfs requires VirtioMmioBlock and VerifiedRoot to be claimed by an area.
- UFS should follow reAAAq/UniXNU-umi, not the ShengUfs component. umi runs the same SM8250 and never selects ShengUfs: its package carries UmiUfsProbe.cpp, UmiUfsRead.inc and UmiNativeUfsHost.inc, a board-side host adapter over the unchanged upstream block implementation, and it observes through its own early-trace side channel because the kernel has no console.
- umi's measured SM8250 constants differ from ShengUfs exactly where expected: GCC mapped at 0x177000 with GDSCR at +0x004 bit31, AXI at +0x010 bit0, AHB at +0x018 bit0 and PHY\_AUX at +0x09c; controller 0x1d84000/0x3000; SMMU 0x15000000/0xd0000 with the two streams matched by SMR 0x0e0 and 0x4e0. Its bring-up order is a template: power and clock check, controller map and identification, DMA allocation that must land in owned RAM, SMMU dual-stream plan, stop the firmware queue and require 0x78 and 0x80 to read zero, start the queue, NOP OUT, power-mode query with a 0xD0 wake, up to twenty TURs, then READ CAPACITY asserted against the board geometry \(umi 0x3b51fff, cmi 0x3b4b7fa\).
- umi's adapter is a read-only probe: UmiUfsRead.inc states that it publishes no block devices. It cannot mount a root volume, so copying it answers "can the controller be driven" and not "can iOS boot from this storage".

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory. Reads: capacity, GPT and known blocks correct. Root: volume mounts and launchd starts.

### Current limits {#storage-limits}

- No PHY, clock, reset, regulator or SMMU inventory; no component build.
- ShengUfs is not selected: this revision compiles it with verified-root forced on, so it cannot link without the VerifiedRoot kit, a root policy bundle, boot-progress and IOStorageFamily.
- Root mount is untested because \[payload.adt\] root\_match\_volume\_uuid and \[userdata\] windows are still unset, and no board-side driver publishes an IOMedia yet.
- The SM8250 branch-enable offsets come from umi, not from this board, and have never run on cmi.

### Next action {#storage-next_action}

- After the kernel has an output path, write a package-level UFS host adapter with umi's bring-up order and this board's geometry, publishing a block device so a root volume can be mounted; do not re-select ShengUfs.

### Evidence {#storage-evidence}

Collect evidence using the next action.

## Display {#display}

`planned`

### Hardware and dependencies {#display-inputs}

- Panel selected by the bootloader: msm\_drm.dsi\_display0=qcom,mdss\_dsi\_j2\_p2\_1\_38\_0c\_0a\_dsc\_cmd.
- Timings: 1080x2340, 24 bpp, 60 Hz \(clock 681489024 Hz\) and 90 Hz, DSC command mode, mi,panel-id 0x4a32.
- Panel GPIOs: reset GPIO 12, TE GPIO 66; rails vci, vddio, dvdd, lab, ibb.
- DCS init, off and timing-switch sequences copied byte-exact from the device tree into dts/panel-j2-p2-1-38-0c-0a.dtsi.
- Firmware-side surface: cont\_splash\_region at 0x9c000000, 1080x2340, stride 4320 B, handed to the kernel by DarwinBoot as a plain physical address.

### Configuration {#display-configuration}

- GopFramebuffer reads the firmware GOP framebuffer through PE\_current\_console, so it consumes no device-tree node; no mdss or dsi node is declared.
- Panel initialization therefore belongs to the firmware package \(cmiPkg\), not to the ADT.
- No display component is selected: GopFramebuffer was selected on 2026-11-27 and reverted the same day because its kernel archive does not exist \(see findings\).

### Procedure {#display-procedure}

- Panel node was extracted with tools/fdt2dts.py from /sys/firmware/fdt pulled in TWRP.
- Kernel-side reachability is tested with ml\_io\_map\(0x9c000000, 0x2300000\) from a cave patched into the entry of \_InitIOKit, followed by a row write or by a PSCI reset.

### Development findings {#display-findings}

- Adding an mdss node to the SoC DTSI would be dead weight for the GOP path; the display work is firmware-side.
- Android cross-check: dumpsys display reports 1080x2340, 60/90 Hz, density 440, HDR types 1-4, 420 nits peak.
- The firmware's own drawing works: the UniXNU menu and its background are painted into 0x9c000000 by UniXNURamDiskDxe and DarwinBoot prints its handoff there, so the surface is live and writable from firmware-side code with a flat physical mapping.
- The kernel does not inherit a usable framebuffer. video\_console.c only maps the surface when v\_baseAddr has bit 0 set \(makeMapping = \(kernel\_map == VM\_MAP\_NULL\) \|\| \(0 \!= \(1 &amp; newVideoVirt\)\); the boot argument carries the clean address 0x9c000000\), so initialize\_screen\(\) treats it as a virtual address that was never mapped, and every kernel console path stays dark. Calling initialize\_screen\(\) early from a cave hangs, so the panel cannot simply be taken over at \_InitIOKit entry.
- Selecting GopFramebuffer does not produce build/gop-framebuffer/libGopFramebuffer.late.a: build-xnu-4k-baseline.sh takes exactly that path for CONFIG\_XNU\_NATIVE\_MOBILE\_DISPLAY and the build stops at "test -f $MOBILE\_DISPLAY\_ARCHIVE failed". No script in the UniXNU tree builds either display archive \(build-gop-framebuffer.py, build-mobile-display.py and build-gop-legacy-display.py are all absent\), and the selection was reverted.
- The two builders that do exist live in UniXNU-sheng and are not portable recipes: build-gop-legacy-display.py asserts the arm64/iOS 17 pairing, hardcodes 358 absolute addresses of sheng's prelink as .set bindings plus instruction-word checks, and pulls in wifi, touch, ADSP and backlight probes besides the display; build-gop-framebuffer.py asserts one exact prelink sha256 \(aded28d3...6798\). Both are whole-device bundles that happen to emit libNativeLegacyDisplay.late.a / libGopFramebuffer.late.a.
- build-xnu-4k-baseline.sh is the authority on what an archive must satisfy before it enters the link: it force-loads the archive path per config switch and validates it inline \(python snippet\) before the link. A cmi archive has to satisfy that check, not reproduce sheng's addresses.
- The reset-on-success variant of the ml\_io\_map probe was flashed on 2026-11-28 and the handset was back in fastboot within about fifteen minutes, which is the shape of a successful mapping: the cave builds the address, calls ml\_io\_map\(0x9c000000, 0x2300000\), writes one row and resets. It is not yet an answer, because a panic at the same call site also resets the phone \(measured with the \_panic cave\), so a control address that cannot be mapped has to park the kernel before the signal counts.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- No kernel framebuffer at all: panic screen, kernel console and boot progress are all unavailable until a display archive exists.
- cmiPkg has no panel init and no backlight, so the display depends on the state the stock bootloader leaves behind.
- Whether ml\_io\_map can reach the splash region is not settled: one run ended with the phone back in fastboot, which is consistent with a successful map and reset, but a panic at the same call site produces the same reboot, so the control run decides it.

### Next action {#display-next_action}

- Flash the panic\_screen build \(package run off this commit\), photograph the rendered panic text and registers, and name the failing provider or assert from it; keep stage 3/4 off so the renderer keeps its padding.

### Evidence {#display-evidence}

Collect evidence using the next action.

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- Touch controller st,fts at i2c@a94000, address 0x49, interrupt hwirq 39 with flags 0x2008.
- reset GPIO 38, irq GPIO 39, rails named vdd \(bus\) and avdd \(power\), firmware st\_fts\_j1.ftb, x-max 1080 / y-max 2340.
- Keys: vol\_up is PM8150 GPIO6 active low, power is PON1 \(KPDPWR, code 0x74\), vol\_down is PON2 \(RESIN, code 0x72\), and hall\_key sits on tlmm GPIO14 \(device DT\).

### Configuration {#input-configuration}

- dts/touch-fts49.dtsi is a reference transcription only: the reference device repository \(UniXNU-sheng\) exports no touch node and no i2c node, so touch binds through board package state, not through the ADT.
- No input component is selected; the firmware-side keys are handled by UmiButtonsDxe in cmiPkg.

### Procedure {#input-procedure}

- Node extracted with tools/fdt2dts.py; properties read from /proc/device-tree in TWRP.

### Development findings {#input-findings}

- cmi uses the same ST FTS family as umi, so umi's FTS transport work is a candidate for reuse; its always-on PM8150B GPIO5 power trick is cmi-unverified.
- ShengHidInput binds on board-level touch state and the IOHIDFamily 2031.120.4 ABI; the ABI record is required for the archive build.
- Volume up and down already work on the handset inside the UniXNU menu, but they arrive through the firmware \(PM8150 GPIO6 and PON2\), which says nothing about the kernel-side input path.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- No i2c or tlmm node in the SoC DTSI; regulator wiring and firmware loading path unverified.
- Candidate ShengHidInput is not selected until the bus nodes exist and the IOHIDFamily ABI record is provided.

### Next action {#input-next_action}

- Add the i2c bus and tlmm nodes to the SoC DTSI from measured values, then wire the touch node.

### Evidence {#input-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`not-applicable`

### Hardware and dependencies {#gpu-inputs}

- SM8250 pairs with Adreno 650; no UniXNU GPU implementation targets this part.

### Configuration {#gpu-configuration}

- No GPU component selected; Adreno740 and AdrenoMetal cover A740/SM8550 only.

### Procedure {#gpu-procedure}

- None yet.

### Development findings {#gpu-findings}

- Selecting Adreno740 here would misreport the hardware range.

### Completion criteria {#gpu-completion}

- No GPU milestone is claimed for cmi: framebuffer output through the firmware GOP does not need a GPU component, and nothing in the catalog targets Adreno 650.

### Current limits {#gpu-limits}

- Out of scope until a GPU component declares SM8250 support; framebuffer output does not need one.

### Next action {#gpu-next_action}

- None.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- WLAN chip and firmware are not inventoried; cnss\_wlan\_region and pil\_wlan\_fw\_region exist in the device tree.

### Configuration {#network-configuration}

- No component selected.

### Procedure {#network-procedure}

- None yet.

### Development findings {#network-findings}

- Ath12kWifi is the only Wi-Fi implementation in the catalog and targets a different part.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained traffic pass with the selected firmware.

### Current limits {#network-limits}

- Hardware identification pending.

### Next action {#network-next_action}

- Identify the WLAN chip from the vendor device tree or a booted Android log.

### Evidence {#network-evidence}

Collect evidence using the next action.

## cellular {#cellular}

`planned`

### Hardware and dependencies {#cellular-inputs}

- The handset has a modem partition and mdm1m9kefs1-4; modem firmware and EFS are not inventoried.

### Configuration {#cellular-configuration}

- No component selected.

### Procedure {#cellular-procedure}

- None yet.

### Development findings {#cellular-findings}

- QcomBaseband documents an SC7180 IPA path; SM8250 applicability is unproven.

### Completion criteria {#cellular-completion}

- Modem firmware loads, QRTR/QMI services answer, SIM identity is read and a data session completes.

### Current limits {#cellular-limits}

- Hardware identification and firmware extraction pending; last in the adaptation order.
- Candidate QcomBaseband is not selected: its documented IPA data path is SC7180, SM8250 applicability unproven.

### Next action {#cellular-next_action}

- None until storage and root are verified.

### Evidence {#cellular-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Device tree shows bolero codec, wsa/rx/tx macros and cs35l41 amplifiers; ADSP firmware not inventoried.

### Configuration {#audio-configuration}

- No component selected.

### Procedure {#audio-procedure}

- None yet.

### Development findings {#audio-findings}

- Audio depends on ADSP bring-up, which is not implemented for SM8250.

### Completion criteria {#audio-completion}

- Each declared route carries the selected format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- Last in the adaptation order.

### Next action {#audio-next_action}

- None until platform, storage and display are verified.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- PMIC topology not inventoried; device tree shows pm8150-class regulators used by display and touch.
- Two PON keys \(KPDPWR 0x74, RESIN 0x72\) and PM8150 GPIO6 are reachable from the firmware, which is how the menu is driven today.

### Configuration {#power-configuration}

- No component selected.

### Procedure {#power-procedure}

- None yet.

### Development findings {#power-findings}

- umi qualified a 512 MiB conventional window and a 256 MiB DarwinBoot allocation on the same SoC; cmi payload windows are still unvalidated, though the current 64 MiB payload plus a 512 MiB Darwin window boots.
- Sleep is declared disabled to the kernel \(\[adt\] defaults.sleep-disabled = 1\) because the firmware owns the panel and there is no PMGR; nothing about real suspend has been tested.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- Sleep/resume and battery are unverified; owned\_memory\_size is still the template value.

### Next action {#power-next_action}

- Validate the payload memory window and the reset path on hardware before claiming any power feature.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`device-verified`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- OS donor: iPad7,1 / iPadOS 17.7.11 / 21H461 / j120ap, ApChipID 0x8011, ApBoardID 12.
- kernel.prelink pins kernelcache sha256 f18b4df8... and early\_security\_init com.apple.driver.AppleMobileFileIntegrity=0xfffffff005ab4ae0.
- XNU source pin: xnu-10063.141.1, commit d8b8029, the default of scripts/build-xnu-4k-baseline.sh.
- Payload volume: CMIXNU, 64 MiB, loader firmware, kernel.macho at /EFI/UniXNU/Payloads/kernel.macho plus its .adt.

### Configuration {#packaging-configuration}

- \[payload\] volume CMIXNU, size 64 MiB, loader firmware, kernel\_args -v serial=3 keepsyms=1 kt\_fixed\_zones=120.
- \[kernel\] archives is unset, so the build derives the recipe list; whenever it is written explicitly it must reproduce that list in full.
- The XNU patch series are arch, soc and device; device:patches/xnu/series lists the two XnuPrelink patches and no board-owned diff.

### Procedure {#packaging-procedure}

- dtc compiles the board DTS; check\_adt.py validates the generator preconditions; scripts/package.sh builds firmware, kernel, payload and boot image on a macOS runner.
- For the handset the artifact is repacked to the stock metadata shape \(header version 2, stock dtb section, tags 0x100, os\_version 0x1a000182\) before flashing.

### Development findings {#packaging-findings}

- patches/xnu/ is claimed by both this area and firmware, and porting-record demands a findings update from every owner in the same commit: two consecutive rejections named firmware first, then packaging, for the same patch change. Touch both areas whenever a patch is added or edited.
- The board carries no XNU patch of its own: the klog variant of zzz-boot-progress.patch was deleted together with the implementation it needed, and patches/xnu/series lists only the two XnuPrelink patches.
- The OS patch series cannot be reused whole: profiles/os/ipados-17.7.11-21H461/patches/xnu/series starts with zzz-boot-progress.patch, whose bsd/kern/bsd\_init.c hunk needs sheng's XNU\_SHENG\_PMGR block, so git apply fails. cmi keeps a local copy without that hunk and lists only the XnuPrelink patches.
- patch\_series entries are series files, not patches: listing a .patch path makes the parser read the patch header as a file name \("patch missing: --- a/libkern/c++/OSKext.cpp"\). Entries inside a series may use a component: prefix.
- The package produces kernel.macho 51,892,224 B, payload.img 67,108,864 B \(mtools FAT32\) and a boot image with the dtb appended to the kernel \(header version 1\).
- That boot image cannot be flashed as-is on this handset: ABL returns to fastboot. Repacking the same kernel and payload as header version 2 with the stock dtb section \(1,613,904 B\), tags 0x100 and os\_version 0x1a000182 gives a 69,152,768-byte image that boots, which also fits the 128 MiB partition with room to spare.
- Kernel payload edits for probing must be made in place: rewriting the payload volume with a self-made FAT16 image makes the firmware refuse it and the screen shows no bands at all, so the probe tools read the kernel's cluster chain, patch those clusters and leave the FAT and directory entries byte-identical.
- The entry probe is applied by the payload step \(scripts/patch-xnu-entry-probe.py\) whenever panic\_screen or entry\_probe\_reset\_delay is set: stage 1 paints a blue band at kernel entry with the MMU off, stage 2 a magenta band just before the MMU is enabled, and stage 3 resets the SoC through PSCI after the delay. The bands occupy the 1/16 slices below the green DarwinBoot band, which is why the screen shows four stripes while the kernel runs.
- panic\_screen stays off while stage 3 is enabled: both are placed in the same \_\_text tail padding, and the 0xa1f-byte panic screen no longer fits once stage 3 takes its cave.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- No root volume and no trust cache in the payload: the kernel panics before it could use either.
- The payload builds with mtools on the runner; no equivalent exists on this host, which is why probe images re-use a published payload instead of rebuilding one.
- The payload path still points at a kernel that panics inside PE\_init\_iokit, so the image is a bring-up vehicle rather than a bootable system.

### Next action {#packaging-next_action}

- Re-enable panic\_screen once a kernel display archive exists, and keep the payload volume byte-stable so probe images stay comparable.

### Evidence {#packaging-evidence}

- `device`: [The kernel and payload this run produced are the ones on the handset: after the repack and flash, selecting the menu entry hands the kernel over and the entry-probe bands appear, so the payload volume, the kernel.macho it carries and the boot image layout are all accepted by the bootloader and by DarwinBoot.](https://github.com/wangjiaxue001/UniXNU-cmi/actions/runs/46000747605)
  Command: <code>python tools\repack_boot_v2.py &lt;package boot.img&gt; &lt;payload.img&gt; -o boot-stocklike.img; fastboot flash boot boot-stocklike.img</code>. Revision: `e4aecc88898d4e81ef4231850663f7bb405001f0`.
- `host`: [All steps of the package job succeeded \(tools, platform seed, package, images\), and the run uploaded kernel.macho 51,892,224 B, payload.img 67,108,864 B and boot.img together with package.manifest.json.](https://github.com/wangjiaxue001/UniXNU-cmi/actions/runs/46000747605)
  Command: <code>scripts/package.sh --os 17 --uefi ../uefi-cmi</code>. Revision: `e4aecc88898d4e81ef4231850663f7bb405001f0`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- TWRP recovery shell over adb \(serial b7c8640e\) provides root for GPT, device tree and bootargs reads.
- Android 14 on this handset is a user build: no su, no Magisk/KernelSU, adb root refused, dmesg and /proc/cmdline denied to shell.
- No UART is exposed on this board and the kernel has no console, so every kernel-side observation has to be encoded as something the screen or the host can see.

### Configuration {#diagnostics-configuration}

- tools/fdt2dts.py converts an FDT blob to dts; tools/check\_adt.py replays the generator preconditions.
- Probe tooling lives outside this repository, next to the image artifacts: \_local\_probe.py \(branch a kernel symbol to a reset cave, in place in the payload\), \_console\_prep.py, \_mapprobe.py, \_fbprobe.py, \_panic\_strings.py \(static extraction of every panic format string\), \_panic\_id.py \(identify one panic by format-string address, address range or caller LR\), \_xnu\_calls.py and bootimg\_sections.py.
- Caves are chosen from the padding the upstream tooling itself reserves: cave 3 at 0xfffffff0073ec5c0 and the panic-screen padding from 0xfffffff0073ec680 to 0xfffffff0073ecff0 for this kernel build.

### Procedure {#diagnostics-procedure}

- dd if=/dev/block/sda bs=4096 count=8, then pull and parse the GPT header on the host.
- adb pull /sys/firmware/fdt, then python tools/fdt2dts.py to produce a 37,086-line dts.
- Patch the kernel inside a published payload, repack the boot image, flash it, and read the outcome from the screen or from whether the phone comes back to fastboot.

### Development findings {#diagnostics-findings}

- fdtdump rejects fdt.cmi.dtb with 'header is not valid' although the header is valid; a self-written parser is used instead. dtc from the MSYS2 package also needs libyaml-0-2.dll next to dtc.exe even for -O dts.
- The boot image header is easy to mis-read: page\_size sits at 0x24 and header\_version at 0x28, while 0x20 is tags\_addr. Reading one slot early silently yields page\_size 0x100, which makes every section offset wrong \(and once sent a whole evening after a phantom "empty ramdisk"\).
- The entry probe gave the first positive: with entry\_probe\_reset\_delay = 10 the screen showed the green DarwinBoot band, the blue stage-1 band and the magenta stage-2 band, and the phone reset itself about ten seconds later. Stage 3 runs only after msr SCTLR\_EL1, so the reset proves the MMU enable succeeded, and the bands prove the probe reads the framebuffer base and row stride from the boot arguments \(0x9c000000 / 4320\).
- Bisection by moving a reset cave along the boot path, one call at a time, established the whole of arm\_init: resets after \_arm\_vm\_init and after \_processor\_bootstrap both fire, so PE\_init\_platform, the early VM and processor bootstrap all return.
- The stop is later and is not a deadlock: a reset cave placed after the call to \_PE\_init\_iokit never fires, so that function does not return, while a cave on \_panic itself makes the phone reset, so the kernel does panic rather than hang.
- The panic is inside \_InitIOKit. A reset cave after \_InitIOKit never fires; inside it, resets after IOMachPortInitialize, interruptAccountingInit, the IOPlatformExpertDevice allocation and its constructor all fire, so the first eight calls return and the panic comes from the virtual calls after them - gRootNub-&gt;init\(dtTop\), attach\(NULL\) or record\_startup\_extensions\_function\(\) \(iokit/Kernel/IOStartIOKit.cpp:134-171\).
- The two panics \_InitIOKit can raise itself are excluded: the x0 of the panic was compared with the addresses of "Failed to allocate IOKit root nub @%s:%d" and "Failed to initialize IOKit root nub @%s:%d" and matched neither. A caller-LR test also excluded a panic inside IODeviceTreeAlloc's own body.
- There is no kernel output path at all, measured rather than assumed: a store to 0x9c000000 from kernel code faults, ml\_io\_map is the only remaining primitive, and initialize\_screen\(\) only maps the surface when v\_baseAddr has bit 0 set, which the boot argument does not. PE\_state cannot be patched either, because it lives in \_\_DATA\_CONST.
- The host side is a usable signal in itself: after repeated resets ABL falls back to fastboot \(about 100 s\), and the device shows up as \`fastboot devices\` again. A probe that resets on one outcome and parks on the other therefore reads out over USB with nobody watching the panel.
- A probe can also paint: the cave writes through the surface address the boot arguments carry, which is how stage bands and any custom stripe reach the panel with the MMU on. Anything that needs a value rather than a flag can be drawn as bars.
- Static tooling removes most flashes: \_panic\_strings.py decodes the format string of 3772 of the 3822 panic call sites in this kernel, so a candidate set is narrowed to single digits before a cave is written, and \_panic\_id.py then answers one bit per flash \(format-string address, address range or caller LR\).

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- The probe tools are not in this repository, so the commands are recorded but not runnable by a reader without the image artifacts of the named run.
- No kernel logs are committed: everything is inferred from two-value observations \(screen band present/absent, phone rebooted/stopped\).
- The ml\_io\_map probe is built and audited but has no conclusion yet, and the reset-on-success readout has no control run, so it currently cannot distinguish a mapping failure from a panic-triggered reset.

### Next action {#diagnostics-next_action}

- Run the ml\_io\_map probe with a control address, then paint the panic's format-string address and caller LR as a bar code on the splash region; that turns one flash into 32 bits of readout instead of one.

### Evidence {#diagnostics-evidence}

- `source`: [The bring-up log records the observation channels this board allows \(entry-probe bands, reset caves, surface writes, the fastboot fallback\), the full bisection table from MMU enable to \_InitIOKit, how the panic was identified as a panic, why the kernel cannot print, and the symbol and cave addresses of the current build.](https://github.com/wangjiaxue001/UniXNU-cmi/blob/504c4c04cb16d90f3c521fed34dae3e8b6b542b1/BRINGUP.md)
- `device`: [The image resets only if \_PE\_init\_iokit returns; the phone stayed stopped, so it does not return. A control flash with the same cave and no call site reboots, which proves the cave and the flashing path work, and a cave on \_panic reboots, which proves the kernel panicked rather than deadlocked.](https://github.com/wangjiaxue001/UniXNU-cmi/actions/runs/46000747605)
  Command: <code>python tools\_local_probe.py --run 46000747605 --symbol _PE_init_iokit --after-call --out dist\boot-after-iokit.img; fastboot flash boot dist\boot-after-iokit.img</code>. Revision: `e4aecc88898d4e81ef4231850663f7bb405001f0`.
- `device`: [The probe resets when the caller LR of the panic falls inside IODeviceTreeAlloc; the phone stayed stopped, so the panic is raised by one of that function's callees rather than by the function itself, which narrows the search to the device-tree side of gRootNub-&gt;init\(dtTop\).](https://github.com/wangjiaxue001/UniXNU-cmi/actions/runs/46000747605)
  Command: <code>python tools\_panic_id.py --run 46000747605 --lr-symbol __Z17IODeviceTreeAllocPv --out dist\boot-lr-dtalloc.img; fastboot flash boot dist\boot-lr-dtalloc.img</code>. Revision: `e4aecc88898d4e81ef4231850663f7bb405001f0`.

</div>
