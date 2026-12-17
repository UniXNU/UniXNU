# Xiaomi Pad 6S Pro \(aipxu7xs\)

[aipxu7xs/UniXNU-sheng-dnuya](https://github.com/aipxu7xs/UniXNU-sheng-dnuya)

<div v-pre>

Xiaomi Pad 6S Pro 12.4 uses shared SM8550 support and board-owned storage, input, firmware and power integration. This record describes implementation coverage and the evidence required for each milestone.

Source record: [porting.toml](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/porting.toml), `aa2577f27d2542132662e719b155a4cc16d95095`.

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

## Configuration {#configuration}

`implemented`

### Hardware and dependencies {#configuration-inputs}

- SM8550 profile, iPadOS 26.5.2 build 23F84, arm64e sheng\_ipados26\_defconfig and pinned component sources.

### Configuration {#configuration-configuration}

- board.soc\_source = sm8550; board.os\_profile = ipados-26.5.2-23F84; schema\_version = 2.
- The device owns ShengUfs, ShengHidInput, ShengNovatekTouch and ShengPreflight submodules.

### Procedure {#configuration-procedure}

- Read https://unixnu.com/porting/device-repository and https://unixnu.com/porting/records.
- Run ./unixnu defconfig sheng\_ipados26\_defconfig -D ../UniXNU-sheng from UniXNU.
- Run ./unixnu status --json -D ../UniXNU-sheng and review profiles, components, source pins and patch order.

### Development findings {#configuration-findings}

- 2026-11-18 Refreshed translator qualification: exact commit 46e7cc96a284150bdf19b4a6a7890b0a8bc0ef71 and tree 51723fe1c15c48f6d4df2a73f179c193e0f90656 were reconstructed with 7650 files, runtime guard d311542fba86f45cd9db5489d51d7dc3908c3d7b8f30c441a3b7e01eaabd836a and 615 inputs. The env-gated compiles\_here product path was structurally removed; native tests are unchanged. The new workflow pins the tarball digest and resolves a fresh lock in a separate mode; qualification refuses to run until that lock is externally reviewed and supplied as reviewed-Cargo.lock, then uses --locked with exact refreshed focused test names. No old CPU/bridge lock or pass is inherited. Host validation only: native, GPU, bridge and device unqualified.
- 2026-11-18 Exact dependency selection: run44273956747 failed before Mesa at device inputs because the FreeBSD branch advanced 53 commits beyond the unchanged source lock. Fetch the exact locked object into a fresh non-cone sparse repository, verify FETCH\_HEAD and detached HEAD, then retain upstream source-content verification. Existing checkouts are preserved for upstream drift refusal. Local real-Git regression covers moving branch, two dependencies, sparse file, idempotence and preservation of dirty checkouts. Mesa30 and all native/image gates remain unchanged. Native rebuild required; init\_data=false.
- 2026-11-18 Mesa160 partial-clear LRZ lifecycle repair: native run44088802197 exposed the new lrz\_disable\_for\_next\_rp field being unset/unreachable in TuRenderPassState. Add the 30th patch after the unchanged 29-patch LRZ compatibility stack: reset the flag at render-pass begin, preserve it across resumed passes, OR-merge it from secondary command buffers, and consume it when deciding to disable LRZ at tiling end; preserve 185 semantic backports. Host verification covers 24 integration cases, patch round-trip and static C++ logic; this does not qualify full native Mesa. Retain framework and assembled-tree compiler logs. Preserve remote Rust CPU and arm64e bridge qualification support. Dispatch os27 with init\_data=false; device data unchanged.
- 2026-11-17 Mesa160 LRZ compatibility repair: native run44073876448 exposed stale four-argument fdl6\_lrz\_get\_fc\_size callers and lowercase unreachable in C++. Use the upstream LRZ layout initialization migration, relocated below its definition, and existing UNREACHABLE macro. Add the 29th patch after the unchanged 28-patch stack; preserve 185 semantic backports. Host verification covers 27 integration cases and 1152 LRZ layouts with old-source compile negatives; this does not qualify full native Mesa. Retain framework and assembled-tree compiler logs. Preserve remote Rust CPU and arm64e bridge qualification support. Dispatch os27 with init\_data=false; device data unchanged.
- 2026-11-17 Mesa160 dependency compile repair: run44054068229 passed installation, declaration-order repair and prebuild guards but native compilation failed because ir3\_cp.c references IR3\_REG\_SRC\_MODS without its definition. Add the exact source modifier mask dependency after the unchanged 27-patch stack, keeping 185 reviewed semantic backports. Final installer/source/report/profile/plugin/Ninja gates bind the repaired 28-patch stack. Upload explicitly selected hidden compiler logs for complete native diagnostics. Preserve all remote Rust CPU qualification support and ownership; run44050965293 CPU-only success does not prove arm64e, GPU or device behavior. Native full Mesa compilation remains pending until this run succeeds. Dispatch os27 with init\_data=false; device data unchanged.
- 2026-11-17 isolated arm64e translator qualification: CPU run44050965293 passed focused Rust tests and quality gates. Install the same 7471 repaired source files and 587-input guard c555cffe6203fda8081b8c58d0ede96040bb755b3aa7b04b38da91898dc24024 into framework71b8 and AdrenoMetal54c18. Compile fresh with Rust1.98.0 for arm64e-apple-ios using a separate retained bridge Cargo.lock and --locked; reject prebuilt/reuse. Verify archive architecture, source/component hashes, actual lock, toolchain/SDK/fixtures and post-build provenance. This standalone run qualifies compilation only; plugin linkage, GPU and real device remain pending, and no device data is changed.
- 2026-11-17 Mesa160 native compile repair: run44047210941 stopped in two C translation units because instr-a3xx.h used is\_cat2\_float/is\_cat3\_float before their static definitions. Add the separate byte-identical is\_sat\_compatible relocation patch ac2da522fe17c1bc2576f44ef130b6b0daad51f24400b9bdedb89e9d28caa15b after compound160, preserving 185 reviewed semantic backports across 27 patch files. Strict full-header C99 reproduces the old failure and accepts corrected source with no diagnostics. Repair cache migration uses isolated Git staging and exact full-stack reverse verification; installer, source/report/compiler profile/plugin identity gates bind the corrected header. Preserve remote Rust workflow and records, canonical component pins and data. Native full Mesa compile, GPU and device boot remain pending. Dispatch os27 with init\_data=false.
- 2026-11-17 Rust native retry after run44042020871: native fmt, API, refusals, rustdoc and focused groups410/412 passed; Clippy and runtime test compilation failed E0369 because libc::qos\_class\_t has no PartialEq. Replace only class equality with matches\!\(class, Q::QOS\_CLASS\_UNSPECIFIED\); preserve the native test module byte-for-byte and all QoS routing. Full 7471-file reconstruction and 587-input runtime guard c555cffe6203fda8081b8c58d0ede96040bb755b3aa7b04b38da91898dc24024 pass host validation. Runtime2164260914, semantics2164260913, format522 and actual Cargo.lock SHA7237887fd27a6b44b1816c0ee5b73496b1ea6e699c978b081ab790af4c4b85b4 remain fixed; all native groups rerun with --locked, no-fail-fast and strict nextest summaries. Native requalification pending; GPU, Adreno, iPadOS bridge and hardware unqualified.
- 2026-11-17 Mesa160 native build candidate: preserve reviewed framework and 8b9+0053 translator pins; add compound160 SHA923317663d2da2d2069da7cd247b97d68c4a11e5e9678b723765b928a2886fcc on the sealed v2 Mesa backports, with 26 patch files, 185 reviewed semantic commits and 99 union source hashes. Install guarded payloads and replace v2 prebuild/artifact gates with exact expanded source, profile, build-rule and producer checks. Retain current 107 script logical contents with canonical LF transport, including exact native SYSCTL OID selection and constant-data section checks, fixing run44000766169 false ambiguity between an OID and its startup registration. Host qualification and production-kernel symbol tests pass; Mesa160 native compilation, GPU execution and device boot remain pending. Preserve remote Rust qualification records. Dispatch iPadOS27 with init\_data=false; no data initialization is authorized by this change.
- 2026-11-17 Rust native fix-forward after run44032875660: preserve sealed 8b9+0053+six combined baseline and apply an explicit before/after-hashed qualification repair for macOS QoS routing, cross-platform API scan paths, two private-test API rows, native rustfmt differences and public rustdoc links. Explicit low QoS classes relay even with the calling-thread override; existing native tests remain. Runtime version 2164260914, translation semantics 2164260913 and format522; matching runtime fingerprint and full source manifest accompany the repair. Reuse the actual product dependency lock SHA7237887fd27a6b44b1816c0ee5b73496b1ea6e699c978b081ab790af4c4b85b4 with fetch/build --locked. Parse nextest Summary instead of expected panic text and execute with no-fail-fast. Native requalification remains pending; GPU, Adreno, iPadOS bridge and hardware remain unqualified. Packaging workflow and device data are unchanged.
- 2026-11-17 Rust CPU qualification: publish the independently reviewed manual macos-26-intel workflow for sealed translator 8b9 plus 0053 and six combined candidates. Source preparation anchors Git inside the extracted source; nested-checkout replay verified all 7468 baseline and 7471 combined files and the unchanged 587-input runtime guard. Fixed nightly-2026-11-03 and checksum-locked nextest 0.9.100 run formatting, API, refusal, clippy, rustdoc and six focused CPU groups. Actual dependency locks and failure evidence are retained. No native test pass, GPU, Adreno, iPadOS bridge or hardware qualification is claimed before this workflow runs. No packaging workflow or device data changes.
- 2026-11-17 resolved-source repair: schema-v2 selects catalog drivers into tree/drivers but the legacy board archive compiles QcaBluetooth and QcomIris independently. Gate 106 now verifies all original 24 checkout digests against actual consumer paths; six production Bluetooth/Iris records additionally require the native build-report source hashes and archive hash. Test-only runtime.c is explicitly source-only. Thirteen host tests pass, including deletion of each production record, wrong precedence and tampered archive. Native diagnostic symbol checks are unchanged. Collect merged status, original prelink policy, kernel missing/stubbed records and board build-report for independent artifact review; limits are per owner/target, not only totals. No new runtime source changes or hardware qualification are claimed by this gate repair.
- 2026-11-17 postbuild evidence repair: run 43982293712 compiled Turnip ios27 \(18111864 bytes\), the native Metal bridge \(282164472 bytes\), signed plugin, kernel and boot image successfully, but the resolved-source gate stopped on missing tree/drivers/QcaBluetooth/include/qbt.h; remaining artifact gates and images upload were skipped. Native compilation is established, final binary identity and hardware behavior remain unqualified. The next workflow collects each postbuild check independently after successful packaging, retains failed-check images under an explicitly unverified audit artifact, and snapshots the real bridge Cargo.lock, metadata and collection-time toolchain without claiming archive-to-lock attestation. Normal image publication still requires all checks to succeed; init\_data remains false and no device write occurred.
- 2026-11-17 CI path ownership: the split workflow scripts and byte-identity mapping under ci/\*\* belong to configuration, alongside .github/\*\*. Run 43982266512 rejected the first new script because this path ownership was missing; registering the path preserves the source-change documentation gate. Run 43982293712 is building the reviewed v2 at commit 6aa42889f41f82387967d0ffcd5e0dd09660dce0 with init\_data=false; native and device results remain pending.
- 2026-11-17 workflow transport repair: run 43979188559 failed at startup before acquiring a runner. A large comment-only workflow also failed validation at 535010 bytes while a 510260-byte probe parsed, supporting a workflow size boundary. The reviewed v2 source payload is unchanged. Its 107 post-host run bodies are committed under ci/steps and checked out from the dispatched github.sha before use; the host verification remains inline. The workflow is 35325 LF bytes. All 116 original steps retain their ordering and metadata; external script bytes match the sealed v2 exactly and pass bash syntax checks. Native compilation and device validation remain pending.
- 2026-11-17 v2 integrated candidate: framework 71b8a5a3d78edfe6404a706c1ebccd9915fb3c5e, UEFI sheng branch b303410c8e401fc9419ae65a024356ed09a438ef, ArmCpu acba4ee2674cfb23434431feb124871ae9b3b581, Adreno740 1c9029bc3216a39d9e514ba41dee12e95e8f3598, AdrenoMetal 54c18dcffc359d21f4e620c3b38b3908cecc46a5, metal2vulkan 8b9b2875ab2ca32de30db6d5c396e1469e164bee with the single reviewed 0053 overlay, and ShengUfs 9d527ae1a8d36a7ff210f9f4c9b429549c34c991. Actual Mesa 85fda3b36405bcaea8bffc64aa4f2651dc90770d keeps the 24 Darwin overlays and adds 25 reviewed semantic backports \(9 freedreno and 16 NIR\) as one combined patch b02a6d5407dc6c66fa1c779002fa03e1e1a6b1058e6b34d21ee716dd2febfa55 over 22 source files. The board retains the device-only USB implementation with the measured 43-member closure gate, the plain-store GIC repair, runtime storage, board diagnostics, Bluetooth counters and the firmware backports; the effective board identity 1a9e8fdbd5309a37712fdc446f9fd38259ca2ebdefe0a89cf49876a0d998c392 is unchanged from v1. The build now uses the standard macos-26-intel label and installs the checksum-pinned ipsw 3.1.749 binary directly instead of evaluating a Homebrew tap cask, which failed runs 43957446750 and 43959448897 at the tools step before any compilation; both runs did acquire Intel runners, so hosted capacity is not the current blocker. The workflow is 937903 bytes and carries 46 bounded payload steps. Host source, gate and identity checks pass, but no native Mesa compile, GPU or icon behaviour, USB enumeration or device boot has been observed for this candidate.
- 2026-11-17 combined candidate: retain reviewed ArmCpu/Adreno740 and GPU selftest repairs; select AdrenoMetal 89d7942e06dad93b5a5a52f817aa8c19fd899b37 with translator 842fd73b71f4c595810651bb61d8a0c48f486845, single overlay 0048, and paired bridge/plugin builders from framework 644ca91af38b8cf174a029a253b1aa816b0bd623. Restore OS27 USB device implementation and 34 roots after measuring the authentic 24A446 closure. Data seed identity and init\_data=false are preserved. The prior CPU/GPU-only runs 43942128860 and 43944851964 failed before any step due to hosted macOS ARM64 capacity, not compilation.
- 2026-11-17: decoded run 43894950497 device log proves GPU selftests executed: U first BoMap returned Busy \(0xe00002d5\) at global step 3, and P newUserClient returned Unsupported \(0xe00002c7\) at step 0. The leading e in each diagnostic row is a label. Test IOVAs overlapped reserved preemption records and ring1; wrapper type 0 was rejected by the native plugin ABI type gate. Repair the test arenas below 4 GiB, partial-allocation cleanup and mapped-IB burst gate, and use plugin open type 0x4147 while preserving exclusive kernel-client semantics. Kernel PE\_parse\_boot\_argn reads builtin arguments; cmdline tail absence is not proof of a missing parameter. Enable log-gpu/log-display for complete diagnostic history. Select reviewed ArmCpu acba4ee2674cfb23434431feb124871ae9b3b581 \(Darwin instruction separators and owned-SGI probes\) and Adreno740 1c9029bc3216a39d9e514ba41dee12e95e8f3598 \(noncoherent imports and fence/fault recovery\), retaining the verified plain-GICR-store fix. Metal icon fixes require a coupled translator/overlay update validated upstream on macOS, not yet qualified here for iPadOS. USB remains omitted for the measured prelink layout constraint; no claim of restored USB or resolved icon/latency defects is made.
- 2026-11-16: user confirmed normal system startup and touch on run 43806671459 after the GIC plain-store experiment. Subsequent icon-loss logs show iconservicesagent killed for an inactive 15 MB process limit; GPU fallback or pool exhaustion is not proven. Run 43828477226 failed on an AppSync HTTP 500 after Metal bridge compilation succeeded, not a missing Rust toolchain. Run 43850848256 packaged successfully but the GPU diagnostic edit was confined to XNU\_TARGET\_OS\_OSX and ineffective for iPadOS. The workflow now enables only gpu-selftest=1 under XNU\_TARGET\_OS\_IOS, removes the unneeded touch-split experiment and restores explicit pinned Rust tool commands. macOS gpu-pool=0 is unchanged; no outside-memory table or extra memory access is enabled. C preprocessing tests both OS scopes and rejects a wrong-guard mutation. The documentation failure on run 43850841243 was a missing configuration-record update, addressed here. Diagnostic execution and icon recovery remain unverified.
- 2026-11-16: diagnostic run 43746044140 passed CI and artifact verification, then fastboot boot returned OKAY. New screen evidence gives ESR=0x96000010, EC=37 \(0x25\), ISS=0x10: same-EL synchronous external data abort, not asynchronous SError despite the diagnostic label. PC=0xfffffff00b5765dc maps in that exact kernel to ArmCpu::wakeRedistributor+0x108, instruction 0xb800454c \(STR W12,\[X10\],\#4\), in the eight-word GICR priority loop; LR=0xfffffff00b5765a0. Earlier tentative SPI/SError attribution is superseded. A controlled OS27 experiment constrains only that loop to plain 32-bit STR without writeback, retaining eight offsets 0x400..0x41c, value 0x80808080 and the existing hardware barrier. Final kernel instruction verification and device boot remain required. ESR WnR=0 versus the store instruction is unexplained; EL2 decode incompatibility is a hypothesis, not established fact.
- 2026-11-16: run 43737268400 reached package but failed before kernel compilation due to scripts/build-adreno-metal-bridge.py cargo +1.98.0 build --release timing out after 1800 seconds. Turnip and shader smoke checks passed; only the Adreno Metal bridge/plugin chain failed. The workflow now applies an OS27-only, exact-source timeout extension to 3600 seconds with drift and one-shot assertions. No device operation was performed for this failed run.
- 2026-11-16: diagnostic run 43723738461 failed compiling sleh.c because arm\_saved\_state\_t is a tagged container without direct pc/lr members. Use get\_saved\_state\_pc/get\_saved\_state\_lr from pinned XNU thread\_status.h instead. The earlier local format-check stub incorrectly gave the container direct members; the revised isolated compile uses an opaque container and rejects that exact regression. It checks the accessor contract only; CI must verify full XNU headers and linking. The shared implementation-specific-error handler can be called via platform errors as well as SError, so the printed ESR is still needed before classifying the exception.
- 2026-11-15: run 43674949962 succeeded end to end and its verified images were test-booted on the device. Boot reached the kernel but panicked. The panic text is XNU arm64 SError \(sleh\_serror\) reaching the unhandled branch: the shipped kernel references the string only from \_sleh\_serror and \_arm64\_platform\_error.cold.1, and the photographed frames resolve through \_IOConfigThread::main, IOService::doServiceMatch, probeCandidates, startCandidate, ArmCpu::start and board spiAttachUnlocked \(GIC SPI setup\). The actual payload ADT was parsed from payload.img: GICD 0x17100000, GICR 0x17180000, redistributor-stride 0x40000 and eight CPU affinities are correct, and spiAttachUnlocked register offsets stay inside GICD 0x10000, so a missing stride or out-of-range GIC access is excluded. pstore is empty and the reserved log window has no header \(the persisted region still holds Siri resources\), so the syndrome is not on disk. A temporary diagnostic now widens that panic with esr/ec/iss/far/pc/lr; it is inserted into the framework build-xnu-4k-baseline.sh after patch preparation, verified by workflow replay, bash -n and an arm64 -Wformat compile.
- 2026-11-15: run 43650795402 completed package and manifest verification, but its post-package ABL assertion checked the device checkout instead of the assembled tree. Firmware preflight generated a 506701-byte DTB with 1533 symbols. The assertion now requires exactly one profile build-tree DTB and matches its SHA256 against boot/boot.json before retaining magic, symbols and size checks. Each Actions step starts independently; package working-directory does not carry into validation. Artifacts and device boot remain unverified.
- 2026-11-15: run 43629820076 confirmed the runtime-storage change on the runner: \_\_DATA span fell from 0x220000 to 0x1e0000 and used to 0x1df678, inside the 0x1e8000 first hole \(\_\_bss 938064 -&gt; 689784\), and layout validation passed. It then failed at stub relocation: \_\_ZN12AppleUSBXDCI12opaque201\_11Ev.original -&gt; 0xfffffff00a69f9fc is not retained executable code, because the 27 profile drops the official prelink roots override \(the USB stacks do not fit\) while the board still built the dwc3 subclass of AppleUSBXDCI. The 27 kernel now omits the USB device-mode block \(QcomDwc3, UsbProbe, generated ABI headers and stub adapters\); sheng\_usb\_probe is a weak\_import hook. Its battery service also weak-imports qcom\_dwc3\_vbus and four UCSI hooks; equivalent weak defaults preserve the absent-driver path \(no VBUS action, no UCSI replies/polling\). LegacyDisplayProbe also weak-imports sheng\_usb\_probe; its new weak no-op default leaves the probe inert when USB is not linked so the battery code links without the USB closure. The usb= argument remains inert without a driver. Framework checkout moved to upstream main 0c1bac3d \(docs and build/ipsw tooling only, no prelink change\).
- 2026-11-15: run 43620801036 measured native DATA span 0x220000 and used 0x21c050 against a 0x1e8000 initial hole; the required aligned reduction is 0x38000 \(224 KiB\). Native code ends at 0xfffffff00b81c000, leaving 96 KiB before DATA. Retained overlap addresses are logged; native-to-native overlaps were absent. The 24A446 workflow now replaces fixed Iris session/event storage and UI trace scratch/history/groups with permanent runtime allocations. Eight sessions, 256 events and all trace capacities remain unchanged. Allocation failures are retryable, storage publication is synchronized and Iris thread-start failures release their startup reservation. Host storage sizes and lifecycle tests plus exact pinned-source patch replay are required; full kernel layout and hardware execution remain unverified.
- 2026-11-15: run 43615850147 confirmed -Oz at the end of independent builder commands and passed the native-code collision check, then failed Layout.validate with Native \_\_DATA overlaps a retained segment. Full placement, used/span and retained-overlap diagnostics are added before validation without relaxing checks or changing addresses. The conflicting range and required data reduction remain unmeasured.
- 2026-11-15: run 43601833150 still collided by 0x10000 with native \_\_TEXT\_EXEC 0xbbc000; disabling unwind tables did not improve the executable budget. The 24A446 experiment now appends -Oz in the independent Iris C, ARM driver and source-driver builders, after their recipe flags, and logs source/optimization order. Components, roots and XNU optimization remain unchanged; recovered space and hardware behavior remain unverified.
- 2026-11-14 \(assertion\): run 43600136146 failed the -Oz+no-unwind anchor assertion because a long double-hyphen flag was matched inside a combined membership string; the post-assertion now counts -fno-asynchronous-unwind-tables occurrences \(&gt;=2\) instead of matching the full literal, which survives flag reordering.
- 2026-11-14 \(no-unwind\): run 43595027558 halved the over\_by to 0x10000 \(64 KiB; native text 0xbbc000\); the board objects now also compile with -fno-asynchronous-unwind-tables -fno-unwind-tables, which were an unverified size experiment; run 43601833150 subsequently showed no executable-budget improvement.
- 2026-11-14 \(Oz\): run 43590888494 printed the layout numbers - \_\_DATA.va=0xfffffff00b834000, code\_end=0xfffffff00b854000, over\_by=0x20000 \(128 KiB\), native \_\_TEXT\_EXEC=0xbcc000 - showing the VPU code growth outweighed the -Os saving; the board objects now compile with -Oz instead.
- 2026-11-14 \(collide diagnostics\): the framework Layout now prints \_\_DATA.va, code\_end, over\_by and native \_\_TEXT\_EXEC size at the exact collision branch; both 43571646791 and 43586156184 died there without numbers, and the -Os remedy was verified applied \(patch assertions passed\) yet the collision persisted, so the next run carries the real byte budget.
- 2026-11-14 898daee0: the -Os patch step now asserts uniqueness on the original text \(t.count\(anchor\)==1\) and membership on the replaced text; run 43584998463 failed because the old assertion checked the pre-replacement string, a class now covered by preflight rule P21.
- 2026-11-14 fd11abf8: package-fullsync pins official main \(framework d8210e08, device 68800685\) and compiles every native board object with -Os: the measured 24A446 native window is 11968 KiB with 160 KiB slack, while the grown device sources add about 242 KiB of text \(57354 vs 56199 function\_starts\), so -O2 collided at fileset\_layout.py:115; the official builder already compiles its VPU objects with -Os for the same reason.
- The kernel adopts the low DRAM bank by default; memory-outside=0 on the command line leaves it alone. The built-in macOS arguments include gpu-pool=0.
- The macOS payload.adt lists owned\_memory\_outside\_ranges 8 \(the loader's table of free memory outside the window, which the kernel adopts\) and owned\_memory\_outside\_reserved for memory a driver uses there at a fixed address; memory-outside=0 on the command line leaves that memory alone.
- The macOS-only switches the kernel reads \(timebase-user, cs-lazy, keyboard-lone, armcpu-edge, boot-payload-release, thermal, thermal-ms, thermal-level, board-clock\) are built-in arguments of package/BootWatchdogPolicy.c on the macOS target, which keeps the command line under its 1000-byte limit; payload.adt sets owned\_memory\_outside\_ranges 8. Not yet run on hardware.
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

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.

### Current limits {#configuration-limits}

- Local overrides can select a different source from the published pin; record the effective source in each verification result.

### Next action {#configuration-next_action}

- Compare the effective status output whenever a profile, source or component selection changes.

### Evidence {#configuration-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/board.toml)
- `source`: [The lite=2 profile disables com.apple.iconservices.iconservicesagent in addition to the lite=1 jobs.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/scripts/check-boot-watchdog-policy.py)
- `device`: [Boot 50d4021e7 with lite=2 recorded no iconservicesagent PID or associated main-thread wait. Settings opened. All app icon artwork was missing from the photographed Home Screen and Dock. The continuous-HID flip median changed from 15.358 to 9.631 ms and P99 from 43.232 to 46.384 ms.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados27-touch-frame-gaps.md)
  Command: <code>fastboot boot sch4.img</code>. Revision: `fe636ce2c24b5f5ef406e2dc70504d2573f00092`.
- `source`: [On 24A446, iconservicesagent runs on demand with FORCE\_SOFTWARE\_RENDERER=0 and CI\_ENABLE\_METAL\_GPU=0. The stock J820 Jetsam profile sets a 15 MiB inactive hard limit and a 1,224 MiB active soft limit.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/board.toml)
- `device`: [On 24A446 boot 41dcdcce, iconservicesagent PID 168 obtained the Adreno 740 Metal device and created a command queue. Eight completed command buffers contained 149 draws. The kernel recorded 495 paired submissions and retirements with zero replays. No fault or exit of that agent was recorded through the 240-second export.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados27-touch-frame-gaps.md)
  Command: <code>fastboot boot ico4.img</code>. Revision: `1c0d9770f6b3cf8de565ba793146c8d5427b979f`.
- `device`: [On cold-cache boot 41ee75ce, the Home Screen displayed complete Settings and App Store icons. The 56 px Wi-Fi, Battery and About cache variants were transparent. All 488 GPU submissions from iconservicesagent PID 139 retired. Launchd recorded a per-process Jetsam termination after 173.752 s.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados27-touch-frame-gaps.md)
  Command: <code>fastboot boot ico4-lock-fix.img</code>. Revision: `571fcc972a4ea3e8c402183ba98a0a8f67a4750a`.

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

- proprietary-files.txt pins nanosic/MCU\_Upgrade.bin, the keyboard controller image, under Keyboard.
- The firmware DTB is an input to boot-image assembly. XNU consumes the separately generated ADT.
- The sheng preflight component belongs with board integration and its firmware requirements.
- The shared UniXNURamDiskDxe reads the Mu-Silicium entry-argument HOB and FDT initrd range to publish the payload block device. ShengBootMemoryDxe owns memory expansion.
- Configured menu entries require a payload FAT filesystem containing EFI/UniXNU/unixnu.toml. Check the UNIXNURAMDISK initrd block-device status when entries are absent.
- fetch-sheng-dts.py writes the firmware device tree at build/sheng/sheng.dtb and the copy the GPU generators bind to at build/adreno-firmware/sheng.dtb.
- firmware/novatek/novatek\_nt36532\_n81a\_fw\_csot.bin is the pinned touch firmware of proprietary-files.txt; the build reads the extracting machine cache first and this copy on a clean checkout.
- board.toml \[firmware.image\] pins the official fastboot archive \(url, SHA-256, MD5, bytes\); the firmware preflight downloads it, streams out only the porting inputs, deletes the archive and generates Binaries/sheng in the firmware checkout from them. No extracted binaries live in any repository.
- A completed extraction skips both scripts: porting-inputs.json records the archive as deleted with the pinned source url and SHA-256, so a rerun rebuilds Binaries/sheng without downloading again.
- The extraction skip sits after the board.toml \[firmware.image\] load: it compares against the pinned table, which the first lines of the script have not read yet.
- import-sheng-uefi.py regenerates Binaries/sheng only when its manifest differs from the cache: a matching tree is left in place.
- Wi-Fi firmware files are pinned by firmware/wcn7850/manifest.json and packaged under the shared Data directory; VFS loading waits for addon installation.
- Bluetooth firmware and NVM files are pinned by firmware/bluetooth/manifest.json and staged by scripts/stage-bluetooth-firmware.py under firmware/qca in the Data addon.

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- Boot-image assembly requires the selected firmware DTB and proprietary input files.

### Next action {#firmware-next_action}

- Capture firmware revision and memory reservations with the next image verification.

### Evidence {#firmware-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/proprietary-files.txt)
- `source`: [Shared FDT initrd block-device publication; board memory policy remains in uefi-sheng.](https://github.com/UniXNU/UniXNU/blob/8d157ee18ae9c4d518aba28cb3040a84e860dcd1/package/UniXNUPkg/Driver/UniXNURamDiskDxe/UniXNURamDiskDxe.c)
- `host`: [2026-10-26: DEBUG firmware and a 219283456-byte boot image built for the minimal arm64e kernel. DarwinBoot accepts arm64e capability bits. The kernel was relinked with legacy threaded starts, all 103192 fixups were walked, and the source corecrypto HMAC was regenerated after the entry and panic probes. Prior notes report fastboot download and boot returned OKAY; kernel and userspace execution remain unobserved. This handoff only rechecked the existing image SHA-256 against the archived manifest; it did not boot this image. The recorded base revision has uncommitted build changes.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados26-boot-build.json)
  Command: <code>shasum -a 256 ../UniXNU/out/sheng/ipados-26.5.2-23F84/sheng_ipados26/boot/boot.img</code>. Revision: `2ab05c11ae80e8b59dac2d312f627e78cacc0fca`.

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

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- CPU selection and frequency policy are board inputs; SoC topology describes all cores.

### Next action {#cpu-next_action}

- Attach per-CPU and interrupt observations for the selected firmware and image.

### Evidence {#cpu-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/dts/sheng.dts)
- `device`: [Boot da1dbd496 recorded 6,680 exact SpringBoard samples with CPU IDs, 6,679 ready Arm PMU readings, 8,485 DVFS windows and main-thread Mach wait durations. The five busy long flips had maximum votes in all 82 governor windows. A synchronous XPC wait involving iconservicesagent overlapped 4.444 seconds of a flip gap.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados27-touch-frame-gaps.md)
  Command: <code>fastboot boot sch3.img</code>. Revision: `948a8b8696e56c0ab74a4a1ee22753744ea462e3`.

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- Handoff DRAM at 0x80000000 with size 0x80000000; splash reservation at 0xb8000000 with size 0x2b00000.
- Payload owned-memory request is 0x130000000. Device DMA requires controller stream IDs, address widths and ownership.

### Configuration {#memory-configuration}

- device\_tree.source = device:dts/sheng.dts; include\_dirs = \[soc:dts\].
- payload.adt.owned\_memory\_size and firmware reservations describe separate allocations.

### Procedure {#memory-procedure}

- Compare firmware RAM ranges, reserved regions, DTS ranges and ADT memory-map entries.
- Check DMA buffers against controller address width, cache policy and SMMU mapping before submitting work.

### Development findings {#memory-findings}

- macOS 27.3: DarwinBoot lists the free memory outside the kernel's window \(the low DRAM bank, about 867 MiB by the firmware's map\) and the kernel adopts it as ordinary VM memory, page by page after a probe load \(458 MiB on hardware, hw.memsize 6.37 GiB\). The aperture addresses of that memory lie below the kernel's static region, outside the addresses the kernel map's ranges share. The built-in arguments keep the GPU pool off \(gpu-pool=0\); the rest is memory another owner keeps \(the probe's load is refused\) and stays untouched. payload.adt owned\_memory\_outside\_reserved keeps the audio driver's DSP buffer \(64 KiB at 0xd0000000\) out. The GPU pool of package/GpuMemoryPool.cpp is used only by a kernel that does not adopt the memory.
- macOS 27.3: the kernel window starts at DRAM bank 1 \(0x880000000\) and spans the inaccessible range 0x8BB300000..0x8C0000000; DarwinBoot lists that range and firmware-held memory and the kernel leaves them out \(expected hw.memsize 5811 to 6067 MiB, was 4864\). Not yet run on hardware.
- The macOS kernel was built with the embedded jetsam policy: 196 highwater kills in five boots \(com.apple.dock.extra 113, iconservicesagent 62\); on the macOS target the highwater and compressor-thrashing kills are removed, as in Apple's macOS kernel.
- The sheng WLAN node exports the wlan ADT name used by wifid matching. It adds service-discovery metadata to the shared DTS; DRAM reservations and DMA resource ownership continue to use the existing board and controller descriptions.
- Physical register translation and CPU virtual mappings have different purposes. Preserve physical resource ranges in hardware descriptions.
- GPU and UFS use different SMMU instances and stream assignments.
- The DTS carries each CPU's cluster type for the ADT \(see the cpu area\).
- The GPU memory host fixture uses the current trace and task-role interfaces. Image backing reuse and deferred physical release are bounded by the Metal runtime; foreground placement and room-worker allocations can still overlap.
- The exported Bluetooth node carries transport encoding and baud as little-endian u32 properties; its runtime MAC address is derived from the chosen platform identity.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- The DTS declares the current handoff window and splash region; memory sizing requires the selected firmware map.

### Next action {#memory-next_action}

- Record the firmware memory map and each DMA consumer when changing reserved memory.

### Evidence {#memory-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/dts/sheng.dts)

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
- `host`: [Source-interface compile audit with uncommitted workspace changes; source and object hashes are recorded. Link/runtime/edge qualification remain false. Historical device results in this area apply to iOS 17.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados26-source-drivers.json)
  Command: <code>cd ../UniXNU &amp;&amp; python3 scripts/build-sheng-source-drivers.py --tree out/sheng/ipados-26.5.2-23F84/sheng_ipados26/tree --device ../UniXNU-sheng --storage-source out/driver-sources/IOStorageFamily --hid-source out/driver-sources/IOHIDFamily --with-storage-family</code>. Revision: `2ab05c11ae80e8b59dac2d312f627e78cacc0fca`.
- `device`: [Every read test \(4 KiB to 1 MiB, queue depth 1, 8 and 32, random and sequential\) matches or exceeds the mainline Linux 7.2 ufshcd-qcom driver on the same tablet; worst ratio 1.013 \(4 KiB at queue depth 8\). 1000 zero-copy reads match the data-area path.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/package/SourceStorage.cpp)
  Command: <code>boot with ufs-bench=1 and read the UFS log; ufsbench on the Linux reader over the same LBAs; three runs each</code>. Revision: `fd420df000f43213d9cd019725abff0849c98c72`.
- `source`: [The macos-27.3-26C5035r override selects the UniXNU macOS profile, whose macos-owner-data-firmlinks.patch mounts owner Data at /System/Volumes/Data and sets the firmlinks; not yet run on the device.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/board.toml)
- `source`: [\[os\_overrides."macos-27.3-26C5035r".payload.runtime\] data\_seed\_tool selects UniXNU scripts/make-macos-data-seed.py, which copies the system volume's Data template with owners as root.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/board.toml)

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

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- The late display builder needs qualified prelink candidates and ABI records. A timing request requires a measured presentation result. The 24A446 default-surface adapter still requires a hardware boot result.
- On iPadOS 27 backlight off on sleep is not verified. The range of 2, 140 and 500 nits is not measured and only sets the slider's scale.

### Next action {#display-next_action}

- Record frame timing, pixel format and presentation evidence for each image used to qualify display.
- On iPadOS 27, verify that sleep turns the backlight off.

### Evidence {#display-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/package/LegacyDisplayProbe.cpp)
- `source`: [The diagnostic ring timestamps VSync timer arms, sends, idle stops, late ticks, starts and refresh-rate reports.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/package/LegacyDisplayProbe.cpp)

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

- The touch thread counts its line interrupts, wakes, header peeks \(stale, invalid\), full frame reads and frames with the time in each \(\[touch cost\]\); idle, it reads one frame about every 1.5 s, 2.4 ms each.
- The touch thread sleeps through the 5418-byte frame transfer until the serial engine's interrupt \(GIC SPI 357\) instead of polling; a deadline covers a lost interrupt and after eight transfers without gain it polls again \(touch-spi-irq=0 keeps polling\). Not yet run on hardware.
- Once touched, the touch controller leaves doze and sends every frame of its active scan, about 0.38 s of CPU per second in the touch thread with nobody touching. The touch thread sends the doze host command again once three seconds have passed without a finger, checked after every wake whatever frame type was announced; on hardware the thread then returns to no CPU time.
- On macOS 27.3 the HID device starts with offline-hid-home=1, and WindowServer pairs the touch screen with the display by the service's displayUUID, the UUID the framebuffer publishes as IOMFBUUID.
- ButtonProbe retries the PMIC interrupt setup up to four times; a failure records the failing command in B err.
- backboardd caches the event service's usage pair when it first sees the service, and drops every touch if that pair is not 0x0d/4. The DriverKit driver writes 1/6 and registers the service, so HidInputProbe checks every 2 ms until the service has been registered for 10 s.
- The shared SMMU fixture adds UART14 stream 0x423 beside touch without modifying its route and accepts a 64-bit DMA buffer address.
- The arm64e HID adapter uses the same fixed-target stub contract as the display adapter. Host verification checks all 51 IOHIDFamily stub destinations after fileset placement.
- Controller transfer logic, sensor protocol and board sensor geometry are separate inputs.
- Track contact IDs across movement and lift events; a register read alone covers only transport access.
- sheng\_buttons\_press\(\) holds a button mask for a given time through the HID sink, for unattended tests \(the audio lock sound test uses it\).
- iPadOS 26 source-interface build: IOHIDDevice reports and independent touch/button, GENI SPI, Novatek and firmware archives compile. Four host model suites pass ASan/UBSan. The source path does not patch a foreign vtable.
- On arm64e the event driver's vtable is copied and every slot is re-signed with the 220 discriminators read from the 24A446 kernelcache; each slot is checked against the original table first, and AppleUserHIDEventService, this device's event driver, takes the copy as well. A search over 16-bit values can accept a second discriminator with the same 24-bit signature and stops touch events.
- With latency capture enabled, the HID input path records the time of each touch report handed to the event driver; these times bound the analysed touch windows. Contact IDs and coordinates are not recorded.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- Sensor firmware and board dimensions remain sheng inputs.
- 23F84 HID linking/startup and edge gestures remain unqualified. Apple IOHIDFamily 2238.120.5 omits event-type/struct headers and the complete device build needs private reporting/analytics dependencies.

### Next action {#input-next_action}

- Attach contact and orientation observations when firmware or geometry changes.

### Evidence {#input-evidence}

- `source`: [The joint latency capture exports vsync tick events and CPU frequency windows alongside HID report times. Exact user-stack samples are marked with peer -2.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/package/BootDiagExport.c)
- `host`: [Host replays cover adjacent-key taps, bottom-edge tip-down coordinates and four- and five-finger pinches with stable IDs.](https://github.com/UniXNU/ShengNovatekTouch/blob/3b44b1b7603eaadae942ea44ddc51bdcc48ad060/Test/touch-core.c)
  Command: <code>python3 scripts/check-touch-host.py</code>. Revision: `3b44b1b7603eaadae942ea44ddc51bdcc48ad060`.
- `source`: [Implementation and configuration described in this section](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/package/TouchBoard.h)
- `host`: [Source-interface compile audit with uncommitted workspace changes; source and object hashes are recorded. Link/runtime/edge qualification remain false. Historical device results in this area apply to iOS 17.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados26-source-drivers.json)
  Command: <code>cd ../UniXNU &amp;&amp; python3 scripts/build-sheng-source-drivers.py --tree out/sheng/ipados-26.5.2-23F84/sheng_ipados26/tree --device ../UniXNU-sheng --storage-source out/driver-sources/IOStorageFamily --hid-source out/driver-sources/IOHIDFamily --with-storage-family</code>. Revision: `2ab05c11ae80e8b59dac2d312f627e78cacc0fca`.
- `device`: [Boot 532856a9 retained 6,195 HID report timestamps. The median interval between reports was 8.334 ms.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/package/TouchProbe.cpp)
  Command: <code>fastboot boot sch1.img</code>. Revision: `8fcf9a4e0f3c5a23a820f85fd25189e2c7e83f87`.
- `device`: [Five fingers retained distinct IDs through a 250 ms pause. All 57 rapid typing contacts released. Both App Switcher gestures failed and rapid taps sometimes selected alternate characters.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados27-touch-frame-gaps.md)
  Command: <code>fastboot boot sch2.img</code>. Revision: `8ec842f38c21ef1d73e12000fae16df7442e0c73`.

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
- Run scripts/check-wn8030-host.py and scripts/check-geni-i2c-host.py.
- Boot with the cover attached, type, use the touchpad, fold the cover behind the tablet, close it and detach it, then read the K row of the boot log.

### Development findings {#keyboard-findings}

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

### Completion criteria {#keyboard-completion}

- Keys, consumer keys and the touchpad reach iPadOS, with touchpad gestures from SmartCoverServiceFilter.
- Folding the cover behind the tablet or closing it releases input and shows the on-screen keyboard; attaching and detaching create and remove the device.

### Current limits {#keyboard-limits}

- The pointer hitches about once a second while moving; the cause is not known.
- Cover authentication needs the devauth trusted application and is not implemented; its requests stay unanswered.
- The tablet accelerometer is not available, so only the hall sensors gate input, not the hinge angle.
- The keyboard plug-in property of the battery manager \(Xiaomi property 0xe4\) and the mic mute LED are not sent, and the backlight is a fixed level.
- Controller suspend and resume are not implemented.

### Next action {#keyboard-next_action}

- Find the cause of the pointer hitch.
- Implement authentication and controller suspend and resume.

### Evidence {#keyboard-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/package/KeyboardProbe.cpp)
- `host`: [2536 codec checks pass under ASan and UBSan. For the pinned image the header command and the first and last data commands match the script's own encoding of the boot ROM structures \(99 blocks, 49756 code bytes\).](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/scripts/check-wn8030-host.py)
  Command: <code>python3 scripts/check-wn8030-host.py</code>. Revision: `87dd80c2de24d40a5038e4d73f2ce444e23de84c`.
- `device`: [iPadOS 27.0.1 \(24A446\) with appsync=1: the image loads in 586 ms at 1 MHz, attach creates the HID device, typing, Caps Lock, the touchpad and its pointer and scroll gestures work, folding the cover behind the tablet disables input, and the buttons arm \(B st=3\).](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/package/KeyboardProbe.cpp)
  Command: <code>fastboot boot boot.img</code>. Revision: `87dd80c2de24d40a5038e4d73f2ce444e23de84c`.
- `host`: [3185 checks pass under ASan and UBSan, including 67- and 513-byte writes and 68-byte reads through a 16-word FIFO model.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/package/tests/geni_i2c_host.c)
  Command: <code>python3 scripts/check-geni-i2c-host.py</code>. Revision: `83e43ef798df30a889a3cea76d6393a962d35d77`.

## GPU {#gpu}

`implemented`

Components: `Adreno740`, `AdrenoMetal`, `AirNir`, `Sm8550Platform`, `AdrenoPM4`, `AdrenoFirmware`, `ArmSmmu4K`.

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

- 2026-11-17: the paired Metal candidate retains ios27 targets, arm64e PAC callbacks and fresh addon signing. The 0048 overlay applied and reversed successfully on exact translator 842fd73b; it replaces the old twelve-patch chain. Host/source checks pass; Apple SDK build and device rendering remain pending. Final gates independently recompute patched source tree and runtime identity, verify bridge archive identity, and compare embedded addon metadata, signed plugin and bundled Turnip bytes with build outputs. Upstream iPadOS evidence already records transparent 56-pixel Settings variants alongside populated larger variants and completed GPU submissions; no claim that the coupled update fixes this exact symptom is made before hardware testing.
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
- AdrenoMetal carries 25 patches over metal2vulkan 963f0e64. The lowering thread, commit submission and pipeline warm pass are off by default and metal-flow=1 enables them for testing. They showed no measured frame rate gain, and one of four boots with them stopped presenting at the logo. pipeline\_waits stays Exact because the upstream default drops draws of a pipeline not made in time.
- The macos27 target builds Turnip, the Rust bridge and NativeAdrenoMetal.bundle as arm64e Mach-Os for macOS 27 \(LC\_BUILD\_VERSION platform 1, minos 27.0\). The macOS bundle keeps the executable and Turnip in Contents/MacOS \(turnip::libraryPath looks beside the executable\) and gpu-build.json in Contents/Resources, which codesign seals as data. The macOS payload does not yet carry it \(\[payload.runtime\] gpu\_addon = false\).
- Mesa's ir3 parser needs GNU Bison 3 or newer \(-Wcounterexamples\); Xcode's bison is 2.3. The builds take tools from .cache/mesa-tools/bin first.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- A740 coverage depends on the selected firmware and OS ABI; board qualification requires its own memory and power evidence.

### Next action {#gpu-next_action}

- Qualify concurrent Metal clients, repeated preemption, rendered pixels and frame pacing on sheng with iPadOS 27.
- Run third-party Metal applications with cryptid 0 on the metal2vulkan 963f0e64 build. Find why backboardd stopped presenting with metal-flow=1 before enabling any of its three paths.

### Evidence {#gpu-evidence}

- `host`: [Address/undefined-behavior checks pass for ring packets, preemption power sequencing, per-ring tables, queue FIFO, fence-history rollover and CPU-table fallback. Kernel, board, Turnip and Metal bridge builds target arm64e iPadOS 27. Hardware qualification of these changes is pending.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados27-gpu.md)
  Command: <code>python3 scripts/check-native-adreno-scheduling.py</code>. Revision: `509bd695c4f58dab8d2d005d1b92f5ba85312595`.
- `device`: [iPadOS 27 build 24A446, capture 532856a9, panicked while idle on the home screen. The interrupted stack reached lck\_mtx\_unlock\_contended from native\_adreno\_preempt\_irq via gpuIrq. The board now queues preemption completion on a serialized thread call.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/package/GpuPowerProbe.cpp)
  Command: <code>fastboot boot sch1.img</code>. Revision: `8fcf9a4e0f3c5a23a820f85fd25189e2c7e83f87`.
- `device`: [Boot 5cfa7b18a recorded a responsive desktop through 360 s with deferred CP preemption and cross-core stack sampling disabled.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados27-touch-frame-gaps.md)
  Command: <code>fastboot boot sch2.img</code>. Revision: `8ec842f38c21ef1d73e12000fae16df7442e0c73`.
- `host`: [The patch series check passes for 25 patches over metal2vulkan 963f0e64. The frontend host check passes through the scanout presenter on Apple M1 through MoltenVK with the lowering thread, commit submission and warm pass enabled. The Turnip host simulation does not link, so its driver cache and plugin bridge phases did not run.](https://github.com/UniXNU/AdrenoMetal/tree/c333f988df1196a19abbe756f6e199984300a487/bridge/patches)
  Command: <code>python3 scripts/check-metal2vulkan-pin.py --latest; python3 scripts/check-native-metal-frontend-host.py</code>. Revision: `642c4fef77c28c5f9f32a3eb862fe8bea9ed0339`.
- `device`: [iPadOS 27 build 24A446, same manual sequence in each boot. metal-flow=0: fps average 72.1 and 68.2, low 41.5 and 35.2. metal-flow=1: fps average 67.4 and 73.2, low 30.5 and 32.3. No swap-to-GPU delay data. A further metal-flow=1 boot did not reach the desktop: backboardd stopped at 4 commits about 81 s after the boot marker, with the warm pass at 1271 records and no panic. No stacks were captured, so its cause is unknown. In all metal-flow=1 boots the warm pass added no driver data.](https://github.com/UniXNU/AdrenoMetal/blob/6d7f73437087c57ee54a41adceb1735daaea405e/bridge/NativeMetalObjects.rs)
  Command: <code>fastboot boot m2v-flow-off.img; fastboot boot m2v-flow-on.img</code>. Revision: `8d96e320996cdf33aa739ad8bf336cff0459a268`.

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

- `host`: [Production ownership code passes ASan/UBSan for both startup orders, idempotent votes, independent release, Bluetooth-only PCIe exclusion and failed transitions. The power operations are simulated.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/scripts/check-wcn-power.py)
  Command: <code>python3 scripts/check-wcn-power.py</code>. Revision: `bea420e4520654670b95549fb4d3ecb6511ae8e1`.
- `host`: [WifiProbe, BluetoothProbe, ArmCpu, touch, audio and boot-log sources compile using the selected iPadOS 27 arm64e kernel commands. The Bluetooth builder compiles eight protocol and SM8550 objects.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/scripts/check-bluetooth-board.py)
  Command: <code>python3 scripts/check-bluetooth-board.py ASSEMBLED_TREE --extra-source ../UniXNU/drivers/ArmCpu/ArmCpu.cpp --extra-source package/TouchProbe.cpp --extra-source package/AudioProbe.cpp --extra-source package/BootLog.c</code>. Revision: `d846103b491c082ebf3f7928e5d8de12f7f1c343`.
- `source`: [Data firmware prefix shared by the VFS reader and staging tool; firmware/bluetooth/manifest.json pins both WCN7850 firmware inputs.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/package/BluetoothFirmware.h)
- `host`: [ASan/UBSan register models pass exact rate ratios, DFS handoff, native DMA page translation, ASID conflicts, bounded timeouts and preserved storage/touch routes.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/scripts/check-bluetooth-platform.py)
  Command: <code>python3 scripts/check-bluetooth-platform.py</code>. Revision: `d846103b491c082ebf3f7928e5d8de12f7f1c343`.
- `host`: [Production GIC/GCC code passes ASan/UBSan for shared level IRQs, edge/exclusive checks, direct dispatch, masking, concurrent registration and shared clock lifetime.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/scripts/check-bluetooth-shared.py)
  Command: <code>python3 scripts/check-bluetooth-shared.py</code>. Revision: `d846103b491c082ebf3f7928e5d8de12f7f1c343`.
- `host`: [The QcaBluetooth native adapter passes 144 AArch64 instruction cases at two ASLR slides and 58 ASan/UBSan HCI/policy cases. The arm64e library builds and passes signature verification. PAC operations are modeled without device keys; runtime installation and device checks are pending.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados27-bluetooth-native.md)
  Command: <code>cd drivers/QcaBluetooth &amp;&amp; out/native-venv/bin/python tools/test-native.py ORIGINAL_BLUETOOTHD &amp;&amp; python3 tools/test-type0.py ORIGINAL_BLUETOOTHD</code>. Revision: `97f48bf20bd47f233681668d50e5f5638e72384b`.
- `host`: [The combined runtime verifies 45 files, three signed arm64e Bluetooth binaries, 716 launchd jobs, preserved native entitlements, 12 unchanged input trust modules and the original Data seed. Host libxpc accepts the cache. Bluetooth UART properties encode as little-endian values; platform sources and the executable/library mount patch compile for the target. Protocol simulation covers the Linux address conversion. Device execution and a complete image rebuild are pending.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados27-bluetooth-native.md)
  Command: <code>python3 scripts/check-bluetooth-runtime.py --runtime RUNTIME --os-root ORIGINAL_OS --seed-record ORIGINAL_RUNTIME_INPUTS</code>. Revision: `1258c87da0cdbb0a25f59b030cd48997c2793548`.
- `host`: [The complete kernel and fileset link; the 176 MiB FAT payload and temporary boot image build. Actual payload extraction verifies nine Bluetooth exports, six packed files, runtime/trust hashes, H4/3.2 Mbaud ADT, preserved Data seed and no automatic reset. Device operation is pending.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados27-bluetooth-native.md)
  Command: <code>python3 drivers/QcaBluetooth/out/recovery-image/resume.py; python3 drivers/QcaBluetooth/out/recovery-image/verify-payload.py</code>. Revision: `b2c0146caafe7d23d57479ed401c7f4790e6c154`.
- `device`: [Device log untagged-55f92f8343 records successful cache and Bluetooth overlays, an AMFI cache-hash query, PID 1 No service cache and Bluetooth DMA allocation ENOSPC before UART startup. The log writer reports zero write errors; device Bluetooth operation is not verified.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados27-bluetooth-startup.md)
  Command: <code>fastboot boot UniXNU/out/sheng/inputs/sheng-linux-log.img; python3 UniXNU-sheng/scripts/read-sheng-log.py --wait 50 --out CAPTURE</code>. Revision: `8f2af527c7204b07535b9e015a53c05d8029c0ee`.
- `device`: [AirPods Pro pair, reconnect after reboot and play A2DP at normal volume and quality; noise control and battery work; one bluetoothd process for the whole run with no panic and no UART errors. The images predate the kern.qbt\_\* rename and the board and driver were local checkouts.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/scripts/read-sheng-log.py)
  Command: <code>fastboot boot boot.img (bluetooth=1 log-bluetooth=2); pair and play AirPods Pro; python3 scripts/read-sheng-log.py --wait 240</code>. Revision: `cc895db196751e155831d58e23a6e33984360367`.

## usb {#usb}

`device-verified`

Components: `QcomDwc3`.

### Hardware and dependencies {#usb-inputs}

- AppleUSBXDCI, AppleUSBXHCI, IOUSBDeviceFamily, IOUSBHostFamily and AppleUSBDeviceMux from the 24A446 kernelcache.
- Linux reference https://github.com/ianchb/sm8550-mainline for the SoC sequences and sm8550-xiaomi-sheng.dts for the board.

### Configuration {#usb-configuration}

- drivers/QcomDwc3 is a submodule of https://github.com/UniXNU/QcomDwc3.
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

- 2026-11-17: authentic original cache SHA256 38e6d9fa5f789b8228f4617ef4c6d2a3fd8ab564abdc9b62920f1db53fc1780a yields 43 metadata members from profile31 plus DeviceFamily, XDCI and DeviceMux roots. Added dependencies are those three and AppleUSBCommon, with no HostFamily/XHCI. The candidate specializes pinned QcomDwc3 to device/none roles, preserving device PHY, SMMU, VBUS/UCSI, deferred registration and XDCI PAC validation. OS27 USB weak hooks and omission steps are removed; other OS defaults remain. AArch64 declaration-fixture compilation, upstream UCSI tests and original-versus-candidate device lifecycle tests pass. Real Darwin ABI/link/prelink and device enumeration remain unverified; existing stale-UCSI and asynchronous role-error retry limits remain. Final gates require nonweak hooks, XDCI metaclass/vtable, actual BTI/B branch targets, retained owners, exact closure and no stubbed or missing USB imports.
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

- `device`: [05ac:12ab at Device Speed 4 with a USB 3 cable; Trust accepted on the panel; a Mac reported Device Paired, then AMDeviceValidatePairing and AMDeviceStartSession succeeded.](https://github.com/UniXNU/QcomDwc3/blob/e4efe95c903a737e0f5955e5b50a8fb4d2a7d718/README.md)
  Command: <code>fastboot boot boot.img</code>. Revision: `1edc1ca7fc87defa8b2231254667ad4085320706`.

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

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained bidirectional traffic pass with the selected firmware.

### Current limits {#network-limits}

- Current-image device checks pending: cancellation/timeout completion, runtime signal display, Data firmware startup, throughput, jitter and heat.

### Next action {#network-next_action}

- Complete the pending device checks and tune packet processing, scheduling and power from the measured results.

### Evidence {#network-evidence}

- `host`: [The signed supplicant links openlog and vsyslog, and the staged job runs it with -q -s and no StandardOutPath or StandardErrorPath. Ath12kWifi tools/test-supplicant.py passes with the syslog build.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/scripts/build-wifi-userspace.py)
  Command: <code>python3 scripts/build-wifi-userspace.py OUT ios27</code>. Revision: `9938cf3015072035fc0e27eed76c6b474ff26846`.
- `host`: [ASan/UBSan fixtures pass with simulated radio operations; the lifecycle releases 287 tracked allocations. Production audit: 125 objects, 13 XNU imports, zero missing imports and zero duplicate definitions. Kernel, payload and packed-image checks pass.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados27-wifi-mainline-migration.md)
  Command: <code>python3 scripts/check-wifi-association.py</code>. Revision: `fa9af675a5c56e27e1aaf0693c77939a4641a3ef`.
- `device`: [Wi-Fi toggling, SSID scanning, WPA2 association, DHCP, traffic and join-result delivery are verified. The current image has been accepted for temporary boot.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados27-wifi-association.md)
  Command: <code>fastboot boot build/wifi-mainline/fix9/boot.img</code>. Revision: `fa9af675a5c56e27e1aaf0693c77939a4641a3ef`.
- `source`: [The launchd cache fixture checks that the Wi-Fi job and other stock jobs retain their settings when the icon service environment is applied.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/scripts/check-wifi-launchd.py)

## Audio {#audio}

`implemented`

### Hardware and dependencies {#audio-inputs}

- ADSP firmware from modem\_a, SMEM, SMP2P, GLINK, the GPR channel adsp\_apps.
- Speakers: six CS35L43 amplifiers on QUP1 SE5 and QUP2 SE0 \(I2C 0x40 to 0x42\), shared reset gpio90, secondary MI2S \(gpio121 to 124\).
- Microphones: WCD938x codec on the TX SoundWire master \(0x6d30000\), reset gpio108, supply ldob15; TX and VA macros.

### Configuration {#audio-configuration}

- audio takes bits \(adsp=2 is required\): any nonzero value serves the audio service, 2 plays a 1.5 s 750 Hz test tone at boot, 4 brings up the microphone path and reads two seconds of capture, 8 runs the lock sound test.
- audio-pa moves the DSP period buffer \(default 0xd0000000\); audio-tone-ms and audio-atten set the tone.
- The payload addon carries hal/ShengAudio.driver under audio/; patches/xnu/zzyd-sheng-audio-addon-mount.patch mounts it over /System/Library/Audio/Plug-Ins/HAL. Its CDHash joins the owner trust cache.

### Procedure {#audio-procedure}

- Read the \[audio\], \[amps\], \[audio-glink\], \[audio-buffer\], \[mic\], \[mic regs\] and \[mic capture\] log lines with scripts/read-sheng-log.py.
- Read \[audio-props\], \[audio-service\], \[audio-io\], \[audio-thread\], \[audio-clock\], \[audio-requests\] and \[audio-sync\] for the iOS path: the plug-in's volume and peak, late and silent periods, write-ahead and read-behind, IO cycle intervals, clock skew, the audio server's IO thread scheduling and host clock, and the plug-in's last start and stop requests.
- Run scripts/check-audioreach-host.py, scripts/check-cs35l43-host.py and scripts/check-geni-i2c-host.py after changing the codecs.

### Development findings {#audio-findings}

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

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- Playback sounds harsh in places; no speaker equalization or protection runs.

### Next action {#audio-next_action}

- Qualify iOS playback and capture across apps and routes, then add speaker equalization and protection.

### Evidence {#audio-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/package/AudioProbe.cpp)
- `host`: [PASS audioreach: 182 checks; PASS cs35l43: 225 checks; PASS GENI I2C: 2169 checks](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/scripts/check-audioreach-host.py)
  Command: <code>python3 scripts/check-audioreach-host.py; python3 scripts/check-cs35l43-host.py; python3 scripts/check-geni-i2c-host.py</code>. Revision: `9e9971883be72b2fd76b8fb552367a9e4940aa63`.
- `device`: [Speaker test tone: DSP mapped the buffer, 155 periods sent and 151 returned, all six amplifiers PLL-locked with no error interrupts. WCD938x enumerated \(manufacturer 0x0217, part 0x010d\). Capture: 200 of 200 periods returned, 191328 bytes, 97 percent non-zero samples, peak 128 in a quiet room.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/scripts/read-sheng-log.py)
  Command: <code>fastboot boot boot.img (adsp=2 audio=6); python3 scripts/read-sheng-log.py --wait 240</code>. Revision: `9e2e6de1e63d9493e841d51c6b41108e75c7d537`.
- `device`: [Playback and recording smooth from the start. Host clock set to 19200000 Hz, IO thread period 409600 ticks. 4822 of 4843 IO cycles 15 to 25 ms apart. Write-ahead 16501 to 19638 frames, skew -474 to 1 frames, 0 late periods.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/scripts/read-sheng-log.py)
  Command: <code>fastboot boot boot.img (adsp=2 audio=14); play music and record in Voice Memos; python3 scripts/read-sheng-log.py --wait 240</code>. Revision: `dea464ef093349dd746582691b0eaa3807fe1441`.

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
- Both cells and the PD adapter read unauthenticated.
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

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- Adapter details shown to iOS come from USB property 6, so every adapter reads as a computer port.
- Charge current stays at 2 A without fuel gauge and adapter authentication.
- A low-battery shutdown panics in vnode\_rele\_ext during unmount.
- Per-peripheral controls and battery publication have separate coverage from system suspend.
- The GPU governor changes level several times a second and spends most busy time at 680 MHz; its effect on frame times is not measured.

### Next action {#power-next_action}

- Take adapter details from property 7.
- Authenticate both fuel gauges, then qualify PPS charge pump charging; Xiaomi adapter authentication follows.

### Evidence {#power-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/package/ShengBattery.cpp)
- `host`: [PASS battery manager: 4074 checks](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/scripts/check-battery-host.py)
  Command: <code>python3 scripts/check-battery-host.py</code>. Revision: `8719a19294bc79eed72366a19070acfd8e131737`.
- `device`: [PPS adapter: 8.72 V at 1.3 A in, battery +1.99 A, 1 to 3 percent in 3 minutes. Mac: PD 5 V at 1.1 A in \(1.2 A limit\), battery +0.25 to +0.4 A on the desktop, 20 to 21 percent. Temperature 31.4 to 32.9 C; full 9353 mAh, design 9800 mAh, 172 cycles.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/scripts/read-sheng-log.py)
  Command: <code>fastboot boot boot.img; python3 scripts/read-sheng-log.py --wait 240</code>. Revision: `8f5d921d7a3b71a20a97f551cad546dc8e2f3700`.
- `device`: [CPU: domain 1 between 499 and 2803 MHz, domain 2 between 595 and 2956 MHz, about 1.2 GHz and 620 MHz mean when idle. GPU: every vote accepted, 61 percent of the time at 680 MHz at 7 percent mean busy.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/scripts/read-sheng-log.py)
  Command: <code>fastboot boot boot.img (cpufreq=4 gpu-dcvs=1); python3 scripts/read-sheng-log.py --wait 240</code>. Revision: `a338c71a6f83809c84686b4996478f1c4cd3f3ab`.
- `source`: [The GPU hard interrupt schedules CP preemption completion on a high-priority thread call that can take the submission mutex.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/package/GpuPowerProbe.cpp)

## Image assembly {#packaging}

`implemented`

Components: `DarwinBoot`, `XnuPrelink`, `SoftwareAES`.

### Hardware and dependencies {#packaging-inputs}

- Prelinked kernel, hardware DTB, generated ADT, trust cache, Data seed, platform identity and firmware DTB.

### Configuration {#packaging-configuration}

- The 27 archive recipe builds the fileset comparison kernel with --lto; the reference builder validates its inputs and output digest before reuse.
- Payload volume is 208 MiB. kernel.patch\_series selects ARM64, SoC, OS and device series in order.

### Procedure {#packaging-procedure}

- Build kernel and package, then payload with --unique-chip-id and the selected trust-cache/Data inputs.
- Run ./unixnu bootimg -D ../UniXNU-sheng --uefi ../uefi-sheng --dtb &lt;firmware.dtb&gt; and inspect the assembly report.

### Development findings {#packaging-findings}

- 2026-11-17: original-cache Layout with current USB-omitted native sizes passes profile39, device43 and full57 closures. Device-only reduces native TEXT hole slack to 39 KiB; code slack112 KiB and DATA slack32 KiB remain. These are baseline budgets, not proof the new native USB objects fit. Existing collision checks remain active and the new prelink gate rejects missing/stubbed USB-owned imports even with allow\_missing. Actual Mach-O object sizes and final package are required. The previous assertion that USB roots necessarily shift the code end is superseded by the exact-cache measurements.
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

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- Device logging confirms the reference/import repair passed corecrypto initialization and reached the native legacy-display constructor. The next failure exposed unrelocated absolute adapter branches. Hardware verifies the branch repair and vnode descriptor repair through OS/SystemCryptex mounting. The final collection still reports two unresolved data references and 24 trap references; later boot validation must be recorded separately.
- Image output depends on the selected ABI audits, firmware and volume policy inputs.

### Next action {#packaging-next_action}

- Attach artifact paths and exact source revisions to the next image build record.

### Evidence {#packaging-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/patches/xnu/series)
- `source`: [The 27 archive recipe explicitly selects --lto for the fileset reference. The common builder invalidates stale references and handles LTO link objects; XnuPrelink records the recovered 24A446 ABI identities.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/board.toml)
- `source`: [Historical working-tree observation: sheng b714917c, iPadOS 27.0.1 24A446, boot-prelink-fixed.img: instruction fetch abort at 0xfffffff00dbb4c74 with LR 0xfffffff00b5a3340 in native\_legacy\_display\_allocate. Corecrypto and SourceStorage initialization had completed.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados27-startup-repair-2026-11-02.md)
- `source`: [Historical working-tree observation: 62 prelink regressions pass. The packed kernel has 266 fixed original-function branches \(205 mobile graphics, 51 HID, eight IOSurface, two GPU\), preserved absolute GOT values and no additional native external branch instructions. This is host evidence, not a desktop boot result.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados27-startup-repair-2026-11-02.md)
- `source`: [Historical working-tree observation: sheng b714917c, 24A446: NativeLegacyDisplay and NativeHidInput initialized, APFS mounted the root OS and SystemCryptex, then load\_init\_program stopped with offline scratch Data mount failed: 2. The payload lacked initrd and PackedRAMDisk.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados27-startup-repair-2026-11-02.md)
- `source`: [Historical working-tree observation: Recovered runtime inputs match boot-framepath.img: seed 1bde7901df3acd0e8a14cd89928bedc12c07ef2128c6bce18ffccf3611a666a3 equals the existing data-seed-215g-skipca/data.dbr. The payload includes the original owner trust cache and GPU addon, required ADT placeholders and 870-byte normal arguments without autoreset or data-reset. Checks cover 266 branches, five absolute data symbols and 189 vnode descriptor pointer sites. Local inputs are stored in the ignored UniXNU unixnu.local.toml.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados27-startup-repair-2026-11-02.md)
- `source`: [Historical working-tree observation: The repaired v4 kernel and restored runtime inputs ran to the 120-second auto-reset deadline: log state 2, 61 rounds, zero write errors and no panic. SpringBoard PID 30, backboardd PID 61 and wifid PID 49 are present. The diagnostic image differs from the normal payload only by autoreset=120. Visual presentation was not verified. Two unresolved data imports and 24 trap references remain outside this boot qualification.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados27-startup-repair-2026-11-02.md)
- `source`: [The iPadOS 27 payload runtime prepares IPSW trust modules, source-built GPU/audio addons and explicit first-install Data before kernel compilation. Existing installations reuse the original seed; its content hash and UUID are recorded. The normal board arguments now include the validated persistence, GPU, display and log switches without relying on unixnu.local.toml.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/board.toml)
- `source`: [The package workflow selects the repair UniXNU revision, restores or imports the original Data seed, and preserves a seed backup. Cache loss fails unless first-install generation is explicitly selected. Rebuilding the full reference exposed lost order matches for IOCircularDataQueueCopyLatest and get\_aiotask; the fixture now fixes both identities and the profile rejects new unresolved references.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/.github/workflows/package.yml)
- `source`: [The iPadOS 27 payload sets two environment variables for iconservicesagent in the launchd service cache.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/board.toml)
- `source`: [Global AppSync scope, on-device signature repair, dynamic kernel trust, native ABI observations and successful host/kernel/payload/boot-image builds with the concurrent backlight sources. Original Data is preserved. The combined image was accepted by fastboot boot on b714917c; desktop and application behavior remain to be observed.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/reports/ipados27-appsync.md)
- `source`: [On macOS the keyboard firmware image is placed in \_\_DATA,\_\_firmware.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/scripts/build-gop-legacy-display-27.py)

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- Serial or framebuffer diagnostics, panic region, boot checkpoints and a recovery path.

### Configuration {#diagnostics-configuration}

- boot-progress=2 enables checkpoints; source and image revisions accompany every log.
- On the iPadOS 27 native source path, log=1 plus boot-ui-trace=1 starts a separate process-capture worker. boot-ui-focus3=chronod adds the display-query client to backboardd and SpringBoard. Arm64e return-address PAC is stripped for diagnostic stacks.

### Procedure {#diagnostics-procedure}

- Run the existing check for the changed area and keep its command, output and input revision.
- Record the last completed checkpoint and the first failing operation; link the captured output.

### Development findings {#diagnostics-findings}

- 2026-11-17: enable log-gpu=1 log-display=1 log-power=1 in iOS builtin arguments alongside gpu-selftest=1. log-power preserves CPU wake/completion and GPU DCVS rows; absence without that group does not prove failed initialization. Keep armcpu-edge unchanged for this combined build. U first BoMap Busy was a test-address conflict; P Unsupported was obsolete open type0. Upstream reports stock J820 15 MiB inactive hard and1224 MiB active soft iconservice limits; no blanket jetsam or sandbox override is applied.
- \[gpu dcvs why\] rests= counts the pauses the governor saw; 0 over a run with pauses means every idle window was taken as work.
- \[gpu switch timeout\] keeps the CP state \(the \[gpu stall\] words and the ring progress words\) of the first two ring switches the CP never finished.
- \[map met\] follows \[map fails\]: what the last refused GPU mapping asked \(address, bytes, 'again' where its handle was mapped already\) and the mapping at or past that address. A kernel memory allocation that fails prints a kmem\_alloc line in the message stream: size, flags, result, the free, reserved and wired page counts, the kernel map's bounds and its ranges. \[memory outside\] gives the pages the kernel adopted and left; \[gpu bring-up\] keeps the GPU probe's rows in the order they were set with its stage and the first failed kernel allocation; \[touch cost\] counts the touch thread's interrupts, wakes, reads and their time; \[cmdline\] shows what the kernel parses. autoreset marks the bootloader cell and arms the hypervisor watchdog as the first thing after the scheduler starts.
- Every slot has a \[cmdline\] row: the length of the command line the kernel parses, whether autoreset parses, and its last 80 characters.
- diag=1 keeps the normal board rows and the message stream and adds \[diag msgs\], the latency lines of the kernel messages new in each round. Every slot has \[log round\] \(last, longest and slowest step of a round\); a watch thread reports a round running over 10 s, and the panic flush names the step a round was in and marks a panic that left no text. New rows: \[gpu jobs\]/\[gpu long\]/\[gpu slow\], \[gpu kick\], \[gpu pool views\], \[edge queued\], \[cs sha\]. Not yet run on hardware.
- macOS 27.3: gpu-bundle-system=1 \(the Metal plugin only through a union over /System/Library/Extensions, /Library/GPUBundles covered\) left WindowServer without a Metal device: IOGPU's trusted-bundle check refuses the plugin there, WindowServer aborted in WSSystemCanCompositeWithMetal \(run64\). It stays off.
- The board log gained rows for fence wakes, GPU maintenance by kind, submission time, GPU priority requests, CPU wake and timer statistics, UFS command paths, code signature preparation, the Edge scheduler and stuck threads with the waited object and file. Rows that divide ticks by the counter frequency read 1.25 times high on macOS, whose timebase is scaled to 24 MHz.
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
- Full image extraction verifies the Bluetooth startup, protocol, DMA, transport, firmware and diagnostic exports. The panic screen remains enabled with no automatic reset.
- Cache-loader capture uses the log writer's relative boot time and requires cache-log=1. On a 24A446 launchd cache failure this flag also records the parser input length, head, trailer and complete FNV-1a hash through bounded copyin reads. Bluetooth allocation failures emit one cached selection row without rescanning MMIO.
- The \[usb\] rows report QcomDwc3 state from native\_usb\_stats. The boot log allocates its large buffers at run time, including the 128 KiB message ring, because the kernel's \_\_DATA has no room with the USB stacks prelinked.
- UFS log version 5 writes per 2 s round only the used blocks of the text slot, the message-area blocks that new kernel messages reached, and the header. The message area is a ring of the message stream \(msg\_mode 1, msg\_head bytes appended\); the panic flush and diag=1 write the linear form \(msg\_mode 0\). read-sheng-log.py decodes versions 1 to 5, and check-boot-log-host.py covers wrap, quiet rounds, a replaced kernel ring and a failed write.
- The \[data\] DIO row reports Data disk requests \(count, MiB, time, lock wait, longest\), synchronize calls, the store window's UFS commands, the command slots \(in use, peak, waits\) and the root window reads with their transport and integrity check time.
- package/linux-log/ufsbench.c is a static aarch64 Linux program without libc: O\_DIRECT reads of a fixed-seed sequence of offsets at queue depths of forked processes, one line per test with IOPS, MB/s, mean, p50, p99 and longest latency.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- Source references in this record describe implemented behavior. Host and device status require their respective evidence entries.

### Next action {#diagnostics-next_action}

- Add captured host or device evidence when repeating a checkpoint on a known image.

### Evidence {#diagnostics-evidence}

- `source`: [Implementation and configuration described in this section](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/scripts/read-sheng-log.py)
- `host`: [151 rounds over 2254981 stream bytes write 635 message blocks; a quiet round writes none, a failed write is retried by the next round, a replaced kernel ring restarts the stream once, and read-sheng-log.py returns the newest 131072 bytes and every slot. The kernel arm64e command compiles BootLog.c.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/scripts/check-boot-log-host.py)
  Command: <code>python3 scripts/check-boot-log-host.py</code>. Revision: `2a7187d270fdb20244353e7b949e60fdb5cc960a`.
- `source`: [CLI1 header flag 1 identifies exact user-mode samples with the interrupting CPU ID in the wait field. The target CPU records its own timestamp, PC, LR and FP. CPF1 records the policy vote and EPSS domain state per governor window.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/package/BootUiTraceProbe.c)
- `host`: [The shared sampler retains the three expected return addresses for a blocked thread. The regression covers the TH\_WAIT \| TH\_RUN transition observed in boot 6ba5a54e, terminating threads, missing or out-of-stack saved state and a wrapping frame address.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/scripts/check-boot-ui-trace.py)
  Command: <code>python3 scripts/check-boot-ui-trace.py</code>. Revision: `571fcc972a4ea3e8c402183ba98a0a8f67a4750a`.
- `source`: [With cs-profile=1, exact cross-calls target the SpringBoard main thread. The trace includes Mach wait durations and destinations, per-core PMU availability, EL0 instructions and cycles, and sampler time.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/scripts/sheng-springboard-profile.py)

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
- `host`: [27 patches on xnu-12377.121.6; mach.development.bcm2837 links, 19789128 bytes, arm64e MH\_EXECUTE with LC\_DYLD\_CHAINED\_FIXUPS \(pointer format 7\). The prelink step stops: the input is MH\_FILESET.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/configs/sheng_ipados26_defconfig)
  Command: <code>./unixnu defconfig sheng_ipados26_defconfig -D ../UniXNU-sheng; ./unixnu kernel -D ../UniXNU-sheng</code>. Revision: `4ed86f68213ed7dc83726987c2d3a78b7c16114a`.
- `host`: [298 entries, base 0xfffffe0007004000, 585131 fixups in pointer format 8, 0 symbols in every entry. For the 31 prelink roots \(30 with code, 7 kernel resources\): 1864 kernel targets, 47807 pointer sites, 42027 branch sites.](https://updates.cdn-apple.com/2026SpringFCS/fullrestores/140-25976/000BB0A6-045B-47FF-AE4E-D8BF722E24FD/iPad17%2C1%2CiPad17%2C2%2CiPad17%2C3%2CiPad17%2C4_26.5.2_23F84_Restore.ipsw)
  Command: <code>parse LC_FILESET_ENTRY, LC_DYLD_CHAINED_FIXUPS and kext __TEXT_EXEC branches of the decompressed kernelcache</code>. Revision: `4ed86f68213ed7dc83726987c2d3a78b7c16114a`.
- `source`: [The XNU patch records Mach receive waits for the selected thread and handles trapped PMU reads during profiling.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/patches/xnu-12377/sheng-main-thread-profile.patch)
- `device`: [iPadOS 27.0.1 \(24A446\): the app installs over USB, launches and stays usable, with no EXC\_GUARD or SIGBUS.](https://github.com/aipxu7xs/UniXNU-sheng-dnuya/blob/aa2577f27d2542132662e719b155a4cc16d95095/patches/xnu-12377/sheng-appsync-user-trust.patch)
  Command: <code>ideviceinstaller -i &lt;unsigned, decrypted arm64 IPA&gt;; launch the app; idevicesyslog</code>. Revision: `f188b857dd6443e6f81ccebd69d99a3d133585a1`.

</div>
