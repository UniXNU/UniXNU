# Redmi Turbo 4 Pro \(CPAht\)

[CPAht/Unixnu-onyx-ios27](https://github.com/CPAht/Unixnu-onyx-ios27)

<div v-pre>

Evidence-first Redmi Turbo 4 Pro \(onyx\) reconstruction retargeted to iOS 16.5.1 \(XNU 8796\); no device boot is claimed.

源记录: [porting.toml](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/porting.toml), `6ecead31ae6ce3130ac04f0eb8124edf1b62b97d`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `planned` |
| [固件与启动](#firmware) | `planned` |
| [CPU 与中断](#cpu) | `planned` |
| [内存与 DMA](#memory) | `planned` |
| [存储与根卷](#storage) | `planned` |
| [显示](#display) | `planned` |
| [输入](#input) | `planned` |
| [GPU](#gpu) | `planned` |
| [网络](#network) | `planned` |
| [音频](#audio) | `planned` |
| [电源](#power) | `planned` |
| [镜像组装](#packaging) | `planned` |
| [诊断](#diagnostics) | `planned` |
| [ios16-profile](#ios16-profile) | `planned` |
| [offline-selfcheck](#offline-selfcheck) | `implemented` |
| [device-facts](#device-facts) | `implemented` |
| [rebase-8796](#rebase-8796) | `host-verified` |
| [prelink-8796](#prelink-8796) | `host-verified` |

## 配置 {#configuration}

`planned`

组件: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### 硬件与依赖 {#configuration-inputs}

- onyx SM8735 source graph, an existing upstream OS profile and real board hardware evidence; see docs/ONYX-REBUILD.md.

### 配置 {#configuration-configuration}

- Use ipados-17.7.11-21H461 and onyx\_defconfig with tracked local soc/; keep board.example=true until runtime DRAM and the full build source graph are qualified. The payload's tools=true is only to expose Tools after an interactive UniXNU menu is working; it does not make the menu or QR exporter available before then.

### 操作步骤 {#configuration-procedure}

- Run python3 scripts/check-inputs.py --unixnu ../unixnu, then the independent upstream porting-record check; the former is expected to fail closed.

### 开发经验 {#configuration-findings}

- The official package --check is intentionally blocked while board.example=true; the fail-closed input gate also reports missing inputs.toml provenance and unresolved static DRAM. The provisional DTS compiles to a 2.1 KiB host DTB only; this is not a boot image or runtime memory evidence.
- The repository carries the two workflows the device specification requires: porting-record.yml runs the shared record check on every push and pull request, and package.yml builds the same two artifacts from a clean checkout with the seed taken from the UNIXNU\_UNIQUE\_CHIP\_ID secret. Pushing them needs a token with the workflow scope, which the default device token does not have. package.yml's tool gate was widened to the template's real set - xcodebuild, aea, compression\_tool and ipsw from the blacktop/tap formula join clang, make, ninja, cmake, dtc, fdtget, fdtput, mformat and mcopy - because the action uploads kernel.macho and dropping the kernel and IPSW tools only moves the failure past the forty-minute build; tests/test\_packaging\_workflow.py pins that list and the recursion into the shared workflow. The host tests no longer assume a checkout named ../unixnu beside this repository: tests/host\_fixtures.py resolves UNIXNU\_HOME first and then the sibling \[package\] unixnu path from board.toml, so test\_bootshim\_patch.py, test\_payload\_config.py, test\_sm8735\_bindings.py, test\_inspect\_memory.py and test\_assemble\_menu\_probe\_boot.py skip with a named reason in a bare clone instead of erroring, which is the state a clean CI checkout is in. test\_sm8735\_bindings.py also stops pinning a revision and probes the upstream source for the zero-DRAM guard, so it re-arms by itself when a checkout carries the check again. tests/test\_porting\_record.py now runs the shared record check the same way the workflow does - with --base origin/main - so a change that touches an owned path without updating that area's findings fails in the local suite instead of on the remote; it skips with a reason when no UniXNU checkout or no origin/main is available, and it keeps a checker-free assertion that every area has owned paths and every relative evidence file exists. That gap was real: an earlier commit touched an owned test path with only the firmware area updated, passed the structure-only check locally and failed the push. board.toml now lists that preflight under \[firmware\], so the official firmware step runs it: \`unixnu status --json\` still resolves the board \(21 modules, board.example deliberately true\), and the preflight passes on the checkout that produced FD 7ca3fe22 - 19 Mu-Silicium files at the series endpoint, the 8 required FDF modules, the DSC alignment and guard switch, and both compression settings at none. tests/test\_uefi\_patch\_series.py now reads 0014's source and fails if the hand-off connects in the wrong order, so a change that compiles and passes an FD acceptance but would only fail on the phone is caught by the suite this area already runs.
-  tests/test\_onyx\_dispatch\_probe.py joins the suite this area runs on every push: 23 host-side cases over a synthetic Mu-Silicium tree, covering the placement \(a marker must sit directly above the module it gates\), the anchor ordering, the refusal of a position inside an \!if build switch and of a window past the last module, the byte-identical revert, deterministic FILE\_GUIDs for the same plan, and the decode arithmetic - including the two 2026-11-29 readings \(44 s baseline, 68 s with one 25 s first-module stall\) that established there is no fixed watchdog. It moves no verdict and boots nothing.
-  tests/test\_onyx\_dispatch\_probe.py now also covers the gates mode: that each generated driver declares exactly its own dependency, that its BASE\_NAME matches its file name \(a mismatch the build rejects and the first draft had\), that the stalls are binary weights with no colliding subset total, that every one of the sixteen subsets decodes to itself, that a reading below the anchor is refused instead of being read as 'no gate ran', and that the anchor keeps the early dependency rather than inheriting a gate's, and the hold driver: that it waits for the framebuffer, links BaseLib for the dead loop, and that its string escape reaches the generated C file as an escape rather than as a raw newline - the defect that failed the first hold build.
- The repository is now prepared for other people: \`main\` carries branch protection through the GitHub API - a required pull request with one approving review, the \`porting-record / Porting record\` check as a required status context with strict \(up-to-date branch\) semantics, stale reviews dismissed, force pushes and deletions refused, conversation resolution required - while \`enforce\_admins\` stays false so the owner keeps the bypass an in-progress bring-up round needs. The settings are reproducible from CONTRIBUTING.md and are not part of the checkout. What the repository supplies is the written rule set: CONTRIBUTING.md \(workflow, the two non-negotiable rules of no device writes and hash-bound evidence, the owned-path rule and the reminder that tests/\*\* has three owners, plus a Chinese summary\), .github/CODEOWNERS for the paths that decide what the firmware is, and a pull-request template that asks which areas moved and what the artefacts do not prove. Licensing is explicit because a port of this kind consists of files it authors next to things it cannot relicense: LICENSE is BSD-2-Clause-Patent, copied from the UniXNU tree so the two agree, and NOTICE states that vendor firmware, Apple sources, the Mu-Silicium/EDK II checkouts and the per-device platform seed are not covered, and that a packed image carries the obligations of everything inside it. None of this changes a firmware claim; it changes who may write to main and what a contributor is told before they try.
- Forking stays enabled and is the documented path, while the upstream body is read-only for everyone but the owner. Two further guards were added after the protection: the repository now requires maintainer approval for every fork pull-request workflow run \(\`all\_external\_contributors\`\), so a drive-by pull request cannot start CI in this repository by itself, and \`package.yml\` carries \`if: github.actor == github.repository\_owner\` because it is the only workflow that reads UNIXNU\_UNIQUE\_CHIP\_ID and the seed is device-unique - a collaborator builds images in their own fork with their own secret instead. Notable limits, stated rather than implied: \`enforce\_admins\` stays false so the owner can still land a bring-up commit directly, workflow actions are still pinned by tag rather than by commit SHA, and the reusable porting-record workflow is consumed from UniXNU/UniXNU@main, which is upstream code this repository does not own. A fork is only useful if its work can be merged here, so scripts/check-fork-handoff.py turns that into a command a collaborator's agent can run before offering a branch: it refuses a branch that does not extend the base ref, a dirty worktree, a rewritten patch in patches/uefi/ \(the series is append-only\), a new patch that fills a gap in the numbering instead of taking the next free number, a bring-up record with no SHA-256 in it, and a red host suite; it runs the shared record check against the same base and reports a missing UNIXNU\_HOME as a skip rather than a pass. It also prints the handoff block the pull request asks for - base, areas touched, new patches, records with hashes, and what was not checked - so the reviewer reads one artefact instead of reconstructing it. AGENTS.md now carries the same five rules as an explicit agent protocol, because a collaborator's agent reads that file first and not a pull-request template. tests/test\_fork\_handoff.py \(11 tests\) builds throwaway repositories for each of those shapes; it classifies what it is given and says nothing about a real fork or about hardware.
- Two collaboration facts were wrong on the first pass and are corrected here. The LICENSE was UniXNU's file copied verbatim plus an invented second copyright holder \('the onyx port contributors'\), which names people who never agreed to hold anything, and it carried an SPDX line inside the license body: GitHub and every scanner reported the repository as 'Other / NOASSERTION', exactly as they do for the upstream tree. It is now the canonical BSD-2-Clause-Patent body with the repository owner as the only holder and no SPDX line in the text; the identifier lives in NOTICE and the READMEs, and GitHub now classifies the repository as BSD-2-Clause-Patent \(checked through the license API after the push, not assumed\). CONTRIBUTING.md also claimed CI runs the same two checks a contributor runs locally, which is false: the porting-record workflow runs the record check only, and the host suite is never run by CI, so a red suite is something review finds. The file now says that, and it states the inbound licensing clause a contribution needs - what you send is offered under the repository license - which the first version omitted entirely.
- tests/test\_uefi\_patch\_series.py now names 0015 in SERIES and TARGETS, so the reviewed series is ten patches and the Mu-Silicium tree it targets is checked the same way as the other nine; BdsFallbackTests reads 0015 source for the contract that a rebuild cannot catch \(early placement, no stall, stand down on BdsArch, no UefiBootManagerLib dependency, bounded and logged timeout, no duplicated DSC wiring\).
- tests/test\_uefi\_patch\_series.py now names 0016 in SERIES and TARGETS, so the reviewed series is eleven patches over the Mu-Silicium tree; PreBootTests pins the placement rule that replaces a dependency expression - the module is late because of where the FDF and DXE.inc put it, not because of what it waits for.
- tests/test\_uefi\_patch\_series.py names 0017 in SERIES and TARGETS, so the reviewed series is twelve patches; the placement assertion moved from 0016 to 0017 because the position, not the dependency expression, is what makes the module late.
- tests/test\_uefi\_patch\_series.py names 0018 in SERIES and TARGETS, so the reviewed series is thirteen patches over Mu-Silicium; the check-firmware-inputs.py required-module list is now satisfied by the FDF chain rather than by onyx.fdf alone, which is what allows a platform module to be ordered inside Include/DXE.inc.
- Corrected on 2026-11-29: there is no \`unixnu package --check\`; the flag is \`unixnu package --dry-run\`, and the earlier findings that named --check were wrong about the tool. board.example was true while the platform inputs were being filled in, but the upstream guard refuses every build path while it is true \(scripts/unixnu/config.py refuse\_example\) and scripts/check-inputs.py reports board.example as an error, so board.toml now says example = false with the reason written next to the field. With the field false, \`python3 scripts/check-inputs.py --unixnu &lt;checkout&gt;\` reports every item OK except the informational PENDING on dts.memory, and \`unixnu package --dry-run\` proceeds past the example guard instead of refusing the repository. tests/test\_bootshim\_patch.py now asserts the field is false rather than true, because the repository is the device port and not the template.
- tests/test\_handoff\_contract.py joins the suite: it compares the Mu-Silicium SEC GUID literal with the one the UniXNU ramdisk driver consumes, asserts that SEC publishes the HOB only for a validated hand-off, and asserts the property names the driver parses. It resolves the checkouts through ONYX\_UEFI and UNIXNU\_HOME and skips with a named reason when they are absent, so a bare clone keeps a green run.
- tests/test\_handoff\_contract.py gains DebugChannelTests: the debug channel has two halves and the suite now requires them to be switched together. If DebugLib is BaseDebugLibAdvancedLogger the hardware port must be AdvancedLoggerHdwPortLib and not the Null one, and if the port is real DebugLib must be the Advanced Logger - so the half-done configuration \(a log nobody can see, or a buffer nobody fills\) fails here instead of on the phone. The test skips with a named reason when no Mu-Silicium checkout is present, which keeps a bare clone green.
- tests/test\_check\_artefacts.py joins the suite with 5 cases over throwaway device and artefact directories: a hash backed by a file, a hash backed by nothing \(reported, and fatal under --strict\), hashes found anywhere in the document rather than only under an artefacts key, an absent docs/bringup directory, and an unparsable record.
- tests/test\_uefi\_patch\_series.py names 0019 in SERIES and TARGETS, so the reviewed series is fourteen patches over Mu-Silicium; the placement rule now has three constraints in order - after the GOP producer, after the payload ramdisk, after the keypad - and each is pinned by the patch that established it.
- tests/test\_doc\_consistency.py joins the suite: it compares docs/firmware-acceptance.json with the newest bring-up record so a stale acceptance manifest fails locally instead of being quoted in a later round, asserts the nine required modules appear exactly once in the manifest, and refuses a manifest that claims hardware\_tested.
- tests/test\_uefi\_patch\_series.py names 0020 in SERIES and TARGETS, so the reviewed series is sixteen patches over Mu-Silicium, and ColourReportTests \(5 cases\) pins 0021: it paints through the graphics protocol, every outcome has its own colour and is painted exactly once, a load refusal is tagged EFI\_LOAD\_ERROR so it cannot be painted as a start refusal, the hand-off call is captured once and not duplicated, and the report changes neither when nor what is started, and the series lists 17 patches; the hunk helper in LoadRetryTests keeps the diff markers so an assertion can be about which side of the diff a line is on. tests/test\_device\_ladder.py now also covers the measured control the boot verdict was missing: that \`control\` issues only the argumentless restart and never a download, that it can never report a pass, that a control that never reaches Android warns instead of scoring, and that the away time is taken from the polled samples with its resolution recorded rather than from the clock. The stub fastboot makes Android appear on its own call counter, so the timing assertions are about the harness arithmetic and not about how fast the host is, and the refusal set now includes \`fastboot reboot bootloader\`, because the new verb must not be able to name a target. As before, a green run of this suite says the harness classifies what it is given; it boots nothing. tests/test\_onyx\_dispatch\_probe.py gains HoldAfterTests \(7 cases\): the hold lands directly below the named module rather than above it, its dependency becomes TRUE so the reading is about that module and not about a gate, the manifest names the placement the reading has to be interpreted against, an unknown module is refused before anything is edited and leaves no probe state behind, and the default placement still waits for the framebuffer; two more cases pin the GOP fill and the paint-less variant, which has to be compiled out rather than skipped at run time. tests/test\_onyx\_dispatch\_probe.py is 51 cases, and BaselineChannelTests \(4 of them\) exists because the probe now accepts an explicit --baseline-seconds: the away-from-fastboot channel and the command-to-Android channel do not share a zero, and the suite asserts that reading one against the baseline of the other channel lands on a plausible wrong step rather than failing loudly, which is the reason the channel has to be named instead of inferred.
- tests/test\_uefi\_patch\_series.py names 0024 in SERIES and TARGETS, so the reviewed series is nineteen patches over Mu-Silicium, and LoadImageColourTests \(5 cases\) reads the whole hunk with its diff markers: each paint must precede its own LoadImage call with policy first, cyan only follows a successful load on either path, a refused direct load returns EFI\_LOAD\_ERROR before any cyan, every outcome colour appears once per path, and the image buffer ends with exactly one FreePool per path - the count 3 in the hunk is what a double free or a leak would move.
- tests/test\_uefi\_patch\_series.py names 0025 in SERIES and TARGETS, so the reviewed series is twenty patches over Mu-Silicium, and EntryScanStepTests \(5 cases\) pins: the white entry paint precedes the connects, the navy connected paint follows both connects and precedes the scan, exactly one 3 s stall sits after the ReadFile probe it counts, no other waiting call \(CpuDeadLoop, SetTimer, MicroSecondDelay\) enters the driver, and each new colour is painted exactly once.
- tests/test\_uefi\_patch\_series.py names 0026 in SERIES and TARGETS, so the reviewed series is twenty-one patches over Mu-Silicium, and PaintFailureCodeTests \(5 cases\) pins: each paint failure owns its own timeline code \(4 s locate refusal, 5 s mode refusal, 7 s Blt refusal\) in that order, a landed paint costs nothing, the 20 s outcome window sits after the outcome paint and is the last stall before the module returns, the flat 3 s scan stall is replaced by the cumulative 3+Index form rather than duplicated.
- tests/test\_uefi\_patch\_series.py names 0027 in SERIES and TARGETS, so the reviewed series is twenty-two patches over Mu-Silicium, and OutcomeCodeTests \(4 cases\) pins: each outcome paint is followed by its own coded stall \(20/26/32/38 s\), the coded stalls are the only stalls 0027 adds to the driver, the unable-to-boot hook stalls 30 s after its own DEBUG line, and that DEBUG line stays in the hunk.
- tests/test\_uefi\_patch\_series.py names 0028 in SERIES and TARGETS, so the reviewed series is twenty-three patches over Mu-Silicium, and BlinkProbeTests \(4 cases\) pins: the helper writes through GetFrameBufferMemory-style direct access with no Blt inside it, the four outcome codes each select their own blink length, the blink alternates two greys once per second over the whole window, and the INF gains MemoryMapHelperLib.
- tests/test\_uefi\_patch\_series.py names 0029 in SERIES and TARGETS, so the reviewed series is twenty-four patches over Mu-Silicium, and TwoRegionBlinkTests \(3 cases\) pins: the helper targets a named region rather than a fixed one with BlinkOnce replaced, Display\_Reserved and Display\_Demura alternate every three seconds with the mod-6 guard ahead of them, and the header keeps the promise that the outcome window length still encodes the outcome as 0027 defined.
- tests/test\_uefi\_patch\_series.py names 0030 in SERIES and TARGETS, so the reviewed series is twenty-five patches over Mu-Silicium, and DisplayScoutTests \(3 cases\) pins: the scout is a new read-only module \(MmioRead32 present, MmioWrite32 absent, \[Depex\] TRUE in the INF\), the MDSS mapping declares the SM8 family base 0x0AE00000/0x134000, and the scout INF sits in Include/DXE.inc before GraphicsConsoleDxe.
- tests/test\_uefi\_patch\_series.py DisplayScoutTests keeps pinning the read-only scout and its position before GraphicsConsoleDxe; the MDSS base assertion \(0x0AE00000\) will be corrected by the patch that carries the device-tree-derived value. Correction \(2026-12-06\): 0031 corrected that assertion the other way - the DT confirms 0x0AE00000 was right, so GdscGateTests instead pins the 0031 contract \(the DISP\_CC GDSCR reads precede any MDSS read, the POWER\_ON gate, the stock-DT SSPP offsets, the two stall lengths, the DISP\_CC/MDSS memory-map pair\) and the series is twenty-six patches. 0032 then adds GdscUnCollapseTests \(6 cases\): the un-collapse write sits after the OFF gate and before any MDSS read, the poll is bounded \(40 x 50 us, no dead loop\), the rail-held branch stalls 8 s and returns before the MDSS read, the only display write is the single MmioAnd32 bit clear, and the dump/stall shape survives - with the file-tail order assertions reading the live Mu-Silicium tree \(ONYX\_UEFI\) because the unchanged tail sits outside the 0032 patch hunks, and the series is twenty-seven patches.

### 完成条件 {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.

### 当前范围 {#configuration-limits}

- The local SoC source is minimal, not a complete platform; runtime memory, full source fetch and firmware qualification remain missing.

### 下一步 {#configuration-next_action}

- Review source availability and runtime DRAM evidence, then verify UEFI handoff and complete kernel build inputs without disabling the board gate.

### 证据 {#configuration-evidence}

- `source`: [Records pinned vendor source and the missing local SoC inputs.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/docs/ONYX-REBUILD.md)

## 固件与启动 {#firmware}

`planned`

### 硬件与依赖 {#firmware-inputs}

- Select the UEFI implementation, required boot services, framebuffer/input paths, and logger source for onyx; retain the source revision and artifact hash for each build.

### 配置 {#firmware-configuration}

- Keep board.example=true and the unresolved firmware-DTB selection. Keep kernel\_compression=none aligned with the Mu device config. tools=true enables only the menu-stage Tools entry and must not be used as a pre-menu log claim.

### 操作步骤 {#firmware-procedure}

- Run the offline source patch checks and scripts/accept-firmware.py against an actual 3 MiB FD; inspect BDS dispatch and framebuffer/input logs. Only proceed to device tests when an earlier log channel, recovery method and image hash are documented.

### 开发经验 {#firmware-findings}

- Firmware now executes on the device: BootShim relocates the volume, SEC runs, DXE dispatches, and DEBUG text is legible on the panel. The newest device observation is a grey frame plus a reset consistent with PlatformBootManagerUnableToBoot, so BDS ran and started no application; the cause is not localized because no log channel exists before the menu reaches its Tools entry, so the on-device QR exporter still cannot diagnose a pre-menu hang. BDS has never been observed starting UniXNU.efi, and no menu, payload discovery or QR log has ever been reached. See docs/TAKEOVER-UEFI.md, docs/DEVICE-DIAGNOSTIC-FAILURE.md and docs/QR-ADVANCED-LOGGER-INTEGRATION.md.
- The last FD inspected \(Build/onyxPkg/DEBUG\_CLANGPDB/FV/SILICIUM\_UEFI.fd, 3,145,728 bytes, SHA-256 be68806743b96a57ccf73a28cc75ad6565243ed0ec616d5d976f55e12f19531f\) carries none of the ONYX: guard markers because onyx.dsc had lost -DONYX\_FDT\_HANDOFF=1, so Sec.inf compiled the FDT/initrd guard out; scripts/accept-firmware.py rejected that volume for exactly that reason. The switch is restored in the live DSC and in patch 0009, and a rebuilt FD must pass the acceptance check before any device test. Two consecutive builds of identical sources differ in exactly eight bytes, the CodeView RSDS record of PcdDxe; SEC's \_\_TIME\_\_/\_\_DATE\_\_ banner was the initial suspect but is not the cause, and /Brepro on every link line did not remove the variation, so the firmware is not bit-reproducible and each tested image must be bound by its own SHA-256.
- BootShim now writes the shim-plus-FD image size, keeps the bootloader x0 instead of an appended DTB, fails closed before any store when source and destination overlap, and publishes relocated instructions with a dc cvac/dsb/ic iallu/isb sequence. SEC validates the incoming FDT with a full libfdt tree check and requires the FDT and initrd to sit inside a reserved board-input region before publishing the handoff HOB; a missing initrd is an explicit error, never a silent downgrade. All of this is host-tested only.
- A live capture on 2026-11-28 recorded linux,initrd-start=0xb5921000 and initrd-end=0xb7ffeb18, whose end is not sector aligned; the first validator rejected that genuine handoff, so the range is now rounded up to the next sector with the padded end \(0xb8000000\) still inside the Kernel reservation. No firmware reservation \(UEFI\_FD, stack, SEC/DXE heaps\) overlaps the payload.
- Cross-checking the validator against the descriptors in MemoryMapLib.c exposed a real defect: XBL\_DT, where the bootloader places the device tree, is a memory-reserved descriptor rather than system memory, so requiring EFI\_RESOURCE\_SYSTEM\_MEMORY excluded the one region that must be accepted. The reservation is now the discriminating test and the name allowlist keeps display, modem PIL and AOP carve-outs out. With the live map the validator accepts a tree in XBL\_DT, rounds the captured initrd end from 0xb7ffeb18 to 0xb7ffec00 inside the Kernel reservation, and rejects trees in the firmware footprint, the initrd without that reservation, and a payload running past 0xb8000000.
- The ro.boot.flash.locked=1 and verifiedbootstate=green values in that capture are disguised, not authoritative: fastboot reports unlocked: yes \(product onyx, current-slot a\), so the bootloader is unlocked and the lock state was never the blocker. Images did execute on the device afterwards, with BootShim relocating the volume, SEC running and DXE output reaching the panel, so the earlier reading that a locked bootloader refused the unsigned image is corrected here. See docs/TAKEOVER-UEFI.md.
- Device attempts 2026-11-28: a spin-probe shim with a valid ARM64 header that branches to itself forever was acknowledged with Booting OKAY, and the device still returned to fastboot within about a second, reproducibly after a clean reboot-bootloader. An unconditional self-branch cannot return, so the acknowledgement covers the download and not execution. The same file also produced Load Error depending on the state a previous failed attempt left behind, so one OKAY proves nothing; each result must name the image hash and whether the bootloader was freshly re-initialised. Screen state is not a signal here, since a stock boot also shows no logo until its second stage.
- Root cause of the silent boot failure found 2026-11-28: the onyx ABL adds the arm64 header text\_offset to the jump address. Stock boot\_a carries 0 there; every UniXNU image carried the firmware base 0xa7100000, so the CPU was sent past the end of RAM and the board fell back to fastboot. Signing is not the obstacle, since a stock image with one byte flipped still booted Android and showed the 18d1:d00d to disconnected to 18d1:4e11 pattern, while our images never produced the disconnect. Patching only text\_offset to zero made a self-branching shim hang the device for the rest of the observation, so the shim was executing. make-menu-image.py now zeroes that field after the packer verifies its output and records the change. Any onyx image from the stock packer without this adjustment reports Booting OKAY and does nothing.
- Two output paths behave differently on this board: Print through ConOut and GraphicsConsole renders nothing, while DEBUG output does appear because the platform SerialPortLib draws into the framebuffer. Every earlier diagnostic that used Print therefore ran and stayed invisible, and the BDS failure message travels the same path, so a grey panel cannot be read as a specific failure. The bring-up report now uses DEBUG at ERROR level, which the platform debug level cannot filter.
- The platform debug level stays at its default: restricting it to errors made the framebuffer draw nothing at all, not even the bring-up report. Patch 0009 carries the DSC and FDF wiring for that driver and 0011 the driver itself; both must stay in step with the record.
- The bring-up report driver now depends on gEfiGraphicsOutputProtocolGuid instead of dispatching with TRUE: placed early it ran before the graphics and firmware-volume plumbing it reads, which is why its report never appeared.
- A grey panel cannot distinguish a driver that never ran from one that ran with a broken display path, so the report driver now powers the board off after printing. Staying dark instead of returning to Android is a display-independent proof that the driver executed.
- BDS never started UniXNU on the one observed boot, so the application now has a second way in: patch 0012 keeps Boot\#\#\#\#/BootOrder as the primary path and arms a direct start only when the application's firmware volume has no device path or gRT-&gt;SetVariable fails for Boot\#\#\#\#/BootOrder. The armed case loads the application's PE32 section once with LoadImage\(TRUE, gImageHandle, NULL, ...\) plus StartImage on ReadyToBoot, stands down when BootOrder turns out to list the option, and prints every decision as DEBUG\_ERROR under the prefix 'ONYX-BOOT: '. Tests/OnyxBootPath covers the armed, stand-down and run-once paths on the host \(9 tests, carried by patch 0013\) and the built FD contains the 20 'ONYX-BOOT: ' markers inside the LZMA-compressed inner volume. It changes where the application is started from, not whether the image is trusted, and it has never run on hardware.
- The reviewed series was proved to reconstruct both trees from their pins: 0001, 0007, 0008, 0009, 0010, 0011, 0012, 0013 and 0014 applied with plain git apply \(no fuzz, no conflict\) onto throwaway worktrees of Mu-Silicium 1d0f1e41 and of the UniXNU checkout fdf81ea leave all 19 changed Mu files and both changed UniXNU files byte-identical with a zero-entry recursive source diff \(re-run 2026-11-29 02:15 against the trees that produced FD 7ca3fe22: the same 21 files come out byte-identical, so the repository alone is sufficient to reach the tested source state\)., and the reconstructed tree passes Tests/OnyxHandoff \(17\), Tests/test\_bootshim.py \(4\) and Tests/OnyxBootPath \(9\). git apply cannot write through the UniXNUPkg symlink, so 0012 must be applied inside the UniXNU checkout with --directory=package; 0012's header records that and tests/test\_uefi\_patch\_series.py \(17 tests\) pins both mounts, the two-tree requirement, and the order inside the hand-off: block devices then console input then StartApplication, no ConnectAll, ConIn connected because SiliciumPkg.dsc.inc leaves it lazy, and one filesystem/input count each for the panel log to be read against. That order is the contract BDS does not enforce and a rebuild cannot catch.
- The current FD \(3,145,728 bytes, SHA-256 8b2d6b9ce58ea6f1c511774a22c4ebec6ca5fdcdf9612e492687fa6aa239d5b8\) passes scripts/accept-firmware.py with all nine required modules resolved from the inner volume and carries both guard families: 18 'ONYX: ' strings in the outer volume, 9 inside the decompressed inner volume, and the 20 fallback markers above. The menu image bound to it, out/onyx-menu-boot.img \(20,779,008 bytes, SHA-256 9809edcb0f9ce5df47e827666cfbda44342e40a287fe9a77e2f81bf83e5a1147\), carries that exact volume at shim offset 256, with header text\_offset 0 and image\_size 0x300100 equal to shim plus 3 MiB. Two later builds of the same sources, the second an incremental relink, produced FD 7ca3fe22bea67afb9d0cebe15b616dc110fb8810938470a67dbe8c827c824fb1 and image out/onyx-menu-boot.img 83e75046304d6983a6e211e445737e1917d24c35f06e48f7be7e84deb6b492df, shelved as out/onyx-menu-boot-83e75046.img. That FD accepts identically - nine required modules, 14 of 14 SEC guard markers, the same 110 inner FFS files, 29 'ONYX-BOOT: ' markers of which nine are the new 'ONYX-BOOT: ac: ' family, and one '\[Bds\] Unable to boot\!' - and differs from 8b2d6b9c only in the eight PcdDxe CodeView bytes this record already blames for the variation. The image kernel field re-hashes to 7ca3fe22 at shim offset 256, so the accepted volume is the one in the file, and each device attempt must name which of the three packs it used instead of 'the current image'.
- The evidence channel is a command, not a habit: scripts/device-ladder.py refuses an image whose SHA-256 differs from --confirm-sha256 and one whose ARM64 text\_offset is not zero, can cold-restart the bootloader first, derives its verdict from the polled presence sequence rather than the transfer acknowledgement, and has no flash/erase/write/partition path at all. Its attach subcommand binds panel photographs to a record that boot wrote - one label per frame, PNG/JPEG/GIF/WebP only, every file hashed, and the image the record was made against re-hashed to match, image\_gone or MISMATCH - without ever rewriting the verdict or the hash the attempt was bound to, so the stages the host cannot see \(menu, keys, payload volume\) enter that attempt's own record instead of a separate note. tests/test\_device\_ladder.py drives stub fastboot/adb binaries through 50 cases covering the refusal set, the state machine and the attach guarantees; that suite is mocked host-side evidence and moves no verdict. The same build is now gated at its input: board.toml names scripts/check-firmware-inputs.py as the \[firmware\] preflight, so the official firmware step refuses a Mu-Silicium checkout that is not at the endpoint of patches/uefi/ \(per-file blob comparison, missing file reported as missing\), an onyx.toml whose uefi\_fd base/size, compression, header\_version or requires\_kernel\_header drifted, a board.toml compression setting that disagrees with the firmware's, and an onyx.dsc/onyx.fdf that lost the PE alignment, the FdtLib mapping, the -DONYX\_FDT\_HANDOFF=1 switch or one of the eight required modules. It passes on the checkout that produced FD 7ca3fe22 and skips - with a message, so package --check still runs - when no checkout is named.
- The hand-off was also missing the device connection it depends on. BdsEntry reaches PlatformBootManagerAfterConsole\(\) after the driver load options and EfiBootManagerConnectAllDefaultConsoles\(\) but before any ConnectAll, which happens only inside EfiBootManagerBoot\(\); UniXNULib/Config.c finds its configuration by LocateHandleBuffer\(ByProtocol, gEfiSimpleFileSystemProtocolGuid\) and UniXNURamDiskDxe publishes only BlockIo and DevicePath, so with nothing connected the payload volume is not a filesystem yet and the menu would have started without its own configuration. 0014 now connects block devices before the hand-off, logs each connect result and the filesystem count afterwards, and leaves USB, network and display controllers to the path BDS takes next. Rebuilt and accepted as FD 13fb233b with 12 ONYX-BOOT ac markers, packed as image a4c34dd2 whose kernel field re-hashes to that FD, and the series still replays byte-identically; none of it has run on hardware. The next layer of the same gap: SiliciumPkg.dsc.inc sets PcdConInConnectOnDemand, so BdsEntry connects only ConOut and ErrOut before this hook and the ConIn devices that PlatformBootManagerBeforeConsole registered \(keypad and USB keyboard\) stay unconnected until the lazy path fires on a key wait - a menu started there would draw and ignore every key. The hook now calls EfiBootManagerConnectConsoleVariable\(ConIn\) and logs the SimpleTextIn handle count. Rebuilt and accepted as FD fdc70a6b \(9 modules, 14 of 14 guard markers, 13 ONYX-BOOT ac markers including both counts\), packed as image 9a77313f whose kernel field re-hashes to it at shim offset 256 with text\_offset zero; the nine-patch replay is still byte-identical and nothing has run on hardware. Device evidence 2026-11-29 08:00-08:40: the panel log of the accepted image ends on GraphicsConsoleDxe with \~13 s timestamps and the board returns to Android 44 s after the command. Timing experiments overturned the earlier fixed-deadline reading: a probe listed after DXE.inc never runs, while the same probe as the volume's first module with a 25 s stall moves the total to 68 s, so the stop is self-inflicted rather than a watchdog. A marker driver walked through the dispatch list executed at position 44 \(ULogDxe\) and not at 56 \(ConPlatformDxe\), 60 \(SdccDxe\) or 65 \(PrintDxe\), and removing GraphicsConsoleDxe changed nothing, so the stop is inside VcsDxe..PrintDxe - a window that starts at BdsDxe, which means the hand-off library has not run yet. Final probe-free pack: FD 68480dad, image f0c44a18.
-  The dispatch stop is now measured in one boot instead of one boot per module. scripts/onyx-dispatch-probe.py places a marker in front of every module of a window in Include/DXE.inc, each printing \`ONYX-PROBE: marker NN, stall 5000 ms before &lt;module&gt;\` on the panel and then stalling five seconds, plus an anchor at the volume's second module that is known to run; Stall\(\) is monotonic, so the end-to-end USB time grows one step per marker that ran and the count of steps is the module the dispatch stopped in. decode turns one stopwatch reading into that module, returns the residual against the expected total, refuses a reading below the 44 s baseline and flags a reading between two steps rather than rounding to the nearest module. revert restores Include/DXE.inc and onyx.dsc byte for byte - the second is already modified by the series, so git checkout is not enough - and check-firmware-inputs.py refuses the probe tree while the markers are in place, which is how it is told apart from the reviewed one. Built and bound, not run: FD d8147cf0 \(3,145,728 bytes, 122 inner FFS, all twelve ONYX-PROBE markers inside the decompressed volume beside the 13 unchanged ONYX-BOOT ac markers and the single \[Bds\] Unable to boot\!\) and image out/onyx-diag-window.img 5abb1591 \(20,779,008 bytes, text\_offset 0, kernel field re-hashing to that FD at shim offset 256\). docs/bringup/dispatch-window-20261129.json pre-registers the twelve predicted USB-away times, 49 s to 104 s, one per number of markers that ran; they were written before the boot, so a reading that lands between two steps falsifies the method instead of being rounded to the nearest module. Reading the built volume afterwards corrected the window reading itself in two ways. The previous owner's panel log ends on ConSplitterDxe, PrintDxe and SimpleTextInOutSerial - the 66th, 65th and 64th module - while the markers reported as not having run sat at the 56th, 60th and 65th, and a TRUE-dependency marker placed above PrintDxe must have executed if PrintDxe was loaded, so those placements either did not take effect or their readings were about a different module. And BdsDxe is a deferred module: the DXE\_DEPEX section of its FFS in the accepted volume decodes to exactly gEfiPcdProtocolGuid AND the three HII protocols AND gEdkiiVariablePolicyProtocolGuid, with the twelve arch protocols that GenDepex prints in the generated INF dropped from the binary, so dispatch walks past it and dispatches it later - or never. 'the dispatch stopped at BdsDxe' is therefore not an available reading; the available ones are 'BdsDxe never dispatched' and 'BdsDxe dispatched and BDS hung', which the TRUE-dependency marker bisect cannot separate. The separating test is one boot with an anchor, a marker gated on gEfiBdsArchProtocolGuid \(installed by BdsDxe itself\) and one marker per producer of the three dependencies: whichever gated marker stays silent names the missing protocol.
-  The next probe is built on the correction rather than on the bisect. scripts/onyx-dispatch-probe.py now also has a gates mode: four drivers whose dependency IS the protocol of interest \(gEfiPcdProtocolGuid, gEfiHiiDatabaseProtocolGuid, gEdkiiVariablePolicyProtocolGuid and gEfiBdsArchProtocolGuid\), so each runs exactly when that protocol is published wherever it sits in the volume, plus the same early anchor. The stalls are binary weights - 4, 8, 16 and 32 s - so one stopwatch reading identifies the whole set of gates that ran and the decode assumes no dispatch order at all; the BdsArch gate is the one that answers whether BdsEntry started, since BdsDxe installs that protocol itself, and if it stays silent while other gates talk, the missing publisher is named. Built and bound, not run: FD 773d7e25 \(3,145,728 bytes, 115 inner FFS, 5 ONYX-PROBE markers, accepted by accept-firmware.py\) and image out/onyx-diag-gates.img 5e0367e5 \(20,779,008 bytes, kernel field re-hashing to that FD at shim offset 256\). The dependencies were verified where they matter - decoded back out of each FFS's DXE\_DEPEX section inside the compressed inner volume - and that check turned up the build's implicit gEfiPcdProtocolGuid dependency that is ANDed into every module using dynamic PCDs, plus confirmation that the arch-protocol clause printed in a generated INF is dropped from the binary. docs/bringup/dispatch-gates-20261129.json pre-registers all sixteen readings and the verdict each implies.
- The panel-hold driver is the answer to the reader's complaint rather than to a hypothesis: the grey frame is the panel state after the reset, so \`hold\` places one driver gated on gEfiGraphicsOutputProtocolGuid that prints ONYX-HOLD and spins, and the dispatch log stays on the screen until the power key is held. Its dependency deliberately is the framebuffer, because a hold that fires earlier freezes a dark screen. Built and bound, not run: FD 904531a9 \(111 inner FFS, one ONYX-HOLD string, depex decoded from the volume as gEfiGraphicsOutputProtocolGuid AND the implicit gEfiPcdProtocolGuid\) and image out/onyx-diag-holdpanel.img 50c98a1b. The first build of it failed on an unterminated C string - the template escape had been consumed by the generator's own quoting - which is why a test now asserts that the escape reaches the generated file.
- Patch 0015 adds Platforms/Xiaomi/onyxPkg/Drivers/OnyxBdsFallbackDxe, a driver whose own \[Depex\] is TRUE and whose binary section decodes to PUSH\(gEfiPcdProtocolGuid\) END, because BdsDxe binary depex is five protocols and dispatch defers a module whose dependency is unmet - so BDS never dispatched and BDS dispatched and hung looked identical from the panel. Its entry point only registers two notifications and returns: gEfiBdsArchProtocolGuid makes it stand down and touch nothing when BDS starts, gEfiTimerArchProtocolGuid arms a 2 s periodic timer whose fifteenth tick hands off itself \(connect block devices, connect gST-&gt;ConsoleInHandle and the SimpleTextIn handles by hand, find the volume carrying PcdUniXNUApplicationFile, LoadImage then StartImage\), logging every step under ONYX-FALLBACK: . UefiBootManagerLib is deliberately not linked: EDK II merges every linked library depex into the module own \(Mu\_Basecore AutoGen/ModuleAutoGen.py \_GetDepexExpresionString\), so EfiBootManagerConnectConsoleVariable would have gated the fallback on the three HII protocols it exists to survive - the first build proved that by carrying them in its DXE\_DEPEX. FD 91dc3849 \(3,145,728 bytes\) passes scripts/accept-firmware.py with all nine required modules; its decompressed inner volume carries 111 FFS files and 19 ONYX-FALLBACK markers, and the driver FFS is byte-identical across two builds \(32,862 bytes, SHA-256 ba6ab5cb\) while the FD still varies in the eight PcdDxe CodeView bytes this record already blames. The first cut of 0015 was generated against a stale pre-image and re-added the onyx.dsc wiring that 0009, 0011 and 0014 already provide; it was regenerated against the true series endpoint \(onyx.dsc e9572e1, onyx.fdf 622cbb9, both reconstructed by applying the series to the pinned tree\), and the regenerated patch adds one component line and one INF line and nothing else.
- Two facts read from the DXE core settle why nothing has started UniXNU, and neither is about a dependency list. First, gEfiBdsArchProtocolGuid is installed by BdsDxe driver entry \(MdeModulePkg/Universal/BdsDxe/BdsEntry.c installs it and says so in its own file header\) while the core calls gBds-&gt;Entry only after CoreDispatcher returns \(MdeModulePkg/Core/Dxe/DxeMain/DxeMain.c\), so BdsArch installed means BdsDxe was dispatched, not that BDS ran - BdsDxe is the 52nd module in this volume and the panel log ends around the 57th-60th. That makes 0014 hook \(inside BdsEntry\) unreachable and makes 0015 stand-down on BdsArch fire before the failure it covers, so 0015 is inert on this board. Second, an EVT\_TIMER notification at TPL\_CALLBACK is delivered only when the TPL drops below it, so a module stalling inside its own entry holding the TPL starves 0015 timeout as well. Patch 0016 therefore waits for nothing: OnyxPreBootDxe sits in Include/DXE.inc directly before GraphicsConsoleDxe \(inner FV index 60, neighbours ConSplitterDxe 59 and GraphicsConsoleDxe 61\), declares \[Depex\] TRUE and carries PUSH\(gEfiPcdProtocolGuid\) END in the volume, and on entry connects the block devices and console input, finds the volume carrying PcdUniXNUApplicationFile and LoadImage/StartImage it, logging under ONYX-PREBOOT: . A failed start returns EFI\_SUCCESS so the dispatch continues and the boot is no worse than without the patch. FD 508146aa \(3,145,728 bytes\) carries 112 inner FFS and 12 ONYX-PREBOOT markers and passes scripts/accept-firmware.py; the tree that built it is the endpoint of all eleven reviewed patches, checked by blob.
- 0017 corrects 0016 placement: in this build the only module that installs gEfiGraphicsOutputProtocolGuid is SimpleFbDxe \(Silicon/Silicium/SiliciumPkg/Drivers/SimpleFbDxe/SimpleFb.c calls InstallMultipleProtocolInterfaces with it; no other INF declares it as PRODUCES\), and it sits later in the FDF than GraphicsConsoleDxe, so starting the application from 0016 position could only produce a headless menu - UniXNULib/Ui.c draws with GOP and falls back to a text UI only when it is absent. Include/DXE.inc now places OnyxPreBootDxe directly after the display-driver build block and before ButtonsDxe: the inner volume order is SimpleFbDxe 64, OnyxPreBootDxe 65, ButtonsDxe 66, with the driver DXE\_DEPEX still PUSH\(gEfiPcdProtocolGuid\) END. The driver also logs whether GOP is installed at that position and in which mode, because ran-without-GOP and never-ran are different failures. Rebuilt: FD 34bf4adf \(3,145,728 bytes, 112 inner FFS, 14 ONYX-PREBOOT markers, nine required modules accepted\). The cost is stated in the patch header: three more drivers and SimpleFbDxe now sit in front of it, so silence is a narrower reading than before.
- 0018 fixes an ordering fault that made the previous position useless in a quieter way: UniXNULib/Config.c finds the boot manager configuration by scanning SimpleFileSystem handles, and the only filesystem a fresh boot has is the FAT over the payload ramdisk - but UniXNURamDiskDxe was listed in onyx.fdf after the DXE include, which on this board is past the point the dispatch stops, so it had never run and OnyxPreBootDxe had been offering the application a platform with no payload volume. The INF now sits in Include/DXE.inc directly before the pre-boot module: inner volume order Fat 39, SimpleFbDxe 64, UniXNURamDiskDxe 65, OnyxPreBootDxe 66, ButtonsDxe 67. FAT is dispatched long before, so its binding is in place and the pre-boot module ConnectBlockDevices is what makes the payload filesystem appear. Rebuilt: FD 793be978 \(3,145,728 bytes, 112 inner FFS, 14 ONYX-PREBOOT markers, nine required modules accepted\). scripts/check-firmware-inputs.py now checks the required module lines against the whole FDF chain \(onyx.fdf plus Include/DXE.inc\) instead of one file, because the volume is built from both and a module may sit in either.
- Correction: an earlier finding here said the \[firmware\] preflight still runs under \`unixnu package --check\`, which names a flag this toolchain does not have - the command is \`unixnu package --dry-run\`. Nothing else in that claim changes: scripts/check-firmware-inputs.py still skips with a message when no Mu-Silicium checkout is named, and --require-uefi still turns the skip into a failure.
- Correction on 2026-11-29: the firmware is not bit-reproducible, and the earlier form of that claim was too narrow. A full rebuild of the same tree differs in about 8 bytes inside every module 16-byte RSDS CodeView signature, not in eight bytes of PcdDxe. Measured between the hand build \(FD 793be978\) and the official entry point \(\`unixnu firmware --uefi &lt;checkout&gt;\`, FD 14785e103716f9dedb736bee165f009caf56a010dd3284d40fb0d2074f569087\): 400 differing bytes across 50 modules, both volumes carrying 112 inner FFS files, the same module order and the same 14 ONYX-PREBOOT markers, and no shared hash. /Brepro and a fixed SOURCE\_DATE\_EPOCH do not remove the variation. The rule that follows is unchanged and stronger: evidence binds one FD hash, never the sources alone. The same run also settles the entry point question: \`unixnu firmware\` runs the \[firmware\] preflight and then EDK II with -D FD\_BASE=0xa7100000 -D FD\_SIZE=0x300000 -D FD\_BLOCKS=768 -D DEVICE\_MODEL=onyx -D ENABLE\_SECUREBOOT=0, and exits 0 on this repository now that board.example is false.
- The 0018 dependency was verified link by link on the host rather than assumed: Silicon/Silicium/SiliciumPkg/Sec/Sec.c publishes the entry-argument HOB DAEE82E6-8090-4E72-BFB9-78C13CD4E359 only when OnyxValidateFdtHandoff succeeded, UniXNURamDiskDxe reads that same literal \(tests/test\_handoff\_contract.py compares them and fails if either copy drifts\), and the packed evidence/20261128/runtime-full.dtb carries /chosen/linux,initrd-start = 0xb5921000 and linux,initrd-end = 0xb7ffeb18 - the values the SEC guard rounds up to 0xb8000000 inside the Kernel reservation.
- Debug-channel pairing recorded: onyx.dsc keeps BaseDebugLibSerialPort with AdvancedLoggerHdwPortLibNull on purpose, which is why the Advanced Logger buffer the menu QR exporter reads is empty. The real port library forwards to SerialPortLib \(AdvancedLoggerHdwPortWrite calls SerialPortWrite\), so the pair can be switched together without losing the framebuffer - but only once a boot can confirm it. No firmware change was made: 0018 remains the series endpoint.
- 0019 moves OnyxPreBootDxe below ButtonsDxe, because ButtonsDxe is the only module in this build that publishes a SimpleTextIn device - the volume carries no KeypadDxe and the only other console input is SimpleTextInOutSerial, which is UART wiring. With 0018 position the application started before any keypad existed, so the menu would draw and ignore every key. Inner volume order is now Fat 39, SimpleFbDxe 64, UniXNURamDiskDxe 65, ButtonsDxe 66, OnyxPreBootDxe 67. Rebuilt: FD 37383e5d \(3,145,728 bytes, 112 inner FFS, 14 ONYX-PREBOOT markers, nine required modules accepted\). The cost is stated in the patch header: one more module of dispatch progress is required, so a stop at or before ButtonsDxe now yields nothing.
- docs/firmware-acceptance.json now describes the volume the next attempt is bound to - FD 37383e5d, 3,145,728 bytes, nine required modules resolved from the decompressed inner volume, hardware\_tested false - instead of the 68480dad volume of an earlier patch endpoint. Nothing about the firmware changed; the manifest was regenerated from the FD bytes rather than edited.
- 0020 retries the application load without the boot policy. The hand-off loads the PE32 buffer with LoadImage\(TRUE, ...\), which asks the DXE core to apply the boot policy for a boot option; nothing has adjudicated this boot because BDS never ran, so a refusal there says something about the policy step and nothing about the image, and losing the attempt to it would have been silent. The driver now logs the policy refusal and retries the same buffer with LoadImage\(FALSE, ...\) before giving up; a successful policy load still reports that it was taken, so the two outcomes stay distinguishable in the panel log. Rebuilt: FD 19e7be64 \(3,145,728 bytes, 112 inner FFS, 15 ONYX-PREBOOT markers, driver FFS 32,854 bytes, nine required modules accepted\). The free of the PE32 copy moves rather than multiplies: one on the give-up branch, one after a successful load. 0021 makes the hand-off report its own result as a colour, because the log it writes cannot be seen: GraphicsConsoleDxe is module 58 of 90 and defers only until SimpleFbDxe publishes GOP at 64, so it clears the framebuffer before OnyxPreBootDxe at 67 runs, and DEBUG from that point goes into a buffer nothing displays. Green means the application started and returned EFI\_SUCCESS, magenta that it started and returned an error, yellow that it never loaded, red that no volume or PE32 section carries it, and an unchanged light blue that the pre-boot module never ran at all. The load path now returns EFI\_LOAD\_ERROR instead of the raw status, so a load refusal and a start refusal can be told apart on the panel. Built and bound: FD b99ea42f \(16-patch endpoint, volume unchanged apart from the driver\), image 1270a1e5, readings pre-registered in docs/bringup/colourreport-20261129.json. That image has now been run \(ladder-20261129T052345Z.json\): the panel stayed light blue and the device spent 59.302 s away from fastboot against the 35.126..36.175 s control range, so the pre-boot module ran and cost 23.127 s and yet painted nothing - the report at the end of StartApplication is never reached. 0022 therefore paints cyan immediately before StartImage and leaves the rest of 0021 unchanged, which separates a hang inside the application from a failure before it. Built and bound: FD 093b65b8, image d9edda37, readings pre-registered in docs/bringup/aboutstart-20261129.json. The boot-evidence chain now has a measured control instead of a remembered one. scripts/device-ladder.py gains \`control\`, which cold-restarts the bootloader, issues the argumentless \`fastboot reboot\` \(refused with any trailing argument, so it can never name a target\) and records how long the phone stays off fastboot before Android enumerates; \`boot --control\` re-hashes those records, refuses a record of another kind, and stores the comparison beside the image hash. Applying it to the evidence already on file gives the first quantitative host-side separation on this board: the 03:19Z run of image 08fb5f9e left fastboot at 10.641 s and Android enumerated at 69.705 s, an away time of 59.064 s, while the 03:28Z control from its own cold restart spent 35.126 s away \(left at 9.061 s, Android at 44.187 s\) - 23.938 s longer than the stock chain, well outside the 5 s tolerance, so the preboot image changed the timeline rather than being restarted by the bootloader. That number was computed by hand from the committed timeline of a record written before the comparison existed, and it is one run against one control: it says the firmware ran and cost time, not which stage it reached, and it does not satisfy milestone 1, which still needs the same image cold-booting into an interactive menu three times with a saved log each time. docs/bringup/ladder.md documents the procedure and the reading table; the diagnostics area carries the harness contract. docs/TAKEOVER-UEFI.md records the same subtraction as its own dated section, with the sampling resolution beside it. scripts/onyx-dispatch-probe.py now has a second hold placement, \`hold --after &lt;module&gt;\`, which puts the freezing driver directly below the named module with \[Depex\] TRUE instead of gating it on the framebuffer. The two placements answer different questions: the GOP gate proves the framebuffer exists, while a hold below a module proves that module returned - a panel that keeps the log means it returned and the next driver ran, a reset means it hung inside its own entry. Two device attempts on 2026-11-29 used it against what is already built: the GOP-gated hold image 50c98a1b left fastboot at +10.687s and never came back in 120s \(ladder-20261129T041536Z.json\), which is the hold firing rather than a reset, and the same preboot image 08fb5f9e run minutes earlier came back into fastboot at +63.981s after leaving at +10.687s \(ladder-20261129T041213Z.json\) - so the board resets after about 53s of firmware time and what happens next is the bootloader choice between Android and fastboot, not a property of the image. Neither record says which driver the dispatch stopped in. The four panel frames of that hold attempt settled what the grey frame is, and it is not what the earlier rounds said: the dispatch list runs to GraphicsConsoleDxe and then the screen becomes a featureless light blue while the CPU keeps running \(120s away from USB\). The clear is GraphicsConsoleDxe claiming the framebuffer, and DEBUG goes through the platform SerialPortLib into the buffer it captured before GOP existed, so after the clear nothing DEBUG writes can be seen at all - which also means every earlier reading of the form the log ends here was a reading of where the console was taken away, not where the dispatch stopped. The hold driver therefore paints the whole screen through GOP as well, because a hold that only prints is invisible exactly when it matters, and gains --no-paint for the case where the log above it is the point. Built and bound, not yet run: FD 600bdb35 with OnyxTailHoldDxe placed directly below OnyxPreBootDxe and depending on TRUE, packed as image 1d16f48f, whose reading is pre-registered in docs/bringup/tailhold-20261129.json. Both variants have now been run and the operator corrected the reading: b4350bac \(paint\) and 1d16f48f \(paint-less\) both ended on the light blue screen and stayed there, so neither the colour nor a frozen log ever appeared and OnyxTailHoldDxe never dispatched. The claim that OnyxPreBootDxe returns, which an earlier version of this finding made from a mis-reported colour, is retracted in docs/bringup/tailhold-20261129.json. What the two runs do establish is that the dispatch stops at or before the module placed below OnyxPreBootDxe: GraphicsConsoleDxe sits at module 58 and defers only until SimpleFbDxe publishes GOP at 64, so it clears the screen before the preboot module at 67 runs, which is why the preboot log can never be read. docs/TAKEOVER-UEFI.md carries the correction as its own dated section, including what remains unseparated: DisplayBootGraphic could also paint over the blue later, and only the timing of the blue plus a hold placed before GraphicsConsoleDxe separates the two.
- The 0022 image has been run \(ladder-20261129T052855Z.json\): light blue again with no cyan, 58.99 s away from fastboot against the 35.126..36.175 s control range, so the hand-off runs and never reaches a paint placed immediately before StartImage. UniXNU.efi has therefore still never been started and the failure is upstream of that call. docs/TAKEOVER-UEFI.md records the pair and the rule it cost: a report at the end of a sequence can only say that everything worked or that something did not, while a report before each step turns the same sequence into a place.
- The series now also carries 0023, which paints one colour per completed hand-off step inside StartApplication: blue when the volume carrying the file is found, grey when the PE32 section is read into memory, cyan immediately before StartImage. Because 0021 and 0022 both stayed light blue while costing about 23 s against a 35 s control range, the failure is upstream of StartImage but the exact step was unknown; 0023 narrows it to one of volume scan, FirmwareVolume2 read, PE32 section read, LoadImage or StartImage. Built and bound: FD b0621fd8, image b741a927, readings pre-registered in docs/bringup/perstep-20261205.json.
- 0024 splits the load report into two paints, one before each LoadImage attempt: orange ONYX\_REPORT\_LOAD\_POLICY before LoadImage\(TRUE\) and purple ONYX\_REPORT\_LOAD\_DIRECT before the LoadImage\(FALSE\) retry, with cyan only after a successful load, so a panel that never turns orange names the volume scan, the section read or the module itself as the stop, and orange-then-purple proves the policy path refused. Built and bound: FD df364dcf \(19-patch endpoint\), image e8dc41e8, readings pre-registered in docs/bringup/loadcolour-20261205.json.
- The 0024 load-colour image ran \(ladder-20261205T115119Z.json, image e8dc41e8\): no colour at all, away\_s 60.05 against the 35.126..36.175 s control range, panel log ending at GraphicsConsoleDxe - the same shape as 0021, 0022 and 0023. Four runs with +23.1 to +23.9 s overhead say the module runs and its connects execute; no colour at all puts the stop between the connects completing and the first paint. 0025 therefore paints white at the entry \(before anything\), navy after the connects, and stalls 3 s per probed firmware volume inside FindApplicationVolume, so the scan becomes countable on the timeline even if the paint channel is dead. Built and bound: FD 853f0eb8, image c5ae3750 \(out/onyx-diag-entrysteps.img\), readings pre-registered in docs/bringup/entrypaint-20261205.json.
- The 0025 entry-steps image ran \(ladder-20261205T120250Z.json, image c5ae3750\): away\_s 66.926 against the 0024-shape baseline 60.05 - about two completed 3 s volume probes - and no colour at all, not even the white painted at the entry. Two completed probes prove the module runs; the missing white proves the paint channel is dead. 0026 makes each dead link cost its own timeline seconds \(4 s = LocateProtocol finds no usable GOP, 5 s = unusable mode, 7 s = Blt refused, 0 s = landed\), holds the outcome colour on screen for 20 s in the window the console driver cannot erase \(the clear can only happen after this module returns\), and makes the scan stall cumulative \(probe Index costs 3+Index\). Built and bound: FD 7a27c7ec, image bdfe606f \(out/onyx-diag-paintcodes.img\), decode table in docs/bringup/paintcodes-20261205.json.
- Root cause of the grey screen identified from source, and the panel writes were never the problem: BdsEntry prints \[Bds\] Unable to boot\! then calls PlatformBootManagerUnableToBoot\(\) followed by CpuDeadLoop\(\) - the light blue is the screen state during that dead loop, reached because StartApplication returned \(0026 away\_s 87.23 = 60.05 + 7 s scan + 20 s window + 0 s paints\) and BDS found nothing bootable. 0027 length-codes the outcome stall \(20 s success, 26 s not-found, 32 s load-refused, 38 s start-failed\) so away\_s names the failing step with no colour, and DeviceBootManagerUnableToBoot stalls 30 s before the dead loop so the last page of the DEBUG log - BDS own failure reasons and the pre-boot module lines - stays on screen to be photographed. Built and bound: FD 04fd41f0, image ef3538a9 \(out/onyx-diag-outcomecodes.img\), decode table in docs/bringup/outcomecodes-20261205.json.
- The 0027 outcome-codes image ran \(ladder-20261205T123811Z.json, image ef3538a9\): away\_s 87.502, firmware survival 52.4 s = 24.9 s connects + 7 s scan + 20.5 s that is either the SUCCESS outcome stall or the menu own 10 s auto-boot countdown plus an XNU attempt - the 30 s UnableToBoot tail never appeared, so BDS never reached the no-boot path. The menu draws through GOP Blt into the same Display Reserved region \(0xFC800000, the FDT cont\_splash\_region\) the DEBUG glyphs reach by direct writes, yet nothing has ever been visible. 0028 therefore blinks that region directly during the outcome window - one grey per second, two alternating greys, LocateMemoryRegionByName plus SetMem32, no GOP and no Blt: a panel that blinks proves the scan is alive and the menu invisibility is a Blt bug; a panel that stays light blue proves the scan is gone. Built and bound: FD 1998403b, image d1983dba \(out/onyx-diag-blinkprobe.img\), readings in docs/bringup/blinkprobe-20261205.json.
- The 0028 blink probe ran \(ladder-20261205T135332Z.json, image d1983dba\): the operator saw the panel stay exactly as it was - no blink - and the device never returned to Android inside the 200 s window \(the first run ever; the phone then needed a manual restart\). Filling the whole Display\_Reserved region once per second with SetMem32 changed nothing visible, so the display controller is not scanning 0xFC800000 and the menu invisibility is not a Blt bug - the menu draws into memory nobody scans. 0029 blinks the two declared display regions on alternating seconds \(0-2 of every six: Display\_Reserved 0xFC800000; 3-5: Display\_Demura 0xB81C0000\), turning the panel into a decoder for which region the display scans. Built and bound: FD 3d96d0fa, image 5a71e09d \(out/onyx-diag-tworegions.img\), readings in docs/bringup/tworegions-20261205.json.
- The 0029 two-region probe ran \(ladder-20261205T144212Z.json, image 5a71e09d\): the operator saw the panel never blink - neither Display\_Reserved \(0xFC800000\) nor Display\_Demura \(0xB81C0000\) is scanned. 0030 adds the MDSS MMIO mapping \(0x0AE00000/0x134000, the base every SM8 sibling platform in the repository declares\) and a read-only OnyxDisplayScoutDxe placed in Include/DXE.inc directly BEFORE GraphicsConsoleDxe \(the last visible DEBUG position\), which prints the MDSS wrapper revision, the DPU core revision and every SSPP source-window register \(six pipes, window +0x80..+0x94\) - the register holding a RAM address is the scanout buffer the menu must draw into. Built and bound: FD 52938988, image 4762d9d6 \(out/onyx-diag-displayscout.img\), readings in docs/bringup/displayscout-20261205.json.
- The 0030 display-scout image ran \(ladder-20261205T150353Z.json, image 4762d9d6\): the operator saw the panel go grey, then BLACK, then a reset at \~22 s of firmware time - away\_s 56.955, firmware survival only \~21.9 s \(the connects at 24.9 s never even ran: the scout sits before them in the dispatch\). The reading is unambiguous: reading MDSS 0x0AE00000 faulted on an unmapped bus - the SM8-family base is wrong for SM8735 - and the fault happened while the boot watchdog was still armed, which is also why this run reset into Android while the 0028/0029 hangs \(inside UniXNU, watchdog disabled by SetWatchdogTimer\(0\)\) never returned. Black screen = display power lost after the abort, a new panel state never seen before. The real MDSS base must come from the device itself: with the phone in Android, /proc/device-tree/soc/mdss@\*/reg names the true display-controller base; the scout then reads the correct base and its SSPP dump names the scanout buffer.
- Patch 0031 gates the display scout on the display GDSC. The stock dtbo names the panel "nt37801 amoled cmd mode dsi csot panel with DSC" \(qcom,mdss-dsi-panel-type = "dsi\_cmd\_mode"\): a command-mode panel self-refreshes from its own GRAM, so a persistent grey can exist with the DPU powered down - which unifies the 0028/0029 no-blink readings, the 0030 bus fault \(grey, black, reset \~22 s\) and the 2026-11-29 boots that did show the DEBUG log. The DT puts the display GDSCs in DISP\_CC \(disp\_cc\_mdss\_core\_gdsc = /soc/qcom,gdsc@af09000, disp\_cc\_mdss\_core\_int2\_gdsc = /soc/qcom,gdsc@af0b000\), which the Linux clock driver reads with the domain collapsed at probe time, so the status registers are safe to read first. The scout now reads the two GDSCR words, gates every MDSS access on the core POWER\_ON bit \(bit 31, the Linux qcom gdsc convention\) so a collapsed island cannot fault the bus, and dumps the seven SSPP pipes the stock DT declares \(qcom,sde-sspp-off = 0x5000 0x7000 0x25000 0x27000 0x29000 0x2B000 0x2D000 - the 0030 geometry of six pipes at a 0x400 stride was wrong\), reading each pipe first 0x40 bytes where SRC\_SIZE, SRC\_XY, SRC\_OUT\_SIZE and the scanout source address live. MemoryMapLib shrinks MDSS to 0x100000 and adds DISP\_CC 0x0AF00000/0x10000 so the two regions cannot overlap. The outcome is length-coded: a 20 s stall on the GDSC-ON path and 8 s on the OFF path, so away-from-fastboot names the branch even when the panel shows nothing. tests/test\_uefi\_patch\_series.py names 0031 in SERIES and TARGETS \(twenty-six patches\) and GdscGateTests pins the read-only contract, GDSCR-before-MDSS order, the POWER\_ON gate, the DT pipe offsets, the two stall lengths and the memory-map pair.
- Patch 0032 rewrites the scout to act on the expected OFF reading: it clears SW\_COLLAPSE \(GDSCR bit 0 at 0x0AF09000, the first display write of the series\) and polls POWER\_ON \(bit 31\) for 2000 us - the exact Linux gdsc enable shape, verified bit-for-bit against upstream drivers/clk/qcom/gdsc.c \(PWR\_ON\_MASK=BIT\(31\), SW\_COLLAPSE\_MASK=BIT\(0\), STATUS\_POLL\_TIMEOUT\_US=2000\). Writing bit 0 of an already-on GDSCR is a no-op the kernel performs for votable domains at probe, so the write is safe in every state; the kernel steps deliberately omitted are the RETAIN CXC writes \(offsets live in kernel clock tables, not the DT\), the interconnect vote and the parent-supply raise \(no RPMh here\). A rail-held domain never rises and MDSS stays untouched \(8 s stall\); a dump path \(GDSC initially on or restored\) stalls 20 s and runs the seven-pipe SSPP dump of 0031 unchanged. tests/test\_uefi\_patch\_series.py names 0032 in SERIES and TARGETS \(twenty-seven patches\) and GdscUnCollapseTests pins write-after-gate order, the bounded poll, the rail-held early return, the single-register bit clear and the dump/stall survival - the file-tail order assertions read the live Mu-Silicium tree because the unchanged tail sits outside the patch hunks.
- Evidence correction for 0031/0032: docs/bringup/gdsc-observation-review-20261206.json supersedes the inference that a long USB absence proves successful GDSCR or MDSS reads. No register values were captured and no branch was identified. The stock DT panel mode supports a self-refresh hypothesis, not a measured ABL power state; Linux access patterns do not prove unconditional MMIO safety in this UEFI environment. A POWER\_ON indication alone does not prove clocks, retained pipeline state or frame submission. Existing patches and image hashes are unchanged; the next diagnostic needs a calibrated terminal action or independent register log.

### 完成条件 {#firmware-completion}

- The actual FD passes byte-level nested-FV/FFS GUID acceptance; repeated same-hash cold boots reach an interactive menu three times with captured logs. Report the boot result separately from each peripheral subsystem.

### 当前范围 {#firmware-limits}

- This source baseline plus local diff is not a qualified firmware build. The FD acceptance proves volume structure and module presence only, and no image has ever reached a menu, so the firmware boot DTB, early memory ownership, pre-menu logging, BDS launch, GOP and input remain unqualified. The fallback that patches 0012/0013 add is host-tested and has never fired on hardware. The firmware is not bit-reproducible because the PcdDxe CodeView record varies between builds of identical sources, so every claim must name one artifact hash.

### 下一步 {#firmware-next_action}

- The v4 probe measured the display island reachable \(no-return row: GDSCR and MDSS reads survived, ladder-20261206T063059Z\). The firmware-side next step is a scout revision that makes the SSPP dump observable - panel-visible text at a readable cadence, or another host-observable channel - so the live scanout buffer can be named before any menu framebuffer repoint. fastboot boot only; bind every image to its measured SHA-256; keep the series append-only \(next patch number is 0033\).

### 证据 {#firmware-evidence}

- `source`: [Records the source baseline versus uncommitted diff, example gate, unresolved firmware-DTB input, host acceptance criteria, QR scope and no-successful-boot status.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/docs/TAKEOVER-UEFI.md)
- `source`: [Existing black-screen fastboot boot observation is explicitly a failure/unobserved result, not a UEFI boot.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/docs/DEVICE-DIAGNOSTIC-FAILURE.md)
- `source`: [Records the temporary host firmware integration evidence and remaining menu/device verification.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/docs/QR-ADVANCED-LOGGER-INTEGRATION.md)

## CPU 与中断 {#cpu}

`planned`

### 硬件与依赖 {#cpu-inputs}

- Identify the cpu and interrupts hardware, resources and existing component interfaces for this board.

### 配置 {#cpu-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for cpu and interrupts.

### 操作步骤 {#cpu-procedure}

- Follow the cpu and interrupts stage in the porting guide and record the actual commands.

### 开发经验 {#cpu-findings}

- Current Android 17 and historical Android 16 base/merged trees agree on CPU affinities 0x0..0x700, GIC 0x17100000/0x17180000 with stride 0x40000, 19.2 MHz timer and PSCI smc. These bindings are transcribed into soc/dts/sm8735.dtsi; only candidate CPU0 is enabled, not a measured boot affinity. Device interrupt/SMP behavior is unverified.

### 完成条件 {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### 当前范围 {#cpu-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#cpu-next_action}

- Inventory the required cpu and interrupts inputs before implementation.

### 证据 {#cpu-evidence}

按下一步操作收集证据。

## 内存与 DMA {#memory}

`planned`

### 硬件与依赖 {#memory-inputs}

- Identify the memory and dma hardware, resources and existing component interfaces for this board.

### 配置 {#memory-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for memory and dma.

### 操作步骤 {#memory-procedure}

- Follow the memory and dma stage in the porting guide and record the actual commands.

### 开发经验 {#memory-findings}

- The running phone reports 15.2345 GiB of DRAM in 22 windows \(21 non-zero\), dumped read-only from /proc/device-tree/memory: docs/inputs/device-facts.json holds the tuples and docs/BOOT-WINDOW.md states the rule used to pick one. The ADT generator \(scripts/unixnu/devicetree.py, 'ADT handoff requires one contiguous DRAM range'\) accepts exactly one /memory node with exactly one reg entry and the arm boot args carry one dram-base/dram-size pair, so dts/onyx-bringup.dts declares the largest measured window, 0xA00000000 + 0x200000000 \(8 GiB, 1 GiB aligned\), instead of the zero-size placeholder; the other 21 windows stay in the JSON and are deliberately not described by the DTS. The shape follows upstream practice for split-DRAM boards \(docs/zh/devices/luming-infinityex-rsxq.md, oneplus13t.md\), and scripts/selfcheck.py fails if the DTS window is not the largest measured one, so the choice stays re-derivable rather than remembered.
- payload.dram\_size 0x200000000 pins the same number in board.toml, and payload.adt.owned\_memory\_size 0x100000000 \(4 GiB, half the window\) is the first-attempt DarwinBoot window - the RAM size of real 4 GB iPhones - not a measurement. Neither value has been through a boot.
- payload.adt.chip\_id is written in hex digits \('8015'\) because the generator parses it with base 16: the decimal spelling '32789' was silently becoming 0x32789 = 206729, a different AKS identity that nothing rejected. scripts/selfcheck.py platform-identity and scripts/adt\_handoff.py now compare the parsed value with the profile IPSW. Runtime FDT/iomem evidence is not an EFI memory map and does not establish SEC/DXE ownership; a synthetic HandoffPlan pass does not change that. See docs/RUNTIME-ANDROID17.md and docs/UEFI-HANDOFF.md. scripts/inspect-memory.py now resolves the upstream checkout the way the packaging layout is actually written - UNIXNU\_HOME when set, else the sibling named by \[package\] unixnu in board.toml, then a lowercase sibling, then the documented default - so a plain run finds the FDT parser or fails naming the path a user must create; tests/test\_inspect\_memory.py covers both branches. This changes how the tool is invoked, not what it measures: the initrd range, the fragmented memory tuples and the untouched zero-size placeholder are unchanged, and board.example stays true.

### 完成条件 {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### 当前范围 {#memory-limits}

- Runtime capture is property/iomem evidence, not a byte FDT or EFI memory map; the 21 windows the boot ADT does not carry still need UEFI/RAM-partition correlation, and how the platform expert would register the carveout ranges is undesigned. The ADT is generated and checked on the host only: no firmware image exists, no boot image was packed and nothing has run on the phone.

### 下一步 {#memory-next_action}

- Generate the ADT with the device's real unique-chip-id and read /chosen back \(scripts/adt\_handoff.py --unique-chip-id\); once firmware exists, take the DarwinBoot window from the EFI memory map instead of the half-window guess, and record whether XNU's phys map needs the carved-out ranges registered. Correlation of the other 21 windows stays blocked on the UEFI side, not on the phone.

### 证据 {#memory-evidence}

- `source`: [KernelSU read-only capture records runtime identity, memory/reg tuples, initrd start/end and /proc/iomem reservation.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/docs/RUNTIME-ANDROID17.md)
- `source`: [All 22 measured windows, the ADT single-range constraint, the chosen 8 GiB window and its two runners-up, the DarwinBoot window, and the six negative tests that keep the choice honest.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/docs/BOOT-WINDOW.md)
- `source`: [Builds the payload ADT from the same DTS and board.toml through unixnu.devicetree.generate, then searches every /chosen value \(dram-base, dram-size, darwinboot-memory-size, chip-id, unique-chip-id, intc, cpu0\) in the bytes; --board takes a mutated copy so the checker can be checked.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/scripts/adt_handoff.py)

## 存储与根卷 {#storage}

`planned`

### 硬件与依赖 {#storage-inputs}

- Identify the storage and root hardware, resources and existing component interfaces for this board.

### 配置 {#storage-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for storage and root.

### 操作步骤 {#storage-procedure}

- Follow the storage and root stage in the porting guide and record the actual commands.

### 开发经验 {#storage-findings}

- The onyx overlay changes /soc/ufshc@1d84000 from disabled to ok on both base DTBs. Static HCI range is 0x1d84000/0x3000 and interrupt tuple is &lt;0 265 4&gt;; this does not establish an XNU driver, GPT geometry or root mount.

### 完成条件 {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory.
- Reads: SCSI capacity, GPT and known blocks are correct; OS/SystemOS windows stay within userdata.
- Root: the configured volume mounts and launchd starts. Persistence: writes survive reboot within the allocated Data region.

### 当前范围 {#storage-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#storage-next_action}

- Inventory the required storage and root inputs before implementation.

### 证据 {#storage-evidence}

按下一步操作收集证据。

## 显示 {#display}

`planned`

### 硬件与依赖 {#display-inputs}

- The display pipeline is described by this device's own device tree, pulled read-only off the running phone: the MDP block at 0x0AE00000 with 0x93800 bytes, seven source pipes at qcom,sde-sspp-off, two VIG then five DMA, the two DISP\_CC display GDSCs at 0x0AF09000 and 0x0AF0B000, DSI0 at 0x0AE94000 with its PHY at 0x0AE95000 and MDP interface at 0x0AE36000, and the o10u\_42\_02\_0a\_dsc\_vid panel \(1280x2772, 120 Hz, DSC 10bpc/8bpp, video mode\). docs/inputs/display-facts.json carries them machine-readably.

### 配置 {#display-configuration}

- The firmware scout \(patches/uefi/0030..0033\) maps MDSS 0x0AE00000 + 0x100000 and DISP\_CC 0x0AF00000 + 0x10000, reads the GDSCR status of both display GDSCs before any MDSS access, un-collapses the core domain when it is off, and only then dumps source-pipe registers. 0033 prints eight named registers per pipe from the mainline DPU offsets \(SRC\_SIZE 0x00, SRC\_XY 0x08, OUT\_SIZE 0x0C, SRC0\_ADDR 0x14, SRC1\_ADDR 0x18, SRC2\_ADDR 0x1C, SRC\_YSTRIDE0 0x24, SRC\_FORMAT 0x30\), decodes SRC\_SIZE as width x height, and marks SRC0\_ADDR only inside DRAM.

### 操作步骤 {#display-procedure}

- Read the constants back instead of trusting them: scripts/read-display-facts.py writes docs/inputs/display-facts.json from the pulled tree, and scripts/selfcheck.py \(display-scout\) fails when a patch constant disagrees with it or with the pinned register table. The register table itself has no device-side source, so it is pinned in the checker and cited to drivers/gpu/drm/msm/disp/dpu1/dpu\_hw\_sspp.c.

### 开发经验 {#display-findings}

- The first scout declared the wrong geometry twice: 0030 read 0x80..0x94 of six pipes at a 0x400 stride, and 0031 corrected the stride to the device's own qcom,sde-sspp-off but still dumped anonymous words. Neither error could be caught on the host, because nothing in the repository tied those constants to the device until scripts/read-display-facts.py existed.

### 完成条件 {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work. The immediate milestone is narrower: one device reading that names the physical address the DPU fetches from.

### 当前范围 {#display-limits}

- No display driver exists. The scout is read-only reconnaissance plus one GDSCR un-collapse, it has never been compiled in this repository \(a Mu-Silicium checkout is not present here\), and the register offsets are mainline DPU's while this SoC's pipe block is larger \(qcom,sde-sspp-src-size = 0x344\): the first 0x34 bytes are assumed to keep the classic layout, which is what the SRC\_SIZE decode tests at run time. The panel channel has never carried a scout printout to an observer, so none of these values has been read off the hardware yet.

### 下一步 {#display-next_action}

- Get one scout printout off the device: fewer lines \(0033 prints 63 instead of 112\), a longer stall, or a host-side channel. Until a reading names the scanout address, do not repoint the menu framebuffer.

### 证据 {#display-evidence}

- `source`: [Every display constant this port uses, with the device-tree property it came from, the register table's upstream source, and the three things that remain unmeasured.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/docs/DISPLAY-FACTS.md)
- `source`: [Machine-readable: MDP base and size, seven pipe offsets, pipe types, pipe register block size, CTL/mixer/INTF/DSPP/WB/DSC offsets, DSI0/1 ctrl and PHY windows, and both display GDSC addresses with their regulator names and retain-regs flags.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/docs/inputs/display-facts.json)

## 输入 {#input}

`planned`

### 硬件与依赖 {#input-inputs}

- Identify the input hardware, resources and existing component interfaces for this board.

### 配置 {#input-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for input.

### 操作步骤 {#input-procedure}

- Follow the input stage in the porting guide and record the actual commands.

### 开发经验 {#input-findings}

- The supplied onyx overlay enables novatek,NVT-ts-spi at SPI 0xa90000 chip select 0 with a GPIO78 interrupt specifier. This static binding is not evidence of touch firmware compatibility or working XNU HID events.

### 完成条件 {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### 当前范围 {#input-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#input-next_action}

- Inventory the required input inputs before implementation.

### 证据 {#input-evidence}

按下一步操作收集证据。

## GPU {#gpu}

`planned`

### 硬件与依赖 {#gpu-inputs}

- Identify the gpu hardware, resources and existing component interfaces for this board.

### 配置 {#gpu-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for gpu.

### 操作步骤 {#gpu-procedure}

- Follow the gpu stage in the porting guide and record the actual commands.

### 开发经验 {#gpu-findings}

- Both offline merged trees identify qcom,adreno-gpu-gen8-6-0. Do not select the upstream A740/SM8550 implementation merely because both are named Adreno; generation, firmware and ABI adaptation remain open.

### 完成条件 {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### 当前范围 {#gpu-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#gpu-next_action}

- Inventory the required gpu inputs before implementation.

### 证据 {#gpu-evidence}

按下一步操作收集证据。

## 网络 {#network}

`planned`

### 硬件与依赖 {#network-inputs}

- Identify the network hardware, resources and existing component interfaces for this board.

### 配置 {#network-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for network.

### 操作步骤 {#network-procedure}

- Follow the network stage in the porting guide and record the actual commands.

### 开发经验 {#network-findings}

- Collect the first network observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### 当前范围 {#network-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#network-next_action}

- Inventory the required network inputs before implementation.

### 证据 {#network-evidence}

按下一步操作收集证据。

## 音频 {#audio}

`planned`

### 硬件与依赖 {#audio-inputs}

- Identify the audio hardware, resources and existing component interfaces for this board.

### 配置 {#audio-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for audio.

### 操作步骤 {#audio-procedure}

- Follow the audio stage in the porting guide and record the actual commands.

### 开发经验 {#audio-findings}

- Collect the first audio observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### 当前范围 {#audio-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#audio-next_action}

- Inventory the required audio inputs before implementation.

### 证据 {#audio-evidence}

按下一步操作收集证据。

## 电源 {#power}

`planned`

### 硬件与依赖 {#power-inputs}

- Identify the power hardware, resources and existing component interfaces for this board.

### 配置 {#power-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for power.

### 操作步骤 {#power-procedure}

- Follow the power stage in the porting guide and record the actual commands.

### 开发经验 {#power-findings}

- Collect the first power observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### 当前范围 {#power-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#power-next_action}

- Inventory the required power inputs before implementation.

### 证据 {#power-evidence}

按下一步操作收集证据。

## 镜像组装 {#packaging}

`planned`

### 硬件与依赖 {#packaging-inputs}

- Identify the image assembly hardware, resources and existing component interfaces for this board.

### 配置 {#packaging-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for image assembly.

### 操作步骤 {#packaging-procedure}

- Follow the image assembly stage in the porting guide and record the actual commands.

### 开发经验 {#packaging-findings}

- Collect the first image assembly observation, its cause when established, and the resulting implementation decision.
- The firmware patch series now also carries the bring-up report driver and the platform debug level: patches/uefi/0009 holds the DSC and FDF changes that enable it, 0011 the driver itself. The level stays at the platform default because restricting it to errors stopped the framebuffer drawing at all.
- Patch 0011 carries the bring-up report driver with a GOP dependency so it dispatches after the graphics stack rather than at DXE core start.
- Patch 0011 carries the bring-up report driver; its shutdown signal replaces the halt so the result is readable without the display. The series was then renumbered and re-cut: 0002 and 0003 are gone, their content folded into 0007 \(BootShim size, x0 hand-off and cache publication\), 0008 \(SEC FDT/initrd guard\) and 0009 \(DSC and FDF integration\), and 0012, 0013 and 0014 were added. 0012 gives UniXNUDxe a direct-start fallback that 0014 supersedes as the actual trigger, 0013 carries the host tests for that boot path, and 0014 adds Platforms/Xiaomi/onyxPkg/Library/DeviceBootManagerLib so the hand-off happens in DeviceBootManagerAfterConsole\(\) before BDS reads a load option; the inherited instance was SiliciumNullPkg's no-op. tests/test\_uefi\_patch\_series.py pins each patch to the tree it applies to - 0012 lands in the UniXNU checkout with --directory=package because git apply cannot write through the UniXNUPkg symlink, everything else in the Mu-Silicium checkout - and proves the series reconstructs both trees byte-identically. The packaging stage still has no kernel inputs, so package --check stays blocked and no artifact ships. 0014 was then regenerated from the live tree so that the connection step above is part of the series rather than of one worktree: its comment block states why the hook must connect block devices, and the nine-patch replay onto the pins still leaves all 19 Mu files and both UniXNU files byte-identical. It was regenerated a second time for the console-input step, and again the replay is byte-identical, so the patch is the source of that behaviour rather than a snapshot of one worktree. The FAT volume the menu image carries was re-checked against the firmware parser rather than against a wish list: scripts/check-payload-config.py --unixnu &lt;checkout&gt; on menu-payload/EFI/UniXNU/unixnu.toml reports 'keys and actions match Config.c' for a 658-byte \[boot\]/\[ui\]/\[kits\] document plus three action entries \(tools, reset, shutdown\), so the payload uses only the keys and actions the built UniXNULib/Config.c parses and the QR exporter is reached as an action, not as a \[ui\] key. This is a host-side contract check on a 16 MiB FAT image; no boot has reached the payload volume, so the menu and its Tools entry remain unobserved.
- Patch 0015 places the fallback INF directly before \!include Include/DXE.inc in onyx.fdf and lists the component in onyx.dsc, because the FDF order is the dispatch order and a module after that include is dispatched after the drivers that can hang. The image bound to this round is out/onyx-diag-fallback.img \(20,779,008 bytes, SHA-256 32124b1c\) with ARM64 text\_offset zeroed from 0xa7100000 and a 3,993,161-byte kernel field that re-hashes to FD 91dc3849 at shim offset 256 with the 847,177-byte device tree behind it. Nothing of it has been booted.
- 0016 adds the OnyxPreBootDxe component to onyx.dsc and inserts its INF into Include/DXE.inc directly before GraphicsConsoleDxe, which puts the module at inner FV index 60 - after the disk stack, FAT, SimpleFileSystem and the console drivers, and before the module where the log stops. The bound image is out/onyx-diag-preboot.img \(20,779,008 bytes, SHA-256 6b0e451e\) with text\_offset zeroed from 0xa7100000, a 3,993,161-byte kernel field re-hashing to FD 508146aa at shim offset 256 and the 847,177-byte device tree behind it. Nothing of it has been booted, and it now replaces the fallback image as the first device attempt because 0015 cannot fire on this board.
- The bound image for the next device attempt is out/onyx-diag-preboot.img \(20,779,008 bytes, SHA-256 ffb147be\) with text\_offset zeroed from 0xa7100000 and its kernel field re-hashing to FD 34bf4adf at shim offset 256; it supersedes 6b0e451e, which carried the 0016 placement before the GOP producer and could only start the application headless.
- The bound image is out/onyx-diag-preboot.img \(20,779,008 bytes, SHA-256 99291039\) with text\_offset zeroed from 0xa7100000 and its kernel field re-hashing to FD 793be978 at shim offset 256; it supersedes ffb147be, which started the menu before the payload ramdisk existed.
- Correction: package --check is not a flag this toolchain has; the dry run is \`unixnu package --dry-run\`, and with board.example now false it proceeds past the example guard into the package step instead of refusing the repository outright. The packaging stage still has no kernel inputs, so no artifact ships.
- The official firmware entry point now builds this repository end to end: \`unixnu firmware --uefi &lt;Mu-Silicium&gt;\` runs scripts/check-firmware-inputs.py first and then the EDK II build, exit 0, producing FD 14785e10 \(112 inner FFS, 14 ONYX-PREBOOT markers\). It is byte-different from the hand-built FD 793be978 in 400 bytes across 50 modules - every one inside the RSDS CodeView signature - and identical in structure, order and marker counts, so the packed image stays bound to 793be978 rather than to an image that no longer matches a file on the wire.
- The bound image is out/onyx-diag-preboot.img \(20,779,008 bytes, SHA-256 b78c33a5\) with text\_offset zeroed from 0xa7100000 and its kernel field re-hashing to FD 37383e5d at shim offset 256; it supersedes 99291039, which started the menu before the keypad was dispatched.
- The bound image is out/onyx-diag-preboot.img \(20,779,008 bytes, SHA-256 08fb5f9e\) with text\_offset zeroed from 0xa7100000 and its kernel field re-hashing to FD 19e7be64 at shim offset 256; it supersedes b78c33a5.
- 0021 makes the hand-off report by full-screen colour, because the panel log cannot survive the console driver claiming the framebuffer; 0022 adds the cyan paint immediately before StartImage. Both are built and bound and neither changes what is packed or how: they change what a packed image can tell an observer, which on this board is the only channel there is.
- Patch series now carries 0023, which adds a colour per completed hand-off step \(volume found = blue, section read = grey, about to start = cyan\) inside OnyxPreBootDxe. It narrows the failure upstream of StartImage to one of volume scan, FirmwareVolume2 read, PE32 section read, LoadImage or StartImage. Built and bound: FD b0621fd8, image b741a927, readings in docs/bringup/perstep-20261205.json.
- Patches/uefi gains 0024-onyx-preboot-loadimage-colours.patch, generated against the true 0023 endpoint \(OnyxPreBootDxe.c blob 9dffc8b5\) and verified by replaying the whole 19-patch series onto a pinned worktree, which reproduces blob 8781187f exactly; tests/test\_uefi\_patch\_series.py names 0024 in SERIES and TARGETS, so the reviewed series is nineteen patches, and LoadImageColourTests \(5 cases\) pins the paint-before-call order, cyan only after a successful load, the EFI\_LOAD\_ERROR return on a refused direct load, the outcome colours on both paths, and one FreePool per path.
- Patches/uefi gains 0025-onyx-preboot-entry-and-scan-steps.patch, generated against the true 0024 endpoint \(OnyxPreBootDxe.c blob 8781187f\) and verified by replaying the whole 20-patch series, which reproduces blob 6d906f01 exactly; the header records that the 3 s per-volume stall is diagnostic and a later patch retracts it once the stop is named.
- Patches/uefi gains 0026-onyx-preboot-paint-failure-codes.patch, generated against the true 0025 endpoint \(OnyxPreBootDxe.c blob 6d906f01\) and verified by replaying the whole 21-patch series, which reproduces blob 34c73ed8 exactly; the header records that every stall is diagnostic and a later patch retracts them once the stop is named.
- Patches/uefi gains 0027-onyx-outcome-codes-and-readable-nodeboot.patch, generated against the true 0026 endpoints for both files it touches \(OnyxPreBootDxe.c blob 34c73ed8, DeviceBootManagerLib.c blob d9b1ee93\) and verified by replaying the whole 22-patch series, which reproduces b296905c and f1284888 exactly. This is the first patch in the series to touch two files with two separate endpoint chains; the replay script applies 0016-0027 for the driver and 0014+0027 for the library.
- Patches/uefi gains 0028-onyx-preboot-display-blink-probe.patch, the first to touch an INF: OnyxPreBootDxe.inf gains BaseMemoryLib, MemoryMapHelperLib and SiliciumPkg/SiliciumPkg.dec \(the header path for MemoryMapHelperLib.h - without the package declaration the include is not found\). Generated against the true 0027 endpoints \(OnyxPreBootDxe.c blob 34c73ed8, INF blob 00641a85\) and verified by replaying the whole 23-patch series \(848215bf, 7048f84e\).
- Patches/uefi gains 0029-onyx-preboot-blink-two-regions.patch, generated against the true 0028 endpoints \(OnyxPreBootDxe.c blob 215892d7\) and verified by replaying the whole 24-patch series \(811af39e\); the INF blob 7048f84e is unchanged by this patch.
- Patches/uefi gains 0030-onyx-display-scout.patch, the first multi-file patch with new files: it adds OnyxDisplayScoutDxe \(.c/.inf\) and edits onyx.dsc, Include/DXE.inc and MemoryMapLib.c. Generated from the reconstructed 0029 endpoint \(pre-image files verified against the endpoint short hashes e643596/09412df/0f213c1d recorded by check-firmware-inputs\) with the two-tree method, and the build exercised the module end to end \(FD 52938988\). The scout INF needs no SiliciumPkg.dec \(it reads only MmioRead32\) but does need IoLib in LibraryClasses - the first build failed twice on exactly these two omissions.
- Patches/uefi 0030 stands as the first multi-file patch with new files; its MemoryMapLib edit named the wrong MDSS base for SM8735 and must be corrected by 0031 with the base read from the live device tree - the scouting INF/DXE.inc position and the read-only design are validated and stay.
- Patches/uefi gains 0031-onyx-gdsc-gated-display-scout.patch, generated against the true 0030 endpoint \(OnyxDisplayScoutDxe.c blob ec40de3, MemoryMapLib.c blob e6f87c7\) and verified by the blob-hash chain in tests/test\_uefi\_patch\_series.py, which now names it in SERIES and TARGETS - twenty-six patches. It rewrites the read-only scout to read the two DISP\_CC GDSCR words first \(0xAF09000, 0xAF0B000 - the Linux clock driver reads these with the domain collapsed at probe time\), gate every MDSS access on the core POWER\_ON bit, and dump the seven SSPP pipes the stock DT declares, each pipe first 0x40 bytes; MemoryMapLib shrinks MDSS to 0x100000 and adds DISP\_CC 0x0AF00000/0x10000. The branch is length-coded into a stall \(20 s ON, 8 s OFF\). Built and bound: FD 70411821 \(3,145,728 bytes, nine required modules accepted by scripts/accept-firmware.py\) and image out/onyx-diag-gdsc.img 1e4500eb \(20,779,008 bytes, text\_offset 0\), with the reading table pre-registered in docs/bringup/gdsc-probe-20261206.json; it supersedes 4762d9d6 as the next device attempt and nothing of it has been booted.
- Patches/uefi gains 0032-onyx-gdsc-uncollapse-scout.patch, generated against the true 0031 endpoint \(OnyxDisplayScoutDxe.c blob 16a7d78\) and verified by the blob-hash chain in tests/test\_uefi\_patch\_series.py, which now names it in SERIES and TARGETS - twenty-seven patches. It rewrites the scout to clear the display GDSCR SW\_COLLAPSE bit and poll POWER\_ON for 2000 us when the island reads off, then run the unchanged seven-pipe SSPP dump; built and bound: FD 95587044 \(3,145,728 bytes, nine required modules accepted by scripts/accept-firmware.py\) and image out/onyx-diag-gdsc2.img f335bfec \(20,779,008 bytes, text\_offset 0\), with the reading table pre-registered in docs/bringup/gdsc-uncollapse-20261206.json; it supersedes 1e4500eb as the next device attempt and nothing of it has been booted.

### 完成条件 {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### 当前范围 {#packaging-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#packaging-next_action}

- Inventory the required image assembly inputs before implementation.

### 证据 {#packaging-evidence}

按下一步操作收集证据。

## 诊断 {#diagnostics}

`planned`

### 硬件与依赖 {#diagnostics-inputs}

- Identify the diagnostics hardware, resources and existing component interfaces for this board.

### 配置 {#diagnostics-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for diagnostics.

### 操作步骤 {#diagnostics-procedure}

- Follow the diagnostics stage in the porting guide and record the actual commands.

### 开发经验 {#diagnostics-findings}

- Offline check-inputs.py rejects incomplete sources, zero-size literal memory, fixed identity seeds and missing board provenance. The firmware acceptance script added in this diff inspects a supplied FD and source INF GUIDs; synthetic parser fixtures do not qualify a real FD. The QR exporter is reachable only from an interactive Tools menu. Every subsystem remains planned. scripts/accept-firmware.py is the only gate an FD passes before a device attempt, and it is hash-bound: it reports the FD SHA-256 it read, resolves the nine required modules by GUID from the decompressed inner volume, and checks 14 SEC guard markers extracted from the current OnyxHandoff.c, so a volume built with the guard compiled out fails instead of passing on structure alone. docs/firmware-acceptance.json now carries the manifest of an accepted 3 MiB volume \(seven outer FFS files, 110 inner FFS files, nested LZMA section EE4E5898 and wrapper 9E21FD93\) and still records hardware\_tested false. The script proves volume structure and module presence only; it says nothing about authentication, dispatch or a boot. docs/firmware-acceptance.json holds the manifest of the pair a device attempt would use: FD fdc70a6b \(3 MiB, 9 modules, 14 of 14 SEC guard markers, hardware\_tested false\), which is the volume inside image 9a77313f. The two earlier manifests of this round \(13fb233b, 7ca3fe22\) stay named in the firmware findings; a manifest is not a boot result. The patch-series tests are part of the host suite that runs on every push, so the hand-off order is now checked where the record check runs as well. tests/test\_uefi\_patch\_series.py now also reads 0014's source and asserts the order inside the hand-off \(block devices, then console input, then StartApplication\), because that order is a contract the build cannot check and a wrong one fails only on the phone. The firmware source the build consumes is now gated before the build rather than after it: scripts/check-firmware-inputs.py is the board's \[firmware\] preflight and refuses a Mu-Silicium checkout that is not at the endpoint of patches/uefi/ - each changed file's blob, as recorded by the last patch that touches it, is compared with git hash-object, so a tree one patch old or hand-edited fails and the message names the files - plus a board configuration whose uefi\_fd base/size, boot\_image\_kernel compression, header\_version or requires\_kernel\_header disagree with what this port needs, a board.toml compression setting that differs from the firmware's own, and an onyx.dsc/onyx.fdf that lost the PE alignment, the FdtLib mapping, the -DONYX\_FDT\_HANDOFF=1 switch or one of the eight required modules. Without UNIXNU\_UEFI it skips with a message, so \`unixnu package --check\` still runs; --require-uefi turns the skip into a failure. tests/test\_firmware\_inputs.py \(12 tests\) drives fixture trees and checks each refusal names its cause. It is a source-tree gate: a green run says the tree matches the reviewed series, never that the volume boots. docs/firmware-acceptance.json now names the probe-free pack used for the next attempt \(FD 68480dad, 9 modules, 14 of 14 SEC guard markers, hardware\_tested false\), the volume inside image f0c44a18; the fdc70a6b, 13fb233b and 7ca3fe22 manifests of the same day stay named in the firmware findings. The design document's open timer question is settled on evidence rather than preference: BonitoPkg, the package onyx.dsc includes, sets USE\_PHYSICAL\_TIMER=0, which SiliciumPkg.dsc.inc turns into ArmGenericTimerVirtCounterLib \(the CNTVCT\_EL0 virtual counter\), no interrupt-number override is needed because the ArmPkg defaults 30 and 27 are the Qualcomm PPIs, and the pre-hand-off panel frames show increasing DEBUG timestamps across sixty modules plus a ten-second Stall in the unable-to-boot path, which a frozen counter could not produce. onyx.dsc therefore keeps the family default and adds no timer override; a log whose timestamps stop changing, or a Stall that returns instantly, is the observation that would reopen it. A second gap was found by reading the call site: BdsEntry reaches PlatformBootManagerAfterConsole\(\) after the driver load options and EfiBootManagerConnectAllDefaultConsoles\(\) but before any ConnectAll, which runs only inside EfiBootManagerBoot\(\), so at the hook every driver is dispatched and no driver is attached to any device. UniXNULib/Config.c finds its configuration through LocateHandleBuffer\(ByProtocol, gEfiSimpleFileSystemProtocolGuid\) and UniXNURamDiskDxe publishes only BlockIo and DevicePath, so without a connection the payload volume would not exist as a filesystem at all and the menu would have started without its own configuration. DeviceBootManagerAfterConsole\(\) now connects the block devices \(and only those - the application's firmware volume is already connected\) before the hand-off and logs the filesystem count that follows, which is the bring-up signal for milestone step 5. New artefacts: FD 13fb233b585b05d08f68f5124a0e737f37561553eb085a61714fccede0d3880d, accepted with 9 modules, 14 of 14 SEC guard markers and 12 ONYX-BOOT ac markers inside the decompressed volume, and the menu image out/onyx-menu-boot.img a4c34dd2e2b97cc087321bcf7ad84d3eeaec2ff878cb1f1b29ce8bd5032f32d5 whose kernel field re-hashes to that FD at shim offset 256. The series still replays byte-identically. None of it has run on hardware. tests/test\_porting\_record.py closes the same loop for the record itself: it runs the shared checker with --base origin/main, the range the workflow uses, so an owned path changed without its area's findings updated fails locally instead of on the remote, and it asserts checker-free that every area has owned paths and every relative evidence file exists. docs/firmware-acceptance.json now holds the manifest of the volume that is actually packed into the next device attempt \(FD 7ca3fe22, 3 MiB, 6 outer and 110 inner FFS files, 9 modules, 14 of 14 SEC guard markers, hardware\_tested false\); the earlier d1ceaae4 manifest stays readable in this record's findings and in docs/TAKEOVER-UEFI.md, and neither is a boot result.
-  docs/bringup/dispatch-window-20261129.json is the pre-registered record of the built-but-unbooted dispatch-window probe: the placement, the FD and image hashes, and the twelve predicted end-to-end times with the module each decodes to. measured stays null until a reading exists, and the prediction table is the falsifier - a time that does not land on a step means the method, not the module, is what is wrong. docs/bringup/ladder.md documents the apply/decode/revert procedure beside the ladder it feeds.
-  docs/bringup/dispatch-gates-20261129.json is the pre-registered record of the second built-but-unbooted probe: the four gate dependencies, the hashes of the FD and the image, and the sixteen readings with the verdict each implies. Its artefacts section records the depex each gate driver actually carries, decoded from the volume rather than from the INF, because the accessible half of this device is the artefact and not the boot.
- scripts/check-fork-handoff.py is the gate a collaborator runs before offering upstream a branch, and it is a diagnostics tool in the strict sense: it reads git history, the patch series and the committed records, and it cannot see hardware. It refuses a branch that does not extend the base ref, a dirty worktree, a rewritten patch, a new patch numbered below the highest existing one, and a bring-up record that carries neither SHA-256 nor schema\_version 1, and it runs the shared record check against the same base. Its output is split into ok, failed and skipped on purpose, because a skipped check is not a pass: without UNIXNU\_HOME the record check cannot run and a pull request may not be merged on that. What it establishes is that a branch is shaped like this repository - nothing about whether the firmware boots.
- docs/bringup/fallback-20261129.json pre-registers the built-but-unbooted fallback: the module identity, the entry paths, the 30 s timeout, the artefact hashes \(FD 91dc3849, image 32124b1c\), the depex decoded from the volume rather than from the INF, and four observations with the reading each implies - including that a featureless grey panel may make the USB timeline, not the log, the deciding observation. tests/test\_uefi\_patch\_series.py gains BdsFallbackTests \(6 cases\): the INF sits before the generic dispatch list, the entry point returns instead of stalling, standing down cancels the timer and both paths share one settled flag, UefiBootManagerLib is absent so the depex stays PCD-only, the tick count is bounded and logged, and 0015 may not re-add DSC wiring an earlier patch already provides - the exact defect its first cut had.
- docs/bringup/fallback-20261129.json also fixes the attempt order for the next session: the fallback image first, because a probe can only describe a failure while this image can succeed, then the gates probe only if no ONYX-FALLBACK line appeared, then the hold-panel image only if the panel went grey before the tick log could be read. Its grey\_screen section states what the question is and what is not established - if BdsDxe never dispatched nothing has cleared the screen and the driver repaints a line every 2 s, but whether the platform SerialPortLib still reaches the panel after whatever turns it grey is exactly what the three deciding readings separate.
- docs/bringup/preboot-20261129.json pre-registers the pre-BDS start: the two core-source facts with their citations, the placement with its neighbours, the artefact hashes \(FD 508146aa, image 6b0e451e\), and four readings with what each implies - including that silence means the dispatch stops earlier than the volume order suggests. tests/test\_uefi\_patch\_series.py gains PreBootTests \(6 cases\): the INF sits directly before GraphicsConsoleDxe and after the console stack, the depex stays TRUE with no protocol of its own, the entry neither timers nor stalls nor dead-loops and cannot start the application twice, a failed start returns instead of halting, the connects happen before the start with their counts, and the patch may not re-add DSC wiring an earlier patch already provides.
- docs/bringup/preboot-20261129.json now records the post-0017 placement \(inner FV 65, neighbours SimpleFbDxe 64 and ButtonsDxe 66\), the four readings including the two GOP cases, and a supersedes note for the 0016 position. tests/test\_uefi\_patch\_series.py PreBootTests reads 0017 hunk instead: the INF must follow the display driver and its \!endif and precede ButtonsDxe, the earlier placement must not survive, and the driver has to report GOP presence and mode.
- docs/bringup/preboot-20261129.json records the post-0018 order \(Fat 39, SimpleFbDxe 64, UniXNURamDiskDxe 65, OnyxPreBootDxe 66\), the payload\_volume rationale, and a new reading: filesystems after connect: 0 with a menu that has no payload names the ramdisk driver without needing a photograph. tests/test\_uefi\_patch\_series.py gains PayloadVolumeBeforeBootTests: the ramdisk INF is added before the boot module and removed from onyx.fdf - two copies would be two FFS files with one FILE\_GUID, and the FDF-only copy is the one dispatch never reaches. tests/test\_firmware\_inputs.py keeps its fixture honest: the gate reads the include list as part of the FDF chain.
- Correction: an earlier sentence here about \`unixnu package --check\` still running names a flag that does not exist - the dry run is \`unixnu package --dry-run\`. board.example is now false, so scripts/check-inputs.py reports board.example as OK instead of an error, and the only remaining non-OK line is the PENDING dts.memory item, which needs the compiled DTB rather than the DTS text. The check-inputs invocation that resolves the OS profile and the arch fragments needs --unixnu with the checkout path; without it those three items report error even though nothing is wrong with the repository.
- docs/bringup/preboot-20261129.json now also carries the official entry point evidence and a corrected reproducibility measurement: \`unixnu firmware --uefi &lt;checkout&gt;\` runs the \[firmware\] preflight and then EDK II, exit 0, and produces FD 14785e103716f9dedb736bee165f009caf56a010dd3284d40fb0d2074f569087 with the same 112 inner FFS files, module order and 14 ONYX-PREBOOT markers as the bound 793be978 while differing in 400 bytes across 50 modules, every one inside a module RSDS CodeView signature. The earlier claim of eight differing bytes in PcdDxe came from an incremental relink rather than a full rebuild, and is corrected in this record and in CONTRIBUTING.
- tests/test\_handoff\_contract.py \(3 cases\) pins the chain 0018 depends on: the SEC entry-argument HOB GUID must equal the one UniXNURamDiskDxe reads \(the comparison was falsified by mutating the driver copy, so it can fail\), SEC must publish that HOB only when HandoffValid, and the driver must take the initrd from /chosen/linux,initrd-start and -end while producing BlockIo and DevicePath. It skips with a named reason when ONYX\_UEFI or UNIXNU\_HOME is absent, which is the state a clean CI checkout is in. docs/bringup/preboot-20261129.json records the whole chain link by link - BootShim keeps x0, SEC validates and publishes, the GUIDs match, the packed runtime-full.dtb carries linux,initrd-start 0xb5921000 and end 0xb7ffeb18, the driver publishes BlockIo, FAT binds and Config.c scans SimpleFileSystem - and states that no link has run on hardware.
- The menu log export was traced to its two halves: AdvancedLogDxe installs a gUniXNUMenuPluginProtocolGuid plugin that QR-encodes the Advanced Logger buffer \(QrEncodeData plus AdvancedLoggerAccessLibGetNextFormattedLine\), and on this board that buffer is empty because DebugLib is BaseDebugLibSerialPort while AdvancedLoggerHdwPortLib is the Null one. AdvancedLoggerHdwPortLib forwards to the platform SerialPortLib \(the framebuffer here\), so switching the pair together - BaseDebugLibAdvancedLogger plus the real hardware port - would keep the panel and fill the buffer; it is deliberately not done before a boot can prove the panel survives. docs/TAKEOVER-UEFI.md corrects the earlier note that called the QR exporter the only reader, and tests/test\_handoff\_contract.py::DebugChannelTests holds the pair together so a half-done switch fails the suite.
- scripts/check-artefacts.py answers the question a bring-up record cannot answer about itself: does every SHA-256 it names exist as a file? It walks docs/bringup/\*.json, collects every 64-hex string wherever it appears, hashes the directories given with --artefacts and reports each hash as backed by a named file or as not present, then prints the counts; --strict turns the second case into a failure. Run against out/ it reports 31 hashes in 6 records, 27 backed by a file, and the four that are not are the inner-FFS, device-tree and one overwritten-FD values, none of which are shelved. It is an existence check, not proof that a hash belongs to the run the prose describes. tests/test\_check\_artefacts.py \(5 cases\) builds a matching and a non-matching record so the tool is shown to be able to say no, and pins the unreadable-record and no-records-at-all failures.
- docs/bringup/preboot-20261129.json records the post-0019 order \(Fat 39, SimpleFbDxe 64, UniXNURamDiskDxe 65, ButtonsDxe 66, OnyxPreBootDxe 67\), the new hashes \(FD 37383e5d, image b78c33a5\) and what it supersedes. tests/test\_uefi\_patch\_series.py gains KeypadBeforeBootTests: the boot module must land below ButtonsDxe with the earlier placement removed, and the payload ramdisk must stay in front of both.
- docs/firmware-acceptance.json was stale - it still described FD 68480dad from an earlier patch endpoint while the record a device attempt is bound to names 37383e5d. It has been regenerated with accept-firmware.py --json against the current volume \(nine required modules, hardware\_tested false\) and now carries a note saying what it does not prove. tests/test\_doc\_consistency.py \(3 cases\) keeps the two documents in step: the manifest FD hash must equal the one in docs/bringup/preboot-20261129.json, every required module must appear exactly once, and the manifest may not claim hardware evidence. The first case was falsified by forcing a wrong hash into the manifest before trusting it.
- docs/bringup/preboot-20261129.json records the retry: FD 19e7be64, image 08fb5f9e, 15 ONYX-PREBOOT markers, and a new pre-registered reading for the case where the policy load is refused and the second attempt succeeds. tests/test\_uefi\_patch\_series.py gains LoadRetryTests \(3 cases\) reading the whole hunk rather than only the added lines: the retry has to follow the policy attempt, the log has to name which attempt was refused, and the free of the PE32 copy has to end up on both paths without a third. The \`disconnected\_after\_boot\` verdict could not separate "the image ran" from "the bootloader restarted the phone", because this board ends in Android either way. scripts/device-ladder.py gains a \`control\` subcommand that closes the gap with a measurement instead of an interpretation: it cold-restarts the bootloader, issues the argumentless \`fastboot reboot\` - the only new verb in the audited allowlist, refused with any trailing argument so it can never name a target - and times how long the phone stays off fastboot before it reappears as Android, writing control-&lt;UTC&gt;.json with record\_kind on\_device\_control, image null, and away\_s beside the sampling resolution. \`boot --control\` re-hashes each control record, refuses a record of another kind instead of comparing a run with itself, and stores the comparison and the control hashes inside the boot record. The comparison subtracts the observed minimum and maximum of the controls, widened by 5 s, from the image away time and yields slower\_than\_control, within\_control\_spread, faster\_than\_control or one of the two nothing-to-subtract codes; it is reported as a timeline difference and never as a stage, because a crash that costs seconds looks like progress. First hardware reading 2026-11-29 03:28Z, one cold-restart control run: left fastboot at 9.061 s, Android at 44.187 s, away\_s 35.126 at a 1.134 s sampling resolution - a single control has no spread and both the record and the run warnings say so. tests/test\_device\_ladder.py is now 67 cases: a control never downloads an image and never reports a pass, the stub makes Android appear on its own call counter so the timing assertions do not depend on host speed, and \`fastboot reboot bootloader\` is in the refusal set. docs/bringup/ladder.md carries the procedure and the reading table. Two further device records were written the same morning: ladder-20261129T041213Z.json \(preboot image 08fb5f9e, left fastboot at 10.687s, back in fastboot at 63.981s, so disconnected\_then\_returned\_to\_fastboot with no Android arrival at all\) and ladder-20261129T041536Z.json \(hold image 50c98a1b, away for the whole 120s window, which is the hold firing rather than a reset\). The same record shows why the comparison needs the Android arrival as one of its two inputs: a run can end in the bootloader instead of Android, and the harness then stores image\_never\_reached\_android rather than inventing a number. docs/bringup/buttonhold-20261129.json is the pre-registration of the next device reading: a painting hold above OnyxPreBootDxe, with FD c21ec635 and image 9a717824, and two readings - a colour means module 67 is reached, light blue means the stop is between SimpleFbDxe at 64 and ButtonsDxe at 66. It is a record of what will be measured and what each outcome implies, written before the boot. docs/bringup/colourreport-20261129.json pre-registers the colour report that patch 0021 adds: the four outcomes and the colour each paints, the unchanged light blue that means the pre-boot module never ran, the FD b99ea42f and image 1270a1e5 they are bound to, and the five readings with what each implies. It exists because the panel log cannot carry this answer - the console driver clears the framebuffer four modules before the hand-off runs - so the report is a colour and the record says which colour means what before any of them has been seen. docs/bringup/aboutstart-20261129.json pre-registers 0022 in the same form - cyan immediately before StartImage, what each remaining colour then means, the FD 093b65b8 and image d9edda37 it is bound to, and four readings. It exists because the first colour report answered half the question: the panel stayed blue while the timeline said the module ran, which is exactly the pair of facts that only a paint before the start can separate. It also states the ambiguity the colour cannot resolve: an unchanged light blue means either the pre-boot module never ran or it ran and StartImage never returned, and only the away-from-fastboot time against the three control runs separates those, because the \~24 s the pre-boot module costs is present only when it ran. The placement was verified against the build FV listing before the boot: OnyxButtonHoldDxe 1ABD9608 sits at offset 0x0048EDC8 and the next file is OnyxPreBootDxe 3A7B1C42 at 0x00494E28, so the hold is really the file directly above the preboot module. Correction recorded the same day: an earlier version of these two sentences called those positions 105 and 106, which were line numbers in Include/DXE.inc rather than module indices - the dispatch list has 90 INF entries and the tail is Fat 37, GraphicsConsoleDxe 58, SimpleFbDxe 64, UniXNURamDiskDxe 65, ButtonsDxe 66, OnyxPreBootDxe 67, so the hold is module 67 of 90.
- docs/bringup/aboutstart-20261129.json now carries the run itself \(ladder-20261129T052855Z.json\): the panel stayed light blue and the timeline was 22.815 s longer than a plain restart, which is the third row of its own pre-registered table. It also carries the conclusion and the next step, so the record states what the reading means and not only what was predicted.
- Patch 0023 adds a per-step colour report inside StartApplication \(volume found = blue, section read = grey, about to start = cyan\) because 0021 and 0022 both stayed light blue while costing about 23 s against a 35 s control range. The readings are pre-registered in docs/bringup/perstep-20261205.json with artefact hashes FD b0621fd8 and image b741a927; nothing here has run on hardware yet.
- The 0024 load-colour image was packaged for the next attempt with its reading table pre-registered in docs/bringup/loadcolour-20261205.json: no colour names the volume scan or the module itself as the stop, blue-only names the section read, blue-then-grey names LoadImage, blue-grey-orange names the policy load call, orange-then-purple proves the policy path refused, and cyan proves a load succeeded with StartImage next. The image binds image e8dc41e8 / FD df364dcf and inherits the 35.126/35.348/36.175 s control range from the three control records.
- The 0023 per-step image has run \(ladder-20261205T103331Z.json\): light blue throughout, no colour at all, away\_s 60.114 against the 35.126/35.348/36.175 s control range, device back in Android. An earlier version of the per-step record claimed grey had appeared and blamed LoadImage; that reading is retracted in docs/bringup/perstep-20261205.json - no photograph or secondary read supported it, and the panel field of the same record contradicted it. What the run establishes: the hand-off ran and cost about 24 s over control, but even the blue paint that sits immediately after FindApplicationVolume never appeared, so the stop is at or before the volume scan, the paint channel itself is dead \(ReportByColour returns silently without GOP\), or the module never dispatched - and 0024's orange, painted before LoadImage\(TRUE\) is even called, is the mark that separates them.
- The 0024 run reading was taken from the operator without a photograph and recorded as no colour with the log ending at GraphicsConsoleDxe; the entry-paint preregistration docs/bringup/entrypaint-20261205.json now carries the reading table for 0025, including the timeline rule away\_s = 60 + 3\*N \(N = completed firmware-volume probes\) and the re-interpretation clause: if white never appears while the +24 s overhead does, the paint channel is dead and every earlier no-colour reading is re-interpreted with the stall steps as the only channel.
- The paint-failure decode rule is pre-registered in docs/bringup/paintcodes-20261205.json: away\_s = 60.05 + scan\_total\(3N + N\(N-1\)/2\) + sum\(paint codes\) + 20 if the module returned. The key branches: 87 s with a visible colour = the module returned and paint works; 87 s with no colour = paints land on a framebuffer nobody displays; 70-74 s = LocateProtocol finds no GOP at this module \(dispatch order differs from the volume order\); 73-80 s = Blt refused; 67-74 s without the window = the module never returned.
- The grey screen is re-interpreted once more, now from source rather than panel readings: GraphicsConsoleDxe first clear is disabled by Mu \(mClearScreen = FALSE, keep the PEI logo seamless\), so the light blue was never a console clear; and the DXE core dead-loops after the unable-to-boot hook. The 30 s window in the hook is the first moment the operator can photograph the log last page - the same page that was being overwritten by the dead loop in every earlier run. Decode table pre-registered in docs/bringup/outcomecodes-20261205.json with four outcome codes plus the 30 s tail.
- The blink probe pre-registration docs/bringup/blinkprobe-20261205.json defines the reading the operator can make without judging a colour: the panel either blinks dark/light grey once per second during the outcome window \(display scan alive\) or stays light blue \(display scan gone\). It also records the recalibrated away model - firmware survival plus a \~35 s reset-to-Android tail - which previous decodes now use.
- The two-region blink pre-registration docs/bringup/tworegions-20261205.json defines the reading: the seconds during which the panel flashes name the scanned region \(0-2 = Display\_Reserved, 3-5 = Display\_Demura, all = both, none = neither and the next probe reads DPU registers\). Also recorded: the 0028 run was the first whose device never returned to Android inside the window, so the no-return itself is now a reading to watch.
- The display-scout pre-registration docs/bringup/displayscout-20261205.json defines the readings: plausible HW\_REV means the SM8 base is right and the SSPP dump names the scanout buffer; 0xFFFFFFFF means wrong base \(next candidate 0x05E00000, the SM6xx family base\); missing scout lines mean the visible window closed earlier; a hang at the scout is wrong-base evidence.
- The 0030 reading closes the loop on the hang taxonomy: a fault BEFORE UniXNU \(watchdog armed\) resets into Android in \~22 s with a black panel, while a fault AFTER SetWatchdogTimer\(0\) \(0028/0029\) hangs forever - the reset-versus-no-return difference now dates the hang. The scout approach itself stays valid; only the base was wrong. Next: read the live device tree over adb \(/proc/device-tree/soc/mdss@\*/reg\) instead of guessing a base from sibling platforms.
- docs/bringup/gdsc-probe-20261206.json pre-registers 0031 before any boot: the two GDSCR reads are safe because the Linux clock driver reads them with the domain collapsed at probe time; the GDSC-ON branch stalls 20 s and the OFF branch 8 s, so away\_s decodes the branch even with a dead panel - a reset at the 60.05 s baseline shape means the GDSCR read itself faulted \(display island deeper off than assumed\), about 80 s means GDSC ON and the MDSS dump ran, about 68 s means GDSC OFF. It also records the command-mode panel evidence from the stock dtbo \(nt37801 amoled cmd mode with DSC\) and why a persistent grey is panel GRAM self-refresh rather than a buffer the firmware writes. The record keeps the no-flash rule and binds every reading to the packed image hash before the attempt. docs/bringup/gdsc-uncollapse-20261206.json pre-registers 0032 the same way: the SW\_COLLAPSE clear is safe in every register state \(the kernel writes it for votable domains at probe\), the 2000 us poll is bounded, a rail-held domain is the 8 s branch with MDSS untouched, a dump path is the 20 s branch, and a cut at the scout is the \~57 s reading naming either the GDSCR read or an MDSS read despite a reported POWER\_ON; it also states the boundary honestly - a rail-held reading is a limit of this checkout \(no RPMh\), not a solved step.
- docs/bringup/display-power-notes-20261206.md collects the offline display-power research made while the phone is down \(no device run, no new boot claim\): the stock dtbo declares the panel dsi\_cmd\_mode so a grey panel can persist with the DPU dead; DisplayReEnablerDxe's EFI\_DISPLAY\_POWER\_PROTOCOL has no publisher in this tree \(the bootloader's UEFI is gone at handoff\) and there is no RPMh support, so re-powering depends on the GDSCR being the only thing off; the DT gives the full power chain \(mmcx for MDSS, GDSCRs at 0xAF09000/0xAF0B000 inside the DISP\_CC block 0031 maps, DSI ctrl at 0xAE94000 with vdda-1p2, PHYs at 0xAE95500/0xAE97500 with vdda-0p9, seven SSPP pipe offsets\); Display\_Reserved values are per-device \(peridot 0xE3940000 vs onyx 0xFC800000\) and the 2026-11-29 visible-log boots prove the onyx value was scanned at least once; per the note, a GDSC-ON reading leads to repointing the menu at the dump address and a GDSC-OFF reading leads to local display power bring-up \(GDSCR SW\_COLLAPSE clear, disp\_cc clocks, DPU pipeline, one frame to the already-initialized panel\). The notes were amended the same day with the minimal GDSC-OFF fix to try first \(candidate 0032\): ABL's exit typically collapses the domain with the pipeline, clocks and PHY programming intact, so clearing SW\_COLLAPSE \(0x0AF09000 bit 0\), polling POWER\_ON \(bit 31\) and only then touching MDSS may restore the live DPU with no clock or DSI work; the SSPP dump also carries the geometry \(SRC\_SIZE at pipe+0x00, SRC\_YSTRIDE at pipe+0x10\) for the PcdFrameBuffer repoint, replacing the 1280x2772 guess with the panel's real 1220x2712; a GDSCR that never rises means the mmcx rail holds the domain and this checkout has no RPMh to raise it. The 0032 bit layout is now verified against upstream Linux drivers/clk/qcom/gdsc.c rather than remembered: PWR\_ON\_MASK=BIT\(31\) and SW\_COLLAPSE\_MASK=BIT\(0\) as assumed, HW\_CONTROL=BIT\(1\)/SW\_OVERRIDE=BIT\(2\), CFG\_GDSCR at +0x4 for POLL\_CFG\_GDSCR domains only \(the stock DT gdsc nodes carry no such flag\); the kernel enable sequence adds RETAIN\_MEM\|RETAIN\_PERIPH CXC writes whose offsets live in kernel clock tables \(not the DT\) and an interconnect/parent-supply vote \(the stock DT nodes carry parent-supply\) - both unavailable here, so the minimal patch stays at SW\_COLLAPSE clear plus a 2000 us status poll, treating retained register content as likely because the panel was still displaying when 0030 faulted.
- RETRACTED interpretation from ce93bc8: 0031 image 1e4500eb was absent from fastboot for the final 119.372 s of the 130.083 s observation window \(107 samples\); away\_s and android\_s are null. The operator reported grey with no flicker. These observations do not prove scout dispatch, successful GDSCR/MDSS accesses, exclusion of SError, menu entry or a disabled watchdog. The raw ladder record is unchanged. docs/bringup/gdsc-observation-review-20261206.json binds its SHA-256 and the extracted FD hash, preserves the original predictions, and classifies the branch result as inconclusive. Constant grey under unmeasured 0032 cannot uniquely identify a rail fault. Timing codes need an independently observed terminal action; later application behaviour must not decide their readability.
- Two reset-delimited probe images were built and pre-registered while the phone was down \(no device run\): docs/bringup/scout-control-20261206.json \(no-MMIO scout-position control, 6 s stall, then ResetSystem\(EfiResetCold\); FD 7bb8e1a6, image 32e14a3f\) and docs/bringup/scout-reset-20261206.json \(0032 semantics - GDSCR gate, conditional SW\_COLLAPSE clear, SSPP dump - with 14 s rail-held and 26 s dump-path codes and every exit path ending in the same explicit reset; FD b12d67c5, image ab9523b7\). The control isolates the reset mechanism the 0031 observation review found missing: only a control reading inside its predicted band calibrates the reset tail, and only then are the probe rows decodable. Both were built from probe trees - the scout driver edited in place and restored byte-for-byte \(sha256 59da29fe\), the series endpoint re-verified with check-firmware-inputs --require-uefi \(27 files match\) - so neither image is produced by the reviewed series, and neither has run on hardware.
- The reset-delimited control ran and FAILED to calibrate the channel \(ladder-20261206T055323Z.json, image 32e14a3f\): the board left fastboot at +10.766 s and never returned within the 130.083 s window \(107 samples, away\_s null\); the operator confirmed a constant grey panel. This is the control's own third predicted row - ResetSystem is unavailable or ineffective here. The mechanism is identified in source: onyx.dsc links ArmPkg/Library/ArmPsciResetSystemLib as ResetSystemLib \(line 211-212\), so EfiResetCold is a PSCI SYSTEM\_RESET SMC; a CPU hung inside that call would have been watchdog-reset within the window \(the 0030 fault shape proves the armed watchdog resets \~22 s after a scout-time fault\), so the measured no-return means the SMC returned without resetting and the boot continued \(60 s fallback stall, dispatch, menu, watchdog disabled, hang\). The explicit-reset timing channel is dead by construction. The working terminal action at scout time is the armed watchdog itself: a deliberate hang or fault before the application runs resets to Android \(\~22 s survival plus the \~35 s tail\), which 0030 already demonstrated. Replacement probes with watchdog-delimited stalls are being built; the failed control image stays hash-bound in its preregistration.
- Replacement probes with watchdog-delimited outcomes were built and pre-registered while the phone was hung \(no device run\): docs/bringup/scout-control2-20261206.json \(no-MMIO control v2: 6 s stall then CpuDeadLoop, FD fb751126, image 6b16208e\) and docs/bringup/scout-reset2-20261206.json \(GDSC scout v4: 0032 MMIO semantics with 15 s delays before the MDSS HW\_REV probe and after the dump, CpuDeadLoop terminals, FD ef661226, image b8af4003\). The armed watchdog is the terminal action the failed ResetSystem control showed we have: a deliberate hang or fault at scout time resets to Android, so the rows - about 57-64 s GDSCR-read fault, about 72-79 s MDSS unreachable despite DISP\_CC up, about 87-94 s dump ran, plus the control's dispatch/tail calibration - map one-to-one into away\_s. Both probe trees were restored byte-for-byte and the endpoint re-verified \(27 files match\). Neither image has run on hardware; the control v2 must boot first and only its in-band return makes the probe rows decodable.
- Control v2 ran and measured its second row \(ladder-20261206T060841Z.json, image 6b16208e\): a CpuDeadLoop at the scout position does not return within the 130.308 s window \(107 samples, away\_s null\); the operator restarted the board manually, so no watchdog self-return was observed. This narrows the terminal-behaviour model to three measured facts, now recorded in README: an SError at scout time resets at \~57 s away \(0030\); ResetSystem\(EfiResetCold\) is a no-op here \(ArmPsciResetSystemLib, PSCI SMC returns without resetting - the first control run\); and a dead loop at scout time does not return inside the standard ladder window. Consequently scout-reset2's dead-loop rows are retired \(its interpretation\_amendment narrows the table\): the roughly 87-94 s dump row is not host-observable in the standard window, and a no-return means 'MMIO survived through the dump' or 'the driver never dispatched' - the 0030 fault run makes the latter unlikely but not excluded. The two SError-backed rows \(\~57-64 s GDSCR-read fault, \~72-79 s GDSCR-ok with the MDSS read faulting\) remain the decodable readings, and the panel channel is unchanged \(text or menu appearing means the DPU pushes; constant grey is inconclusive\). README's status section now carries the three-fact terminal model.
- GDSC scout v4 ran and measured the no-return row \(ladder-20261206T063059Z.json, image b8af4003\): left fastboot at +10.954 s, no return within the 130.308 s window \(107 samples\). Neither SError-backed row fired - the GDSCR read did not fault, and, if the driver dispatched, the MDSS HW\_REV read and the SSPP dump survived, so DISP\_CC and MDSS are both readable and the display island is up \(whether the GDSC was already on or the un-collapse restored it\). The grey persisting would then mean the DPU is not pushing the framebuffer the firmware writes; the SSPP values that name the scanout buffer were lost with the dead loop because the panel channel did not carry them. The run does not separate a dispatch failure from a surviving dump, and the scanout address is unknown. README \(both languages\) now carries the full patch table through 0032.
- Patch 0033 fixes what the scout printed, not what it did: the pipe geometry and the GDSC addresses were already the device's own after 0031, but the register window was anonymous and the offsets 0030 inherited \(0x80..0x94\) were never checked against a register table. 0033 quotes the offsets from the Linux DPU driver, prints eight named registers per pipe \(63 lines instead of 112\), decodes SRC\_SIZE as width x height so a dead base reads IMPLAUSIBLE instead of as four quiet zeros, and marks SRC0\_ADDR only inside DRAM. This matters to the panel channel specifically: the previous reading lost the dump because nothing carried it to an observer, and a shorter, self-describing dump is the cheapest way to change that without a new log transport. Not compiled here - no Mu-Silicium checkout in this repository - and not run on hardware.

### 完成条件 {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### 当前范围 {#diagnostics-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#diagnostics-next_action}

- The display island is measured reachable \(v4 no-return row: GDSCR and MDSS reads survived\). The next reading must carry the SSPP dump output to an observer: either a panel-visible dump \(slower text cadence, longer stall, or a boot that keeps the island and waits on a key\) or a host channel. Until the scanout buffer is named, do not repoint the menu framebuffer; a no-return row no longer adds information without a new observable. Keep raw ladder records unchanged and attach interpretation separately.

### 证据 {#diagnostics-evidence}

- `source`: [Reviews the hash-bound 0031 raw capture; power state and branch progress remain inconclusive. Retracts the unsupported ce93bc8 interpretation.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/docs/bringup/gdsc-observation-review-20261206.json)

## ios16-profile {#ios16-profile}

`planned`

组件: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### 硬件与依赖 {#ios16-profile-inputs}

- The iOS 16.5.1 \(20F75\) restore image for iPhone10,6 as the userland and kernel source, and the ONYX factory archives OS4.0.4.0.XOLCNXM / OS4.0.2.0.XOLMIXM for boot-header, dtbo and partition facts. Neither archive is committed; both are read by scripts in this repository.

### 配置 {#ios16-profile-configuration}

- board.toml selects ios-16.5.1-20F75 with configs/onyx\_ios16\_defconfig and chip\_id 32789; the profile lives in profiles/os/ios-16.5.1-20F75 and is installed into the UniXNU checkout by scripts/install-os-profile.py because UniXNU reads profiles only from its own tree. The defconfig is identical to onyx\_defconfig on purpose: the kernel generation is an OS-profile and patch-series property, not a board fragment.

### 操作步骤 {#ios16-profile-procedure}

- Run scripts/read-ipsw-inputs.py against 20F75 and scripts/inspect-stock-images.py against the factory images \(both read-only\), install the profile with --check first, then resolve it with unixnu defconfig/status. Treat a REQUIRED\_ token as a stop, not as a placeholder to be guessed past.

### 开发经验 {#ios16-profile-findings}

- The iOS 16 target is a kernel-generation change, not a profile override: upstream ships only XNU 10063.141.1 and 12377 profiles, so the 56-patch arch xnu series, the 59 patches in UniXNU/patches/xnu and the two XnuPrelink prelink patches are all written against a kernel iOS 16 does not contain. The profile records that gap instead of hiding it: xnu\_version, xnu\_revision, driverkit\_tag, trustcache\_tag, abi, ipsw.url, prelink kernel/slide/early\_security\_init, payload.text\_fixups, adt product-id and the root volume UUID are REQUIRED\_ tokens, and scripts/install-os-profile.py prints them.
- Values that the IPSW itself decides are filled and reproducible: device class d22ap, ApBoardID 6, ApChipID 0x8015 \(32789\), kernelcache.release.iphone10b 18,180,996 bytes sha256 76dcad519bc725d5fa2621b89fa4f1cba298f785cee9b8d52c1c820f1039db02, DeviceTree.d22ap.im4p sha256 51e7e42b74fb5e4cf5c7c1eed30b3d79ec829edfe8c0884c2e7839ddf62a4853, StaticTrustCache sha256 4cc45f38b03cad48802ab2e0f5bdc5f8f9e87a6d4880d3ee9e3bf0eb1a3e71bc, Cryptex1,SystemTrustCache sha256 a6be7b4d14eedd1c7940fa15fa3f06ec77aeecd11ba9e64a971bcd6e5fffde05, and the two disk images' sha256. inputs/ios16-ipsw.json is the machine-readable copy.
- The iPhone10,x choice is forced by the page-table work this tree actually has: A11 \(T8015\) has an arm64 kernel, so profiles/arch/arm64 applies; A12 and later need profiles/arch/arm64e plus the arm64e OS work, which no profile in this tree provides for iOS 16. iPhone10,3 and iPhone10,6 share chip id 0x8015 and are separated only by ApBoardID \(0x0E vs 0x06\), so the identity had to be pinned explicitly rather than by product string.
- board.toml now pins chip\_id 32789. The baseline pinned 207 while pointing at an iPadOS profile. This value decides the AKS identity the after-boot userland sees, so it is recorded as a change that must be confirmed on hardware before any AKS result is treated as evidence.
- Factory-image facts measured for the boot path: boot.img is header v4 with header\_size 1584, kernel\_size 36,801,024, ramdisk\_size 0, an empty cmdline, and a kernel section that is a PE32+ AA64 image starting at +2512 \(0x9D0\) - not a bare arm64 Image, so a packer that assumes the section begins with this kernel's Image header reads padding as text\_offset. dtbo.img carries exactly one DTB entry \(total 440,541 bytes, page 4096\), so no board-id selection happens at boot. init\_boot carries a 2,588,412-byte LZ4 ramdisk and vendor\_boot is VNDRBOOT v4. docs/STOCK-IMAGE-FACTS.md holds the readable form and docs/inputs/stock-images.json the raw one.
- The STOCK-IMAGE-FACTS implication for the baseline's text\_offset finding is unchanged and now cross-checked against the shipped image rather than remembered: the stock boot\_a value is 0, the onyx ABL adds the field to the jump address, and scripts/make-menu-image.py must keep zeroing it after the packer verifies its own output.
- The kernel identity was measured, not assumed, and the measurement replaced the first draft: 20F75 is Darwin 22.5.0 with xnu-8796.122.5 \(banner in kernelcache.release.iphone10b\), not the 8792/22.6.0 a release-table guess gives. scripts/im4p.py decodes the IM4P container and its LZFSE payload through macOS libcompression or the lzfse module; scripts/read-xnu-facts.py then reads the \_\_PRELINK\_INFO segment and pins the kext ABI from the 753 prelinked entries: IOHIDFamily 2.0.0, IOGPUFamily 65.40.15, IOMobileGraphicsFamily 343.0.0. Upstream's 17.7.11 values \(IOHIDFamily-2031.120.4 among them\) describe a different kernel and were not carried over.
- No step of this area has produced a bootable artifact. The 8796 patch series does not exist yet, so kernel, payload and userdata cannot be built for iOS 16; every build path stops at the failed-closed REQUIRED\_ tokens, which is the intended gate.

### 完成条件 {#ios16-profile-completion}

- The profile resolves with every REQUIRED\_ value replaced by a measured input, the 8796 patch series applies and the kernel builds for iOS 16, and the iOS 16 userdata windows are produced from the pinned IPSW. Boot results are reported separately and are not claimed here.

### 当前范围 {#ios16-profile-limits}

- Nothing here was built or run as firmware: no 8796 kernel, no payload, no userdata, no image. The prelink roots list is carried over from the 17.7.11 profile as a starting point and is explicitly not evidence for 8796. The MDSS base in the firmware series was the value a 2026-12-06 SError falsified; the running device has since been read \(docs/DEVICE-FACTS.md\) and dts/onyx-bringup.dts now carries the measured DRAM windows, but no firmware has been built from any of it.

### 下一步 {#ios16-profile-next_action}

- Land the sm8735 SoC repository so feeds.toml stops resolving a local stub, collect the device-tree and DRAM facts from the phone in Android, then port the 8796 series starting with the two prelink patches. Storage \(UFS\) comes before any userdata work, because iOS 16 cannot be seeded without a block device.

### 证据 {#ios16-profile-evidence}

- `source`: [Records why iOS 16 needs its own profile, the measured IPSW values, the eleven REQUIRED\_ inputs and the rebase scale.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/docs/IOS16-PROFILE.md)
- `source`: [Records the boot header, kernel payload type, dtbo layout and text\_offset facts read from the factory archives.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/docs/STOCK-IMAGE-FACTS.md)
- `source`: [Records the eight porting steps as they stand on this board and the ordered next actions.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/docs/PORT-PLAN.md)

## offline-selfcheck {#offline-selfcheck}

`implemented`

组件: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### 硬件与依赖 {#offline-selfcheck-inputs}

- The local iOS 16.5.1 \(20F75\) restore image and the two ONYX factory packages, all read-only, plus a UniXNU checkout for the resolution checks. Absent inputs turn into SKIP, never into a PASS.

### 配置 {#offline-selfcheck-configuration}

- scripts/selfcheck.py recomputes every number the repository pins and compares: the profile's disk-image hashes and build identity against the IPSW, the kernel banner and the three kext ABI revisions against the kernelcache, the boot header and dtbo geometry against each factory package, and the board/profile consistency against a real unixnu defconfig plus status run. Its exit code is the FAIL count.

### 操作步骤 {#offline-selfcheck-procedure}

- Run scripts/selfcheck.py \(with the lzfse module in a venv for the two decoding checks\) before touching the device, and again after any pin change. docs/SELFCHECK.md records what each check verifies and what it deliberately does not.

### 开发经验 {#offline-selfcheck-findings}

- The check caught two real defects in its own first run: the defconfig lookup used a .config suffix the board does not use, and the ABI comparison matched short family names against bundle ids, which reported all three revisions as missing. Both were fixed in the checker, not by editing the recorded values.
- The two factory packages do not carry the same dtbo: OS4.0.4.0.XOLCNXM has 440,541 bytes, OS4.0.2.0.XOLMIXM has 440,332, both with a single entry. A single recording would have made the check pass on one package and fail on the other, so each package has its own recording under docs/inputs/ and the comparison is keyed on the package name.
- The DeviceTree member decodes to 186,040 bytes that begin with 15 00 00 00, not the FDT magic d00dfeed: it is iBoot's own property table. Decoding it is enough to extract, not yet enough to read the ADT product values, which stays on the REQUIRED list.

### 完成条件 {#offline-selfcheck-completion}

- Every check reports PASS or an explained SKIP, and a deliberately corrupted pin makes the matching check FAIL. The latter was exercised while fixing the checker: a recorded dtbo total\_size of 440541 against the global package produced exactly that FAIL.

### 当前范围 {#offline-selfcheck-limits}

- A passing selfcheck means the repository is internally consistent with the local inputs; it says nothing about whether any image boots, and it cannot cover the facts that only the phone can supply \(MDSS registers, DRAM windows, storage instance, i2c population\).

### 下一步 {#offline-selfcheck-next_action}

- Keep the check green while the 8796 patch series lands: add a check for the applied-series length once patches exist, and let the device-facts check flip from SKIP to PASS after scripts/collect-device-facts.sh has run.

### 证据 {#offline-selfcheck-evidence}

- `source`: [Records the last run, each check's source of truth and the two mismatches it caught.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/docs/SELFCHECK.md)
- `source`: [Machine-readable result of that run: 10 pass, 0 fail, 1 skip, 1 info.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/docs/inputs/selfcheck.json)

## device-facts {#device-facts}

`implemented`

组件: `ArmDTPlatform`, `ArmCpu`, `XnuPrelink`, `DarwinBoot`.

### 硬件与依赖 {#device-facts-inputs}

- The device itself in Android, root via KernelSU, read-only: getprop, uname, /proc/cmdline, /proc/device-tree, /proc/iomem, /sys/class/drm, /sys/bus/i2c, /dev/block/by-name, the UFS device descriptor and dmesg. Nothing is written and no partition is touched.

### 配置 {#device-facts-configuration}

- scripts/collect-device-facts.sh pulls the tree and the node dumps; scripts/dt2dts.py turns the 27,696-node /proc/device-tree back into DTS, because dtc is not on the phone and was not on this host either until it was installed; scripts/read-device-facts.py decodes the result into facts.json, honouring each node's parent \#address-cells/\#size-cells. scripts/selfcheck.py then compares dts/onyx-bringup.dts against facts.json and compiles it with dtc.

### 操作步骤 {#device-facts-procedure}

- Plug the phone in, accept the host key, run the collector once, then the two host scripts, then selfcheck. A dump is kept per UTC timestamp so two runs can be diffed instead of overwritten.

### 开发经验 {#device-facts-findings}

- DRAM is one memory node with 21 non-zero windows totalling 15.235 GiB on a 16 GB part, starting at 0x81300000 rather than 0x80000000 and spanning above 4 GiB \(0xA\_00000000 plus 8 GiB, 0x8\_C0000000 plus 5 GiB\). An early phys handler assuming 32-bit addresses would drop most of the RAM, and a handler assuming one contiguous range would drop the rest. The board DTS placeholder reg = &lt;0 0 0 0&gt; is replaced by these windows and the selfcheck re-derives them from facts.json and from a dtc round-trip.
- The display base the baseline pinned, 0x0AE00000, is the MDP block \(mdp\_phys, 0x93800 bytes\). DSI0 is at 0xAE94000, its PHY at 0xAE95000, the PLL at 0xAE95500 and DISP\_CC at 0xAF0F000. Reading MDP as DSI is a direct explanation for the earlier SError, and the port now records the real split.
- The panel that actually probes is qcom,mdss\_dsi\_o10u\_42\_02\_0a\_dsc\_vid and its type is dsi\_video\_mode, not the command mode with self-refresh that the baseline documentation assumed. 1280x2772 at 120 Hz \(dfps 120/90/60/30\), pixel clock 1,110,990,000, DSC 10 bpc / 8 bpp with 640x12 slices, HDR enabled, cell id AHC551P0DAAE4. Video mode means continuous scanout with a fixed bandwidth cost and no TE-interrupt dependency.
- Storage is UFS 4.1 \(specification\_version 0x0410, Samsung 0x01AD, 6 LUNs, queue depth 64, MCQ present\) behind ufshcd-qcom at 1d84000.ufshc with the qmp-v4-niobe PHY. xnu has no UFS 4.x host driver, so storage stays behind the RAM-disk path rather than in front of it.
- The partition table is not the factory one: darwin, darwin\_var and darwin\_nvram already exist \(sda35 16 GiB, sda36, sda37\) from the earlier attempt. Any rollback plan has to start by admitting the table was already modified.
- Touch is Novatek NVT-ts-spi on QUP SE 0xA90000 in SPI mode and enabled; the st,fts node on the same SE in i2c mode is disabled, so an iOS-side touch driver faces the Novatek SPI protocol, not i2c. Wi-Fi/BT is WCN7750 over PCIe, GPU is Adreno 825.

### 完成条件 {#device-facts-completion}

- The dump exists, facts.json is derived from it alone, and the board DTS matches it under both a textual comparison and a dtc compile round-trip.

### 当前范围 {#device-facts-limits}

- This is what a booted Android kernel reports. It does not answer which firmware base \(655 or 681\) the bootloader picks, what CPU0's MPIDR is, how UFS LUNs map to the iOS partition plan, or any iOS-side fact such as the prelink slide. Nothing in this area has been booted.

### 下一步 {#device-facts-next_action}

- Write the prelink and phys-map work against the 21 measured windows, decide the UFS LUN placement for the iOS windows, and keep dtc in the check path so the memory node cannot drift back into a placeholder.

### 证据 {#device-facts-evidence}

- `source`: [Readable form of every measured value, with the three corrections it forced.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/docs/DEVICE-FACTS.md)
- `source`: [Machine-readable dump: identity, 21 DRAM windows, display map, panel timings, UFS and the darwin slot.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/inputs/device-facts/20261223T231855Z/facts.json)
- `device`: [Read on onyx in Android 15 \(OS4.0.3.1.XOLCN\) over adb, root, read-only. device-facts PASS: 21 DRAM windows, panel dsi\_video\_mode, darwin slot yes; a deliberately corrupted window makes it FAIL with the exact index.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/inputs/device-facts/20261223T231855Z/SUMMARY.txt)
  Command: <code>scripts/collect-device-facts.sh; scripts/dt2dts.py; scripts/read-device-facts.py; python3 scripts/selfcheck.py</code>. Revision: `6bee52e7ef4c7ad69996f417d7fc6d1b47ab2cdb`.

## rebase-8796 {#rebase-8796}

`host-verified`

组件: `XnuPrelink`, `DarwinBoot`, `ArmCpu`, `ArmDTPlatform`.

### 硬件与依赖 {#rebase-8796-inputs}

- The pristine XNU tag the build has to start from. It cannot be the shipped version: apple-oss-distributions publishes xnu-8796.101.5, .121.2 and .141.3 only, and git/refs/tags/xnu-8796.122.5 answers 404. 8796.121.2 \(same 121 branch, three minor revisions earlier\) was fetched from codeload and used as the measurement base.

### 配置 {#rebase-8796-configuration}

- scripts/try-series.sh applies the arch series the way the framework does - sequential, strict git apply, each success committed - and records per-patch OK or REJECTED. scripts/series-report.py classifies a patch against a clean tree as clean, fuzz, partial or missing so a rejection can be told apart from a rewrite. Neither script writes to the tree.

### 操作步骤 {#rebase-8796-procedure}

- Fetch the tag, git init and commit it pristine, run try-series.sh, then retry the rejected entries with GNU patch -F3 on the resulting tree and read the offset/fuzz counts. A patch that lands with fuzz still needs review, and a patch whose context is gone needs the 8796 code read before it is rewritten.

### 开发经验 {#rebase-8796-findings}

- 44 of the 56 arch patches apply to 8796.121.2 under strict git apply. One more \(apple-only-cpu-tunables\) applies under GNU patch with no fuzz and no offset, so the gap there is whitespace or line endings, not content. That leaves 11 that need work, not 56.
- Five of the 11 are cheap: their expected context is still present in the 8796 file \(makedefs/MakeInc.kernel line 144, osfmk/kern/zalloc.c 6039/6072, EXTERNAL\_HEADERS/CoreEntitlements/CoreEntitlements.h line 5, config/MASTER line 321\) and only the neighbouring lines moved.
- Four of the 11 land on bsd/kern/kern\_exec.c and the expected context is gone: iOS 16.4 onwards reworked exec and AMFI, while the series was written against the 10063 exec path. This, not the patch count, is the real cost of the rebase.
- zzx-pmap-sync-64bit-pa targets osfmk/arm64/sptm/pmap/pmap.c, a layout 10063 introduced; 8796 still has osfmk/arm/pmap/pmap.c. Every patch written against the SPTM split needs a path and probably a semantic change before it applies here.
- The profile's xnu\_version stays 8796.122.5 because that is what the shipped kernelcache says. The build has to reach the kernel source a different way - local.toml.example now shows the local-tree override - rather than editing the measured value to match a fetchable tag.
- published-freezer-condition.patch does not apply to any 12377 tag either. Its removed line reads "\(XNU\_TARGET\_OS\_IOS &amp;&amp; \|\| XNU\_TARGET\_OS\_WATCH" while 12377.1.9, .81.4, .101.15 and .121.6 all read "\(XNU\_TARGET\_OS\_IOS &amp;&amp; \!XNU\_TARGET\_OS\_XR\) \|\| XNU\_TARGET\_OS\_WATCH", so that patch is a typo, not a generation gap.
- A green series is not a compiling kernel. offline-pgz-alignment-probe calls zone\_id\_require\_aligned\(\), which 8796 does not define \(it has zone\_id\_require only\), and once offline-owner-systemos-mount was rejected the native-air-init patch referenced init\_envp, which nothing declared. Both applied cleanly because a patch that only adds code is not checked against what it calls.

### 完成条件 {#rebase-8796-completion}

- Both halves are done. After rewriting ten patches \(patches/xnu-8796/\) all 56 arch entries apply to 8796.121.2, one commit each. The build then reaches the kernel: after twelve further toolchain layers and three source patches the macOS-only host \(Command Line Tools plus a trimmed Xcode bundle, no KDK, no Linux cross toolchain\) produces mach.release.bcm2837, 9,035,376 bytes, Mach-O 64-bit executable arm64, NOUNDEFS\|PIE, 45,139 symbols unstripped, and make all exits 0. The artifact sits in builds/RELEASE\_ARM64\_BCM2837/ with its sha256 and measured segment map. Corrected 2026-12-24 \(v2\): the artifact first shipped here was the 08:47 snapshot, which does not export \_kalloc\_sparse\_prelink\_index\_version, so kits/XnuPrelink refuses it outright; builds/ now carries the 08:50 link that the prelink actually consumed, MANIFEST.txt says why, and scripts/selfcheck.py walks the dyld export trie to keep that from recurring. What it is not: bootable. The eight \_\_PRELINK\_\*/\_\_PLK\_\* segments are zero-sized because MACHINE\_CONFIGS=BCM2837 carries no prelink roots, so the 753 prelinked kexts of the shipped 20F75 kernelcache are not inside it, and no image has been booted.

### 当前范围 {#rebase-8796-limits}

- Applying is not building, and this pass proved it three times over: 56 of 56 applied cleanly, then offline-pgz-alignment-probe and offline-owner-systemos-mount compiled badly, then the public drop turned out to be missing osfmk/arm64/kpc.c that its own osfmk/conf/files.arm64:94 still lists. Twelve toolchain layers and three source patches later the kernel links, but a green build is still not a boot: BCM2837 is xnu generic arm64 bring-up, it has no prelink roots, so every prelink segment is empty and iOS 16 cannot find its kexts. The measurement base is 8796.121.2, not the shipped 8796.122.5, so a few contexts may differ again. KPC/KPERF is stubbed to kpc\_supported=FALSE because SM8735 has no Apple PMU; CTF segments are absent because the Xcode bundle here has no ctfconvert/ctfmerge. No image was booted, and a DSI panel means a black screen proves nothing on its own.

### 下一步 {#rebase-8796-next_action}

- Build the prelink set: extract the 753 prelinked kexts and their \_\_PRELINK\_INFO property blob from the 20F75 kernelcache, give the machine config the prelink roots it needs, rebuild so \_\_PRELINK\_TEXT and \_\_PRELINK\_INFO stop being zero-sized, then package a boot image. Only after that take it to the device - one fastboot boot, never a flash, with the image bound to the sha256 in builds/RELEASE\_ARM64\_BCM2837/SHA256SUMS.

### 证据 {#rebase-8796-evidence}

- `host`: [56 entries: 44 applied strictly, 12 rejected; the 12 retried with GNU patch -F3 give 1 whitespace-only pass, 10 single-hunk conflicts and 1 SPTM path-generation conflict. Ten rewritten, then 56 of 56.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/docs/inputs/series-8796.json)
  Command: <code>sh scripts/try-series.sh /tmp/rebase/xnu-xnu-8796.121.2 ../UniXNU/profiles/arch/arm64/patches/xnu/series</code>. Revision: `783846b04cbe53d539c289d9645aef3ec59a54e3`.
- `source`: [Readable form of both tables, the tag-availability finding, the dead patch and the ordered fix plan.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/docs/REBASE-8796.md)
- `host`: [make all exit 0 after 27 rounds. mach.release.bcm2837 9,035,376 B sha256 17157c0f3087a2d86c6956659d8369be79164cbdc52f9201e3154a5431a7f669, file reports Mach-O 64-bit executable arm64, \_\_TEXT at 0xfffffff007004000, \_\_PRELINK\_TEXT at 0xfffffff004004000, banner Darwin Kernel Version 22.5.0. All \_\_PRELINK\_\*/\_\_PLK\_\* segments are 0 bytes: a linkable kernel, not a bootable image.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/builds/RELEASE_ARM64_BCM2837/MANIFEST.txt)
  Command: <code>XNU_SRC=/tmp/rebase/xnu-xnu-8796.121.2 sh scripts/build-xnu-8796-macos.sh</code>. Revision: `783846b04cbe53d539c289d9645aef3ec59a54e3`.
- `source`: [The twelve toolchain layers and three source patches, each tied to the error that forced it, plus an explicit list of what still separates this artifact from a boot.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/docs/BUILD-8796.md)

## prelink-8796 {#prelink-8796}

`host-verified`

组件: `XnuPrelink`, `DarwinBoot`, `ArmCpu`.

### 硬件与依赖 {#prelink-8796-inputs}

- The 20F75 kernelcache's own metadata: 239 module entries and the 31 prelink roots the iOS 16.5.1 profile declares. The kexts are Apple's, unmodified; what this area rebuilds is the link between them and a kernel built from source. The early-security-init address comes from the same cache: 20F75's AMFI is stripped, so it is recovered from the module's own stub island and call graph, not from a symbol.

### 配置 {#prelink-8796-configuration}

- scripts/emit-prelink-onyx.py keeps the kit's instruction inventory for every word it can prove is code \(a word is code iff something in its module branches to it, or the module exports it\) and excuses a word only when the module itself proves it is not code. Every excused word is recorded with its address and neighbourhood; a branch that does reach an outside encoding stops the run instead of being excused. It passes one optional early security initializer to the kit, defaulting to the profile's \[kernel.prelink\] early\_security\_init. scripts/audit-prelink-onyx.py never trusts that report: it reopens the emitted image and recomputes ten claims from bytes.

### 操作步骤 {#prelink-8796-procedure}

- Emit against the artifact in builds/, then audit. A FAIL in the audit, or a candidate whose sha256 no longer matches the audit, fails scripts/selfcheck.py \(prelink-candidate\). Both scripts refuse to overwrite silently. The initializer address is re-derivable on any thin kernelcache with scripts/find-early-security-init.py, so the value in profile.toml is checkable rather than remembered.

### 开发经验 {#prelink-8796-findings}

- The first candidate was prelinked against a kernel that had been rebuilt since \(native\_sha256 17157c0f versus the shipped 3a00d15a, a uniform 0x220 of symbol drift\). No flag in the kit's report could show that: every kernel pointer still resolved to exactly one name, just the wrong build's address. Checking the kernel's sha256 against the report is what caught it.
- The 30 components demand 1,835 distinct kernel symbols, and all 1,835 resolve uniquely in this kernel's export table. 65,319 pointer slots are rebound \(41,094 to the kernel, 24,225 to components, 692 of those cross-module\).
- Recursive descent from module entry points covers 101,286 code words. Zero branches and zero ADR/ADRP from that set land in a native kernel segment; 3,894 land in other kexts, 25 in the pools and 22 nowhere \(decoder noise on inline data\). Kernel coupling therefore runs exclusively through the relocated pointer slots, which is the property that makes a rebuilt kernel prelinkable at all.
- The first version of that check reported 148 branches leaving their modules. All of them were inline data decoded as instructions - ASCII \(for example 0x30373130, the string 0710, decodes as ADR\) - and the fix was to stop trusting a scatter of branch targets and to walk code from entry points instead.
- The kit repacks the coalesced pools at shipped-va + slide with the shipped sizes, so the candidate's \_\_PRELINK\_TEXT is at 0xfffffff003dd0000 while the build's own is an empty placeholder at 0xfffffff004004000. Comparing the candidate against the build address rather than against shipped+slide is wrong, and the first geometry check was written that way.
- The early security initializer is not a symbol lookup. AMFI in 20F75 is stripped \(module nsyms = 0\), and the module reaches the kernel through a 235-entry stub island, so a direct search for bl \_mac\_policy\_register finds nothing. Reading the island resolves mac\_policy\_register, exactly one call site leaves through it \(0xfffffff005706fa4\), and the enclosing routine is the only bl target whose descent reaches that call and whose first word is a prologue: 0xfffffff005706c54 \(sub sp, sp, \#0xf0\). The routine builds a mac\_policy\_conf whose name string is Apple Mobile File Integrity before calling mac\_policy\_register, which is what makes the identification semantic rather than positional. Repeating the derivation on 20H392 lands on the same function at the same \_\_TEXT\_EXEC offset 0x8c54.

### 完成条件 {#prelink-8796-completion}

- Candidate builds/xnu-prelink/onyx-candidate-03.macho, 47,149,056 B, sha256 dbaa39437d77745fff097fcfa21a05b81eb7b43d82e3e37b760b0e49c0a9977f: 30 components \(one codeless, com.apple.iokit.IOHIDEventDriver\) plus 7 kernel interfaces, 235,543 in-module PC-relative encodings preserved and one executable byte unchanged, 142 not-code words excused and recorded, and one metadata field added: com.apple.driver.AppleMobileFileIntegrity \_NativePrelinkEarlySecurityInit = 0xfffffff004706c54 \(original 0xfffffff005706c54 slid by -0x1000000\). All ten audit checks pass, and their negative tests fail as they should \(one tampered pointer word trips A4; the older kernel trips A1; an initializer pointing into the middle of a function trips A10 with the word 0xa9017bfd, a post-prologue stp, not an entry frame\).

### 当前范围 {#prelink-8796-limits}

- Symbol level is not layout level. A3-A6 prove that every address and name this image asks for exists in this kernel, at the version it built \(the kpi interfaces all declare 22.5.0 and the banner reads xnu-xnu-8796.121.2\). Nothing here proves struct layout parity between Apple's kexts and a tree built with different flags, and nothing here covers a function reachable only through a pointer, which is why instruction\_relocation\_complete, abi\_qualified, loadable and runtime\_qualified stay false.
- The early security initializer has byte-level evidence only. Its address, its segment attributes and the fact that the emitted word matches the shipped word byte for byte are checked; what happens when AMFI runs that registration routine a second time \(mac\_policy\_register, sysctl\_register\_oid\) is a reading of the code, not an observation. The 8796 form of the patch ignores the return value; the 12377 form only logs it. Only a device can settle it, and no image has been loaded, on the host or on the phone.

### 下一步 {#prelink-8796-next_action}

- Close the pointer-only-function gap by anchoring descent on export addresses and pointer-table targets together. Then fix patches/uefi/0030 with the measured DSI/MDP addresses and package the candidate as something fastboot boot can take. On the first device run look for exactly two things: a panic containing NativePrelink \(the hook rejected its initializer\) and whether the AMFI registration succeeded.

### 证据 {#prelink-8796-evidence}

- `host`: [10 pass / 0 fail. 65,319 pointer slots re-read from the image, 1,835 kernel symbols demanded and all present, 30 \_\_macho\_list entries inside \_\_PRELINK\_TEXT, 119 component segments clear of the kernel, 101,286 code words with 0 references into a native kernel segment, and the AMFI initializer 0xfffffff004706c54 carrying verbatim word 0xd103c3ff at an r-x address.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/docs/inputs/prelink-audit.json)
  Command: <code>.venv/bin/python scripts/audit-prelink-onyx.py</code>. Revision: `11cf8cd1b4b55460256c90985b1bca4fb6a6d0e5`.
- `source`: [What the kit actually does \(repack, rebind, append metadata, never touch code\), the ten checks with their numbers, how the AMFI initializer was derived and cross-checked on a second kernelcache, and the four things that remain unproven with the reason each one cannot be settled offline.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/docs/PRELINK-8796.md)
- `host`: [components 30, codeless 1, roots 31, kernel\_interfaces 7, pointer\_counts kernel 41,094 / component 24,225, extents 119, sparse\_index 30 headers, pc\_relative\_encodings\_preserved 235,543, not\_code\_words\_excused 142, early\_security\_initializers com.apple.driver.AppleMobileFileIntegrity 0xfffffff004706c54, images\_modified false.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/builds/xnu-prelink/onyx-candidate-03.json)
  Command: <code>.venv/bin/python scripts/emit-prelink-onyx.py --kernel builds/RELEASE_ARM64_BCM2837/mach.release.bcm2837 --prelinked /tmp/rebase/kc-20F75.thin --output builds/xnu-prelink/onyx-candidate-03.macho</code>. Revision: `11cf8cd1b4b55460256c90985b1bca4fb6a6d0e5`.
- `host`: [235 stub entries \(208 named\), one mac\_policy\_register stub 0xfffffff00571b488, one call site 0xfffffff005706fa4, one enclosing entry 0xfffffff005706c54 at \_\_TEXT\_EXEC offset 0x8c54; the same derivation on 20H392 gives 0xfffffff005703c54 at the same offset.](https://github.com/CPAht/Unixnu-onyx-ios27/blob/6ecead31ae6ce3130ac04f0eb8124edf1b62b97d/docs/inputs/early-security-init-20F75.json)
  Command: <code>.venv/bin/python scripts/find-early-security-init.py /tmp/rebase/kc-20F75.thin</code>. Revision: `11cf8cd1b4b55460256c90985b1bca4fb6a6d0e5`.

</div>
