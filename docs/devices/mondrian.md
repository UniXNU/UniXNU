# Redmi K60 \(mondrian/SM8475\): UniXNU UEFI bring-up

[Emilelu/UniXNU-mondrian](https://github.com/Emilelu/UniXNU-mondrian)

<div v-pre>

Redmi K60 \(mondrian/SM8475\), branch feat/ios27: iOS 27.0.1 \(24A446\) as an iPhone 16 Pro Max \(iPhone17,2\), arm64e, on xnu-12377 with the Darwin 26 calls. main remains the iOS 16.6.1 port.

Source record: [porting.toml](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/porting.toml), `dbef68d61974ff5e39310f653d148679b9d67fda`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [ios27-arm64e](#ios27-arm64e) | `implemented` |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `device-verified` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `device-verified` |
| [Image assembly](#packaging) | `host-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |
| [cellular](#cellular) | `planned` |
| [camera](#camera) | `planned` |
| [sensors](#sensors) | `planned` |
| [thermal](#thermal) | `device-verified` |

## ios27-arm64e {#ios27-arm64e}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `XnuPrelink`.

### Hardware and dependencies {#ios27-arm64e-inputs}

- iOS 27.0.1 build 24A446 iPhone17,2 IPSW; the URL, the size and both hashes are in profiles/os/ios-27.0.1-24A446/profile.toml.
- XNU xnu-12377.121.6 with the Darwin 26 syscall and KPI patches from the arch and OS layers.
- The SM8475 patches/xnu-12377 series \(UniXNU-sm8475-common, branch feat/xnu-12377\).
- Xcode 26: xnu-12377 uses the four-argument \_\_ptrauth qualifier and older clang cannot compile it.

### Configuration {#ios27-arm64e-configuration}

- board.os\_profile = ios-27.0.1-24A446; the profile sets arch = arm64e and page\_size = 4096.
- configs/mondrian\_ios27\_defconfig is the stage-0 kernel: storage, display and GPU are off so the first failure is not hidden behind a driver ABI.
- The payload arguments are cupid's stage-0 list. The device series carries two upstream patches \(ptrauth-string-discriminator.patch, because Apple clang's four-argument \_\_ptrauth does not parse on the Linux toolchain, and armcpu-sleep-hook.patch, because ArmCpu's weak\_import hook has no definition and ld64-port rejects it\) plus the twenty-two-patch Bluetooth series 0500-0523, 0525 and 0526; docs/plans/BT-IOS27-PORT.md describes the series and the hook adaptations.

### Procedure {#ios27-arm64e-procedure}

- F0: boot the PAC probe from the iOS 16 line \(ios-mondrian shim/pac.c\) and read FEAT\_PAuth, the EL1 key registers and PACIA/AUTIA from the panel.
- F1: scripts/install-os-profile.sh, then ./unixnu defconfig mondrian\_ios27\_defconfig and build with Xcode 26, or with the Linux toolchain of scripts/linux/setup-toolchain.py \(--skip-prelink until the reference exists\).
- F2: prelink the 24A446 fixture against the board kernel and boot until bsd\_init.
- F3: bring PongUfs to the 27 storage ABI and build the userdata image with ./unixnu userdata --os 27 on macOS.
- F4: panel first frame, then touch.

### Development findings {#ios27-arm64e-findings}

- 2026-11-18: iOS 27.0.1 \(24A446\) runs on xnu-12377.121.6 with the Darwin 26 system calls added; Apple has not published a Darwin 26 XNU.
- cupid \(SM8450\) reaches BSD init with this profile and panics on root mount because it has no SM8450 UFS block driver; mondrian already publishes APFS windows through PongUfs on the 16.6.1 branch.
- sheng \(SM8550\) booted macOS 27.3 arm64e. arm64e on SM8475 has not been measured yet.
- The 24A446 iPhone17,2 kernelcache is MH\_FILESET with 305 entries; its decompressed hash and the AMFI early-init address are pinned in the profile.
- 2026-11-18 stage-0 preflight: the device repository's drivers/ArmCpu and drivers/ArmDTPlatform were the iOS 16 hand-written drivers. A device-origin directory outranks the catalog component of the same name, so both silently replaced the catalog pair and the first kernel preflight failed with 'Build inputs missing: ArmCpu/ArmCpuSleep.h'. Both are archived outside drivers/; the stage-0 set now resolves to the catalog ArmCpu \(which registers and starts CPUs itself\) and catalog ArmDTPlatform \(clock-registration hook instead of the boot-epoch sample\).
- 2026-11-18 publication: both branches are on xNekom's forks \(feat/ios27 on UniXNU-mondrian, feat/xnu-12377 on UniXNU-sm8475-common\). feeds.toml names the SoC fork and pins 20a30fd, so the xnu-12377 series resolves from a clean checkout; --local-module is no longer needed.
- 2026-11-18 F1 kernel: 77 patches applied and the arm64e kernel linked on Linux \(MH\_EXECUTE ARM64E USR00, NOUNDEFS PIE, minos 27.0, sha256 9349591f793bd4821ff38eb26e65e0eac730c355083dfa66856a69ef256da63a\). The prelink waits for the macOS fileset reference; the payload is built and carries the same kernel byte for byte.
- 2026-11-18 F1 payload: payload.img \(192 MiB FAT\) holds EFI/UniXNU/Payloads/kernel.macho with the kernel's sha and a 14,684-byte ADT; the ADT's unique-chip-id is the synthetic MONDRIAN ECID \(0x4d4f4e445249414e\) the 16.6.1 line used. The image is not bit-reproducible: a rebuild produced 0b465441e4950f1b8b1669f93e1aca850a77e85270e69a14b44b6d6b11e99e with the same kernel because devicetree.py writes a fresh /chosen/random-seed, so the physmap slide changes per payload build.
- 2026-11-18 F1 seed: adt.random\_seed now pins /chosen/random-seed \(256 bytes of 0x11, the reference board table's value repeated to fill the four seeds xnu-12377 reads\), through patches/unixnu-core/deterministic-platform-seed.patch. Two payload builds then produce a byte-identical 14,684-byte ADT, and only 21 bytes of the FAT image differ \(mtools directory timestamps\), so the physmap slide no longer moves between builds; ios-mondrian-traps.md measured about one random slide in three dying in pmap\_map\_bd.
- 2026-11-18 F1 firmware: the EDK II CLANGPDB build of the pinned uefi-mondrian \(9b79562, Mu\_Basecore 6f805f2 plus the five Resources/MuPatches fixes\) completed on Linux with nasm 2.16 and acpica-tools 20230628 into a 3,145,728-byte SILICIUM\_UEFI.fd \(sha256 9969a6ab28ae95e9ca6811983d5d6084eca2e4bb7ac4e1a620626f468925522c\). The volume is not reproducible by design \(FIRMWARE-REBUILD.md section 2\); whether it finds the payload is a device measurement.
- 2026-11-18 F1 boot image: boot/boot.img is 201,887,744 bytes \(sha256 badefda4318e5e5614277943484b471c4e782f8919d7c9f9aa844474355ab0d1\) with an ANDROID\! v4 header \(1584 bytes\): gzip\(112-byte shim + the 3 MiB FD\) plus a 4,024-byte appended DTB, and the payload image as the ramdisk. It is byte-for-byte what fastboot boot would send; nothing has run it because there is no board on this host.
- 2026-11-18 F2 reference on Linux: the non-LTO fileset reference links once the two LLVM profile-runtime calls XNU's PGO support makes are stubbed \(patches/unixnu-core/fileset-reference-linux.patch\); cctools ld64 cannot read bitcode and the pinned LLVM 24 has no llvm-link, so --lto stays a macOS job. mach.release.bcm2837.unstripped.noctf is 17,432,216 bytes, sha256 6bbb66dc3de76ab2ef3352d50f3fba1fa63181a07843a745a5b2e34a7327a458.
- 2026-11-18 F2 prelink: the 24A446 kernelcache came from Apple's CDN with HTTP range requests \(never the 12.3 GB IPSW\), and emit\_prelink produced a 93,044,736-byte MH\_FILESET \(sha256 09166aba4bf2706caaed14e6953fec5a2b7dec10c592a7fee77d93cd431a34cd\) with 32 entries, closure 38 and 384 unmapped symbols in 28 bundles on the profile's --allow-missing stub. The matcher crashed on a reference symbol outside every section \(section\_of answers '?'\); patches/xnu-prelink/reference-sections.patch compares section names and skips those. mapping\_complete and loadable are false until a device run.
- 2026-11-18 F2 boot image: boot/boot.img 201,887,744 bytes sha256 17aa7fd959c4ddaa236f09dbe1d7cd1363d77737419aeb90afe75e9aa4ae4cce carries the prelinked fileset in payload.img \(sha256 4189bd98e78c9cf859856b51fbf1575b85c0050befaa515db6cfd47619bef32e\) and the firmware volume of that build \(sha256 a182fdb39edbfb16e87f3f9caa6de51729bd0d7da22e58689212a8075d3ef293\). The firmware is rebuilt per run and is not reproducible, so its hash identifies this build only.
- 2026-11-18 F3 userdata on Linux: the OS \(8,448 MiB\) and SystemOS \(2,240 MiB\) members are AEA archives; ipsw.py now calls \`ipsw fw aea\` off macOS instead of /usr/bin/aea, and the decrypted raw disks match the profile pins exactly \(OS 10,223,616,000 bytes sha256 4b8719fe44a2b80cba9e108ebcec91b6b8a03a3c3ffe353befce3b100f2e6f25, SystemOS 6,023,020,544 bytes sha256 f6d10101770604271c332d27290a48558ceb34f041c4020aae07ee6ca80dbb1b\), so the Linux path reproduces the macOS result. userdata-root.img is 16,247,685,120 bytes in a 32 GiB partition \(sha256 b6de43820402dc3919f5b9dc08b0fbf5c836d64af23acbcdbc335eeffd64eb43, manifest f3983019...\). Nothing flashed: fastboot flash userdata wipes Android data and needs a deliberate decision.
- 2026-11-18 F0 partial: the ios-mondrian PAC probe ran on the board and printed ISAR1=0x0010011101211052, ISAR2=0, APA=5 API=0, and then 'RESULT no FEAT\_PAuth'. APA=0b0101 is FEAT\_PAuth with EPAC and PAuth2, so the hardware does have PAC \(Armv9 requires it\); API=0 only means the generic keys are absent, which arm64e never uses. The probe's gate required apa &amp;&amp; api &amp;&amp; gpa &amp;&amp; gpi and read GPA/GPI from \[15:12\]/\[19:16\] \(JSCVT/FCMA\) instead of \[27:24\]/\[31:28\], so its verdict is a bug, not a measurement. The capture does not contain the key-register or PACIA/AUTIA steps; the probe in ios-mondrian shim/pac.c is fixed and rebuilt, and one boot with the recorded hash is what F0 still needs. The image that produced this capture \(iOS 16 shim\) had no recorded hash.
- 2026-11-19: the staged Bluetooth series builds and prelinks on a Linux runner. GitHub Actions run 44395638974 \(head 6f27fbc\) applied 96 patches, including 0500, 0502b, 0501, 0502 and 0507-0522, and wrote kernel/kernel.macho \(93,077,504 B, sha256 bf737397a915fd659d9c1a89c0addd7263d6a6190f3071d5c9311c544f1d8122\) and payload/payload.img \(201,326,592 B, sha256 36e0014faade8601d517608ab0d3916c2fccb5cec9cdf1ea911a9292d58eaeb4\). The kernel carries the qbt transport strings and the 0520 control alias; no hardware has run it.
- 2026-11-19 F1 build with the 0523 reclock: the series is twenty Bluetooth patches \(0500, 0502b, 0501, 0502, 0507-0512, 0514-0523\). GitHub Actions run 44466443708 \(head b689f94, 05:37:28Z to 05:52:57Z\) built and prelinked it: kernel.macho 93,077,504 bytes sha256 04765d4eb2a1bb6c953ded6009af9733026477e6d4d2255332c76842eccd870b, payload.img 201,326,592 bytes sha256 d571b254de20625c63441764ee3a80ca567ed55808add3aff1aabdf09aa2d7f1, xnu-patches.list 97 entries with 0523 last, and the kernel carries the \[bluetooth sk\] TIOCSETA log. Textual series validation: qbt\_k60.c 65e29a1a, qbt\_transport.c 5a80bb03, qbt\_transport.h b0cb4d13. No hardware has run it.
- 2026-11-19 the device-tree node and the third CI run: dts/mondrian.dts carries a root bluetooth node \(device\_type bluetooth, compatible qcom,wcn6855-bt, unixnu,adt-name bluetooth, transport-encoding 1, transport-speed 3000000\). GitHub Actions run 44470953368 \(head 5f4c895, 9m12s\) built and prelinked it; the payload ADT carries the /arm-io/bluetooth node \(bluetooth twice, compatible and transport-speed once\). No hardware has run it.
- 2026-11-19 the iOS 27 userland half built offline: the 24A446 root file system \(AEA, decrypted with ipsw fw aea 3.1.749\) yields a bluetoothd whose SHA-256 cfd94854d0a2efd3ca4a2de6e55349f43fd0d274a4b8bfa9937f29d9f7208cb1 matches the QcaBluetooth native\_ios27 lock, and scripts/build-bluetooth-userspace.py produced signed BlueTool \(sha256 aef741399ef23d3283721a708ff78a2ad6d9ea64357229cf2d11564dafe73d9f\), re-signed bluetoothd and QcaBTType0.dylib plus 40 firmware files. A Command Line Tools only Mac needed scripts/toolchain/; the payload still does not mount the OS image because payload.runtime is not enabled.
- 2026-11-19 the CI chain is green from this branch: runs 44491451065 \(15m29s\) and 44492630013 \(27m50s\) built the twenty-one-patch series, and 44508963818 \(head e837ab4, 14m02s\) passed every step including the new "Check the Bluetooth contract" step that runs scripts/check-bluetooth-kernel.py over kernel.macho and payload.img. Three earlier runs failed before compiling: 44497671661 for a missing profiles/os/ios-27.0.1-24A446/profile.toml \(the install line had been dropped when the CI branch was rebuilt; 38d7404 restores it\), and 44508116480 on \`curl: \(22\) ... 404\` because the toolchain release asset was still a draft and the CDN lagged after publication \(e837ab4 retries the download\). .github/workflows/ios27-kernel.yml now lives on feat/bt-ios27-port, so ci/ios27-kernel carries no unique content; .gitignore keeps firmware/bluetooth/qca/\*.bin tracked \(four NVM files were untracked while the manifest listed 106\), and check-bluetooth-dt.py plus check-bluetooth-userspace.py with their tests moved here from the iOS 16 line. This branch is the kernel and the device tree only: \[payload.runtime\] is not enabled and 0521 is a blob stub, so the iOS 27 baseline is not a working Bluetooth stack.
- 2026-11-19 marconi-trace 反汇编 20G81 bluetoothd：\`marconi-bt\` 与 \`bluetooth\` 是同一个 helper 的两次 IOServiceNameMatching（&\#123;IONameMatch&\#125;）调用，各读一次 IODeviceTree 递归的 local-mac-address；第一条失败才打印 Unable to match / all 00s 两句，第二条在 0509/0524 发布的 bluetooth 节点上成功并 setenv BT\_DEVICE\_ADDRESS ⇒ MAC 已有来源，补 marconi-bt 别名只消一条日志、不改行为，故不做。
- 2026-11-19 runtime mount: 0526 adds native\_bt\_runtime\_prepare\(\), which under the boot argument k60bt-runtime=1 installs the GPU addon carrier and mounts /private/var/ngpu/bluetooth-lib over /usr/lib and /private/var/ngpu/bluetooth-bin over /usr/sbin; it is inert without the argument and was text-verified on the 12068a8 tree \(kern\_exec.c 5da7db94\). docs/engineering/IOS27.md now states the two series are separate \(227 entries vs 24, xnu-8796 vs 12377, both 4 KiB but by different means\) and that the ios27 defconfig is stage-0: it stops at bsd\_init.
- 2026-11-19 the official page step 6 platform check exists for K60: \`scripts/check-bluetooth-geni.py\` extracts qbt\_geni.c, qbt\_geni.h and qbt\_geni\_regs.h from 0500 and builds them against \`scripts/tests/fixtures/bt-geni-model.c\` under ASan/UBSan. Eight scenarios, 64 assertions, 36 registers, hardware\_verified always false; the CI job runs it next to the contract step.
- 2026-11-19: \`scripts/check-bluetooth-gic.py\` covers the second step-6 check, the shared interrupt controller: it splices the two SPI blocks of \`drivers/ArmCpu/ArmCpu.cpp\` into a GICD model, runs 43 assertions and 16 register writes \(619 cold attach, duplicate owner refused without taking a slot, four-slot exhaustion, eight-thread single-flight\) and keeps \`hardware\_verified\` false. The CI job runs it after the GENI step; \`scripts/tests/test-bt-gic-shared.py\` has 20 cases and the checker accepts both \`drivers/ArmCpu\` and \`drivers/armcpu-darwin24\`.
- 2026-11-19: \`scripts/check-bluetooth-power.py\` covers the third step-6 check. K60 has no shared WCN object, so it asserts the order of the porting page instead: seventeen power-on and seven power-off steps, 587/208 with the +32 INTID, 100/60/100/100 ms delays, no rpmh/spmi/pmic token in either body, and a cold boot that logs instead of refusing. Both trees pass 22 checks; 18 host cases; CI runs it against the tree the build just patched.
- 2026-11-19: 0527 completes the runtime mount with the launchd cache. native\_bt\_runtime\_prepare\(\) now also mounts /private/var/ngpu/xpc over /System/Library/xpc after the executables overlay succeeds, because that is the file the framework rewrites with merge\_launchd\_cache\(\) \(BlueTool to root\) and signs with sign\_launchd\_cache\(\); without it xpcproxy keeps starting BlueTool as mobile, which is what the bt-0525 console shows. Both 0526 and 0527 sit inside \#if defined\(XNU\_OWNER\_DATA\_MOUNT\) in bsd/kern/kern\_exec.c, and configs/mondrian\_ios27\_defconfig does not set CONFIG\_XNU\_OWNER\_DATA\_MOUNT, so on this branch the mounts are compiled out: the run 44518998961 kernel carries none of bluetooth-lib, bluetooth-bin or \[bluetooth-runtime\], and check-bluetooth-kernel.py --expect-runtime fails against it by design. That flag is for the F3 build, the first one with Data mounted. The 16.6.1 line is the one with CONFIG\_XNU\_OWNER\_DATA\_MOUNT=y \(configs/mondrian\_defconfig:43\) and it does not carry 0526/0527.
- 2026-11-19: scripts/check-bluetooth-runtime-gate.py makes the Data mount boundary a test instead of a comment: the gate may stay closed without 0526/0527, but it may never open without them, so flipping CONFIG\_XNU\_OWNER\_DATA\_MOUNT=y in configs/mondrian\_ios27\_defconfig cannot land silently. It also reads a patched tree and asserts native\_bt\_runtime\_prepare sits inside the \#if, with 13 host cases; the CI job runs it after the power ladder.
- 2026-11-19: scripts/check-bluetooth-addon-prefixes.py closes the other half of the addon join: the stager reports bluetooth-bin and bluetooth-lib, the framework packs xpc, and 0526/0527 mount those three names below /private/var/ngpu. A rename on one side alone would leave an empty overlay that no build can see, so the checker reads the patches and both builders and fails on a mount no builder packs; a missing framework checkout is reported as a skip, not a failure. Nine host cases.
- The launchd cache is checked before it is mounted. \`scripts/check-bluetooth-launchd.py\` reads the userspace stager report and asserts \`com.apple.BlueTool\` becomes \`root\` with \`EnablePressuredExit\` false and only the four fields \`merge\_launchd\_cache\(\)\` accepts; with \`--cache\` and a framework checkout it re-runs the real merge on the OS \`launchd.plist\` and asserts one job changed, that its \`Label\`, \`ProgramArguments\` and \`MachServices\` survived, and that no neighbouring job moved. The stock 24A446 job is \`mobile\` with pressured exit on, which is why BlueTool answers \`EPERM\` and waits. Ten cases in \`scripts/tests/test-bt-launchd-cache.py\`; the build runs the suite as \`Check the launchd job overrides\`.
- 2026-11-19: the stock BlueTool trace in section 6.3 corrects the bt-0525 reading. \`-R\` never opens a transport: it is \`xpc\_connection\_create\_mach\_service\` plus a run loop. The \`Device not open yet\` line is printed from the XPC \`RunBuiltinScript\` path at \`0x100018be0\`, guarded by the transport-open flag, and a transport opens only through the \`device\` command, which is a \`PF\_SYSTEM\` socket to the \`com.apple.uart.bluetooth\` kernel control. The adapter answers the same mach service without that transport, which is the design, not a defect; whether bluetoothd needs HCI passthrough is open until the Data mount gate closes.
- 2026-11-19: the bluetoothd trace in section 6.4 closes the loop. bluetoothd is a client of \`com.apple.BlueTool\` \(constructor \`0x100401b64\`\), sends only \`RunBuiltinScript\` with script/btaddress and \`RunCommand\` with command, and reads only result, firmware, manufacturer and output, so the adapter is sufficient for that stage. HCI is bluetoothd's own: it probes /dev/cu.bluetooth, /dev/uart.bluetooth, the marconi-bt and bluetooth IOServices, the Apple\* nodes, and \`os\_channel\_create\("com.apple.uart.sk.bluetooth"\)\`. qbt\_transport.c already registers that control \(line 565\) and the nexus provider \(line 372\) plus the 0520 alias \(line 577\), so the kernel is the transport and no HCI needs to pass through BlueTool.
- Enabling \[payload.runtime\] needs a macOS payload host: runtime.py sets request\[os\_image\] whenever bluetooth\_tool exists, and build-boot-runtime.py mounts it through hdiutil \(os\_mount\(\), lines 38 and 50-54\) then checks every staged executable with verified\_cdhash\(\), which needs codesign --display to print a CDHash \(line 96\). The Linux CI installs UniXNU/scripts/linux/codesign, which deliberately does nothing, so bundle\_cdhash\(\) would fail with no CDHash instead of emitting an unsigned addon; the plutil shim is real, so only the launchd merge half would work. F3 therefore runs on macOS, or the framework grows a Linux CDHash path.
- scripts/check-bluetooth-payload-host.py reports whether a host can build the \[payload.runtime\] addon: the board block and its bluetooth\_tool, the framework mounting through hdiutil and reading a CDHash, and the host having both tools with codesign printing CDHash=. On WSL the block is absent, the framework is correct and the host is unable \(no hdiutil, the codesign shim prints no CDHash\); the checker exits 0 as a report and --require/--require-runtime gate a real payload host. 12 tests.
- 2026-11-20 offline probe audit: objdump of the image behind the second capture shows KEY\_REGS shifted one op2 \(APIA wrote APIAKEYHI and APIBKEYLO, APIB ended on the unallocated S3\_0\_C2\_C1\_4, and APIAKEYLO was never written\) and exc\_common loading the stashed x29/x30 at \[sp, \#256\] instead of \#272 and returning with add sp, \#240 for a 272-byte frame. The patch now carries the corrected table \(op2 0..3 for A/B and D/A-B, 0..1 for A-G\), the frame arithmetic, and SCTLR/TTBR0/TCR in the panic report. The private build is 589,824 bytes sha256 8b63d411a7dd75a1faac684bdbc27b448e47e1f1a1fc8024b65b1739fbb311d3; the data abort itself is still unexplained because an unallocated msr should UNDEF, not data-abort, and that image did not print ELR.

### Completion criteria {#ios27-arm64e-completion}

- The arm64e kernel reaches bsd\_init on the board, the OS volume mounts, and SpringBoard draws and accepts a tap.

### Current limits {#ios27-arm64e-limits}

- F0 is half measured: FEAT\_PAuth is present \(ISAR1 APA=0b0101\) but the key-register write and the PACIA/AUTIA round trip have not run; no capture from this branch's build exists yet.
- F1 is complete on this host; F2 has a prelinked fileset but mapping\_complete=False \(384 symbols on the --allow-missing stub\) and loadable=False until a device run.
- The reference is non-LTO: a reference rebuilt with Xcode 26 would model the original function order better and could recover some of the 384 unmatched symbols.
- F3's userdata image exists but the storage driver has not been ported: the stage-0 kernel still boots with storage off, so nothing on the board can mount those volumes yet.

### Next action {#ios27-arm64e-next_action}

- Boot the rebuilt PAC probe \(ios-mondrian shim/out/shim-boot.img\) and read the key-register and PACIA/AUTIA lines; that closes F0.
- Then fastboot boot the F2 image with the CDC-ACM capture attached.
- Port PongUfs to the 27 storage ABI and turn storage back on in the stage-0 defconfig; the userdata image is ready to flash once that works.
- Rebuild the LTO reference with Xcode 26 if the 384 unmapped symbols turn out to matter.

### Evidence {#ios27-arm64e-evidence}

- `source`: [arm64e, page\_size 4096, xnu 12377.121.6, iPhone17,2 IPSW pins and prelink fixture](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/profiles/os/ios-27.0.1-24A446/profile.toml)
- `host`: [granules: 4 KiB BCM2837, TCR\_EL1\_BOOT=0x00000022a5192519, ARM\_PGBYTES=4096. TG0 = 0 and TG1 = 2, ARM\_PGSHIFT = 12 against the pinned xnu-12377 tree. The framework check-xnu-granules.py stops earlier on this XNU because 12377 guards board\_config.h with KERNEL\_PRIVATE and proc\_reg.h needs a CPU geometry \(VMAPPLE\); this script adds both defines and asserts the same constants.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/scripts/check-ios27-granules.sh)
  Command: <code>sh scripts/check-ios27-granules.sh ../UniXNU/out/mondrian/ios-27.0.1-24A446/mondrian_ios27/tree</code>. Revision: `ac9718fb1af618d5ce8678d0dc6e8a58f252216f`.
- `host`: [== kernel preflight: 3 selected components - archive inputs present. With the device copies archived, the tree resolves the catalog ArmCpu \(5f370269, ships ArmCpuSleep.h\) and the framework's ArmDTPlatform \(e8bd8d5\), so the missing-input error is gone. The sm8475 feed now resolves its xnu-12377 series from the pinned xNekom fork without --local-module. The build then stops only at the absent Linux clang of /opt/unixnu-linux, which is the next input to install.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/engineering/IOS27.md)
  Command: <code>python3 ./unixnu build kernel --dry-run -D ../UniXNU-mondrian-ios27</code>. Revision: `b79adcbf881fae3c952206fdd53132ad99e9355a`.
- `host`: [kernel/kernel.macho: MH\_EXECUTE ARM64E USR00, flags NOUNDEFS PIE, LC\_BUILD\_VERSION platform 2 \(iOS\) minos 27.0 sdk 27.0, 23684560 bytes, sha256 9349591f793bd4821ff38eb26e65e0eac730c355083dfa66856a69ef256da63a. 77 patches applied; corecrypto \(both namespaces\), ArmDTPlatform, ArmCpu and libpthread linked; the prelink was skipped because the fileset reference is a macOS/LTO artifact.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/engineering/IOS27.md)
  Command: <code>HOME=/home/pedrojuuu UNIXNU_OUT=/home/pedrojuuu/ios27-out python3 ./unixnu build kernel --device ../UniXNU-mondrian-ios27 -j 12 --skip-prelink</code>. Revision: `6079c6776f3179fa8c532f0cfeaaf3d66199ed75`.
- `host`: [payload/payload.img 201326592 bytes sha256 9182a1efa7df8a0c83c18c2f9af2e2161f10f05d2b00d2149c8c0a2713a9be69; FAT contains EFI/UniXNU/Payloads/kernel.macho \(sha256 9349591f79..., byte-identical to kernel/kernel.macho\), kernel.macho.adt 14684 bytes and unixnu.toml with the configured kernel args. The ADT pins /chosen/random-seed, so it is byte-identical across builds.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/engineering/IOS27.md)
  Command: <code>HOME=/home/pedrojuuu UNIXNU_OUT=/home/pedrojuuu/ios27-out python3 ./unixnu build payload --device ../UniXNU-mondrian-ios27 --unique-chip-id 4d4f4e445249414e</code>. Revision: `f2a8b872576b6dd7f2a9736d1f53e9491bed7ffe`.
- `host`: [firmware 3,145,728 bytes sha256 9969a6ab28ae95e9ca6811983d5d6084eca2e4bb7ac4e1a620626f468925522c from uefi-mondrian 9b79562 \(Mu\_Basecore 6f805f2 + five patches\); boot/boot.img 201,887,744 bytes sha256 badefda4318e5e5614277943484b471c4e782f8919d7c9f9aa844474355ab0d1, ANDROID\! v4 header 1584 bytes, kernel 550532 bytes = gzip\(112-byte shim + FD\) + 4024-byte DTB, ramdisk = payload.img byte for byte. Not booted: no board on this host.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/engineering/IOS27.md)
  Command: <code>UNIXNU_UEFI=$HOME/ios27-src/uefi-mondrian sh scripts/build-ios27-linux.sh</code>. Revision: `7cb007602484415b7d51cefcd685b7f437eb9052`.
- `host`: [ok kernel.macho: arm64e MH\_EXECUTE, flags 0x200001 \(NOUNDEFS PIE\), 23684560 bytes; payload kernel.macho identical, ADT 14684 bytes; ADT random-seed 256 bytes of 0x11; chip-id 8140 and unique-chip-id 4d4f4e445249414e; boot.img 201887744 bytes, hdr v4 1584, shim 112 B, FD 3145728 B sha256 9969a6ab28ae, DTB 4024 B, ramdisk = payload.img.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/scripts/check-ios27-artifacts.py)
  Command: <code>python3 scripts/check-ios27-artifacts.py (UNIXNU_OUT=/home/pedrojuuu/ios27-out)</code>. Revision: `44846c22e6f47651aeb2979b8e74bbd096237b88`.
- `host`: [reference 17,432,216 bytes sha256 6bbb66dc3de76ab2ef3352d50f3fba1fa63181a07843a745a5b2e34a7327a458 \(non-LTO, profile runtime stubbed\); prelink over the ranged 24A446 kernelcache produced kernel.macho MH\_FILESET 93,044,736 bytes sha256 09166aba4bf2706caaed14e6953fec5a2b7dec10c592a7fee77d93cd431a34cd, 32 entries, closure 38, mapping\_complete=False, 384 unmapped symbols in 28 bundles, loadable=False; payload.img 4189bd98e78c9cf859856b51fbf1575b85c0050befaa515db6cfd47619bef32e; boot.img 17aa7fd959c4ddaa236f09dbe1d7cd1363d77737419aeb90afe75e9aa4ae4cce. The kit's own 54 tests pass with the section fix.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/scripts/build-ios27-linux.sh)
  Command: <code>UNIXNU_UEFI=$HOME/ios27-src/uefi-mondrian sh scripts/build-ios27-linux.sh</code>. Revision: `2644b5a891fb7dc0c676ef72ad93dd96bbd68ea2`.
- `host`: [OS and SystemOS fetched from the IPSW with HTTP range requests \(8,448 and 2,240 MiB at about 50 MiB/s\) and decrypted by ipsw fw aea 3.1.749; the raw disks carry the profile's pins \(4b8719fe44a2b80cba9e108ebcec91b6b8a03a3c3ffe353befce3b100f2e6f25 and f6d10101770604271c332d27290a48558ceb34f041c4020aae07ee6ca80dbb1b\). userdata/userdata-root.img is 16,247,685,120 bytes, sha256 b6de43820402dc3919f5b9dc08b0fbf5c836d64af23acbcdbc335eeffd64eb43, in a 32 GiB partition; hardware\_tested is false and nothing was flashed.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/scripts/build-ios27-linux.sh)
  Command: <code>HOME=/home/pedrojuuu UNIXNU_OUT=/home/pedrojuuu/ios27-out python3 ./unixnu userdata --device ../UniXNU-mondrian-ios27</code>. Revision: `4fa9319d3b24e8269806af6f03d8e63e32eb0829`.

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `XnuPrelink`.

### Hardware and dependencies {#configuration-inputs}

- Identify the configuration hardware, resources and existing component interfaces for this board.

### Configuration {#configuration-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for configuration.

### Procedure {#configuration-procedure}

- Follow the configuration stage in the porting guide and record the actual commands.

### Development findings {#configuration-findings}

- Migrated from format 1 on 2026-10-28: board.toml is schema\_version = 2 with soc\_source sm8475 and os\_profile ipados-16.6.1-20G81, the SM8475 resources live in UniXNU-sm8475-common, and the board wiring in dts/mondrian.dts.
- Fork audit 2026-10-31: mzyxsl daed6b5d44e3c62978cc0fce4e876ded2a57afc9 imported with provenance. board.toml uses an exact trust-cache list; unixnu.lock matches the explicit SM8475 feed pin. The current payload reader also accepted an exactly equal scalar hash, so the list is schema hardening rather than a proven former build blocker.
- 2026-11-19 01:14: GPU 调频从纯规划接成运行路径（commit 12204b44/70e5fa91/c5a17ef4）：PongAdrenoGmu 增加 XO 忙碌计数器使能/读取与 HFI id 30 投票（100 ms 上限，失败毒化会话），新增 PongAdrenoDcvs 16 ms 线程（50% 目标经 host 测试的 K60GpuGovernor，空闲转活跃给 50 ms 唤醒档），策略函数 k60\_gpu\_level\_for\_khz/k60\_gpu\_wake\_level 放进 K60GpuFreqPlan；boot-arg pong\_gpu\_dcvs=1 默认关闭，pong\_gpu\_max\_level/pong\_gpu\_dcvs\_min/pong\_gpu\_dcvs\_boost\_ms 可调。host 66 项（原 56），平台 archive 424,960 B 含 T \_pong\_adreno\_dcvs\_start/\_PongAdrenoGmuBusyTicks/\_SetLevel；image o 已构建（boot.img 201,887,744 B sha256 b8e44043282a774a2c449a90ac66c582912ca42b3256d7239886718e5c9ffcf2，kernel d2b246bc988d3dd3caf505b2ef194bf38550f37a1a072ae968afbb9ea780ba42，payload 99c2b04d59ef1b32fc9f433f9ee92d12fa51ada7c61fdab23b230f5be035b0bc），参数 gate OK（30 arguments, 605 bytes，探针 board 去掉 applog=1，带 pong\_handoff\_publish=1 与 pong\_gpu\_dcvs=1）；尚未上机，没有计数器读数、投票结果或帧时间证据，也没有触摸/帧信号与温控/电压顺序。

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.

### Current limits {#configuration-limits}

- Hardware inputs and implementation are pending for this board.

### Next action {#configuration-next_action}

- Inventory the required configuration inputs before implementation.

### Evidence {#configuration-evidence}

- `source`: [schema\_version = 2 resolves through the arch, SM8475, 20G81 and device layers; status reports three components and 83 ordered patches](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/board.toml)

## Firmware and boot {#firmware}

`device-verified`

### Hardware and dependencies {#firmware-inputs}

- Identify the firmware and boot hardware, resources and existing component interfaces for this board.

### Configuration {#firmware-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for firmware and boot.

### Procedure {#firmware-procedure}

- Follow the firmware and boot stage in the porting guide and record the actual commands.

### Development findings {#firmware-findings}

- 2026-11-12 boot packaging regression: cand12 \(cba1c0ecad1858a251abc241f5a17989580749a233d5d0cdacc8764869e70c4f\) returned to fastboot without a CDC console. The v4 header declares a 1584-byte structure, but firmware starts at the fixed 4096-byte page; work/touch-gpu/repack-boot.py incorrectly used 1584 as the slot start. The resulting payload begins at 550448 instead of 552960, overwriting the compressed firmware tail. zlib.decompressobj\(31\) accepts cand7 with EOF and an appended FDT, but rejects cand12 with an incorrect data check. The cand12 FAT payload is byte-identical to the current payload.img \(49b60bcbc51307ff449e24e72e1c76dd12621c3ff8d156ebceac4a3d9a126a95\), so recovery can retain all current kernel and userland changes.
- Prior art: scripts/build-bootimg.py:29-47 and the same-SoC work/refs/pong-ios16/scripts/build-bootimg.py:29-47 already use a 4096-byte firmware start, aligned ramdisk and signature offsets. Reuse that v4 layout rather than rolling back functional patches.

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- cand15 restores actual iOS desktop with the current functional kernel unchanged. Touch remains unavailable: live log reaches SE4 protocol1/interfaces1 \(FIFO disabled\) and stops because bitbang-pins roles are absent; no device handshake or contact was observed. Battery correctly reports no authenticated PAS1 handoff and does not publish a fabricated source. GPU execution is not qualified.

### Next action {#firmware-next_action}

- Keep the repaired v4 layout, UFS-only payload and complete CPU/UFS ADT contracts. cand16 native lockscreen is verified, but user sees Press Home to Open, black wallpaper and no touch. Native buttons type2/no menu plus stale MobileGestalt cache invalidation and genuine WallpaperKit7410 selection are implemented for the next candidate; verify actual policy and wallpaper pixels.

### Evidence {#firmware-evidence}

- `device`: [Darwin 24 loader boots the board every time: green bar from Entry.S, then the upstream probe's blue and magenta bars at the kernel entry and just before the MMU comes on. Confirms the 0x480 boot\_args ABI, ADT handoff and framebuffer are live on hardware. A readable kernel panic followed at k60\_fontscale=4 until the CPU start order was fixed; that panic is gone.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/reference/ROUTE-A-18-STATE.md)
  Command: <code>scripts/k60-device.sh boot /mnt/d/Android/k60-ios/boot-darwin24-bc8.img</code>. Revision: `d2af811a6dc9c6225de586e1615ca3824e2edce4`.
- `device`: [console-20261112-103539.log68357B: CDC COM8, original launchd, framebuffer swaps and heartbeats through150s. User confirms iOS desktop, no touch. Image7489cf3172bfd15db989775d900cff367bbac0172f0c5c65b23e745256b5043d; payload kernel994ad402ad8571ef67e732a3d02e3c02abe82608b6612d6b8c8cc8a29aa63f9a unchanged from cand12. Recovery changed packaging and ADT/backend contracts only.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/ops/PITFALLS.md)
  Command: <code>fastboot -s be74ba07 boot E:/k60-ios/boot-cand15-20261112.img; boot_capture2.py --seconds 240 --idle 0</code>. Revision: `5abea9af361ac2331c18f275567915125dc0d5f6`.

## CPU and interrupts {#cpu}

`implemented`

### Hardware and dependencies {#cpu-inputs}

- Identify the cpu and interrupts hardware, resources and existing component interfaces for this board.

### Configuration {#cpu-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for cpu and interrupts.

### Procedure {#cpu-procedure}

- Follow the cpu and interrupts stage in the porting guide and record the actual commands.

### Development findings {#cpu-findings}

- The SM8475 hardware MPIDRs are flat: 0x000..0x700, Aff1 = core index. That is what the vendor device tree and the Android tree carry, and this firmware rejects every CPU\_ON target outside that table. The 4/3/1 A510/A710/X2 grouping seen in Android's sysfs is L2/L3 cache topology, not MPIDR affinity, and the kernel's cluster-type property \(all 'P'\) is what collapses the eight cores into one topology cluster.
- A starting core is matched to its cpu data by MPIDR &amp; 0xFFFF against the ADT's per-CPU reg, and the same value is the PSCI target, so the ADT must carry the real MPIDRs. The board dts must not override the SoC dtsi's cpu nodes: the ADT generator needs their compatible string and their unixnu,cluster-type.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- The eight cores register and the boot CPU takes its first IPI, but no secondary has yet been seen past its own entry checkpoint on hardware.

### Next action {#cpu-next_action}

- Confirm that each secondary CPU runs its own entry checkpoint and serves a timer on the unit.

### Evidence {#cpu-evidence}

- `device`: [Android's device tree carries the eight hardware MPIDRs flat, 0x000..0x700, and boots all eight through PSCI; Android's sysfs reports a 4/3/1 A510/A710/X2 split by cache grouping, not by MPIDR. Our board dts had overridden the cpu nodes with packed 0x0-0x3/0x100-0x102/0x200 values, which broke both the firmware target table and the reset vector's match; the override is removed and the SoC dtsi's nodes are inherited again.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/dts/mondrian.dts)
  Command: <code>adb shell 'cat /sys/devices/system/cpu/cpu*/topology/physical_package_id; cat /proc/device-tree/cpus/cpu@*/reg'</code>. Revision: `e636e445b621bed4fac0069f3604b87061350a8d`.
- `device`: [The Darwin 22 start order in ArmCpu::start\(\) called initCPU\(\) itself, whose trailing signalCPU\(this\) sent the boot CPU a self IPI before cpu\_machine\_init\(\) had set StartedState, so the first IPI tripped the assertion at cpu\_common.c:586 with cpu\_flags 0x2000 against the expected 0x3000. Switching to the Darwin 24 first-boot path \(pong\_cpu\_first\_boot, pong\_cpu\_first\_boot\_wait, ml\_cpu\_init\_completed\) makes the kernel call initCPU\(\) during processor\_boot\(\). The unit now paints all three probe bars, never reaches the assertion, and walks back to Android on its own through the probe's timed PSCI reset.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/drivers/armcpu-darwin24/ArmCpu.cpp)
  Command: <code>scripts/k60-device.sh boot /mnt/d/Android/k60-ios/boot-darwin24-bc8.img</code>. Revision: `d2af811a6dc9c6225de586e1615ca3824e2edce4`.
- `device`: [With the flat targets every CPU\_ON was granted and AFFINITY\_INFO answered 'on', yet no core joined: the arrival flag showed MPIDR 0x81000200 in the reset vector, and the core then hung on start.s's Lskip\_cpu\_reset\_handler because the cpu data it matched \(by its real MPIDR\) had no reset handler yet. The flat targets are the firmware's table; the pairing was the defect.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/patches/xnu-ipados18/0247-k60-psci-flat-targets.patch)
  Command: <code>scripts/k60-device.sh boot /mnt/d/Android/k60-ios/boot-darwin24-bc11.img</code>. Revision: `e636e445b621bed4fac0069f3604b87061350a8d`.

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- Identify the memory and dma hardware, resources and existing component interfaces for this board.

### Configuration {#memory-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for memory and dma.

### Procedure {#memory-procedure}

- Follow the memory and dma stage in the porting guide and record the actual commands.

### Development findings {#memory-findings}

- Live serial-6033dbec /memory/reg and rooted /proc/iomem give six RAM banks with a 28 GiB hole at 4..32 GiB. The installed 12 GiB cannot be one XNU window: the longest contiguous unreserved run is 8.65 GiB \(0x840000000..0xa69b78000\).
- The 4 GiB window booted XNU at mem=actual=managed=4096 MiB. An 8 GiB window \(arena equal to the whole 8 GiB\) was refused: DXE occupies part of the arena, so DarwinBoot returned to the UniXNU menu.
- A 8.625 GiB arena \[0x840000000,0xa68000000\) with a 7 GiB window is accepted: loader printed window 0x1c0000000 bytes at pa 0x8400200000 and HANDOFF EXIT RETURN 0. DarwinWindowSizeValid caps a window at 8 GiB, so 12 GiB is not reachable at all.
- Screen trace of the 4 GiB boot: suggestd exits with status 163 signal 0 and ns=0 code=0x0, i.e. a normal exit status, not jetsam or a sandbox denial; disk5s APFS transactions keep completing \(xid 2512, 140/140 finished\), so the Data volume is not stuck.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- The 4 GiB window is the proven configuration; 7 GiB was accepted by the loader but XNU did not start, and 12 GiB is physically impossible as one window. The display/CA prerequisites from the reference project are present in our kernel; the open wall is userland contract/container handling, evidenced by ns=2 SIGABRT/SIGTRAP.

### Next action {#memory-next_action}

- Read the STR heap lines from the crash-string image to name the failing framework contract \(container path, MobileGestalt, activation\), then fix that one contract; display/CoreAnimation prerequisites are already audited as present.

### Evidence {#memory-evidence}

- `host`: [8.625 GiB arena and 7 GiB window; strict v4 round trip PASS; image sha256 8ea52daf4b3e926d4840e13a73fa00c9cadf9b3f1e97e1ececfdaa446e1afc34.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/audits/MEASURED-HIGH-WINDOW-2026-11-02.md)
  Command: <code>python3 repair-high-window.py; build-uefi-8g.sh; build-kernel-summary.sh; package-textonly.py</code>. Revision: `48abe35d0a0a57f5fea9f9ba1e570800021ae6b1`.
- `device`: [Loader accepted window 0x1c0000000 bytes at pa 0x8400200000 and HANDOFF EXIT RETURN 0; console output from XNU not yet observed.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/audits/MEASURED-HIGH-WINDOW-2026-11-02.md)
  Command: <code>fastboot boot /mnt/e/iOS Port/Work/candidates/7g/boot-ios16-7g-textonly.img</code>. Revision: `e06211de59325bbd086c312324bdbf40e21d1045`.

## Storage and root {#storage}

`implemented`

Components: `PongUfs`.

### Hardware and dependencies {#storage-inputs}

- Identify the storage and root hardware, resources and existing component interfaces for this board.

### Configuration {#storage-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for storage and root.

### Procedure {#storage-procedure}

- Follow the storage and root stage in the porting guide and record the actual commands.

### Development findings {#storage-findings}

- K60DATA kernel window is /dev/disk5s1 at bytes=0x4f8200000 and mounts /private/var read-write: device log \`K60DATA RW mount enter path=/private/var\` \(patches/xnu/offline-owner-systemos-mount.patch:490\), followed by \`K60DATA mounted ro=0 fstype=apfs\` and \`mount returned error=0 result=0 rw=1\` \(docs/reference/DECISIONS.md:260\); docs/reference/PITFALLS-FROM-HISTORY.md:1031 records the binding \`K60DATA UFS window dev=900000a path=/dev/disk5s1 bytes=4f8200000\`.
- board.toml:31-35 defines the unixnu userdata geometry first\_lba=53342976, last\_lba=61731583, lba\_bytes=4096 with the OS and SystemOS windows; scripts/install-k60-ufs-data.py installs the GPT-wrapped APFS Data window into the unixnu SHNGROOT \(constants at :21-28\).
- 2026-10-31 user console reports APFS Data ENOSPC: free\_blocks around 1208 below threshold\_blocks 1310, affecting launchd/usermanagerd/logd\_helper. Latest saved installation is a 256 MiB APFS container in a 258 MiB Data GPT window at unixnu offset 7420 MiB, leaving about 24.502 GiB outside windows. Historical images are checksum/CRC verified but do not establish current live occupancy; capture in root recovery is pending. Read-only inspector validates saved 256/512 MiB images and can back up current Data with second-read hash comparison and optional local directory-allocation summary. No device storage writes or resize performed.

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory.
- Reads: SCSI capacity, GPT and known blocks are correct; OS/SystemOS windows stay within userdata.
- Root: the configured volume mounts and launchd starts. Persistence: writes survive reboot within the allocated Data region.

### Current limits {#storage-limits}

- Hardware inputs and implementation are pending for this board.

### Next action {#storage-next_action}

- Inventory the required storage and root inputs before implementation.

### Evidence {#storage-evidence}

- `device`: [The unixnu three-window partition is what every successful bring-up boot runs from: usblog-20261114-150931 reached SpringBoard 254 with the Data window mounted out of /dev/block/sda38 and no storage error, and the same image family held SpringBoard 128-133 through the 2026-11-16 and 11-17 flights. The earlier silent deaths were explained as P-215: the wifi patch took the Apps SMMU lease before pong\_rpmh\_init\(\) had allocated the lock, so UFS gave up before the console worker existed.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/storage/RESEARCH.md)
  Command: <code>bash scripts/flash.sh /mnt/e/iOS Port/Work/artifacts/touch-20261114a/boot.img 240</code>. Revision: `43c4fc3cf288f0c6545cb2447fc4d285cfb6d3c7`.
- `host`: [feat/ufs-verified-table carries the ShengUfs@9d527ae VerifiedTableCache, RootPublication and RootWindowRead headers with their host tests, all passing. The kernel-side signed-root header is still missing, so the cache cannot be wired yet: implemented work with evidence recorded, verified-root handshake still open.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/storage/RESEARCH.md)
  Command: <code>python3 scripts/tests/test-k60-verified-root.py</code>. Revision: `43c4fc3cf288f0c6545cb2447fc4d285cfb6d3c7`.

## Display {#display}

`device-verified`

### Hardware and dependencies {#display-inputs}

- Identify the display hardware, resources and existing component interfaces for this board.

### Configuration {#display-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for display.

### Procedure {#display-procedure}

- Follow the display stage in the porting guide and record the actual commands.

### Development findings {#display-findings}

- 2026-11-17 120 Hz panel path: m11a timing@2 uses the eleven-packet vendor sequence in drivers/PongAdreno/PongDsiPanel.cpp behind p120=1 or the official vsync=120 spelling; the switch is deferred to the first completed GPU frame and updates the INTF1 tear-check vsync\_count from 100 to 50. The panel rate is measured from the active INTF line-counter \(0xb0\) average wrap rate, the official DisplayTimingProbe method; a single shortest interval is only a fallback when fewer than two wraps are seen; the tear-counter high 16 bits is a read-pointer count and the frame counter is only DPU commits. pong\_panel\_refresh\_hz\(\) reports the requested 120 Hz while a request is active \(TimingElements publishes once at start\), while pong\_panel\_sample\(\) logs the separately measured INTF1 rate; patches/xnu/0506-k60-120hz-refresh.patch receives that requested value instead of declaring 120 unconditionally. Build 120hz-2: boot.img 201,887,744 B sha256 bbe05b601762152a4ba16942e099f9bc818c00c8f970b0dab803c9ef87bf6cd7, kernel\_built 105,521,152 B sha256 a4547e223f3f65405a3db326e249e445de3de4894bb5a9cd839b8ddc7fcd3c8a, manifest head b786416d, kernel\_args \[p120=1\]; verify-boot-image OK and image-arg-audit OK \(30 arguments, 582 bytes\). Build 120hz-3: boot.img 201,887,744 B sha256 7c6f69edf120b5c176b06003beda39740cb036183de6582bd7653451a91a6f40, kernel\_built 105,525,248 B sha256 10dfed8ae736aa45ab13ffdccf4eda3d75bc9ae692298916f6772d170d4d6a45, manifest head acbf6b0a, kernel\_args \[vsync=120\]; verify-boot-image OK and image-arg-audit OK \(30 arguments, 585 bytes\). Build 120hz-4: boot.img 201,887,744 B sha256 54784067b2a2449a1457760d08fa48f8cc7137f9e51cbc7b4367ce5457ea0c86, kernel\_built 105,525,248 B sha256 f0d54b8be5dde5a169b1576c7a6edb01e1aba544cf0be6e98f9efd996522a7a4, manifest head 58eed3fc, kernel\_args \[p120=1, k60\_backlight\_control=1\]; verify-boot-image OK and image-arg-audit OK \(31 arguments, 606 bytes\). Build 120hz-5: boot.img 201,887,744 B sha256 093150fbb0ad3826ecb42a244837d7cf35ad8c44cba4d6afd0b6b1a1cea83912, kernel\_built 105,525,248 B sha256 8344d340b3c292c10eec120e2257d81a058023cc6fdbf389f42f729f019eb319, manifest head 569bafca, kernel\_args \[p120=1, k60\_backlight\_control=1\]; verify-boot-image OK and image-arg-audit OK \(31 arguments, 606 bytes\). Flight 120hz-5 \(usblog-20261118-013515\) reached the first-GPU-frame switch, eleven packets rc 0, first frame and backlight conformance=1 control=1, but INTF1 count\_enable stayed 0 and the line counter never advanced, so the measured rate was 0/s; 120hz-6 selects the CTL active interface, enables its 0xa8 frame/line counter, sets 0x2b4 autorefresh to 1 and prints INTF0-3 state before measuring. Build 120hz-6: boot.img 201,887,744 B sha256 d895c2a3941d5edb1fee21052ffd196a46e8fd26fe7cc9d9ee36bbcaaff614d2, kernel\_built 105,525,248 B sha256 9bc7ea8a23441a269b638a5426a1606257e4b653274f73b88da82b5f06711bfb, manifest head 3beef4b6, kernel\_args \[p120=1, k60\_backlight\_control=1\]; verify-boot-image OK and image-arg-audit OK \(31 arguments, 606 bytes\). Flight 120hz-6 \(usblog-20261118-092134, console.log 248,985 B\): first-GPU-frame switch, eleven packets rc 0, first frame and backlight conformance=1 control=1, SpringBoard 129, sig=11 0; INTF line counter after the switch wraps 60/500 ms \(120/s\) and after the UI frame 61/500 ms \(121/s\), while the shortest-interval field read 131/s and the before sample read 0/s because the inherited autorefresh divider was still 60 frames. 120hz-7 averages the wrap rate over multiple wraps and sets the autorefresh divider to one frame before the before-switch sample. Build 120hz-7: boot.img 201,887,744 B sha256 d8fdc695c311d5b2e99d06402cc5ef6196bb8999c193b0eb415c0bb7b758bb4c, kernel\_built 105,525,248 B sha256 ba1d5979cdc5303d932977b5d5dc97ef199d66cf7ddf979a42bd92ff1c39c7ab, manifest head 767f1e6f, kernel\_args \[p120=1, k60\_backlight\_control=1\]; verify-boot-image OK and image-arg-audit OK \(31 arguments, 606 bytes\). Flight 120hz-7 \(usblog-20261118-094621, console.log 267,578 B, sha256 BD5C893E44C7ACEC5FDD748D31BEC7673E0B1037D9625614414A8E281A603CC9\): check-120hz-log.py PASS with first-GPU-frame switch, eleven packets rc 0, before te 55/s, after-UI te 120/s, first frame, SpringBoard 172, sig=11 0, no DCS failure and backlight conformance=1 control=1; user brightness-slider confirmation pending.
- Software framebuffer implementation is live at 60 Hz: patches/xnu/0210-k60-display-native-canvas.patch:10-31 fixes the K60 panel contract at 1440x3200 with refreshHz\(\) defaulting to 60; patches/xnu/0211-k60-display-startup.patch starts the display services, 0213-k60-display-first-frame.patch publishes TimingElements and the first frame, and 0236-k60-managed-memory-and-panel.patch carries the panel/VM handoff. All four are enabled in patches/xnu/series:86,87,89,115.
- Device log reaches the SpringBoard main loop: \`\[SpringBoard\] \_checkIn returned\` -&gt; \`UIApplication \_run entered\` -&gt; \`main queue reached locked=0 screen=0 dim=1\` \(docs/state/TRUST-LEDGER.md:41; docs/state/STATE-2026-11-07.md:17-19\).
- Board-level chosen display-scale=3 adapted from XTOM0706 9d1a14f83d1050a042313f30dc9d5b7e80d31f7a. Parsing generated ADTs before/after gives identical properties except random-seed with the current 20G81 profile. Its additional sweet display node is not copied because MiniIOMobileFramebuffer already publishes a disp0 display-subsystem child at runtime.
- Backlight is now a 12-bit DCS 0x51 chain: PongDsiPanel.cpp sends the two-byte big-endian DBV in a DCS long write, K60BacklightCodec.h maps CoreBrightness level 1..2047 to DBV 0x4..0xfff, and brightness-19 published conformance=1 control=1 at dbv 0xfff with no sig=11 and first frame present. Android baseline measured on the live device: panel0-backlight max\_brightness=4095, mScreenBrightnessRangeMinimum=9.15639E-4, so manual minimum = 0.000915639 \* 4095 = 3.75 -&gt; DBV 0x4; maximum 1.0 -&gt; 0xfff. The backlight-calibration-parameters dictionary stays unpublished because a partial dictionary crashed CoreBrightness at pc 0x1af030aa4. The second brightness-19 flight \(usblog-20261117-1146-brightness19, 254,828 B\) recorded 54 brightness requests with minimum DBV 0x4 and maximum DBV 0xfff; check-backlight-log.py --control=1 --min-dbv=0x4 --max-dbv=0xfff passed, and the user confirmed the range.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- cand18 captured78716B of actual native UI logs: locked=1, screen=1, homeButtonType=2 and live main-loop turns3868 at120s. Wallpaper bootstrap skipped because existing-content=1; no native wallpaper submission or restored pixels is proven. Physical touch transport remains unqualified.
- 2026-11-17 brightness-19 first flight E:/iOS Port/Work/evidence/usblog-20261117-0426-brightness19/console.log 231960 B: published level 2047 dbv 0xfff conformance=1 control=1, first frame and 128 SpringBoard lines, sig=11 0; only the two startup requests appeared \(level 1024 -&gt; dbv 0x802, brightness-nits 0 -&gt; 0x0\), so that flight was INCONCLUSIVE for the slider range. The second flight \(usblog-20261117-1146-brightness19\) recorded 54 requests, minimum DBV 0x4, maximum DBV 0xfff, judge PASS; the range is accepted. brightness-17 DBV 1 blacked the panel at night; the 0x14 floor was Xiaomi's doze-lbm level, not the normal slider floor.

### Next action {#display-next_action}

- Verified recovery image E:/k60-ios/boot-cand19-20261112.img SHA256e53b7a6b3487334144f18151b3f11ca0fbecf6f20c9306e2dfd6a5c7b1d502d4 retains the fixed4096-byte header page, FAT offset552960, UFS-only Data and native HomeButtonType2. Its actual FAT kernel and113424-byte signed UI library match the build inputs; args596bytes carry k60\_wallpaper\_reset=1 exactly once. Native submission and pixels remain unverified because fastboot/ADB/CDC are unavailable. Reconnect in fastboot, boot this image temporarily, and inspect content classes/assets/submission before qualifying the picture; ordinary boots preserve existing wallpaper.
- Brightness range is device-verified on brightness-19 \(usblog-20261117-1146-brightness19\). No further boot is needed; do not flash.

### Evidence {#display-evidence}

- `device`: [console-20261111-204210.log \(74090 bytes\): main queue reached, delayed home request accepted, first frame and subsequent BGRA swaps presented, main snapshot turns=3889. User observes desktop, status bar, App Store, Settings and Dock. Software rendering only; touch and GPU not implied.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/patches/xnu/0394-k60-launchd-cache.patch)
  Command: <code>fastboot -s be74ba07 boot E:/k60-ios/boot-cand7-20261111.img</code>. Revision: `5198a67999208658bd06d227ef14cfa7efeffb3e`.
- `device`: [brightness-19 boot.img sha256 25ac388989270c56a3494b18b26d90d37bda535a13ba2bdf9eb98d5670a86c5c; published level 2047 dbv 0xfff conformance=1 control=1; first frame; SpringBoard 129; sig=11 0; 54 brightness request lines; minimum DBV 0x4; maximum DBV 0xfff; check-backlight-log.py --control=1 --min-dbv=0x4 --max-dbv=0xfff PASS.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/display/08-on-device.md)
  Command: <code>fastboot boot /mnt/e/iOS Port/Work/artifacts/brightness-19/boot.img; python3 scripts/check-backlight-log.py E:/iOS Port/Work/evidence/usblog-20261117-1146-brightness19/console.log --control=1 --min-dbv=0x4 --max-dbv=0xfff</code>. Revision: `230281a17de627575fd21fe26f992b3e81254d20`.

## Input {#input}

`device-verified`

### Hardware and dependencies {#input-inputs}

- Identify the input hardware, resources and existing component interfaces for this board.

### Configuration {#input-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for input.

### Procedure {#input-procedure}

- Follow the input stage in the porting guide and record the actual commands.

### Development findings {#input-findings}

- cand7 skips touch because the actual FAT ADT has no /arm-io/pong-touch. The format-2 converter accepts typed metadata children; board.toml defines K60 SE4 0x990000, TLMM 0xf000000+0x100000, GPIO16-21 and AVDD71, raw axes14400x32000. No RSC/cmd-db access is permitted in the touch driver.
- Read-only rooted Android be74ba07 confirms Goodix BERLIN/9916R firmware05800263, LDOC2 enabled at1800000uV, 193-byte IC-info with checksum5185 and touch address0x10308. IC-info dimensions1440x3200 must not replace the raw evdev14400x32000 axis contract. The actual Android transfer log uses GPI callbacks with FIFO disabled.
- The compiled GPIO fallback carries the 2us half period, boot-option write/readback and 1488-byte captured config package, but cand15 never entered that transport because bitbang-pins metadata was absent. No XNU handshake, config ACK or touch sample is established. Earlier whole-image diagnostic string checks proved only code inclusion, not controller response.
- The real blocker was not power or the pin map but a missing second command: the driver sent 0x90/0x00 \(raw frames off\) and never 0x91/0x01 \(coordinate reports on\), which the on-device Android goodix\_htc\_enable\(false\) sends as a pair. It also checked only ack\[1\] instead of waiting for reply\[0\] == 0x80, so a config that had not completed looked finished. Both are fixed in the touch patch; the retained module's brl\_hw\_ops disassembly \(dev\_confirm at 0x11d44, read\_version at 0x136e8, brl\_send\_config's 20x20 ms state poll\) is what pinned the exact order.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- 2026-11-14 boot touch-20261114a \(boot.img 0b2003f4…, kernel c78a5cc9…\) qualifies single-finger touch: CFG-START/WRITE/EXIT complete at state=0x80, RAW-OFF and COORD-ON both ack=0x80, the chip reports BERLIN 9916R 05.80.02.63 with active config 0x640fdf7d, and eight \`goodix: type=1\` samples reach \`Pong touch HID: type=1\|3\` for the display-integrated digitizer. Console E:/iOS Port/Work/evidence/usblog-20261114-150931/console.log, 268,137 B, 254 SpringBoard lines, no panic marker. NOT yet accepted: two simultaneous contacts, edge gestures, tap-to-wake, and sustained frame rate under a moving finger; the 0x10308 header length is read from misc+48 but the retained module only proves misc+44 \(data address\) and misc+50 \(point struct length\).

### Next action {#input-next_action}

- Accept multi-touch next: hold two fingers and confirm two distinct contact IDs with independent coordinates and separate release events, then exercise the screen edges for the system gestures. If a second contact never appears, inspect the point-struct stride against misc+50 before touching the parser. Tap-to-wake \(touch detection mode 0xff/0xfe/0x1/0\) is logged but not verified against a sleeping panel.

### Evidence {#input-evidence}

- `device`: [Actual live FDT SHA2385d2a84ce920b5694b4cfcd8366d8bf6a7c39a0c0d2d02e988c1bc22ff94b1; BERLIN/9916R verified and raw axes14400x32000. This is Android hardware evidence, not XNU touch qualification.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/board.toml)
  Command: <code>adb -s be74ba07 exec-out su -c 'cat /sys/firmware/fdt'; read Goodix chip_info and r:10014:28/r:10070 IC-info selectors</code>. Revision: `fb24cf99ad97ab14313284000000000000000000`.
- `host`: [boot-touch9-input-20261112.img \(201883648 B, e7e4e90ab556a3e5\) carries the handshake, 2 us bit-bang, config download and coordinate-mode strings; the packet carries no pong\_touch argument so the driver runs at its stage-6 default. Not sent: the board was off the USB bus.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/patches/xnu/zzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzz-pong-touch-console.patch)
  Command: <code>python3 work/touch-gpu/repack-boot.py --template gpu8-start.img --ramdisk payload.img; inspect strings in the resulting image</code>. Revision: `04a819c4b9050bf4d37dff64c5357d4efea7e3b1`.
- `device`: [console.log 268137 B / 3870 lines, capture.json complete=true panicMarker=null, SpringBoard 254. line 683 \`goodix: COORD-ON ack=80\`; lines 2490-2601 eight \`goodix: type=1 finger=0 raw=... normalized=...\`; lines 2491-2496 four \`Pong touch HID: type=1\|3 finger=0 xy=...\`; line 1425 display-integrated digitizer opened. User present, screen responded to a real finger. Single contact only; multi-touch and gestures remain unaccepted.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/EIGHT-STEPS.toml)
  Command: <code>bash scripts/flash.sh /mnt/e/iOS Port/Work/artifacts/touch-20261114a/boot.img 240</code>. Revision: `0143b465721b47804cebc3d51cd76fa34fbfac37`.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Identify the gpu hardware, resources and existing component interfaces for this board.

### Configuration {#gpu-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for gpu.

### Procedure {#gpu-procedure}

- Follow the gpu stage in the porting guide and record the actual commands.

### Development findings {#gpu-findings}

- cand7 renders through CPU composition; CONFIG\_XNU\_PONG\_ADRENO\_PLATFORM=n disables the real archive. The enabled scanout callsites currently resolve to explicit software-only weak functions, not GPU execution.
- Read-only device evidence confirms Adreno730v3 chip0x07030002 and the actual GMU/SQE/ZAP firmware. The build provider now resolves its real kernel tree, uses the retained register header and captured K60 firmware directory. K60 RSC EL1 accesses historically hang; the actual backend now uses documented Qualcomm monitor secure-IO calls for TCS reads/writes, propagates authorization failures, and retains real fence prerequisites.
- 2026-11-18 the frame path is attributed instead of guessed: with the accelerator published and the Metal client committing \(Pong Metal: S ... c12/0 d12\), the per-frame cost sits in presenter-&gt;present\(\) - kernel prepare 4-12 us, render-server retire 38-55 us, and the scanout copy 16,813-19,833 us for 18.4 MB, about 1.1 GB/s, far below A730 blit bandwidth. Copying 18.4 MB is not free, so the open question is which stage inside present\(\) owns that time, not whether the display pipeline is slow.
- The render mode is not the official default: PongMetalPlugin.mm calls setenv\("TU\_DEBUG","sysmem,nocb",0\), which forces whole-screen system-memory rendering, while the porting guide's default is gmem,nocb with per-tile load/store and memoryless attachments. The Turnip tree does implement the gmem path \(tu\_debug\_options has both sysmem and gmem; tu\_cmd\_buffer.cc returns false for TU\_DEBUG\(GMEM\)\), so this is a one-line experiment rather than missing upstream work.
- 2026-11-18 the split inside present\(\) was measured on the device and the copy is not the cost: over 45 steady samples the median shares of the stage sum are import 0.2 %, encode 1.9 %, commit 49.6 % and GPU wait 45.9 %, with a median present of 23.0 ms whose sum agrees within +1.8 %. The commit does not wait for the GPU - pearson r\(submit, gpu\) = 0.007 and r\(submit, previous gpu\) = 0.088 - so it is CPU work inside the translator, not a serialised queue. Deleting the source-buffer import cache cost nothing measurable \(import median 54 us\), which also removes the last reason to keep an object across frames.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- The scanout copy is measured but not yet attributed: 18.4 MB in 16,813-19,833 us \(about 1.1 GB/s\) is slow for a blit but the three candidate owners - re-importing the source pages each frame, the per-frame command submission, and the GPU transfer itself - have not been separated on the device. Frame rate is 0.9-7.79 fps, so 120 fps is an order of magnitude away and no target-motion behaviour has been tested at all.
- The stage numbers were readable on the 2026-11-18 17:15 flight and only then did the split become measurable, but two measurement defects came with them: the outer wait/copy/done spans were divided by 1000 while still labelled us \(printed milliseconds as microseconds, P-234\), and the sampler fired every 60 frames against a 22-frame flight \(P-233\). Both are fixed and guarded by executed host tests; the unit fix has not flown yet.
- A source-buffer import cache keyed on \(address, length\) was written and then removed before flight: the kernel creates a fresh IOMemoryMap per frame and releases it as soon as the copy retires, so a cached MTLBuffer would point into a released mapping. Whether kIOMapAnywhere ever reuses a just-freed address, and whether the runtime pins pages on import, cannot be proven in this tree; the import is therefore per-frame and counted, not reused.
- Which copy shape the frame takes was never recorded, so a per-frame Vulkan image allocation inside the translator could not be ruled out: the linear-texture branch is taken whenever the two strides differ and the source stride is aligned, and it forces an image, its memory and a tiling per frame. The next image removes that branch in favour of per-row buffer copies and prints the shape and both strides once per flight.
- Metal is still not qualified on hardware: drivers/PongMetal/README.md states actual GPU execution and accelerated presentation remain unconfirmed, so the area stays planned even though a provider is published and a client commits.

### Next action {#gpu-next_action}

- 按 docs/engineering/IOS-SCOPE.md 的判据排队：只有「可转移」的活才开工。当下可转移的四项——① import 双峰（63 us / 15,000 us，见 FLIGHT-CARD-20261119h 5.5）；② 内核扫出单跑已成立，下一步是零拷贝（token/evict/target，48-&gt;56 B）；③ P-244 映射泄漏的 maps/unmaps 对账；④ 判读器与门禁的维护。
- iOS 16 专属的工作已按用户决定（2026-11-19 m44559）停止：三个 Metal capability selector 的回落、在 16 上追 120 fps 的客户端调优、patches/metal2vulkan 的 16 专属迭代。停止的条目留在文档里，不要重新捡回来。
- 迁移看 upstream：xNekom/UniXNU-mondrian 的 feat/ios27 已完成 F0/F2/F3（PAC probe 补丁、host 构建 prelink、Linux 构建 userdata、无 macOS 解密 AEA），下一个门槛是 bsd\_init；我方暂存在 feat/bt-ios27-port（profiles/os/ios-27.0.1-24A446、configs/mondrian\_ios27\_defconfig）。

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Identify the network hardware, resources and existing component interfaces for this board.

### Configuration {#network-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for network.

### Procedure {#network-procedure}

- Follow the network stage in the porting guide and record the actual commands.

### Development findings {#network-findings}

- Official Ath12kWifi shared station component is available \(https://github.com/UniXNU/Ath12kWifi.git at f6bf561f92cc42761bdd417fce1d53fe1db9477c\), docs/plans/WIFI-PORT-PLAN.md:32.
- K60 PCIe/BAR0/GPIO/SID match the Pong reference: PCIe0 six reg windows, BAR0 0x60200000/2 MiB, GPIO 80/81/82/94/95/96/204, SID 0x1c01, IOVA 0xA0000000/256 MiB and MSI SPI140 \(docs/plans/WIFI-PORT-PLAN.md:15\).

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### Current limits {#network-limits}

- Hardware inputs and implementation are pending for this board.

### Next action {#network-next_action}

- Inventory the required network inputs before implementation.

### Evidence {#network-evidence}

- `source`: [Ten patches; wifi-20261116c5 proved the read-only RSC probe returns caps=0x800c8104 from TCS4 on DRV-2 with panic 0 and SpringBoard 132, and c6 reached QCA6490 PCI enumeration, MHI READY and then timed out \(-110\) inside mhi\_sync\_power\_up. Not working: MHI never entered mission mode, so no MSI was delivered and no interface exists. c8 is held until the failure snapshot is bounded.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/patches/wifi/series)

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Identify the audio hardware, resources and existing component interfaces for this board.

### Configuration {#audio-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for audio.

### Procedure {#audio-procedure}

- Follow the audio stage in the porting guide and record the actual commands.

### Development findings {#audio-findings}

- K60 has 2x AW882xx smartpa at I2C 0x34/0x35 \(\`awinic,aw882xx\_smartpa@34\` and \`@35\`\), not TFA9873: docs/plans/BT-AUDIO-PORT-PLAN.md:38,192-194,207-210.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- Hardware inputs and implementation are pending for this board.

### Next action {#audio-next_action}

- Inventory the required audio inputs before implementation.

### Evidence {#audio-evidence}

- `source`: [ADSP PAS1 groundwork: the 24 PT\_LOAD segments spanning 0x86300000..0x89400000 were verified offline, kernel-side PAS/boot/FAT walkers and the platform ownership callbacks are in the tree, and the host suite for the rail sampler is recorded under package/tests/rail-sampler/proposed. Not working: resources\_cb still refuses with K60BoardUnsupported\(-63\) because the LCX/LMX rail vote cannot happen before the Data mount \(HR-01\), so no PAS1 image is authenticated and no codec is powered.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/audio)

## Power {#power}

`device-verified`

### Hardware and dependencies {#power-inputs}

- Identify the power hardware, resources and existing component interfaces for this board.

### Configuration {#power-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for power.

### Procedure {#power-procedure}

- Follow the power stage in the porting guide and record the actual commands.

### Development findings {#power-findings}

- 2026-11-17: 按官网 power §4 逐条审计电池上报并补齐缺口：K60Battmgr 增加 failed 位图与 raw\[19\] 原始值快照；K60Battery 发布 K60BatteryFailedFields 与 12 个 K60Raw\* 键；registerService 后用 isInactive\(\) 检查并允许下一样本重试；USB 已连但 adapter type 缺失时仍填 USBUnknown family。逐条映射见 docs/research/charger/10-POWER-DOC-CONFORMANCE.md，host test TESTS OK 71；route-c 真机 C1/C2 PASS、C3 因仅 2 对样本 INVALID；带本轮改动的 battery-only conformance 镜像已构建（E:/iOS Port/Work/artifacts/power-conformance-20261118c/boot.img，sha256 f0869f889f34425a36ed0a20d15fe80fa0b0d51cac3c2e65ef511e95908b049d；payload f871beb7249c6580c6247060fbd521c8cb0ce326a0407342e877d454352ebe16；kernel c2ab6575dbeb626541e2d393b4706add318e23b41f92794d0bd24f852af7ee46）；2026-11-18 01:21 上机：console.log:429 channel up、:530 首帧、:753–:3470 连续 14 条完整 physical source 样本；C1 PASS（:429,:530）、C2 PASS（14 次刷新命中）；C3 用 route-c 冷 TSV 基线仅温度超差（ΔT +7.0\~+7.2°C，阈值 ±3°C），改用 route-c dmesg 窗口 16447–16652 的 8 对仍仅温度超差（ΔT +6.40\~+7.30°C，\|ΔV\|=53mV/±60、\|ΔSOC\|=3.00pp/±3），用 01:28 暖基线电压/电流超差，待匹配热/电状态的真实 Android ≥3 行基线；真机插拔/放电/服务重启未执行；另补上缺失电池首帧路径（commit 592523aa：present=0 也发布 K60BatteryFailedFields/K60Raw\* 并注册服务，registerSource 用 isInactive\(\) 检查、失败下帧重试），该提交在 image c 之后，未包含在 image c；对应 host TESTS OK 71，battery archive 116720 B sha256 5f3f973dd6f30ee5e09a4bc30b2faee35e7ad40b805975e5644b10fb30a9677e。2026-11-18 补服务重启生命周期复位（commit 6750c7bd，K60Battery.cpp:420-428 在 start 前清 stopped/published/up/waitingSince/lastRefreshLog/publishFailed），battery archive 116744 B sha256 b5e35df60af92401dc60bb891a85c82081e5e38949655d8889b000aa45800748；IOKit 级 stop/start 真机未验证。最终 battery-only 镜像 E:/iOS Port/Work/artifacts/power-conformance-20261118d/boot.img（sha256 9e66ef5531feaa4fc4fe6d741049980ce9cb870061bab6055a0275efa9560b00；payload 0f23f3675efe1df8c45a66833272f88d901bb747c5405e862c0505fe96924749；kernel 7cafead24179a329178ff65e11ea6dfa18ffdab0ecd1e7081946c5eddbab7742）已于 2026-11-18 02:42 构建，包含 592523aa/6750c7bd，尚未上机。K60BatterySmoke 现在校验 K60RawVoltageMicrovolts/K60RawCurrentMicroamps（电池电流；仅 USB 输入时改用 K60RawUsbCurrentMicroamps）/K60RawTemperatureHundredths 与标准属性的换算一致性，并读取 K60BatteryValidFields（必须非零）与 K60BatteryFailedFields。2026-11-18 补容量单位修正（commit af759fe4：CurrentCapacity=\(capacity\_hundredths+50\)/100 并 clamp 0..100，MaxCapacity 固定 100，AppleRawCurrentCapacity/AppleRawMaxCapacity 保留 mAh；K60BatterySmoke 校验百分比与 raw mAh），host TESTS OK 71；最终 battery-only 镜像 E:/iOS Port/Work/artifacts/power-conformance-20261118e/boot.img（sha256 8b1df0193f5e9dcc5455612fc0ec9bb070b258b1a8591dde22c6f5176a1fbcf1；payload 9c96ac4956151fbc1b1fdccc3cd0c3cef77b29d9a4618d6e5f3c72a3e084eb99；kernel 9df566917f55d7a31573457523422b706c648c629dccb66d96c581b498bcc319）已于 2026-11-18 03:22 构建，包含 592523aa/6750c7bd/af759fe4。2026-11-18 10:04–10:14 第二次 image e 上机（E:/iOS Port/Work/evidence/power-conformance/controlled-final-20261118-100431，console.log 260551 B）：C1 PASS（:488,:538），C2 PASS（12 次命中），12 条完整样本；对同会话 36 行 Android 基线 C3 全窗口仅电压/电流超差（最大 ΔV=91mV、ΔI=1128mA），抽出 3 行匹配电流基线（365/343/63mA）后 C3 PASS（ΔV=43mV、ΔI=54mA、ΔSOC=0、ΔT=0.60°C，judge-android-matched3.txt）。2026-11-18 10:31–10:36 第三次 image e 上机（E:/iOS Port/Work/evidence/power-conformance/usblog-boot-20261118-1031，console.log 237388 B，bootAccepted true，bootExitCode 0）：C1 PASS（:401,:465）、C2 PASS（12 次命中），12 条完整样本全部 SOC=99.00%、4419/4464mAh、397mA、external=1 charging=1；首次在真机得到非 100% 容量值，容量百分比单测补 capacity\(9900\)=99（28/28 通过）；该次无 Android 同窗口基线，未作 C3 判定。
- 2026-11-17: Route A 在真机 K60 上完成 ADSP 启动：QMP load\_state on、cmd-db lcx/lmx 和 TCS4 双轨投票成功，PAS1 发布 epoch=1 flags=15，物理电池源发布 sample=4 SOC=100.00% charge=4487/4487mAh design=5500mAh cycles=749 voltage=4379mV current=397mA temp=34.30C external=1 charging=1 full=0 subscribed=1。实现修复 QMP 邮箱必须 32-bit word 写入、SMP2P master-kernel 输出项 429、精确尺寸 stale SMEM 回收、16 KiB GLINK ring、零长度 INTENT、battery current optional + USB CURRENT\_NOW fallback。证据 E:/iOS Port/Work/evidence/route-a/usblog-boot-20261117-0726-final/console.log:189,596；镜像 sha256 6aa9107c30cab42bf4fd1a8555f5d622774eeb242fd79606ca2bec36226061f1。
- PMIC/PON historical observations are recorded in docs/archive/HANDOFF-2026-10-31.md:55 and docs/archive/HANDOFF-k60-work-2026-11-06.md:210; they do not prove battery GLINK ownership.
- 2026-11-15: five injected PAS1-owner stages and a persistent wrapper pass 77 named host scenarios around real MDT/SMEM/build/parser code. Exact required=15, independent public facts/internal stage mask, poisoned uncertain shutdown and retained published ownership are enforced; see docs/research/battery/PAS1-PROVIDER-CONTRACT.md.
- 2026-11-15: bounded blob/FAT named reader and immutable owner adapter are implemented. Captured-firmware host checks cover 24 segments, exact payload/BSS counts, unaligned b10, BSS-only missing b24, error codes and lifetime; this was the earlier reader-only source checkpoint. See docs/research/battery/PAS1-PROVIDER-CARRIER.md.
- 2026-11-15: Lead froze production K60A as a 12-byte LE header and sequential 24-byte records, NUL names \(name\_len=9\), mode0644, packed\_size=size and 8-byte zero padding. The production generator/checker and reader exist. The 26 inputs total23505092 bytes and the single cursor gives23506184 bytes; no flat format, compression or second dispatch is accepted. Copy23494284+BSS25925684=49419968 bytes; mapped span51380224 includes1960256 bytes of intersegment gaps. See docs/research/battery/CARRIER-BLOB-PLAN.md.
- 2026-11-16 initial adapter checkpoint \(superseded availability state\): complete version-1 platform ops, persistent linked-reader context and idempotent install were wired before acquire, but no production board supplier existed and available=0; platform31/34 host cases passed. The board supplier is now wired before platform install, so availability can become1; this does not prove power. Lead 15:03 withdrew B/C resources-success claims and restored resources to K60BoardUnsupported\(-63\) after lease/exclusion/stopped checks, with no resources=1 and log K60ADSP: rails not verified for handoff; no PAS/SMEM mutation. Real owner stages refuse before downstream map\_smem/allocation/INIT\_IMAGE/MEM\_SETUP/COPY/BSS/AUTH/publish. Parent reported focused board8 and owner-claim18 exit0 including direct wrapped allocator count0 and unchanged SMEM; see docs/research/battery/PAS1-PROVIDER-INSTALL.md. 2026-11-18 09:38 image e 已上机：boot.img sha256 8b1df0193f5e9dcc5455612fc0ec9bb070b258b1a8591dde22c6f5176a1fbcf1，console.log 254167 B，C1 PASS（:407,:515），C2 PASS（12 次刷新），12 条完整 sample（:515–:3682）全部 SOC=100.00%、4566/4566mAh、397mA、external=1 charging=1；C3 对同窗口 9 行 Android 基线仅电流 5/9 对超差（最大 ΔI=268mA/±150mA，ΔV=77mV/±60mV、ΔSOC=0、ΔT=1.80°C），同会话匹配电流 3 行基线 PASS（ΔV=43mV、ΔI=121mA、ΔSOC=0、ΔT=1.10°C）。插拔/放电/超时/服务重启真机未执行；host 第 15 节已模拟插拔/充电/放电/full 状态转换，TESTS OK 87；剩余时间改为按 charging 选择 TimeToFull/TimeToEmpty（commit 0bad0c61），host 新增 5 项断言，image e 不含该提交；2026-11-18 11:07 已构建 image f（E:/iOS Port/Work/artifacts/power-conformance-20261118f/boot.img，sha256 024466905dec75cbab5d2525f68936d6f18650a4b0d3aed6551d5ccc3df94c6e；payload 8949e8ef0d3321602535685925f64c648df340902449fc54c4c69c0431c2e43b；kernel d8ee7d8eebdb2907b3dc121767f88c0e2a6b75eedeef4d21b5d9a13b0139e1e4；battery archive fa46b01a8d35703a9c950df5a06ecfa529da747b2ace2be3ec5eeb4fd9553b4c）并在 11:13 上机：console.log 244122 B，C1 PASS（:436,:490），C2 PASS（12 次刷新），C3 对同会话 android-low.tsv 3 行低电流基线（1794971448 4359mV/11mA、1794971453 4360mV/0mA、1794971459 4352mV/92mA）PASS，最大 \|ΔV\|=46mV、\|ΔSOC\|=1.00pp、\|ΔT\|=1.00C，\|ΔI\| 因两侧无同时 ≥100mA 窗口未比较；全 8 行窗口仍 FAIL（6 对，:2156 ΔI=253mA、:2609 ΔV=-83mV/ΔI=290mA，最大 \|ΔV\|=83mV、\|ΔI\|=290mA），原因是 Android 电流 0–490mA 波动而 XNU 397mA（报告 judge-android.txt，见 docs §7.9）。
- 2026-11-18 11:56: 按官网 §4 :76 复核充电电流符号；Android/qcom current\_now 负值=充电（dmesg fg\_update\_status ibat -350mA 时 rm 4179→4193mAh、healthd c=-368000 chg=a），XNU/Apple 正值=充电。judge-battery.py 增加 --android-current-sign（默认 negative）先归一化再比较（773452af），测试 22 cases PASS（5d7f9b45）。复核 sign-audit-20261118-1156：image e 两次匹配电流旧 C3 PASS 全部作废（原始 +516/+317/+276 与 +365/+343 归一化为放电），9/36 行全窗口 FAIL；image f 11:13 低电流 3 对 PASS（电流未比较），8 行全窗口 FAIL；image f 11:47 的 13 对匹配电流窗口 ΔI=29mA 但 ΔV=119mV FAIL。结论：C3 仍为部分，只有低电流 3 对 PASS。
- 2026-11-18 12:31 host 测试第 16 节补齐容量一致性与适配器：一致样本 current\_mah=2500（5000/5000mAh）、adapter 5000mV/2000mA/type1 受 input-limit 限制；full 9000000 超 1.5x design 与 full 2000000 低于半 design 均拒绝；缺失 pack 返回 external=1/charging=0 且不伪造容量。TESTS OK 95。
- 2026-11-18 12:50 全量离线 host 套件通过（FULL-HOST-EXIT=0，E:/iOS Port/Work/evidence/host-tests-20261118-1250/host-tests.log）：0619 集成测试用补丁反演构造的 /tmp/k60-pre0619 predecessor fixture 通过；992db244 把 test-k60-adsp-platform.c:441 的 ready 超时断言从 999/1002 改为 4999/5002，匹配 K60AdspPlatform.c 在 f80c2e63 将 ready 等待从 1000 次增到 5000 次。
- 2026-11-18 12:57 第三次 image f 上机（E:/iOS Port/Work/evidence/power-conformance/imagef-ocv-20261118-125701）：boot.json bootAccepted=true、bootExitCode=0，console.log 257,482 B，C1 PASS（:400、:474），C2 PASS（14 次命中、13 个不同 sample）；SOC 96.00%-&gt;94.00%、电压 4285-&gt;4235mV、温度 36.60-&gt;38.30C，均 397mA/current-source=usb/external=1/charging=1/full=0。同会话 Android 基线 android-ocv-20261118-125548 同时采集 voltage\_now 与 voltage\_ocv（ocv 恒为 4324/4323mV，now 4293–4331mV）：低电流 3 行窗口 C3 PASS（ocv \|ΔV\|=42mV、now 48mV，\|ΔSOC\|=0、\|ΔT\|=1.20C，电流未比较），10 行全窗口 FAIL（原始 +147/+155/+144/+221/+273mA 归一化为放电，ocv \|ΔV\|=81mV、now 74mV、\|ΔT\|=2.10C）。结论：XNU 电压落在 Android 端电压与开路电压之间，11:47 的 119mV 差与高负载端电压 IR 压降一致，OCV 假设得到支持但无同向高电流配对，不能据此判 PASS。
- 2026-11-18 13:30: fetch UniXNU-sheng origin/main 6c42e10（2026-11-17），本地检出 a68ee4e 落后 484 个提交，此前「1108068 不含 ShengChargeAuth.c」的结论是旧检出造成的错误。origin/main 已有 package/ShengChargeAuth.c 13,630 B 与 .h 2,703 B（2359a86，2026-11-16），由 ShengBattery.cpp 的串行请求队列驱动（observe/next/receive/timeout，chargeAuthEnabled 默认 true，boot-arg authentication 可关），SHA-256 认证两支电量计后认证 SVID 0x2717 的适配器 PDO2，最多 10 次重试，host 测试 package/tests/charge\_auth\_host.c 8,678 B 以 CommonCrypto 为对端，Linux 侧 scripts/charge-sheng-linux.py 复用同一状态机。同一仓库还有 CpuFreqProbe.cpp 19,979 B（EPSS 模式 1-4、16 ms governor、touch boost、frame floor）、GpuPowerProbe.cpp 148,992 B、ShengSleep.cpp 10,397 B（platform-sleep=1）、QcomRpmh/QcomQmp、AdspProbe/QcomGlink/ShengAudioReach；ShengPlatformPower.cpp 只是 PMGR ABI 资格验证，未实现槽位会 panic，不是可用实现。K60 仓库仍无这些实现，逐项对照见 docs §7.11；merge 由 lead 后续负责。
- 2026-11-18 15:50: 按官网 §5 起步——现场 DTB 证明 K60 的 EPSS 三窗口\(0x17d91000/0x17d92000/0x17d93000, 4 字节 LUT, skip-enable-check\)、L3 dcvs\(0x17d90000, shared-offset 0x90\) 与 SM8550 参考相同，板级 CPU→domain 为 4/3/1（参考是 3/4/1）；新增 K60CpuFreqPlan 纯算术、K60CpuFreqProbe 只读探针（默认关闭，k60\_cpufreq=1 打印 enable/state/vote/LUT/L3）、host 65 项断言；archive 121,976 字节 sha256 3f27f9686f361221f7516c7200c3499298ca86854c26442f16ea130c5869ae52。尚未上机读取任何 EPSS 寄存器。
- 2026-11-18 16:00: EPSS 探针已链接进镜像 g（离线验证，未启动）——boot.img 201,887,744 字节 sha256 7b0473aed1ce8c6ea6c0076bcce2b6e05070daa6a8994d9ff253625726e6b77c，kernel.macho 8b75664005c86f2248510cbba85b5f118b04e3a79b91fb7068b686a5d7cf2aaa，payload 39ea4cc5f3724774d6d6d6b57bca18e2eacef49c6a937a4b217f12839b77b4e9；verify-boot-img-payload OK、check-image-args OK\(30 参数/598 字节\)；payload 字符串与 kernel 符号均含 k60\_cpufreq\_\*，boot.json hardware\_tested=false，没有任何真机 EPSS 读数。
- 2026-11-18 16:06: EPSS 投票写集合落地（提交 64ae77fd/25ce9bdc，仍未上机）——k60\_cpufreq\_build\_votes 按参考展开 perf\_state 0x320 与 dcvs 每核 +4×i 行（K60 4/3/1 核），k60\_cpufreq\_build\_l3\_vote 写 0x90；探针增加 mode 2（domain 0 最高非 turbo）与 mode 3（全 domain + L3），mode 1 仍是唯一有离线证据的模式；host 测试 80 项全过；archive 123,816 字节 sha256 c42a8f7b3d89a9d160ecfbfe733757897c7fc3a840048bf6f5aa66965a43a16c，llvm-nm 19 个 cpufreq 符号。
- 2026-11-18 16:17: EPSS governor 纯逻辑核心（提交 c39bf8ec/4a510725）——K60CpuFreqGovernor 保存每 domain 当前档/降档计数/quiet 计数，governor\_window 实现忙 90% 立即升、降档 4 窗口、boost 后共享簇半速地板 12 窗口；host 测试 96 项全过；archive 124,224 字节 sha256 7a19051a96891baa04b01323c213e7bab02e60fb4835a8d58172973dbe63b030，21 个 cpufreq 符号；核心尚未被任何线程调用，镜像 h 内仍是旧 archive c42a8f7b。
- 2026-11-18 16:20: platform sleep 按官网 §5 末段与 sheng ShengSleep.cpp 逐项对照后写成 docs/research/power/02-PLATFORM-SLEEP.md：K60 现场 FDT 的 TLMM 为 0x0f000000（cape-pinctrl，汇总中断 SPI 208/INTID 240，保留 GPIO 28-31/36-39），只有 PMK8350 PON 电源键（&lt;0 0x13 7 3&gt;），没有开盖/霍尔节点；本树 drivers/ArmCpu 只有 ArmCpu.cpp，全树 grep armcpu\_sleep/platform-sleep 为 0，缺 ArmCpuSleep、TLMM 访问、BootReset 喂狗与背光/触摸恢复，平台睡眠仍是未实现；sheng 参考为 ShengSleep.cpp 195 行 + ArmCpuSleep 注册（wake SPI 240/513、210 引脚 INTR\_CFG 掩码、10 s 喂狗、背光 1500/600 ms、触摸 60 ms）。
- 2026-11-18 16:29: platform sleep 纯逻辑模块落地：drivers/PongPower/K60SleepPlan.h/.c 提供 210 引脚可用性（保留 28-31/36-39）、INTR\_CFG target=AP 掩码（保留脚不动、容量不足不写）、PON bit7 实时/锁存判定、唤醒按键吞掉、wake-after deadline 与唤醒原因文本；scripts/tests/test-k60-sleep-plan.c 53 项断言全过。没有调用者：无 TLMM 映射、无 PON 读取、无 ArmCpu 注册，未上机。
- 2026-11-18 16:40: 外设电源投票纯记账模块落地：drivers/PongPower/K60PowerVotePlan.h/.c 提供 16 资源×32 owner 的 shared/exclusive 所有权、重复申请 -3、最后释放返回 1、释放顺序 stop-dma→mask-irq→drop-vote；scripts/tests/test-k60-power-vote-plan.c 58 项断言全过。不写 RSC/TCS（HR-01），无消费者、未上机。
- 2026-11-18 16:42: GPU 调频纯逻辑规划落地：drivers/PongPower/K60GpuFreqPlan.h/.c 把现场 13 档 OPP（900-220MHz）按 HFI 升序 wire index 建表，提供 19.2MHz XO tick 忙碌换算、50% 目标/1.1 倍升档/85% 到顶/4-5 窗口降档/80ms 空闲回落，以及 id 30 &\#123;1,level,bandwidth&\#125; 投票载荷；host 56 项全过。无 GMU 读取、无 HFI 投票、无 governor 线程、未上机。
- 2026-11-18 16:46: 新增 docs/research/power/00-POWER-PAGE-CONFORMANCE.md 整页 §1–§6 状态表：§1 约 80%、§4 约 85%、§5 约 20%、§6 约 60%，§2/§3 委派音频分支（feat/audio-adsp-merge c74aea80，未合并）；§5 明确只有离线模块，无 governor 线程/GMU 读取/ArmCpuSleep/真机读数。
- 2026-11-18 16:52: 官网 §5 :115-117 的触摸/帧/GPU 唤醒/fence 规则落地为纯逻辑：drivers/PongPower/K60BoostPlan.h/.c 提供触摸 1000ms、4 窗口 2 帧/300ms/60% CPU 下限、GPU 唤醒 max\(2x,578MHz\)/50ms、fence 1ms 预算；host 40 项全过。无触摸输入、无帧窗口采样、无 governor 线程、未上机。
- 2026-11-18 16:57: 新增 docs/research/power/06-FIRMWARE-MANIFEST.md：记录 ADSP adsp.mdt + b00-b25（缺 b24）共 26 段的 sha256、来源 mondrian-fw-OS3.0.8.0.zip f25e1d3b、充电器 qti\_battery\_charger\_main\_m81.ko 914d12fe、carrier FD cf4485712c29 与 UEFI 备份；整机固件和认证密钥仍无来源。
- 2026-11-18 17:02: 新增 docs/research/power/07-RAIL-ORDERING.md：审计 §5 :108；只有路线 A K60AdspRouteA.c:216-267 的 TCS4 lcx/lmx 两条真实投票，触摸 IOVDD 的 DRV2/TCS3 不在 HR-01 文本例外内，GPU 电源表只生成命令，K60PmicRail 只读；给出读状态→温控→电压→互连→频率→回读的顺序，温控与 CPU/GPU 电压仍无写路径。
- 2026-11-18 17:06: 补充 CPU 空闲换算：k60\_cpufreq\_busy\_permille/domain\_busy 按参考 \(elapsed-idle\)\*1000/elapsed 取域内最忙 CPU，host 107 项通过；archive 124,544 B sha256 82c9ccd0，23 个 cpufreq 符号。仍无内核 idle 采样调用与 governor 线程。
- 2026-11-18 17:16: 构建 image i（E:/iOS Port/Work/artifacts/power-conformance-20261118i/boot.img，201,887,744 B，sha256 f2d91f1358f23d121d524c624eeafa8b03ff93b374eb3ae2515967f13b76d472；kernel e39a45cb…；payload d35816c3…），payload 字符串含 K60CpuFreq mode 1/2/3 全部行，kernel probe-patched ad6c3a58…；verify-boot-img-payload 用 carrier FD cf4485712c29 验证 OK。镜像带 k60\_cpufreq=1，30 参数/603 字节；为容纳它构建时临时从 k60-adsp-handoff/board.toml 去掉 applog=1，因此 check-image-args REFUSED（k60\_cpufreq 未在 ALLOWED\_ADDITIONS、applog 缺失），上机后必须恢复 applog=1，该镜像只用于一次探针读取。17:20 设备 none，audio-probe-ar watcher（PID 15944，-WaitMinutes 1440）占机，未启动。
- 2026-11-18 17:30: image i 首次上机只读 EPSS（E:/iOS Port/Work/evidence/power-conformance/epss-probe-20261118-1730）：boot.json bootAccepted=true/bootExitCode=0/finishedAt 17:35:43，capture complete=true bytes=136714 stopReason=budget reopenCount=0，console.log 136,714 B sha256 a40ab2cfdeb9bbf4403bf157cc98585a10e2bdb92f7b64e42d637cc918578c60；:189-:193 mode=1 domains=3 cpus=8 lut-rows=40；d0 enable=1 state=81\(1,555,200kHz\) dcvs=0 vote=11 rows=14 top=1,804,800kHz level=13；d1 enable=0 state=0 vote=0 rows=17 top=2,496,000kHz level=16；d2 enable=0 state=0 vote=0 rows=20 top=2,995,200kHz level=19；L3 vote=13 rows=15 top=1,708,800kHz level=14。探针在 k60\_physical\_battery\_start\(\) 开头、辅核启动前执行（:203-:209 才启动 CPU 1-7），所以 d1/d2 的 0 是读取时刻状态；需在 ArmCpu 启动后补读（image j）。本轮只读，mode 2/3 未执行。
- 2026-11-18 17:44: 新增第二次只读读取（commit 950742e9）：K60CpuFreqProbe 增加 probeAll 与 k60\_cpufreq\_probe\_late，K60Battery 在 begin 成功后若 k60\_cpufreq=1 则 IOSleep\(5000\) 再读；archive 125,320 B sha256 6d66b6b84b4081b2b0cad3bba2a57ac8fb5204b8c9978b741bdb33c1fef65ed1。构建 image j（E:/iOS Port/Work/artifacts/power-conformance-20261118j/boot.img，201,887,744 B，sha256 ff5fd1780d03dbb906dc44d96c43560bd04ee3984c522ed13e4b7b5abed86401；kernel 0a53cc36422fd0b37b42d13240ced6780b3d7c6fdf0b2a0dbb9d8f396e16faba；payload 8fd783ccdd8450053c53181db70429763c0c07554b9ea053becec583318114ba），verify-boot-img-payload 用 carrier FD cf4485712c29 验证 OK：payload 内 kernel probe-patched 21557f56…、pre-patch 0a53cc36…、ADT 069a8e1b…；payload 字符串含 late read 2 次；参数仍 30 个/603 字节，check-image-args REFUSED（k60\_cpufreq 未在 ALLOWED\_ADDITIONS、applog 缺失，构建时临时去掉，结束后已恢复）。2026-11-18 17:55:18–18:00:49 上机（E:/iOS Port/Work/evidence/power-conformance/epss-late-20261118-1755）：boot.json bootAccepted=true/bootExitCode=0/returnedToFastboot=false，capture complete=true bytes=134249 stopReason=budget reopenCount=0，console.log 134,249 B sha256 0651ccccc1a36f9ed16717da6256886313bc05f0af31a381cba2bef1007cb4e7；早期 :189-:193 同 image i，ArmCpu CPU 1-7 在 :201-:207 全部 PSCI start PASS，电池首帧 :238，late read :239-:244：d0 enable=1 state=81\(1,555,200kHz\) vote=11 rows=14 top=1,804,800kHz，d1 enable=1 state=33\(633,600kHz\) vote=16 rows=17 top=2,496,000kHz，d2 enable=1 state=41\(787,200kHz\) vote=19 rows=20 top=2,995,200kHz，L3 vote=13 rows=15 top=1,708,800kHz。d1/d2 早期 0 证实为时序；本轮仍只读，mode 2/3 未执行。
- 2026-11-18 18:22:22–18:27:54 image k（EPSS 源码 eba8de2a347a4c895b3b11172e5fe19675cd675d，镜像 SHA-256 74e66779201fa61bd9038ddd3ae3e8f89a52de82576d43839a05779b27612f0b）以 k60\_cpufreq=1 真机只读。E:/iOS Port/Work/evidence/power-conformance/epss-lut-20261118-1822：bootAccepted=true、bootExitCode=0、capture complete=true、console 133,807 B，SHA-256 15143b46f4ce069767ef752f5c4e2bdfb256aed8e311de8876a61c2e5d9bd5ce。:191–:259 共 66 条有效 LUT 档位（d0/d1/d2/L3 为 14/17/20/15，top 1.8048/2.496/2.9952/1.7088 GHz；所列行 cores=4/turbo=0，不是域核数）。:304–:310 延后快照三域均 enable=1，state 1.5552/0.6336/0.7872 GHz；读到的 vote=11/16/19，L3 vote=13。无 mode 2/3 写入、无负载或温控验证。镜像参数 30 个/603 字节，gate REFUSED（未声明 k60\_cpufreq、缺 applog=1），构建配置已恢复 applog=1；仅探针证据，非发布镜像。
- 2026-11-18 18:45: 按 §5 首测前置补齐 EPSS 写入守卫（commit 42ca4421）：k60\_cpufreq\_vote\_allowed 拒绝 enable=0、空表、未列档位和超限写；写前保存每个目标寄存器原值，写后逐条回读（k60\_cpufreq\_check\_readback），再按 k60\_cpufreq\_build\_restore 立即恢复，mode 2/3 因此是瞬态验证写。测试提交 70dd3794 把 host 断言从 107 增至 128（TESTS OK 128 checks, 0 failures），archive 127,688 B sha256 77841710f182eb9cc1de5cca580c74c21203c9a30568f02dc6b9c0e68843180b；本轮只重建 archive，未构建或启动新镜像，image k 内仍是 1cb58397… 旧 archive。真机写入仍未执行。
- 2026-11-18 18:50: 参数 gate 已接受 EPSS 探针——commit 91e64b4e 把 k60\_cpufreq 加入 scripts/check-image-args.py 的 ALLOWED\_ADDITIONS（此前 image i/j/k 均因未声明被 REFUSED）；用只去掉 applog=1 token 的 board 快照重跑 image k，gate 返回 OK \(30 arguments, 603 bytes\)。探针构建仍须临时去掉 applog=1（否则 612 字节超过 DarwinBoot 607 上限），上机后恢复；docs/engineering/BOOT-ARGS.md 已补 k60\_cpufreq 的取值、调用点、瞬态写守卫与陷阱说明。
- 2026-11-18 19:14:10–19:19:37 第四次上机 image i（重复 EPSS mode 1 只读，E:/iOS Port/Work/evidence/power-conformance-epss-20261118-1913）：boot.json bootAccepted=true、bootExitCode=0、finishedAt=19:19:37.6899568+08:00，console.log 135,440 B sha256 01f82fa03bbd94b75a25908299ee81ab0e763e5078d7c726bcca2d1efa38e94a；日志 :191–:195 与 17:30 首次 image i 完全一致（d0 enable=1 state=81=1,555,200kHz vote=11 rows=14 top=1,804,800；d1/d2 enable=0/state=0 是辅核未启动的早读；L3 vote=13 rows=15 top=1,708,800），CPU1–7 在 :205–:210 PSCI start PASS，电池 sample=1 :472 SOC=89.00% 3973/4464mAh 4271mV 397mA 33.40C，sample=67 :2183 SOC=88.00% 3928/4464mAh 4223mV 397mA 34.40C；19:20 state=fastboot，无 watcher。该次是重复读数，不新增写入/mode 2/3，只确认同一镜像读数可重复且早读时序判断成立。
- 2026-11-18 22:45: 按官网 §5 :113 增加 mode 5 只读采样（commit 3e9917ed/38b84c35）——K60CpuFreqProbe 用 kernel\_thread\_start 起线程，每 16 ms 对 8 个 CPU 调 processor\_info\(PROCESSOR\_CPU\_LOAD\_INFO\)，把 user/system/idle/nice 四个累计 tick 差分成窗口，k60\_cpufreq\_tick\_delta 处理 32 位回绕，k60\_cpufreq\_domain\_busy\_elapsed 按域取最忙 CPU，再喂 governor 并打印 busy/governor/hw；不写任何寄存器、不投票，K60Battery::cleanup 调 k60\_cpufreq\_sample\_stop 退出。mode 4 继续拒绝，避免落入全域投票。host 143 项通过（含 ASan/UBSan），archive 130,648 B sha256 70856d4d51d85c1f0445f6ca94dc4115316f9bb829d5a179837118e761b49c8f，undefined-symbol 检查 imports=313 defs=139 external=242 kernel=22,909 missing=0；未构建新镜像、未上机，mode 5 没有负载/温度读数。
- 2026-11-18 23:19: image l 以 k60\_cpufreq=5 上机，16 ms 只读采样线程跑通：boot.img sha256 86d1933f…（201,887,744 B）、console 159,147 B sha256 c2ee7fa3…、capture complete=true/panicMarker=null/openErrors=4、274 条 sample win=、d0 busy 0..1000 → governor 300000..1804800 kHz、d1/d2 shared-cluster 半档下限、300 s autoreset 先到无 sample stop；无 EPSS 写入，mode 2/3 未执行；证据 E:/iOS Port/Work/evidence/power-conformance-mode5-20261118-2319。
- 2026-11-18 23:40: 复核 image l 的 274 条 mode 5 样本时发现 shared-cluster quiet 计数在每次降档落地后被清零，d1/d2 因此在半档与更低档之间来回跳，无法稳定在最低档；对照 UniXNU-sheng CpuFreqProbe.cpp:288-299，参考实现只在 busy&gt;=100 时清零 quiet，降档本身不清零。d1d3c3e3 将 quiet 更新移到 target 之前并只按 busy 判断，aef89e8c 增加 24 窗口 quiet 收敛回归；host TESTS OK 146（ASan/UBSan 同数），archive 130,592 B sha256 1ebfd4d036b4bfb9f4e5a6a6237c72f404a8566dfd96e47b9a2e0c7c30e27370。image l 是修复前构建，d1/d2 稳定降档待下一镜像复测，本轮未再上机。
- 2026-11-18 23:58: image m 以 k60\_cpufreq=5 复测 quiet 修复：boot.img sha256 51ddb82ae276a87af641922f67a9bc9eee93dc793cecba427193b30e503b78e7（201,887,744 B）、kernel 4195a842f815965e5a2b2075150112657505ce68608726d25b1afb708ea5e173、payload a83d31b81d8ad7943431d99bc5eaf9e8f3ba8b987e276bcdbd24b7c3818778b7；参数 gate OK \(30 arguments, 603 bytes\)，archive 130,592 B 1ebfd4d0；fastboot.log Booting OKAY，console 114,585 B sha256 a96a98f5cefcab7cc5899641b879e698aaef18e8e44eec8c338afd83906e4307、1,739 行、88 条 sample win=；busy=0 时 d1/d2 governor 为 633.6/787.2 MHz 最低档（修复前 image l 为 1.3248/1.536 GHz），d0 在 300 MHz/1.8048 GHz 跟随负载；捕获在 300 s autoreset 前被工具调用超时截断，boot.json 的 bootAccepted=false/-1 是默认值；设备已回 fastboot，无 EPSS 写入，mode 2/3/6 仍未上机。
- 2026-11-19 00:15: mode 6 增加只降 d0 的首次写入路径（commit 42d8e805/dc89047c）：k60\_cpufreq\_pick\_lowest 选最低非 turbo 档，voteDomain 增加 lowest 分支，写后与恢复后各 IOSleep\(20\) 并在日志追加 state=&lt;写前&gt;-&gt;&lt;写后&gt;-&gt;&lt;恢复后&gt;；升档要抬压而电压/互连/温控顺序尚未接入（官网 §5 :108），降档不需要抬压，因此 mode 6 是现有守卫下最安全的首次写入。host 151 项（含 lowest 与空表拒绝），archive 131,008 B sha256 08a95bfc8bea2dea9bd6e51ba8c17585f49fcfb47c06d6986a32c9527da7cd61，undefined-symbol imports=314 defs=140 external=242 kernel=22,909 missing=0；未进镜像、未上机，mode 2/3/6 均未在真机执行。
- 2026-11-19 01:41: GPU DCVS 窗口规则抽进 host 测试模块（commit ff49b5a6/1db88bc2）：k60\_gpu\_dcvs\_reset/window/voted 覆盖空闲累计、空闲转活跃布防唤醒档、到期、floor/top 夹取与连续 8 次被拒停止；旧代码 refused 跨整个运行累加，现按文档在成功投票后清零。host 123 项（ASan/UBSan 同），平台 archive 425,728 B、3 个 \_k60\_gpu\_dcvs\_\* 符号；电池 archive 不含该模块，仍 131,008 B/08a95bfc。image p boot.img 201,887,744 B sha256 5a03277403d68358c07910a551e3376e3aacebc8a877700f397d8e814a35b676，kernel 4b9fa1f9…、payload 7a6c8912…，参数 gate OK（30 arguments, 605 bytes），仍未上机。
- 2026-11-19 02:05: GPU DCVS 接上官网 §5 :116 的提交窗口输入：PongAdrenoCp.cpp 导出只读 pong\_adreno\_cp\_pending\(\)（CP\_RB\_RPTR \!= CP\_RB\_WPTR，CP 未启动返回 -1），DCVS 每 16 ms 调 k60\_boost\_window\(\) 累计四窗口判定，并每 10 s 打 DCVS frames 行（result=0..4、a=d0 顶部 1,804,800 kHz 的 60 % 下限与是否活跃、b=累计提交窗口）；K60BoostPlan 的 40 项 host 断言覆盖该判定。平台 archive 427,904 B，新增 K60BoostPlan.o 与 \_pong\_adreno\_cp\_pending；电池 archive 仍 131,008 B/08a95bfc。floor 只记录，尚无 CPU 投票消费者，也未上机。
- 2026-11-19 02:14: image o（boot.img b8e44043282a774a2c449a90ac66c582912ca42b3256d7239886718e5c9ffcf2）上机 300 s 验证 GPU DCVS：22 个启动阶段 COMPLETE，DCVS started result=0 a=0xd00000001 b=1，随后 24 条 DCVS window result=1 a=0 b=0（约 4 分钟，console 138,144 B sha256 ba1d374b805be831935d07f8878c92854369105f3effb5c747b5357c4a9b756e），无 STOP、无 panic、无拒绝投票。整轮没有 GPU 提交，忙碌计数器恒 0，governor 停在 floor，HFI id 30 投票一次也没走到；为此新增 pong\_gpu\_dcvs=2 一次性升档探针（commit bc527ecc），image q 正在构建。
- 2026-11-19 02:36: image q（boot.img c3109a89cfe13b62b7f5c2446ac528c20eaa96dac2e1844844974039c342ef42，kernel 145488d8e2a57eeb2c411662d778a8c15a506b73e4ffedf982e158f51ba13c61，payload fa38bd13118802893de5e06f0dfa0990cc5668ba18ad284ca91823fde22157f2，参数 gate OK 30 arguments/605 bytes）以 pong\_gpu\_dcvs=2 上机 300 s：DCVS started result=0 a=0xd00000001 b=1 后，DCVS probe up result=0 a=0x200000000 b=0x1、DCVS probe restore result=0 a=0x100000000 b=0x0，HFI id 30 的升档与还原投票均被本板固件接受（错误码 0）；29 条汇总窗口、console 139,802 B sha256 e6aae5c1941fe5f3132c863005b0d3f43d5bc1dd5e64263e015d146754489e36、无 panic、无 STOP DCVS。仍无 GPU 负载，因此没有「忙碌计数升高→governor 升档→投票→频率变化」的闭环数据，也没有帧时间/带宽证据；触摸/帧/fence 与温控/电压顺序仍缺。
- 2026-11-19 02:47: image n（boot.img 25f106995601f47c4c098906ddbf549e761ec68891ff403fa874ad6638dfc52c，参数 gate OK 30 arguments/603 bytes，k60\_cpufreq=6）首次在真机上写入 EPSS：:191 mode=6 domains=3 cpus=8 lut-rows=40，:202 "mode6 vote d0 level=0 \(300000kHz\) dcvs=0 writes=1 readback=ok restored=1 state=81-&gt;15-&gt;81"——d0 从 0x81（1,555,200 kHz）写到 0x15（300,000 kHz），逐条回读一致，随后恢复 0x81；console 128,863 B sha256 8558ae64db1556007e48cfa941dc6ac261f2ce845e27eb654623ef92c6d4e773、2,049 行、无 panic。这是本板第一次完成 EPSS 频率寄存器的写入、回读与恢复，只降不升、不涉及抬压；只动 d0 一个域，mode 2/3 升档、d1/d2/L3、governor 写回与温度/throttle 观测仍未上机。
- 2026-11-19 03:06: mode 7（commit 545315da，archive 133,360 B sha256 b20c156319667cf09c0d118a9aa9b7c20029cf5b52e01f4499ab353fdb51bbbc）在 mode 5 的 16 ms 采样线程上加入受限期 governor 写回：第 10–20 秒之间只执行降档，升档请求打印 raise refused 并退回已投档位，最多 16 票；每次写前保存原值、写后回读，回读不一致立即恢复并停用该域；到第 20 秒或线程停止时恢复全部已写域并打印 mode7 restore。起始档位改为按 DOMAIN\_STATE 的 L 字段回查原始 LUT（mode 6 的 81→15 证明该字段不是行号）。host 仍 151 项，undefined-symbol 检查 imports=314 defs=140 external=242 kernel=22,909 missing=0；尚未上机，未做温度/throttle 观测，升档与 d1/d2/L3 写回仍未执行。
- 2026-11-19 03:26: image r（boot.img sha256 684aa20d，参数 gate OK \(30 arguments, 603 bytes\)，console 164,926 B sha256 ed4080bb，277 条 sample win=，panicMarker=null）以 k60\_cpufreq=7 完成首次 governor 写回上机：mode7 armed win=854 d0 level=9 后写 level=9 \(1324800kHz\) readback=ok state=81-&gt;69，10 s 后 mode7 restore domains=1 votes=1，硬件回到 1.5552 GHz；同轮一次 raise refused，升档未写。archive 133,632 B sha256 7584fcec；commit 9242990d 把固定 10–20 s 窗口改为首次降档窗口后 10 s（100 s 上限），因为 image l/m 直到 win 4864/5312 才首次降到 300 MHz，旧窗口永远不会触发。
- 2026-11-19 03:58: image s（boot.img sha256 47c2197696a78249314d38ba6386585b69da9f74aae0d5a97a8001832089c819，kernel aace59b0bd8ca2ab477603c442051423ca7bfd6df994e2ff6e1a7be7f1973d48，payload 9e8d734ffe71e92606e3b9069712ab74244d2188ba1bcec88fc974bbbec0da64，参数 gate OK \(30 arguments, 603 bytes\)，console 165,881 B sha256 d98bdc3041f2ad647aa283b030d3323b4d28b7eaa33faf9956e160fe2edd03，277 条 sample win=，panicMarker=null）以 k60\_cpufreq=8 上机，mode 8（commit ea8e4e20）首次把升档也写进 EPSS：sample start apply=8，mode8 reseed d1 state=33 level=0 / d2 state=41 level=0，armed win=625 d0 level=13，apply d0 level=13 \(1804800kHz\) readback=ok state=81-&gt;94，apply d0 level=7 \(1132800kHz\) state=94-&gt;59，apply d0 level=11 \(1555200kHz\) state=94-&gt;81，11 票后 restore domains=2 votes=11，恢复后 d0 hw 从 1.8048 GHz 回到 1.5552 GHz。d1 五次写回最高 apply d1 level=16 \(2496000kHz\) readback=ok state=130-&gt;130，采样 hw 始终 2.496 GHz，说明 EPSS 不接受大核簇持续投票，d1/d2 仍自主变频。archive 134,064 B sha256 ffaf7e43，host 151 项，undefined-symbol imports=314 defs=140 external=242 kernel=22,909 missing=0。
- 2026-11-19 04:36: image u \(mode 9 DCVS-control probe plus the imported 0617 thermal patch, boot.img sha256 fab4fe61...\) was accepted by fastboot but the CDC-ACM console never enumerated \(capture.json state=port-not-observed, 0 bytes, portSeen=false\) and the device stopped enumerating until a forced reset. The thermal import was reverted in 27ceb919: patch 0617 installs an early bsd\_init ml\_io\_map consumer plus a polling thread, and this tree is 170 commits ahead of the thermal branch base, so the cherry-pick is not mechanical. Mode 9 has not been re-run. Decision recorded in docs/research/power/00-POWER-PAGE-CONFORMANCE.md: park active cooling \(option 1\), keep the read-only thermal line on feat/thermal-tsens \(22 sensors, level 3 published as Thermal\_Level\_Warning, device evidence 2026-11-15\), and revisit after a GPU 120 fps flight with a default-off pong\_thermal\_cap=1.
- 2026-11-19 05:07: 官方 §5 :116 的帧下限接进 CPU governor（commit cbdf382f）。mode 5/8 的采样线程每 16 ms 读 pong\_adreno\_cp\_pending\(\)（CP 环 RPTR≠WPTR 表示本窗口有 GPU 提交）喂 K60BoostPlan，再把 k60\_boost\_frame\_active\(\) 作为 framing 传给 k60\_cpufreq\_governor\_window；mode 8 的允许升档窗口因此会把 60% 顶部下限写成 perf-state 投票。K60BoostPlan 与 CP 环读数由 Adreno archive 提供，电池 archive 只引用，kernel.macho 同时可见 \_pong\_adreno\_cp\_pending、\_k60\_boost\_\* 与 \_k60\_physical\_battery\_start。host cpufreq 151 项、boost 40 项；battery archive 136,600 B sha256 9f1197155d65298d7115648eee37a483c8c78c2cf75389f09128a400e52d5f21，symbol audit imports=320 defs=140 external=248 kernel=22,956 missing=0。image w（boot.img 201,887,744 B sha256 005b3095600174911d29d4769ce31385fb296447505c07b707d39d719605f94c，kernel ca262497406d0b6986ac75c838a95da0f63d4fc5a068a9086775a9f9d3a3a23c，payload 4afb4bd7904a1acdd14e6e396225d9b9ef0727e68d0d662a3f952696a5d83af0，参数 gate OK 30 arguments 603 bytes）于 05:07 上机：console 166,296 B sha256 de6160f6ea473bba180b9a7f83a5d62a7e61a40d69c291ffb6789022bc0020ae，276 条 sample 全部 fr=0，mode 8 仍执行 apply d0 level=13 state=81-&gt;94、d1 level=6/0 state=130-&gt;130、restore domains=2 votes=3。启动全程没有 GPU 提交，帧下限未激活，§5 :116 的 300 ms/60% 效果仍待有 GPU 负载的镜像验证。
- 2026-11-19 05:38 触摸保持接线：补丁 0626-k60-touch-activity.patch 在 bsd/dev/pong\_input.c 导出 pong\_touch\_report\_count\(\)（每次 pong\_touch\_post 原子自增）；drivers/PongPower/K60CpuFreqProbe.cpp 的 16 ms 采样线程在计数变化时调 k60\_boost\_touch\(\)，1 s 窗口内把 boost 传给 k60\_cpufreq\_governor\_window，mode 8 升档写回会把 P 域抬到 top，sample 行末尾加 tb=&lt;0\|1&gt;；drivers/PongAdreno/PongAdrenoDcvs.cpp 在同一窗口把目标档强制 top，日志 DCVS touch top/release。commit aa3bada7（4 files +75/-7），host 151+40 项通过，battery archive 137,016 B sha256 baefc96112e268be74b4478222ff6d9bbd0d549ce9618c918f4519a15b882f5a，platform archive 428,712 B；image x 用 pong\_handoff\_publish=1 + k60\_cpufreq=8（30 项 603 B）构建，尚未上机，触摸窗口与帧下限仍需真机触摸/GPU 负载验证。
- 2026-11-19 06:03 触摸重开窗口：commit 9b8a36b6 在 K60CpuFreqProbe.cpp 里给触摸/帧各自重开短写窗口（触摸 63 窗口≈1 s、帧 19 窗口≈300 ms，applyUntil 取较晚者，总票数上限 32），日志打印 touch window/frame window；battery archive 137,320 B sha256 ef257c01de938b5356543c6f61773e01a2d02e84b70b3cd1fe62c5ef7e590ff3，host 151+40 项通过。image x（boot.img 5fd27783…，kernel f1605e01…，payload 1759b03c…，30 项 603 B）05:47 上机触摸：12 条 touch boost、7 条 tb=1、计数 1→7，d0 governor 抬到 1,804,800 kHz 但 hw 仍 1,555,200 kHz，因为 mode 8 的 10 s 写窗口先结束（restore domains=1 votes=5）。image y（boot.img 71141ac7…，kernel 1e4327b6…，payload fb1699e0…）由 9b8a36b6 构建，尚未上机。
- 2026-11-19 06:47 信号窗口脱离 100 s 上限：image x 的触摸发生在 \~121 s，9b8a36b6 的重开窗口仍被 kApplyLatestEndWindow=6250 挡住；commit a0e8a060 给信号窗口加 signalArmed 例外（仍受 32 票预算），battery archive 137,384 B sha256 b65a10f1ef5ea1382f22424a4ffbc94f9e05f81bd9a114c6b4c42150d96b4848，host 151+40 项通过；image z（boot.img 59921097879aa89051d960c31091270e1989a1bc8e7f638fb480ab50a01ffcab，kernel 4ff48940087aa8a6b38d07dab26fdebe03bee75b3abe20d8c64a8d561b73942f，payload 3413b2bab6d7ec4ed3e292692b593906a11d1faadba324ef0622c35a67d30274，30 项 603 B）已构建；06:47:26 尝试上机时 supervisor 报 target 6033dbec is not in fastboot，设备随后 state=none，wifi/audio watcher 占用空窗，未上机。
- 2026-11-19 07:18 触摸写回上机成立：image ab（boot.img sha256 a0563a087977a43da07e424690def69516007944e0c5012f57302ad689947573，kernel e5a26b916aca0b1e77f4599e5c008dbd6d0420daa9967dfa81a9e461560e4787，payload 7bfe4b925daf8b4447b604ea1f9b1bc3211c697918a02a6b9b44c1203e55b037，archive 137,512 B sha256 254bd7136bdac192dd42ada0636a90be71e8f462aa2c5bdcd8c5426753083048，30 项 603 B）由 a6a51bc5 的 forceVote 强制信号窗口首票；win=6937 日志 mode8 touch boost active reports=1 与 touch window span=63，d0 apply level=0 state=36-&gt;15、apply level=13 state=15-&gt;94，win=6976 样本 d0=1000/1804800kHz/hw1804800kHz tb=1，窗口末 restore domains=3 votes=27；证据 E:/iOS Port/Work/evidence/power-conformance-touch-ab-20261119-0715，console 176,279 B sha256 4fbecff2a1a7ac937de4375b7091728d882735ec23f9c1310ff286c66f0b7941。同轮第二触 win=7207 只写 5 票即 votes=32 恢复，暴露 32 票预算为整轮累计；且 k60\_cpufreq\_target 的 boost 只作用于 shared\_cluster，d0 的轻触摸不会抬档（win=6976 的 1.8 GHz 来自 busy=1000）。commit 43af2a5c 把 appliedVotes 在两个 arm 分支清零、boost 改为对每个域取 top，host TESTS OK 154 checks，archive 137,520 B sha256 5d6d1203f83428a63ee71061e6b70198dc15bf20196942eb3055c53595bc7117，image ac 已构建待上机。
- 2026-11-19 07:43 image ac 两次上机（boot.img sha256 0d5a5411f7f5d6f2692c374ba1826b5add795a3ed4df0aab960b2a55e0438d9d，kernel 001003aa601eee2f718927e48f3a8f3d3d13213e3f7763014acd6deb53f42547，payload 54455619a405869c3b94fdc00eb566848b45bdcca9054eb6936222d81d2b236e，30 项 603 B）：07:34 与 07:43 两次启动都正常，mode 8 分别 restore domains=2 votes=9 与 votes=7，但采集窗口内没有屏幕触摸，console 169,097 B sha256 c273179dfc89e12f38e5564213ad78b67d1a69fdf036948e7741a080b7f17d3b 与 157,453 B sha256 ebba0042f9f4a06897cb2fc6500f672792a7a001cbff8b47ae070b4e0ca66182 的 276/273 条样本全为 tb=0；43af2a5c 的轻触摸抬 d0 与每窗口票数预算仍未上机触发。
- 2026-11-19 07:56 用 image t（k60\_cpufreq=9，boot.img sha256 567d9b62290903afae7e6de000d9f219a9520f57b4f436660db23745183775d7，30 项 603 B）验证 mode 9：fastboot 报 Sending/Booting OKAY，但 console.log 到 07:59 仍为 0 字节，capture.json state=port-not-observed、bytes=0、complete=false、returnedToFastboot=false，设备状态 none，需强制复位；04:36 的 image u（mode 9 + 0617 thermal）是同一签名，而 image t 不含温控补丁，因此共同因素是 mode 9 的 DCVS 控制位/全行写入，温控补丁未被证明有罪。提交 3a0a5511 在入口拒绝 k60\_cpufreq=9，探针代码保留待新固件证据；archive 137,552 B sha256 acc72f00d50c80acce3793ee52c59df461ae1e51c4847d5f21fa440d4918efb9，host TESTS OK 154 + 40，符号审计对 image ac 内核 imports=323 defs=140 external=251 kernel=22,944 missing=0。d1/d2 为何无视持续投票仍无答案。
- 2026-11-19 08:09 平台睡眠唤醒路径数值钉进 host 断言：K60SleepPlan 增加 k60\_sleep\_watchdog\_due（睡眠中每 10 s 喂狗）、k60\_sleep\_wake\_after\_ms（platform-sleep-wake-after 秒→毫秒）、k60\_sleep\_backlight\_ready（等两帧，最长 1500 ms，无帧计数 600 ms）、k60\_sleep\_touch\_reestablish（报告间隔严格大于 60 ms 才重建触点，0 表示无接触）；test-k60-sleep-plan.c 从 53 增到 73 项，TESTS OK 73 checks \(0 failures\)，覆盖喂狗 9999/10000/10001 ms 与时间倒退、wake-after 0/1/30 s、背光两帧与 1499/1500/599/600 ms、触摸 0/60/61 ms。仍是纯逻辑：无 ArmCpuSleep、TLMM/PON 访问、喂狗接管、背光/触摸恢复调用者，平台睡眠状态仍为未实现。02-PLATFORM-SLEEP.md、00 状态表、docs/INDEX.md 已同步。
- 2026-11-19 08:20 六个离线电源套件收进一条命令：新增 scripts/tests/test-k60-power-conformance.c，用 \_Static\_assert 把官网 §5 的数字钉在跨模块位置（CPU 1.25 倍余量 125、四窗口降档、GPU 50 % 目标 500、578 MHz 地板、触摸 1 s、帧 300 ms/60 %/四窗口两帧、GPU 唤醒 50 ms、fence 1 ms、喂狗 10 s、背光两帧 1500/600 ms、触摸 60 ms、投票释放顺序），并在运行期校验边界（999/1000 ms、331/332 ms、1000/1001 us、9999/10000 ms、60/61 ms 等）共 27 项；scripts/tests/run-k60-power-host.sh 依次运行 cpufreq 154、gpu-freq 123、boost 40、sleep 73、vote 58、conformance 27 共 475 项，每套必须打印其记录的数量否则失败。运行：bash scripts/tests/run-k60-power-host.sh（WSL/Linux，可选输出目录）。只覆盖离线逻辑，不替代真机证据；ADSP/电池套件仍在 run-k60-handoff-host.sh。
- 2026-11-19 08:26 GPU 预唤醒：官网 §5 要求 GPU 从空闲恢复后 50 ms 内到两倍频率、至少 578 MHz。此前 K60GpuDcvs 只在忙碌计数离开零后布防唤醒档，空闲降档后的第一帧仍按低档计划。commit 34ab1da1 在 K60GpuFreqPlan 增加 k60\_gpu\_dcvs\_submit\(\)（提交窗口活跃且 idle 时布防，更新 wake\_end/wakes，夹到 top；window 判定不再重复布防），PongAdrenoDcvs 每 16 ms 用 k60\_boost\_frame\_active\(\) 判断提交窗口，pending&gt;0 且活跃时先布防并打印 \`DCVS prewake\`。host GPU 套件 123→140，六套件总计 492（154/140/40/73/58/27）；ASan/UBSan 140 项通过；平台 archive 重建并含 \`\_k60\_gpu\_dcvs\_submit\`。未构建新镜像、无设备，预唤醒待有 GPU 提交的镜像上机验证。
- 2026-11-19 09:55 平台睡眠等待路径从官方 ArmCpu 组件回移到 K60 自带驱动：新增 drivers/ArmCpu/ArmCpuSleep.h（BSD-2-Clause-Patent，板级 56 B/统计 48 B/SPI 位图 32 字，含 keep/decide/deadline/timer/pending/storm 内联判定），ArmCpu.cpp 加入 armcpu\_sleep\_register、GICD\_ISENABLER 保存与唤醒源保留、CNTV 绝对截止、PPI 27 定时器与 should\_wake、风暴屏蔽、PSCI CPU\_OFF，并在 quiesceCPU 里当 platform-sleep=1 且 ml\_is\_quiescing\(\) 时进入 ml\_arm\_sleep；patches/xnu/0627-k60-platform-sleep.patch 在 ml\_arm\_sleep 的 boot 分支调用 arm64\_platform\_sleep\_hook\(TRUE\) 后 arm\_init\_cpu，在 secondary 分支调用 hook\(FALSE\)；drivers/PongPower/K60PlatformSleep.cpp 是目前仅定时器唤醒的板级 hook（无 PON 键路由），由 k60\_physical\_battery\_start 注册；scripts/tests/test-armcpu-sleep.c 1038 项，七套件共 1530（154/140/40/73/58/1038/27）。commit 4216ae6d（实现）、ed60a6b3（测试）。首次镜像 z 链接在 bootstrap 阶段只报 \_armcpu\_sleep\_register 未定义：bootstrap 的 BOOTSTRAP\_KERNEL\_ARCHIVES 只强制加载 GPU 与电池 archive，未加载 ArmCpu；commit 407ea557 在电池之前补上 -force\_load libArmCpu.a。电池 archive 140,048 B sha256 f867efca7abb2a1e64e4a22fdf3b0e67e905dd7b94b7a10ba4d5305ca2a71a64。镜像 z 重建与上机（默认 0，随后 platform-sleep=1 + wake-after=5）仍未完成；PON 电源键 SPI 481/INTID 513 路由、喂狗端点、背光/触摸恢复调用者仍缺。
- 2026-11-19 10:17 image z 默认启动上机：boot.img 201,887,744 B sha256 b167d4f9046d1250e10e2806d47b967861ef3e40f6c26036d0bfee6e149cf4d6，30 项 603 B；10:12:21 启动，SpringBoard 运行，\`K60Sleep: board hook registered rc=46\`（KERN\_NOT\_SUPPORTED，hook 未安装）且无 prepare/restore；10:17:43 由 k60\_autoreset=300 复位回 fastboot。console 168,735 B sha256 4ec7b2c63480829b0a39ab37dfd2d771899f09d16cbef2c2ea25ea3860aa5fd5，2491 行，capture.json panicMarker null、state=captured-budget-complete、resetMarker K60 USBLOG: restart reason published。证明 platform-sleep 默认 0 不改变启动路径；platform-sleep=1 + wake-after=5 的 5 s 睡眠仍待测。
- 2026-11-19 13:11/13:28 平台睡眠第一次进入 IOCPUSleepKernel：w9（boot.img 0fc5a22380ae5b6e06ed2c389496aeb9049c623e446e194aee2803aca48bfdd8，kernel d87590f670a5012a5358b90ebff6b19e458090159b4b455b7b6aaaa806fc4a4f，payload 2800c16a285c358b86c89bdbb18cb3b8de6a1777be80c18c5aea0dce2b5c5a7d，30 项 607 B）在 11:39 以 platform-sleep=1 platform-sleep-wake-after=5 k60\_slp=6 上机，sleepSystem rc=0，K60TRACE 显示 sleep enter cpus=8、sched override、platform actions、quiescing、halt cpu 7..1、secondaries done、resumed；ArmCpu sleep report phase=5 entries=1 spurious=0 last\_intid=27 last\_reason=2，K60Sleep report prepares=1 restores=1，timer PPI 27 唤醒成立。随后唤醒循环 panic Spurious wakeup of cpu 1 @IOCPU.cpp:334，原因是 secondary 在 CPU\_OFF 前没有 setCPUState\(Stopped\)。w10（commit 24746184，boot.img 4399eea5095c1177f508f77d0052f041abf670addaef871ed497d47b50475fbc，kernel 20a0aac951172368b495dfa716582d6e13c69d171058e2824dd8069bebccac1d，payload 0e686049c34c900a31d04f2816562d779632f43a10e57b42995c534b57bf741e）先把 secondary 置 Stopped，console 有 halt 7..1、secondaries done、resumed 和同样的 report，但没有 wake cpus done/IOCPUSleepKernel 退出，13:29:07 后硬挂，用户手动复位 fastboot。结论：等待路径与 timer 唤醒成立，完整恢复（secondary processor\_start）未通过；iOS16 暂停上机，iOS27 按 docs/research/power/08-IOS27-POWER-PORT.md 使用 catalog ArmCpu + sheng xnu-12377 补丁重做。0624 boot-complete helper 与 0625 K60TRACE 只用于 bring-up。
- 2026-11-19 14:36 PDMEM perf-lock 投票接入：t970 的 pong-arm-cpu ac65513 与 zizhan 034a0b0 在同 SoC 上先把硬件 LUT 行号写到 PDMEM 0x17d09804/0x17d09808/0x17d0980c 再写 perf\_state，K60 的 cpufreq-hw DT 也声明 qcom,perf-lock-support；K60CpuFreqPlan 增加 k60\_cpufreq\_pdmem\_offset（0x804+4\*domain）与 k60\_cpufreq\_build\_pdmem\_vote，探针 mode 2/3/6/7/8 在 perf\_state 之前写 PDMEM 并在恢复时写回原值，DCVS\_CTRL 仍只读；离线编译通过，battery archive 142,632 B sha256 ced339971984e7e4331086a43470fa6e2778d108ac1b5e439f24ae9cc15cf495，host CPU 166 项、七套件 1542 项通过；尚未上机，d1/d2 是否因此接受持续投票待 image 验证。
- 2026-11-19 14:52 按 zizhan 034a0b0 的 PongCpuPolicy L3 mode 2 接入 L3 跟随：同 SoC 的 L3 dcvs 窗口 0x17d90000 + vote 0x90 由三个 CPU 域的最快档占比决定，触摸 boost 时直接顶到 L3 top；K60CpuFreqPlan 增加 k60\_cpufreq\_pick\_at\_least（最低不低于目标 kHz 的档位）与 k60\_cpufreq\_l3\_target（boost 取 top，否则取 max domain\_khz/domain\_top 的百万分比乘 L3 top，再取不低于该值的档位），探针 mode 10 默认关闭，映射 0x17d90000/0x4000，读 L3 表，写 0x90 后回读并在窗口结束/线程退出恢复原值，回读不一致立即恢复并停用；未写 DCVS\_CTRL。host CPU 184 项、七套件 1560 项通过（ASan/UBSan 同），battery archive 144,528 B sha256 61f1345f8b42706efb6eb018f6f625a6a0198960a7c5258f7b8778e7846658c2；尚未上机，L3 跟随是否改善延迟/功耗待有触摸与 GPU 负载的镜像验证。
- 2026-11-19 15:33 投票路径统一遵守硬件上限：voteDomain 在选档前读 0x30c，bit2 置位且 cap 低于表顶时用 readTableCapped 以 cap 重建 LUT，cap 低于最低档时跳过投票并打印 hardware cap=… below table；mode 2/3/6/7 不再可能投到固件 ceiling 之上。未写 DCVS\_CTRL；离线编译通过，battery archive 145,928 B sha256 61ed83175bb9be778ad9b6a0f43096eef9b8095235e031f4c025b266d8d13672；host CPU 203 项、七套件 1579 项不变；尚未上机。
- 2026-11-19 15:10 接入 zizhan 034a0b0 的硬件上限：同 SoC 策略在 0x30c bit2 置位时把上限收紧到 \(0x20 &amp; 0xff\) × 19.2 MHz，避免 governor 投票越过固件当前 ceiling；K60CpuFreqPlan 增加 k60\_cpufreq\_hardware\_cap（bit2 未置位或 state 为 0 返回 table top，否则 min\(top, state×19.2 MHz\)）、k60\_cpufreq\_target\_capped（在 cap 内选档，cap 低于最低档返回 table count）与 k60\_cpufreq\_governor\_window\_capped；探针每窗口在三个 domain 读 0x30c 与 0x20，按 cap 选档并只在 cap 变化时打印，cap 低于表时跳过投票。未写 DCVS\_CTRL；host CPU 203 项、七套件 1579 项通过，battery archive 145,392 B sha256 6c8bb27239e0c0323eca93fbdbb632b5b37037317d7c39d210cec89d1888c512；尚未上机，0x30c 语义按 zizhan 移植、K60 未读回。
- 2026-11-19 15:25 mode 1 增加只读硬件上限回报：probeDomain 读取 0x30c 原始值并用 k60\_cpufreq\_hardware\_cap 算出 cap，日志在 dcvs 后追加 limit=0x… cap=…kHz，不写寄存器、不改变 enable/投票；目的是让下一次最低风险的只读启动直接确认 K60 的 bit2/state 语义（目前只按 zizhan 移植）。离线编译通过，battery archive 145,488 B sha256 135b8ff5fe862cfe3f5eec8c38dd33bec56c04a4d0e79d594834e15a2f60f45b；host CPU 203 项、七套件 1579 项不变；尚未上机。
- 2026-11-19 15:40 用上游 Linux qcom-cpufreq-hw.c 核对 0x30c 语义：该偏移是 REG\_INTR\_STATUS（不是静态硬件上限），bit2 是 GT\_IRQ\_STATUS，即 limits mitigation（LMh/DCVS）事件；同一驱动的 limits\_mitigation\_notify 在事件置位时读 REG\_DOMAIN\_STATE 0x20 的 GENMASK\(7,0\) 并乘 xo\_rate/1000，正是 zizhan/K60 使用的 \(0x20 &amp; 0xff\) × 19.2 MHz。Linux 的 target\_index 也先写 PDMEM（perf-lock）再写 REG\_PERF\_STATE，与我们的顺序一致。我们把命名从硬件上限改为 limits 上限，探针日志改为 limits/status，仍只读 0x30c、不写 0x304/0x308（IRQ enable/clear 属于 IRQ owner）；bit2 是电平还是锁存、0x20 是否实时反映限频，需下一次 mode 1 只读上机确认。代码修正 commit 72315051；battery archive 145,920 B sha256 708602a02ac73024cefb1bf336fa94884a66eca842d56fd56bae9d46e11c6720；host CPU 203 项、七套件 1579 项通过；尚未上机。参考 https://raw.githubusercontent.com/MotorolaMobilityLLC/kernel-msm/android-14-release-u1ug34.23-28-2/drivers/cpufreq/qcom-cpufreq-hw.c。
- 2026-11-19 16:12 按官网 §5 :108 落地纯顺序/回滚模型 K60RailPlan（drivers/PongPower/K60RailPlan.h/.c，commits 2db8ae79/b94cd1ba）：状态 confirmed\(khz/uv/bw\)；k60\_rail\_plan 先校验当前点，升档且温控不允许返回 -2，容量不足 -3，非法点或升频却降低电压/带宽 -4；升档 regulator→interconnect→frequency→readback，降档反向，同频先抬后降；k60\_rail\_commit 只在回读成功时前移 confirmed。host conformance 107 项（原 27），七套件 1659 项（203/140/40/73/58/1038/107），ASan/UBSan 同数，portability 六模块；该模块未进电池 archive、无调用者、未上机，仍无寄存器写。
- 2026-11-19 16:30 核对 GPU HFI 带宽字段语义：Linux msm a6xx、sheng package/GpuPowerProbe.cpp:2033 与 zizhan PongAdrenoGmu.c:317-325 一致显示 HFI id 30 的第三字是 bus level/index（带宽档索引），不是 kB/s；K60 的 PongAdrenoGmuSetLevel 以 PongAdrenoPowerLevels\[13-want\].bus 作为该索引，PongAdrenoDdrBandwidth\[12\] 仅在启动时把各档带宽命令预编程到 DDR，DCVS 已按档投票。故不需要新增纯带宽映射模块；04-GPU-FREQUENCY.md、BOOT-ARGS.md、00 行 :54 与 08 矩阵已把 bandwidth 更正为 bus index。未改运行时代码路径/寄存器、未重建 archive、未上机；host 七套件 1659 项不变，check-docs 211 项与 check-boot-args 62 项通过。
- 2026-11-19 16:34 官方 §5 :108 的回读失败回滚补成显式序列：K60RailPlan 增加 k60\_rail\_rollback\(attempted, confirmed, ...\)，以 attempted 为起点、最后确认点为终点生成反向步骤（降档时先频率、再互连、再稳压器；升档反向），始终带 readback；confirmed 是已准入点，因此回滚不受温控门拒绝，避免失败后停在半应用状态。conformance 套件 107→134 项（新增 27 项：降档/升档顺序、同点、空参、非法点、容量不足与精确容量），七套件 1659→1686 项；未改运行时/寄存器、未重建 archive、未上机。

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- Power 的 Route A ADSP 启动和电池发布路径已在真机验证：owner stage 1-5 rc=0，PAS1 发布 epoch=1 flags=15，电池 sample 已发布；因此不再以未上机或未授权镜像为限制。仍未验证 sleep/resume 行为、音频路由、轨电压读回和 TCS4 ownership 冲突；首次发布后后续刷新已由 image e 的 12 条连续样本证明，但 battery UI 的持续显示未在本分支镜像上截图核对（09:26 audio-probe 的 100% 显示只是独立观察）；QMP AOP 时序和首轨失败回滚仍有已知边界；电池 CURRENT\_NOW（属性 9）在该 ADSP 上不应答，K60Battmgr 跳过该请求，XNU 充电电流只能取 USB 输入电流，C3 全窗口与 Android 电池电流比较受系统负载差影响；11:56 电流符号归一化后，11:47 的 13 对匹配电流窗口 ΔI=29mA 但 ΔV=119mV FAIL，只有 image f 11:13 低电流 3 对 PASS 且电流未比较；12:19 Android 复核显示 status=Charging 时 current\_now 可从 +1002mA 净放电变到 -413mA 净充电（E:/iOS Port/Work/evidence/power-conformance/android-status-current-20261118-1219），而 XNU 的 Amperage 是 USB 输入电流，C3 全窗口不能把两者当作同一电流方向比较。官网 power §5 的 GPU 调频已上机（image o/q，投票被接受、无负载驱动）、platform-sleep 尚未在本分支实现；CPU EPSS 的写入已由 mode 6/7/8 上机验证（image n/r/s），此处记录最初的只读阶段：image i 早读、image j 延后读、image k 逐行转储；延后读三域均 enable=1，早读 d1/d2=0 只是时序，66 条有效 LUT 档位已读取。drivers/PongPower 的 ADSP Route A rail ledger/lcx/lmx votes 和只读 K60PmicRail 仍是仅有的真实轨道投票；CpuFreqProbe/ShengPlatformPower/GpuPowerProbe 在 sheng 上齐全，K60 尚未接入。2026-11-18 12:55 采集显示本板 Android voltage\_ocv 可读且近似恒定（4324/4323mV），voltage\_now 随负载在 4293–4331mV 变化；12:57 第三次 image f 上机后低电流 3 对 C3 对 ocv/now 均 PASS（\|ΔV\|=42/48mV），10 行全窗口仍 FAIL（ocv 81mV、now 74mV 且符号相反），说明 11:47 的 119mV 电压差与 Android 端电压在高负载下的 IR 压降一致，但拿不到同向高电流配对，OCV 假设仅得到支持而未证明。
- §5 已有 mode 5 只读采样、mode 6 单域降档、mode 7 只降写回与 mode 8 双向写回（image r/s 上机，d0 双向成立、d1 写回后硬件仍 2.496 GHz）：10 s 统计窗口已实现，触摸/帧信号已接线（image x 上机触摸、image w 采样 CP 环），仍没有平台睡眠或外设供电归属；GPU 已有 GMU 忙碌计数器、HFI id 30 投票与 16 ms DCVS 线程（image o/q 上机，投票被接受但无负载驱动升档）；温控只读线在 feat/thermal-tsens（22 传感器、等级发布），主动降温按方案 1 park，本分支不接线（image u 04:36 与 image t 07:56 两次 0 字节、设备失联，共同因素是 mode 9 而非温控补丁；3a0a5511 已禁用 9，thermal 导入仍由 27ceb919 回滚）；image i/j/k 的 mode 1 只读验证已覆盖启动时序与有效 LUT（14/17/20/15），未测负载频率、温度或 throttle，写入守卫/回读/恢复与 mode 5 采样已于 2026-11-18 23:19 在 image l 上机（274 条只读样本，d0 可降到 300 MHz），但没有 sample stop（300 s autoreset 先到），真机写入已于 2026-11-19 02:47 由 image n 的 mode 6 完成（d0 state=81-&gt;15-&gt;81、readback=ok restored=1，只降不升）；§5 另有外设投票纯记账模块（K60PowerVotePlan，host 58 项，无消费者、不写 RSC/TCS）。§5 GPU 已有 GMU XO 忙碌计数器、HFI id 30 投票与 16 ms DCVS 线程（K60GpuFreqPlan host 140 项，含提交预唤醒，PongAdrenoDcvs，opt-in pong\_gpu\_dcvs=1），image o 于 02:14 上机（线程/计数器成立、整轮无 GPU 提交、未触发投票），image q 于 02:36 用 pong\_gpu\_dcvs=2 验证 HFI id 30 升档/还原投票均被接受但整轮仍无负载；触摸/帧/fence 规则模块（K60BoostPlan，host 40 项）已接入触摸计数（补丁 0622）与 CP 环提交窗口，触摸 1 s 保持与帧 60 % CPU 下限都由采样线程消费；image ab（2026-11-19 07:18）触摸已把 d0 写到 state=15-&gt;94、样本 hw=1804800kHz、窗口末 restore domains=3 votes=27，证明写回链路成立；第二触暴露 32 票预算整轮累计、boost 只作用共享簇，43af2a5c 改为每窗口重置并让 boost 覆盖每个域（host 154 项），image ac 于 07:34/07:43 两次上机但无人触摸（276/273 条 tb=0）；mode 7 的受限期只降写回已于 03:26 以 image r 上机（armed win=854、d0 state=81-&gt;69、10 s 后 restore domains=1 votes=1；commit 545315da/9242990d、archive 134,064 B），mode 8（commit ea8e4e20）于 03:58 以 image s 把升档也写进 d0：apply d0 level=13 \(1804800kHz\) readback=ok state=81-&gt;94，与降档交替 11 票后 restore domains=2 votes=11，恢复后硬件回到 1.5552 GHz；但 d1 的 apply level=16 \(2496000kHz\) readback=ok 之后 state=130-&gt;130、采样 hw 仍 2.496 GHz，EPSS 不接受大核簇持续投票，d1/d2 的写回无效。
- 平台睡眠只有调研文档与纯逻辑掩码模块（K60SleepPlan.c，host 73 项，未上机）docs/research/power/02-PLATFORM-SLEEP.md：XNU 侧没有 ArmCpuSleep（PSCI CPU\_OFF/GIC 掩码/启动核等待），板级没有 TLMM/PMIC PON 读取与睡眠 hook，K60 也没有开盖传感器；真正实现需要改内核挂起路径，属于独立工作流，未上机。

### Next action {#power-next_action}

- 验证电池刷新周期与 iOS 电池 UI 的持续显示；执行 sleep/resume 测试；继续音频路由；补充 QMP/TCS4 时序与失败回滚分析；image f 已于 2026-11-18 11:07 构建、11:13 上机，C1/C2 PASS，C3 对同会话 3 行低电流 Android 基线 PASS（\|ΔV\|=46mV、\|ΔSOC\|=1.00pp、\|ΔT\|=1.00C），8 行全窗口仍电压/电流超差（见 docs §7.9）；image e 三次上机（09:38、10:04、10:31）保留为前一版记录；后续补更稳定同电流 Android 基线及插拔/放电/超时/服务重启真机验证；2026-11-18 11:47 image f 匹配电流采集完成，11:56 按 Android negative=charging 归一化后 C3 仅电压超差（\|ΔV\|=119mV/±60mV、\|ΔI\|=29mA/±150mA）；12:19 设备在 Android（serial 6033dbec）完成状态/电流复核；12:15 k60-audio-adsp audio-probe-af watcher 于 12:26:46 引导（boot.json bootAccepted=false、console 0 B），12:28 state=none，占机期间勿抢；C3 全窗口受 XNU 只能发布 USB 输入电流的限制，后续以低电流窗口和真实插拔/放电/超时/服务重启证据为主；12:55 Android 同会话 OCV 采集（E:/iOS Port/Work/evidence/power-conformance/android-ocv-20261118-125548）后，12:57 第三次 image f 上机（E:/iOS Port/Work/evidence/power-conformance/imagef-ocv-20261118-125701，console.log 257,482 B，C1 :400/:474，C2 14 次命中）低电流 3 对 C3 PASS，全 10 行窗口仍因符号相反 FAIL；13:04 设备回到 none，无 watcher。13:30 fetch UniXNU-sheng origin/main 6c42e10，ChargeAuth/CpuFreqProbe/ShengSleep/GpuPowerProbe/音频均有实现可作移植参考（docs §7.11），K60 尚未接入；merge 由 lead 后续负责。
- 设备空窗可用时，以 boot args k60\_cpufreq=1 启动带本 archive 的镜像，抓 "K60CpuFreq:" 行确认三个 domain 与 L3 的 enable/state/rows/top；在读表成功之前不得开启任何投票或 governor。image i（2026-11-18 17:30 早读）与 image j（17:55 电池 begin 后 5 s 延后读）均以 k60\_cpufreq=1 完成 mode 1 只读；image j d1 enable=1 state=0.6336GHz vote=16、d2 enable=1 state=0.7872GHz vote=19，d0/L3 同早读，三域可读。image k（18:22）已转储 66 条有效 LUT 档位并复现延后启用状态。参数 gate 已接受 k60\_cpufreq（91e64b4e），但探针构建仍须临时去掉 applog=1；启用守卫、写后回读与恢复原投票已在 commit 42ca4421/70dd3794 离线补齐（host 143 项）。mode 5 的 16 ms 只读采样已于 2026-11-18 23:19 在 image l 上机（274 条样本、d0 可降到 300 MHz）；mode 6 已于 2026-11-19 02:47 以 image n 完成首次写入上机（d0 state=81-&gt;15-&gt;81、readback=ok restored=1），mode 7 已于 03:26 以 image r 验证受限期写回（armed win=854、state=81-&gt;69、10 s 后恢复），下一步记录温度/throttle 缺口并接升压顺序；升档须先接电压/互连/温控顺序，不与 mode 3/governor 合测。下一次上机前先查 list-boot-watchers/设备状态并确认独占空窗，不抢 fastboot；电池插拔继续暂缓。mode 8 已于 2026-11-19 03:58 以 image s 完成 d0 双向写回（11 票、restore domains=2、恢复 1.5552 GHz）；d1 写回回读成功但硬件不变，下一步先决定是否清 DCVS 控制位接管大核簇或记录为固件独占，再记录温度/throttle 缺口。触摸写回已于 2026-11-19 07:18 以 image ab 上机成立（win=6937 touch window、d0 state=15-&gt;94、hw=1804800kHz、restore votes=27）；同轮第二触耗尽整轮 32 票预算，43af2a5c 改为每窗口重置并让 boost 覆盖每个域；image ac 于 07:34/07:43 两次上机但无人触摸（276/273 条 tb=0），轻触摸与第二触预算仍未验证。mode 9 在 image u/image t 两次 0 字节卡死后由 3a0a5511 禁用，d1/d2 归属改由其它路径回答。GPU 预唤醒（34ab1da1）需在有 GPU 提交的镜像上验证 \`DCVS prewake\` 与 50 ms 内 hw 升到两倍/578 MHz。

### Evidence {#power-evidence}

- `device`: [console.log 225977 B / 3399 lines: owner stage 1-5 rc=0; K60Handoff published authenticated PAS1 epoch=1 bytes=104 flags=15; K60Battery physical source published sample=4 SOC=100.00% charge=4487/4487mAh design=5500mAh cycles=749 voltage=4379mV current=397mA temp=34.30C external=1 charging=1 full=0 subscribed=1; no PMIC timeout or GLINK epoch error. Image sha256 6aa9107c30cab42bf4fd1a8555f5d622774eeb242fd79606ca2bec36226061f1.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/audio/ADSP-ROUTE-A.md)
  Command: <code>pwsh -Command '&amp; scripts/boot-and-capture.ps1 -Image E:/iOS Port/Work/artifacts/adsp-board-20261116/route-a/boot.img -OutDir E:/iOS Port/Work/evidence/route-a/usblog-boot-20261117-0726-final -Seconds 240'</code>. Revision: `f80c2e634643f402f598a804e843fa9b60a5e765`.
- `source`: [2026-11-17 Route A implementation, host tests and final device boot; see the device evidence above and ADSP-ROUTE-A.md.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/audio/ADSP-ROUTE-A.md)
- `source`: [Historical 2026-11-15 five-stage API,77 host paths and initially uninstalled backend checkpoint; board install is now wired, with resources refusal restored15:03. Superseded by the 2026-11-17 device evidence above.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/battery/PAS1-PROVIDER-CONTRACT.md)
- `source`: [Root verified final host suite exit0: owner77 \(17/11/12/15/22\), five reader variants with31 scenarios each, all five blob assertions with negative mutations, publisher49/builder10/MDT16/notify21/battery27/dispatch14/5sections/3mirrors. All26 inputs exactcopy/borrow and generated binary equals independent builder. Host log E:/iOS Port/Work/artifacts/adsp-carrier-20261115/final/host-tests.log, SHA256 51bf1696ec950e112b29f92972e7e9f596c2a91180080e1c9ba79417921e22c1. Reader/stages/Boot arm64 SDK syntax SHA256 6d3b5f1cc1bfbfdca7ba3cb9172317bed19469f26b12defbfeba2afb4817055e; runtime C++ syntax also passes. Ten scoped checks pass \(docs193/table/owner/secrets/battery/patch parse/diff/staged-diff/build-call fragment/checker negatives\). Candidate and unchanged-HEAD porting checks both have the same54 inherited errors, introduced0; not waived. Lead confirms generator/checker output23506184 bytes,26 records,raw23505092 bytes,SHA256 663369461a9def3105884b34a574c119aaa2b95111c185a6f12de34158bcd319. This is not carrier installation, kernel-link or hardware verification.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/battery/CARRIER-BLOB-PLAN.md)
- `source`: [Historical adapter callback/source/log matrix and install checkpoint \(superseded board-availability claim\). Host exit0 SHA256891636f504b0d5cf3f2d42f43369e90cc4c55d209fc60b38aa534e8ff897dbe7; arm64 platform/native/runtime/reader/stages SDK syntax SHA2564b4193b1fb0ed2c72647afad7733970ccab8f530b91dbd29709a83dff0ec12f8. Host services were fake; this is a historical checkpoint. Current focused tests are owner-claim18, owner-prepare12 and board9; the real board reaches Route A resources rc=0 on hardware, as recorded in the device evidence above. Supported-pre0619 isolated fixture fixed already-applied-input autoreversal without changing canonical checks or global tree.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/battery/PAS1-PROVIDER-INSTALL.md)
- `source`: [2026-11-16 offline audit: pinned Xiaomi K60 RSC and Linux ARC/cmd-db semantics;9 helper and10 fresh-process KERNEL entry cases reproduced current defects without changing canonical C/H. helper results SHA2561e1bca11ae9a340de7ff1ac4c9e5222b4271189cbbe4caace7a153498bf2de89; entry run SHA256734aec89d5765c612f608a3d035bc95ba276e52fb342faa80f63733bd21f10b1. Exit0 means counterexamples reproduced, not compliance. No MMIO, kernel/image build, boot, production change or verification upgrade.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/audio/ADSP-RAIL-SAMPLER-AUDIT.md)
- `device`: [Image k ran in read-only mode 1: 66 valid LUT rows \(14/17/20/15\); the late snapshot found all three CPU domains enabled. Capture completed \(133807 bytes, SHA-256 15143b46f4ce069767ef752f5c4e2bdfb256aed8e311de8876a61c2e5d9bd5ce\). No vote writes or governor verification.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/power/01-EPSS-PROBE.md)
  Command: <code>powershell.exe -File scripts/boot-and-capture.ps1 -Image E:/iOS Port/Work/artifacts/power-conformance-20261118k/boot.img -OutDir E:/iOS Port/Work/evidence/power-conformance/epss-lut-20261118-1822 -Seconds 300 -ReopenSeconds 120 -WaitFastboot 90 -Fastboot D:/Android/platform-tools/fastboot.exe -Serial 6033dbec</code>. Revision: `eba8de2a347a4c895b3b11172e5fe19675cd675d`.

## Image assembly {#packaging}

`host-verified`

### Hardware and dependencies {#packaging-inputs}

- Identify the image assembly hardware, resources and existing component interfaces for this board.

### Configuration {#packaging-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for image assembly.

### Procedure {#packaging-procedure}

- Follow the image assembly stage in the porting guide and record the actual commands.

### Development findings {#packaging-findings}

- The three local trees use different userland models: ours keeps an OS+SystemOS read-only APFS union from the unixnu partition; ios-sweet-k60 rewrites a writable HFSX image at build time; UniXNU-pong prepares at run time inside its own static init that becomes PID 1 and then execs launchd. Selected approach: diagnose first and do not replace PID 1, because the launchd chain is already verified and the pong adapter targets Darwin 24 ABI. Our kernel already carries exec\_inject and bindfs, so the pong model remains available if the blocker turns out to need run-time preparation. See docs/USERLAND-ROUTES-2026-11-02.md.
- The kernel links and prelinks on macOS CI. Format 1 run 40631225483 produced 54349824 bytes; format 2 run 40650877574 produced 54419456 bytes at the same slide -0xb9c000 and the same lowest component extent 0xfffffff004426600.
- The 69632-byte difference is a real fix, not noise: the format-1 glob applied zzzzzz-pong-init-scratch-allocation.patch through fuzz and the panic string it adds is absent from that kernel, while the strict format-2 series applies it at its intended place and the string is present. The checked scratch allocation had never reached a qualified kernel before.
- mzyxsl daed6b5 fixes the local prelink helper to merge the OS-profile prelink table and board overrides. A real prelink of the 0238 native kernel succeeded with 32 roots and automatic slide -0xb9c000, 53788672 bytes, SHA-256 bb33682837f1807ef28d385cf09acf94f2749f49b3f7337d22348dcbf6c4b9df. Use --profile/--kit for non-sibling checkouts.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- cand7 reaches the desktop after restoring notifyd/lsd PublishesEvents. Touch skips for incompatible Pong DT and Adreno is disabled in the kernel configuration; neither subsystem is device-verified.

### Next action {#packaging-next_action}

- Preserve cand7 as the known-working desktop baseline; verify K60 touch and Adreno changes independently using RAM-only fastboot boot candidates.

### Evidence {#packaging-evidence}

- `host`: [Build kernel succeeded on macOS from this revision: prelink slide -0xb9c000, 54419456 bytes, lowest component extent 0xfffffff004426600](https://github.com/Emilelu/UniXNU/actions/runs/40650877574)
  Command: <code>./unixnu build kernel -D ../UniXNU-mondrian</code>. Revision: `6a10bf5e42ecfad7eed2789cc091287d31009623`.
- `host`: [Route a-18 chain reproduces end to end: kernel 20,872,544 B \(15966fcd\) -&gt; prelink 54,808,576 B -&gt; payload 201,326,592 B -&gt; boot-darwin24-bc6.img. The verifier confirms the kernel slot is the 112-byte shim plus the rebuilt FD, the ramdisk slot is byte-identical to payload.img, and the in-volume kernel.macho matches the built kernel.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/scripts/verify-boot-img-payload.py)
  Command: <code>python3 scripts/k60-prelink-darwin24.py &amp;&amp; python3 scripts/verify-boot-img-payload.py --img /mnt/d/Android/k60-ios/boot-darwin24-bc6.img --payload /tmp/k60build/out/mondrian/ipados-18.7.10-22H374/mondrian/payload/payload.img --kernel /tmp/k60build/out/mondrian/ipados-18.7.10-22H374/mondrian/kernel/kernel.macho</code>. Revision: `e636e445b621bed4fac0069f3604b87061350a8d`.
- `host`: [Real iOS SDK build succeeds; 0340 array is regenerated with the current deferred-preferences source. Library 95856 bytes, SHA-256 b3289bcb5768a5c6f9d4b3ee0e35abaafb3b8a00f00f5167049109ee71c5aa2b; all 24 4096-byte signature-page hashes verify. Rebuilt/prepared kernel SHA-256 67d0f5bbdfb7422be72b89e1d0bf76057d9f1ac94944772df3f75d078f83f4c7 contains the new blob exactly once and no old blob. cand6 FAT preserves firmware, ADT and arguments; image SHA-256 a7070e6af739565d4829c3de62f7a1687626bd88c9eb2d7f8eb0812593c37871. cand6 device run is recorded separately; no UI readiness is implied.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/userland/build.py)
  Command: <code>python3 userland/build.py ui --sdk /root/k60/work/iPhoneOS16.5.sdk --out /root/k60/work/ui-v3</code>. Revision: `c6e555c1895e6096c32ab396485ee7d61221a86c`.
- `device`: [console-20261111-194438.log \(64717 bytes\): K60UILIB deploy bytes=95856 resid=0 error=0 and all ten SpringBoard hooks install. Main snapshots at 60/120 seconds have turns=0 and identical Firehose/logd registration frames, symbolicated using the matching cache-symbol UUID. notifyd SIGTRAP maps to BUG IN LIBNOTIFY: Event publisher error; the selected cache drops PublishesEvents present in the original descriptor. UI not established.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/userland/build.py)
  Command: <code>fastboot -s be74ba07 boot E:/k60-ios/boot-cand6-20261111.img</code>. Revision: `c6e555c1895e6096c32ab396485ee7d61221a86c`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- Identify the diagnostics hardware, resources and existing component interfaces for this board.

### Configuration {#diagnostics-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for diagnostics.

### Procedure {#diagnostics-procedure}

- Follow the diagnostics stage in the porting guide and record the actual commands.

### Development findings {#diagnostics-findings}

- Collect the first diagnostics observation, its cause when established, and the resulting implementation decision.
- Imported the source-only offline path/evidence checker from mzyxsl 76552b88441757defce4080a241c2f0ea7464538, preserving current milestone statuses instead of copying its outdated runtime records. scripts/audit-forks.py enumerates public forks and all branches, pins comparison SHAs, and reports candidates without executing or merging fork code. KX SIGKILL records alone do not prove a sender or pressure; 0238 adds committed reason scalars and bounded fallback logging. See docs/FORK-REVIEW.md and docs/BOOT-STALL-2026-10-31.md.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- The current USB gadget is XNU CDC-ACM VID1209/PID0001, not Apple usbmux. Only documented help/reboot commands are exposed; no remote debugserver or LLDB single-stepping connection has been established.

### Next action {#diagnostics-next_action}

- cand18 verifies the selected kern.pong\_diagnostic endpoint: actual K60UI SpringBoard/backboardd messages reached COM8, including locked state, HomeButtonType2, wallpaper preservation and Mach main-thread snapshots. Continue through this bounded text endpoint; a full remote debugger still needs a target debugserver and transport.

### Evidence {#diagnostics-evidence}

- `device`: [Breadcrumbs turned a silent reset into a located fault: column 1 showed six squares, column 2 zero, column 3 one, which put the death inside ml\_parse\_cpu\_topology\(\). The first carrier \(u64 slots at 0xA73FF000\) was useless because a hung board never returns DRAM, so the markers moved into the framebuffer; 0245 then produced a readable panic on hardware.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/patches/xnu-ipados18/0244-k60-breadcrumbs.patch)
  Command: <code>scripts/k60-device.sh boot /mnt/d/Android/k60-ios/boot-darwin24-bc4.img; count the breadcrumb squares</code>. Revision: `e636e445b621bed4fac0069f3604b87061350a8d`.
- `device`: [The upstream entry probe installs on this kernel: stage 1 blue bar, stage 2 magenta bar, stage 3 resets the board through PSCI six seconds after the MMU comes on. The board walked back to fastboot and then to Android by itself, so a hung kernel no longer needs a manual power cycle. The probe's panic screen stays off because it installs code in the padding after panic\(\), at an address fixed for the reference kernel.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/reference/ROUTE-A-18-UPSTREAM.md)
  Command: <code>scripts/k60-device.sh boot /mnt/d/Android/k60-ios/boot-darwin24-bc7.img</code>. Revision: `350d1c57c86d2fc562c7fa7529271fdae3af95bc`.

## cellular {#cellular}

`planned`

### Hardware and dependencies {#cellular-inputs}

- K60 carries a Snapdragon X65-class modem inside the SM8475 package; it is not an external modem on this board.
- Modem firmware, EFS/NV data and the SIM identity live on the Android side of the dual-system unit.
- No QRTR/QMI endpoint, IPA path or SIM slot has been exercised under XNU.

### Configuration {#cellular-configuration}

- board.toml declares the SM8475 SoC but no cellular component.
- dts/mondrian.dts does not describe the modem memory regions, QRTR transport or IPA queues.

### Procedure {#cellular-procedure}

- Inventory the modem firmware partition and the QRTR/QMI services from an Android boot.
- Record the IPA/QMAP configuration and the SIM identity source.
- Only then decide whether the baseband path is in scope for this port.

### Development findings {#cellular-findings}

- The port currently has no baseband support at all; Android modem stack is untouched.
- Recording it as planned rather than not-applicable keeps the gap visible.

### Completion criteria {#cellular-completion}

- A device boot shows the modem enumerated over QRTR with a readable firmware revision.

### Current limits {#cellular-limits}

- Nothing has been measured on this board beyond the Android-side inventory.

### Next action {#cellular-next_action}

- Read the Android modem partitions before writing any cellular code.

### Evidence {#cellular-evidence}

Collect evidence using the next action.

## camera {#camera}

`planned`

### Hardware and dependencies {#camera-inputs}

- Identify the camera hardware \(sensor ids, CSIPHY/CSID lanes, CCI/I2C addresses, regulator and clock rails\) for this board from the live FDT and the vendor HAL, not from a sibling board.
- Record which iOS consumer must be satisfied: there is no Apple camera driver for these sensors, so step 3 is the decompilation of the iOS-side consumer \(AppleCameraInterface / AVFoundation expectations\) rather than of a vendor driver.

### Configuration {#camera-configuration}

- Record the board.toml fields, DTS properties \(cci, csiphy, csid, isp\), regulator handles and defconfig values used for camera.

### Procedure {#camera-procedure}

- Follow the eight steps in order; this area has no step recorded as done, so nothing may be built or flashed against it.

### Development findings {#camera-findings}

- Not started. No source pin, no register read and no device observation exist for camera on this board.
- The Qualcomm capture stack on this SoC is CAMSS \(CCI + CSIPHY + CSID + ISP\), and the firmware side \(CAMERA/CVP DSP images\) is separate from ADSP; whether the ISP firmware must be loaded before any sensor can stream is an open question recorded for step 1.
- Prerequisite worth knowing before promising anything: our io\_submap budget \(P-219\) is shared by every ml\_io\_map caller, so a camera window request must be budgeted against the other 37 mapped windows rather than assumed free.

### Completion criteria {#camera-completion}

- A sensor is enumerated, a frame is captured and delivered to the iOS-side consumer, and the delivered bytes are shown to come from the sensor rather than from a synthetic buffer.

### Current limits {#camera-limits}

- Planning entry only. Nothing here is evidence of camera function, and a green gate on this entry means only that the area is registered.

### Next action {#camera-next_action}

- Do step 1 \(same-model identification\) first: read the live FDT at 0x..cci/..csiphy and the vendor HAL sensor list to name the actual sensors and their rails, then write the step-3 decompile target before any driver code.

### Evidence {#camera-evidence}

- `source`: [Registered 2026-11-16 at the user's request so that camera is tracked in the porting TODO rather than discovered late. No technical evidence yet.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/porting.toml)

## sensors {#sensors}

`planned`

### Hardware and dependencies {#sensors-inputs}

- Identify how this board reports motion: either a standalone accelerometer/gyroscope on I2C/SPI, or the Snapdragon Sensor Core \(SSC/SLPI\) which is a separate remote processor image. The distinction decides whether this area depends on ADSP-class bring-up or not.

### Configuration {#sensors-configuration}

- Record the board.toml fields, DTS properties \(i2c node, interrupts, regulators\) and defconfig values used for sensors.

### Procedure {#sensors-procedure}

- Follow the eight steps in order; this area has no step recorded as done, so nothing may be built or flashed against it.

### Development findings {#sensors-findings}

- Not started. No source pin, no register read and no device observation exist for sensors on this board.
- Open question that must be answered in step 1: if motion is reported through SSC/SLPI, then sensors, battery, charger and audio all wait on the same class of remote-processor ownership work \(see the ADSP lines\), and sensors should be planned after that decision rather than in parallel with it.
- The iOS-side consumer rotates the UI through the accelerometer; 'rotation works' is only provable by a user-visible orientation change, not by an I2C ack.

### Completion criteria {#sensors-completion}

- A motion sensor reports a physically induced change \(device rotated by hand\) and the iOS-side consumer acts on it in a way the user can see.

### Current limits {#sensors-limits}

- Planning entry only. Nothing here is evidence of sensor function, and a green gate on this entry means only that the area is registered.

### Next action {#sensors-next_action}

- Do step 1: determine from the live FDT and the vendor HAL whether motion comes from a standalone part or from SSC/SLPI, and record the answer here before writing code.

### Evidence {#sensors-evidence}

- `source`: [Registered 2026-11-16 at the user's request so that motion sensors \(gravity/rotation\) are tracked in the porting TODO. No technical evidence yet.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/porting.toml)

## thermal {#thermal}

`device-verified`

### Hardware and dependencies {#thermal-inputs}

- The SoC exposes two AP tsens-v2 controllers at 0xc263000 and 0xc265000 with 16 sensors each; the count comes from \#qcom,sensors \(mondrian.dts:16441, :16451\) and is capped at 16 by the binding \(qcom-tsens.yaml:209-214\).
- A second sensor source is the remote QMI path: 25 of the 58 thermal zones read phandle 0x5c \(mondrian.dts:16774-16788\), which needs QRTR/GLINK that this port does not have.
- The board DTB describes no clocks and no nvmem calibration cells, so the controller must already be enabled and calibrated by XBL before XNU runs.

### Configuration {#thermal-configuration}

- board.toml declares no thermal component; the board DTB is the only configuration surface for tsens today.
- mondrian.dts:16438-16456 describes both controllers \(TM window 0x1ff, SROT window 0x1ff, uplow/critical interrupts, phandles 0x5d/0x6b\); mondrian.dts:6643-8422 describes the 58 thermal zones and their cooling maps.

### Procedure {#thermal-procedure}

- Re-derive every register offset from the mainline driver instead of copying it: tsens-v2.c:12-27 lists TM\_Sn\_STATUS at 0xa0 + 4n and the SROT block at 0x0/0x4, and docs/research/thermal/02-OFFICIAL-DOCS.md §2 tabulates the result.
- Generate the 32-entry sensor table from the board DTB with a patched dt-thermal.py rather than transcribing it by hand \(docs/research/thermal/03-REVERSE.md §3\).
- Keep the read path read-only: poll TM\_Sn\_STATUS, decode LAST\_TEMP\[11:0\] with bit 11 sign extension, require VALID\[21\], clamp to -40..160 C, and log samples with the zone name and index.

### Development findings {#thermal-findings}

- Both controllers expose 16 sensors each, not the 8 the original brief assumed: 2x16 = 32 AP sensors plus 25 remote QMI zones and one config-only zone \(docs/research/thermal/01-SAME-HARDWARE.md §5\).
- The board DTB carries no calibration data: grepping the decompiled DTS for calib/qfprom/efuse returns nothing, and the upstream calibrationless path \(tsens.c:131-152\) still works because tsens-v2 status words already hold deci-Celsius \(tsens-v2.c:31-39, tsens.c:346-347\).
- Only 32 of the 58 zones are reachable from the OS; every AP-side trip is passive \(the only active trips are modem-side mdmss ones\), so a driver must do its own polling because polling-delay is 0 for most zones \(docs/research/thermal/01-SAME-HARDWARE.md §6\).
- The DT zone count and the runtime zone count are different quantities: the board DTB describes 58 thermal zones, while the running Android system registers 84 \(32 AP tsens + 25 QMI + 6 PMIC + 8 BCL + 9 Xiaomi virtual + socd + 3 battery\), so only the 32 AP sensors can be cross-checked between the two \(docs/research/thermal/04-ANDROID-EVIDENCE.md §1\).
- The live zone list confirms 2x16 = 32 AP sensors and matches the DT thermal-sensor-cells indices one by one \(zones 24..55\), which is an independent second source for the sensor table used by drivers/PongThermal/K60Tsens.c \(docs/research/thermal/04-ANDROID-EVIDENCE.md §2\).
- The vendor tsens driver is a loadable module recovered from the vendor\_boot ramdisk \(qcom\_tsens.ko, 77928 B, not stripped\); its .rodata tsens\_v2\_regfields table independently repeats TM\_Sn\_STATUS = 0xa0 + 4n with width 12, and its get\_temp\_tsens\_valid takes the adc=0 branch that multiplies the sign-extended status word by 100 \(docs/research/thermal/04-ANDROID-EVIDENCE.md §5\).

### Completion criteria {#thermal-completion}

- A device boot prints 32 timestamped samples, every sensor reports VALID with a value inside -40..160 C, and two consecutive samples of the same sensor differ by less than 20 C.

### Current limits {#thermal-limits}

- drivers/PongThermal is built and verified offline only: scripts/build-thermal-driver.sh cross-compiles both sources into Mach-O arm64 objects \(build/thermal/K60Tsens.o, sha256 6facc0fc, 10 required symbols, \_\_const 512 B = 32 entries; build/thermal/K60ThermalLevel.o, 6 required symbols, \_\_const 248 B\), both with 0 undefined symbols, but neither has ever been linked into an XNU kernel or run on a device. The kernel side now exists too: drivers/PongThermal/K60ThermalService.cpp implements K60ThermalSensor \(two instances, read-only TM+SROT mappings, 1 s polling\), AppleSMCSensorDispatcher \(the nub thermalmonitord looks up by class name\) and its user client with selectors 0..3, and scripts/build-thermal-kext.sh compiles the three sources against a built XNU tree into build/thermal-kext/libK60ThermalKext.a \(sha256 8fa4bf72, 160 defined symbols, 10 required, 219 kernel imports all present in all-kpi.exp\). Integration is in the tree as of 2026-11-14 and has been built into a kernel once: with CONFIG\_XNU\_PONG\_THERMAL=y the resulting kernel.macho \(sha256 cb35295c1ea81fbe4935309e45e2548b0aa8b6ca6e4e12367292c87d4192d0e3, 54,190,080 B\) contains eight 'K60Thermal: ' strings and the \_k60\_thermal\_start/\_k60tsens\_read\_controller/\_k60tl\_step symbols, while the same tree with =n produces 1ebb6052… with none of them; the link line sits behind XNU\_PONG\_THERMAL=1 in scripts/build-xnu-4k-baseline.sh:1137-1154 \(inside the live PLATFORM\_ARCHIVES branch, after a first attempt landed in a dead XNU\_SOURCE\_CORECRYPTO14 branch\), the switch travels through configs/mondrian\_defconfig:63 and scripts/build-pong-platform-macos.py:41, the hook sits behind the same switch in drivers/ArmDTPlatform/ArmDTPlatform.cpp:27-31 and :232-233, and scripts/make-pong-adt.py:217-234 adds the two ADT nodes \(absolute pong,tsens-tm-base/pong,tsens-srot-base properties instead of reg, because the arm-io ranges window does not cover 0xc263000\). Threshold programming, interrupts, the 25 QMI zones and every cooling-device action remain out of scope until the read path is device-verified. A second, switch-free route is now in the tree too: patches/xnu/0617-k60-thermal-tsens.patch \(469 lines\) adds bsd/dev/pong\_thermal.c \(232 lines\) and bsd/sys/pong\_thermal.h \(198 lines\), registers the file in bsd/conf/files, starts a 1 s polling thread from bsd\_init.c after pong\_buttons\_init\(\), and is the last line of patches/xnu/series; it applies cleanly \(git apply --check\) on a tree that already carries the other 229 patches, and its host-side arithmetic is covered by 264 assertions, and a kernel containing it has now been built with this line's own trees: build-strict.sh thermal-20261114c \(K60\_DEVICE\_INPUT=/opt/k60/trees/thermal-device, K60\_OUT=/opt/k60/trees/thermal-out\) passed the eight-step gate, applied 230/230 patches, built kernel.macho \(54,173,696 B, sha256 ed0bfe2327ea55244eb95b3313264404dd43fb1d4b0caa68846dc729853331d1\) with ten 'PongThermal: ' log strings and five \_pong\_thermal\_\* symbols, then built the payload and boot.img \(sha256 09a38cb7\); four environment gaps had to be closed first \(a conf/files anchor that only exists in the format-1 hook path, a missing feeds.toml, a stale .config and a missing .cache/firmware tree\), all recorded in docs/research/thermal/08-KERNEL-DRIVER.md §6. The pressure-level publisher is now in the tree as well: bsd/dev/pong\_thermal\_pm.cpp \(the first .cpp the bsd component has ever built\) hands the level to IOPMrootDomain::systemPowerEventOccurred under kIOPMThermalLevelWarningKey, reusing the host-tested k60tl\_step arithmetic; it installs no actuator. The patch is seven sections and scripts/check-thermal-kernel-patch.py checks eleven properties, including that the publisher never becomes an actuator. What that layer still cannot claim is hardware: a non-Apple kext-side caller of systemPowerEventOccurred has never run on this board, and userland/mkjobs.py:217 still denies thermalmonitord, so no userspace consumer exists yet \(docs/research/thermal/08-KERNEL-DRIVER.md §7.4\). Trip programming stays out of scope by design, not by omission: docs/research/thermal/TRIP-DESIGN.md shows the 154 trips of the 58 zones exist only in the board DTS \(mondrian.dts:6643-8422\), the 46 cooling-maps resolve to 16 cooling devices but 20 of those entries are QMI-remote, 9 need GPU/DDR frequency frameworks and the remaining 8 are core halts that would need a new pause/resume state machine on top of a one-way ArmCpu::haltCPU \(ArmCpu.cpp:489-495\), so this port cannot execute a single cooling-map today; the only exported thermal entry, IOPMrootDomain::systemPowerEventOccurred \(all-kpi.exp:908-909\), flips thermalWarningState and changes sleep policy rather than frequency \(IOPMrootDomain.cpp:8133\), and thermalmonitord is still in the launcher DENY list \(userland/mkjobs.py:217\), so an actuator would have no consumer. The zone-ladder layer added on 2026-11-15 is offline only as well: drivers/PongThermal/K60ThermalZones.&\#123;h,c&\#125; turn the 101 passive trips of the 32 tsens zones \(83 distinct tiers after the 18 duplicate 125 C entries\) into a board-local 0..3 level, and pong\_thermal\_pm.cpp publishes that level as-is instead of mapping it onto kIOPMThermalLevelNormal/Danger/Warning/Trap \(docs/research/thermal/LEVEL-MAP.md section 4 gives the three reasons\); nothing has yet shown the level rising with load, the first device run read 40-43 C against a 90 C lowest passive tier, and pong\_thermal\_bias is a validation-only offset rather than calibration. The ladder has been built into a kernel on 2026-11-15 01:30 \(build-strict thermal-20261115a, kernel.macho sha256 153450de9196b99c395f38abc98f990ec0bb389a11196d02b37b8fd813a9a10a, 54,173,696 B, fifteen 'PongThermal: ' strings including the three level-line branches and the bias line, with \_k60tz\_table/\_k60tz\_step/\_k60tz\_closest and \_pong\_thermal\_pm\_publish in the symbol strings\) but has not run on a device yet. The boot verdict is now machine readable as well: docs/research/thermal/CRITERIA.toml holds 34 criteria, each a log regex plus its expectation plus why a failure would matter, and scripts/check-thermal-log.py reads them against a console.log with four checker kinds \(count/each/coverage/pair\). It infers the profile from the bias line, exits non-zero only when a required criterion fails, accepts 31 or 32 sensor lines because the console sink can drop one whole line under concurrency, requires exactly one published line because the publisher dedupes on the level rather than sampling, and carries a --self-test that proves each criterion can fail. When the level-ladder criteria fail and the log has no level line at all, the reader reads boot.json beside the log and prints the image tag it came from, so a pre-ladder kernel is not read as a defect. The 85000 bias image \(thermal-20261115b\) was rebuilt after rebasing onto main 344e47d, because --kernel-arg writes the argument into the payload's unixnu.toml \(payload.py:130-133\) and the firmware only reads that file \(P-159\); the image header cmdline is not used, so each bias step needs its own build rather than three boots of one image. The kernel grew from 54 MB to 105 MB in that rebuild, which is the defconfig's CONFIG\_XNU\_GPU\_ADDON=y \(a 51,278,451 B Metal plugin incbin\) and CONFIG\_XNU\_K60\_PHYSICAL\_BATTERY=y, not a thermal change; a 105,476,096 B kernel already booted in the 4.5 GiB window \(gpu-20261114t, usblog-20261114-235957, K60RV mem=4608, K60METAL deploy files=6/6 error=0\), so the size is not a new risk. The 85000 image has not booted yet.
- The publisher is the first .cpp in bsd/conf/files and the first non-Apple caller of IOPMrootDomain::systemPowerEventOccurred in this tree, so two things remain unproven: whether a non-Apple kext-side caller is harmless, and when IOService::getPMRootDomain\(\) becomes non-NULL on this board \(bsd\_init.c:1166-1167 runs long before IOKitBSDInit at :1325\). It installs no actuator; userland/mkjobs.py:217 still keeps thermalmonitord in DENY, so nothing consumes the level yet. The one build gap it hit, IOPMPrivate.h being excluded from the exported headers, is recorded in docs/research/thermal/08-KERNEL-DRIVER.md section 6.2. After that fix the build-strict run thermal-20261114f \(2026-11-15 00:17\) passed end to end: kernel.macho 54,173,696 B sha256 e6557350fe37af880883ef3d24b3e20d2c5eff704e0f8c5e6975ade09b22ddce, eleven 'PongThermal: ' strings including 'PongThermal: level %s \(%u\) published as %s=%u', the \_pong\_thermal\_pm\_publish symbol and the 'Thermal\_Level\_Warning' string, payload kernel d923f2b2a059a96a737a7cc70288d8ed2f440f90c739c161f4b1694b15cd4bbc and boot.img adc796b63bad27821c491ddfb8ab7da8f6496b4ffd1b0b2e366ee6a301dc5d59.
- The SROT block has never been read on this board, so TSENS\_EN \(SROT\_CTRL bit 0\) and SROT\_HW\_VER are still unverified; upstream refuses to probe when TSENS\_EN is 0 \(tsens.c:974-979\), and reading it needs kernel-mode MMIO that Android does not expose \(docs/research/thermal/04-ANDROID-EVIDENCE.md §9\).

### Next action {#thermal-next_action}

- The double build is done \(2026-11-14\): XNU\_PONG\_THERMAL=1 gave kernel.macho sha256 cb35295c… with eight 'K60Thermal: ' strings and the \_k60\_thermal\_start symbol, and the =n control gave 1ebb6052… with none; scripts/check-kernel-archives.py --out /opt/k60/trees/k60build/out-thermal reported 4 enabled archives all present. What remains is the device step only.
- Then get Lead approval for steps 7 and 8, boot the read-only driver on device 6033dbec through scripts/flash.sh only, and confirm SROT\_CTRL bit 0, SROT\_HW\_VER and VALID on all 32 sensors before any threshold or interrupt work. One variable at a time \(P-178\): do not enable the ADT nodes, the Info.plist personalities and XNU\_PONG\_THERMAL in the same boot.
- The ADT nodes are already written but unverified on hardware; after the first successful boot, check ioreg -l \| grep thermal-sensor for both nodes and for 'ArmDTPlatform: published DT nub thermal-sensor@c263000'.

### Evidence {#thermal-evidence}

- `source`: [The pressure-level publisher: 116 lines, C++, no actuator. Hands the board-local 0..3 level to IOPMrootDomain::systemPowerEventOccurred under kIOPMThermalLevelWarningKey as a raw value \(value = \(uint32\_t\)level at :100\) and returns immediately until IOService::getPMRootDomain\(\) is non-NULL.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/drivers/PongThermal/pong_thermal_pm.cpp)
- `source`: [The zone ladder: a 32-row table that carries each tsens zone's passive tiers with their hysteresis \(13 zones with two tiers, 19 with three\), k60tz\_step folding 32 zones into the highest level, and k60tz\_closest naming the hottest zone and its margin to the next tier. Header K60ThermalZones.h declares the 32-zone, 3-tier shape; neither file writes a register.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/drivers/PongThermal/K60ThermalZones.c)
- `source`: [How the 154 trips of the 58 DTS zones become a read-only level: 101 passive trips belong to the 32 tsens zones \(83 distinct tiers after 18 duplicate 125 C entries\), the other 45 are 41 QMI trips plus four non-temperature entries \(mx-pe 1/2/3 and isense\_trim 2\), the 0..3 definition with hysteresis and no-reading rules, why the publisher sends 0..3 instead of Apple's 0/5/100/110, the expected log lines, and a pong\_thermal\_bias table that lifts a 45 C board into levels 1..3 for validation.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/thermal/LEVEL-MAP.md)
- `source`: [The 34 machine-readable boot criteria: 22 that must hold on every boot \(two controller lines with enabled=1, the polling line, 31 to 32 sensor lines, the 32 zone labels, a domain line, the level line format, level name versus number, the published line, published value versus level, each publication following a level line of the same level, and seven strings that must not appear\), four for a cold boot \(no bias line, level 0/3 throughout, a published value of 0, no 1/2/3\) and four per bias step \(+50000 expects 1/3, +75000 2/3, +85000 3/3, each with its own bias line and published value\). Every pattern is copied from a driver printf and the why field names the file:line to look at first.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/thermal/CRITERIA.toml)
- `source`: [The reader: loads CRITERIA.toml, finds the newest usblog console.log unless --log is given, decodes it as bytes because the capture contains NULs, infers the profile from the bias line, and runs the count/each/coverage/pair checkers. Exit code 0 means every required criterion passed; advisory ones only print. --self-test fabricates a clean log for each profile and mutates it fourteen ways \(one dropped sensor line must pass, two must fail, a missing controller line, a missing level line, a no-valid-reading line, an out-of-range published value, the same level published twice, a name/value mismatch, the pre-ladder log format, and cold/bias profiles crossed\) so the verdict cannot pass by accident.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/scripts/check-thermal-log.py)
- `source`: [The in-tree route: the nine sections of patches/xnu/0617-k60-thermal-tsens.patch with their hunk headers, why its two anchors survive P-171, the driver's init and polling structure, the publisher's include window around RootDomain.h, the log lines that judge a device boot \(including the first device run of thermal-20261114f\), the fourteen checks of scripts/check-thermal-kernel-patch.py, and the five build-input gaps \(the IOPMPrivate.h export gap in section 6.2\) that blocked the first build-strict runs.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/thermal/08-KERNEL-DRIVER.md)
- `source`: [1,203-line, 50,098-byte patch in nine sections that puts the read-only tsens driver, its zone ladder and its publisher into the kernel: new files bsd/dev/pong\_thermal.c, bsd/dev/pong\_thermal\_level.c, bsd/dev/pong\_thermal\_zones.c, bsd/dev/pong\_thermal\_pm.cpp, bsd/sys/pong\_thermal.h, bsd/sys/pong\_thermal\_level.h and bsd/sys/pong\_thermal\_zones.h, four bsd/conf/files lines, and one call in bsd/kern/bsd\_init.c; applies cleanly on a tree carrying the other 229 patches and is the last entry of patches/xnu/series.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/patches/xnu/0617-k60-thermal-tsens.patch)
- `source`: [264 assertions over the shared board header: 12-bit sign extension, VALID gating, flags, controller enable bit, version split, register offsets, the 32-entry table and the five-domain fold; plus scripts/check-thermal-kernel-patch.py, which rebuilds both kernel files from the patch and compares them byte for byte with drivers/PongThermal.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/scripts/tests/test-k60-thermal-kernel.c)
- `source`: [Answers the three trip questions with file:line citations: \(a\) the 154 trips of the 58 thermal zones exist only in the board DTS \(mondrian.dts:6643-8422\) while thermal-engine.conf is an 84-byte empty file, qcom\_tsens.ko carries no threshold table and the live trip\_point\_\*\_temp values equal the DT ones; \(b\) the board has 50 cooling-device mentions, 46 cooling-maps and 16 referenced cooling devices, no fan and no PWM, and the only action this port could execute locally is halting a core; \(c\) the tree has no IOHWMControl, AppleSMC or OSThermalNotification, the only exported thermal entry is IOPMrootDomain::systemPowerEventOccurred and it changes sleep policy only \(IOPMrootDomain.cpp:8133\), so the driver reports temperatures and pressure levels and registers no actuator, with three re-explicit triggers for revisiting that decision.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/thermal/TRIP-DESIGN.md)
- `source`: [Controller bases, SROT windows, the 32-sensor index map, the 58-zone and cooling-map inventory, and the statement that the board DTB has no calibration node, each with mondrian.dts line numbers.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/thermal/01-SAME-HARDWARE.md)
- `source`: [Register offsets from tsens-v2.c:12-27, status bit fields from tsens-v2.c:94-101, the deci-Celsius conversion from tsens.c:346-347, and the binding example that matches this board at qcom-tsens.yaml:382-396.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/thermal/02-OFFICIAL-DOCS.md)
- `source`: [How UniXNU-sheng \(SM8550\) and phk110-port \(SM6375, 27/27 sensors measured on hardware\) read tsens, the three-platform comparison, the 13-item reuse list, and the two forensic gaps that keep step 3 open.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/thermal/03-REVERSE.md)
- `source`: [Live evidence from device 6033dbec: 84 runtime zones versus 58 DT zones, zones 24..55 matching the DT sensor indices, live trips equal to the DT trips, and the reverse-engineered qcom\_tsens.ko whose regfield table and adc=0 conversion path confirm 0xa0+4n and the x100 deci-Celsius decode.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/thermal/04-ANDROID-EVIDENCE.md)
- `source`: [Read-only tsens reader: 32-entry board table, TM\_Sn\_STATUS decode with 12-bit sign extension, VALID gating and -40..160 C plausibility window; writes no register, takes no interrupt and never touches SROT.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/drivers/PongThermal/K60Tsens.c)
- `source`: [Cross-builds drivers/PongThermal/K60Tsens.c to a Mach-O arm64 object and static archive with clang -target arm64-apple-ios16.6.1 and verifies it: 10 required symbols defined, 0 undefined, \_\_const 512 B \(32-entry board table\), sha256 written to build/thermal/thermal-manifest.json. It does not link into the kernel, so the kernel integration still belongs to step 8.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/scripts/build-thermal-driver.sh)
- `source`: [How the 32 sensors become macOS's OSThermalPressureLevel: the thermalmonitord contract \(polls AppleSMCSensorDispatcher once a second and copies the mTPL key into com.apple.system.thermalpressurelevel\), the five inputs and their trip points with DT line numbers, the hysteresis and unreadable-sensor rules, and the 32-row sensor-to-domain table.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/thermal/05-PRESSURE-LEVEL.md)
- `source`: [Data and arithmetic for the pressure level: four trip tables taken from this board's DT \(cpu 110/10 115/5 125/1, gpu 95/5, npu 95/5, ddr 90/5\), the per-input hysteresis rule of the thermal core, the 32-entry sensor-to-domain map and k60tl\_step\(\) which returns the highest input level. No register access, no IOKit, no allocation.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/drivers/PongThermal/K60ThermalLevel.c)
- `source`: [Host test of the pressure level: 72 assertions over the trip tables, the hysteresis boundaries \(a trip crossed at 110 C with 10 C hysteresis is still held at 100000 mC and released at 99999\), the unreadable-sensor rule, per-input state across rounds, and 13 sensor-to-domain mappings; prints TESTS OK 72.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/scripts/tests/test-k60-thermal-level.c)
- `source`: [Proves the kernel link line offline without rebuilding the kernel: ld64 ld -r on a synthetic caller leaves \_k60\_thermal\_start undefined without -force\_load \(control\) and resolves it with -force\_load libK60ThermalKext.a, with all 218 archive imports present in all-kpi.exp and 0 unresolved \(LINK OK, report build/thermal-link-check/link-check.json\). It links nothing into a real kernel, so this verifies the flag's semantics, not the product.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/scripts/build-thermal-link-check.sh)
- `source`: [The kernel link line for this line: a XNU\_PONG\_THERMAL block at :1137-1154 builds libK60ThermalKext.a with build-thermal-kext.sh --no-export-list and adds it to PLATFORM\_ARCHIVES with -Wl,-force\_load plus PLATFORM\_DEPENDENCIES, inside the live platform-archives branch \(a first attempt at :934-943 sat in the dead XNU\_SOURCE\_CORECRYPTO14 branch, which this board disables\). Default off, so the stock build is unchanged.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/scripts/build-xnu-4k-baseline.sh)
- `source`: [The boot hook: :27-31 declares extern "C" int k60\_thermal\_start\(void\) under \#if XNU\_PONG\_THERMAL and :232-233 calls it after registerService\(\) and the adreno hook, logging 'ArmDTPlatform: thermal service start failed' on failure. Compiled with the switch both off and on: no k60\_thermal reference when off, one undefined reference when on.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/drivers/ArmDTPlatform/ArmDTPlatform.cpp)
- `source`: [The two ADT nodes: :217-234 build thermal-sensor@c263000 and thermal-sensor@c265000 with compatible qcom,tsens-v2 and absolute pong,tsens-tm-base/pong,tsens-srot-base/pong,tsens-controller properties \(not reg, because the arm-io ranges window 0x17000000+0x02000000 does not cover 0xc263000\), and :266 inserts them into the arm-io child list. A real run produced 12600 B and 15 nodes, with both new nodes present and their property values verified through pong\_adt\_contract.parse\_adt.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/scripts/make-pong-adt.py)
- `source`: [The integration checklist for the three gaps and how each was closed: the link line at build-xnu-4k-baseline.sh:1137-1154 inside the live PLATFORM\_ARCHIVES branch \(plus why :934-943 was dead\), the four-link switch chain from configs/mondrian\_defconfig:63 through build-pong-platform-macos.py:41, the ArmDTPlatform hook, the ADT node and the ranges gap \(0x17000000 + 0x02000000 does not cover 0xc263000\), the cold-tree all-kpi.exp constraint that motivated build-thermal-kext.sh --no-export-list, and the four acceptance criteria including the single-variable rule.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/thermal/07-INTEGRATION.md)
- `source`: [The kernel half: the three classes \(K60ThermalSensor, AppleSMCSensorDispatcher, AppleSMCSensorDispatcherUserClient\), the four selectors with their dispatch sizes 1/60/60/88, the entitlement check, the build recipe against a built XNU tree, the 160-symbol/219-import verification, and the three integration gaps as they stood before the Lead landed them \(link line, caller, ADT node\).](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/thermal/06-KEXT-SERVICE.md)
- `source`: [Kernel side of the thermal line: two K60ThermalSensor instances map TM and SROT read-only from the DTB bases 0xc263000/0xc222000 and 0xc265000/0xc223000, poll 16 status words a second, publish K60Temp00..K60Temp31 plus K60TsensVersion/K60TsensCtrl, and fold both controllers into the five pressure domains; AppleSMCSensorDispatcher publishes itself with IOUserClientClass and its user client answers selectors 0..3 after checking com.apple.private.smcsensor.user-access. Writes no register, takes no interrupt, posts no notification.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/drivers/PongThermal/K60ThermalService.cpp)
- `source`: [The archive gate now carries \('XNU\_PONG\_THERMAL', 'build/thermal-kext/libK60ThermalKext.a', 'k60\_thermal\_start'\), so with CONFIG\_XNU\_PONG\_THERMAL=y it fails with the P-190 message if the archive was force-loaded into a branch that does not run. Run against the private out-thermal tree after the thermal build it reported '✅ kernel archives: 4 enabled archive\(s\) all present in kernel.macho'.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/scripts/check-kernel-archives.py)
- `source`: [Compiles the three thermal sources into a Darwin archive against a built XNU tree \(fakeroot isysroot, patched sources, EXPORT\_HDRS, all-kpi.exp\) and proves linkability: 160 defined symbols, 10 required ones present, 219 kernel imports all exported. Requires -fno-c++-static-destructors -fno-use-cxa-atexit because the kernel does not export \_\_cxa\_atexit, and it matches llvm-nm names both with and without the Mach-O leading underscore.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/scripts/build-thermal-kext.sh)
- `source`: [Host test with a fake TM window: 16 assertion groups covering conversion, negative sign extension, VALID and out-of-range rejection, 0xa0+4n indexing, per-controller valid counts, TRDY, and the table length/names/zone ids; prints TESTS OK 16.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/scripts/tests/test-k60-thermal-tsens.c)
- `host`: [The post-merge tree built end to end: kernel.macho 105,521,152 B sha256 99470ca92c21f8cc3bba79f4a20bc8c9e9a1a3861dd4417c2663920e8251d4a8, payload b0f0e69df21e12f8f41e86ade82eebdeca7c9b6a46f6e6f1fffc1c7bab984a67, payload kernel f08c9d8965a19297a3bdefb77b58c657919884b96150e05ca682bf2819d6ac34, payload adt 39dffcb00afa600d381dc3284df901f225e75acf8aeb22b40d01732f9ff5a640, dtb 2d044eaa08b7e58c0510a33da795c960085e13d6943cd4c25e0e050e0bfa33cd, boot.img 201,887,744 B sha256 31441566e9b89c01ba0242628c99518e5ba84798d526bb8e785a3ee30e404a17; verify-boot-image OK; 15 PongThermal strings and all twelve expected symbols in kernel.macho. Gates: check-thermal-kernel-patch 14 checks, check-thermal-log self-test OK, check-docs 202 items, eight-step 48 checks, render table OK, porting-gate 7 warnings; host tests 264/72/16/478 plus log 260.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/thermal/08-KERNEL-DRIVER.md)
  Command: <code>bash scripts/build-strict.sh thermal-20261117c --fd /mnt/e/iOS Port/Work/artifacts/fd/thermal-20261117c-cf4485712c29.fd</code>. Revision: `fb876fe1d4ad5ed0d83290620bb4f77f35a891c5`.
- `device`: [thermal-20261115b booted on device 6033dbec on 2026-11-15 13:52: the criteria reader returned EXIT=0 with 22 passed, 0 failed, 0 advisory \(profile bias-85000\); all 32 sensor lines, the three level tiers and one published Thermal\_Level\_Warning=3 appeared, capture.json state=captured-budget-complete with no panic/reset marker, boot.json bootAccepted=true and bootExitCode=0.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/thermal/08-KERNEL-DRIVER.md)
  Command: <code>python3 scripts/check-thermal-log.py --profile bias-85000 --log /mnt/e/iOS Port/Work/evidence/usblog-20261115-135227/console.log</code>. Revision: `344e47d52a6d7ba7a4878b1d5228934e05e7b357`.
- `device`: [thermal-20261117c \(the tree after merging main 74c0d24e\) booted on device 6033dbec on 2026-11-17 12:28-12:32: boot.json bootAccepted=true and bootExitCode=0, capture.json captured-budget-complete with panicMarker=null and resetMarker=null, console.log 247,186 B in 3,588 lines; the cold profile returned EXIT=0 with 21 passed, 0 failed, 0 advisory. All 32 sensor lines and 32/32 labels appeared \(tsens0\[3\] cpuss-2 zone27 44.2 C\), 192 domain lines, eight level lines all level 0/3 nominal, and exactly one published Thermal\_Level\_Warning=0; no bias, no-valid-reading or failure string appeared.](https://github.com/Emilelu/UniXNU-mondrian/blob/dbef68d61974ff5e39310f653d148679b9d67fda/docs/research/thermal/08-KERNEL-DRIVER.md)
  Command: <code>python3 scripts/check-thermal-log.py --profile cold --log /mnt/e/iOS Port/Work/evidence/usblog-20261117-122800/console.log</code>. Revision: `fb876fe1d4ad5ed0d83290620bb4f77f35a891c5`.

</div>
